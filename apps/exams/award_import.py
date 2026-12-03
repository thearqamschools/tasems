"""Award lists of many sections in one Excel (project lead, 2 Dec 2026: "isko direct upload kar dein").

The file has one row per student per subject — Class | Section | Comp. Code | Name | Subject | Marks — so classes with
different subjects fit in one sheet. Each row is matched to the section (class and section name, this session), the
student (Comp. Code, checked against the name; the name alone when the code is missing or belongs to someone else)
and the exam's paper of that subject. Rows that cannot be matched are listed and left out; the rest are saved with
the same rules as typing marks on the marks page (audited)."""

import io
import re
from collections import defaultdict
from dataclasses import dataclass, field

from apps.academics.models import ClassLevel, Section

from . import grid, services

HEADERS = ["Class", "Section", "Comp. Code", "Name", "Subject", "Marks"]
NUMBERS = {"one": "1", "two": "2", "three": "3", "four": "4", "five": "5", "six": "6", "seven": "7", "eight": "8",
           "nine": "9", "ten": "10"}  # fmt: skip
SUBJECT_GROUPS = [
    {"math", "maths", "mathematics"},
    {"gk", "generalknowledge"},
    {"comp", "computer", "computers", "computerscience"},
    {"is", "islamiyat", "islamiat", "islamicstudies"},
    {"eng", "english"},
    {"urdu"},
    {"kidsbook", "kb"},
    {"evs", "evsis", "evsandis", "environmentalstudies"},
    {"sci", "science", "gsc", "generalscience"},
    {"tq", "tarjamatulquran", "aq"},
]


def key(text):
    return re.sub(r"[^a-z0-9]", "", str(text or "").lower())


def class_key(text):
    k = re.sub(r"^class", "", key(text))
    return NUMBERS.get(k, k)


def name_tokens(text):
    words = re.sub(r"[^a-z ]", " ", str(text or "").lower().replace("m.", "muhammad ")).split()
    return {{"m": "muhammad", "mohammad": "muhammad", "muhammed": "muhammad"}.get(w, w) for w in words}


def same_name(a, b):
    ta, tb = name_tokens(a), name_tokens(b)
    if not ta or not tb:
        return False
    ta.discard("muhammad"), tb.discard("muhammad")
    return bool(ta & tb) if ta and tb else True


def subject_group(text):
    k = key(text)
    for g in SUBJECT_GROUPS:
        if k in g:
            return g
    return {k}


@dataclass
class Result:
    rows: int = 0
    entries: dict = field(default_factory=lambda: defaultdict(dict))  # (paper, section) → {student_id: (status, value)}
    problems: list = field(default_factory=list)  # (row number, text)
    notes: list = field(default_factory=list)  # matched, but worth a look
    sections: dict = field(default_factory=dict)  # section → {"students": set, "marks": n}

    @property
    def marks(self):
        return sum(len(v) for v in self.entries.values())


def read_rows(content):
    from openpyxl import load_workbook

    try:
        wb = load_workbook(io.BytesIO(content), data_only=True, read_only=True)
    except Exception:  # noqa: BLE001 - any unreadable file
        return None
    ws = wb.worksheets[0]
    rows = list(ws.iter_rows(values_only=True))
    for i, row in enumerate(rows):
        if [key(c) for c in row[:6]] == [key(h) for h in HEADERS]:
            return [(n, r) for n, r in enumerate(rows[i + 1 :], start=i + 2)]
    return None


def check(content, exam, branch, session):
    result = Result()
    rows = read_rows(content)
    if rows is None:
        result.problems.append((0, "This is not an award-list file: the first sheet needs the headings "
                                   + " | ".join(HEADERS) + "."))  # fmt: skip
        return result
    levels = {}
    for level in ClassLevel.objects.all():
        levels.setdefault(class_key(level.name), level)
        levels.setdefault(class_key(level.code), level)
    sections = {}
    for s in Section.objects.filter(branch=branch, session=session, is_active=True).select_related("class_level"):
        sections[(s.class_level_id, key(s.name))] = s
    # The Comp. Code decides the student (lead, 2 Dec 2026: "computer code se tally karna hai; naam change ho sakta
    # hai"): every student enrolled this session in this branch, by code.
    from apps.people.models import Enrolment, Student

    by_code = {}
    for e in Enrolment.objects.filter(
        section__branch=branch, session=session, section__is_active=True, student__status=Student.Status.ACTIVE
    ).select_related("student", "section__class_level"):
        by_code.setdefault(str(e.student.admission_no).strip().upper(), e)
    rosters, papers = {}, {}
    for n, row in rows:
        cls, sec, code, name, subject, marks = (list(row) + [None] * 6)[:6]
        if all(v in (None, "") for v in (cls, sec, code, name, subject, marks)):
            continue
        result.rows += 1
        where = f"{cls} {sec}".strip()
        code_text = str(code or "").strip()
        if isinstance(code, float) and code.is_integer():
            code_text = str(int(code))
        level = levels.get(class_key(cls))
        listed = sections.get((level.id, key(sec))) if level else None
        enrolment = by_code.get(code_text.upper()) if code_text else None
        if enrolment is not None:
            section = enrolment.section
            if listed is not None and section.id != listed.id:
                result.notes.append((n, f"{where}: {code_text} {name} is in {section.class_level} {section.name} in "
                                        f"TASEMS; marks go there."))  # fmt: skip
            elif not same_name(enrolment.student.full_name, name):
                result.notes.append((n, f"{where}: {code_text} — “{name}” on the list, "
                                        f"“{enrolment.student.full_name}” in TASEMS (matched by code)."))  # fmt: skip
        else:
            if listed is None:
                result.problems.append((n, f"{where}: {code_text or '(no code)'} {name} — code not in TASEMS and "
                                           "no such class and section to look for the name."))  # fmt: skip
                continue
            section = listed
            if section.id not in rosters:
                rosters[section.id] = services.roster(section)
            by_name = [e for e in rosters[section.id] if same_name(e.student.full_name, name)]
            exact = [e for e in by_name if key(e.student.full_name) == key(name)]
            pick = exact if len(exact) == 1 else by_name
            if len(pick) != 1:
                why = "code not found in TASEMS" if code_text else "no code"
                result.problems.append((n, f"{where}: {code_text or '(no code)'} {name} — {why}, and the name does "
                                           "not match one student of the section."))  # fmt: skip
                continue
            enrolment = pick[0]
            found = f"{enrolment.student.admission_no} {enrolment.student.full_name}"
            result.notes.append((n, f"{where}: {code_text or '(no code)'} {name} — matched by name to {found}."))
        if section.id not in papers:
            papers[section.id] = grid.papers_for(exam, section)
        exact = [p for p in papers[section.id] if key(subject) in (key(p.subject.name), key(p.subject.short))]
        group = subject_group(subject)
        matches = exact or [p for p in papers[section.id]
                   if subject_group(p.subject.name) & group or subject_group(p.subject.short) & group
                   or key(p.subject.code) in group]  # fmt: skip
        if len(matches) != 1:
            why = "no paper of this subject" if not matches else "more than one paper matches"
            result.problems.append((n, f"{where}: subject “{subject}” — {why} in {exam.get_kind_display()}."))
            continue
        paper = matches[0]
        whole = isinstance(marks, float) and marks.is_integer()
        raw = "" if marks is None else (str(int(marks)) if whole else str(marks))
        try:
            parsed = grid.parse_cell(raw, paper.total_marks)
        except ValueError as exc:
            result.problems.append((n, f"{where}: {enrolment.student.full_name}, {paper.subject.name}: “{raw}” {exc}."))
            continue
        info = result.sections.setdefault(section, {"students": set(), "marks": 0})
        info["students"].add(enrolment.student_id)
        if parsed is None:
            continue  # empty: left as it is
        result.entries[(paper, section)][enrolment.student_id] = parsed
        info["marks"] += 1
    return result


def save(result, user):
    saved = 0
    for (paper, section), entries in result.entries.items():
        saved += services.save_marks(paper, section, entries, user)
    return saved

"""R77 (lead, 15 Dec 2026): class tests — short tests a teacher gives in class, separate from the four exams.

The subject teacher makes a test in the staff app for a class and subject she teaches; a Director, Principal, Vice
Principal or Coordinator (permission `exams.manage_classtest`) can make one for any class, in the app or the office.
A test can be made days later with the test's own date, and marks can be entered and changed any time (lead's
answer). Students absent or on leave in that day's attendance start as Absent. The result is an A4 portrait sheet
in the date sheet's design, shared to the class's WhatsApp group as JPG or PDF, and each student's results show on
the student's progress page and progress report.
"""

import datetime as dt
from decimal import Decimal, InvalidOperation

from django.conf import settings
from django.core import signing
from django.db import transaction
from django.db.models import Q
from django.template.loader import render_to_string
from django.utils import timezone

from apps.core import paths

from .models import ClassTest, ClassTestMark, GradingScheme

MANAGE = "exams.manage_classtest"
SIGN_SALT = "tasems.classtest.sheet"
LINK_DAYS = 3  # a shared sheet link works this long without signing in


def code_key(student):
    """Computer code order (R19-3): 10234 before 9999 sorts as numbers, then any letters."""
    code = (student.admission_no or "").strip()
    return (0, int(code), "") if code.isdigit() else (1, 0, code.lower())


def can_manage_all(user, branch_id):
    return user.has_branch_perm(MANAGE, branch_id)


def choices(employee, user):
    """[(section, [subjects])] this person can give a class test to: the subjects she teaches (this session), or
    every active section with its subjects for a manager."""
    from apps.academics.models import SectionSubject

    if employee is not None and can_manage_all(user, employee.branch_id):
        links = SectionSubject.objects.filter(
            branch_id=employee.branch_id, section__is_active=True, section__session__is_current=True
        )
    elif employee is not None:
        who = Q(teacher_staff=employee)
        if employee.user_id:
            who |= Q(teacher_id=employee.user_id)
        links = SectionSubject.objects.filter(
            who, branch_id=employee.branch_id, section__is_active=True, section__session__is_current=True
        )
    else:
        links = SectionSubject.objects.none()
    out = {}
    for link in links.select_related("section__class_level", "subject").order_by(
        "section__class_level__sort_order", "section__name", "subject__name"
    ):
        out.setdefault(link.section, []).append(link.subject)
    return list(out.items())


def office_choices(branch):
    """Every active section of the branch this session with its subjects (office page, managers only)."""
    from apps.academics.models import SectionSubject

    out = {}
    for link in (
        SectionSubject.objects.filter(branch=branch, section__is_active=True, section__session__is_current=True)
        .select_related("section__class_level", "subject")
        .order_by("section__class_level__sort_order", "section__name", "subject__name")
    ):
        out.setdefault(link.section, []).append(link.subject)
    return list(out.items())


def teaches(employee, section, subject):
    from apps.academics.models import SectionSubject

    if employee is None:
        return False
    who = Q(teacher_staff=employee)
    if employee.user_id:
        who |= Q(teacher_id=employee.user_id)
    return SectionSubject.objects.filter(who, section=section, subject=subject).exists()


def may_edit(test, user, employee=None):
    """The test's teacher, whoever made it, or a manager — at any time (lead, 15 Dec 2026)."""
    if can_manage_all(user, test.branch_id):
        return True
    if test.created_by_id == user.id:
        return True
    return employee is not None and (test.teacher_id == employee.id or teaches(employee, test.section, test.subject))


def tests_for(employee, user):
    """The class tests this person may open in the staff app: her own (made by her or for her subjects), or all of
    the branch for a manager."""
    qs = ClassTest.objects.filter(branch_id=employee.branch_id).select_related("section__class_level", "subject")
    if can_manage_all(user, employee.branch_id):
        return qs
    sections = choices(employee, user)
    pairs = Q(pk__in=[])
    for section, subjects in sections:
        pairs |= Q(section=section, subject__in=subjects)
    return qs.filter(Q(created_by=user) | Q(teacher=employee) | pairs)


def parse_total(text):
    try:
        value = Decimal(str(text).strip())
    except (InvalidOperation, ValueError):
        return None
    if value < 1 or value > 500 or value != value.quantize(Decimal("0.5")):
        return None
    return value


def make_test(section, subject, date, topic, total, user, teacher=None):
    test = ClassTest.objects.create(
        branch_id=section.branch_id, section=section, subject=subject, date=date, topic=topic.strip()[:150],
        total_marks=total, teacher=teacher, created_by=user,
    )  # fmt: skip
    return test


def absent_on(section, date):
    """Students absent or on leave in the section's attendance on that date."""
    from apps.attendance.models import AttendanceRecord, Status

    return set(
        AttendanceRecord.objects.filter(
            section=section, date=date, status__in=[Status.ABSENT, Status.LEAVE]
        ).values_list("student_id", flat=True)
    )


def students(test):
    """The section's students (active, this session), in computer-code order."""
    from apps.attendance.services import roster

    return sorted((en.student for en in roster(test.section)), key=code_key)


def rows(test):
    """[{"student", "mark" (ClassTestMark or None), "absent", "from_attendance", "value"}] for the marks page:
    with no saved mark yet, a student absent that day starts as Absent."""
    saved = {m.student_id: m for m in test.marks.all()}
    away = absent_on(test.section, test.date)
    out = []
    for s in students(test):
        m = saved.get(s.id)
        absent = m.is_absent if m else s.id in away
        value = "" if m is None or m.obtained is None else _num(m.obtained)
        out.append({"student": s, "mark": m, "absent": absent, "from_attendance": m is None and s.id in away,
                    "value": value})  # fmt: skip
    return out


def _num(value):
    value = Decimal(value)
    return f"{value:.1f}".rstrip("0").rstrip(".") if value != value.to_integral() else f"{value:.0f}"


def posted(request, rows):
    """{student id: (typed marks, Absent ticked)} from the marks form."""
    out = {}
    for r in rows:
        sid = r["student"].id
        out[sid] = (request.POST.get(f"m{sid}", ""), request.POST.get(f"a{sid}") == "1")
    return out


def save_marks(test, data, user):
    """`data` = {student id: (text, absent)}. Empty text and not absent = no mark yet (the row is removed). Marks
    above the total, below 0 or not a number are refused: returns {student id: error}; nothing is saved then."""
    errors, clean = {}, {}
    for sid, (text, absent) in data.items():
        text = (text or "").strip()
        if absent:
            clean[sid] = (None, True)
            continue
        if not text:
            clean[sid] = None
            continue
        try:
            value = Decimal(text)
        except InvalidOperation:
            errors[sid] = "number"
            continue
        if value < 0 or value > test.total_marks or value != value.quantize(Decimal("0.5")):
            errors[sid] = "range"
            continue
        clean[sid] = (value, False)
    if errors:
        return errors
    with transaction.atomic():
        saved = {m.student_id: m for m in test.marks.all()}
        for sid, value in clean.items():
            m = saved.get(sid)
            if value is None:
                if m:
                    m.delete()
                continue
            obtained, absent = value
            if m is None:
                ClassTestMark.objects.create(
                    branch_id=test.branch_id, test=test, student_id=sid, obtained=obtained, is_absent=absent
                )
            elif m.obtained != obtained or m.is_absent != absent:
                m.obtained, m.is_absent = obtained, absent
                m.save(update_fields=["obtained", "is_absent", "updated_at"])
        done = test.marks.count() >= len(students(test))
        test.finished_at = (test.finished_at or timezone.now()) if done else None
        test.save(update_fields=["finished_at", "updated_at"])
    return {}


def scheme_for(test):
    return GradingScheme.for_stage(test.section.class_level.stage)


def result(test):
    """The class result: each student's marks, % and grade (the school's grading bands), and the totals."""
    from .results import grade_for

    scheme = scheme_for(test)
    pass_pct = Decimal(scheme.pass_percent) if scheme else Decimal(33)
    saved = {m.student_id: m for m in test.marks.all()}
    lines, marks = [], []
    for s in students(test):
        m = saved.get(s.id)
        line = {"student": s, "absent": bool(m and m.is_absent), "marks": None, "pct": None, "grade": "",
                "passed": None, "top": False}  # fmt: skip
        if m and not m.is_absent and m.obtained is not None:
            pct = (Decimal(m.obtained) * 100 / Decimal(test.total_marks)).quantize(Decimal("0.1"))
            line.update(marks=_num(m.obtained), pct=pct, grade=grade_for(scheme, pct) if scheme else "",
                        passed=pct >= pass_pct)  # fmt: skip
            marks.append(Decimal(m.obtained))
        lines.append(line)
    highest = max(marks) if marks else None
    for line in lines:
        line["top"] = highest is not None and line["marks"] is not None and Decimal(line["marks"]) == highest
    appeared = len(marks)
    average = (sum(marks) * 100 / (Decimal(test.total_marks) * appeared)).quantize(Decimal("1")) if appeared else None
    passed = sum(1 for x in lines if x["passed"])
    return {
        "lines": lines,
        "students": len(lines),
        "appeared": appeared,
        "absent": sum(1 for x in lines if x["absent"]),
        "pending": sum(1 for x in lines if not x["absent"] and x["marks"] is None),
        "average": average,
        "highest": _num(highest) if highest is not None else None,
        "passed_pct": round(100 * passed / appeared) if appeared else None,
        "pass_pct": _num(pass_pct),
        "total": _num(test.total_marks),
    }


# --- The A4 result sheet (PDF / JPG) ------------------------------------------------------------------------------


def _fit(count):
    """Row height so the whole class fits one A4 portrait page; about 188 mm are left for the rows."""
    count = max(count, 1)
    total = min(8.6, 188.0 / (count + 1))
    return {"row_h": f"{max(3.6, total):.1f}mm", "font": "9.5pt" if total >= 6.2 else "8pt" if total >= 4.8 else "7pt"}


TWO_COLUMNS_FROM = 36  # R104 (lead, 28 Dec 2026): from this class size the picture has two columns side by side


def phone_fit(count, fixed_mm, taller=1.0):
    """R82: the narrow phone page (125 mm wide) for the WhatsApp picture: rows as tall as a phone can read without
    zooming, and the page as long as the class needs. R104: a big class gets two columns side by side in the one
    picture (page 250 mm wide), so it stays readable after WhatsApp shrinks it; `taller` makes the page longer when
    the first try did not hold everything (see phone_jpg)."""
    count = max(count, 1)
    cols = 2 if count >= TWO_COLUMNS_FROM else 1
    per = -(-count // cols)
    row = 7.6 if per <= 40 else 6.4 if per <= 55 else 5.4
    font = "11pt" if row >= 7.6 else "9.5pt" if row >= 6.4 else "8.5pt"
    page_h = round((fixed_mm + (per + 1) * row + 8) * taller)
    return {"phone": True, "cols": cols, "row_h": f"{row:.1f}mm", "font": font, "page_w": 125 * cols, "page_h": page_h}


def columns(lines, cols=1):
    """R104: the rows split into `cols` columns, top to bottom then the next column; `offset` numbers them on (SR)."""
    lines = list(lines)
    per = -(-len(lines) // cols) if lines else 0
    parts = [{"offset": i * per, "lines": lines[i * per : (i + 1) * per]} for i in range(cols)]
    return [p for p in parts if p["lines"]] or [{"offset": 0, "lines": []}]


def phone_jpg(make_pdf):
    """R104: the WhatsApp picture from the phone page, never cut. make_pdf(taller) gives the PDF; when some rows
    spill onto a second page (long names, a big class) the page is made longer and tried again, then the blank space
    at the bottom is cropped. 200 dpi JPG."""
    import io

    import pypdfium2 as pdfium
    from PIL import ImageOps

    for taller in (1.0, 1.5, 2.5, 4.0):
        pdf = pdfium.PdfDocument(make_pdf(taller))
        try:
            if len(pdf) > 1 and taller < 4.0:
                continue
            image = pdf[0].render(scale=200 / 72).to_pil().convert("RGB")
        finally:
            pdf.close()
        break
    box = ImageOps.invert(image.convert("L")).point(lambda v: 255 if v > 12 else 0).getbbox()
    if box:
        image = image.crop((0, 0, image.width, min(image.height, box[3] + 60)))  # about 8 mm of white below
    out = io.BytesIO()
    image.save(out, format="JPEG", quality=88, optimize=True)
    return out.getvalue()


def sheet_html(test, phone=False, taller=1.0):
    from .views_year import _campus_line

    data = result(test)
    fit = phone_fit(data["students"], 62, taller) if phone else _fit(data["students"])
    return render_to_string(
        "exams/class_test_sheet.html",
        {
            "test": test,
            "r": data,
            "campus": _campus_line(test.section.branch),
            "teacher": test.teacher,
            "logo": paths.file_uri(paths.Path(settings.BASE_DIR) / "static" / "img" / "arqam-logo-512.png"),
            "font_base": paths.font_base(),
            "columns": columns(data["lines"], fit.get("cols", 1)),
            **fit,
        },
    )


def sheet_pdf(test, phone=False, taller=1.0):
    from django.utils import translation
    from weasyprint import HTML

    with translation.override("en"):  # printed in English, like the date sheet
        html = sheet_html(test, phone, taller)
    return HTML(string=html, base_url=str(settings.BASE_DIR)).write_pdf()


def sheet_jpg(test):
    """The WhatsApp picture: the narrow phone page (R82) as a JPG, 200 dpi; never cut, two columns for a big class
    (R104)."""
    return phone_jpg(lambda taller: sheet_pdf(test, phone=True, taller=taller))


def file_name(test, ext):
    import re

    base = f"Class test {test.section} {test.subject} {test.date:%d-%m-%Y}"
    return re.sub(r"[^A-Za-z0-9 .\-]+", "", base).strip()[:90] + f".{ext}"


def share_token(test):
    return signing.dumps({"t": test.pk}, salt=SIGN_SALT, compress=True)


def test_from_token(token):
    try:
        data = signing.loads(token, salt=SIGN_SALT, max_age=dt.timedelta(days=LINK_DAYS))
    except signing.BadSignature:
        return None
    return data.get("t")


# --- On the student's page and progress report --------------------------------------------------------------------


def student_summary(student, session=None):
    """[{"subject", "tests", "recent" [(pct, low)], "average", "last" (mark, test)}] for one student, this session
    (by the tests' sections' session), subjects by name."""
    qs = ClassTestMark.objects.filter(student=student).select_related("test__subject", "test__section__class_level")
    if session is not None:
        qs = qs.filter(test__section__session=session)
    by_subject = {}
    for m in qs.order_by("test__date", "test_id"):
        by_subject.setdefault(m.test.subject, []).append(m)
    out = []
    for subject, marks in sorted(by_subject.items(), key=lambda kv: kv[0].name):
        scheme = scheme_for(marks[0].test)
        pass_pct = Decimal(scheme.pass_percent) if scheme else Decimal(33)
        pcts = []
        for m in marks:
            if not m.is_absent and m.obtained is not None:
                pcts.append((Decimal(m.obtained) * 100 / Decimal(m.test.total_marks)).quantize(Decimal("1")))
        last = marks[-1]
        out.append({
            "subject": subject,
            "tests": len(marks),
            "absent": sum(1 for m in marks if m.is_absent),
            "recent": [(p, p < pass_pct) for p in pcts[-6:]],
            "average": (sum(pcts) / len(pcts)).quantize(Decimal("1")) if pcts else None,
            "average_low": bool(pcts) and sum(pcts) / len(pcts) < pass_pct,
            "last": last,
            "last_marks": None if last.is_absent or last.obtained is None else _num(last.obtained),
            "last_low": (not last.is_absent and last.obtained is not None
                         and Decimal(last.obtained) * 100 / Decimal(last.test.total_marks) < pass_pct),
            "marks": list(reversed(marks)),
        })  # fmt: skip
    return out

"""R47 (project lead, 8–9 Dec 2026): subjects entered twice — one copy with TASEMS's word code (english, urdu …) and
one with the school's own number code (1, 2, 3 …) — are merged into one. The copy kept is the one with the school's
number code; everything that used the other copy (class subjects, subject teachers, timetable lines, exam papers
with their marks, ratings, diary entries) moves onto it, then the other copy is removed.

Two papers of the same exam and class that both have marks are never merged automatically: the merge of that subject
stops and says which ones, so the office decides. Runs for the whole network (head office), so it looks past the
branch restriction."""

import re
from dataclasses import dataclass, field

from django.db import transaction
from django.utils.translation import gettext as _

from apps.core.models import AuditEvent
from apps.core.rls import unrestricted

from .models import CurriculumSubject, SectionSubject, Subject, TimetableEntry


def _key(name):
    return re.sub(r"[^a-z0-9]", "", (name or "").lower())


def _models():
    from apps.diary.models import DiaryEntry
    from apps.exams.models import Paper, Rating

    return Paper, Rating, DiaryEntry


def usage(subject):
    """Where a subject is used: {label: count}."""
    Paper, Rating, DiaryEntry = _models()
    from apps.exams.models import Mark

    with unrestricted():
        return {
            _("classes"): CurriculumSubject.objects.filter(subject=subject).count(),
            _("subject teachers"): SectionSubject.objects.filter(subject=subject).count(),
            _("timetable lines"): TimetableEntry.objects.filter(subject=subject).count(),
            _("exam papers"): Paper.objects.filter(subject=subject).count(),
            _("marks"): Mark.objects.filter(paper__subject=subject).count(),
            _("ratings"): Rating.objects.filter(subject=subject).count(),
            _("diary entries"): DiaryEntry.objects.filter(subject=subject).count(),
        }


def keep_first(subjects):
    """The copy to keep first: the school's number code; then the one used most."""
    return sorted(subjects, key=lambda s: (not s.code.isdigit(), -sum(usage(s).values()), s.pk))


def duplicates():
    """Groups of subjects with the same name (ignoring case, spaces and dashes): [[keep, other, …], …]."""
    groups = {}
    for s in Subject.objects.order_by("name", "pk"):
        groups.setdefault(_key(s.name), []).append(s)
    return [keep_first(g) for g in groups.values() if len(g) > 1]


@dataclass
class Result:
    ok: bool = True
    problems: list = field(default_factory=list)
    moved: dict = field(default_factory=dict)


def _problems(keep, drop):
    """What stops the merge: two papers with marks for the same exam and class; two different ratings."""
    Paper, Rating, _Diary = _models()
    problems = []
    for p in Paper.objects.filter(subject=drop).select_related("exam", "class_level"):
        twin = Paper.objects.filter(exam=p.exam, class_level=p.class_level, subject=keep).first()
        if twin is not None and p.marks.exists() and twin.marks.exists():
            problems.append(
                _("%(exam)s, %(cls)s: both papers have marks. Remove the wrong paper's marks first (Exams → Edit).")
                % {"exam": p.exam, "cls": p.class_level}
            )
    for r in Rating.objects.filter(subject=drop):
        twin = Rating.objects.filter(student=r.student_id, session=r.session_id, component=r.component_id,
                                     subject=keep).first()  # fmt: skip
        if twin is not None and twin.value != r.value:
            problems.append(_("A student has two different ratings for this subject (%(c)s).") % {"c": r.component})
            break
    return problems


@transaction.atomic
def merge(keep, drop, user):
    """Moves everything from `drop` onto `keep` and removes `drop`. Nothing changes when there are problems."""
    if keep.pk == drop.pk:
        raise ValueError("The same subject")
    Paper, Rating, DiaryEntry = _models()
    with unrestricted():
        result = Result(problems=_problems(keep, drop))
        if result.problems:
            result.ok = False
            return result
        moved = result.moved
        # classes: a class that has both keeps its place for the kept copy
        for row in CurriculumSubject.objects.filter(subject=drop):
            if CurriculumSubject.objects.filter(class_level=row.class_level_id, subject=keep).exists():
                row.delete()
            else:
                row.subject = keep
                row.save(update_fields=["subject", "updated_at"])
            moved["classes"] = moved.get("classes", 0) + 1
        # subject teachers: one per section; the kept row takes the other's teacher if it has none
        for row in SectionSubject.objects.filter(subject=drop):
            twin = SectionSubject.objects.filter(section=row.section_id, subject=keep).first()
            if twin is None:
                row.subject = keep
                row.save()
            else:
                if not twin.teacher_staff_id and not twin.teacher_id:
                    twin.teacher_staff_id, twin.teacher_id = row.teacher_staff_id, row.teacher_id
                    twin.save()
                row.delete()
            moved["subject teachers"] = moved.get("subject teachers", 0) + 1
        moved["timetable lines"] = TimetableEntry.objects.filter(subject=drop).update(subject=keep)
        # exam papers: the one with marks stays; an empty twin is removed
        for p in Paper.objects.filter(subject=drop):
            twin = Paper.objects.filter(exam=p.exam_id, class_level=p.class_level_id, subject=keep).first()
            if twin is not None:
                if p.marks.exists():  # the kept copy's paper is empty (checked above): it gives way
                    twin.delete()
                else:
                    p.delete()
                    continue
            p.subject = keep
            p.save()
            moved["exam papers"] = moved.get("exam papers", 0) + 1
        for r in Rating.objects.filter(subject=drop):
            if Rating.objects.filter(
                student=r.student_id, session=r.session_id, component=r.component_id, subject=keep
            ).exists():  # fmt: skip  same value (checked above)
                r.delete()
            else:
                r.subject = keep
                r.save()
        for d in DiaryEntry.objects.filter(subject=drop):
            twin = DiaryEntry.objects.filter(diary=d.diary_id, subject=keep).first()
            if twin is None:
                d.subject = keep
                d.save()
                continue
            for f in ("in_class", "home_task"):  # both written that day: nothing is lost
                theirs = getattr(d, f).strip()
                if theirs and theirs not in getattr(twin, f):
                    setattr(twin, f, f"{getattr(twin, f)}\n{theirs}".strip())
            twin.deadline = twin.deadline or d.deadline
            twin.save()
            d.delete()
        # the kept copy takes the Urdu name / short name if it has none
        for f in ("name_ur", "short_name"):
            if not getattr(keep, f) and getattr(drop, f):
                setattr(keep, f, getattr(drop, f))
        keep.is_rtl = keep.is_rtl or drop.is_rtl
        keep.save()
        AuditEvent.objects.create(
            actor=user, action=AuditEvent.Action.UPDATE, model_label="academics.Subject", object_id=str(keep.pk),
            object_repr=str(keep)[:255],
            changes={"merged": {"from": f"{drop.name} ({drop.code})", "to": f"{keep.name} ({keep.code})"},
                     "moved": moved},
        )  # fmt: skip
        drop.delete()
    return result

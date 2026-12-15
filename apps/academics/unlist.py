"""R78: a subject taken off a class in Setup → Class subjects is taken off that class everywhere it is listed.

Lead, 15 Dec 2026: "Reading and Speaking" was unticked for Play Group, Nursery and Prep, but still showed under
Academics → Timetable (subject teachers) and in Exams & Results → Date sheet. What goes, for the current session only:

- the subject teacher of each section of the class (and its lectures-a-week number);
- the subject's lectures in those sections' timetables;
- the subject's papers for the class in this session's exams, but only papers with no marks entered.

What stays: a paper that already has marks (marks are results; the lead removes it on purpose from Exams → Papers
with "Remove with its marks"), last sessions' timetables and exams, and class tests (they are a record of what was
taught). Summer Vacation Work is never listed in Setup (it is part of every Mid-Term by itself), so it is never
treated as removed.
"""

from django.db import transaction

from apps.core.models import AuditEvent

SUMMER_WORK = "summer-vacation-work"


def _current_session():
    from apps.organisation.models import AcademicSession

    return AcademicSession.objects.filter(is_current=True).first()


def _scope(level, session):
    from apps.exams.models import Paper

    from .models import SectionSubject, TimetableEntry

    links = SectionSubject.objects.filter(section__class_level=level, section__session=session)
    lectures = TimetableEntry.objects.filter(section__class_level=level, section__session=session)
    papers = Paper.objects.filter(class_level=level, exam__session=session)
    return links, lectures, papers


def leftovers(level):
    """Subjects no longer in the class's list that this session's sections, timetables or papers still use:
    [{"subject", "teachers", "lectures", "papers", "with_marks"}]. Empty while the class has no list (then every
    subject is allowed)."""
    from .models import CurriculumSubject, Subject

    session = _current_session()
    listed = set(CurriculumSubject.objects.filter(class_level=level).values_list("subject_id", flat=True))
    if session is None or not listed:
        return []
    links, lectures, papers = _scope(level, session)
    used = (
        set(links.values_list("subject_id", flat=True))
        | set(lectures.values_list("subject_id", flat=True))
        | set(papers.values_list("subject_id", flat=True))
    ) - listed
    rows = []
    for subject in Subject.objects.filter(pk__in=used).exclude(code=SUMMER_WORK).order_by("name"):
        subject_papers = papers.filter(subject=subject)
        rows.append(
            {
                "subject": subject,
                "teachers": links.filter(subject=subject).count(),
                "lectures": lectures.filter(subject=subject).count(),
                "papers": subject_papers.filter(marks__isnull=True).count(),
                "with_marks": subject_papers.filter(marks__isnull=False).distinct().count(),
            }
        )
    return rows


@transaction.atomic
def take_off(level, subject, user):
    """Take `subject` off every section of `level` for this session (see the module note). Returns the counts:
    {"teachers", "lectures", "papers", "with_marks"}."""
    from .models import TimetableEntry

    done = {"teachers": 0, "lectures": 0, "papers": 0, "with_marks": 0}
    session = _current_session()
    if session is None or subject.code == SUMMER_WORK:
        return done
    links, lectures, papers = _scope(level, session)
    links = links.filter(subject=subject)
    lectures = lectures.filter(subject=subject)
    papers = papers.filter(subject=subject)
    done["teachers"] = links.count()
    done["lectures"] = lectures.count()
    empty = [p for p in papers if not p.marks.exists()]
    done["papers"] = len(empty)
    done["with_marks"] = papers.count() - len(empty)
    if not any(done[k] for k in ("teachers", "lectures", "papers")):
        return done
    for link in links:
        link.delete()  # one by one, so each is written to the audit log (@audited)
    TimetableEntry.objects.filter(pk__in=list(lectures.values_list("pk", flat=True))).delete()
    for paper in empty:
        paper.delete()
    AuditEvent.objects.create(
        actor=user,
        action=AuditEvent.Action.DELETE,
        model_label="academics.CurriculumSubject",
        object_id=f"{level.pk}-{subject.pk}",
        object_repr=f"{subject.name} taken off {level} ({session})"[:255],
        changes={
            "subject teachers removed": done["teachers"],
            "timetable lectures removed": done["lectures"],
            "date sheet papers removed": done["papers"],
            "papers kept (marks entered)": done["with_marks"],
        },
    )
    return done


def summary(subject, level, done):
    """One line for the person who saved, or "" when nothing else changed."""
    from django.utils.translation import gettext as _

    parts = []
    if done["teachers"]:
        parts.append(_("%(n)s subject teacher(s)") % {"n": done["teachers"]})
    if done["lectures"]:
        parts.append(_("%(n)s timetable lecture(s)") % {"n": done["lectures"]})
    if done["papers"]:
        parts.append(_("%(n)s date sheet paper(s)") % {"n": done["papers"]})
    line = ""
    if parts:
        line = _("%(s)s taken off %(c)s: %(l)s removed.") % {"s": subject.name, "c": level, "l": ", ".join(parts)}
    if done["with_marks"]:
        line += " " + _(
            "%(n)s paper(s) of %(s)s already have marks, so they were kept. To remove them with their marks, use "
            "Exams & Results → Papers → “Remove with its marks”."
        ) % {"n": done["with_marks"], "s": subject.name}
    return line.strip()

"""R77 (lead, 15 Dec 2026): notes about a student — complaints and good work.

A teacher writes them in the staff app for a student of a class she teaches or is class teacher of. They are seen by
the Director, Principal, Vice Principal, Coordinator and Admin (permission `people.view_studentnote`) in the office,
and by the class teacher of that class in the staff app. A serious note, or one marked "Tell the Principal now",
also reaches the Principal's staff app as a notice.
"""

import datetime as dt

from django.db.models import Count, Q
from django.utils import timezone

from .models import StudentNote

VIEW = "people.view_studentnote"
ACT = "people.change_studentnote"
ATTENTION_DAYS = 30
ATTENTION_COUNT = 3


def can_see_all(user, branch_id):
    return user.has_branch_perm(VIEW, branch_id)


def sections_for(employee):
    """Sections this teacher may write notes for: the ones she teaches or is class teacher of (this session)."""
    from apps.staffapp import services as S

    out = {s.id: s for s in S.class_sections(employee)}
    for link in S.subject_links(employee):
        out.setdefault(link.section.id, link.section)
    return sorted(out.values(), key=lambda s: (s.class_level.sort_order, s.name))


def visible(user, branch_id, employee=None):
    """Notes this person may read: all of the branch with the permission, else her own and her class's."""
    qs = StudentNote.objects.filter(branch_id=branch_id).select_related(
        "student", "section__class_level", "teacher", "action_by"
    )
    if can_see_all(user, branch_id):
        return qs
    if employee is None:
        return qs.filter(created_by=user)
    from apps.staffapp import services as S

    mine = [s.id for s in S.class_sections(employee)]
    return qs.filter(Q(created_by=user) | Q(section_id__in=mine))


def recent_complaints(student, days=ATTENTION_DAYS, today=None):
    today = today or timezone.localdate()
    return list(
        StudentNote.objects.filter(
            student=student, kind=StudentNote.Kind.COMPLAINT, date__gt=today - dt.timedelta(days=days)
        ).order_by("-date")
    )


def flags_for(students, days=ATTENTION_DAYS, today=None):
    """R79-5: {student id: {"bad": complaints, "good": good work}} in the last 30 days, for the student list."""
    from django.db.models import Count

    today = today or timezone.localdate()
    out = {}
    rows = (
        StudentNote.objects.filter(student__in=students, date__gt=today - dt.timedelta(days=days))
        .values("student_id", "kind")
        .annotate(n=Count("id"))
    )
    for r in rows:
        key = "good" if r["kind"] == StudentNote.Kind.GOOD else "bad"
        out.setdefault(r["student_id"], {"bad": 0, "good": 0})[key] += r["n"]
    return out


def add(student, section, kind, category, level, text, user, employee=None, tell_principal=False, date=None):
    if kind == StudentNote.Kind.GOOD:
        category, level = StudentNote.Category.GOOD, StudentNote.Level.NORMAL
    note = StudentNote.objects.create(
        branch_id=student.branch_id, student=student, section=section, date=date or timezone.localdate(),
        kind=kind, category=category, level=level, text=text.strip()[:1000], teacher=employee, created_by=user,
        tell_principal=tell_principal,
    )  # fmt: skip
    if kind == StudentNote.Kind.COMPLAINT and (tell_principal or level == StudentNote.Level.SERIOUS):
        _tell_principals(note)
    return note


def principals(branch_id):
    """Working staff whose login is a Principal of this branch (they get the notice in the staff app)."""
    from apps.accounts.models import RoleAssignment
    from apps.hr.models import Employee

    users = RoleAssignment.objects.filter(is_active=True, branch_id=branch_id, role__code="principal").values_list(
        "user_id", flat=True
    )
    return list(Employee.objects.filter(branch_id=branch_id, user_id__in=users, status=Employee.Status.ACTIVE))


def _tell_principals(note):
    from apps.hr.models import StaffNotice

    who = note.teacher.full_name if note.teacher else ""
    serious = note.level == StudentNote.Level.SERIOUS
    for p in principals(note.branch_id):
        if note.teacher_id == p.id:
            continue
        StaffNotice.objects.create(
            branch_id=note.branch_id, employee=p, kind="student_note", date=note.date,
            title=("Serious complaint: " if serious else "Complaint: ") + f"{note.student.full_name}"[:100],
            body=f"{note.student.admission_no} · {note.section or ''} · {note.get_category_display()}: "
                 f"{note.text}"[:280] + (f" — {who}" if who else ""),
            title_ur=("سنگین شکایت: " if serious else "شکایت: ") + f"{note.student.full_name}"[:100],
            body_ur=f"{note.student.admission_no} · {note.section or ''} · {note.text}"[:280],
        )  # fmt: skip


def mark_seen(qs, user):
    """Notes opened in the office by someone who may act on them count as seen."""
    qs.filter(seen_at__isnull=True).update(seen_at=timezone.now(), seen_by=user)


def write_action(note, text, user):
    note.action = text.strip()[:300]
    note.action_at, note.action_by = (timezone.now(), user) if note.action else (None, None)
    if not note.seen_at:
        note.seen_at, note.seen_by = timezone.now(), user
    note.save(update_fields=["action", "action_at", "action_by", "seen_at", "seen_by", "updated_at"])


def attention(branch_id, today=None):
    """Students with ATTENTION_COUNT or more complaints in the last ATTENTION_DAYS days: [(student, count, cats)]."""
    today = today or timezone.localdate()
    since = today - dt.timedelta(days=ATTENTION_DAYS)
    rows = (
        StudentNote.objects.filter(branch_id=branch_id, kind=StudentNote.Kind.COMPLAINT, date__gt=since)
        .values("student_id")
        .annotate(n=Count("id"))
        .filter(n__gte=ATTENTION_COUNT)
        .order_by("-n")
    )
    from .models import Student

    ids = [r["student_id"] for r in rows]
    students = {s.id: s for s in Student.objects.filter(pk__in=ids)}
    cats = {}
    for n in StudentNote.objects.filter(student_id__in=ids, kind=StudentNote.Kind.COMPLAINT, date__gt=since):
        cats.setdefault(n.student_id, {}).setdefault(n.get_category_display(), 0)
        cats[n.student_id][n.get_category_display()] += 1
    return [(students[r["student_id"]], r["n"], sorted(cats.get(r["student_id"], {}).items(), key=lambda kv: -kv[1]))
            for r in rows if r["student_id"] in students]  # fmt: skip


def stats(branch_id, today=None):
    today = today or timezone.localdate()
    month = today.replace(day=1)
    week = today - dt.timedelta(days=today.weekday())
    qs = StudentNote.objects.filter(branch_id=branch_id)
    return {
        "new": qs.filter(seen_at__isnull=True).count(),
        "serious_week": qs.filter(level=StudentNote.Level.SERIOUS, date__gte=week).count(),
        "complaints_month": qs.filter(kind=StudentNote.Kind.COMPLAINT, date__gte=month).count(),
        "good_month": qs.filter(kind=StudentNote.Kind.GOOD, date__gte=month).count(),
        "by_category": list(
            qs.filter(kind=StudentNote.Kind.COMPLAINT, date__gte=month)
            .values("category")
            .annotate(n=Count("id"))
            .order_by("-n")
        ),
    }

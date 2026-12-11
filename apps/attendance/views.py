"""Daily register screens: today's sections, taking the register, absentees, branch summary."""

import datetime as dt

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.db.models import Count, Sum
from django.http import Http404
from django.shortcuts import redirect, render
from django.utils import timezone
from django.utils.translation import gettext as _

from apps.academics.models import ClassLevel, Section
from apps.core import exports
from apps.core.branch import current_branch
from apps.organisation.models import AcademicSession, Branch
from apps.people.forms import section_order
from apps.people.models import StudentGuardian

from . import services
from .models import AttendanceRecord, SectionAttendance, Status


def _date_from(request, value=None):
    today = timezone.localdate()
    raw = value or request.GET.get("date")
    if not raw:
        return today
    try:
        day = dt.date.fromisoformat(raw)
    except ValueError:
        return today
    return min(day, today)


def _branch(request):
    branch = current_branch(request)
    if branch is None or not request.user.has_branch_perm(services.VIEW_PERM, branch.id):
        raise PermissionDenied
    return branch


def _session():
    return AcademicSession.objects.filter(is_current=True).first()


@login_required
def today(request):
    branch = _branch(request)
    session = _session()
    date = _date_from(request)
    sections = []
    if session:
        sections = list(
            services.in_school(Section.objects.filter(branch=branch, session=session, is_active=True), date)
            .select_related("class_level", "class_teacher", "campus", "session")
            .order_by("class_level__sort_order", "name")
        )
    registers = {r.section_id: r for r in SectionAttendance.objects.filter(branch=branch, date=date)}
    rows = []
    for s in sections:
        rows.append(
            {"section": s, "register": registers.get(s.id), "can_mark": services.can_mark(request.user, s, date)}
        )
    mine = [r for r in rows if r["section"].class_teacher_id == request.user.id]
    taken = [r["register"] for r in rows if r["register"]]
    totals = {
        "taken": len(taken),
        "sections": len(rows),
        "attended": sum(r.attended for r in taken),
        "absent": sum(r.absent for r in taken),
        "leave": sum(r.leave for r in taken),
        "students": sum(r.total for r in taken),
    }
    totals["rate"] = round(100 * totals["attended"] / totals["students"]) if totals["students"] else None
    return render(
        request,
        "attendance/today.html",
        {
            "date": date,
            "is_today": date == timezone.localdate(),
            "rows": rows,
            "mine": mine,
            "totals": totals,
            "session": session,
            "previous_day": date - dt.timedelta(days=1),
            "weekday": date.weekday(),
            "multi_branch": len(request.user.accessible_branch_ids(services.VIEW_PERM)) > 1,
            "next_day": date + dt.timedelta(days=1),
        },
    )


@login_required
def take_register(request, section_id, date):
    branch = _branch(request)
    day = _date_from(request, date)
    if day.isoformat() != date:
        raise Http404
    section = Section.objects.filter(pk=section_id, branch=branch).select_related("session", "class_level").first()
    if section is None:
        raise Http404
    if not services.can_mark(request.user, section, day):
        raise PermissionDenied
    entries = services.roster(section)
    existing = {
        r.student_id: r
        for r in AttendanceRecord.objects.filter(student_id__in=[e.student_id for e in entries], date=day)
    }

    if request.method == "POST":
        marks = {}
        for e in entries:
            status = request.POST.get(f"s{e.student_id}", Status.PRESENT)
            if status not in Status.values:
                status = Status.PRESENT
            marks[e.student_id] = (status, request.POST.get(f"n{e.student_id}", "").strip())
        register = services.save_register(section, day, marks, request.user)
        messages.success(
            request,
            _("Register saved for %(section)s: %(present)s present, %(absent)s absent.")
            % {"section": section, "present": register.attended, "absent": register.absent},
        )
        return redirect(f"/attendance/?date={day.isoformat()}")

    rows = [
        {
            "enrolment": e,
            "status": existing[e.student_id].status if e.student_id in existing else Status.PRESENT,
            "note": existing[e.student_id].note if e.student_id in existing else "",
        }
        for e in entries
    ]
    return render(
        request,
        "attendance/take.html",
        {
            "section": section,
            "date": day,
            "rows": rows,
            "statuses": Status.choices,
            "already_taken": bool(existing),
            "draft_key": f"tasems-att-{section.pk}-{day.isoformat()}",
        },
    )


@login_required
def absentees(request):
    branch = _branch(request)
    date = _date_from(request)
    marked = AttendanceRecord.objects.filter(branch=branch, date=date).exclude(status=Status.PRESENT)
    level_id, section_name = request.GET.get("class", ""), request.GET.get("section", "")
    if level_id.isdigit():
        marked = marked.filter(section__class_level_id=level_id)
    if section_name:
        marked = marked.filter(section__name=section_name)
    records = list(
        marked.select_related("student", "section__class_level").order_by(
            "section__class_level__sort_order", "section__name", "student__first_name"
        )
    )
    ids = [r.student_id for r in records]
    # Father's and mother's mobiles (older records: the main contact counts as the father's).
    phones = {}
    links = StudentGuardian.objects.filter(student_id__in=ids).select_related("guardian")
    for link in links.order_by("-is_primary_contact"):
        role = "mother" if link.relationship == "mother" else "father"
        phones.setdefault(link.student_id, {}).setdefault(role, link.guardian.phone)
    streaks = services.absence_streaks(ids, date)
    groups = {s: [] for s in (Status.ABSENT, Status.LEAVE, Status.LATE)}
    for r in records:
        family = phones.get(r.student_id, {})
        groups[r.status].append(
            {
                "record": r,
                "father": family.get("father"),
                "mother": family.get("mother"),
                "streak": streaks.get(r.student_id, 0),
            }
        )
    if exports.wants_xlsx(request):
        return exports.xlsx_response(
            _("Absent students") + f" {date:%d-%m-%Y}",
            [_("Status"), _("Computer code"), _("Name"), _("Class"), _("Section"), _("Days in a row"),
             _("Father mobile"), _("Mother mobile")],
            (
                [g["record"].get_status_display(), g["record"].student.admission_no, g["record"].student.full_name,
                 g["record"].section.class_level.name, g["record"].section.name,
                 g["streak"] if g["record"].status == Status.ABSENT else "", g["father"], g["mother"]]
                for status in (Status.ABSENT, Status.LEAVE, Status.LATE)
                for g in groups[status]
            ),
            branch=branch,
        )  # fmt: skip
    sections = Section.objects.filter(branch=branch, session__is_current=True)
    # R58-7: before any register is taken the page says so (and how to take them), not "Absent (0) · None".
    open_sections = services.in_school(sections.filter(is_active=True), date)
    registers_due = open_sections.count()
    registers_taken = SectionAttendance.objects.filter(branch=branch, date=date, section__in=open_sections).count()
    return render(
        request,
        "attendance/absentees.html",
        {
            "date": date,
            "registers_due": registers_due,
            "registers_taken": registers_taken,
            "levels": ClassLevel.objects.filter(sections__in=sections).distinct(),
            "section_names": sorted(set(sections.values_list("name", flat=True)), key=section_order),
            "level_id": level_id,
            "section_name": section_name,
            "absent": groups[Status.ABSENT],
            "leave": groups[Status.LEAVE],
            "late": groups[Status.LATE],
            "long_absences": [g for g in groups[Status.ABSENT] if g["streak"] >= 3],
        },
    )


@login_required
def branches_summary(request):
    """Head office and regional view: which branches took registers, and attendance rates."""
    date = _date_from(request)
    branch_ids = request.user.accessible_branch_ids(services.VIEW_PERM)
    if len(branch_ids) < 2:
        return redirect("attendance:today")
    session = _session()
    section_counts = {}
    if session:
        for row in (
            services.in_school(Section.objects.filter(branch_id__in=branch_ids, session=session, is_active=True), date)
            .values("branch_id")
            .annotate(n=Count("id"))
        ):
            section_counts[row["branch_id"]] = row["n"]
    taken = {
        row["branch_id"]: row
        for row in SectionAttendance.objects.filter(branch_id__in=branch_ids, date=date)
        .values("branch_id")
        .annotate(
            registers=Count("id"),
            present=Sum("present"),
            late=Sum("late"),
            absent=Sum("absent"),
            leave=Sum("leave"),
        )
    }
    rows = []
    for b in Branch.objects.filter(id__in=branch_ids).select_related("head_office", "region").order_by("name"):
        t = taken.get(b.id)
        students = (t["present"] + t["late"] + t["absent"] + t["leave"]) if t else 0
        rows.append(
            {
                "branch": b,
                "sections": section_counts.get(b.id, 0),
                "registers": t["registers"] if t else 0,
                "absent": t["absent"] if t else 0,
                "rate": round(100 * (t["present"] + t["late"]) / students) if t and students else None,
            }
        )
    rows.sort(key=lambda r: (r["registers"] >= r["sections"] and r["sections"] > 0, r["branch"].name))
    return render(
        request,
        "attendance/branches.html",
        {"date": date, "rows": rows, "not_started": sum(1 for r in rows if r["sections"] and not r["registers"])},
    )


@login_required
def remind(request):
    """R59 (project lead, 11 Dec 2026): remind class teachers on WhatsApp to take the day's register. One line per
    teacher with all their classes not taken; the WhatsApp button opens WhatsApp with the message written — the office
    presses Send. No WhatsApp service is used (nothing is sent by TASEMS itself)."""
    from apps.core.templatetags.tasems_tags import wa_link
    from apps.notices.messaging import whatsapp_link

    branch = _branch(request)
    date = _date_from(request)
    session = _session()
    sections = []
    if session:
        sections = list(
            services.in_school(Section.objects.filter(branch=branch, session=session, is_active=True), date)
            .select_related("class_level", "class_teacher_staff", "class_teacher__employee")
            .order_by("class_level__sort_order", "name")
        )
    taken = set(SectionAttendance.objects.filter(branch=branch, date=date).values_list("section_id", flat=True))
    teachers, no_teacher = {}, []
    for s in sections:
        if s.id in taken:
            continue
        staff = s.class_teacher_staff if s.class_teacher_staff_id else None
        if staff is None and s.class_teacher_id:
            staff = getattr(s.class_teacher, "employee", None)
        if staff is None and not s.class_teacher_id:
            no_teacher.append(s)
            continue
        key = ("staff", staff.pk) if staff is not None else ("user", s.class_teacher_id)
        entry = teachers.setdefault(
            key, {"name": staff.full_name if staff else s.class_teacher_name, "staff": staff, "sections": []}
        )
        entry["sections"].append(s)
    day = date.strftime("%d-%m-%Y")
    rows = []
    for entry in teachers.values():
        phone = (entry["staff"].phone if entry["staff"] else "") or ""
        classes = ", ".join(str(s) for s in entry["sections"])
        text = _(
            "Assalamualaikum %(name)s. The attendance register of %(classes)s for %(date)s is not taken yet in "
            "TASEMS. Please take it in the staff app. — %(branch)s"
        ) % {"name": entry["name"], "classes": classes, "date": day, "branch": branch.name}
        link = whatsapp_link(phone, text) if wa_link(phone) else ""
        rows.append({**entry, "phone": phone, "link": link, "classes": classes})
    rows.sort(key=lambda r: r["name"])
    return render(
        request,
        "attendance/remind.html",
        {"date": date, "rows": rows, "no_teacher": no_teacher, "due": len(sections), "taken": len(taken)},
    )

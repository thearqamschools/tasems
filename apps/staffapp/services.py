"""The staff mobile app (R25, project lead 1 Dec 2026): each staff member sees only their own things — attendance
times, leave, the attendance bonus, their classes and today's lectures — and a class teacher marks her class.

Sign-in is with the mobile number on the staff record and the password of the person's TASEMS login; a staff member
without a login gets one for the app from the office (Staff → the person → "Mobile app sign-in")."""

import datetime as dt
import re

from django.db.models import Q
from django.utils import timezone

from apps.hr.models import Employee, StaffDay

APP_SESSION_KEY = "staff_app"
APP_PREFIX = "/staff-app/"
STAY_SIGNED_IN = 60 * 60 * 24 * 365 * 5  # until the app is removed or the person signs out (lead, 1 Dec 2026)


def _apk_version(path):
    """(1, 1) from "TASEMS-Staff-1.1.apk"; files without a version count as oldest."""
    found = re.search(r"(\d+(?:\.\d+)+)\.apk$", path.name)
    return tuple(int(n) for n in found.group(1).split(".")) if found else (0,)


def apk_file():
    """R30: the staff app's Android file for the sign-in screen's Download link. Lead, 17 Dec 2026: the link always
    gives the newest app by itself — every installer carries the current app (android/staff-app/release/); a file
    the school put in MEDIA_ROOT/staff-app/ is used only when its version is higher."""
    from pathlib import Path

    from django.conf import settings

    files = []
    for folder in (
        Path(settings.BASE_DIR) / "android" / "staff-app" / "release",
        Path(settings.MEDIA_ROOT) / "staff-app",
    ):
        if folder.is_dir():
            files += [p for p in folder.glob("*.apk") if p.is_file()]
    if not files:
        return None
    return max(files, key=lambda p: (_apk_version(p), p.stat().st_mtime))


def normalise_mobile(raw):
    """ "0300-1234567", "+92 300 1234567", "923001234567" → "03001234567"; anything else → ""."""
    digits = re.sub(r"\D", "", raw or "")
    if digits.startswith("92") and len(digits) == 12:
        digits = "0" + digits[2:]
    elif len(digits) == 10 and digits.startswith("3"):
        digits = "0" + digits
    return digits if len(digits) == 11 and digits.startswith("03") else ""


def staff_by_mobile(mobile):
    """The working staff members with this mobile number (normally one)."""
    if not mobile:
        return []
    from apps.core.rls import unrestricted

    found = []
    # Before sign-in nobody's branches are known, so the database would hide every staff record (R25 fix, 1 Dec 2026).
    with unrestricted():
        for e in Employee.objects.filter(status=Employee.Status.ACTIVE).exclude(phone="").select_related("user"):
            if normalise_mobile(e.phone) == mobile:
                found.append(e)
    return found


def month_bounds(first):
    last = (first.replace(day=28) + dt.timedelta(days=4)).replace(day=1) - dt.timedelta(days=1)
    return first, last


def month_summary(days):
    counts = {s: 0 for s, _l in StaffDay.Status.choices}
    for d in days:
        counts[d.status] = counts.get(d.status, 0) + 1
    counts["early"] = sum(1 for d in days if d.early_left)
    return counts


def bonus_status(employee, today=None):
    """The attendance bonus (R25-3): whether the person's designation gets it, whether this month is still clean (no
    absence, no half day so far), and the bonus on the last finalised payslip."""
    from apps.payroll.models import PayrollRules, PayrollRun, Payslip
    from apps.payroll.services import bonus_applies

    today = today or timezone.localdate()
    rules = PayrollRules.objects.filter(branch_id=employee.branch_id).first()
    applies = bool(rules and bonus_applies(rules, employee))
    first, _last = month_bounds(today.replace(day=1))
    so_far = StaffDay.objects.filter(employee=employee, date__gte=first, date__lte=today)
    absent = so_far.filter(status=StaffDay.Status.ABSENT).count()
    half = so_far.filter(status=StaffDay.Status.HALF_DAY).count()
    last = (
        Payslip.objects.filter(employee=employee, run__status=PayrollRun.Status.FINAL)
        .select_related("run")
        .order_by("-run__month")
        .first()
    )
    return {
        "applies": applies,
        "days": rules.bonus_days if rules else 0,
        "on_track": applies and not absent and not half,
        "absent": absent,
        "half": half,
        "last": last,
    }


def class_sections(employee):
    """Sections this person is class teacher of (by the staff record, or by the login — older data)."""
    from apps.academics.models import Section

    who = Q(class_teacher_staff=employee)
    if employee.user_id:
        who |= Q(class_teacher_id=employee.user_id)
    return list(
        Section.objects.filter(who, branch_id=employee.branch_id, is_active=True, session__is_current=True)
        .select_related("class_level", "session")
        .order_by("class_level__sort_order", "name")
    )


def subject_links(employee):
    """(section, subject) pairs this person teaches this session."""
    from apps.academics.models import SectionSubject

    who = Q(teacher_staff=employee)
    if employee.user_id:
        who |= Q(teacher_id=employee.user_id)
    return list(
        SectionSubject.objects.filter(
            who, branch_id=employee.branch_id, section__is_active=True, section__session__is_current=True
        )
        .select_related("section__class_level", "subject")
        .order_by("section__class_level__sort_order", "section__name", "subject__name")
    )


def lectures_on(employee, day):
    """Today's lectures from the timetable (R25-5): [{"from", "to", "section", "subject", "period"}] by time."""
    from apps.academics import timetable as T
    from apps.organisation.models import AcademicSession, Branch

    session = AcademicSession.objects.filter(is_current=True).first()
    if session is None:
        return []
    grid = T.teacher_grid(Branch.objects.get(pk=employee.branch_id), session, employee)
    weekday = day.weekday()
    out = []
    for row in grid["rows"]:
        for (d, _label), cell in zip(grid["days"], row["cells"], strict=False):
            if d != weekday:
                continue
            for entry in cell:
                out.append(
                    {
                        "from": row["period"].starts_at,
                        "to": row["period"].ends_at,
                        "period": row["period"],
                        "section": entry.section,
                        "subject": entry.subject,
                    }
                )
    return sorted(out, key=lambda x: (x["from"], x["section"].name))


def mark_now(lectures, now=None):
    """Today's lectures with "now" on the one going on and "next" on the one after (R33)."""
    now = now or timezone.localtime().time()
    found_next = False
    for item in lectures:
        item["now"] = item["from"] <= now < item["to"]
        item["next"] = not item["now"] and not found_next and item["from"] > now
        found_next = found_next or item["next"]
    return lectures


def week(employee):
    """[(weekday number, day name, [lectures])] for each school day of the week (R57-4: empty days too, so each day
    has its button)."""
    from apps.academics import timetable as T
    from apps.organisation.models import AcademicSession, Branch

    session = AcademicSession.objects.filter(is_current=True).first()
    if session is None:
        return []
    grid = T.teacher_grid(Branch.objects.get(pk=employee.branch_id), session, employee)
    out = []
    for i, (d, label) in enumerate(grid["days"]):
        items = []
        for row in grid["rows"]:
            for entry in row["cells"][i]:
                items.append({"from": row["period"].starts_at, "to": row["period"].ends_at, "section": entry.section,
                              "subject": entry.subject})  # fmt: skip
        out.append((d, label, sorted(items, key=lambda x: x["from"])))
    return out if any(items for _d, _l, items in out) else []


def week_ahead(employee, today=None, days=7):
    """R79 (lead, 15 Dec 2026): "My week" is the next 7 school days from today, with dates, each day as on Today —
    lectures, substitute lectures given in advance, breaks and free time, with minutes. Holidays show as such."""
    from apps.academics import substitutes as SUB
    from apps.attendance.services import student_holiday

    today = today or timezone.localdate()
    out, day = [], today
    while len(out) < days:
        if day.weekday() < 5:  # Monday–Friday, as the timetable's day view (my_day)
            holiday = student_holiday(day, employee.branch_id)
            plan = {"rows": [], "lectures": 0, "subs": 0, "free": 0} if holiday else SUB.my_day(employee, day)
            out.append({"date": day, "holiday": holiday, **plan})
        day += dt.timedelta(days=1)
    return out if any(d["rows"] for d in out) else []


def may_mark(employee, user, section, day):
    """The class teacher marks her own class, today, on a school day (R25-6)."""
    from apps.attendance.services import is_school_day

    if day != timezone.localdate():
        return False
    if section.class_teacher_staff_id != employee.id and section.class_teacher_id != user.id:
        return False
    if section.session_id and not (section.session.starts_on <= day <= section.session.ends_on):
        return False
    return is_school_day(section.class_level, day, section.branch_id)


# --- R74 (lead, 15 Dec 2026): notices (substitute lectures) ------------------------------------------------------


def _text(notice):
    from django.utils.translation import get_language

    if get_language() == "ur" and notice.title_ur:
        return notice.title_ur, notice.body_ur or notice.body
    return notice.title, notice.body


def open_notices(employee, today):
    """Notices not yet marked seen, about today or later (older ones no longer matter)."""
    from apps.hr.models import StaffNotice

    out = []
    for n in StaffNotice.objects.filter(employee=employee, seen_at__isnull=True, date__gte=today).order_by(
        "created_at"
    ):
        n.show_title, n.show_body = _text(n)
        out.append(n)
    return out


def mark_seen(employee, notice_id):
    from apps.academics.models import Substitution
    from apps.hr.models import StaffNotice

    now = timezone.now()
    notice = StaffNotice.objects.filter(pk=notice_id, employee=employee).first()
    if notice is None:
        return
    StaffNotice.objects.filter(pk=notice.pk).update(seen_at=now, delivered_at=notice.delivered_at or now)
    if notice.kind == "substitute":
        Substitution.objects.filter(substitute=employee, date=notice.date, seen_at__isnull=True).update(seen_at=now)


def take_new_notices(employee):
    """The notices the phone has not shown yet (each once), newest last."""
    from apps.hr.models import StaffNotice

    today = timezone.localdate()
    found = list(
        StaffNotice.objects.filter(employee=employee, delivered_at__isnull=True, date__gte=today).order_by("created_at")
    )
    StaffNotice.objects.filter(pk__in=[n.pk for n in found]).update(delivered_at=timezone.now())
    out = []
    for n in found:
        title, body = _text(n)
        out.append({"id": n.id, "title": title, "body": body})
    return out

"""R74 (lead, 15 Dec 2026): free periods and substitutes.

- A teacher's **free time** is a lecture period of their own bell times on that day with no lecture for them.
- **Away** on a day: approved leave, "Absent" or "On leave" in Staff attendance (no In by the first bell + 30 minutes
  marks Absent by itself), or marked away here by the Principal, Vice Principal or Coordinator.
- For each lecture of a teacher who is away, the Principal sees the teachers **free at that time** (present, not
  away, no lecture and no other substitute then), best first, and assigns one. The substitute sees it on the staff
  app's Today screen and gets a notification (the app asks every 15 minutes).
"""

import datetime as dt
from collections import Counter, defaultdict

from django.db import transaction
from django.db.models import Q
from django.utils import timezone
from django.utils.translation import gettext as _
from django.utils.translation import override

from . import timetable as T
from .models import Period, Section, SectionSubject, Substitution, TeacherAway, TimetableEntry
from .teachers import teacher_choices

ASSIGN_PERM = "academics.assign_substitute"


def _overlap(a_start, a_end, b_start, b_end):
    return a_start < b_end and b_start < a_end


def _sections(branch, session):
    return list(Section.objects.filter(branch=branch, session=session, is_active=True).select_related("class_level"))


def _staff_by_user(branch):
    from apps.hr.models import Employee

    return {e.user_id: e for e in Employee.objects.filter(branch=branch, user__isnull=False)}


def _as_staff(teacher, by_user):
    """The lecture's teacher as a staff record (older data names a login)."""
    from apps.hr.models import Employee

    if teacher is None or isinstance(teacher, Employee):
        return teacher
    return by_user.get(teacher.id)


def day_lectures(branch, session, date):
    """Every lecture on `date` (one item per lecture; a combined lecture once, with all its sections):
    [{"entries", "entry", "sections", "subject", "teacher" (staff record or None), "starts", "ends", "period"}]."""
    if session is None or date.weekday() >= 5:
        return []
    sections = _sections(branch, session)
    teachers = T._teacher_map(sections)
    by_user = _staff_by_user(branch)
    groups = {}
    out = []
    for e in (
        TimetableEntry.objects.filter(section__in=sections, weekday=date.weekday())
        .select_related("section__class_level", "subject", "period", "teacher_staff")
        .order_by("period__starts_at", "section__class_level__sort_order", "section__name")
    ):
        if not e.period.applies_on(date.weekday()):
            continue
        if e.group and e.group in groups:
            groups[e.group]["entries"].append(e)
            groups[e.group]["sections"].append(e.section)
            continue
        item = {
            "entries": [e], "entry": e, "sections": [e.section], "subject": e.subject, "period": e.period,
            "teacher": _as_staff(T.teacher_for(e, teachers), by_user), "starts": e.period.starts_at,
            "ends": e.period.ends_at,
        }  # fmt: skip
        if e.group:
            groups[e.group] = item
        out.append(item)
    for item in out:
        item["where"] = " + ".join(f"{s.class_level.name}-{s.name}" for s in item["sections"])
    return out


def _staff_days(branch, date):
    from apps.hr.models import StaffDay

    return {d.employee_id: d for d in StaffDay.objects.filter(branch=branch, date=date).select_related("leave")}


def _approved_leave(branch, date):
    from apps.hr.models import LeaveRequest

    return {
        lr.employee_id: lr
        for lr in LeaveRequest.objects.filter(
            branch=branch, status=LeaveRequest.Status.APPROVED, starts_on__lte=date, ends_on__gte=date
        ).select_related("leave_type")
    }


def away_on(branch, date):
    """{employee id: {"employee", "kind" (leave / absent / marked), "label", "away" (TeacherAway or None)}} for
    everyone away on `date`. A teacher marked away by hand keeps that, even after an In."""
    from apps.hr.models import Employee, StaffDay

    out = {}
    days = _staff_days(branch, date)
    leaves = _approved_leave(branch, date)
    staff = {e.id: e for e in Employee.objects.filter(branch=branch)}
    for eid, d in days.items():
        if d.status == StaffDay.Status.ABSENT:
            out[eid] = {"kind": "absent", "label": d.note or _("Absent"), "away": None}
        elif d.status == StaffDay.Status.LEAVE:
            lr = d.leave or leaves.get(eid)
            out[eid] = {"kind": "leave", "label": _("%(t)s · approved") % {"t": lr.leave_type} if lr else _("On leave"),
                        "away": None}  # fmt: skip
    for eid, lr in leaves.items():
        day = days.get(eid)
        if eid not in out and not (day and day.first_in):  # leave, unless they came in after all
            out[eid] = {"kind": "leave", "label": _("%(t)s · approved") % {"t": lr.leave_type}, "away": None}
    for a in TeacherAway.objects.filter(branch=branch, date=date, is_cancelled=False):
        times = ""
        if a.from_time or a.to_time:
            times = " · " + "–".join(t.strftime("%H:%M") for t in (a.from_time, a.to_time) if t)
        out[a.employee_id] = {"kind": "marked", "label": f"{a.get_reason_display()}{times}", "away": a,
                              "note": a.note}  # fmt: skip
    for eid in list(out):
        if eid not in staff:
            out.pop(eid)
            continue
        out[eid]["employee"] = staff[eid]
    return out


def is_away(info, starts, ends):
    """Whether someone in away_on() is away at that time (a teacher marked away for some lectures only is away only
    then)."""
    if info is None:
        return False
    away = info.get("away")
    return away.covers(starts, ends) if away is not None else True


def _subs_on(branch, date):
    return list(
        Substitution.objects.filter(branch=branch, date=date)
        .select_related("entry__period", "entry__section__class_level", "entry__subject", "substitute", "absent")
    )  # fmt: skip


def board(branch, session, date):
    """The Substitutes page for one day: the teachers away with their lectures, each lecture with its substitute
    (or the free teachers to choose from), and the counts."""
    lectures = day_lectures(branch, session, date)
    away = away_on(branch, date)
    subs = _subs_on(branch, date)
    sub_by_entry = {s.entry_id: s for s in subs}
    by_teacher = defaultdict(list)
    for item in lectures:
        t = item["teacher"]
        if t is not None and is_away(away.get(t.id), item["starts"], item["ends"]):
            item["sub"] = next((sub_by_entry[e.id] for e in item["entries"] if e.id in sub_by_entry), None)
            by_teacher[t.id].append(item)
    ctx = _Context(branch, session, date, lectures, away, subs)
    people = []
    for eid, info in away.items():
        items = by_teacher.get(eid, [])
        if not items and info["employee"].staff_type not in ("teaching", "hifz"):
            continue  # only teachers matter here
        for item in items:
            if not (item["sub"] and item["sub"].covered):
                item["candidates"] = ctx.candidates(item)
        covered = sum(1 for i in items if i["sub"] and i["sub"].covered)
        people.append({**info, "lectures": items, "covered": covered, "total": len(items),
                       "pct": round(100 * covered / len(items)) if items else 100})  # fmt: skip
    people.sort(key=lambda p: (p["total"] == p["covered"], p["employee"].full_name))
    total = sum(p["total"] for p in people)
    covered = sum(p["covered"] for p in people)
    return {
        "people": people, "away_count": len(people), "total": total, "covered": covered, "open": total - covered,
        "lectures": lectures,
    }  # fmt: skip


class _Context:
    """What the suggestions need, read once for the day."""

    def __init__(self, branch, session, date, lectures, away, subs):
        self.date = date
        self.away = away
        self.lectures = lectures
        self.subs = subs
        self.staff = list(teacher_choices(branch))
        self.busy = defaultdict(list)  # employee id → [(starts, ends)] of own lectures
        for item in lectures:
            if item["teacher"] is not None:
                self.busy[item["teacher"].id].append((item["starts"], item["ends"]))
        self.sub_times = defaultdict(list)
        for s in subs:
            if s.substitute_id:
                self.sub_times[s.substitute_id].append((s.entry.period.starts_at, s.entry.period.ends_at))
        self.today_count = Counter(i["teacher"].id for i in lectures if i["teacher"] is not None)
        self.subs_today = Counter(s.substitute_id for s in {s.entry.group or s.id: s for s in subs}.values()
                                  if s.substitute_id)  # fmt: skip
        monday = date - dt.timedelta(days=date.weekday())
        week = Substitution.objects.filter(branch=branch, date__gte=monday, date__lte=monday + dt.timedelta(days=6),
                                           substitute__isnull=False)  # fmt: skip
        self.subs_week = Counter(s.substitute_id for s in {(s.date, s.entry.group or s.entry_id): s for s in
                                                           week.select_related("entry")}.values())  # fmt: skip
        self.teaches = defaultdict(set)  # employee id → {(section id, subject id)}
        by_user = _staff_by_user(branch)
        for link in SectionSubject.objects.filter(branch=branch, section__session=session).select_related(
            "teacher", "teacher_staff"
        ):
            t = _as_staff(link.teacher_staff or link.teacher, by_user)
            if t is not None:
                self.teaches[t.id].add((link.section_id, link.subject_id))
        self.class_teacher = defaultdict(set)
        for s in Section.objects.filter(branch=branch, session=session, is_active=True):
            t = _as_staff(s.class_teacher_staff or s.class_teacher, by_user) if (
                s.class_teacher_staff_id or s.class_teacher_id) else None  # fmt: skip
            if t is not None:
                self.class_teacher[t.id].add(s.id)

    def free_at(self, starts, ends, exclude=()):
        """The teachers free at that time: not away, no lecture and no substitute lecture then."""
        out = []
        for t in self.staff:
            if t.id in exclude or is_away(self.away.get(t.id), starts, ends):
                continue
            if any(_overlap(a, b, starts, ends) for a, b in self.busy[t.id] + self.sub_times[t.id]):
                continue
            out.append(t)
        return out

    def describe(self, t, item):
        section_ids = {s.id for s in item["sections"]}
        pairs = self.teaches[t.id]
        teaches_class = any(sid in section_ids for sid, _sub in pairs) or bool(self.class_teacher[t.id] & section_ids)
        teaches_subject = any(sub == item["subject"].id for _sid, sub in pairs)
        bits = []
        if teaches_class:
            bits.append(_("teaches %(c)s") % {"c": item["where"]})
        elif teaches_subject:
            bits.append(_("%(s)s teacher") % {"s": item["subject"].name})
        bits.append(_("%(n)s lectures today") % {"n": self.today_count[t.id]})
        bits.append(_("%(n)s substitutes this week") % {"n": self.subs_week[t.id]})
        rank = (
            self.subs_today[t.id] > 0,  # share them out: someone with no substitute yet today first
            0 if teaches_class else 1 if teaches_subject else 2,
            self.today_count[t.id] + self.subs_today[t.id],
            self.subs_week[t.id],
            t.full_name,
        )
        return {"teacher": t, "text": " · ".join(bits), "rank": rank}

    def candidates(self, item):
        absent = item["teacher"].id if item["teacher"] else None
        free = [self.describe(t, item) for t in self.free_at(item["starts"], item["ends"], exclude={absent})]
        free.sort(key=lambda c: c["rank"])
        if free:
            free[0]["best"] = True
        return free


def busy_teachers(branch, session, date, item):
    """For "Pick a busy teacher": everyone not away at that time, with what they teach then."""
    lectures = day_lectures(branch, session, date)
    away = away_on(branch, date)
    doing = {}
    for other in lectures:
        if other["teacher"] is not None and _overlap(other["starts"], other["ends"], item["starts"], item["ends"]):
            doing.setdefault(other["teacher"].id, other["where"])
    out = []
    for t in teacher_choices(branch):
        if is_away(away.get(t.id), item["starts"], item["ends"]) or (item["teacher"] and t.id == item["teacher"].id):
            continue
        out.append({"teacher": t, "doing": doing.get(t.id, "")})
    return out


def find_lecture(branch, session, date, entry_id):
    for item in day_lectures(branch, session, date):
        if any(e.id == entry_id for e in item["entries"]):
            return item
    return None


def _time_text(item):
    return f"{item['starts']:%H:%M}–{item['ends']:%H:%M}"


def _notice(substitute, date, item, absent, removed=False):
    """A notice for the staff app (in English and Urdu; the app shows the person's language)."""
    from apps.hr.models import StaffNotice

    texts = {}
    for lang in ("en", "ur"):
        with override(lang):
            if removed:
                title = _("Substitute lecture removed")
                body = _("%(time)s · %(where)s · %(subject)s is no longer yours on %(day)s.") % {
                    "time": _time_text(item), "where": item["where"], "subject": item["subject"].name,
                    "day": date.strftime("%d %b"),
                }  # fmt: skip
            else:
                title = _("Substitute lecture today") if date == timezone.localdate() else _(
                    "Substitute lecture on %(day)s") % {"day": date.strftime("%a %d %b")}  # fmt: skip
                body = _("%(time)s · %(where)s · %(subject)s. In place of %(name)s.") % {
                    "time": _time_text(item), "where": item["where"], "subject": item["subject"].name,
                    "name": absent.full_name,
                }  # fmt: skip
            texts[lang] = (str(title)[:120], str(body)[:300])
    StaffNotice.objects.create(
        branch_id=substitute.branch_id, employee=substitute, date=date,
        kind="substitute_removed" if removed else "substitute",
        title=texts["en"][0], body=texts["en"][1], title_ur=texts["ur"][0], body_ur=texts["ur"][1],
    )  # fmt: skip


@transaction.atomic
def assign(branch, session, date, entry_id, substitute, user, note=""):
    """Gives the lecture (all sections of a combined lecture) to `substitute` (None with a note = covered another
    way; None without a note = not covered). The new substitute gets a notice; one taken off gets one too."""
    item = find_lecture(branch, session, date, entry_id)
    if item is None or item["teacher"] is None:
        raise ValueError(_("This lecture is not on the timetable that day."))
    old = Substitution.objects.filter(entry__in=item["entries"], date=date).select_related("substitute").first()
    previous = old.substitute if old else None
    now = timezone.now()
    for e in item["entries"]:
        row = Substitution.objects.filter(entry=e, date=date).first() or Substitution(
            branch_id=branch.id, entry=e, date=date, absent=item["teacher"], assigned_by=user
        )
        changed = row.substitute_id != (substitute.id if substitute else None)
        row.absent = item["teacher"]
        row.substitute = substitute
        row.note = (note or "")[:120]
        row.assigned_by = user
        if changed:
            row.assigned_at = now if substitute else None
            row.seen_at = None
        row.save()
    if previous and (substitute is None or previous.id != substitute.id):
        _notice(previous, date, item, item["teacher"], removed=True)
    if substitute and (previous is None or previous.id != substitute.id):
        _notice(substitute, date, item, item["teacher"])
    return item


def assign_best(branch, session, date, user, employee_id=None):
    """ "Assign all ★ suggestions": each lecture still without a teacher gets its best free teacher, one by one (so
    nobody is given two lectures at the same time). Returns how many were assigned."""
    done = 0
    for _round in range(200):
        data = board(branch, session, date)
        todo = [i for p in data["people"] if employee_id is None or p["employee"].id == employee_id
                for i in p["lectures"] if not (i["sub"] and i["sub"].covered) and i.get("candidates")]  # fmt: skip
        if not todo:
            break
        item = todo[0]
        assign(branch, session, date, item["entry"].id, item["candidates"][0]["teacher"], user)
        done += 1
    return done


def mark_away(branch, date, employee, reason, user, note="", from_time=None, to_time=None):
    away, _created = TeacherAway.objects.update_or_create(
        employee=employee, date=date,
        defaults={"branch_id": branch.id, "reason": reason, "note": (note or "")[:120], "from_time": from_time,
                  "to_time": to_time, "is_cancelled": False, "created_by": user},
    )  # fmt: skip
    return away


def unmark_away(branch, date, employee):
    TeacherAway.objects.filter(branch=branch, employee=employee, date=date).update(is_cancelled=True)


# --- the teacher's own day (staff app Today, teacher timetable) ------------------------------------------------------


def home_bell_set(employee, session=None):
    """The bell times a teacher follows: those of the sections they teach most (their class's when they are a class
    teacher and teach nowhere else)."""
    from django.db.models import Count

    session_q = Q(section__session=session) if session else Q(section__session__is_current=True)
    who = Q(teacher_staff=employee)
    if employee.user_id:
        who |= Q(teacher_id=employee.user_id)
    links = SectionSubject.objects.filter(who, session_q, section__is_active=True, branch_id=employee.branch_id)
    counts = Counter()
    for row in (
        TimetableEntry.objects.filter(
            Q(teacher_staff=employee) | Q(section_id__in=links.values("section_id")), session_q, section__is_active=True
        )
        .values("section_id")
        .annotate(n=Count("id"))
    ):
        counts[row["section_id"]] += row["n"]
    section = None
    if counts:
        section = Section.objects.filter(pk=counts.most_common(1)[0][0]).select_related("class_level").first()
    if section is None:
        q = Q(class_teacher_staff=employee) | (Q(class_teacher_id=employee.user_id) if employee.user_id else Q())
        section = Section.objects.filter(q, is_active=True, session__is_current=True).select_related(
            "class_level").first()  # fmt: skip
    return (T.bell_set_for(section), section) if section else (None, None)


def first_bell(employee, date):
    """The first bell of the day (e.g. Assembly) for this staff member: their own bell times when they teach, else
    the earliest first bell of their campus (or the branch). None when no bell rings that day."""
    from .models import BellSet

    weekday = date.weekday()
    if weekday >= 5:
        return None
    bell, _section = home_bell_set(employee) if employee.staff_type in ("teaching", "hifz") else (None, None)
    sets = [bell] if bell is not None else [
        b for b in BellSet.objects.filter(branch_id=employee.branch_id)
        if not b.campus_id or not employee.campus_id or b.campus_id == employee.campus_id
    ]  # fmt: skip
    starts = [p.starts_at for p in Period.objects.filter(bell_set__in=sets) if p.applies_on(weekday)]
    if not starts and bell is None:
        starts = [p.starts_at for p in Period.objects.filter(branch_id=employee.branch_id, bell_set__isnull=True)
                  if p.applies_on(weekday)]  # fmt: skip
    return min(starts) if starts else None


def my_day(employee, date, now=None):
    """The teacher's day for the staff app (R74): lectures, substitute lectures (highlighted), breaks and free time,
    in time order. Each row: {"kind": lecture / sub / break / free, "from", "to", "minutes", …}."""
    from apps.organisation.models import AcademicSession

    session = AcademicSession.objects.filter(is_current=True).first()
    if session is None or date.weekday() >= 5:
        return {"rows": [], "lectures": 0, "subs": 0, "free": 0}
    from apps.organisation.models import Branch

    branch = Branch.objects.get(pk=employee.branch_id)
    lectures = [i for i in day_lectures(branch, session, date) if i["teacher"] and i["teacher"].id == employee.id]
    subs = list(
        Substitution.objects.filter(substitute=employee, date=date)
        .select_related("entry__period", "entry__section__class_level", "entry__subject", "absent")
        .order_by("entry__period__starts_at")
    )
    my_subs = {}
    for s in subs:  # a combined lecture once
        key = s.entry.group or s.entry_id
        if key in my_subs:
            my_subs[key]["where"] += f" + {s.entry.section.class_level.name} · {s.entry.section.name}"
            continue
        my_subs[key] = {"kind": "sub", "from": s.entry.period.starts_at, "to": s.entry.period.ends_at, "sub": s,
                        "subject": s.entry.subject, "absent": s.absent,
                        "where": f"{s.entry.section.class_level.name} · {s.entry.section.name}"}  # fmt: skip
    covered_by = {}
    for s in Substitution.objects.filter(absent=employee, date=date).select_related("substitute"):
        covered_by[s.entry_id] = s
    rows = []
    for item in lectures:
        cover = next((covered_by[e.id] for e in item["entries"] if e.id in covered_by), None)
        rows.append({"kind": "lecture", "from": item["starts"], "to": item["ends"], "subject": item["subject"],
                     "sections": item["sections"], "where": " + ".join(f"{s.class_level.name} · {s.name}"
                                                                       for s in item["sections"]),
                     "cover": cover})  # fmt: skip
    rows += list(my_subs.values())
    bell, _section = home_bell_set(employee, session)
    taken = [(r["from"], r["to"]) for r in rows]
    if bell is not None:
        for p in sorted(Period.objects.filter(bell_set=bell), key=lambda p: (p.starts_at, p.number)):
            if not p.applies_on(date.weekday()) or any(_overlap(a, b, p.starts_at, p.ends_at) for a, b in taken):
                continue
            if p.is_break:
                rows.append({"kind": "break", "from": p.starts_at, "to": p.ends_at, "period": p})
            else:
                rows.append({"kind": "free", "from": p.starts_at, "to": p.ends_at})
    else:  # no bell times known: the gaps between lectures are free time
        busy = sorted(taken)
        for (_a, end), (start, _b) in zip(busy, busy[1:], strict=False):
            if start > end:
                rows.append({"kind": "free", "from": end, "to": start})
    rows.sort(key=lambda r: (r["from"], r["to"]))
    for r in rows:
        r["minutes"] = int(
            (dt.datetime.combine(date, r["to"]) - dt.datetime.combine(date, r["from"])).total_seconds() // 60
        )
    if date == timezone.localdate():
        now = now or timezone.localtime().time()
        found_next = False
        for r in rows:
            r["now"] = r["from"] <= now < r["to"] and r["kind"] in ("lecture", "sub", "free")
            r["next"] = not found_next and r["from"] > now and r["kind"] in ("lecture", "sub")
            found_next = found_next or r["next"]
    starts = [r["from"] for r in rows]
    ends = [r["to"] for r in rows]
    return {
        "rows": rows,
        "lectures": sum(1 for r in rows if r["kind"] == "lecture"),
        "subs": sum(1 for r in rows if r["kind"] == "sub"),
        "free": sum(1 for r in rows if r["kind"] == "free"),
        "starts": min(starts) if starts else None,
        "ends": max(ends) if ends else None,
    }

"""Subject teachers and the class timetable (M7).

A cell of a timetable holds only the subject; its teacher is the section's teacher for that subject. A teacher
cannot be in two classes in the same period: saving a timetable that would do that is refused, and a clash
caused later (by changing a subject's teacher) is shown on the timetable pages."""

from collections import defaultdict

from django.db import transaction
from django.utils.translation import gettext as _

from apps.core.models import AuditEvent

from .models import WEEKDAYS, CurriculumSubject, Period, SectionSubject, TimetableEntry
from .teachers import teacher_key, teacher_name


def teachers_of(branch):
    """The choices for a class or subject teacher: the branch's teachers and Qaris from the staff records, with or
    without a login (R17-8)."""
    from .teachers import teacher_choices

    return teacher_choices(branch)


def subjects_of(section):
    """The class's subjects (curriculum order) plus any other subject already given to the section,
    with the teacher of each: [(subject, teacher or None)]."""
    from .teachers import teacher_of

    assigned = {s.subject_id: s for s in section.subject_teachers.select_related("subject", "teacher", "teacher_staff")}
    rows = []
    for cs in CurriculumSubject.objects.filter(class_level=section.class_level).select_related("subject"):
        ss = assigned.pop(cs.subject_id, None)
        rows.append((cs.subject, teacher_of(ss)))
    rows += [(ss.subject, teacher_of(ss)) for ss in assigned.values()]
    return rows


@transaction.atomic
def save_subject_teachers(section, teachers, user):
    """`teachers` = {subject: staff record or None}. Records only what changed; the login follows the staff record."""
    current = {s.subject_id: s for s in section.subject_teachers.all()}
    changes = {}
    for subject, teacher in teachers.items():
        ss = current.get(subject.id)
        old = (ss.teacher_staff_id, None if ss.teacher_staff_id else ss.teacher_id) if ss else (None, None)
        new = (teacher.id if teacher else None, None)
        if ss and old[1] and teacher is not None and teacher.user_id == old[1]:
            old = new  # the same person, chosen before by their login
        if old == new:
            continue
        login = teacher.user if teacher is not None and teacher.user_id else None
        if ss:
            ss.teacher_staff, ss.teacher = teacher, login
            ss.save(update_fields=["teacher_staff", "teacher", "updated_at"])
        else:
            SectionSubject.objects.create(
                branch_id=section.branch_id, section=section, subject=subject, teacher_staff=teacher, teacher=login
            )
        changes[subject.name] = {"from": old[0] or old[1], "to": new[0]}
    if changes:
        AuditEvent.objects.create(
            actor=user,
            action=AuditEvent.Action.UPDATE,
            model_label="academics.SectionSubject",
            object_id=str(section.pk),
            object_repr=f"{section} subject teachers"[:255],
            branch_id=section.branch_id,
            changes=changes,
        )
    return changes


def days_of(section):
    return [d for d in WEEKDAYS if d[0] < 5 or section.class_level.attends_on_saturday]


def _teacher_map(sections):
    """{(section_id, subject_id): teacher}"""
    from django.db.models import Q

    from .teachers import teacher_of

    return {
        (s.section_id, s.subject_id): teacher_of(s)
        for s in SectionSubject.objects.filter(section__in=sections)
        .filter(Q(teacher__isnull=False) | Q(teacher_staff__isnull=False))
        .select_related("teacher", "teacher_staff")
    }


def teacher_for(entry, teachers):
    """The lecture's teacher (R41): the one chosen for this lecture, otherwise the section's subject teacher."""
    if entry.teacher_staff_id:
        return entry.teacher_staff
    return teachers.get((entry.section_id, entry.subject_id))


def bell_set_for(section):
    """The bell-time set that fits the section most closely (R18-3): its campus before "every campus", boys or
    girls before both (R41), then the narrowest range of classes. None when no set covers it."""
    from .models import BellSet

    sets = [
        b
        for b in BellSet.objects.filter(branch_id=section.branch_id).select_related("from_level", "to_level")
        if b.covers(section)
    ]
    if not sets:
        return None
    return min(sets, key=lambda b: (0 if b.campus_id else 1, 0 if b.gender_group else 1, b.width, b.name))


def periods_for(section, weekday=None):
    """The section's periods and breaks; with `weekday`, only those rung that day (R41), by time."""
    bell = bell_set_for(section)
    if bell is not None:
        periods = list(Period.objects.filter(bell_set=bell))
    else:
        # periods kept outside any set (older data) are the branch's general bell times
        periods = list(Period.objects.filter(branch_id=section.branch_id, bell_set__isnull=True))
    if weekday is not None:
        periods = [p for p in periods if p.applies_on(weekday)]
    return sorted(periods, key=lambda p: (p.starts_at, p.number))


def _overlap(a, b):
    return a.starts_at < b.ends_at and b.starts_at < a.ends_at


def _day_plan(periods):
    """Split one day's periods into (before the first lecture, {n: lecture n}, {n: breaks after lecture n}, after)."""
    before, lectures, after_n = [], {}, defaultdict(list)
    n = 0
    for p in periods:
        if p.is_break:
            (after_n[n] if n else before).append(p)
        else:
            n += 1
            lectures[n] = p
    last = after_n.pop(n, []) if n else []
    return before, lectures, after_n, last


def grid(section):
    """The section's week laid out like the school's paper timetable (R41): lecture 1, 2, 3 … down the side and the
    days across, each day with its own bell times (Friday is shorter). Breaks sit between the lectures they follow.
    Rows: {"kind": "lecture" | "band", "number", "cells": [{"day", "period", "entry", "teacher", "default_teacher",
    "span"}]}; band cells of the same period on neighbouring days are joined (span)."""
    days = days_of(section)
    plans = {d: _day_plan(periods_for(section, d)) for d, _label in days}
    entries = {
        (e.weekday, e.period_id): e for e in section.timetable.select_related("subject", "period", "teacher_staff")
    }
    teachers = _teacher_map([section])
    rows = []

    def band_rows(pick):
        depth = max((len(pick(plans[d])) for d, _l in days), default=0)
        for i in range(depth):
            cells = []
            for d, _l in days:
                items = pick(plans[d])
                cells.append({"day": d, "period": items[i] if i < len(items) else None, "span": 1})
            joined = []
            for c in cells:  # join the same break on neighbouring days
                if (
                    joined
                    and c["period"] is not None
                    and joined[-1]["period"] is not None
                    and (joined[-1]["period"].id == c["period"].id)
                ):
                    joined[-1]["span"] += 1
                elif joined and c["period"] is None and joined[-1]["period"] is None:
                    joined[-1]["span"] += 1
                else:
                    joined.append(c)
            rows.append({"kind": "band", "cells": joined})

    band_rows(lambda plan: plan[0])
    most = max((len(plans[d][1]) for d, _l in days), default=0)
    for n in range(1, most + 1):
        cells = []
        for d, _l in days:
            p = plans[d][1].get(n)
            e = entries.get((d, p.id)) if p else None
            cells.append({
                "day": d, "period": p, "entry": e, "span": 1,
                "teacher": teacher_for(e, teachers) if e else None,
                "default_teacher": teachers.get((section.id, e.subject_id)) if e else None,
            })  # fmt: skip
        rows.append({"kind": "lecture", "number": n, "cells": cells})
        band_rows(lambda plan, n=n: plan[2].get(n, []))
    band_rows(lambda plan: plan[3])
    periods = periods_for(section)
    return {"days": days, "rows": rows, "periods": periods, "lectures": most}


def clashes(branch, session):
    """Teachers placed in two classes at the same time — by the real clock times, since classes may follow different
    bell-time sets (R18-3): [(teacher, day label, period, [entries])]."""
    from .models import Section

    sections = Section.objects.filter(branch=branch, session=session)
    teachers = _teacher_map(sections)
    by_teacher_day = defaultdict(list)
    for e in TimetableEntry.objects.filter(section__in=sections).select_related(
        "section__class_level", "period", "subject", "teacher_staff"
    ):
        t = teacher_for(e, teachers)
        if t:
            by_teacher_day[(teacher_key(t), e.weekday)].append((t, e))
    days = dict(WEEKDAYS)
    out = []
    for (_key, day), items in by_teacher_day.items():
        items.sort(key=lambda te: te[1].period.starts_at)
        group = [items[0]]
        for item in items[1:]:
            if any(_overlap(item[1].period, g[1].period) for g in group):
                group.append(item)
                continue
            if len(group) > 1:
                out.append((group[0][0], day, group))
            group = [item]
        if len(group) > 1:
            out.append((group[0][0], day, group))
    out.sort(key=lambda x: (x[1], x[2][0][1].period.starts_at))
    return [(t, days[day], group[0][1].period, [e for _t, e in group]) for t, day, group in out]


@transaction.atomic
def save_grid(section, cells, user):
    """`cells` = {(weekday, period_id): subject or (subject, teacher or None) or None}; the teacher is the staff
    record chosen for that lecture (R41), None = the section's teacher for the subject. Refuses (ValueError) a
    teacher in two places at overlapping clock times — with another class, or twice in this one; otherwise replaces
    the section's timetable."""
    from .models import Section

    teachers = _teacher_map([section])
    others = Section.objects.filter(branch_id=section.branch_id, session_id=section.session_id).exclude(pk=section.pk)
    other_teachers = _teacher_map(others)
    busy = defaultdict(list)  # (teacher, weekday) → [(period, section)] — compared by clock time (R18-3)
    for e in TimetableEntry.objects.filter(section__in=others).select_related(
        "section__class_level", "period", "teacher_staff"
    ):
        t = teacher_for(e, other_teachers)
        if t:
            busy[(teacher_key(t), e.weekday)].append((e.period, e.section))
    problems = []
    days = dict(WEEKDAYS)
    allowed = {p.id: p for p in periods_for(section)}
    clean = {}
    for (day, period_id), value in cells.items():
        subject, chosen = value if isinstance(value, tuple) else (value, None)
        here = allowed.get(period_id)
        if subject is None or here is None or here.is_break or not here.applies_on(day):
            continue
        clean[(day, period_id)] = (subject, chosen)
        t = chosen or teachers.get((section.id, subject.id))
        if not t:
            continue
        mine = busy[(teacher_key(t), day)]
        other = next((sec for p, sec in mine if _overlap(here, p)), None)
        if other:
            problems.append(
                _("%(t)s already teaches %(s)s on %(d)s, %(p)s.")
                % {"t": teacher_name(t), "s": other, "d": days[day], "p": here}
            )
        mine.append((here, section))
    if problems:
        raise ValueError(problems)
    section.timetable.all().delete()
    TimetableEntry.objects.bulk_create(
        TimetableEntry(
            branch_id=section.branch_id, section=section, weekday=day, period_id=pid, subject=subject,
            teacher_staff=chosen,
        )
        for (day, pid), (subject, chosen) in clean.items()
    )  # fmt: skip
    AuditEvent.objects.create(
        actor=user,
        action=AuditEvent.Action.UPDATE,
        model_label="academics.TimetableEntry",
        object_id=str(section.pk),
        object_repr=f"{section} timetable"[:255],
        branch_id=section.branch_id,
        changes={"cells": len(clean), "own_teacher": sum(1 for _s, c in clean.values() if c)},
    )


def teacher_grid(branch, session, teacher):
    """The teacher's week: each period and day with the class and subject they teach — their subjects' lectures,
    less those given to someone else, plus lectures given to them (R41)."""
    from django.db.models import Q

    from apps.hr.models import Employee

    is_staff = isinstance(teacher, Employee)
    who = Q(teacher_staff=teacher) if is_staff else Q(teacher=teacher)
    if is_staff and teacher.user_id:
        who |= Q(teacher_id=teacher.user_id)
    assigned = SectionSubject.objects.filter(who, branch=branch, section__session=session, section__is_active=True)
    pairs = set(assigned.values_list("section_id", "subject_id"))
    if is_staff:
        given = Q(teacher_staff=teacher)
    else:
        given = Q(teacher_staff__user=teacher)
    entries_q = TimetableEntry.objects.filter(
        Q(section_id__in={s for s, _sub in pairs}) | (given & Q(section__session=session, section__is_active=True)),
        section__branch=branch,
    ).select_related("section__class_level", "subject", "period", "teacher_staff")
    entries = defaultdict(list)
    slots = {}
    mine_ids = {teacher.id} if is_staff else set()
    for e in entries_q:
        if e.teacher_staff_id:
            ok = e.teacher_staff_id in mine_ids or (not is_staff and e.teacher_staff.user_id == teacher.id)
        else:
            ok = (e.section_id, e.subject_id) in pairs
        if ok:
            key = (e.period.starts_at, e.period.ends_at)  # the teacher's own times, across bell-time sets (R18-3)
            slots.setdefault(key, e.period)
            entries[(e.weekday, key)].append(e)
    periods = [slots[k] for k in sorted(slots)]
    days = [d for d in WEEKDAYS if d[0] < 5 or any(day == 5 for day, _p in entries)]
    rows = [{"period": slots[k], "cells": [entries.get((d, k), []) for d, _l in days]} for k in sorted(slots)]
    count = sum(len(v) for v in entries.values())
    return {"days": days, "rows": rows, "periods": periods, "count": count, "pairs": len(pairs)}

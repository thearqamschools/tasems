"""Subject teachers and the class timetable (M7).

A cell of a timetable holds only the subject; its teacher is the section's teacher for that subject. A teacher
cannot be in two classes in the same period: saving a timetable that would do that is refused, and a clash
caused later (by changing a subject's teacher) is shown on the timetable pages."""

import uuid
from collections import defaultdict

from django.db import transaction
from django.utils.translation import gettext as _

from apps.core.models import AuditEvent

from .models import WEEKDAYS, CurriculumSubject, Period, SectionSubject, TimetableEntry
from .teachers import teacher_key, teacher_name  # noqa: F401 — teacher_key is used by the views too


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


def save_periods_week(section, values):
    """R60: lectures a week wanted for each subject, {subject: "5" or ""}; empty = not set."""
    current = {s.subject_id: s for s in section.subject_teachers.all()}
    for subject, text in values.items():
        text = str(text or "").strip()
        value = int(text) if text.isdigit() and 0 < int(text) < 50 else None
        ss = current.get(subject.id)
        if ss is None:
            if value is None:
                continue
            ss = SectionSubject(branch_id=section.branch_id, section=section, subject=subject)
        if ss.pk and ss.periods_week == value:
            continue
        ss.periods_week = value
        ss.save()


def days_of(section):
    """Monday to Friday. R62 (lead, 11 Dec 2026): Saturday is off, so the timetable never shows it."""
    return [d for d in WEEKDAYS if d[0] < 5]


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


NO_TEACHER = "none"  # R70-B: the teacher list's "— No teacher for now —"


def teacher_for(entry, teachers):
    """The lecture's teacher (R41): the one chosen for this lecture, otherwise the section's subject teacher. R70-B:
    none while the lecture is set to "No teacher for now"."""
    if getattr(entry, "no_teacher", False):
        return None
    if entry.teacher_staff_id:
        return entry.teacher_staff
    return teachers.get((entry.section_id, entry.subject_id))


def combine_candidates(section):
    """R70-C: the sections a lecture of `section` can be combined with — the other open sections of the same class
    this session in this branch."""
    from .models import Section

    return list(
        Section.objects.filter(
            branch_id=section.branch_id, session_id=section.session_id, class_level_id=section.class_level_id,
            is_active=True,
        ).exclude(pk=section.pk).select_related("class_level")
    )  # fmt: skip


def partners(entries):
    """R70-C: {group id: [sections, in class order]} for the combined lectures among `entries`."""
    groups = {e.group for e in entries if e.group}
    out = defaultdict(list)
    if groups:
        for e in TimetableEntry.objects.filter(group__in=groups).select_related("section__class_level"):
            if e.section not in out[e.group]:
                out[e.group].append(e.section)
        for secs in out.values():
            secs.sort(key=lambda s: (s.class_level.sort_order, s.name))
    return out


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


def _slot_text(period, lecture_no):
    """'Period 1 (09:00–09:35)' with the lecture number the grid shows; a named row keeps its name."""
    n = lecture_no.get(period.id)
    name = str(period.kind_name) if period.is_break else (_("Period %(n)s") % {"n": n} if n else "")
    return f"{name} ({period.starts_at:%H:%M}–{period.ends_at:%H:%M})".strip()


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


def grid(section, only=None):
    """The section's week laid out like the school's paper timetable (R41): lecture 1, 2, 3 … down the side and the
    days across, each day with its own bell times (Friday is shorter). Breaks sit between the lectures they follow.
    Rows: {"kind": "lecture" | "band", "number", "cells": [{"day", "period", "entry", "teacher", "default_teacher",
    "span"}]}; band cells of the same period on neighbouring days are joined (span). `only`: just these weekdays
    (R69: the view shows Monday–Thursday and Friday as two tables)."""
    days = [d for d in days_of(section) if only is None or d[0] in only]
    plans = {d: _day_plan(periods_for(section, d)) for d, _label in days}
    entries = {
        (e.weekday, e.period_id): e for e in section.timetable.select_related("subject", "period", "teacher_staff")
    }
    together = partners(entries.values())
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
                "partners": [x for x in together.get(e.group, []) if x.id != section.id] if e and e.group else [],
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
    for key, items in by_teacher_day.items():  # R70-C: a combined lecture is one lecture, not a clash
        seen, kept = set(), []
        for t, e in items:
            if e.group and e.group in seen:
                continue
            seen.add(e.group)
            kept.append((t, e))
        by_teacher_day[key] = kept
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
def save_grid(section, cells, user, replace=False, keep_clash=False, kept_out=None):
    """`cells` = {(weekday, period_id): subject or (subject, teacher or None[, set of section ids]) or None}; the
    teacher is the staff record chosen for that lecture (R41), None = the section's teacher for the subject,
    NO_TEACHER = "No teacher for now" (R70-B). The section ids are the sections this lecture is combined with
    (R70-C): the same subject and teacher are saved in their box at that time too, and it is not a clash.
    Refuses (ValueError) a teacher in two places at overlapping clock times — with another class, or twice in this
    one; otherwise replaces the section's timetable. The ValueError carries (problems, whether every clash is with
    another class).

    R65 (lead, 11 Dec 2026): with `replace`, a clash with another class is settled by emptying that class's box (its
    lecture at that time is removed, recorded in the audit trail) and this timetable is saved. A teacher twice in this
    same class is never settled that way.

    R76-2 (lead, 15 Dec 2026): with `keep_clash`, a clash with another class is saved as it is — both lectures stay —
    and shows under Clashes until someone fixes it. The clashes kept are added to `kept_out` (a list) when given; a
    teacher twice in this same class is still refused."""
    from .models import Section

    teachers = _teacher_map([section])
    others = Section.objects.filter(branch_id=section.branch_id, session_id=section.session_id).exclude(pk=section.pk)
    other_teachers = _teacher_map(others)
    busy = defaultdict(list)  # (teacher, weekday) → [(period, section, entry)] — compared by clock time (R18-3)
    for e in TimetableEntry.objects.filter(section__in=others).select_related(
        "section__class_level", "period", "teacher_staff", "subject"
    ):
        t = teacher_for(e, other_teachers)
        if t:
            busy[(teacher_key(t), e.weekday)].append((e.period, e.section, e))
    old = {(e.weekday, e.period_id): e for e in section.timetable.all()}
    allowed = {s.id: s for s in combine_candidates(section)}
    problems = []
    here_twice = False  # a clash inside this class: Save-and-empty cannot settle it
    to_empty = []  # R65: other classes' lectures emptied when `replace`
    kept = []  # R76-2: clashes with other classes saved on purpose
    days = dict(WEEKDAYS)
    rung = {d: {p.id: p for p in periods_for(section, d)} for d, _l in WEEKDAYS if d < 5}
    # the lecture number as the grid shows it (breaks are not counted) — R64: messages said "Period 2" for lecture 1
    lecture_no = {
        d: {p.id: i for i, p in enumerate((p for p in rows.values() if not p.is_break), 1)} for d, rows in rung.items()
    }
    clean = {}
    targets = {}  # R70-C: (day, period_id) → [(other section, its period at the same time)]
    for (day, period_id), value in cells.items():
        value = value if isinstance(value, tuple) else (value, None)
        subject, chosen = value[0], value[1]
        combine = [allowed[i] for i in (value[2] if len(value) > 2 else ()) if i in allowed]
        here = rung.get(day, {}).get(period_id)
        if subject is None or here is None or here.is_break:
            continue
        clean[(day, period_id)] = (subject, chosen)
        pairs = []
        for other in combine:
            same = next(
                (q for q in periods_for(other, day)
                 if not q.is_break and (q.starts_at, q.ends_at) == (here.starts_at, here.ends_at)),
                None,
            )  # fmt: skip
            if same is None:
                problems.append(
                    _("%(s)s has no lecture at %(a)s–%(b)s on %(d)s, so it cannot be combined.")
                    % {"s": other, "a": f"{here.starts_at:%H:%M}", "b": f"{here.ends_at:%H:%M}", "d": days[day]}
                )
            else:
                pairs.append((other, same))
        targets[(day, period_id)] = pairs
        was = old.get((day, period_id))
        together = {o.id for o, _q in pairs}
        if chosen == NO_TEACHER:
            continue
        t = chosen or teachers.get((section.id, subject.id))
        if not t:
            continue
        mine = busy[(teacher_key(t), day)]
        hits = [
            item
            for item in mine
            if _overlap(here, item[0])
            and not (
                item[2] is not None and (item[1].id in together or (was and was.group and item[2].group == was.group))
            )
        ]  # fmt: skip  R70-C: the sections it is combined with (now or before) are rewritten, not clashes
        if hits and replace and all(e is not None for _p, _s, e in hits):
            for item in hits:
                to_empty.append(item[2])
                mine.remove(item)
            hits = []
        if hits and keep_clash and all(e is not None for _p, _s, e in hits):
            kept.append(
                _("%(t)s also teaches %(s)s on %(d)s, %(p)s.")
                % {"t": teacher_name(t), "s": hits[0][1], "d": days[day], "p": _slot_text(here, lecture_no[day])}
            )
            hits = []
        if hits:
            here_twice = here_twice or any(e is None for _p, _s, e in hits)
            problems.append(
                _("%(t)s already teaches %(s)s on %(d)s, %(p)s.")
                % {"t": teacher_name(t), "s": hits[0][1], "d": days[day], "p": _slot_text(here, lecture_no[day])}
            )
        mine.append((here, section, None))
    if problems:
        raise ValueError(problems, not here_twice)
    emptied = defaultdict(list)
    for e in to_empty:
        emptied[e.section].append(f"{days[e.weekday]} {e.period.starts_at:%H:%M}–{e.period.ends_at:%H:%M} {e.subject}")
    TimetableEntry.objects.filter(pk__in=[e.pk for e in to_empty]).delete()
    for other, lines in emptied.items():
        AuditEvent.objects.create(
            actor=user, action=AuditEvent.Action.UPDATE, model_label="academics.TimetableEntry",
            object_id=str(other.pk), object_repr=f"{other} timetable"[:255], branch_id=other.branch_id,
            changes={"emptied": lines, "for": str(section)},
        )  # fmt: skip
    combined = _save_combined(section, user, old, clean, targets)
    section.timetable.all().delete()
    TimetableEntry.objects.bulk_create(
        TimetableEntry(
            branch_id=section.branch_id, section=section, weekday=day, period_id=pid, subject=subject,
            teacher_staff=None if chosen == NO_TEACHER else chosen, no_teacher=chosen == NO_TEACHER,
            group=combined.get((day, pid)),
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
        changes={"cells": len(clean), "own_teacher": sum(1 for _s, c in clean.values() if c and c != NO_TEACHER),
                 "no_teacher": sum(1 for _s, c in clean.values() if c == NO_TEACHER), "combined": len(combined),
                 **({"clash_kept": [str(k) for k in kept]} if kept else {})},
    )  # fmt: skip
    if kept_out is not None:
        kept_out.extend(kept)
    return dict(emptied)


def _save_combined(section, user, old, clean, targets):
    """R70-C: write each combined lecture into the other sections' boxes at the same time, and take it out of the
    sections no longer combined (their box is emptied). Returns {(day, period_id): group id} for this section."""
    days = dict(WEEKDAYS)
    groups, touched = {}, defaultdict(list)
    for key, was in old.items():  # lectures combined before: the other sections' copies go, then are written again
        if was.group:
            for e in (
                TimetableEntry.objects.filter(group=was.group)
                .exclude(section=section)
                .select_related("section", "period", "subject")
            ):
                still = key in clean and any(o.id == e.section_id for o, _q in targets.get(key, []))
                if not still:
                    touched[e.section].append(
                        _("%(d)s %(t)s %(s)s emptied (no longer combined)")
                        % {"d": days[e.weekday], "t": f"{e.period.starts_at:%H:%M}", "s": e.subject}
                    )
                e.delete()
    for key, pairs in targets.items():
        if not pairs or key not in clean:
            continue
        was = old.get(key)
        gid = was.group if was and was.group else uuid.uuid4()
        groups[key] = gid
        subject, chosen = clean[key]
        for other, q in pairs:
            TimetableEntry.objects.filter(section=other, weekday=key[0], period=q).delete()
            TimetableEntry.objects.create(
                branch_id=other.branch_id, section=other, weekday=key[0], period=q, subject=subject,
                teacher_staff=None if chosen == NO_TEACHER else chosen, no_teacher=chosen == NO_TEACHER, group=gid,
            )  # fmt: skip
            touched[other].append(
                _("%(d)s %(t)s %(s)s (combined with %(w)s)")
                % {"d": days[key[0]], "t": f"{q.starts_at:%H:%M}", "s": subject, "w": section}
            )
    for other, lines in touched.items():
        AuditEvent.objects.create(
            actor=user, action=AuditEvent.Action.UPDATE, model_label="academics.TimetableEntry",
            object_id=str(other.pk), object_repr=f"{other} timetable"[:255], branch_id=other.branch_id,
            changes={"combined": lines, "from": str(section)},
        )  # fmt: skip
    return groups


def teacher_grid(branch, session, teacher, with_free=False):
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
    for key, items in entries.items():  # R70-C: a combined lecture shows once, with all its sections
        merged = {}
        for e in sorted(items, key=lambda e: (e.section.class_level.sort_order, e.section.name)):
            first = merged.setdefault(e.group or e.id, e)
            first.where = f"{first.where} + {e.section}" if first is not e else str(e.section)
        entries[key] = list(merged.values())
    days = [d for d in WEEKDAYS if d[0] < 5]  # R62: no Saturday
    rings = {}  # R74: (time) → the days that lecture time rings on, in the teacher's own bell times
    if with_free and is_staff:
        from .substitutes import home_bell_set

        bell, _section = home_bell_set(teacher, session)
        for p in Period.objects.filter(bell_set=bell, is_break=False) if bell is not None else []:
            key = (p.starts_at, p.ends_at)
            slots.setdefault(key, p)
            rings.setdefault(key, set()).update(d for d, _l in days if p.applies_on(d))
    periods = [slots[k] for k in sorted(slots)]
    rows = [{"period": slots[k], "cells": [entries.get((d, k), []) for d, _l in days]} for k in sorted(slots)]
    free = 0
    for k, row in zip(sorted(slots), rows, strict=True):
        row["cols"] = [(cell, not cell and d in rings.get(k, ())) for (d, _l), cell in zip(days, row["cells"],
                                                                                        strict=True)]  # fmt: skip
        free += sum(1 for _c, f in row["cols"] if f)
    count = sum(len(v) for v in entries.values())
    day_lists = [
        {
            "day": d,
            "label": label,
            "items": [{"period": slots[k], "entries": entries[(d, k)]} for k in sorted(slots) if entries.get((d, k))],
        }
        for d, label in days
    ]  # fmt: skip  R60: for phones, one day at a time
    return {"days": days, "rows": rows, "periods": periods, "count": count, "pairs": len(pairs), "day_lists": day_lists,
            "free": free}  # fmt: skip


# --- R60 (project lead, 11 Dec 2026): the timetable home in 3 steps, and the teachers' view ---------------------


def overview(branch, session):
    """One row per section: bell set, class teacher, subject teachers (with / of), lectures filled (of), the empty
    days and a status — plus the three step summaries."""
    from django.db.models import Count

    from .models import Section

    sections = list(
        Section.objects.filter(branch=branch, session=session, is_active=True)
        .select_related("class_level", "class_teacher", "class_teacher_staff", "class_teacher_staff__user")
        .order_by("class_level__sort_order", "name")
    )
    filled = defaultdict(dict)
    for row in (
        TimetableEntry.objects.filter(section__in=sections).values("section_id", "weekday").annotate(n=Count("id"))
    ):
        filled[row["section_id"]][row["weekday"]] = row["n"]
    slots_cache = {}
    rows = []
    for s in sections:
        bell = bell_set_for(s)
        days = days_of(s)
        key = (bell.id if bell else None, tuple(d for d, _l in days), s.branch_id)
        if key not in slots_cache:
            slots_cache[key] = {d: sum(1 for p in periods_for(s, d) if not p.is_break) for d, _l in days}
        slots = slots_cache[key]
        subjects = subjects_of(s)
        with_teacher = sum(1 for _s, t in subjects if t)
        total = sum(slots.values())
        done = sum(filled[s.id].values())
        empty_days = [label for d, label in days if slots.get(d) and not filled[s.id].get(d)]
        if bell is None and not total:
            status, tone = _("Needs bell times"), "danger"
        elif done == 0:
            status, tone = _("To do"), "attention"
        elif done >= total:
            status, tone = _("Complete"), "ok"
        elif len(empty_days) == 1:
            status, tone = _("%(d)s empty") % {"d": empty_days[0]}, "attention"
        else:
            status, tone = _("%(n)s empty") % {"n": total - done}, "attention"
        rows.append({
            "section": s, "bell": bell, "subjects": len(subjects), "with_teacher": with_teacher,
            "missing": len(subjects) - with_teacher, "total": total, "done": min(done, total),
            "pct": round(100 * min(done, total) / total) if total else 0, "status": status, "tone": tone,
        })  # fmt: skip
    steps = {
        "no_bell": [r for r in rows if r["bell"] is None and not r["total"]],
        "teachers_done": sum(1 for r in rows if r["subjects"] and not r["missing"]),
        "missing_subjects": sum(r["missing"] for r in rows),
        "first_missing": next((r for r in rows if r["missing"]), None),
        "tt_done": sum(1 for r in rows if r["total"] and r["done"] >= r["total"]),
        "next": next((r for r in rows if r["total"] and r["done"] < r["total"]), None),
        "count": len(rows),
    }
    return rows, steps


def teacher_loads(branch, session):
    """[{teacher, sections, count}] for every teacher with a subject or a lecture this session, most lectures
    first."""
    from .models import Section

    sections = list(
        Section.objects.filter(branch=branch, session=session, is_active=True).select_related("class_level")
    )
    by_id = {s.id: s for s in sections}
    teachers = _teacher_map(sections)
    people = {teacher_key(t): t for t in teachers_of(branch)}
    load = defaultdict(lambda: {"count": 0, "sections": set(), "groups": set()})
    for t in teachers.values():
        load[teacher_key(t)]["teacher"] = t
    for e in TimetableEntry.objects.filter(section__in=sections).select_related(
        "section__class_level", "teacher_staff"
    ):
        t = teacher_for(e, teachers)
        if t:
            item = load[teacher_key(t)]
            item["teacher"] = item.get("teacher") or t
            if not e.group or e.group not in item["groups"]:  # R70-C: a combined lecture counts once
                item["count"] += 1
            if e.group:
                item["groups"].add(e.group)
            item["sections"].add(e.section)
    for (sid, _sub), t in teachers.items():
        if sid in by_id:
            load[teacher_key(t)]["sections"].add(by_id[sid])
    out = []
    for key, item in load.items():
        t = people.get(key, item.get("teacher"))
        if t is None:
            continue
        secs = sorted(item["sections"], key=lambda s: (s.class_level.sort_order, s.name))
        out.append({"teacher": t, "count": item["count"], "sections": secs})
    out.sort(key=lambda r: (-r["count"], teacher_name(r["teacher"])))
    return out


def lecture_slots(branch, weekday):
    """The lecture times rung on `weekday` across the branch's bell sets: [(starts, ends, [set names])]."""
    from .models import BellSet

    out = {}
    for bell in BellSet.objects.filter(branch=branch):
        periods = list(Period.objects.filter(bell_set=bell))
        for p in periods:
            if not p.is_break and p.applies_on(weekday):
                out.setdefault((p.starts_at, p.ends_at), []).append(bell.name)
    return [(a, b, names) for (a, b), names in sorted(out.items())]


def who_is_free(branch, session, weekday, starts, ends):
    """(free teachers, [(teacher, section, subject)] busy) at that time on that day."""
    from .models import Section

    sections = Section.objects.filter(branch=branch, session=session, is_active=True)
    teachers = _teacher_map(sections)
    busy = {}
    for e in TimetableEntry.objects.filter(section__in=sections, weekday=weekday).select_related(
        "section__class_level", "period", "subject", "teacher_staff"
    ):
        if e.period.starts_at < ends and starts < e.period.ends_at:
            t = teacher_for(e, teachers)
            if t:
                busy.setdefault(teacher_key(t), (t, e.section, e.subject))
    free = [t for t in teachers_of(branch) if teacher_key(t) not in busy]
    return free, sorted(busy.values(), key=lambda x: teacher_name(x[0]))


def key_text(teacher):
    k = teacher_key(teacher)
    return f"{k[0]}{k[1]}" if k else ""


def busy_elsewhere(section):
    """R60, for the editor: {"day_periodid": {teacher key: other section}} — who already teaches another class at
    an overlapping time, so a clash shows before saving."""
    from .models import Section

    others = list(
        Section.objects.filter(branch_id=section.branch_id, session_id=section.session_id)
        .exclude(pk=section.pk)
        .select_related("class_level")
    )
    teachers = _teacher_map(others)
    mine = {(e.weekday, e.period_id): e.group for e in section.timetable.all() if e.group}
    busy = defaultdict(list)
    for e in TimetableEntry.objects.filter(section__in=others).select_related(
        "section__class_level", "period", "teacher_staff", "subject"
    ):
        t = teacher_for(e, teachers)
        if t:
            busy[e.weekday].append((e.period, key_text(t), str(e.section), e.group))
    out = {}
    for day, _label in days_of(section):
        for p in periods_for(section, day):
            if p.is_break:
                continue
            group = mine.get((day, p.id))
            hits = {k: s for q, k, s, g in busy.get(day, []) if _overlap(p, q) and not (group and g == group)}
            if hits:
                out[f"{day}_{p.id}"] = hits
    return out


def day_lists(section):
    """R60, for phones: [{"day", "label", "items": [{"period", "entry", "teacher"}]}] — one day at a time."""
    entries = {
        (e.weekday, e.period_id): e for e in section.timetable.select_related("subject", "period", "teacher_staff")
    }
    teachers = _teacher_map([section])
    together = partners(entries.values())
    out = []
    for day, label in days_of(section):
        items = []
        for p in periods_for(section, day):
            e = entries.get((day, p.id))
            items.append({
                "period": p, "entry": e, "teacher": teacher_for(e, teachers) if e else None,
                "partners": [x for x in together.get(e.group, []) if x.id != section.id] if e and e.group else [],
            })  # fmt: skip
        out.append({"day": day, "label": label, "items": items})
    return out

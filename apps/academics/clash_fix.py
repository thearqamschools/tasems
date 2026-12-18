"""R83 (lead, 18 Dec 2026): Timetable → Clashes made interactive — one card per clash (the same clash on several days
is one card), choose which lecture stays and give the other to a teacher who is free then, or make two sections of
the same class one combined lecture (R70-C). The last fix can be undone."""

import datetime as dt
import uuid

from django.db import transaction
from django.utils import timezone
from django.utils.translation import gettext as _
from django.utils.translation import gettext_lazy

from apps.core.models import AuditEvent

from .models import WEEKDAYS, Section, SectionSubject, TimetableEntry
from .teachers import teacher_choices, teacher_key, teacher_name
from .timetable import _teacher_map, clashes, teacher_for

SHORT_DAYS = {
    0: gettext_lazy("Mon"), 1: gettext_lazy("Tue"), 2: gettext_lazy("Wed"), 3: gettext_lazy("Thu"),
    4: gettext_lazy("Fri"), 5: gettext_lazy("Sat"),
}  # fmt: skip
UNDO_KEY = "r83_clash_undo"


def _initials(name):
    parts = [p for p in str(name).replace(".", " ").split() if p]
    return "".join(p[0] for p in parts[:2]).upper()


def days_text(days):
    """Mon–Thu for a run of four or more days in a row, else Mon, Wed."""
    days = sorted(days)
    if len(days) >= 3 and days == list(range(days[0], days[-1] + 1)):
        return f"{SHORT_DAYS[days[0]]}–{SHORT_DAYS[days[-1]]}"
    return ", ".join(str(SHORT_DAYS[d]) for d in days)


def _busy(branch, session):
    """{(teacher key, weekday): [(starts, ends)]} for every lecture of the session's open classes."""
    sections = Section.objects.filter(branch=branch, session=session, is_active=True)
    teachers = _teacher_map(sections)
    out = {}
    for e in TimetableEntry.objects.filter(section__in=sections).select_related("period", "teacher_staff"):
        t = teacher_for(e, teachers)
        if t:
            out.setdefault((teacher_key(t), e.weekday), []).append((e.period.starts_at, e.period.ends_at))
    return out


def _is_free(busy, key, days, starts, ends):
    return not any(s < ends and starts < e for d in days for s, e in busy.get((key, d), []))


def cards(branch, session):
    """The clashes as cards: {"id", "teacher", "initials", "period", "days", "days_text", "lectures": [{"section",
    "subject", "entries": [one per day], "choices": [(heading, [teachers])]}], "free_count", "combine", "count"}."""
    found = clashes(branch, session)
    by_sig = {}
    for t, _day_label, period, entries in found:
        entries = sorted(entries, key=lambda e: (str(e.section), e.section_id, e.subject_id))
        sig = (
            teacher_key(t),
            tuple((e.section_id, e.subject_id, e.period.starts_at, e.period.ends_at) for e in entries),
        )
        card = by_sig.get(sig)
        if card is None:
            card = by_sig[sig] = {
                "teacher": t, "initials": _initials(teacher_name(t)), "period": period, "days": [], "count": 0,
                "lectures": [{"section": e.section, "subject": e.subject, "entries": []} for e in entries],
            }  # fmt: skip
        card["days"].append(entries[0].weekday)
        card["count"] += 1
        for lecture, e in zip(card["lectures"], entries, strict=True):
            lecture["entries"].append(e)
    if not by_sig:
        return [], len(found)
    busy = _busy(branch, session)
    staff = list(teacher_choices(branch))
    subject_teachers = {}
    for ss in SectionSubject.objects.filter(section__branch=branch, section__session=session).exclude(
        teacher_staff__isnull=True
    ):
        subject_teachers.setdefault(ss.subject_id, set()).add(ss.teacher_staff_id)
    out = []
    for card in by_sig.values():
        p = card["period"]
        free = [s for s in staff if _is_free(busy, teacher_key(s), card["days"], p.starts_at, p.ends_at)]
        for lecture in card["lectures"]:
            theirs = subject_teachers.get(lecture["subject"].id, set())
            first = [s for s in free if s.id in theirs]
            rest = [s for s in free if s.id not in theirs]
            lecture["choices"] = [
                (_("Teach %(s)s") % {"s": lecture["subject"]}, first), (_("Other free teachers"), rest)
            ]  # fmt: skip
            lecture["ids"] = ",".join(str(e.id) for e in lecture["entries"])
        levels = {lec["section"].class_level_id for lec in card["lectures"]}
        subjects = {lec["subject"].id for lec in card["lectures"]}
        sections = {lec["section"].id for lec in card["lectures"]}
        card["combine"] = len(levels) == 1 and len(subjects) == 1 and len(sections) == len(card["lectures"])
        card["free_count"] = len(free)
        card["days"].sort()
        card["days_text"] = days_text(card["days"])
        card["id"] = "c" + "-".join(lec["ids"].split(",")[0] for lec in card["lectures"])
        out.append(card)
    out.sort(key=lambda c: (c["days"][0], c["period"].starts_at, teacher_name(c["teacher"])))
    return out, len(found)


def grouped(card_list, view):
    """R83 All / By teacher / By day: [(heading or "", cards)]."""
    if not card_list:
        return []
    if view == "teacher":
        heads = {}
        for c in sorted(card_list, key=lambda c: teacher_name(c["teacher"])):
            heads.setdefault(teacher_name(c["teacher"]), []).append(c)
        return list(heads.items())
    if view == "day":
        names = dict(WEEKDAYS)
        heads = {}
        for c in card_list:
            heads.setdefault(c["days"][0], []).append(c)
        return [(names[d], cs) for d, cs in sorted(heads.items())]
    return [("", card_list)]


def fixed_today(branch):
    start = timezone.localtime().replace(hour=0, minute=0, second=0, microsecond=0)
    return AuditEvent.objects.filter(
        branch_id=branch.id, model_label="academics.TimetableEntry", occurred_at__gte=start,
        changes__has_key="clash_fixed",
    ).count()  # fmt: skip


def _entries(branch, session, text):
    ids = [int(x) for x in str(text or "").split(",") if x.strip().isdigit()]
    return list(
        TimetableEntry.objects.filter(
            pk__in=ids, branch=branch, section__session=session
        ).select_related("section__class_level", "period", "subject", "teacher_staff")
    )  # fmt: skip


def _snapshot(entries):
    return [[e.id, e.teacher_staff_id, e.no_teacher, str(e.group) if e.group else None] for e in entries]


def _audit(user, branch, entries, text, kind):
    AuditEvent.objects.create(
        actor=user, action=AuditEvent.Action.UPDATE, model_label="academics.TimetableEntry",
        object_id=str(entries[0].section_id), object_repr=text[:255], branch_id=branch.id,
        changes={"clash_fixed": kind, "text": text, "entries": [e.id for e in entries]},
    )  # fmt: skip


@transaction.atomic
def give(request, branch, session, lecture_ids, teacher_id, days):
    """Give the chosen lecture, on the chosen days, to another teacher who is free then. Returns the message."""
    entries = [e for e in _entries(branch, session, lecture_ids) if e.weekday in days]
    teacher = next((s for s in teacher_choices(branch) if str(s.id) == str(teacher_id)), None)
    if not entries:
        raise ValueError(_("Choose at least one day."))
    if teacher is None:
        raise ValueError(_("Choose the teacher who will take this lecture."))
    groups = {e.group for e in entries if e.group}
    if groups:  # a combined lecture: all its sections move together
        entries += [
            e for e in TimetableEntry.objects.filter(group__in=groups).select_related("section", "period", "subject")
            if e.id not in {x.id for x in entries}
        ]  # fmt: skip
    busy = _busy(branch, session)
    key = teacher_key(teacher)
    for e in entries:
        if not _is_free(busy, key, [e.weekday], e.period.starts_at, e.period.ends_at):
            raise ValueError(
                _("%(t)s is not free then on %(d)s.") % {"t": teacher.full_name, "d": e.get_weekday_display()}
            )
    undo = _snapshot(entries)
    for e in entries:
        e.teacher_staff, e.no_teacher = teacher, False
        e.save(update_fields=["teacher_staff", "no_teacher", "updated_at"])
    first = entries[0]
    text = _("%(sec)s %(sub)s given to %(t)s (%(d)s)") % {
        "sec": first.section, "sub": first.subject, "t": teacher.full_name,
        "d": days_text({e.weekday for e in entries}),
    }  # fmt: skip
    _audit(request.user, branch, entries, text, "give")
    _remember(request, branch, undo, text)
    return text


@transaction.atomic
def combine(request, branch, session, lecture_ids_list):
    """Make the clashing sections of the same class one combined lecture (R70-C) on each day of the clash."""
    entries = [e for ids in lecture_ids_list for e in _entries(branch, session, ids)]
    if len({e.section.class_level_id for e in entries}) != 1 or len({e.subject_id for e in entries}) != 1:
        raise ValueError(_("Only sections of the same class with the same subject can be combined."))
    old_groups = {e.group for e in entries if e.group}
    if old_groups:  # sections already combined with others join in too
        entries += [
            e
            for e in TimetableEntry.objects.filter(group__in=old_groups).select_related("section", "period", "subject")
            if e.id not in {x.id for x in entries}
        ]  # fmt: skip
    undo = _snapshot(entries)
    by_day = {}
    for e in entries:
        by_day.setdefault(e.weekday, []).append(e)
    for day_entries in by_day.values():
        if len({e.section_id for e in day_entries}) < 2:
            continue
        gid = uuid.uuid4()
        chosen = next((e.teacher_staff for e in day_entries if e.teacher_staff_id), None)
        for e in day_entries:
            e.group = gid
            if chosen is not None and not e.teacher_staff_id:
                e.teacher_staff = chosen
            e.save(update_fields=["group", "teacher_staff", "updated_at"])
    names = " + ".join(sorted({str(e.section) for e in entries}))
    text = _("%(sec)s %(sub)s made one combined lecture (%(d)s)") % {
        "sec": names, "sub": entries[0].subject, "d": days_text(set(by_day)),
    }  # fmt: skip
    _audit(request.user, branch, entries, text, "combine")
    _remember(request, branch, undo, text)
    return text


def _remember(request, branch, rows, text):
    request.session[UNDO_KEY] = {"branch": branch.id, "rows": rows, "text": text, "at": timezone.now().isoformat()}


def last_fix(request, branch):
    """The last fix in this sign-in, for the faded "Fixed — …" card with Undo (kept for an hour)."""
    data = request.session.get(UNDO_KEY)
    if not data or data.get("branch") != branch.id:
        return None
    try:
        at = dt.datetime.fromisoformat(data["at"])
    except (KeyError, ValueError):
        return None
    if timezone.now() - at > dt.timedelta(hours=1):
        return None
    return data


@transaction.atomic
def undo(request, branch):
    data = last_fix(request, branch)
    if not data:
        raise ValueError(_("There is nothing to undo."))
    for entry_id, staff_id, no_teacher, group in data["rows"]:
        TimetableEntry.objects.filter(pk=entry_id, branch=branch).update(
            teacher_staff_id=staff_id, no_teacher=no_teacher, group=uuid.UUID(group) if group else None
        )
    AuditEvent.objects.create(
        actor=request.user, action=AuditEvent.Action.UPDATE, model_label="academics.TimetableEntry",
        object_id="", object_repr=(_("Undone: %(t)s") % {"t": data["text"]})[:255], branch_id=branch.id,
        changes={"clash_undone": data["text"]},
    )  # fmt: skip
    request.session.pop(UNDO_KEY, None)
    return data["text"]

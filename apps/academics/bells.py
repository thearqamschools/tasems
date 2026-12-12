"""R60 (project lead, 11 Dec 2026): bell times made easier — day tabs (Every day · Monday–Thursday · Friday;
no Saturday since R62), numbers by start time, checks, copying a day, and an Excel format to download, fill
and upload."""

import datetime as dt
import io
import re

from django.db import transaction
from django.utils.translation import gettext as _

from .models import BellSet, ClassLevel, Period

EVERY, MON_THU, FRI, SAT = "", "mon_thu", "fri", "sat"
DAY_KEYS = [EVERY, MON_THU, FRI]  # R62 (lead, 11 Dec 2026): Saturday is off — no Saturday tab, sheet row or check
ALL_KEYS = [*DAY_KEYS, SAT]  # Saturday rows entered before R62 are kept (unused) and still numbered


def day_tabs():
    return [(EVERY, _("Every day")), (MON_THU, _("Monday–Thursday")), (FRI, _("Friday"))]


def day_label(key):
    return dict(day_tabs()).get(key, key)


def ordered(sets):
    return sorted(sets, key=lambda b: b.order_key)


def renumber(bell):
    """Numbers follow the start time within each day group: Assembly at 8:30 is always first."""
    periods = list(Period.objects.filter(bell_set=bell))
    for p in periods:  # free the numbers first (one number per set and day)
        p.number += 1000
    Period.objects.bulk_update(periods, ["number"])
    for key in ALL_KEYS:
        group = sorted((p for p in periods if p.days == key), key=lambda p: (p.starts_at, p.ends_at, p.number))
        for i, p in enumerate(group, 1):
            p.number = i
    Period.objects.bulk_update(periods, ["number"])


def day_view(periods, weekday_key):
    """The bells rung on a day of the tab `weekday_key` (mon_thu / fri): every-day rows plus that day's."""
    rows = [p for p in periods if p.days in (EVERY, weekday_key)]
    return sorted(rows, key=lambda p: (p.starts_at, p.ends_at))


def _fmt(t):
    return f"{t:%H:%M}"


def checks(bell):
    """[(ok, text, merge key or None)] — overlaps, gaps, lectures per day, and rows typed the same on every day."""
    periods = list(Period.objects.filter(bell_set=bell))
    out = []
    if not periods:
        return out
    days = [(MON_THU, _("Monday–Thursday")), (FRI, _("Friday"))]
    problems = False
    counts = []
    for key, label in days:
        rows = day_view(periods, key)
        if not rows:
            continue
        counts.append(_("%(n)s lectures on %(d)s") % {"n": sum(1 for p in rows if not p.is_break), "d": label})
        ends = [p for p in rows if p.kind == "dispersal"]
        if ends:
            late = [p for p in rows if p.starts_at >= ends[0].ends_at]
            if late:
                problems = True
                out.append((False, _("%(d)s: “%(b)s” comes after Dispersal.") % {"d": label, "b": late[0]}, None))
        for a, b in zip(rows, rows[1:], strict=False):
            if b.starts_at < a.ends_at:
                problems = True
                out.append((False, _("%(d)s: “%(a)s” and “%(b)s” overlap.") % {"d": label, "a": a, "b": b}, None))
            elif b.starts_at > a.ends_at:
                problems = True
                out.append(
                    (
                        False,
                        _("%(d)s: a gap from %(x)s to %(y)s.")
                        % {"d": label, "x": _fmt(a.ends_at), "y": _fmt(b.starts_at)},
                        None,
                    )
                )
    if not problems:
        out.insert(0, (True, _("No overlaps, no gaps."), None))
    if counts:
        out.append((True, " · ".join(counts), None))
    for key, text in duplicates(periods):
        out.append((False, text, key))
    return out


def _sig(p):
    return (p.label.strip().lower(), p.note.strip().lower(), p.starts_at, p.ends_at, p.is_break)


def duplicates(periods):
    """Rows written the same on Monday–Thursday and Friday: they belong on Every day. [(merge key, text)]."""
    groups = [MON_THU, FRI]
    by_group = {g: {} for g in groups}
    for p in periods:
        if p.days in by_group:
            by_group[p.days].setdefault(_sig(p), p)
    out = []
    for sig, p in by_group[MON_THU].items():
        if all(sig in by_group[g] for g in groups[1:]):
            name = p.label or _("Period")
            out.append(
                (
                    f"{p.id}",
                    _("“%(n)s %(a)s–%(b)s” is written the same on every day.")
                    % {"n": name, "a": _fmt(p.starts_at), "b": _fmt(p.ends_at)},
                )
            )
    return out


@transaction.atomic
def merge_to_every_day(bell, period_id):
    """Make one row of Every day out of the same row on Monday–Thursday and Friday; lectures already on timetables
    move with it."""
    from .models import TimetableEntry

    periods = list(Period.objects.filter(bell_set=bell))
    keep = next((p for p in periods if str(p.id) == str(period_id) and p.days == MON_THU), None)
    if keep is None:
        return False
    others = [p for p in periods if p.days == FRI and _sig(p) == _sig(keep)]
    if len(others) != 1:
        return False
    for p in others:
        TimetableEntry.objects.filter(period=p).update(period=keep)
        p.delete()
    keep.days = EVERY
    keep.number += 1000
    keep.save(update_fields=["days", "number", "updated_at"])
    renumber(bell)
    return True


@transaction.atomic
def copy_day(bell, source, target):
    """Copy one day's own rows to another day that has none yet. Returns the number copied, or None if the target
    already has rows (nothing is replaced, so no timetable loses a lecture)."""
    if source == target or Period.objects.filter(bell_set=bell, days=target).exists():
        return None
    rows = list(Period.objects.filter(bell_set=bell, days=source))
    Period.objects.bulk_create(
        Period(
            branch_id=bell.branch_id, bell_set=bell, days=target, number=p.number, label=p.label, note=p.note,
            starts_at=p.starts_at, ends_at=p.ends_at, is_break=p.is_break,
        )
        for p in rows
    )  # fmt: skip
    return len(rows)


def used_by(branch, session):
    """{bell id: [sections]} — which sections each set serves."""
    from . import timetable as T
    from .models import Section

    out = {}
    if session is None:
        return out
    for s in Section.objects.filter(branch=branch, session=session, is_active=True).select_related("class_level"):
        bell = T.bell_set_for(s)
        if bell is not None:
            out.setdefault(bell.id, []).append(s)
    return out


# --- Excel -----------------------------------------------------------------------------------------------------

HEAD = ["Days", "Type", "Note", "Starts", "Ends"]
TYPE_WORDS = {word.replace(" ", "").lower(): kind for kind, _t, word, _i in Period.KINDS if word}
TYPE_WORDS.update({"": "period", "period": "period", "lecture": "period", "periods": "period"})
EXCEL_TYPES = [word or "Period" for _k, _t, word, _i in Period.KINDS]
INFO = ["Name", "From class", "To class", "Boys / girls", "Campus"]
DAY_WORDS = {
    "everyday": EVERY, "every": EVERY, "": EVERY, "daily": EVERY,
    "mondaythursday": MON_THU, "monthu": MON_THU, "montothu": MON_THU, "mondaytothursday": MON_THU,
    "friday": FRI, "fri": FRI,
}  # fmt: skip
EXCEL_DAYS = {EVERY: "Every day", MON_THU: "Monday–Thursday", FRI: "Friday"}
GENDER_WORDS = {"": "", "both": "", "boys": "boys", "girls": "girls", "boyssections": "boys", "girlssections": "girls"}


def _key(text):
    return re.sub(r"[^a-z]", "", str(text or "").lower())


def _sheet_title(name, used):
    title = re.sub(r"[\[\]\*\?/\\:]", "-", name)[:31] or "Set"
    base, n = title, 2
    while title.lower() in used:
        title = f"{base[:28]} {n}"
        n += 1
    used.add(title.lower())
    return title


def export(branch):
    """The branch's bell times as an Excel workbook: one sheet per set (in class order), a blank sheet for a new set
    and a “How to fill” sheet. Returns bytes."""
    from openpyxl import Workbook
    from openpyxl.styles import Alignment, Font, PatternFill
    from openpyxl.worksheet.datavalidation import DataValidation

    from apps.organisation.models import Campus

    levels = [c.name for c in ClassLevel.objects.order_by("sort_order")]
    campuses = [c.name for c in Campus.objects.filter(branch=branch, is_active=True)]
    wb = Workbook()
    how = wb.active
    how.title = "How to fill"
    lines = [
        "TASEMS — bell times. One sheet = one set of bell times (e.g. Classes 3–5).",
        "Top rows: the set's name, the classes it covers (From class / To class), Boys / girls (empty = both) and "
        "Campus (empty = every campus).",
        "Below: one row for each period or break. Days: Every day, Monday–Thursday or Friday (Saturday is off).",
        "Type: Assembly, Assembly Manual, Circle Time, Period, Break or Dispersal (empty = Period). Only periods are "
        "numbered. Nothing comes after Dispersal.",
        "Starts / Ends: like 08:30 or 13:35.",
        "Write Assembly once with Days = Every day when it is the same every day.",
        "Order and numbers come from the start time; no need to number the rows.",
        "To add a set, fill the sheet “New set” (or copy a sheet). A sheet with an empty Name is skipped.",
        "Upload the file on Bell times → Excel → Upload. TASEMS shows every change first; nothing is saved until you "
        "press Save. Timetables keep their subjects and teachers; only the times change.",
    ]
    for i, line in enumerate(lines, 1):
        how.cell(row=i, column=1, value=line)
    how.column_dimensions["A"].width = 120
    head_fill = PatternFill("solid", fgColor="3E4095")
    used = {"how to fill"}
    sets = ordered(BellSet.objects.filter(branch=branch).select_related("from_level", "to_level", "campus"))

    def sheet(title, bell):
        ws = wb.create_sheet(_sheet_title(title, used))
        values = [
            bell.name if bell else "",
            bell.from_level.name if bell and bell.from_level_id else "",
            bell.to_level.name if bell and bell.to_level_id else "",
            {"boys": "Boys", "girls": "Girls"}.get(bell.gender_group, "") if bell else "",
            bell.campus.name if bell and bell.campus_id else "",
        ]
        for i, (k, v) in enumerate(zip(INFO, values, strict=False), 1):
            ws.cell(row=i, column=1, value=k).font = Font(bold=True)
            ws.cell(row=i, column=2, value=v)
        for c, h in enumerate(HEAD, 1):
            cell = ws.cell(row=7, column=c, value=h)
            cell.font, cell.fill = Font(bold=True, color="FFFFFF"), head_fill
        row = 8
        if bell:
            periods = sorted(
                Period.objects.filter(bell_set=bell, days__in=DAY_KEYS),
                key=lambda p: (DAY_KEYS.index(p.days) if p.days in DAY_KEYS else 9, p.starts_at),
            )
            for p in periods:
                for c, v in enumerate(
                    [EXCEL_DAYS.get(p.days, ""), p.label or "Period", p.note, _fmt(p.starts_at), _fmt(p.ends_at)], 1,
                ):  # fmt: skip
                    ws.cell(row=row, column=c, value=v)
                row += 1
        for col, w in zip("ABCDE", [18, 18, 34, 10, 10], strict=False):
            ws.column_dimensions[col].width = w
        ws.freeze_panes = "A8"
        ws["A6"] = "Days: Every day / Monday–Thursday / Friday · Type: pick from the list · Times like 08:30"
        ws["A6"].alignment = Alignment(wrap_text=False)
        ws["A6"].font = Font(italic=True, color="6B5200")
        dv = DataValidation(type="list", formula1='"Every day,Monday–Thursday,Friday"', allow_blank=True)
        ws.add_data_validation(dv)
        dv.add("A8:A80")
        kinds = DataValidation(type="list", formula1='"' + ",".join(EXCEL_TYPES) + '"', allow_blank=True)
        ws.add_data_validation(kinds)
        kinds.add("B8:B80")
        if levels and len(",".join(levels)) < 250:
            lv = DataValidation(type="list", formula1='"' + ",".join(levels) + '"', allow_blank=True)
            ws.add_data_validation(lv)
            lv.add("B2:B3")
        g = DataValidation(type="list", formula1='"Boys,Girls"', allow_blank=True)
        ws.add_data_validation(g)
        g.add("B4")
        if campuses and len(",".join(campuses)) < 250:
            cv = DataValidation(type="list", formula1='"' + ",".join(campuses) + '"', allow_blank=True)
            ws.add_data_validation(cv)
            cv.add("B5")

    for bell in sets:
        sheet(bell.name, bell)
    sheet("New set", None)
    wb.move_sheet(how, offset=len(wb.sheetnames))
    out = io.BytesIO()
    wb.save(out)
    return out.getvalue()


def _time(value):
    if isinstance(value, dt.datetime):
        return value.time().replace(second=0, microsecond=0)
    if isinstance(value, dt.time):
        return value.replace(second=0, microsecond=0)
    if isinstance(value, (int, float)) and 0 <= value < 1:  # Excel's fraction of a day
        minutes = round(value * 24 * 60)
        return dt.time(minutes // 60, minutes % 60)
    text = str(value or "").strip().lower().replace(".", ":")
    m = re.fullmatch(r"(\d{1,2})(?::(\d{2}))?(?::\d{2})?\s*(am|pm)?", text)
    if not m:
        return None
    h, mins, ampm = int(m.group(1)), int(m.group(2) or 0), m.group(3)
    if ampm == "pm" and h < 12:
        h += 12
    if ampm == "am" and h == 12:
        h = 0
    if h > 23 or mins > 59:
        return None
    return dt.time(h, mins)


def parse(branch, data):
    """Read an uploaded workbook. Returns {"sets": [plan], "errors": [text]} where a plan is
    {"sheet", "id" (existing set or None), "name", "from", "to", "gender", "campus", "rows": [[days, label, note,
    "HH:MM", "HH:MM", is_break]], "changes": [text], "dropped": n}. Nothing is saved."""
    from openpyxl import load_workbook

    from apps.organisation.models import Campus

    try:
        wb = load_workbook(io.BytesIO(data), data_only=True)
    except Exception:  # noqa: BLE001 — any unreadable file
        return {"sets": [], "errors": [_("This file could not be read as an Excel workbook (.xlsx).")]}
    levels = {_key(c.name): c for c in ClassLevel.objects.all()}
    levels.update({_key(c.code): c for c in ClassLevel.objects.all()})
    campuses = {_key(c.name): c for c in Campus.objects.filter(branch=branch)}
    existing = {b.name.strip().lower(): b for b in BellSet.objects.filter(branch=branch)}
    plans, errors, seen = [], [], set()
    for ws in wb.worksheets:
        if _key(ws.title) == "howtofill":
            continue
        info = {}
        for r in range(1, 6):
            info[_key(ws.cell(row=r, column=1).value)] = ws.cell(row=r, column=2).value
        name = str(info.get("name") or "").strip()
        if not name:
            continue
        where = _("Sheet “%(s)s”") % {"s": ws.title}
        if name.lower() in seen:
            errors.append(_("%(w)s: the name “%(n)s” is used on two sheets.") % {"w": where, "n": name})
            continue
        seen.add(name.lower())
        plan = {"sheet": ws.title, "name": name[:60], "rows": [], "errors": []}
        for field, label in (("from", "fromclass"), ("to", "toclass")):
            text = info.get(label)
            level = levels.get(_key(text)) if text not in (None, "") else None
            if text not in (None, "") and level is None:
                errors.append(_("%(w)s: class “%(c)s” is not a class in TASEMS.") % {"w": where, "c": text})
            plan[field] = level.id if level else None
        gender = GENDER_WORDS.get(_key(info.get("boysgirls")))
        if gender is None:
            errors.append(_("%(w)s: Boys / girls must be Boys, Girls or empty.") % {"w": where})
            gender = ""
        plan["gender"] = gender
        campus_text = info.get("campus")
        campus = campuses.get(_key(campus_text)) if campus_text not in (None, "") else None
        if campus_text not in (None, "") and campus is None:
            errors.append(_("%(w)s: campus “%(c)s” is not a campus of this branch.") % {"w": where, "c": campus_text})
        plan["campus"] = campus.id if campus else None
        start, old_style = 8, False
        for r in range(1, min(ws.max_row, 30) + 1):
            if _key(ws.cell(row=r, column=1).value) == "days" and _key(ws.cell(row=r, column=4).value) == "starts":
                start = r + 1
                old_style = _key(ws.cell(row=r, column=2).value) == "name"
                break
        for r in range(start, ws.max_row + 1):
            vals = [ws.cell(row=r, column=c).value for c in range(1, 7)]
            if all(v in (None, "") for v in vals):
                continue
            days = DAY_WORDS.get(_key(vals[0]))
            a, b = _time(vals[3]), _time(vals[4])
            row_at = _("%(w)s, row %(r)s") % {"w": where, "r": r}
            if days is None:
                errors.append(_("%(w)s: Days must be Every day, Monday–Thursday or Friday.") % {"w": row_at})
                continue
            if a is None or b is None:
                errors.append(_("%(w)s: Starts and Ends must be times like 08:30.") % {"w": row_at})
                continue
            if b <= a:
                errors.append(
                    _("%(w)s: Ends %(b)s is not after Starts %(a)s.") % {"w": row_at, "a": _fmt(a), "b": _fmt(b)}
                )
                continue
            text = str(vals[1] or "").strip()
            note = str(vals[2] or "").strip()
            if old_style:  # a file from before Round 68: Name + Break (Yes/No) columns
                kind = Period.kind_of(text, _key(vals[5]) in ("yes", "y", "true", "break", "1"))
                if text and TYPE_WORDS.get(_key(text)) != kind:
                    note = f"{text} · {note}" if note else text
            else:
                kind = TYPE_WORDS.get(_key(text))
                if kind is None:
                    errors.append(_("%(w)s: Type must be one of: %(t)s.") % {"w": row_at, "t": ", ".join(EXCEL_TYPES)})
                    continue
            plan["rows"].append([days, Period.KIND_LABEL[kind], note[:60], _fmt(a), _fmt(b), kind != "period"])
        bell = existing.get(name.lower())
        plan["id"] = bell.id if bell else None
        plan["changes"], plan["dropped"] = _describe(bell, plan)
        plans.append(plan)
    if not plans and not errors:
        errors.append(_("No set of bell times was found in this file. Fill the Name on a sheet."))
    return {"sets": plans, "errors": errors}


def _describe(bell, plan):
    """What saving `plan` would change: ([text], timetable lectures that would lose their place)."""
    if bell is None:
        return [_("New set with %(n)s rows.") % {"n": len(plan["rows"])}], 0
    out = []
    if (bell.from_level_id, bell.to_level_id, bell.gender_group, bell.campus_id) != (
        plan["from"],
        plan["to"],
        plan["gender"],
        plan["campus"],
    ):
        out.append(_("Classes, boys / girls or campus changed."))
    old = list(Period.objects.filter(bell_set=bell))
    dropped = 0
    for key in DAY_KEYS:
        before = sorted((_fmt(p.starts_at), _fmt(p.ends_at), p.label, p.note, p.is_break) for p in old if p.days == key)
        after = sorted((r[3], r[4], r[1], r[2], r[5]) for r in plan["rows"] if r[0] == key)
        if before == after:
            continue
        if not before:
            out.append(_("%(d)s added (%(n)s rows).") % {"d": day_label(key), "n": len(after)})
        elif not after:
            out.append(_("%(d)s removed.") % {"d": day_label(key)})
        else:
            changed = len(set(before) ^ set(after)) // 2 or 1
            out.append(_("%(d)s: %(n)s rows changed.") % {"d": day_label(key), "n": changed})
        lectures_old = [p for p in old if p.days == key and not p.is_break]
        lectures_new = [r for r in plan["rows"] if r[0] == key and not r[5]]
        for p in lectures_old[len(lectures_new) :]:
            dropped += p.entries.count()
    return out, dropped


@transaction.atomic
def apply(branch, plans):
    """Save parsed plans. Lectures keep their place by order (1st lecture ↔ 1st lecture) and breaks by name, so the
    subjects and teachers on timetables stay; only the times change."""
    from .bell_presets import _refresh_day

    saved = []
    for plan in plans:
        bell = BellSet.objects.filter(branch=branch, pk=plan["id"]).first() if plan["id"] else None
        if bell is None:
            bell = BellSet(branch=branch)
        bell.name = plan["name"]
        bell.from_level_id, bell.to_level_id = plan["from"], plan["to"]
        bell.gender_group, bell.campus_id = plan["gender"], plan["campus"]
        bell.save()
        for key in DAY_KEYS:
            rows = sorted(
                ((r[1], r[2], r[3], r[4], r[5]) for r in plan["rows"] if r[0] == key), key=lambda r: (r[2], r[3])
            )
            _refresh_day(branch, bell, key, rows)
        renumber(bell)
        saved.append(bell.name)
    return saved

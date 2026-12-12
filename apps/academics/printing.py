"""R71 (project lead, 12 Dec 2026): timetables to print, as PDF or as Excel — one section or teacher per A4 landscape
page, all sections of the school or of one class, chosen sections, every teacher, and the grand timetable of the
whole school (sections down the side, lectures across; and the same by teacher). A4 only (lead)."""

import io

from django.utils.translation import gettext as _

from apps.core.templatetags.tasems_tags import person_name

from . import timetable as T
from .models import WEEKDAYS, Section

DAYS = dict(WEEKDAYS)


def short_name(person):
    """'Aisha K.' — a teacher's name short enough for a grand-timetable box."""
    words = person_name(person).split()
    if not words:
        return ""
    return words[0] if len(words) == 1 else f"{words[0]} {words[-1][0]}."


def sections_of(branch, session, what="school", level=None, ids=()):
    qs = Section.objects.filter(branch=branch, session=session, is_active=True).select_related(
        "class_level", "class_teacher_staff", "class_teacher"
    )
    if what == "class":
        qs = qs.filter(class_level_id=level)
    elif what == "sections":
        qs = qs.filter(pk__in=ids)
    return list(qs.order_by("class_level__sort_order", "name"))


# --- R73 (lead, 12 Dec 2026): one class or teacher on one A4 landscape page, days across, lectures down ----------

PAGE_MM = 210 - 9 - 7  # A4 landscape height less the top and bottom margins
FIXED_MM = 24 + 8 + 10.6 + 6  # heading, info line, day row, footer
STRIP_MM = 6.8


def hm(t):
    """09:05 → '9:05', 13:35 → '1:35' (as the school writes times)."""
    return f"{t.hour % 12 or 12}:{t.minute:02d}"


def span_text(p):
    return f"{hm(p.starts_at)}–{hm(p.ends_at)}"


def minutes(p):
    a, b = p.starts_at, p.ends_at
    return _("(%(n)s min)") % {"n": (b.hour * 60 + b.minute) - (a.hour * 60 + a.minute)}


def brand(branch):
    """The heading's two lines: THE ARQAM SCHOOLS and the campus line, spread to the name's width (R73)."""
    from pathlib import Path

    from django.conf import settings

    from apps.exams.views_year import _campus_line

    campus = _campus_line(branch).replace(", ", " · ").upper()
    size, spacing = 8.2, 0.5
    try:
        from PIL import ImageFont

        fonts = Path(settings.BASE_DIR) / "static" / "fonts"
        name_w = (
            ImageFont.truetype(str(fonts / "HelveticaInseratLTStd-Roman.ttf"), 3000).getlength("THE ARQAM SCHOOLS")
            / 100
            + 17 * 0.36
        )
        natural = ImageFont.truetype(str(fonts / "Poppins-SemiBold.ttf"), 820).getlength(campus) / 100
        if natural > name_w * 0.97:
            size = round(8.2 * name_w * 0.97 / natural, 2)
            natural = natural * size / 8.2
        gaps = max(len(campus) - 1, 1)
        spacing = round(max(0.02, min(1.0, (name_w - natural) / gaps / size)), 3)
    except (OSError, ImportError):  # pragma: no cover - fonts are always shipped
        pass
    return {"campus": campus, "campus_size": size, "campus_spacing": spacing}


def _sizes(lectures, strips):
    """Row height and type sizes that keep the week on one page: rows grow to fill it; type shrinks only when the
    day is long (R73)."""
    row = (PAGE_MM - FIXED_MM - strips * (STRIP_MM + 1.1)) / max(lectures, 1) - 1.1
    row = max(7.0, min(18.0, row))
    k = min(1.0, row / 13.8)
    return {
        "row": f"{row:.1f}mm", "subject": f"{10.6 * max(k, 0.62):.1f}pt", "who": f"{7.8 * max(k, 0.7):.1f}pt",
        "time": f"{6.4 * max(k, 0.8):.1f}pt", "num": f"{14 * max(k, 0.6):.1f}pt", "strip": f"{STRIP_MM:.1f}mm",
    }  # fmt: skip


def _strip_row(day_items):
    """day_items: [period or None per day] → one strip row, neighbouring days with the same time joined."""
    cells = []
    for p in day_items:
        key = (p.kind, p.starts_at, p.ends_at) if p else None
        if cells and cells[-1]["key"] == key:
            cells[-1]["span"] += 1
            continue
        cells.append({"key": key, "span": 1, "blank": p is None,
                      "name": str(p.kind_name) if p else "", "time": span_text(p) if p else "",
                      "mins": minutes(p) if p else ""})  # fmt: skip
    return {"kind": "strip", "cells": cells}


def _day_spans(days, plans):
    """'Monday–Thursday 8:30 – 1:45', 'Friday 8:30 – 12:00': days with the same start and end joined."""
    groups = []
    for d, label in days:
        periods = [*plans[d][0], *plans[d][1].values(), *[x for v in plans[d][2].values() for x in v], *plans[d][3]]
        if not periods:
            continue
        key = (min(p.starts_at for p in periods), max(p.ends_at for p in periods))
        if groups and groups[-1][2] == key and groups[-1][1][-1] == d - 1:
            groups[-1][0].append(str(label))
            groups[-1][1].append(d)
        else:
            groups.append(([str(label)], [d], key))
    return [
        f"{names[0]}–{names[-1]} {hm(a)} – {hm(b)}" if len(names) > 1 else f"{names[0]} {hm(a)} – {hm(b)}"
        for names, _d, (a, b) in groups
    ]


def section_page(section):
    """One class on one page: days across (Monday … Friday), lecture 1, 2, 3 … down the side with the time of
    Monday's lecture and its minutes; a day whose time differs shows its own time in the box (Friday). Assembly,
    Break and Dispersal run across as strips, split where a day's time differs; a day that ends earlier has its
    Dispersal right under its last lecture and faint boxes after it (lead, R73)."""
    days = T.days_of(section)
    plans = {d: T._day_plan(T.periods_for(section, d)) for d, _l in days}
    entries = {
        (e.weekday, e.period_id): e for e in section.timetable.select_related("subject", "period", "teacher_staff")
    }
    together = T.partners(entries.values())
    teachers = T._teacher_map([section])
    most = max((len(plans[d][1]) for d, _l in days), default=0)
    ref = days[0][0] if days else 0
    early = {d for d, _l in days if len(plans[d][1]) < most and plans[d][3]}  # Dispersal under the last lecture
    rows = []

    def strips(pick):
        depth = max((len(pick(d)) for d, _l in days), default=0)
        for i in range(depth):
            items = [pick(d)[i] if i < len(pick(d)) else None for d, _l in days]
            if any(items):
                rows.append(_strip_row(items))

    strips(lambda d: plans[d][0])
    for n in range(1, most + 1):
        head = plans[ref][1].get(n) or next((plans[d][1][n] for d, _l in days if n in plans[d][1]), None)
        cells = []
        for d, _l in days:
            p = plans[d][1].get(n)
            if p is None:
                count = len(plans[d][1])
                ends = plans[d][3]
                if d in early and count < n <= count + len(ends):
                    q = ends[n - count - 1]
                    cells.append({"band": True, "name": str(q.kind_name), "time": span_text(q), "mins": minutes(q)})
                else:
                    cells.append({"off": True})
                continue
            own = head is None or (p.starts_at, p.ends_at) != (head.starts_at, head.ends_at)
            cell = {"time": span_text(p) if own else "", "mins": minutes(p) if own else ""}
            e = entries.get((d, p.id))
            if e is not None:
                t = T.teacher_for(e, teachers)
                others = [x for x in together.get(e.group, []) if x.id != section.id] if e.group else []
                cell.update(
                    title=e.subject.name,
                    sub=person_name(t) if t else "",
                    extra=(_("with %(s)s") % {"s": " + ".join(str(x) for x in others)}) if others else "",
                )
            cells.append(cell)
        rows.append({"kind": "lecture", "number": n, "time": span_text(head) if head else "",
                     "mins": minutes(head) if head else "", "cells": cells})  # fmt: skip
        strips(lambda d, n=n: plans[d][2].get(n, []) if n < len(plans[d][1]) or d not in early else [])
    strips(lambda d: [] if d in early else plans[d][3])
    lectures = sum(1 for r in rows if r["kind"] == "lecture")
    week = sum(len(plans[d][1]) for d, _l in days)
    daily = {len(plans[d][1]) for d, _l in days if d < 4}
    meta = []
    if section.class_teacher_name:
        meta.append((_("Class Teacher:"), section.class_teacher_name))
    meta += [("", x) for x in _day_spans(days, plans)]
    if week:
        per_day = _("%(n)s lectures a day") % {"n": daily.pop()} if len(daily) == 1 else ""
        meta.append(("", " · ".join(x for x in [per_day, _("%(n)s a week") % {"n": week}] if x)))
    return {
        "kind": "section", "big": _("Class %(s)s") % {"s": section}, "label": _("Class timetable"),
        "session": str(section.session), "meta": meta, "days": [str(label) for _d, label in days], "rows": rows,
        "sizes": _sizes(lectures, len(rows) - lectures), "name": str(section),
    }  # fmt: skip


def teacher_page(branch, session, teacher):
    """The same page for a teacher: lecture 1, 2, 3 … down (the number of the lecture in the class's day), the
    class-section and subject in each box, free lectures left white; a box whose time differs from the row's shows
    its own time (R73)."""
    from collections import Counter

    grid = T.teacher_grid(branch, session, teacher)
    days = grid["days"]
    numbers, by_slot, times = {}, {}, {}
    for r in grid["rows"]:
        for d_i, items in enumerate(r["cells"]):
            for e in items:
                key = (e.section_id, e.weekday)
                if key not in numbers:
                    lectures = [p for p in T.periods_for(e.section, e.weekday) if not p.is_break]
                    numbers[key] = {p.id: i for i, p in enumerate(lectures, 1)}
                n = numbers[key].get(e.period_id)
                if n is None:
                    continue
                by_slot.setdefault((n, d_i), e)
                times.setdefault(n, Counter())[(e.period.starts_at, e.period.ends_at)] += 1 if e.weekday < 4 else 0
    most = max((n for n, _d in by_slot), default=0)
    rows = []
    for n in range(1, most + 1):
        common = times.get(n, Counter()).most_common(1)
        head = common[0][0] if common and common[0][1] else None
        cells = []
        for d_i, _day in enumerate(days):
            e = by_slot.get((n, d_i))
            if e is None:
                cells.append({})
                continue
            own = head is None or (e.period.starts_at, e.period.ends_at) != head
            cells.append({"time": span_text(e.period) if own else "", "mins": minutes(e.period) if own else "",
                          "title": e.where, "sub": e.subject.name})  # fmt: skip
        label = f"{hm(head[0])}–{hm(head[1])}" if head else ""
        mins = (
            _("(%(n)s min)") % {"n": (head[1].hour * 60 + head[1].minute) - (head[0].hour * 60 + head[0].minute)}
            if head else ""
        )  # fmt: skip
        rows.append({"kind": "lecture", "number": n, "time": label, "mins": mins, "cells": cells})
    meta = [("", _("%(n)s lectures a week") % {"n": grid["count"]})]
    return {
        "kind": "teacher", "big": person_name(teacher), "label": _("Teacher timetable"), "session": str(session),
        "meta": meta, "days": [str(label) for _d, label in days], "rows": rows, "sizes": _sizes(len(rows) or 1, 0),
        "name": person_name(teacher),
    }  # fmt: skip


def _day_groups(sig):
    """[(label, [days])]: Monday–Thursday together when every row is the same on those days, else one by one;
    Friday on its own. `sig(day)` gives what must match."""
    same = all(sig(d) == sig(0) for d in (1, 2, 3))
    groups = [(_("Monday–Thursday"), [0])] if same else [(str(DAYS[d]), [d]) for d in range(4)]
    return [*groups, (str(DAYS[4]), [4])]


def grand_by_section(branch, session):
    """Every section down the side, lectures 1, 2, 3 … across; each box the subject's short name and the teacher's
    short name. Returns a page with one table per day group."""
    sections = sections_of(branch, session)
    teachers = T._teacher_map(sections)
    plans = {}
    for s in sections:
        entries = {(e.weekday, e.period_id): e for e in s.timetable.select_related("subject", "teacher_staff")}
        together = T.partners(entries.values())
        for d in range(5):
            lectures = [p for p in T.periods_for(s, d) if not p.is_break]
            cells = []
            for p in lectures:
                e = entries.get((d, p.id))
                if e is None:
                    cells.append({"lines": ["", ""], "time": hm(p.starts_at)})
                    continue
                t = T.teacher_for(e, teachers)
                lines = [e.subject.short or e.subject.name, short_name(t) if t else ""]
                others = [x for x in together.get(e.group, []) if x.id != s.id] if e.group else []
                if others:
                    lines.append("+ " + " + ".join(x.name for x in others))
                cells.append({"lines": lines, "time": hm(p.starts_at)})
            plans[(s.id, d)] = cells

    def sig(d):
        return [[(c["time"], tuple(c["lines"])) for c in plans[(s.id, d)]] for s in sections]

    tables = []
    for label, days in _day_groups(sig):
        d = days[0]
        width = max((len(plans[(s.id, d)]) for s in sections), default=0)
        if not width:
            continue
        rows = []
        for s in sections:
            cells = plans[(s.id, d)]
            rows.append({"name": str(s), "cells": cells + [{"lines": [], "time": ""}] * (width - len(cells))})
        tables.append({"label": label, "head": [str(n) for n in range(1, width + 1)], "rows": rows})
    return {"kind": "grand", "big": _("Grand timetable"), "label": _("Whole school by section"),
            "session": str(session), "title": _("Grand timetable — whole school"), "subtitle": str(session),
            "tables": tables, "font": 7.0, "first": _("Section")}  # fmt: skip


def grand_by_teacher(branch, session):
    """Every teacher down the side, the lecture times across; each box the class-section they are in."""
    loads = [r for r in T.teacher_loads(branch, session) if r["count"]]
    loads.sort(key=lambda r: person_name(r["teacher"]))
    grids = {T.teacher_key(r["teacher"]): T.teacher_grid(branch, session, r["teacher"]) for r in loads}

    def slots_for(d):
        found = set()
        for g in grids.values():
            for row in g["rows"]:
                if row["cells"][d]:
                    found.add((row["period"].starts_at, row["period"].ends_at))
        return sorted(found)

    def cell_map(g, d):
        return {
            (row["period"].starts_at, row["period"].ends_at): [f"{e.where} {e.subject.short or e.subject.name}"
                                                               for e in row["cells"][d]]
            for row in g["rows"] if row["cells"][d]
        }  # fmt: skip

    def sig(d):
        return [sorted(cell_map(g, d).items()) for g in grids.values()]

    tables = []
    for label, days in _day_groups(sig):
        d = days[0]
        slots = slots_for(d)
        if not slots:
            continue
        rows = []
        for r in loads:
            m = cell_map(grids[T.teacher_key(r["teacher"])], d)
            rows.append({"name": person_name(r["teacher"]), "cells": [{"lines": m.get(k, [])} for k in slots]})
        tables.append({"label": label, "head": [hm(a) for a, _b in slots], "rows": rows})
    return {"kind": "grand", "big": _("Grand timetable"), "label": _("Teachers"), "session": str(session),
            "title": _("Grand timetable — teachers"), "subtitle": str(session), "tables": tables, "font": 7.0,
            "first": _("Teacher")}  # fmt: skip


# --- Excel ------------------------------------------------------------------------------------------------------


def workbook(branch, pages):
    """One sheet per page, laid out like the printed page; set to print on A4 landscape, one page wide."""
    from openpyxl import Workbook
    from openpyxl.styles import Alignment, Border, Font, PatternFill, Side

    from apps.exams.views_year import _campus_line

    from .bells import _sheet_title

    campus = _campus_line(branch).replace(", ", " · ")
    wb = Workbook()
    wb.remove(wb.active)
    used = set()
    thin = Side(style="thin", color="B8BCCC")
    box = Border(left=thin, right=thin, top=thin, bottom=thin)
    head_fill, band_fill = PatternFill("solid", fgColor="3E4095"), PatternFill("solid", fgColor="FDF3E3")
    wrap = Alignment(wrap_text=True, vertical="top")
    centre = Alignment(horizontal="center", vertical="center", wrap_text=True)

    def heading(ws, page):
        ws.append(["THE ARQAM SCHOOLS"])
        ws.append([campus])
        ws.append([f"{page['big']} — {page['label']} · {_('Session')} {page['session']}"])
        ws["A1"].font, ws["A2"].font = Font(bold=True, size=16, color="3E4095"), Font(bold=True, color="4B4E78")
        ws["A3"].font = Font(bold=True, size=13)
        meta = "     ".join(f"{k} {v}".strip() for k, v in page.get("meta", []))
        ws.append([meta])
        ws.append([])

    def head_row(ws, values):
        ws.append(values)
        for c in ws[ws.max_row]:
            c.font, c.fill, c.alignment, c.border = Font(bold=True, color="FFFFFF"), head_fill, centre, box

    for page in pages:
        ws = wb.create_sheet(_sheet_title(page.get("name") or page["big"], used))
        heading(ws, page)
        if page["kind"] in ("section", "teacher"):
            head_row(ws, ["", *page["days"]])
            for r in page["rows"]:
                if r["kind"] == "strip":
                    ws.append([""])
                    row, col = ws.max_row, 2
                    for c in r["cells"]:
                        if not c["blank"]:
                            cell = ws.cell(row=row, column=col, value=f"{c['name']}  {c['time']} {c['mins']}")
                            cell.fill, cell.alignment, cell.font = band_fill, centre, Font(bold=True, color="A3661D")
                        if c["span"] > 1:
                            ws.merge_cells(start_row=row, start_column=col, end_row=row, end_column=col + c["span"] - 1)
                        col += c["span"]
                    continue
                values = ["\n".join(x for x in [str(r["number"]), r["time"], r["mins"]] if x)]
                for c in r["cells"]:
                    if c.get("off"):
                        values.append("")
                    elif c.get("band"):
                        values.append(f"{c['name']}\n{c['time']} {c['mins']}")
                    else:
                        lines = [f"{c['time']} {c['mins']}".strip(), c.get("title", ""), c.get("sub", ""),
                                 c.get("extra", "")]  # fmt: skip
                        values.append("\n".join(x for x in lines if x))
                ws.append(values)
                for i, cell in enumerate(ws[ws.max_row]):
                    cell.alignment, cell.border = centre, box
                    if i and r["cells"][i - 1].get("band"):
                        cell.fill = band_fill
                ws.row_dimensions[ws.max_row].height = 46
            widths = [14] + [24] * len(page["days"])
        else:
            width = 0
            for t in page["tables"]:
                ws.append([t["label"]])
                ws.cell(row=ws.max_row, column=1).font = Font(bold=True, size=12)
                head_row(ws, [page["first"], *t["head"]])
                for r in t["rows"]:
                    ws.append([r["name"], *["\n".join(x for x in c["lines"] if x) for c in r["cells"]]])
                    for cell in ws[ws.max_row]:
                        cell.alignment, cell.border = wrap, box
                ws.append([])
                width = max(width, len(t["head"]))
            widths = [18] + [13] * width
        from openpyxl.utils import get_column_letter

        for i, w in enumerate(widths, 1):
            ws.column_dimensions[get_column_letter(i)].width = w
        ws.page_setup.orientation = "landscape"
        ws.page_setup.paperSize = ws.PAPERSIZE_A4
        ws.page_setup.fitToWidth, ws.page_setup.fitToHeight = 1, 0
        ws.sheet_properties.pageSetUpPr.fitToPage = True
    if not wb.sheetnames:
        wb.create_sheet("Timetable")
    out = io.BytesIO()
    wb.save(out)
    return out.getvalue()

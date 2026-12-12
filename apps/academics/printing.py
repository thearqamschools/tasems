"""R71 (project lead, 12 Dec 2026): timetables to print, as PDF or as Excel — one section or teacher per A4 landscape
page, all sections of the school or of one class, chosen sections, every teacher, and the grand timetable of the
whole school (sections down the side, lectures across; and the same by teacher). A4 only (lead)."""

import io

from django.utils.translation import gettext as _

from apps.core.templatetags.tasems_tags import person_name

from . import timetable as T
from .models import WEEKDAYS, Section

DAYS = dict(WEEKDAYS)
AVAILABLE_PT = 495  # A4 landscape height less the margins and the page heading, in points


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


def _fit(lectures, bands):
    """The font size (pt) that keeps a section's week on one page: smaller when the day is long."""
    size = (AVAILABLE_PT - 4 * lectures - 4 * bands - 6) / (3.6 * lectures + 1.2 * bands + 1.2 or 1)
    return round(max(6.0, min(11.5, size)), 1)


def section_page(section):
    week, friday = T.grid(section, only=range(4)), T.grid(section, only=[4])
    grids = [g for g in (week, friday) if g["days"] and g["rows"]]

    def counts(g):
        return sum(1 for r in g["rows"] if r["kind"] == "lecture"), sum(1 for r in g["rows"] if r["kind"] == "band")

    sizes = [_fit(*counts(g)) for g in grids] or [10.0]
    teacher = section.class_teacher_name
    return {
        "kind": "section", "title": f"{_('Timetable')} · {section}",
        "subtitle": " · ".join(x for x in [
            str(section.session), _("Class teacher: %(t)s") % {"t": teacher} if teacher else "",
            _("Bell times: %(b)s") % {"b": T.bell_set_for(section).name} if T.bell_set_for(section) else "",
        ] if x),
        "grids": grids, "font": min(sizes), "name": str(section),
    }  # fmt: skip


def teacher_page(branch, session, teacher):
    grid = T.teacher_grid(branch, session, teacher)
    rows = len(grid["rows"]) or 1
    font = round(max(6.5, min(10.5, (AVAILABLE_PT - 30) / (rows * 2.7 + 1.5))), 1)
    return {
        "kind": "teacher", "title": f"{_('Timetable')} · {person_name(teacher)}",
        "subtitle": " · ".join([str(session), _("%(n)s lectures a week") % {"n": grid["count"]}]),
        "grid": grid, "font": font, "name": person_name(teacher),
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
                    cells.append({"lines": ["", ""], "time": f"{p.starts_at:%H:%M}"})
                    continue
                t = T.teacher_for(e, teachers)
                lines = [e.subject.short or e.subject.name, short_name(t) if t else ""]
                others = [x for x in together.get(e.group, []) if x.id != s.id] if e.group else []
                if others:
                    lines.append("+ " + " + ".join(x.name for x in others))
                cells.append({"lines": lines, "time": f"{p.starts_at:%H:%M}"})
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
    return {"kind": "grand", "title": _("Grand timetable — whole school"), "subtitle": str(session),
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
        tables.append({"label": label, "head": [f"{a:%H:%M}" for a, _b in slots], "rows": rows})
    return {"kind": "grand", "title": _("Grand timetable — teachers"), "subtitle": str(session), "tables": tables,
            "font": 7.0, "first": _("Teacher")}  # fmt: skip


# --- Excel ------------------------------------------------------------------------------------------------------


def workbook(branch, pages):
    """One sheet per page, laid out like the printed page; set to print on A4 landscape, one page wide."""
    from openpyxl import Workbook
    from openpyxl.styles import Alignment, Border, Font, PatternFill, Side

    from .bells import _sheet_title

    wb = Workbook()
    wb.remove(wb.active)
    used = set()
    thin = Side(style="thin", color="B8BCCC")
    box = Border(left=thin, right=thin, top=thin, bottom=thin)
    head_fill, band_fill = PatternFill("solid", fgColor="3E4095"), PatternFill("solid", fgColor="FBE3BD")
    wrap = Alignment(wrap_text=True, vertical="top")
    centre = Alignment(horizontal="center", vertical="center", wrap_text=True)

    def heading(ws, page):
        ws.append([branch.name if "Arqam" in branch.name else f"The Arqam Schools — {branch.name}"])
        ws.append([page["title"]])
        ws.append([page["subtitle"]])
        ws["A1"].font, ws["A2"].font = Font(bold=True, color="3E4095"), Font(bold=True, size=13)
        ws.append([])

    def head_row(ws, values):
        ws.append(values)
        for c in ws[ws.max_row]:
            c.font, c.fill, c.alignment, c.border = Font(bold=True, color="FFFFFF"), head_fill, centre, box

    for page in pages:
        ws = wb.create_sheet(_sheet_title(page.get("name") or page["title"], used))
        heading(ws, page)
        if page["kind"] == "section":
            for g in page["grids"]:
                head_row(ws, [_("Period"), *[str(label) for _d, label in g["days"]]])
                for r in g["rows"]:
                    if r["kind"] == "band":
                        values, col = [""], 2
                        ws.append(values)
                        row = ws.max_row
                        for c in r["cells"]:
                            q = c["period"]
                            text = f"{q.kind_name} {q.starts_at:%H:%M}–{q.ends_at:%H:%M}" if q else ""
                            ws.cell(row=row, column=col, value=text)
                            if c["span"] > 1:
                                ws.merge_cells(
                                    start_row=row, start_column=col, end_row=row, end_column=col + c["span"] - 1
                                )
                            cell = ws.cell(row=row, column=col)
                            cell.alignment, cell.border = centre, box
                            if c["period"]:
                                cell.fill = band_fill
                            col += c["span"]
                        continue
                    values = [r["number"]]
                    for c in r["cells"]:
                        if not c["period"]:
                            values.append("")
                            continue
                        lines = [f"{c['period'].starts_at:%H:%M}–{c['period'].ends_at:%H:%M}"]
                        if c["entry"]:
                            lines.append(c["entry"].subject.name)
                            if c["teacher"]:
                                lines.append(person_name(c["teacher"]))
                            if c.get("partners"):
                                lines.append(_("Combined:") + " " + " + ".join(str(x) for x in c["partners"]))
                        values.append("\n".join(lines))
                    ws.append(values)
                    for cell in ws[ws.max_row]:
                        cell.alignment, cell.border = wrap, box
                    ws.cell(row=ws.max_row, column=1).alignment = centre
                ws.append([])
            widths = [8] + [24] * 5
        elif page["kind"] == "teacher":
            g = page["grid"]
            head_row(ws, [_("Time"), *[str(label) for _d, label in g["days"]]])
            for r in g["rows"]:
                values = [f"{r['period'].starts_at:%H:%M}–{r['period'].ends_at:%H:%M}"]
                for entries in r["cells"]:
                    values.append("\n".join(f"{e.where} · {e.subject.name}" for e in entries))
                ws.append(values)
                for cell in ws[ws.max_row]:
                    cell.alignment, cell.border = wrap, box
            widths = [13] + [26] * 5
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

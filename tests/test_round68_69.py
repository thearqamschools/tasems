"""Rounds 68–69 (project lead, 12 Dec 2026): each bell row has a Type (Assembly, Assembly Manual, Circle Time,
Period, Break, Dispersal) instead of a name and a Lecture / Break switch; only Periods are numbered; nothing comes
after Dispersal. On the timetable (not the editor) Friday stands apart with its own times and bands."""

import datetime as dt
import importlib
import io

import pytest
from django.apps import apps as django_apps
from django.core.files.uploadedfile import SimpleUploadedFile

from apps.academics import bells as B
from apps.academics.models import BellSet, Period

from .test_round60 import school  # noqa: F401 (fixture)

pytestmark = pytest.mark.django_db
URL = "/academics/timetable/bell-times/"


def _row(bell, days, start, end, label="", brk=False, note=""):
    h, m = map(int, start.split(":"))
    h2, m2 = map(int, end.split(":"))
    return Period.objects.create(
        branch=bell.branch, bell_set=bell, days=days, number=Period.objects.filter(bell_set=bell).count() + 1,
        label=label, is_break=brk, note=note, starts_at=dt.time(h, m), ends_at=dt.time(h2, m2),
    )  # fmt: skip


def test_type_list_replaces_name_and_switch(school, login_as):  # noqa: F811
    bell = BellSet.objects.create(branch=school["branch"], name="Trial")
    client = login_as(school["principal"])
    data = {
        "action": "save", "p-TOTAL_FORMS": "4", "p-INITIAL_FORMS": "0", "p-MIN_NUM_FORMS": "0",
        "p-MAX_NUM_FORMS": "1000",
        "p-0-kind": "circle_time", "p-0-note": "", "p-0-starts_at": "08:00", "p-0-ends_at": "08:15",
        "p-1-kind": "period", "p-1-note": "", "p-1-starts_at": "08:15", "p-1-ends_at": "08:50",
        "p-2-kind": "assembly_manual", "p-2-note": "", "p-2-starts_at": "07:50", "p-2-ends_at": "08:00",
        "p-3-kind": "dispersal", "p-3-note": "", "p-3-starts_at": "08:50", "p-3-ends_at": "09:00",
    }  # fmt: skip
    assert client.post(f"{URL}?set={bell.id}&day=mon_thu", data).status_code == 302
    rows = list(Period.objects.filter(bell_set=bell).order_by("starts_at"))
    assert [(p.kind, p.label, p.is_break) for p in rows] == [
        ("assembly_manual", "Assembly Manual", True), ("circle_time", "Circle Time", True),
        ("period", "", False), ("dispersal", "Dispersal", True),
    ]  # fmt: skip
    page = client.get(f"{URL}?set={bell.id}&day=mon_thu").content.decode()
    assert 'class="bell-kind"' in page and "is_break" not in page and 'name="p-0-label"' not in page
    assert "📖" in page and "⭕" in page and "🎒" in page  # icons instead of numbers
    assert "Add a period before Dispersal (starts 08:50)" in page


def test_nothing_after_dispersal(school):  # noqa: F811
    bell = BellSet.objects.create(branch=school["branch"], name="Trial")
    _row(bell, "mon_thu", "08:00", "08:40")
    _row(bell, "mon_thu", "08:40", "08:50", "Dispersal", True)
    assert not any("after Dispersal" in t for _ok, t, _k in B.checks(bell))
    _row(bell, "mon_thu", "08:50", "09:30")
    assert any("comes after Dispersal" in t for ok, t, _k in B.checks(bell) if not ok)


def test_old_rows_are_mapped_by_name(school):  # noqa: F811
    bell = BellSet.objects.create(branch=school["branch"], name="Trial")
    a = _row(bell, "", "08:00", "08:10", "assembly", True)
    lunch = _row(bell, "", "10:00", "10:20", "Lunch", True)
    named = _row(bell, "", "08:10", "08:45", "Maths club", False, "Hall")
    migration = importlib.import_module("apps.academics.migrations.0016_r68_period_kinds")
    migration.forward(django_apps, None)
    for p in (a, lunch, named):
        p.refresh_from_db()
    assert (a.label, a.kind) == ("Assembly", "assembly")
    assert (lunch.label, lunch.kind, lunch.note) == ("Break", "break", "Lunch")
    assert (named.label, named.kind, named.note) == ("", "period", "Maths club · Hall")


def test_excel_has_one_type_column_and_reads_old_files(school, login_as):  # noqa: F811
    from openpyxl import Workbook, load_workbook

    client = login_as(school["principal"])
    wb = load_workbook(io.BytesIO(client.get(f"{URL}?excel=1").content))
    ws = wb["Classes 3–5"]
    assert [ws.cell(row=7, column=c).value for c in range(1, 7)] == ["Days", "Type", "Note", "Starts", "Ends", None]
    types = {ws.cell(row=r, column=2).value for r in range(8, ws.max_row + 1)}
    assert {"Period", "Break", "Dispersal"} <= types
    # a file from before Round 68, with Name and Break columns, still reads
    old = Workbook()
    sh = old.active
    sh.title = "Old"
    sh["A1"], sh["B1"] = "Name", "Old set"
    for c, h in enumerate(["Days", "Name", "Note", "Starts", "Ends", "Break"], 1):
        sh.cell(row=7, column=c, value=h)
    sh.append(["Every day", "Assembly", "", "08:00", "08:10", "Yes"])
    sh.append(["Every day", "", "", "08:10", "08:45", "No"])
    sh.append(["Every day", "Lunch", "", "08:45", "09:00", "Yes"])
    out = io.BytesIO()
    old.save(out)
    plan = B.parse(school["branch"], out.getvalue())
    assert not plan["errors"]
    assert [r[1:3] + [r[5]] for r in plan["sets"][0]["rows"]] == [
        ["Assembly", "", True], ["", "", False], ["Break", "Lunch", True],
    ]  # fmt: skip
    # a new-style file with a wrong type is refused
    ws.cell(row=8, column=2, value="Lunch time")
    out = io.BytesIO()
    wb.save(out)
    client.post(URL, {"action": "upload", "file": SimpleUploadedFile("bells.xlsx", out.getvalue())})
    assert "Type must be one of" in client.get(f"{URL}?preview=1").content.decode()


def test_friday_stands_apart_on_the_timetable(school, login_as):  # noqa: F811
    client = login_as(school["principal"])
    page = client.get(f"/academics/section/{school['three'].id}/timetable/").content.decode()
    assert page.count("<table") == 2 and 'class="tt-split two"' in page
    week, friday = page.split("tt-fri", 1)
    assert "Thursday" in week and ">Friday</th>" not in week
    friday = friday.split("</table>", 1)[0]
    assert ">Friday</th>" in friday and "tt-none" not in friday  # no empty rows under Friday
    assert friday.rstrip().endswith("</tbody>") and "Dispersal" in friday.split("tt-n")[-1]  # right after the last
    editor = client.get(f"/academics/section/{school['three'].id}/timetable/?edit=1").content.decode()
    assert editor.count("<table") == 1 and ">Friday</th>" in editor

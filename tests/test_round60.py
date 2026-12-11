"""R60 (project lead, 11 Dec 2026): bell times by day tabs (no Saturday since R62), numbers by start time, checks, Excel
download / upload with a preview; the timetable home in 3 steps; teachers' load and who is free; the editor's
subject palette with lectures a week; one day at a time on phones."""

import datetime as dt
import io

import pytest
from django.core.files.uploadedfile import SimpleUploadedFile

from apps.academics import bell_presets
from apps.academics import bells as B
from apps.academics import timetable as T
from apps.academics.models import (
    BellSet,
    ClassLevel,
    Period,
    Section,
    SectionSubject,
    Subject,
    TimetableEntry,
    TimetableSetting,
)
from apps.accounts.models import Scope

pytestmark = pytest.mark.django_db
URL = "/academics/timetable/bell-times/"


def _staff(branch, code, name):
    from apps.hr.models import Employee

    return Employee.objects.create(
        branch=branch, code=code, full_name=name, gender="female", designation="Teacher", staff_type="teaching",
        joined_on=dt.date(2026, 4, 1),
    )  # fmt: skip


@pytest.fixture
def school(org, make_user):
    branch, session = org["samanabad"], org["session"]
    three = Section.objects.create(
        branch=branch, session=session, class_level=ClassLevel.objects.get(code="class-3"), name="Rose"
    )
    four = Section.objects.create(
        branch=branch, session=session, class_level=ClassLevel.objects.get(code="class-4"), name="Lily"
    )
    bell_presets.load(branch)
    return {
        "branch": branch, "three": three, "four": four, "bell": BellSet.objects.get(branch=branch, name="Classes 3–5"),
        "principal": make_user("principal", Scope.BRANCH, branch),
        "aisha": _staff(branch, "T1", "Aisha Khan"), "saba": _staff(branch, "T2", "Saba Noor"),
    }  # fmt: skip


def test_sets_in_class_order_and_day_tabs(school, login_as):
    names = [b.name for b in B.ordered(BellSet.objects.filter(branch=school["branch"]))]
    assert names == ["Play Group & Nursery", "Prep", "Class 1–2", "Classes 3–5", "Girls 6–10", "Boys 6–10"]
    client = login_as(school["principal"])
    page = client.get(f"{URL}?set={school['bell'].id}&day=fri").content.decode()
    assert page.index("Play Group &amp; Nursery") < page.index("Prep") < page.index("Boys 6–10")
    for tab in ("Every day", "Monday–Thursday", "Friday"):
        assert tab in page
    assert "Saturday" not in page and "day=sat" not in page  # R62: Saturday is off
    assert "Load school bell times" not in page and "Save Friday" in page and "Three – Five" in page
    assert 'name="p-0-number"' not in page and 'name="p-0-days"' not in page  # no No. or Days to type


def test_saving_a_day_numbers_by_start_time(school, login_as):
    bell = BellSet.objects.create(branch=school["branch"], name="Trial")
    client = login_as(school["principal"])
    data = {
        "action": "save", "p-TOTAL_FORMS": "3", "p-INITIAL_FORMS": "0", "p-MIN_NUM_FORMS": "0",
        "p-MAX_NUM_FORMS": "1000",
        "p-0-label": "", "p-0-note": "", "p-0-starts_at": "09:00", "p-0-ends_at": "09:40", "p-0-is_break": "False",
        "p-1-label": "Assembly", "p-1-note": "", "p-1-starts_at": "08:30", "p-1-ends_at": "09:00",
        "p-1-is_break": "True",
        "p-2-label": "", "p-2-note": "", "p-2-starts_at": "09:40", "p-2-ends_at": "10:20", "p-2-is_break": "False",
    }  # fmt: skip
    r = client.post(f"{URL}?set={bell.id}&day=fri", data)
    assert r.status_code == 302
    fri = list(Period.objects.filter(bell_set=bell, days="fri").order_by("number"))
    assert [(p.number, p.label, p.starts_at) for p in fri] == [
        (1, "Assembly", dt.time(8, 30)), (2, "", dt.time(9, 0)), (3, "", dt.time(9, 40)),
    ]  # fmt: skip


def test_saturday_is_off(school, login_as):
    """R62 (lead, 11 Dec 2026): no Saturday tab, column or bell — even for a class marked as coming on Saturdays or
    a set with Saturday rows from before."""
    three = school["three"]
    three.class_level.attends_on_saturday = True
    three.class_level.save()
    Period.objects.create(branch=school["branch"], bell_set=school["bell"], days="sat", number=1,
                          starts_at=dt.time(8, 0), ends_at=dt.time(8, 40))  # fmt: skip
    assert [d for d, _l in T.days_of(three)] == [0, 1, 2, 3, 4]
    assert T.periods_for(three, 5) == [] and T.lecture_slots(school["branch"], 5) == []
    assert all(p.days != "sat" for p in T.periods_for(three, 0))
    client = login_as(school["principal"])
    page = client.get(f"/academics/section/{three.id}/timetable/").content.decode()
    assert "Saturday" not in page
    assert client.get(f"{URL}?set={school['bell'].id}&day=sat").status_code in (200, 302)


def test_duplicate_rows_move_to_every_day_with_their_lectures(school, login_as):
    bell = school["bell"]
    texts = [t for _ok, t, key in B.checks(bell) if key]
    assert any("Assembly" in t for t in texts)
    english = Subject.objects.get(code="english")
    assembly_fri = Period.objects.get(bell_set=bell, days="fri", label="Assembly")
    first_fri = Period.objects.filter(bell_set=bell, days="fri", is_break=False).order_by("starts_at").first()
    TimetableEntry.objects.create(branch=school["branch"], section=school["three"], weekday=4, period=first_fri,
                                  subject=english)  # fmt: skip
    key = next(key for _ok, t, key in B.checks(bell) if key and "Assembly 08:30" in t)
    client = login_as(school["principal"])
    client.post(f"{URL}?set={bell.id}&day=mon_thu", {"action": "merge", "period": key})
    assert not Period.objects.filter(pk=assembly_fri.pk).exists()
    every = Period.objects.get(bell_set=bell, days="", label="Assembly")
    assert every.number == 1
    assert [p.label for p in T.periods_for(school["three"], 4)][0] == "Assembly"
    assert [p.label for p in T.periods_for(school["three"], 0)][0] == "Assembly"
    assert TimetableEntry.objects.filter(section=school["three"]).count() == 1  # the lecture stays


def test_copy_day_only_into_an_empty_day(school):
    bell = school["bell"]
    assert B.copy_day(bell, "fri", "mon_thu") is None  # never replaces
    Period.objects.filter(bell_set=bell, days="fri").delete()
    n = B.copy_day(bell, "mon_thu", "fri")
    assert (
        n
        == Period.objects.filter(bell_set=bell, days="fri").count()
        == Period.objects.filter(bell_set=bell, days="mon_thu").count()
    )


def test_checks_find_overlap_and_gap(school):
    bell = school["bell"]
    p = Period.objects.filter(bell_set=bell, days="fri", is_break=False).order_by("starts_at")[1]
    p.starts_at = dt.time(p.starts_at.hour, p.starts_at.minute - 5) if p.starts_at.minute >= 5 else p.starts_at
    p.save()
    texts = [t for ok, t, _k in B.checks(bell) if not ok]
    assert any("overlap" in t for t in texts)


def test_excel_round_trip_preview_then_save(school, login_as):
    from openpyxl import load_workbook

    client = login_as(school["principal"])
    r = client.get(f"{URL}?excel=1")
    assert r.status_code == 200 and r["Content-Type"].startswith("application/vnd.openxmlformats")
    wb = load_workbook(io.BytesIO(r.content))
    assert wb.sheetnames[:2] == ["Play Group & Nursery", "Prep"] and "How to fill" in wb.sheetnames
    assert "New set" in wb.sheetnames
    ws = wb["Classes 3–5"]
    assert ws["B1"].value == "Classes 3–5" and ws["A7"].value == "Days"
    english = Subject.objects.get(code="english")
    first = T.periods_for(school["three"], 0)
    lecture = next(p for p in first if not p.is_break)
    TimetableEntry.objects.create(branch=school["branch"], section=school["three"], weekday=0, period=lecture,
                                  subject=english)  # fmt: skip
    # change every Monday–Thursday time by 10 minutes later, and add a new set
    for row in ws.iter_rows(min_row=8):
        if row[0].value == "Monday–Thursday":
            for c in (row[3], row[4]):
                h, m = map(int, c.value.split(":"))
                c.value = f"{h + (m + 10) // 60:02d}:{(m + 10) % 60:02d}"
    new = wb["New set"]
    new["B1"], new["B2"], new["B3"], new["B4"] = "Class 10 Boys", "Ten", "Ten", "Boys"
    new.append(["Friday", "", "", "08:00", "08:40", "No"])
    new.append(["Friday", "", "", "8:40 AM", "9:20 AM", ""])
    new.append(["Saturday", "", "", "09:20", "10:00", "No"])  # R62: Saturday is off — refused
    new.append(["Friday", "", "", "10:00", "09:00", "No"])  # a mistake
    out = io.BytesIO()
    wb.save(out)
    upload = SimpleUploadedFile("bells.xlsx", out.getvalue())
    r = client.post(URL, {"action": "upload", "file": upload})
    assert r.status_code == 302 and "preview=1" in r["Location"]
    page = client.get(f"{URL}?preview=1").content.decode()
    assert "is not after Starts" in page and 'value="apply"' not in page  # mistakes block saving
    assert "Days must be Every day, Monday–Thursday or Friday" in page
    # fix the mistakes and upload again
    new.delete_rows(new.max_row - 1, 2)
    out = io.BytesIO()
    wb.save(out)
    client.post(URL, {"action": "upload", "file": SimpleUploadedFile("bells.xlsx", out.getvalue())})
    page = client.get(f"{URL}?preview=1").content.decode()
    assert 'value="apply"' in page and "New set with 2 rows" in page and "Monday–Thursday:" in page
    assert not BellSet.objects.filter(name="Class 10 Boys").exists()  # nothing saved yet
    client.post(URL, {"action": "apply"})
    ten = BellSet.objects.get(branch=school["branch"], name="Class 10 Boys")
    assert ten.gender_group == "boys" and ten.from_level.code == "class-10"
    assert list(Period.objects.filter(bell_set=ten).values_list("days", "starts_at")) == [
        ("fri", dt.time(8, 0)), ("fri", dt.time(8, 40)),
    ]  # fmt: skip
    lecture.refresh_from_db()
    assert lecture.starts_at.minute % 5 == 0 and TimetableEntry.objects.filter(period=lecture).exists()
    moved = T.periods_for(school["three"], 0)
    assert moved[0].starts_at == dt.time(8, 40)  # 8:30 + 10 minutes; the lecture kept its subject


def test_bad_file_is_refused(school, login_as):
    client = login_as(school["principal"])
    client.post(URL, {"action": "upload", "file": SimpleUploadedFile("x.xlsx", b"not excel")})
    page = client.get(f"{URL}?preview=1").content.decode()
    assert "could not be read" in page


def test_home_steps_classes_and_teachers(school, login_as):
    english = Subject.objects.get(code="english")
    for s in (school["three"], school["four"]):
        SectionSubject.objects.create(
            branch=school["branch"], section=s, subject=english, teacher_staff=school["aisha"]
        )
    lecture = next(p for p in T.periods_for(school["three"], 0) if not p.is_break)
    T.save_grid(school["three"], {(0, lecture.id): english}, school["principal"])
    client = login_as(school["principal"])
    page = client.get("/academics/timetable/").content.decode()
    assert "1 · Bell times" in page and "2 · Subject teachers" in page and "3 · Timetables" in page
    assert "Classes 3–5" in page and str(school["three"]) in page
    teachers = client.get("/academics/timetable/?tab=teachers").content.decode()
    assert "Aisha Khan" in teachers and "Who is free?" in teachers
    client.post("/academics/timetable/", {"action": "limit", "max_periods_week": "30"})
    assert TimetableSetting.objects.get(branch=school["branch"]).max_periods_week == 30
    first = next(p for p in T.periods_for(school["three"], 0) if not p.is_break)
    free, busy = T.who_is_free(school["branch"], school["three"].session, 0, first.starts_at, first.ends_at)
    assert school["saba"] in free and [b[0] for b in busy] == [school["aisha"]]
    assert "No teacher is in two classes" in client.get("/academics/timetable/?tab=clashes").content.decode()


def test_lectures_a_week_and_editor_palette(school, login_as):
    client = login_as(school["principal"])
    english = Subject.objects.get(code="english")
    three = school["three"]
    page = client.get(f"/academics/section/{three.id}/subjects/").content.decode()
    assert "Lectures a week" in page
    rows = T.subjects_of(three)
    data = {f"s_{s.id}": "" for s, _t in rows}
    data.update({f"s_{english.id}": str(school["aisha"].id), "add_subject": str(english.id),
                 "add_teacher": str(school["aisha"].id), f"w_{english.id}": "6"})  # fmt: skip
    client.post(f"/academics/section/{three.id}/subjects/", data)
    assert SectionSubject.objects.get(section=three, subject=english).periods_week == 6
    edit = client.get(f"/academics/section/{three.id}/timetable/?edit=1").content.decode()
    assert 'class="tt-chip' in edit and "tt-editor-data" in edit and "Copy Thursday to Friday" in edit
    assert "Aisha Khan" in edit and "/6" in edit


def test_editor_shows_other_class_clash(school):
    english = Subject.objects.get(code="english")
    for s in (school["three"], school["four"]):
        SectionSubject.objects.create(
            branch=school["branch"], section=s, subject=english, teacher_staff=school["aisha"]
        )
    p = next(p for p in T.periods_for(school["four"], 0) if not p.is_break)
    TimetableEntry.objects.create(branch=school["branch"], section=school["four"], weekday=0, period=p, subject=english)
    busy = T.busy_elsewhere(school["three"])
    assert busy[f"0_{p.id}"] == {T.key_text(school["aisha"]): str(school["four"])}


def test_phone_day_view(school, login_as):
    client = login_as(school["principal"])
    page = client.get(f"/academics/section/{school['three'].id}/timetable/").content.decode()
    assert "data-tt-phone" in page and 'data-day-panel="4"' in page

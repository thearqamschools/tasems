"""R41: the school's bell times (Monday–Thursday and Friday, boys and girls sets) and the class timetable where every
lecture has a subject and a teacher; a teacher is never in two places at once."""

import datetime as dt

import pytest

from apps.academics import bell_presets
from apps.academics import timetable as T
from apps.academics.models import BellSet, ClassLevel, Period, Section, SectionSubject, Subject, TimetableEntry
from apps.accounts.models import Scope

pytestmark = pytest.mark.django_db


def _staff(branch, code, name):
    from apps.hr.models import Employee

    return Employee.objects.create(
        branch=branch, code=code, full_name=name, gender="female", designation="Teacher", staff_type="teaching",
        joined_on=dt.date(2026, 4, 1),
    )  # fmt: skip


@pytest.fixture
def school(org, make_user):
    branch, session = org["samanabad"], org["session"]
    six = ClassLevel.objects.get(code="class-6")
    secs = {
        name: Section.objects.create(branch=branch, session=session, class_level=six, name=name, gender_group=gender)
        for name, gender in (("Rose", "girls"), ("Pansy", "boys"))
    }
    three = Section.objects.create(
        branch=branch, session=session, class_level=ClassLevel.objects.get(code="class-3"), name="Rose"
    )
    bell_presets.load(branch)
    return {
        "branch": branch, "rose": secs["Rose"], "pansy": secs["Pansy"], "three": three,
        "principal": make_user("principal", Scope.BRANCH, branch),
        "aisha": _staff(branch, "T1", "Aisha Khan"), "saba": _staff(branch, "T2", "Saba Noor"),
    }  # fmt: skip


def _lecture(section, day, n):
    return [p for p in T.periods_for(section, day) if not p.is_break][n - 1]


def test_school_bell_times_load_with_friday_and_boys_girls_sets(school):
    assert BellSet.objects.filter(branch=school["branch"]).count() == 6
    assert T.bell_set_for(school["rose"]).name == "Girls 6–10"
    assert T.bell_set_for(school["pansy"]).name == "Boys 6–10"
    assert T.bell_set_for(school["three"]).name == "Classes 3–5"
    mon = T.periods_for(school["rose"], 0)
    fri = T.periods_for(school["rose"], 4)
    assert [p.starts_at for p in mon][:2] == [dt.time(8, 30), dt.time(8, 40)]
    assert sum(not p.is_break for p in mon) == 8 and sum(not p.is_break for p in fri) == 6
    assert fri[-1].label == "Dispersal" and fri[-1].ends_at == dt.time(12, 0)
    girls_break = next(p for p in mon if p.label == "Break")
    boys_break = next(p for p in T.periods_for(school["pansy"], 0) if p.label == "Break")
    assert girls_break.starts_at == dt.time(11, 0) and boys_break.starts_at == dt.time(11, 35)
    nursery = BellSet.objects.get(name="Play Group & Nursery")
    assert not Period.objects.filter(bell_set=nursery).exclude(note="").exists()  # R43: no activity names
    # loading again keeps what timetables use (R43: times refreshed in place)
    english = Subject.objects.get(code="english")
    T.save_grid(school["rose"], {(0, _lecture(school["rose"], 0, 1).id): english}, school["principal"])
    loaded, kept = bell_presets.load(school["branch"])
    assert "Girls 6–10" in kept and "Girls 6–10" not in loaded
    assert TimetableEntry.objects.filter(section=school["rose"]).count() == 1


def test_grid_lays_out_lectures_with_each_days_times(school):
    g = T.grid(school["rose"])
    assert g["lectures"] == 8
    lecture_rows = [r for r in g["rows"] if r["kind"] == "lecture"]
    assert len(lecture_rows) == 8
    first = lecture_rows[0]["cells"]
    assert first[0]["period"].starts_at == dt.time(8, 40) and first[4]["period"].ends_at == dt.time(9, 10)
    assert lecture_rows[6]["cells"][4]["period"] is None  # no 7th lecture on Friday
    bands = [r for r in g["rows"] if r["kind"] == "band"]
    assert bands[0]["cells"][0]["span"] == 4  # Monday–Thursday assembly is one band


def test_each_lecture_gets_a_subject_and_teacher_and_clashes_are_refused(school, login_as):
    english = Subject.objects.get(code="english")
    rose, pansy = school["rose"], school["pansy"]
    SectionSubject.objects.create(branch=school["branch"], section=rose, subject=english, teacher_staff=school["aisha"])
    SectionSubject.objects.create(branch=school["branch"], section=pansy, subject=english)  # no subject teacher yet
    client = login_as(school["principal"])
    p1 = _lecture(rose, 0, 1)
    f1 = _lecture(rose, 4, 1)
    client.post(
        f"/academics/section/{rose.id}/timetable/",
        {f"c_0_{p1.id}": english.id, f"c_4_{f1.id}": english.id, f"t_4_{f1.id}": school["saba"].id,
         f"c_4_{p1.id}": english.id},  # a Monday–Thursday period cannot be used on Friday
    )  # fmt: skip
    entries = {e.weekday: e for e in TimetableEntry.objects.filter(section=rose)}
    assert set(entries) == {0, 4}
    assert entries[0].teacher_staff is None and entries[4].teacher_staff == school["saba"]
    page = client.get(f"/academics/section/{rose.id}/timetable/").content.decode()
    assert "Aisha Khan" in page and "Saba Noor" in page
    # Saba teaches Friday 8:40–9:10 in Six Rose; the boys' Friday lecture 1 is at the same time
    pf1 = _lecture(pansy, 4, 1)
    clash = client.post(
        f"/academics/section/{pansy.id}/timetable/", {f"c_4_{pf1.id}": english.id, f"t_4_{pf1.id}": school["saba"].id}
    )
    assert "Saba Noor already teaches" in clash.content.decode()
    assert not TimetableEntry.objects.filter(section=pansy).exists()
    # Aisha is free on Friday (Saba took that lecture), so she can teach the boys then
    client.post(
        f"/academics/section/{pansy.id}/timetable/", {f"c_4_{pf1.id}": english.id, f"t_4_{pf1.id}": school["aisha"].id}
    )
    assert TimetableEntry.objects.filter(section=pansy, teacher_staff=school["aisha"]).exists()


def test_teacher_week_follows_the_lecture_teacher(school):
    english = Subject.objects.get(code="english")
    rose = school["rose"]
    SectionSubject.objects.create(branch=school["branch"], section=rose, subject=english, teacher_staff=school["aisha"])
    p1, f1 = _lecture(rose, 0, 1), _lecture(rose, 4, 1)
    T.save_grid(rose, {(0, p1.id): english, (4, f1.id): (english, school["saba"])}, school["principal"])
    session = rose.session
    aisha = T.teacher_grid(school["branch"], session, school["aisha"])
    saba = T.teacher_grid(school["branch"], session, school["saba"])
    assert aisha["count"] == 1 and saba["count"] == 1
    assert saba["rows"][0]["period"].starts_at == dt.time(8, 40) and saba["rows"][0]["period"].days == "fri"


def test_edit_page_and_load_button(school, login_as):
    client = login_as(school["principal"])
    page = client.get(f"/academics/section/{school['rose'].id}/timetable/?edit=1").content.decode()
    assert "Copy Monday to Tuesday–Thursday" in page and "data-tt-defaults" in page and "Saba Noor" in page
    assert page.count('class="tt-subject"') == 8 * 4 + 6
    BellSet.objects.all().delete()
    client.post("/academics/timetable/bell-times/", {"action": "load_school"})
    assert BellSet.objects.filter(branch=school["branch"]).count() == 6
    bells = client.get("/academics/timetable/bell-times/").content.decode()
    assert "Load school bell times" in bells and "Monday–Thursday" in bells

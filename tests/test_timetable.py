"""M7: subject teachers, bell times and timetables; a teacher is never in two classes at once."""

import datetime as dt

import pytest

from apps.academics import timetable as T
from apps.academics.models import ClassLevel, Period, Section, SectionSubject, Subject, TimetableEntry
from apps.accounts.models import Scope

pytestmark = pytest.mark.django_db


@pytest.fixture
def school(org, make_user):
    branch, session = org["samanabad"], org["session"]
    four = Section.objects.create(
        branch=branch, session=session, class_level=ClassLevel.objects.get(code="class-4"), name="Rose"
    )
    five = Section.objects.create(
        branch=branch, session=session, class_level=ClassLevel.objects.get(code="class-5"), name="Rose"
    )
    principal = make_user("principal", Scope.BRANCH, branch, first_name="Pri")
    teacher = make_user("subject_teacher", Scope.BRANCH, branch, first_name="Aisha", last_name="Khan")
    from apps.hr.models import Employee  # R17-8: teachers are chosen from the staff records

    staff = Employee.objects.create(
        branch=branch, code="T1", full_name="Aisha Khan", gender="female", designation="Teacher",
        staff_type="teaching", joined_on=dt.date(2026, 4, 1), user=teacher,
    )  # fmt: skip
    p1 = Period.objects.create(branch=branch, number=1, starts_at=dt.time(8, 0), ends_at=dt.time(8, 40))
    Period.objects.create(
        branch=branch, number=2, label="Break", starts_at=dt.time(8, 40), ends_at=dt.time(9, 0), is_break=True
    )
    p3 = Period.objects.create(branch=branch, number=3, starts_at=dt.time(9, 0), ends_at=dt.time(9, 40))
    return {
        "branch": branch, "four": four, "five": five, "principal": principal, "teacher": teacher, "staff": staff,
        "p1": p1, "p3": p3,
    }  # fmt: skip


def test_subject_teachers_are_saved_from_the_page(school, login_as):
    client = login_as(school["principal"])
    english = Subject.objects.get(code="english")
    page = client.get(f"/academics/section/{school['four'].id}/subjects/").content.decode()
    assert "English" in page and "Aisha Khan" in page
    client.post(f"/academics/section/{school['four'].id}/subjects/", {f"s_{english.id}": school["staff"].id})
    link = SectionSubject.objects.get(section=school["four"], subject=english)
    assert link.teacher_staff == school["staff"] and link.teacher == school["teacher"]  # the login follows


def test_timetable_refuses_a_teacher_in_two_classes(school, login_as):
    english = Subject.objects.get(code="english")
    for s in (school["four"], school["five"]):
        SectionSubject.objects.create(branch=school["branch"], section=s, subject=english, teacher=school["teacher"])
    client = login_as(school["principal"])
    p1, p3 = school["p1"], school["p3"]
    client.post(f"/academics/section/{school['four'].id}/timetable/", {f"c_0_{p1.id}": english.id})
    assert TimetableEntry.objects.filter(section=school["four"]).count() == 1
    clash = client.post(f"/academics/section/{school['five'].id}/timetable/", {f"c_0_{p1.id}": english.id})
    assert "Aisha Khan already teaches Four-Rose" in clash.content.decode()
    assert not TimetableEntry.objects.filter(section=school["five"]).exists()
    client.post(f"/academics/section/{school['five'].id}/timetable/", {f"c_0_{p3.id}": english.id})
    week = T.teacher_grid(school["branch"], school["four"].session, school["teacher"])
    assert week["count"] == 2


def test_timetable_pages_and_menu(school, login_as):
    english = Subject.objects.get(code="english")
    SectionSubject.objects.create(
        branch=school["branch"], section=school["four"], subject=english, teacher=school["teacher"]
    )
    TimetableEntry.objects.create(
        branch=school["branch"], section=school["four"], weekday=0, period=school["p1"], subject=english
    )
    teacher = login_as(school["teacher"])
    mine = teacher.get("/academics/timetable/mine/").content.decode()
    assert "My timetable" in mine and "Four-Rose" in mine and 'href="/academics/timetable/mine/"' in mine
    assert teacher.post(f"/academics/section/{school['four'].id}/timetable/", {}).status_code == 403  # view only
    page = teacher.get(f"/academics/section/{school['four'].id}/timetable/").content.decode()
    assert "English" in page and "Break" in page and "Change timetable" not in page


def test_bell_times_page(school, login_as):
    from apps.academics.models import BellSet

    client = login_as(school["principal"])
    # R18-3: bell times come in named sets; R60: the set first, then one day at a time
    client.post("/academics/timetable/bell-times/?set=new", {"action": "details", "set-name": "Play Group to Two"})
    bell = BellSet.objects.get(branch=school["branch"], name="Play Group to Two")
    url = f"/academics/timetable/bell-times/?set={bell.id}&day=every"
    data = {
        "action": "save",
        "p-TOTAL_FORMS": "1",
        "p-INITIAL_FORMS": "0",
        "p-0-starts_at": "10:00",
        "p-0-ends_at": "09:00",
        "p-0-is_break": "False",
    }
    bad = client.post(url, data)
    assert "must end after it starts" in bad.content.decode()
    data["p-0-ends_at"] = "10:40"
    client.post(url, data)
    assert Period.objects.filter(branch=school["branch"], number=1, days="", bell_set=bell).exists()


def test_clash_message_counts_lectures_not_breaks(school, login_as):
    """R64: the 9:00 row comes after a break; the grid calls it lecture 2, so the message does too (not 'Period 3')."""
    english = Subject.objects.get(code="english")
    for s in (school["four"], school["five"]):
        SectionSubject.objects.create(branch=school["branch"], section=s, subject=english, teacher=school["teacher"])
    client = login_as(school["principal"])
    p3 = school["p3"]
    client.post(f"/academics/section/{school['four'].id}/timetable/", {f"c_0_{p3.id}": english.id})
    page = client.post(f"/academics/section/{school['five'].id}/timetable/", {f"c_0_{p3.id}": english.id})
    text = page.content.decode()
    assert "Period 2 (09:00–09:40)" in text and "Period 3" not in text

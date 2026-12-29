"""Rounds 74–75 (project lead, 15 Dec 2026): free periods and substitutes — the Principal (or Vice Principal /
Coordinator) sees the teachers away and, for each of their lectures, the teachers free then; the substitute sees it
on the staff app's Today screen with free time and gets a notice; no In by the first bell + 30 minutes = Absent.
R75: the staff app's register shows each student's computer code before the name."""

import datetime as dt

import pytest
from django.utils import timezone

from apps.academics import substitutes as SUB
from apps.academics import timetable as T
from apps.academics.models import SectionSubject, Subject, Substitution, TeacherAway, TimetableEntry
from apps.accounts.models import Scope
from apps.hr import services as H
from apps.hr.models import AttendanceMachine, HRSettings, LeaveRequest, LeaveType, Punch, StaffDay, StaffNotice

from .test_exam_documents import exam_setup  # noqa: F401 (fixture)
from .test_rls import app_role  # noqa: F401 (fixture)
from .test_round25 import app, sign_in  # noqa: F401 (fixture)
from .test_round60 import _staff, school  # noqa: F401 (fixture)

pytestmark = pytest.mark.django_db
MONDAY = dt.date(2026, 12, 14)


def _lecture(section, subject, n, teacher, day=0):
    """Lecture number `n` (1, 2 …) of the section's bell times on `day`, taught by `teacher`."""
    SectionSubject.objects.update_or_create(
        branch_id=section.branch_id, section=section, subject=subject, defaults={"teacher_staff": teacher}
    )
    period = [p for p in T.periods_for(section, day) if not p.is_break][n - 1]
    return TimetableEntry.objects.create(
        branch_id=section.branch_id, section=section, weekday=day, period=period, subject=subject
    )


@pytest.fixture
def day(school):  # noqa: F811
    english, maths = Subject.objects.get(code="english"), Subject.objects.get(code="mathematics")
    aisha, saba = school["aisha"], school["saba"]
    hina = _staff(school["branch"], "T3", "Hina Aslam")
    e1 = _lecture(school["three"], english, 1, aisha)  # 09:00–09:35
    e2 = _lecture(school["four"], maths, 2, saba)  # 09:35–10:10
    e3 = _lecture(school["three"], maths, 2, aisha)  # Aisha again, 09:35
    leave_type = LeaveType.objects.first()
    LeaveRequest.objects.create(
        branch=school["branch"], employee=aisha, leave_type=leave_type, starts_on=MONDAY, ends_on=MONDAY, days=1,
        reason="Ill", status=LeaveRequest.Status.APPROVED, requested_by=school["principal"],
    )  # fmt: skip
    return {**school, "hina": hina, "e1": e1, "e2": e2, "e3": e3, "english": english, "maths": maths}


def test_board_lists_the_away_teacher_and_free_teachers(day):
    session = day["three"].session
    data = SUB.board(day["branch"], session, MONDAY)
    assert data["away_count"] == 1 and data["total"] == 2 and data["open"] == 2
    person = data["people"][0]
    assert person["employee"] == day["aisha"] and person["kind"] == "leave"
    first, second = person["lectures"]
    assert first["starts"] == dt.time(9, 0) and second["starts"] == dt.time(9, 35)
    # 09:00: Saba and Hina are free; at 09:35 Saba teaches Four-Lily, so only Hina
    assert {c["teacher"] for c in first["candidates"]} == {day["saba"], day["hina"]}
    assert [c["teacher"] for c in second["candidates"]] == [day["hina"]]
    # Saba teaches Mathematics: the best match for Aisha's Mathematics lecture is a Mathematics teacher when free
    assert second["candidates"][0].get("best")


def test_assign_sends_a_notice_and_shows_on_the_substitute_day(day):
    session = day["three"].session
    SUB.assign(day["branch"], session, MONDAY, day["e1"].id, day["saba"], day["principal"])
    sub = Substitution.objects.get(entry=day["e1"], date=MONDAY)
    assert sub.substitute == day["saba"] and sub.absent == day["aisha"] and sub.assigned_at
    notice = StaffNotice.objects.get(employee=day["saba"])
    assert "09:00–09:35" in notice.body and "Aisha Khan" in notice.body and notice.title_ur
    data = SUB.board(day["branch"], session, MONDAY)
    assert data["covered"] == 1 and data["open"] == 1
    # Saba is now busy at 09:00 too
    assert day["saba"] not in [c["teacher"] for c in data["people"][0]["lectures"][1]["candidates"]]
    plan = SUB.my_day(day["saba"], MONDAY)
    kinds = [(r["kind"], r["from"]) for r in plan["rows"]]
    assert ("sub", dt.time(9, 0)) in kinds and ("lecture", dt.time(9, 35)) in kinds
    assert ("free", dt.time(10, 10)) in kinds and ("break", dt.time(11, 15)) in kinds
    assert plan["subs"] == 1 and plan["lectures"] == 1 and plan["free"] >= 5
    # given to someone else: Saba is told it is no longer hers
    SUB.assign(day["branch"], session, MONDAY, day["e1"].id, day["hina"], day["principal"])
    assert StaffNotice.objects.filter(employee=day["saba"], kind="substitute_removed").exists()
    assert StaffNotice.objects.filter(employee=day["hina"], kind="substitute").exists()
    assert SUB.assign_best(day["branch"], session, MONDAY, day["principal"]) == 1  # 09:35 → the only free one
    assert SUB.board(day["branch"], session, MONDAY)["open"] == 0


def test_marked_away_for_some_lectures_only(day):
    session = day["three"].session
    SUB.mark_away(day["branch"], MONDAY, day["saba"], TeacherAway.Reason.DUTY, day["principal"],
                  from_time=dt.time(9, 35), to_time=dt.time(10, 30))  # fmt: skip
    data = SUB.board(day["branch"], session, MONDAY)
    saba = next(p for p in data["people"] if p["employee"] == day["saba"])
    assert [i["entry"] for i in saba["lectures"]] == [day["e2"]] and saba["kind"] == "marked"
    aisha = next(p for p in data["people"] if p["employee"] == day["aisha"])
    assert day["saba"] in [c["teacher"] for c in aisha["lectures"][0]["candidates"]]  # free at 09:00
    SUB.unmark_away(day["branch"], MONDAY, day["saba"])
    assert all(p["employee"] != day["saba"] for p in SUB.board(day["branch"], session, MONDAY)["people"])


def test_substitutes_page_for_principal_and_coordinator_only(day, login_as, make_user):
    client = login_as(day["principal"])
    url = f"/academics/timetable/substitutes/?date={MONDAY.isoformat()}"
    page = client.get(url).content.decode()
    assert "Aisha Khan" in page and "Hina Aslam" in page and "Assign all suggestions" in page
    r = client.post("/academics/timetable/substitutes/", {
        "action": "assign", "date": MONDAY.isoformat(), "entry": day["e1"].id, "substitute": day["hina"].id,
    })  # fmt: skip
    assert r.status_code == 302 and Substitution.objects.get(entry=day["e1"]).substitute == day["hina"]
    page = client.get(url).content.decode()
    assert "Not seen yet" in page and "1 of 2 lectures covered" in page
    client.post("/academics/timetable/substitutes/", {
        "action": "note", "date": MONDAY.isoformat(), "entry": day["e3"].id, "note": "Combined with Four-Lily",
    })  # fmt: skip
    assert Substitution.objects.get(entry=day["e3"]).note == "Combined with Four-Lily"
    assert "Combined with Four-Lily" in client.get(f"{url}&print=1").content.decode()
    month = client.get(f"{url}&month=2026-12").content.decode()
    assert "Hina Aslam" in month and "Aisha Khan" in month and "2 lectures needed a substitute" in month
    coordinator = make_user("academic_coordinator", Scope.BRANCH, day["branch"])
    assert login_as(coordinator).get(url).status_code == 200
    teacher = make_user("class_teacher", Scope.BRANCH, day["branch"])
    assert login_as(teacher).get(url).status_code == 403


def test_absent_after_first_bell_plus_30_minutes(day, monkeypatch):
    hina = day["hina"]
    hina.machine_id = "7"
    hina.machine_id_since = dt.date(2026, 12, 1)
    hina.save()
    tz = timezone.get_current_timezone()
    monkeypatch.setattr(timezone, "localdate", lambda *a, **k: MONDAY)
    branch = day["branch"]
    hr = HRSettings.for_branch(branch)
    hr.save()
    assert hr.absent_after_bell == 30
    # Hina teaches nothing, so the earliest first bell of the branch counts (08:30 on the school's bell times)
    assert H.absent_cutoff(hina, MONDAY) == dt.time(9, 0)
    monkeypatch.setattr(timezone, "localtime", lambda *a, **k: dt.datetime.combine(MONDAY, dt.time(8, 55), tz))
    H.mark_absent_now(branch)
    assert not StaffDay.objects.filter(employee=hina, date=MONDAY).exists()
    monkeypatch.setattr(
        timezone, "localtime",
        lambda value=None, *a, **k: dt.datetime.combine(MONDAY, dt.time(9, 5), tz) if value is None
        else value.astimezone(tz),
    )  # fmt: skip
    # the machine was last read at 08:50: Hina's In may not be in yet, so nobody is marked
    machine = AttendanceMachine.objects.create(
        branch=branch, host="192.168.1.20", read_every=15, added_by=day["principal"], last_ok=True,
        last_read_at=dt.datetime.combine(MONDAY, dt.time(8, 50), tz),
    )  # fmt: skip
    H.mark_absent_now(branch)
    assert not StaffDay.objects.filter(employee=hina, date=MONDAY).exists()
    machine.last_read_at = dt.datetime.combine(MONDAY, dt.time(9, 4), tz)
    machine.save()
    H.mark_absent_now(branch)
    assert StaffDay.objects.get(employee=hina, date=MONDAY).status == StaffDay.Status.ABSENT
    assert hina in [p["employee"] for p in SUB.board(branch, day["three"].session, MONDAY)["people"]]
    # an In at 09:20 → no longer absent
    Punch.objects.create(branch=branch, employee=hina, at=dt.datetime.combine(MONDAY, dt.time(9, 20), tz),
                         created_by=day["principal"])  # fmt: skip
    monkeypatch.setattr(
        timezone, "localtime",
        lambda value=None, *a, **k: dt.datetime.combine(MONDAY, dt.time(9, 25), tz) if value is None
        else value.astimezone(tz),
    )  # fmt: skip
    H.rebuild_days(branch, MONDAY, MONDAY, [hina.id])
    assert StaffDay.objects.get(employee=hina, date=MONDAY).status != StaffDay.Status.ABSENT
    # off: nobody is marked
    hr.absent_after_bell = None
    hr.save()
    assert H.absent_cutoff(hina, MONDAY) is None


def test_teacher_timetable_shows_free_periods(day, login_as):
    client = login_as(day["principal"])
    page = client.get(f"/academics/timetable/teacher/{day['saba'].id}/").content.decode()
    assert 'class="tt-free"' in page and "free periods" in page


def test_staff_app_today_free_time_substitute_and_notices(day, client, monkeypatch, make_user):
    from apps.staffapp import services as S

    user = make_user("subject_teacher", Scope.BRANCH, day["branch"])
    saba = day["saba"]
    saba.user, saba.phone = user, "03001112223"
    saba.save()
    monkeypatch.setattr(timezone, "localdate", lambda *a, **k: MONDAY)
    SUB.assign(day["branch"], day["three"].session, MONDAY, day["e1"].id, saba, day["principal"])
    client.post("/staff-app/sign-in/", {"mobile": "03001112223", "password": "Str0ng-pass-123"})
    page = client.get("/staff-app/").content.decode()
    assert "sa-sub" in page and "for Aisha Khan" in page and "Free time" in page and "sa-notice" in page
    assert "Break" in page
    data = client.get("/staff-app/notices/new/").json()["notices"]
    assert len(data) == 1 and "Substitute lecture" in data[0]["title"]
    assert client.get("/staff-app/notices/new/").json()["notices"] == []  # each once
    notice = StaffNotice.objects.get(employee=saba)
    client.post(f"/staff-app/notices/{notice.id}/seen/")
    assert Substitution.objects.get(entry=day["e1"]).seen_at is not None
    assert "sa-notice" not in client.get("/staff-app/").content.decode()
    assert S.open_notices(saba, MONDAY) == []
    # not signed in: nothing
    assert client.__class__().get("/staff-app/notices/new/").json() == {"notices": []}


def test_register_shows_the_computer_code_before_the_name(app, client):  # noqa: F811
    sign_in(client)
    page = client.get(f"/staff-app/register/{app['section'].id}/").content.decode()
    student = app["section"].enrolments.first().student
    assert "Comp. code" in page and 'class="sa-code num"' in page and student.admission_no
    assert page.index(f">{student.admission_no}<") < page.index(student.full_name)


def test_r107_absent_after_the_bell_on_saturday_too(day, monkeypatch):
    """R107 (lead, 29 Dec 2026): Saturday has no bells (R62), so the Monday–Thursday first bell + 30 minutes counts;
    a branch whose staff are off on Saturday (Saturday not a working day) marks nobody; Sunday never."""
    saturday, sunday = MONDAY + dt.timedelta(days=5), MONDAY + dt.timedelta(days=6)
    hina = day["hina"]
    hina.machine_id, hina.machine_id_since = "7", dt.date(2026, 12, 1)
    hina.save()
    branch = day["branch"]
    hr = HRSettings.for_branch(branch)
    assert 5 in hr.working_days
    assert H.absent_cutoff(hina, saturday) == H.absent_cutoff(hina, MONDAY) == dt.time(9, 0)
    assert H.absent_cutoff(hina, sunday) is None
    tz = timezone.get_current_timezone()
    monkeypatch.setattr(timezone, "localdate", lambda *a, **k: saturday)
    monkeypatch.setattr(
        timezone, "localtime",
        lambda value=None, *a, **k: dt.datetime.combine(saturday, dt.time(9, 10), tz) if value is None
        else value.astimezone(tz),
    )  # fmt: skip
    AttendanceMachine.objects.create(
        branch=branch, host="192.168.1.20", read_every=15, added_by=day["principal"], last_ok=True,
        last_read_at=dt.datetime.combine(saturday, dt.time(9, 5), tz),
    )  # fmt: skip
    H.mark_absent_now(branch)
    assert StaffDay.objects.get(employee=hina, date=saturday).status == StaffDay.Status.ABSENT
    # staff off on Saturday: nobody is marked
    StaffDay.objects.filter(employee=hina, date=saturday).delete()
    hr.working_days = [0, 1, 2, 3, 4]
    hr.save()
    assert H.absent_cutoff(hina, saturday) is None
    H.mark_absent_now(branch)
    assert not StaffDay.objects.filter(employee=hina, date=saturday, status=StaffDay.Status.ABSENT).exists()

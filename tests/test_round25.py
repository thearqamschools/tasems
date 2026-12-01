"""Round 25 (project lead, 1 Dec 2026): the staff mobile app — sign in with the mobile number and a password (no
two-step code, stays signed in), only one's own attendance, leave, bonus, classes and today's lectures; the class
teacher marks her class. The app's sign-in opens nothing else in TASEMS."""

import datetime as dt

import pytest
from django.utils import timezone

from apps.academics.models import BellSet, Period, SectionSubject, Subject, TimetableEntry
from apps.accounts.models import Scope
from apps.attendance.models import AttendanceRecord
from apps.hr.models import Employee, StaffDay
from apps.staffapp.services import normalise_mobile

from .test_exam_documents import exam_setup  # noqa: F401 (fixture)
from .test_rls import app_role  # noqa: F401 (fixture)

pytestmark = pytest.mark.django_db

TUESDAY = dt.date(2026, 12, 1)
PASSWORD = "Str0ng-pass-123"


@pytest.fixture
def app(exam_setup, make_user, monkeypatch):  # noqa: F811
    monkeypatch.setattr(timezone, "localdate", lambda *a, **k: TUESDAY)
    branch, section = exam_setup["branch"], exam_setup["section"]
    user = make_user("class_teacher", Scope.BRANCH, branch)
    teacher = Employee.objects.create(
        branch=branch, code="T1", full_name="Sana Teacher", gender="female", designation="Teacher",
        staff_type="teaching", joined_on=dt.date(2026, 4, 1), phone="03001234567", user=user,
    )  # fmt: skip
    section.class_teacher_staff, section.class_teacher = teacher, user
    section.save()
    english = Subject.objects.get(code="english")
    SectionSubject.objects.create(branch=branch, section=section, subject=english, teacher_staff=teacher, teacher=user)
    bells = BellSet.objects.create(branch=branch, name="Main")
    period = Period.objects.create(
        branch=branch, bell_set=bells, number=1, starts_at=dt.time(8), ends_at=dt.time(8, 40)
    )
    TimetableEntry.objects.create(branch=branch, section=section, weekday=TUESDAY.weekday(), period=period,
                                  subject=english)  # fmt: skip
    StaffDay.objects.create(branch=branch, employee=teacher, date=TUESDAY, first_in=dt.time(7, 50), status="present")
    return {**exam_setup, "teacher": teacher, "user": user}


def sign_in(client, mobile="03001234567", password=PASSWORD):
    return client.post("/staff-app/sign-in/", {"mobile": mobile, "password": password}, follow=True)


def test_mobile_numbers_in_any_usual_form():
    for raw in ("03001234567", "0300-1234567", "+92 300 1234567", "923001234567", "3001234567"):
        assert normalise_mobile(raw) == "03001234567"
    assert normalise_mobile("12345") == "" and normalise_mobile("") == ""


def test_sign_in_with_mobile_and_password_stays_signed_in(app, client):
    assert "incorrect" in sign_in(client, password="wrong-one-123").content.decode()
    page = sign_in(client, "+92 300 1234567").content.decode()
    assert "Sana Teacher" in page and "Mark today" in page
    assert "English" in page and "08:00" in page  # today's lecture from the timetable
    assert client.session.get_expiry_age() > 60 * 60 * 24 * 365  # until the app is removed or signed out
    assert "No app sign-in" in sign_in(client.__class__(), "03009999999").content.decode()


def test_app_sign_in_opens_only_the_app_even_for_a_two_step_role(app, client, make_user):
    principal = app["principal"]
    Employee.objects.create(
        branch=app["branch"], code="P1", full_name="Principal", gender="female", designation="Principal",
        staff_type="admin", joined_on=dt.date(2026, 4, 1), phone="03007654321", user=principal,
    )  # fmt: skip
    principal.set_password(PASSWORD)
    principal.save()
    assert sign_in(client, "03007654321").status_code == 200
    assert client.get("/staff-app/").status_code == 200  # no two-step code in the app (lead, 1 Dec 2026)
    other = client.get("/students/")
    assert other.status_code == 302 and other["Location"] == "/staff-app/"  # nothing else in TASEMS


def test_only_my_own_pages(app, client):
    sign_in(client)
    attendance = client.get("/staff-app/attendance/?month=2026-12").content.decode()
    assert "7:50 AM" in attendance and "Present" in attendance
    assert client.get("/staff-app/leave/").status_code == 200
    classes = client.get("/staff-app/classes/").content.decode()
    assert "Four" in classes and "Rose" in classes and "English" in classes


def test_class_teacher_marks_her_class_today(app, client):
    sign_in(client)
    section, kids = app["section"], app["kids"]
    url = f"/staff-app/register/{section.id}/"
    assert "Slip0" in client.get(url).content.decode()
    client.post(url, {f"s{kids[0].id}": "absent", f"s{kids[1].id}": "present"})
    marks = dict(AttendanceRecord.objects.filter(section=section, date=TUESDAY).values_list("student_id", "status"))
    assert marks == {kids[0].id: "absent", kids[1].id: "present"}
    assert "Attendance marked" in client.get("/staff-app/").content.decode()


def test_no_register_for_a_class_she_does_not_teach(app, client):
    from apps.academics.models import Section

    other = Section.objects.create(branch=app["branch"], session=app["section"].session,
                                   class_level=app["section"].class_level, name="Jasmine")  # fmt: skip
    sign_in(client)
    assert client.get(f"/staff-app/register/{other.id}/").status_code == 404


def test_office_makes_an_app_sign_in_for_staff_without_a_login(app, login_as, make_user, client):
    branch = app["branch"]
    guard = Employee.objects.create(
        branch=branch, code="G1", full_name="Guard", gender="male", designation="Guard", staff_type="support",
        joined_on=dt.date(2026, 4, 1),
    )  # fmt: skip
    office = login_as(make_user("principal", Scope.BRANCH, branch))
    office.post(f"/staff/{guard.id}/app-sign-in/", {"password": "Guard-pass-2026"})
    guard.refresh_from_db()
    assert guard.user is None  # no mobile number on the record yet
    Employee.objects.filter(pk=guard.pk).update(phone="03005550000")
    office.post(f"/staff/{guard.id}/app-sign-in/", {"password": "Guard-pass-2026"})
    guard.refresh_from_db()
    assert guard.user is not None and not guard.user.active_assignments().exists()  # app only: no role
    office.logout()
    page = sign_in(client, "03005550000", "Guard-pass-2026").content.decode()
    assert "Guard" in page and "not a class teacher" not in page
    assert client.get("/staff/").status_code == 302  # the app sign-in opens nothing else


def test_sign_in_works_with_the_database_branch_lock_on(app, client, app_role):  # noqa: F811
    """1 Dec 2026, lead's phone: "No app sign-in for this mobile number" — before sign-in the database hid every staff
    record. The look-up of the mobile number now runs without the branch lock; the lock is on again afterwards."""
    page = sign_in(client).content.decode()
    assert "Sana Teacher" in page and "No app sign-in" not in page
    assert "English" in client.get("/staff-app/classes/").content.decode()
    assert client.get(f"/staff-app/register/{app['section'].id}/").status_code == 200


def test_apply_for_leave_from_the_app_and_withdraw(app, client, login_as):
    """R28 (lead, 1 Dec 2026): Apply for leave — type, from, to, reason — waits as Pending; the office approves it."""
    from apps.hr.models import LeaveRequest, LeaveType

    sick = LeaveType.objects.filter(is_active=True).first()
    sign_in(client)
    assert "Apply for leave" in client.get("/staff-app/leave/").content.decode()
    form = client.get("/staff-app/leave/apply/").content.decode()
    assert "Reason / details" in form and "<textarea" in form
    client.post("/staff-app/leave/apply/", {"leave_type": sick.id, "starts_on": "2026-12-03", "ends_on": "2026-12-04",
                                            "reason": "Fever, doctor advised rest"})  # fmt: skip
    req = LeaveRequest.objects.get(employee=app["teacher"])
    assert req.status == "pending" and req.reason == "Fever, doctor advised rest" and req.requested_by == app["user"]
    page = client.get("/staff-app/leave/").content.decode()
    assert "Waiting for approval" in page and "Withdraw" in page
    bad = client.post("/staff-app/leave/apply/", {"leave_type": sick.id, "starts_on": "2026-12-04",
                                                  "ends_on": "2026-12-04", "reason": "again"})  # fmt: skip
    assert "already a leave request" in bad.content.decode()
    client.post(f"/staff-app/leave/{req.id}/withdraw/")
    req.refresh_from_db()
    assert req.status == "cancelled"
    # A new request is decided in TASEMS by the principal (Staff → Leave).
    client.post("/staff-app/leave/apply/", {"leave_type": sick.id, "starts_on": "2026-12-07", "ends_on": "2026-12-07",
                                            "reason": "Family wedding"})  # fmt: skip
    office = login_as(app["principal"])
    assert "Family wedding" in office.get("/staff/leave/").content.decode()


def test_month_picker_on_every_month_box():
    """R29: one click opens a calendar of months; choosing one updates a "show" page at once."""
    from pathlib import Path

    from django.conf import settings

    js = (Path(settings.BASE_DIR) / "static" / "js" / "tasems.js").read_text()
    assert 'input[type="month"]' in js and "requestSubmit" in js and "month-picker-grid" in js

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
    assert "Sana Teacher" in page and "Mark attendance" in page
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
    assert "marked today" in client.get("/staff-app/").content.decode()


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


def test_about_me_change_request_with_photo_approved_by_the_office(app, client, login_as):
    """R31 (lead, 2 Dec 2026): About tab — my details; a change (and a photo) goes for approval; the office approves."""
    import io as _io

    from django.core.files.uploadedfile import SimpleUploadedFile
    from PIL import Image

    from apps.hr.models import ProfileChange

    sign_in(client)
    about = client.get("/staff-app/about/").content.decode()
    assert (
        "Sana Teacher" in about
        and "Personal information" in about
        and '<bdi dir="ltr">Emp. Code: <span class="num">T1</span></bdi>' in about
    )
    buffer = _io.BytesIO()
    Image.new("RGB", (1200, 900), (200, 120, 80)).save(buffer, "PNG")
    photo = SimpleUploadedFile("me.png", buffer.getvalue(), content_type="image/png")
    bad = client.post("/staff-app/about/change/", {"cnic": "12345", "full_name": "Sana Teacher"})
    assert "13 digits" in bad.content.decode()
    client.post("/staff-app/about/change/", {"full_name": "Sana Teacher", "cnic": "33100-1234567-1",
                                             "phone": "03001234567", "father_name": "Muhammad Aslam",
                                             "other": "MA English 2025", "photo": photo})  # fmt: skip
    req = ProfileChange.objects.get(employee=app["teacher"])
    assert req.changes == {"cnic": "3310012345671", "father_name": "Muhammad Aslam"} and req.photo
    teacher = app["teacher"]
    teacher.refresh_from_db()
    assert teacher.cnic == "" and not teacher.photo  # nothing changes before approval
    assert "waiting for approval" in client.get("/staff-app/about/").content.decode()
    office = login_as(app["principal"])
    home = office.get("/").content.decode()
    assert "asked to change their details" in home and 'class="nav-count"' in home
    page = office.get("/staff/changes/").content.decode()
    assert "Muhammad Aslam" in page and "MA English 2025" in page
    assert office.get(f"/staff/changes/{req.id}/photo/")["Content-Type"] == "image/jpeg"
    office.post("/staff/changes/", {"id": req.id, "decision": "approve"})
    teacher.refresh_from_db()
    assert teacher.cnic == "3310012345671" and teacher.father_name == "Muhammad Aslam" and teacher.photo
    with Image.open(teacher.photo.open("rb")) as im:
        assert max(im.size) <= 800
    assert office.get(f"/staff/{teacher.id}/photo/").status_code == 200


def test_waiting_leave_count_on_the_menu_for_those_who_approve(app, client, login_as, make_user):
    """R32: a count on Staff → Leave and a line on the dashboard for people who may approve leave."""
    from apps.hr.models import LeaveType

    sign_in(client)
    client.post("/staff-app/leave/apply/", {"leave_type": LeaveType.objects.first().id, "starts_on": "2026-12-08",
                                            "ends_on": "2026-12-08", "reason": "Doctor"})  # fmt: skip
    office = login_as(app["principal"])
    home = office.get("/").content.decode()
    assert "1 leave request is waiting for approval" in home and 'class="nav-count"' in home
    other = login_as(make_user("class_teacher", Scope.BRANCH, app["branch"]))
    assert "leave request is waiting" not in other.get("/").content.decode()


def test_download_button_on_the_sign_in_screen(client, settings, tmp_path):
    """R30: with the .apk in TASEMS the sign-in screen offers it; without it, installing from the browser."""
    settings.MEDIA_ROOT = str(tmp_path)
    settings.BASE_DIR = tmp_path  # no app carried by the installer (R30 as it was)
    page = client.get("/staff-app/sign-in/").content.decode()
    assert "Install the app on this phone" in page and client.get("/staff-app/download/").status_code == 404
    (tmp_path / "staff-app").mkdir()
    (tmp_path / "staff-app" / "tasems-staff-1.apk").write_bytes(b"PK\x03\x04apk")
    page = client.get("/staff-app/sign-in/").content.decode()
    assert "Download app (Android)" in page
    got = client.get("/staff-app/download/")
    assert got.status_code == 200 and got["Content-Type"] == "application/vnd.android.package-archive"


def test_app_menu_change_password_and_no_urdu_name(app, client):
    """R33: ⋮ menu (About me, Change password, Language, Sign out); the staff member sets their own password; no
    "Full name (Urdu)" for staff."""
    sign_in(client)
    home = client.get("/staff-app/").content.decode()
    assert "Change password" in home and "Sign out" in home and "About me" in home and "sa-menu" in home
    assert "Full name (Urdu)" not in client.get("/staff-app/about/change/").content.decode()
    bad = client.post("/staff-app/password/", {"old_password": PASSWORD, "new_password1": "short",
                                               "new_password2": "short"})  # fmt: skip
    assert "too short" in bad.content.decode()
    client.post("/staff-app/password/", {"old_password": PASSWORD, "new_password1": "Sana-own-pass-2026",
                                         "new_password2": "Sana-own-pass-2026"})  # fmt: skip
    assert client.get("/staff-app/").status_code == 200  # still signed in on this phone
    client.post("/staff-app/sign-out/")
    assert "Sana Teacher" in sign_in(client, password="Sana-own-pass-2026").content.decode()
    assert client.get("/staff-app/offline/").status_code == 200


def test_stylesheet_link_changes_with_each_version(client):
    """2 Dec 2026 (lead's video): phones kept the old stylesheet; the link now carries a version of the file."""
    from apps.core.context_processors import ASSET_VERSION

    page = client.get("/staff-app/sign-in/").content.decode()
    assert f"css/tasems.css?v={ASSET_VERSION}" in page and len(ASSET_VERSION) == 10


def test_download_link_gives_the_newest_app_by_itself(client, settings, tmp_path):
    """Lead, 17 Dec 2026: the installer carries the current app, so the link updates with every installer; a file
    the school put in media/staff-app/ wins only when its version is higher."""
    from django.conf import settings as live

    from apps.staffapp import services as S

    settings.MEDIA_ROOT = str(tmp_path)
    carried = S.apk_file()
    assert carried is not None and carried.parent.name == "release" and carried.name.endswith(".apk")
    assert carried.is_relative_to(live.BASE_DIR)
    (tmp_path / "staff-app").mkdir()
    (tmp_path / "staff-app" / "TASEMS-Staff-1.0.apk").write_bytes(b"PK\x03\x04old")
    assert S.apk_file() == carried  # an older app left in media does not win
    (tmp_path / "staff-app" / "TASEMS-Staff-9.9.apk").write_bytes(b"PK\x03\x04new")
    assert S.apk_file().name == "TASEMS-Staff-9.9.apk"
    assert client.get("/staff-app/download/").status_code == 200

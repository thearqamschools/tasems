"""Round 45 (project lead, 5 Dec 2026): Setup → Users and roles — staff app logins marked "Staff app only" with the
mobile from the staff record (seen by the branch owner), a filter Office / Staff app logins, the main admin's
role shown, Reset password in the list, and the new password ready to send on WhatsApp. Passwords themselves are never
shown or kept readable."""

import datetime as dt

import pytest

from apps.accounts.models import Scope, User
from apps.hr.models import Employee

pytestmark = pytest.mark.django_db


@pytest.fixture
def staff_login(org):
    branch = org["fsd_franchise"]
    user = User.objects.create_user(
        username=f"staff-app-{branch.pk}-9", first_name="Khadija Aslam", password="x-Pass-12345"
    )
    Employee.objects.create(
        branch=branch, code="30", full_name="Khadija Aslam", gender="female", designation="Teacher",
        staff_type="teaching", joined_on=dt.date(2026, 4, 1), phone="03001112233", user=user,
    )  # fmt: skip
    return user


def test_list_marks_staff_app_logins_and_filters(org, make_user, login_as, staff_login):
    owner = make_user("branch_owner", Scope.BRANCH, org["fsd_franchise"], first_name="Asad")
    client = login_as(owner)
    html = client.get("/setup/users/").content.decode()
    assert "Khadija Aslam" in html and "Staff app only" in html and "03001112233" in html
    assert "Reset password" not in html  # a branch owner sees logins but does not change them
    office = client.get("/setup/users/?kind=office").content.decode()
    assert "Khadija Aslam" not in office and f"/setup/users/{owner.pk}/" in office
    app = client.get("/setup/users/?kind=app").content.decode()
    assert "Khadija Aslam" in app and f"/setup/users/{owner.pk}/" not in app
    assert "Khadija Aslam" in client.get("/setup/users/?q=1112233").content.decode()
    other = make_user("branch_owner", Scope.BRANCH, org["lhr_franchise"])
    assert "Khadija Aslam" not in login_as(other).get("/setup/users/").content.decode()


def test_main_admin_badge(org, login_as):
    admin = User.objects.create_superuser(username="TAS-master", password="x-Pass-12345")
    html = login_as(admin).get("/setup/users/").content.decode()
    assert "Main admin · All of TASEMS" in html


def test_reset_gives_new_password_once_with_whatsapp(org, make_user, login_as, staff_login):
    admin = make_user("head_office_admin", Scope.HEAD_OFFICE, org["fsd"])
    client = login_as(admin)
    assert "Reset password" in client.get("/setup/users/?kind=app").content.decode()
    r = client.post(f"/setup/users/{staff_login.pk}/password/")
    html = r.content.decode()
    assert r.status_code == 200 and "Staff app: sign in with mobile" in html
    assert 'href="https://wa.me/923001112233?text=' in html
    password = r.context["password"]
    staff_login.refresh_from_db()
    assert staff_login.check_password(password) and password in html
    assert password not in client.get("/setup/users/").content.decode()

"""Round 58 (project lead, 11 Dec 2026): the office system made easier, like the staff app in Round 57 — menu groups
with section tabs, filters without a Show button, phone layouts, wide tables, profiles with two main buttons and
More ▾, the diary one subject at a time, empty states with the next step, one "Waiting for me" page, one look."""

import pytest
from django.contrib.auth import get_user_model
from django.core.management import call_command

from apps.accounts.models import Scope
from apps.core.templatetags.tasems_tags import wa_link
from apps.hr.models import LeaveRequest, LeaveType

from .test_exam_documents import exam_setup  # noqa: F401 (fixture)
from .test_rls import app_role  # noqa: F401 (fixture)
from .test_round25 import app, sign_in  # noqa: F401 (fixture)

pytestmark = pytest.mark.django_db
User = get_user_model()


def _ask_leave(_client, day="2026-12-08", reason="Doctor"):
    from django.test import Client

    client = Client()  # the staff app on the teacher's own phone, apart from the office sign-in
    sign_in(client)
    client.post("/staff-app/leave/apply/", {"leave_type": LeaveType.objects.first().id, "starts_on": day,
                                            "ends_on": day, "reason": reason})  # fmt: skip
    return LeaveRequest.objects.get(reason=reason)


def test_menu_groups_waiting_item_and_section_tabs(app, client, login_as):  # noqa: F811
    req = _ask_leave(client)
    office = login_as(app["principal"])
    response = office.get("/staff/")
    groups = {g["label"]: [i["label"] for i in g["items"]] for g in response.context["nav_groups"]}
    assert "Waiting for me" in groups["Today"] and "Dashboard" in groups["Today"]
    assert "Staff Attendance" in groups["Attendance"] and "Staff Attendance" not in groups["Staff"]
    waiting = next(i for g in response.context["nav_groups"] for i in g["items"] if i["url"] == "/waiting/")
    assert waiting["count"] == 2  # the leave request and the probation review that is due
    page = response.content.decode()
    assert 'class="section-tabs' in page and 'href="/staff/attendance/month/"' in page
    assert "Import machine file" in page and "more-menu" in page  # rare actions under More ▾
    # A page deeper inside: no tabs, a way back to its menu page.
    deep = office.get(f"/staff/{req.employee_id}/")
    assert deep.context["section_tabs"] == [] and deep.context["back"]["url"] == "/staff/"
    assert "data-tab-panels" in deep.content.decode() and 'id="attendance"' in deep.content.decode()


def test_dashboard_lines_open_the_waiting_page(app, client, login_as):  # noqa: F811
    _ask_leave(client)
    home = login_as(app["principal"]).get("/").content.decode()
    assert 'href="/waiting/?tab=leave"' in home and "1 leave request is waiting for approval" in home


def test_waiting_page_decides_leave_and_returns_there(app, client, login_as):  # noqa: F811
    req = _ask_leave(client, reason="Family wedding")
    office = login_as(app["principal"])
    page = office.get("/waiting/").content.decode()
    assert "Waiting for me" in page and "Family wedding" in page and "Sana Teacher" in page
    response = office.post("/staff/leave/", {"id": req.id, "decision": "approve", "next": "/waiting/?tab=leave"})
    assert response.status_code == 302 and response["Location"] == "/waiting/?tab=leave"
    req.refresh_from_db()
    assert req.status == LeaveRequest.Status.APPROVED
    assert "Family wedding" not in office.get("/waiting/").content.decode()  # decided: off the list
    # An address outside TASEMS is never followed.
    other = _ask_leave(client, day="2026-12-09", reason="Other")
    response = office.post("/staff/leave/", {"id": other.id, "decision": "reject", "next": "https://example.com/"})
    assert response["Location"] == "/staff/leave/"


def test_waiting_page_only_for_those_who_decide(app, login_as, make_user):  # noqa: F811
    teacher = login_as(make_user("class_teacher", Scope.BRANCH, app["branch"]))
    assert teacher.get("/waiting/").status_code == 403
    assert "/waiting/" not in {i["url"] for g in teacher.get("/").context["nav_groups"] for i in g["items"]}


def test_absent_students_says_registers_not_taken(app, login_as):  # noqa: F811
    page = login_as(app["principal"]).get("/attendance/absent/?date=2026-12-01").content.decode()
    assert "Registers not taken yet" in page and "Take registers" in page


def test_whatsapp_link_for_mobiles_only():
    assert wa_link("03001234567") == "https://wa.me/923001234567"
    assert wa_link("923001234567") == "https://wa.me/923001234567"
    assert wa_link("041-2660265") == "" and wa_link("") == "" and wa_link(None) == ""


@pytest.fixture
def demo(monkeypatch, settings):
    monkeypatch.setenv("DEMO_PASSWORD", "Demo-pass-2026!")
    settings.DEMO_MODE = True
    call_command("seed_demo", "--without-network", verbosity=0)


def test_lists_profiles_diary_and_top_bar(demo, login_as):
    office = login_as(User.objects.get(username="demo-principal"))
    students = office.get("/students/").content.decode()
    assert 'class="wa-link' in students and "https://wa.me/92" in students  # parent mobile with WhatsApp
    assert "data-href=" in students and 'class="person-cards"' in students  # row opens; cards on a phone
    assert "Import from Excel" in students and "more-menu" in students
    assert "Samanabad Campus (Head Office)" in students and "The Arqam Schools — Samanabad" not in students.split(
        'class="branch-current"', 1)[1][:120]  # fmt: skip
    from apps.people.models import Student

    student = Student.objects.filter(status="active").first()
    profile = office.get(f"/students/{student.pk}/").content.decode()
    assert "Edit student" in profile and "Character certificate" in profile and "Leave school" in profile
    assert profile.count('class="more-menu') == 2 and "data-tab-panels" in profile
    from apps.academics.models import Section

    section = Section.objects.filter(is_active=True).first()
    diary = office.get(f"/diary/section/{section.id}/2026-12-11/").content.decode()
    assert "data-diary-fold" in diary and "subjects written" in diary


def test_urdu_menu_and_waiting_page(app, client, login_as):  # noqa: F811
    _ask_leave(client)
    office = login_as(app["principal"])
    office.post("/i18n/setlang/", {"language": "ur", "next": "/"})
    page = office.get("/waiting/").content.decode()
    assert "میرے فیصلے کے منتظر" in page and "طلبہ کی حاضری" in page

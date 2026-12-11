"""Round 59 (project lead, 11 Dec 2026): "Remind class teachers" by WhatsApp — a WhatsApp button per class teacher
with the message already written; the office presses Send. TASEMS itself sends nothing (no paid service)."""

from urllib.parse import unquote

import pytest

from apps.accounts.models import Scope
from apps.attendance.models import SectionAttendance

from .test_exam_documents import exam_setup  # noqa: F401 (fixture)
from .test_rls import app_role  # noqa: F401 (fixture)
from .test_round25 import app  # noqa: F401 (fixture)

pytestmark = pytest.mark.django_db


def test_remind_class_teachers_on_whatsapp(app, login_as):  # noqa: F811
    office = login_as(app["principal"])
    page = office.get("/attendance/remind/?date=2026-12-01").content.decode()
    assert "Sana Teacher" in page and "https://wa.me/923001234567?text=" in page
    text = unquote(page.split("https://wa.me/923001234567?text=", 1)[1].split('"', 1)[0])
    assert "Assalamualaikum Sana Teacher" in text and str(app["section"]) in text and "01-12-2026" in text
    # The buttons that lead here.
    assert "/attendance/remind/?date=2026-12-01" in office.get("/attendance/?date=2026-12-01").content.decode()
    assert "Remind class teachers" in office.get("/attendance/absent/?date=2026-12-01").content.decode()


def test_no_reminder_once_the_register_is_taken(app, login_as):  # noqa: F811
    SectionAttendance.objects.create(
        branch=app["branch"], section=app["section"], date="2026-12-01", taken_by=app["principal"]
    )
    page = login_as(app["principal"]).get("/attendance/remind/?date=2026-12-01").content.decode()
    assert "wa.me" not in page and "All registers are taken." in page


def test_teacher_without_mobile_and_class_without_teacher(app, login_as):  # noqa: F811
    teacher = app["teacher"]
    teacher.phone = ""
    teacher.save()
    page = login_as(app["principal"]).get("/attendance/remind/?date=2026-12-01").content.decode()
    assert "No mobile in the staff record" in page and "wa.me" not in page
    section = app["section"]
    section.class_teacher_staff = section.class_teacher = None
    section.save()
    page = login_as(app["principal"]).get("/attendance/remind/?date=2026-12-01").content.decode()
    assert "No class teacher set" in page and f"/academics/section/{section.id}/subjects/" in page


def test_remind_page_needs_attendance_access(app, login_as, make_user):  # noqa: F811
    nobody = login_as(make_user("accountant", Scope.BRANCH, app["branch"]))
    assert nobody.get("/attendance/remind/").status_code == 403

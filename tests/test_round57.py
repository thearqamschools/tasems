"""Round 57 (project lead, 10 Dec 2026): every staff-app screen reviewed — a "Me" tab with the number still to do,
Today with a greeting and the class as one line, attendance as a calendar, leave tiles and a live day count, the
week as day buttons, a short register, photo / file tiles, one detail at a time, the terms with a reading bar, and
sign-in help on WhatsApp. Same data and the same rules as before."""

import pytest

from apps.hr.models import LeaveType, ProfileChange

from .test_exam_documents import exam_setup  # noqa: F401 (fixture)
from .test_rls import app_role  # noqa: F401 (fixture)
from .test_round25 import TUESDAY, app, sign_in  # noqa: F401 (fixture)

pytestmark = pytest.mark.django_db


def test_me_tab_with_the_number_still_to_do(app, client):  # noqa: F811
    sign_in(client)
    page = client.get("/staff-app/").content.decode()
    assert 'class="sa-tab-badge"' in page and "/staff-app/about/" in page
    assert "Assalamualaikum," in page and "Sana Teacher" in page
    assert "Your file:" in page  # the nudge, until the file is complete


def test_today_shows_the_class_as_one_line_and_hides_a_bonus_not_given(app, client):  # noqa: F811
    sign_in(client)
    page = client.get("/staff-app/").content.decode()
    assert "Mark attendance" in page and "not marked yet" in page
    assert "Attendance bonus" not in page or "not given for your designation" not in page


def test_attendance_is_a_calendar_with_a_day_to_tap(app, client):  # noqa: F811
    sign_in(client)
    page = client.get("/staff-app/attendance/?month=2026-12").content.decode()
    assert 'class="sa-cal"' in page
    assert 'class="sa-cd present today"' in page and 'data-in="7:50 AM"' in page
    assert 'class="sa-arrow off"' in page  # no next month in the future


def test_leave_apply_counts_the_working_days(app, client):  # noqa: F811
    sign_in(client)
    t = LeaveType.objects.create(name="Casual", days_per_year=10)
    page = client.get("/staff-app/leave/apply/").content.decode()
    assert f'name="leave_type" value="{t.id}"' in page and 'data-left="10"' in page
    r = client.get("/staff-app/leave/days/?from=2026-12-01&to=2026-12-03").json()
    assert r["days"] == 3
    assert client.get("/staff-app/leave/days/?from=2026-12-03&to=2026-12-01").json()["days"] is None
    assert client.get("/staff-app/leave/days/?from=x&to=y").json()["days"] is None


def test_week_as_day_buttons_with_today_open(app, client):  # noqa: F811
    sign_in(client)
    page = client.get("/staff-app/classes/").content.decode()
    assert 'role="tablist"' in page
    assert f'id="day-tab-{TUESDAY.weekday()}" aria-controls="day-{TUESDAY.weekday()}" aria-selected="true"' in page
    assert "Class teacher" in page


def test_register_short_buttons_and_counts(app, client):  # noqa: F811
    sign_in(client)
    page = client.get(f"/staff-app/register/{app['section'].id}/").content.decode()
    assert "<span>Lv</span>" in page and "<span>Lt</span>" in page and 'class="sa-tally' in page


def test_documents_and_entries_use_photo_or_file_tiles(app, client):  # noqa: F811
    sign_in(client)
    page = client.get("/staff-app/about/documents/").content.decode()
    assert "data-sheet" in page and "data-ask-name" in page and 'id="upload-sheet"' in page
    page = client.get("/staff-app/about/education/add/").content.decode()
    assert "Take a photo" in page and "More details" in page and 'name="level" value="matric"' in page


def test_about_page_sheet_is_in_the_page_not_the_title(app, client):  # noqa: F811
    sign_in(client)
    page = client.get("/staff-app/about/").content.decode()
    title = page.split("<title>")[1].split("</title>")[0]
    assert "upload-sheet" not in title and 'id="upload-sheet"' in page


def test_one_detail_at_a_time_keeps_what_is_already_waiting(app, client):  # noqa: F811
    sign_in(client)
    page = client.get("/staff-app/about/").content.decode()
    assert "?f=email" in page and "Missing" in page
    page = client.get("/staff-app/about/change/?f=email").content.decode()
    assert 'name="email"' in page and 'name="phone"' not in page
    client.post("/staff-app/about/change/?f=email", {"email": "sana@example.com"})
    client.post("/staff-app/about/change/?f=father_name", {"father_name": "Ahmad"})
    req = ProfileChange.objects.get(employee=app["teacher"], status="pending")
    assert req.changes == {"email": "sana@example.com", "father_name": "Ahmad"}


def test_terms_have_jump_chips_and_a_reading_bar(app, client):  # noqa: F811
    sign_in(client)
    page = client.get("/staff-app/about/terms/").content.decode()
    assert 'class="sa-jump"' in page and 'class="sa-read"' in page and "I accept" in page


def test_sign_in_help_on_whatsapp_and_show_password(client):
    page = client.get("/staff-app/sign-in/").content.decode()
    assert "https://wa.me/923392406479?text=" in page and "0339-2406479" in page
    assert 'class="sa-pw-show"' in page and 'value="ur"' in page and 'value="en"' in page

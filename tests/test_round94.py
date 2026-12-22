"""Round 94 (project lead, 22 Dec 2026): Staff attendance (the day) — status buttons that filter the table, colours by
status, an Hours column, "Get attendance now" at the top that also works the day out again."""

import datetime as dt

import pytest

from apps.accounts.models import Scope
from apps.hr import services as S
from apps.hr.models import AttendanceMachine, StaffDay

from .test_hr import hr  # noqa: F401 (fixture)
from .test_round38_49 import DAY, staff  # noqa: F401 (fixtures)

pytestmark = pytest.mark.django_db


def test_status_buttons_count_within_the_other_filters(staff, login_as):  # noqa: F811
    client = login_as(staff["principal"])
    url = f"/staff/attendance/?date={DAY:%Y-%m-%d}"
    page = client.get(url).content.decode()
    assert "Show by status" in page and "sd-chip sd-all chosen" in page and "Not marked" in page
    # Status chosen: the table narrows, but the buttons still count everyone (so "Present 1" stays visible).
    page = client.get(url + "&status=absent").content.decode()
    assert "Bilal Guard" in page and "Amna Teacher" not in page
    assert "sd-chip sd-absent chosen" in page and '<span class="sd-n">1</span> Present' in page
    # Another filter: the buttons count only those staff.
    page = client.get(url + "&type=support").content.decode()
    assert '<span class="sd-n">0</span> Present' in page and '<span class="sd-n">1</span> Absent' in page
    # Half day / Holiday / Off day buttons only when someone has that status.
    assert "Half day" not in page.split('class="sd-status')[1].split("</nav>")[0]


def test_colours_and_hours(staff, login_as):  # noqa: F811
    StaffDay.objects.filter(employee=staff["teacher"], date=DAY).update(
        status="late", first_in=dt.time(7, 50), last_out=dt.time(13, 45)
    )
    d = StaffDay.objects.get(employee=staff["teacher"], date=DAY)
    assert d.hours_text == "5h 55m"
    assert StaffDay(date=DAY, first_in=dt.time(8, 0), status="present").hours_text == ""
    page = login_as(staff["principal"]).get(f"/staff/attendance/?date={DAY:%Y-%m-%d}").content.decode()
    assert "Hours" in page and "5h 55m" in page
    assert "sd-row sd-late" in page and "sd-row sd-absent" in page and "sd-row sd-none" in page


def test_get_attendance_now_also_works_the_day_out_again(staff, login_as, make_user, monkeypatch):  # noqa: F811
    director = make_user("branch_owner", Scope.BRANCH, staff["branch"])
    client = login_as(director)
    url = f"/staff/attendance/?date={DAY:%Y-%m-%d}"
    page = client.get(url).content.decode()
    assert "Get attendance now" not in page and "Work out again" in page  # no machine: the link stays
    AttendanceMachine.objects.create(branch=staff["branch"], name="Gate", host="127.0.0.1", port=1, added_by=director)
    rebuilt = []
    monkeypatch.setattr(S, "read_machine", lambda m, user=None: "0 new punches")
    monkeypatch.setattr(S, "rebuild_days", lambda branch, start, end, ids=None: rebuilt.append((start, end)) or 0)
    page = client.get(url).content.decode()
    assert "Get attendance now" in page and "Work out again" not in page
    client.post(url, {"action": "read_machines"})
    assert rebuilt == [(DAY, DAY)]

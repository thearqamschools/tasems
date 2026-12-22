"""Round 92 (lead, 22 Dec 2026, voice notes): the dashboard shows the students behind the attendance %: total,
present, absent, on leave and not marked yet; "Classes today" moves to the end as compact tiles, registers still
to take first."""

import pytest

from apps.accounts.models import Scope, User

from .test_dashboards import demo  # noqa: F401 (fixture)

pytestmark = pytest.mark.django_db


def _add_up(t):
    assert t["attended"] + t["absent"] + t["leave"] == t["total"]  # the marked students
    assert t["total"] + t["not_marked"] == t["students_today"]
    assert abs(sum(width for _key, width in t["bar"]) - (100 if t["students_today"] else 0)) < 0.01


def test_branch_students_today_add_up(demo, login_as):  # noqa: F811
    response = login_as(User.objects.get(username="demo-principal")).get("/")
    ctx = response.context
    att, classes = ctx["attendance"], ctx["classes"]
    _add_up(att)
    waiting = [c for c in classes if not c["register"]]
    assert att["open_registers"] == len(waiting)
    assert att["not_marked"] == sum(c["strength"] for c in waiting)
    assert att["registers"] + att["open_registers"] == att["due"]
    # Registers still to take come first; each group keeps class order.
    taken_flags = [c["register"] is not None for c in classes]
    assert taken_flags == sorted(taken_flags)
    for group in (waiting, [c for c in classes if c["register"]]):
        assert [c["order"] for c in group] == sorted(c["order"] for c in group)
    page = response.content.decode()
    assert "Students today" in page and "Not marked yet" in page
    # Classes today is the last panel, after Student records and Admissions.
    assert page.index('id="h-classes"') > page.index('id="h-students"') > page.index('id="h-adm"')
    assert "data-tiles" in page and 'data-tile-sort="rate"' in page


def test_network_students_today_add_up(org, make_user, login_as):
    ctx = login_as(make_user("network_admin", Scope.NETWORK)).get("/").context
    totals, rows = ctx["network_totals"], ctx["network"]
    _add_up(totals)
    for key in ("attended", "absent", "leave", "not_marked", "open_registers"):
        assert totals[key] == sum(r[key] for r in rows), key
    assert totals["due"] == totals["sections"]

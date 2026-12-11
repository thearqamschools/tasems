"""Rounds 61–65 (project lead, 11 Dec 2026): merge link in Advanced setup; no Saturday; minutes on bell times;
Save and empty the other class's box on a teacher clash."""

import datetime as dt

import pytest

from apps.academics import timetable as T
from apps.academics.models import SectionSubject, Subject, TimetableEntry
from apps.accounts.models import Scope
from apps.core.models import AuditEvent

from .test_timetable import school  # noqa: F401 (fixture)

pytestmark = pytest.mark.django_db


# ---- R61: duplicates are merged, not deleted — Advanced setup and Setup say where ----
def test_advanced_setup_subjects_points_to_merge(org, login_as, make_user):
    Subject.objects.create(code="17", name="Al-Quran")
    Subject.objects.get_or_create(code="al-quran", defaults={"name": "Al-Quran"})
    client = login_as(make_user("network_admin", Scope.NETWORK, is_staff=True, is_superuser=True))
    page = client.get("/admin/academics/subject/").content.decode()
    assert "Some subjects are entered twice" in page and "Al-Quran" in page
    assert "/setup/classes-subjects/merge/" in page
    hub = client.get("/setup/").content.decode()
    assert "Merge duplicate subjects" in hub


def test_refused_delete_in_advanced_setup_says_merge(school, login_as, make_user):  # noqa: F811
    english = Subject.objects.get(code="english")
    TimetableEntry.objects.create(branch=school["branch"], section=school["four"], weekday=0, period=school["p1"],
                                  subject=english)  # fmt: skip
    client = login_as(make_user("network_admin", Scope.NETWORK, is_staff=True, is_superuser=True))
    page = client.get(f"/admin/academics/subject/{english.id}/delete/").content.decode()
    assert "merge the two copies into one instead" in page and "/setup/classes-subjects/merge/" in page


def test_no_merge_card_without_duplicates(org, login_as, make_user):
    admin = login_as(make_user("network_admin", Scope.NETWORK))
    assert "Merge duplicate subjects" not in admin.get("/setup/").content.decode()


# ---- R63: minutes of each bell row ----
def test_bell_rows_show_their_minutes(school, login_as):  # noqa: F811
    from apps.academics.models import BellSet, Period

    bell = BellSet.objects.create(branch=school["branch"], name="Trial")
    Period.objects.create(branch=school["branch"], bell_set=bell, days="", number=1, label="Assembly",
                          starts_at=dt.time(8, 30), ends_at=dt.time(8, 40), is_break=True)  # fmt: skip
    Period.objects.create(branch=school["branch"], bell_set=bell, days="mon_thu", number=1,
                          starts_at=dt.time(8, 40), ends_at=dt.time(9, 15))  # fmt: skip
    client = login_as(school["principal"])
    every = client.get(f"/academics/timetable/bell-times/?set={bell.id}&day=every").content.decode()
    assert "10 min" in every
    mon = client.get(f"/academics/timetable/bell-times/?set={bell.id}&day=mon_thu").content.decode()
    assert "35 min" in mon and "10 min" in mon  # the greyed every-day Assembly too


# ---- R65: Save and empty the other class's box ----
def _two_classes(school):  # noqa: F811
    english = Subject.objects.get(code="english")
    for s in (school["four"], school["five"]):
        SectionSubject.objects.create(branch=school["branch"], section=s, subject=english, teacher=school["teacher"])
    p1, p3 = school["p1"], school["p3"]
    for day in (0, 1):
        TimetableEntry.objects.create(branch=school["branch"], section=school["four"], weekday=day, period=p1,
                                      subject=english)  # fmt: skip
    TimetableEntry.objects.create(branch=school["branch"], section=school["four"], weekday=0, period=p3,
                                  subject=english)  # fmt: skip
    return english


def test_clash_offers_save_and_empty(school, login_as):  # noqa: F811
    english = _two_classes(school)
    client = login_as(school["principal"])
    url = f"/academics/section/{school['five'].id}/timetable/"
    page = client.post(url, {f"c_0_{school['p1'].id}": english.id}).content.decode()
    assert "Not saved" in page and "Save and empty those boxes in the other classes" in page
    assert not TimetableEntry.objects.filter(section=school["five"]).exists()  # nothing changed yet
    r = client.post(url, {f"c_0_{school['p1'].id}": english.id, "replace": "1"})
    assert r.status_code == 302
    assert TimetableEntry.objects.filter(section=school["five"], weekday=0, period=school["p1"]).exists()
    four = TimetableEntry.objects.filter(section=school["four"])
    assert not four.filter(weekday=0, period=school["p1"]).exists()  # only the clashing box is emptied
    assert four.filter(weekday=1, period=school["p1"]).exists() and four.filter(weekday=0, period=school["p3"]).exists()
    assert AuditEvent.objects.filter(object_id=str(school["four"].pk), changes__emptied__isnull=False).exists()
    msgs = [str(m) for m in r.wsgi_request._messages]
    assert any("Emptied in Four-Rose" in m for m in msgs)


def test_save_grid_empties_only_with_replace(school):  # noqa: F811
    english = _two_classes(school)
    with pytest.raises(ValueError) as e:
        T.save_grid(school["five"], {(0, school["p1"].id): english}, None)
    assert e.value.args[1] is True  # a clash with another class only: Save and empty is offered
    emptied = T.save_grid(school["five"], {(0, school["p1"].id): english}, None, replace=True)
    assert list(emptied) == [school["four"]] and "English" in emptied[school["four"]][0]
    assert TimetableEntry.objects.filter(section=school["four"]).count() == 2

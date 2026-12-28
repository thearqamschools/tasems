"""Rounds 82–83 (project lead, 18 Dec 2026).

R82: the class test and attendance pictures are made for a phone screen (no grade, no summary lines, the class
teacher under the class name), "Share picture" and "Share today's attendance" without "(WhatsApp)", and the staff
page's More menu says "Left".
R83: Timetable → Clashes — one card per clash (the same clash on several days is one card), give one lecture to a
free teacher, make two sections of the same class one combined lecture, and undo the last fix.
"""

import pytest

from apps.academics import clash_fix as CF
from apps.academics import timetable as T
from apps.academics.models import Section, Subject, TimetableEntry
from apps.exams.class_tests import phone_fit

from .test_round60 import _staff, school  # noqa: F401 (fixture)
from .test_round74_75 import _lecture

pytestmark = pytest.mark.django_db
FIX = "/academics/timetable/clashes/fix/"


def test_phone_fit_grows_the_page_with_the_class():
    small, big = phone_fit(20, 62), phone_fit(100, 62)  # R104: 100 = two columns of 50
    assert small["phone"] and small["row_h"] > big["row_h"] and big["page_h"] > small["page_h"]


def _clash_on(school, days=(0, 1, 2, 3)):  # noqa: F811
    english, maths = Subject.objects.get(code="english"), Subject.objects.get(code="mathematics")
    for d in days:
        _lecture(school["three"], english, 1, school["aisha"], day=d)
        _lecture(school["four"], maths, 1, school["aisha"], day=d)
    return english, maths


def test_same_clash_on_four_days_is_one_card(school, login_as):  # noqa: F811
    _clash_on(school)
    cards, total = CF.cards(school["branch"], school["three"].session)
    assert total == 4 and len(cards) == 1
    card = cards[0]
    assert card["days"] == [0, 1, 2, 3] and card["days_text"] == "Mon–Thu" and not card["combine"]
    assert card["free_count"] == 1  # Saba is free
    page = login_as(school["principal"]).get("/academics/timetable/?tab=clashes").content.decode()
    assert "data-clash-card" in page and "Give to another teacher" in page and "Saba Noor" in page
    assert "left to fix" in page and "By teacher" in page
    for view in ("teacher", "day"):
        assert (
            "data-clash-card"
            in login_as(school["principal"]).get(f"/academics/timetable/?tab=clashes&view={view}").content.decode()
        )


def test_give_one_lecture_to_a_free_teacher_then_undo(school, login_as):  # noqa: F811
    _clash_on(school)
    card = CF.cards(school["branch"], school["three"].session)[0][0]
    client = login_as(school["principal"])
    lectures = [lec["ids"] for lec in card["lectures"]]
    data = {"action": "give", "lecture": lectures, "give": "1", "teacher_1": school["saba"].id,
            "day": ["0", "1", "2"]}  # fmt: skip
    r = client.post(FIX, data, follow=True)
    page = r.content.decode()
    assert "Fixed — " in page and "Saba Noor" in page and "Undo" in page
    moved = TimetableEntry.objects.filter(teacher_staff=school["saba"])
    assert sorted(moved.values_list("weekday", flat=True)) == [0, 1, 2]
    cards, total = CF.cards(school["branch"], school["three"].session)
    assert total == 1 and cards[0]["days"] == [3]  # Thursday was not ticked
    assert CF.fixed_today(school["branch"]) == 1
    client.post(FIX, {"action": "undo"})
    assert not TimetableEntry.objects.filter(teacher_staff=school["saba"]).exists()
    assert CF.cards(school["branch"], school["three"].session)[1] == 4


def test_give_refuses_a_busy_teacher_and_others_cannot_fix(school, login_as, make_user):  # noqa: F811
    english, _maths = _clash_on(school, days=(0,))
    five = Section.objects.create(branch=school["branch"], session=school["three"].session,
                                  class_level=school["four"].class_level, name="Tulip")  # fmt: skip
    _lecture(five, english, 1, school["saba"])  # Saba busy then
    card = CF.cards(school["branch"], school["three"].session)[0][0]
    client = login_as(school["principal"])
    data = {"action": "give", "lecture": [lec["ids"] for lec in card["lectures"]], "give": "1",
            "teacher_1": school["saba"].id, "day": ["0"]}  # fmt: skip
    page = client.post(FIX, data, follow=True).content.decode()
    assert "is not free then" in page
    assert not TimetableEntry.objects.filter(teacher_staff=school["saba"]).exists()
    from apps.accounts.models import Scope

    viewer = make_user("subject_teacher", Scope.BRANCH, school["branch"])
    assert login_as(viewer).post(FIX, data).status_code == 403


def test_two_sections_of_one_class_become_a_combined_lecture(school, login_as):  # noqa: F811
    english = Subject.objects.get(code="english")
    daisy = Section.objects.create(branch=school["branch"], session=school["three"].session,
                                   class_level=school["three"].class_level, name="Daisy")  # fmt: skip
    for d in (0, 1):
        _lecture(school["three"], english, 1, school["aisha"], day=d)
        _lecture(daisy, english, 1, school["aisha"], day=d)
    card = CF.cards(school["branch"], school["three"].session)[0][0]
    assert card["combine"]
    client = login_as(school["principal"])
    page = client.get("/academics/timetable/?tab=clashes").content.decode()
    assert "Make it a combined lecture" in page
    client.post(FIX, {"action": "combine", "lecture": [lec["ids"] for lec in card["lectures"]]})
    assert T.clashes(school["branch"], school["three"].session) == []
    groups = set(TimetableEntry.objects.filter(subject=english).values_list("group", flat=True))
    assert len(groups) == 2 and None not in groups  # one combined lecture per day
    client.post(FIX, {"action": "undo"})
    assert len(T.clashes(school["branch"], school["three"].session)) == 2


def test_r82_labels():
    from django.template.loader import get_template

    share = get_template("staffapp/_share_buttons.html").template.source
    assert '{% trans "Share picture" %}' in share and "Share picture (WhatsApp)" not in share
    reg = get_template("staffapp/register.html").template.source
    assert '{% trans "Share today\'s attendance" %}' in reg and "(WhatsApp / PDF)" not in reg
    assert '{% trans "Left" %}' in get_template("hr/employee.html").template.source

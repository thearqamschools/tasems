"""Round 78 (lead, 15 Dec 2026): a subject unticked in Setup → Class subjects goes from the class's subject teachers,
timetable and date sheet too. Papers with marks stay (results); last session is not touched."""

import datetime as dt

import pytest

from apps.academics.models import CurriculumSubject, Period, SectionSubject, Subject, TimetableEntry
from apps.accounts.models import Scope
from apps.exams.models import Exam, Mark, Paper
from apps.organisation.models import AcademicSession

from .test_exam_documents import exam_setup  # noqa: F401 (fixture)

pytestmark = pytest.mark.django_db


@pytest.fixture
def listed(exam_setup):  # noqa: F811
    """Class 4 with English, Urdu and Reading and Speaking; R&S has a teacher, a lecture and a paper."""
    section, exam = exam_setup["section"], exam_setup["exam"]
    level = section.class_level
    english, urdu = Subject.objects.get(code="english"), Subject.objects.get(code="urdu")
    rs = Subject.objects.create(code="900", name="Reading and Speaking")
    CurriculumSubject.objects.filter(class_level=level).delete()
    for n, s in enumerate([english, urdu, rs], start=1):
        CurriculumSubject.objects.create(class_level=level, subject=s, sort_order=n)
    SectionSubject.objects.create(branch=section.branch, section=section, subject=rs, periods_week=3)
    period = Period.objects.create(branch=section.branch, number=1, starts_at=dt.time(8), ends_at=dt.time(8, 40))
    TimetableEntry.objects.create(branch=section.branch, section=section, weekday=0, period=period, subject=rs)
    TimetableEntry.objects.create(branch=section.branch, section=section, weekday=1, period=period, subject=english)
    paper = Paper.objects.create(exam=exam, class_level=level, subject=rs, total_marks=25)
    return {**exam_setup, "level": level, "english": english, "urdu": urdu, "rs": rs, "paper": paper}


def _untick(client, level, keep):
    return client.post(
        f"/setup/classes-subjects/?class={level.id}",
        {"order": [s.id for s in keep], "keep": [s.id for s in keep]},
        follow=True,
    )


def test_unticked_subject_leaves_teachers_timetable_and_date_sheet(listed, login_as, make_user):
    client = login_as(make_user("network_admin", Scope.NETWORK))
    level, rs, section = listed["level"], listed["rs"], listed["section"]
    page = _untick(client, level, [listed["english"], listed["urdu"]]).content.decode()
    assert not CurriculumSubject.objects.filter(class_level=level, subject=rs).exists()
    assert not SectionSubject.objects.filter(section=section, subject=rs).exists()
    assert not TimetableEntry.objects.filter(section=section, subject=rs).exists()
    assert TimetableEntry.objects.filter(section=section, subject=listed["english"]).exists()  # others untouched
    assert not Paper.objects.filter(pk=listed["paper"].pk).exists()
    assert "Reading and Speaking taken off" in page
    sheet = client.get(f"/exams/{listed['exam'].id}/date-sheet/?class={level.id}&edit=1").content.decode()
    assert "Reading and Speaking" not in sheet
    principal = login_as(listed["principal"])
    subjects = principal.get(f"/academics/section/{section.id}/subjects/").content.decode()
    assert f'name="s_{rs.id}"' not in subjects  # no row (it can still be added on purpose from the list)


def test_paper_with_marks_is_kept_and_named(listed, login_as, make_user):
    admin = make_user("network_admin", Scope.NETWORK)
    kid = listed["kids"][0]
    Mark.objects.create(branch=listed["branch"], paper=listed["paper"], student=kid, section=listed["section"],
                        obtained=20, entered_by=admin)  # fmt: skip
    client = login_as(admin)
    page = _untick(client, listed["level"], [listed["english"], listed["urdu"]]).content.decode()
    assert Paper.objects.filter(pk=listed["paper"].pk).exists() and Mark.objects.filter(student=kid).exists()
    assert not SectionSubject.objects.filter(subject=listed["rs"]).exists()
    assert "already have marks, so they were kept" in page


def test_leftovers_from_before_the_fix_can_be_taken_off(listed, login_as, make_user):
    """Subjects unticked before v66 still have their teacher, lectures and papers: Setup lists them with a button."""
    level, rs = listed["level"], listed["rs"]
    CurriculumSubject.objects.filter(class_level=level, subject=rs).delete()  # as the old version left it
    client = login_as(make_user("network_admin", Scope.NETWORK))
    page = client.get(f"/setup/classes-subjects/?class={level.id}").content.decode()
    assert "Not in this class&#x27;s list, but still used" in page or "Not in this class's list, but still used" in page
    assert "Reading and Speaking" in page
    client.post(f"/setup/classes-subjects/?class={level.id}", {"action": "take_off", "subject_id": rs.id})
    assert not SectionSubject.objects.filter(subject=rs).exists()
    assert not TimetableEntry.objects.filter(subject=rs).exists()
    assert not Paper.objects.filter(subject=rs).exists()
    page = client.get(f"/setup/classes-subjects/?class={level.id}").content.decode()
    assert "but still used" not in page


def test_take_off_refuses_a_listed_subject_and_last_session(listed, login_as, make_user):
    level, rs = listed["level"], listed["rs"]
    client = login_as(make_user("network_admin", Scope.NETWORK))
    client.post(f"/setup/classes-subjects/?class={level.id}", {"action": "take_off", "subject_id": rs.id})
    assert SectionSubject.objects.filter(subject=rs).exists()  # still ticked: nothing removed
    old = AcademicSession.objects.create(name="2025-26", starts_on=dt.date(2025, 4, 1), ends_on=dt.date(2026, 3, 31))
    old_exam = Exam.objects.create(session=old, kind="final", name="Final 2025-26")
    old_paper = Paper.objects.create(exam=old_exam, class_level=level, subject=rs, total_marks=25)
    _untick(client, level, [listed["english"], listed["urdu"]])
    assert Paper.objects.filter(pk=old_paper.pk).exists()  # last session's papers are history


def test_principal_cannot_take_off(listed, login_as):
    client = login_as(listed["principal"])
    r = client.post(f"/setup/classes-subjects/?class={listed['level'].id}",
                    {"action": "take_off", "subject_id": listed["rs"].id})  # fmt: skip
    assert r.status_code == 403

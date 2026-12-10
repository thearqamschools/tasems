"""Round 47 (project lead, 8–9 Dec 2026): subjects entered twice are merged — the copy with the school's number code
stays; classes, papers with marks, teachers, timetable, diary move onto it. The starter subjects are no longer put
back each time TASEMS starts; a new subject gets the next number as its code."""

import datetime as dt

import pytest
from django.core.management import call_command

from apps.academics import merge as M
from apps.academics.models import CurriculumSubject, SectionSubject, Subject
from apps.accounts.models import Scope
from apps.diary.models import Diary, DiaryEntry
from apps.exams.models import Mark, Paper

from .test_exam_documents import exam_setup  # noqa: F401 (fixture)

pytestmark = pytest.mark.django_db


@pytest.fixture
def twins(exam_setup):  # noqa: F811
    """The school's copies (number codes) next to TASEMS's word-code copies, as in the lead's screenshots."""
    english = Subject.objects.get(code="english")
    school = Subject.objects.create(code="1", name="English")
    urdu_school = Subject.objects.create(code="2", name="urdu ")
    return {**exam_setup, "word": english, "school": school, "urdu_school": urdu_school}


def mark(paper, student, user, section, value=40):
    return Mark.objects.create(
        branch=section.branch, paper=paper, student=student, section=section, obtained=value, entered_by=user
    )


def test_duplicates_found_and_number_code_kept_first(twins):
    groups = {g[0].name.strip().lower(): g for g in M.duplicates()}
    assert groups["english"][0].code == "1" and groups["english"][1].code == "english"
    assert groups["urdu"][0].code == "2"


def test_merge_moves_classes_papers_marks_teachers_and_diary(twins):
    word, school, section, user = twins["word"], twins["school"], twins["section"], twins["principal"]
    paper = twins["english"]  # the Mid-Term English paper of Class 4 (word-code copy) with marks
    mark(paper, twins["kids"][0], user, section)
    empty_twin = Paper.objects.create(exam=paper.exam, class_level=paper.class_level, subject=school, total_marks=50)
    SectionSubject.objects.create(branch=section.branch, section=section, subject=word)
    diary = Diary.objects.create(branch=section.branch, section=section, date=dt.date(2026, 11, 2), written_by=user)
    DiaryEntry.objects.create(diary=diary, subject=word, in_class="Unit 3")
    DiaryEntry.objects.create(diary=diary, subject=school, home_task="Page 12")
    in_class = CurriculumSubject.objects.filter(class_level=paper.class_level)
    level_order = list(in_class.values_list("subject__code", flat=True))
    result = M.merge(school, word, user)
    assert result.ok and not Subject.objects.filter(pk=word.pk).exists()
    paper.refresh_from_db()
    assert paper.subject == school and paper.marks.count() == 1
    assert not Paper.objects.filter(pk=empty_twin.pk).exists()
    assert SectionSubject.objects.get(section=section).subject == school
    entry = DiaryEntry.objects.get(diary=diary)
    assert entry.subject == school and "Unit 3" in entry.in_class and entry.home_task == "Page 12"
    new_order = list(in_class.values_list("subject__code", flat=True))
    assert new_order == ["1" if c == "english" else c for c in level_order]  # same place in the class
    school.refresh_from_db()
    assert school.name_ur == "انگریزی"  # the Urdu name came with it


def test_two_papers_with_marks_are_not_merged(twins):
    word, school, section, user = twins["word"], twins["school"], twins["section"], twins["principal"]
    paper = twins["english"]
    mark(paper, twins["kids"][0], user, section)
    other = Paper.objects.create(exam=paper.exam, class_level=paper.class_level, subject=school, total_marks=50)
    mark(other, twins["kids"][1], user, section)
    result = M.merge(school, word, user)
    assert not result.ok and "both papers have marks" in result.problems[0]
    assert Subject.objects.filter(pk=word.pk).exists()  # nothing changed


def test_merge_page_for_head_office_only(twins, login_as, make_user):
    branch_user = login_as(make_user("principal", Scope.BRANCH, twins["branch"]))
    assert branch_user.get("/setup/classes-subjects/merge/").status_code == 403
    admin = login_as(make_user("network_admin", Scope.NETWORK))
    page = admin.get("/setup/classes-subjects/merge/").content.decode()
    assert "English" in page and 'value="english"' not in page
    assert "Merge duplicate subjects" in admin.get("/setup/classes-subjects/").content.decode()
    admin.post("/setup/classes-subjects/merge/",
               {"subject": [twins["school"].id, twins["word"].id], "keep": twins["school"].id})  # fmt: skip
    assert not Subject.objects.filter(code="english").exists()


def test_seed_does_not_bring_subjects_back_and_new_subject_gets_a_number(twins, login_as, make_user):
    M.merge(twins["school"], twins["word"], twins["principal"])
    call_command("seed_tasems", verbosity=0)  # runs each time TASEMS starts
    assert not Subject.objects.filter(code="english").exists()
    admin = login_as(make_user("network_admin", Scope.NETWORK))
    level = twins["english"].class_level
    admin.post(f"/setup/classes-subjects/?class={level.id}", {"action": "add_subject", "name": "General Knowledge"})
    gk = Subject.objects.get(name="General Knowledge")
    assert gk.code.isdigit()
    admin.post(f"/setup/classes-subjects/?class={level.id}", {"action": "add_subject", "name": "general knowledge"})
    assert Subject.objects.filter(name__iexact="general knowledge").count() == 1

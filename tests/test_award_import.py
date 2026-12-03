"""Award lists of many sections imported from one Excel (project lead, 2 Dec 2026); quarter marks allowed."""

import io
from decimal import Decimal as D

import pytest
from openpyxl import Workbook

from apps.accounts.models import Scope
from apps.exams.models import Mark

from .test_exam_documents import exam_setup  # noqa: F401 (fixture)

pytestmark = pytest.mark.django_db


def _xlsx(rows):
    wb = Workbook()
    ws = wb.active
    ws.append(["Class", "Section", "Comp. Code", "Name", "Subject", "Marks"])
    for r in rows:
        ws.append(r)
    buffer = io.BytesIO()
    wb.save(buffer)
    buffer.seek(0)
    buffer.name = "lists.xlsx"
    return buffer


def test_award_lists_check_then_save(exam_setup, login_as, make_user):  # noqa: F811
    exam, kids = exam_setup["exam"], exam_setup["kids"]
    a, b = kids
    rows = [
        ["Four", "Rose", a.admission_no, a.full_name, "English", 45.25],  # quarter marks
        ["Four", "Rose", a.admission_no, a.full_name, "Urdu", "A"],
        ["Class 4", "rose", "", b.full_name, "Eng", 40],  # no code: by name; subject alias
        ["Four", "Rose", b.admission_no, b.full_name, "Urdu", None],  # empty: left out
        ["Four", "Rose", "999", "Nobody Here", "English", 30],  # not in the section
        ["Four", "Rose", a.admission_no, a.full_name, "Kids Book", 10],  # no such paper
        ["Four", "Rose", b.admission_no, b.full_name, "English", 60],  # over the total
        ["Nursery", "Lily", "1", "X", "English", 10],  # no such section
    ]
    office = login_as(exam_setup["principal"])
    url = f"/exams/{exam.id}/import-award-lists/"
    assert "Import award lists" in office.get(url).content.decode()
    page = office.post(url, {"step": "check", "file": _xlsx(rows)}).content.decode()
    assert "3 marks ready for 1 sections" in page and "4 rows cannot be matched" in page
    assert not Mark.objects.exists()  # nothing saved on checking
    token = office.session["award_import"]["token"]
    office.post(url, {"step": "save", "token": token})
    marks = {(m.student_id, m.paper.subject.code): m for m in Mark.objects.select_related("paper__subject")}
    assert marks[(a.id, "english")].obtained == D("45.25") and marks[(a.id, "urdu")].status == "absent"
    assert marks[(b.id, "english")].obtained == D("40") and (b.id, "urdu") not in marks
    teacher = login_as(make_user("class_teacher", Scope.BRANCH, exam_setup["branch"]))
    assert teacher.get(url).status_code == 403


def test_quarter_marks_on_the_marks_page():
    from apps.exams.services import parse_marks

    assert parse_marks("20.75", 25) == D("20.75") and parse_marks("20.25", 25) == D("20.25")
    with pytest.raises(ValueError):
        parse_marks("20.3", 25)


def test_comp_code_decides_even_when_the_name_differs(exam_setup, login_as):  # noqa: F811
    """Lead, 2 Dec 2026: "computer code se tally karna hai" — the name on the list may differ."""
    exam, (a, _b) = exam_setup["exam"], exam_setup["kids"]
    office = login_as(exam_setup["principal"])
    url = f"/exams/{exam.id}/import-award-lists/"
    rows = [["Four", "Jasmine", a.admission_no, "Totally Different Name", "English", 30]]  # wrong section and name
    page = office.post(url, {"step": "check", "file": _xlsx(rows)}).content.decode()
    assert "1 marks ready" in page and "matched by code" in page
    office.post(url, {"step": "save", "token": office.session["award_import"]["token"]})
    assert Mark.objects.get(student=a).obtained == D("30")


def test_exact_subject_name_wins_over_a_similar_one(exam_setup, login_as):  # noqa: F811
    """Lead, 3 Dec 2026: Prep had both "E.V.S + I.S" and "E.V.S" papers; each list row goes to its own paper."""
    from apps.academics.models import Subject
    from apps.exams.models import Paper

    exam, section, (a, _b) = exam_setup["exam"], exam_setup["section"], exam_setup["kids"]
    level = section.class_level
    for name, code in (("E.V.S + I.S", "evs-is"), ("E.V.S", "evs")):
        Paper.objects.create(exam=exam, class_level=level, subject=Subject.objects.create(name=name, code=code),
                             total_marks=20)  # fmt: skip
    office = login_as(exam_setup["principal"])
    url = f"/exams/{exam.id}/import-award-lists/"
    rows = [["Four", "Rose", a.admission_no, a.full_name, "E.V.S + I.S", 18.5],
            ["Four", "Rose", a.admission_no, a.full_name, "E.V.S", 17]]  # fmt: skip
    office.post(url, {"step": "check", "file": _xlsx(rows)})
    office.post(url, {"step": "save", "token": office.session["award_import"]["token"]})
    got = {m.paper.subject.name: m.obtained for m in Mark.objects.filter(student=a).select_related("paper__subject")}
    assert got == {"E.V.S + I.S": D("18.5"), "E.V.S": D("17")}

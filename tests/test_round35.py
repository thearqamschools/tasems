"""Rounds 35–36 (project lead, 3 Dec 2026): removing a paper with its marks, emptied marks removed; moving a student
to another section / class with history, unpaid vouchers following; removing an emptied section."""

import datetime as dt

import pytest

from apps.academics.models import Section
from apps.accounts.models import Scope
from apps.exams.models import Mark, Paper
from apps.fees.models import Voucher
from apps.people.models import Enrolment, SectionMove

from .test_exam_documents import exam_setup  # noqa: F401 (fixture)

pytestmark = pytest.mark.django_db


def _voucher(student, section, status, number, user):
    d = dt.date(2026, 12, 1)
    return Voucher.objects.create(branch=student.branch, number=number, student=student, section=section,
                                  first_month=d, last_month=d, issued_on=d, due_on=d, status=status,
                                  created_by=user)  # fmt: skip


def test_paper_removed_with_its_marks_and_emptied_cells(exam_setup, login_as, make_user):  # noqa: F811
    exam, section, english, (a, b) = (
        exam_setup["exam"],
        exam_setup["section"],
        exam_setup["english"],
        exam_setup["kids"],
    )
    urdu = Paper.objects.get(exam=exam, subject__code="urdu")
    principal = login_as(exam_setup["principal"])
    marks_url = f"/exams/{exam.id}/section/{section.id}/marks/"
    principal.post(marks_url, {f"m_{a.id}_{english.id}": "40", f"m_{a.id}_{urdu.id}": "30",
                               f"m_{b.id}_{english.id}": "35", f"m_{b.id}_{urdu.id}": "20"})  # fmt: skip
    assert Mark.objects.count() == 4
    # An emptied cell removes that saved mark.
    principal.post(marks_url, {f"m_{a.id}_{english.id}": "40", f"m_{a.id}_{urdu.id}": "",
                               f"m_{b.id}_{english.id}": "35", f"m_{b.id}_{urdu.id}": "20"})  # fmt: skip
    assert not Mark.objects.filter(student=a, paper=urdu).exists() and Mark.objects.count() == 3
    # A paper with marks is kept unless it is ticked in the Remove column (R38-4).
    admin = login_as(make_user("network_admin", Scope.NETWORK))
    url = f"/exams/{exam.id}/papers/?class={section.class_level_id}"
    keep = {f"total_{english.subject_id}": "50", f"total_{urdu.subject_id}": ""}
    page = admin.post(url, keep, follow=True).content.decode()
    assert "Remove column" in page and "with its marks (" in page  # the hint and the tick in its own column
    assert Paper.objects.filter(pk=urdu.pk).exists()
    admin.post(url, {**keep, f"remove_{urdu.subject_id}": "1"})
    assert not Paper.objects.filter(pk=urdu.pk).exists() and Mark.objects.filter(paper=english).count() == 2


def test_move_a_student_keeps_history_and_moves_unpaid_vouchers(exam_setup, login_as):  # noqa: F811
    section, (a, b) = exam_setup["section"], exam_setup["kids"]
    principal_user = exam_setup["principal"]
    other = Section.objects.create(branch=section.branch, session=section.session, class_level=section.class_level,
                                   name="Jasmine")  # fmt: skip
    open_v = _voucher(a, section, Voucher.Status.OPEN, 9001, principal_user)
    paid_v = _voucher(a, section, Voucher.Status.PAID, 9002, principal_user)
    office = login_as(principal_user)
    assert "Move to another section" in office.get(f"/students/{a.id}/").content.decode()
    office.post(f"/students/{a.id}/move/", {"section": other.id, "moved_on": "2026-12-03", "reason": "Parents asked"})
    assert Enrolment.objects.get(student=a).section == other
    move = SectionMove.objects.get(student=a)
    assert move.from_label.endswith("Rose") and move.to_label.endswith("Jasmine") and move.vouchers_moved == 1
    open_v.refresh_from_db(), paid_v.refresh_from_db()
    assert open_v.section == other and paid_v.section == section  # paid keeps its printed section
    page = office.get(f"/students/{a.id}/").content.decode()
    assert "Section history" in page and "Parents asked" in page
    # Several at once; then the emptied section can be removed (its paid voucher relabelled).
    office.post(f"/students/move/?from={section.id}", {"student": [b.id], "section": other.id,
                                                       "moved_on": "2026-12-03", "reason": "Joined"})  # fmt: skip
    assert Enrolment.objects.get(student=b).section == other
    from apps.core import deletion

    deletion.delete("section", section, principal_user, "Not needed")
    paid_v.refresh_from_db()
    assert paid_v.section == other and not Section.objects.filter(pk=section.pk).exists()

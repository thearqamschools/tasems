"""Round 104 (lead, 28 Dec 2026): in a big class not every student came in the shared picture (only page 1 of the
phone PDF became the picture, and long names pushed the last rows onto page 2). Now nothing is cut, names stay on
one line, and from 36 students the picture has two columns side by side (lead chose "two columns, one picture")."""

import datetime as dt
import io
from decimal import Decimal

import pytest
from PIL import Image

from apps.academics.models import Subject
from apps.attendance import day_sheet as DS
from apps.attendance.models import AttendanceRecord
from apps.exams import class_tests as CT
from apps.exams.models import ClassTest, ClassTestMark
from apps.people.models import Enrolment, Student

from .test_exam_documents import exam_setup  # noqa: F401 (fixture)
from .test_round25 import TUESDAY, app  # noqa: F401 (fixture)

LONG = ["Muhammad Abdul Rehman Siddiqui", "Syeda Ayesha Fatima Bukhari", "Muhammad Abu Bakar Siddique", "Qasim Ali"]


def test_fit_and_columns():
    assert CT.phone_fit(35, 62)["cols"] == 1 and CT.phone_fit(36, 62)["cols"] == 2
    assert CT.phone_fit(36, 62)["page_w"] == 250 and CT.phone_fit(20, 62)["page_w"] == 125
    cols = CT.columns(list(range(51)), 2)
    assert [c["offset"] for c in cols] == [0, 26] and len(cols[0]["lines"]) == 26 and cols[1]["lines"][-1] == 50
    assert CT.columns([], 2) == [{"offset": 0, "lines": []}]


@pytest.mark.django_db
def test_big_class_pictures_hold_every_student(app):  # noqa: F811
    branch, section, teacher = app["branch"], app["section"], app["teacher"]
    for n in range(48):
        first, _, last = LONG[n % 4].partition(" ")
        s = Student.objects.create(branch=branch, admission_no=str(5000 + n), first_name=first, last_name=last,
                                   father_name="F", gender="male", admission_date=dt.date(2026, 4, 1))  # fmt: skip
        Enrolment.objects.create(branch=branch, student=s, session=section.session, section=section, roll_no=n + 10)
    english = Subject.objects.get(code="english")
    test = ClassTest.objects.create(branch=branch, section=section, subject=english, date=TUESDAY, topic="Unit 3",
                                    total_marks=20, created_by=app["principal"])  # fmt: skip
    for e in Enrolment.objects.filter(section=section):
        ClassTestMark.objects.create(branch=branch, test=test, student=e.student, obtained=Decimal(15))
        AttendanceRecord.objects.create(branch=branch, student=e.student, section=section, date=TUESDAY,
                                        status="present", marked_by=app["principal"])  # fmt: skip
    html = CT.sheet_html(test, phone=True)
    assert html.count('<td class="col">') == 2 and ">50</td>" in html and "s2" in html  # 50 students, two columns
    assert DS.sheet_html(section, TUESDAY, teacher, phone=True).count('<td class="col">') == 2
    assert CT.sheet_html(test).count('<td class="col">') == 1  # the A4 PDF keeps one column
    for jpg in (CT.sheet_jpg(test), DS.sheet_jpg(section, TUESDAY, teacher)):
        w, h = Image.open(io.BytesIO(jpg)).size
        assert w > 1900 and h < 2600  # wide, not a long strip
    calls = []

    def make(taller):  # a first try that spills onto a second page is made longer, never cut
        calls.append(taller)
        return CT.sheet_pdf(test, phone=True, taller=taller) if len(calls) > 1 else _two_pages()

    CT.phone_jpg(make)
    assert calls[:2] == [1.0, 1.5]


def _two_pages():
    from weasyprint import HTML

    return HTML(string="<p>a</p><p style='page-break-before:always'>b</p>").write_pdf()

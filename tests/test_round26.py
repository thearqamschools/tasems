"""Rounds 26–27 (project lead, 1 Dec 2026): one staff member's whole month of attendance edited on one page; the class
teachers' sheet (PDF / print / Excel) and "(EMP.code) Name" for the class teacher."""

import datetime as dt
import io

import pytest
from openpyxl import load_workbook

from apps.academics.models import Section
from apps.accounts.models import Scope
from apps.hr.models import StaffDay

from .test_exam_documents import exam_setup  # noqa: F401 (fixture)
from .test_round7 import TODAY, staff  # noqa: F401 (fixture)

pytestmark = pytest.mark.django_db


def test_whole_month_of_one_person_on_one_page(staff, login_as, make_user):  # noqa: F811
    e = staff["person"]("E1", "Sana")
    first = TODAY.replace(day=1)
    StaffDay.objects.create(branch=e.branch, employee=e, date=first + dt.timedelta(days=1), status="absent")
    office = login_as(staff["director"])
    url = f"/staff/{e.id}/attendance/edit/?month={first:%Y-%m}"
    page = office.get(url).content.decode()
    assert "(E1) Sana" in page and f"s_{first:%Y-%m-%d}" in page and f"s_{TODAY:%Y-%m-%d}" in page
    assert f"s_{TODAY + dt.timedelta(days=1):%Y-%m-%d}" not in page  # not past today
    d2, d3 = first + dt.timedelta(days=1), first + dt.timedelta(days=2)
    data = {f"s_{d2}": "present", f"i_{d2}": "07:45", f"o_{d2}": "13:30", f"s_{d3}": "late", f"i_{d3}": "08:10"}
    assert "Write the reason" in office.post(url, data, follow=True).content.decode()
    assert not StaffDay.objects.filter(employee=e, is_corrected=True).exists()
    office.post(url, {**data, "reason": "Machine was not working"})
    days = {d.date: d for d in StaffDay.objects.filter(employee=e)}
    assert days[d2].status == "present" and days[d2].first_in == dt.time(7, 45) and days[d2].is_corrected
    assert days[d3].status == "late" and days[d3].last_out is None and days[d3].note == "Machine was not working"
    assert StaffDay.objects.filter(employee=e, is_corrected=True).count() == 2  # only the changed days
    # The same values again change nothing.
    assert "Nothing was changed" in office.post(url, {**data, "reason": "x"}, follow=True).content.decode()
    assert "Edit attendance" in office.get(f"/staff/{e.id}/").content.decode()
    assert "Edit attendance" in office.get(f"/staff/attendance/month/?month={first:%Y-%m}").content.decode()
    teacher = login_as(make_user("class_teacher", Scope.BRANCH, staff["branch"]))
    assert teacher.get(url).status_code == 403


def test_class_teachers_sheet_and_employee_code(exam_setup, login_as):  # noqa: F811
    from apps.hr.models import Employee

    branch, section = exam_setup["branch"], exam_setup["section"]
    t = Employee.objects.create(
        branch=branch, code="T7", full_name="Sana Bibi", gender="female", designation="Teacher",
        staff_type="teaching", joined_on=dt.date(2026, 4, 1),
    )  # fmt: skip
    section.class_teacher_staff = t
    section.capacity = 30
    section.save()
    Section.objects.create(branch=branch, session=section.session, class_level=section.class_level, name="Jasmine")
    office = login_as(exam_setup["principal"])
    page = office.get("/setup/sections/").content.decode()
    assert "(T7) Sana Bibi" in page and "Class teachers" in page
    pdf = office.get("/setup/sections/?format=pdf")
    assert pdf["Content-Type"] == "application/pdf" and pdf.content[:4] == b"%PDF"
    printed = office.get("/setup/sections/?print=1").content.decode()
    assert "(T7) Sana Bibi" in printed and "window.print()" in printed
    ws = load_workbook(io.BytesIO(office.get("/setup/sections/?format=xlsx").content)).active
    rows = [[c for c in r] for r in ws.iter_rows(min_row=2, values_only=True)]
    assert rows[0] == ["Class", "Section", "Boys / Girls", "Campus", "Class teacher", "Strength", "Capacity"]
    rose = next(r for r in rows if r[1] == "Rose")
    jasmine = next(r for r in rows if r[1] == "Jasmine")
    assert rose[4] == "(T7) Sana Bibi" and rose[5] == 2 and rose[6] == 30
    assert jasmine[4] in (None, "")  # empty: to write the name by hand

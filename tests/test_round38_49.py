"""Round 38 (project lead, 3 Dec 2026): filters on Staff attendance and the Monthly sheet, with Excel / PDF / Print
following them; "Get attendance now" on the day page; the Remove column on Exams → Edit (tested in test_round35).
Round 49 (lead, 8 Dec 2026): "My salary" in the staff app — net salary and what was received, own months only."""

import datetime as dt
import io
from decimal import Decimal

import pytest
from django.utils import timezone

from apps.accounts.models import Scope
from apps.hr import services as S
from apps.hr.models import AttendanceMachine, Employee, StaffDay
from apps.payroll.models import PayrollRun, Payslip, SalaryPayment

from .test_exam_documents import exam_setup  # noqa: F401 (fixture)
from .test_hr import hr  # noqa: F401 (fixture)
from .test_rls import app_role  # noqa: F401 (fixture)
from .test_round25 import PASSWORD, app, sign_in  # noqa: F401 (fixtures)

pytestmark = pytest.mark.django_db

DAY = dt.date(2026, 12, 2)


@pytest.fixture
def staff(hr, monkeypatch):  # noqa: F811
    monkeypatch.setattr(timezone, "localdate", lambda *a, **k: dt.date(2026, 12, 3))
    teacher = hr["employee"](full_name="Amna Teacher", designation="Teacher")
    guard = hr["employee"](full_name="Bilal Guard", designation="Guard", staff_type="support")
    qari = hr["employee"](full_name="Qari Hamid", designation="Qari", staff_type="hifz")
    StaffDay.objects.create(branch=hr["branch"], employee=teacher, date=DAY, status="present")
    StaffDay.objects.create(branch=hr["branch"], employee=guard, date=DAY, status="absent")
    return {**hr, "teacher": teacher, "guard": guard, "qari": qari}


def test_day_page_filters_and_reports_follow_them(staff, login_as):
    client = login_as(staff["principal"])
    url = f"/staff/attendance/?date={DAY:%Y-%m-%d}"
    page = client.get(url).content.decode()
    assert "Amna Teacher" in page and "Bilal Guard" in page and "Designation" in page and "Status of the day" in page
    page = client.get(url + "&designation=Teacher").content.decode()
    assert "Amna Teacher" in page and "Bilal Guard" not in page and "Showing only: Designation: Teacher" in page
    page = client.get(url + "&status=absent").content.decode()
    assert "Bilal Guard" in page and "Amna Teacher" not in page
    page = client.get(url + "&status=none").content.decode()  # nothing recorded
    assert "Qari Hamid" in page and "Amna Teacher" not in page
    page = client.get(url + "&type=support&q=bil").content.decode()
    assert "Bilal Guard" in page and "Amna Teacher" not in page
    printed = client.get(url + "&designation=Guard&print=1").content.decode()
    assert "Bilal Guard" in printed and "Amna Teacher" not in printed and "Designation: Guard" in printed
    from openpyxl import load_workbook

    ws = load_workbook(io.BytesIO(client.get(url + "&designation=Guard&format=xlsx").content)).active
    values = [c for row in ws.iter_rows(values_only=True) for c in row if c]
    assert "Designation: Guard" in values and "Bilal Guard" in values and "Amna Teacher" not in values
    # An unknown value is ignored rather than hiding everyone.
    assert "Amna Teacher" in client.get(url + "&designation=Nobody&type=x").content.decode()


def test_month_sheet_filters_and_excel(staff, login_as):
    client = login_as(staff["principal"])
    url = "/staff/attendance/month/?month=2026-12"
    page = client.get(url + "&type=hifz").content.decode()
    assert "Qari Hamid" in page and "Amna Teacher" not in page and "Staff type: Hifz" in page
    from openpyxl import load_workbook

    ws = load_workbook(io.BytesIO(client.get(url + "&q=amna&format=xlsx").content)).active
    names = [row[2] for row in ws.iter_rows(min_row=3, values_only=True) if row and len(row) > 2]
    assert "Amna Teacher" in names and "Bilal Guard" not in names
    assert "Search: amna" in ws["A1"].value


def test_get_attendance_now_on_the_day_page(staff, login_as, make_user, monkeypatch):
    director = make_user("branch_owner", Scope.BRANCH, staff["branch"])
    client = login_as(director)
    url = f"/staff/attendance/?date={DAY:%Y-%m-%d}"
    assert "Get attendance now" not in client.get(url).content.decode()  # no machine yet
    AttendanceMachine.objects.create(branch=staff["branch"], name="Gate", host="127.0.0.1", port=1, added_by=director)
    read = []
    monkeypatch.setattr(S, "read_machine", lambda m, user=None: read.append(m.name) or "12 new punches")
    assert "Get attendance now" in client.get(url).content.decode()
    page = client.post(url, {"action": "read_machines"}, follow=True).content.decode()
    assert read == ["Gate"] and "Gate: 12 new punches" in page
    # Someone who may not use the machines cannot press it.
    teacher = make_user("class_teacher", Scope.BRANCH, staff["branch"])
    assert login_as(teacher).post(url, {"action": "read_machines"}).status_code in (302, 403)
    assert read == ["Gate"]


def _slip(run, e, net):
    return Payslip.objects.create(
        branch=run.branch, run=run, employee=e, monthly_salary=Decimal(net), days_in_month=30, days_employed=30,
        deduction=Decimal(0), net_pay=Decimal(net),
    )  # fmt: skip


def test_my_salary_in_the_staff_app(app, client):  # noqa: F811
    teacher, branch, principal = app["teacher"], app["branch"], app["principal"]
    other = Employee.objects.create(
        branch=branch, code="T2", full_name="Other Teacher", gender="female", designation="Teacher",
        staff_type="teaching", joined_on=dt.date(2026, 4, 1),
    )  # fmt: skip
    oct_run = PayrollRun.objects.create(branch=branch, month=dt.date(2026, 10, 1), finalised_by=principal)
    nov_run = PayrollRun.objects.create(branch=branch, month=dt.date(2026, 11, 1), finalised_by=principal)
    cancelled = PayrollRun.objects.create(
        branch=branch, month=dt.date(2026, 9, 1), finalised_by=principal, status=PayrollRun.Status.CANCELLED
    )
    paid = _slip(oct_run, teacher, 41500)
    SalaryPayment.objects.create(branch=branch, payslip=paid, amount=Decimal(41500), paid_on=dt.date(2026, 11, 5),
                                 method="bank", recorded_by=principal)  # fmt: skip
    _slip(nov_run, teacher, 42000)
    _slip(cancelled, teacher, 99999)
    _slip(nov_run, other, 77777)
    sign_in(client)
    assert "Payroll" in client.get("/staff-app/about/").content.decode()  # R91: "My salary" became "Payroll"
    page = client.get("/staff-app/about/salary/").content.decode()
    assert "Nov" in page and "Oct" in page and page.index("Nov") < page.index("Oct")
    assert "42,000" in page and "41,500" in page and "Paid 5 Nov" in page
    assert "Pay on 16 Dec" in page  # R91: not paid yet → the pay day
    assert "99,999" not in page and "77,777" not in page  # a cancelled month, and someone else's salary


def test_my_salary_empty(app, client):  # noqa: F811
    sign_in(client)
    assert "No finalised month yet" in client.get("/staff-app/about/salary/").content.decode()

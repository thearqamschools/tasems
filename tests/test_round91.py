"""Round 91 (project lead, 22 Dec 2026): staff app Payroll. No new tab: Me → Payroll (the monthly salary line leaves
the Me screen); each finalised month with net salary, absent / leave and half days, paid or "Pay on 16 …"; tap a month
for its payslip with the cuts. Finalising a month sends each staff member a "salary final" notice; recording the
payment sends a "salary paid" notice; reopening a month puts its unseen notices away."""

import datetime as dt
from decimal import Decimal

import pytest
from django.utils import timezone

from apps.hr.models import StaffNotice
from apps.payroll import notices as PN
from apps.payroll import services as S
from apps.payroll.models import EmployeePay, PayAdjustment, PayrollRun, Payslip
from apps.staffapp import services as SA

from .test_exam_documents import exam_setup  # noqa: F401 (fixture)
from .test_round25 import app, sign_in  # noqa: F401 (fixtures)

pytestmark = pytest.mark.django_db
NOV = dt.date(2026, 11, 1)


def test_pay_day_is_the_16th_of_the_next_month():
    assert PN.pay_day(NOV) == dt.date(2026, 12, 16)
    assert PN.pay_day(dt.date(2026, 12, 1)) == dt.date(2027, 1, 16)


@pytest.fixture
def paid_staff(app, monkeypatch):  # noqa: F811
    monkeypatch.setattr(timezone, "localdate", lambda *a, **k: dt.date(2026, 12, 2))  # November is over
    teacher, branch = app["teacher"], app["branch"]
    EmployeePay.objects.create(branch=branch, employee=teacher, monthly_salary=Decimal(30000), method="bank")
    PayAdjustment.objects.create(branch=branch, employee=teacher, month=NOV, eobi=Decimal(370),
                                 entered_by=app["principal"])  # fmt: skip
    return app


def _finalise(setup):
    return S.finalise(setup["branch"], NOV, setup["principal"])


def test_finalise_sends_salary_final_notice_with_details(paid_staff, client):
    run = _finalise(paid_staff)
    slip = run.payslips.get(employee=paid_staff["teacher"])
    n = StaffNotice.objects.get(employee=paid_staff["teacher"], kind="salary_final")
    assert n.title == f"November 2026 salary final: Rs {slip.net_pay:,.0f}"
    assert "EOBI Rs 370" in n.body and "Payment on 16 Dec 2026" in n.body and "Full month, no absence" in n.body
    assert n.title_ur and n.body_ur and n.date == dt.date(2026, 12, 16)
    assert n.link == f"/staff-app/about/salary/{slip.id}/"
    # The phone's 15-minute check gets it once; Today shows it with Details until it is seen.
    assert [x["title"] for x in SA.take_new_notices(paid_staff["teacher"])] == [n.title]
    assert SA.take_new_notices(paid_staff["teacher"]) == []
    sign_in(client)
    today = client.get("/staff-app/").content.decode()
    assert "salary final" in today and n.link in today
    # Opening the month counts as seen.
    page = client.get(n.link).content.decode()
    assert "November 2026" in page and "EOBI" in page and "370" in page and "To be paid on 16 Dec 2026" in page
    n.refresh_from_db()
    assert n.seen_at is not None


def test_payment_sends_salary_paid_notice(paid_staff, client):
    run = _finalise(paid_staff)
    slip = run.payslips.get(employee=paid_staff["teacher"])
    S.pay(slip, dt.date(2026, 12, 16), "bank", "TX1", paid_staff["principal"])
    n = StaffNotice.objects.get(kind="salary_paid")
    assert n.title.startswith("November 2026 salary paid") and "Bank transfer" in n.body and "16 Dec 2026" in n.body
    assert n.link == PN.payslip_link(slip)
    sign_in(client)
    page = client.get("/staff-app/about/salary/").content.decode()
    assert "Paid 16 Dec" in page
    detail = client.get(n.link).content.decode()
    assert "Paid on 16 Dec 2026" in detail and "Bank transfer" in detail and "TX1" in detail


def test_reopening_a_month_puts_its_final_notices_away(paid_staff):
    run = _finalise(paid_staff)
    S.cancel(run, paid_staff["principal"], "Attendance corrected")
    assert not SA.open_notices(paid_staff["teacher"], dt.date(2026, 12, 2))
    assert SA.take_new_notices(paid_staff["teacher"]) == []
    _finalise(paid_staff)  # finalised again: a fresh notice
    assert len(SA.open_notices(paid_staff["teacher"], dt.date(2026, 12, 2))) == 1


def test_me_has_payroll_button_not_the_salary_line(paid_staff, client):
    sign_in(client)
    me = client.get("/staff-app/about/").content.decode()
    assert "/staff-app/about/salary/" in me and "Monthly salary" not in me and "30,000" not in me
    assert "Monthly salary" in client.get("/staff-app/about/salary/").content.decode()  # shown on Payroll instead


def test_someone_elses_or_a_cancelled_payslip_is_not_shown(paid_staff, client):
    from apps.hr.models import Employee

    other = Employee.objects.create(
        branch=paid_staff["branch"], code="T9", full_name="Other", gender="female", designation="Teacher",
        staff_type="teaching", joined_on=dt.date(2026, 4, 1),
    )  # fmt: skip
    run = PayrollRun.objects.create(branch=paid_staff["branch"], month=NOV, finalised_by=paid_staff["principal"])
    theirs = Payslip.objects.create(branch=run.branch, run=run, employee=other, monthly_salary=1, days_in_month=30,
                                    days_employed=30, deduction=0, net_pay=1)  # fmt: skip
    gone = PayrollRun.objects.create(branch=run.branch, month=dt.date(2026, 9, 1), finalised_by=paid_staff["principal"],
                                     status=PayrollRun.Status.CANCELLED)  # fmt: skip
    mine_cancelled = Payslip.objects.create(branch=run.branch, run=gone, employee=paid_staff["teacher"],
                                            monthly_salary=1, days_in_month=30, days_employed=30, deduction=0,
                                            net_pay=1)  # fmt: skip
    sign_in(client)
    assert client.get(PN.payslip_link(theirs)).status_code == 404
    assert client.get(PN.payslip_link(mine_cancelled)).status_code == 404

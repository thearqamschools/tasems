"""Round 98 (lead, 23 Dec 2026): the annual increment, asked when January's vouchers are generated.
Everyone's monthly fee goes up by the same amount except a fee of 0; siblings and agreed fees too; months already
paid stay as they are; December arrears keep the old fee; it can be undone until a January fee is paid."""

import datetime as dt
from decimal import Decimal

import pytest
from django.utils import timezone

from apps.academics.models import ClassLevel, Section
from apps.accounts.models import Scope
from apps.fees import increment as INC
from apps.fees import services as S
from apps.fees.models import AnnualIncrement, Charge, Concession, FeeHead, FeeRate, Voucher
from apps.people.models import Enrolment, Student

pytestmark = pytest.mark.django_db
D = Decimal
DEC, JAN, FEB = dt.date(2026, 12, 1), dt.date(2027, 1, 1), dt.date(2027, 2, 1)
TODAY = {"date": dt.date(2026, 12, 2)}


@pytest.fixture(autouse=True)
def fixed_today(monkeypatch):
    monkeypatch.setattr(timezone, "localdate", lambda *args, **kwargs: TODAY["date"])
    yield
    TODAY["date"] = dt.date(2026, 12, 2)


@pytest.fixture
def fee(org, make_user):
    branch, session = org["samanabad"], org["session"]
    section = Section.objects.create(
        branch=branch, session=session, class_level=ClassLevel.objects.get(code="class-4"), name="Rose"
    )
    kids = []
    # 0 and 1 are brother and sister (1 pays the sibling fee); 2, 3 and 4 are on their own.
    for n, cnic in enumerate(["3310011111111", "3310011111111", "3310022222222", "3310033333333", "3310044444444"]):
        s = Student.objects.create(
            branch=branch,
            admission_no=str(4200 + n),
            first_name=f"Child{n}",
            father_name=f"Father{n}",
            father_cnic=cnic,
            gender="male",
            admission_date=dt.date(2025, 4, 1) + dt.timedelta(days=n),
        )
        Enrolment.objects.create(branch=branch, student=s, session=session, section=section)
        kids.append(s)
    user = make_user("accountant", Scope.BRANCH, branch)
    return {"branch": branch, "session": session, "kids": kids, "user": user, "section": section}


def generate(fee, month):
    return S.generate_vouchers(
        fee["branch"], fee["session"], month, month, S.default_due_date(fee["branch"], month), fee["user"]
    )


def monthly(student, month):
    return Charge.objects.get(student=student, month=month, head__code="tuition", is_cancelled=False)


def voucher_of(student):
    return Voucher.objects.filter(student=student).exclude(status="cancelled").order_by("-pk").first()


def fines(student):
    return sum((c.amount for c in Charge.objects.filter(student=student, source="fine", is_cancelled=False)), D(0))


def concession(fee, student, kind, value):
    return Concession.objects.create(
        branch=fee["branch"],
        student=student,
        head=FeeHead.objects.get(code="tuition"),
        kind=kind,
        value=value,
        starts_on=dt.date(2026, 4, 1),
        reason="Test",
        status=Concession.Status.APPROVED,
        requested_by=fee["user"],
        decided_by=fee["user"],
        decided_at=timezone.now(),
    )


FORM = {"first_month": "2027-01", "last_month": "2027-01", "due_on": "2027-01-10"}


# --- Asked on Generate vouchers -------------------------------------------------------------------------------


def test_january_asks_for_the_increment_first_and_saves_nothing(fee, login_as):
    client = login_as(fee["user"])
    page = client.post("/fees/generate/", {**FORM, "confirm": "1"}).content.decode()
    assert "Annual increment 2027" in page and 'name="inc_amount"' in page and "January is among these months" in page
    assert not Voucher.objects.exists() and not AnnualIncrement.objects.exists()
    # Other months are not asked (no January made yet).
    page = client.post("/fees/generate/", {**FORM, "first_month": "2027-02", "last_month": "2027-02"}).content
    assert b"Annual increment" not in page


def test_preview_then_apply_makes_january_with_the_new_fee(fee, login_as):
    TODAY["date"] = dt.date(2026, 12, 2)
    generate(fee, DEC)
    client = login_as(fee["user"])
    page = client.post("/fees/generate/", {**FORM, "inc_on": "1", "inc_amount": "200"}).content.decode()
    assert (
        "Monthly total from January" in page
        and "Apply Rs 200 increment and make 5 vouchers" in page
        and "4,500" in page
        and "4,200" in page
    )  # fee and sibling fee
    assert not Voucher.objects.filter(first_month=JAN).exists()  # still only a preview
    TODAY["date"] = dt.date(2027, 1, 2)
    done = client.post(
        "/fees/generate/",
        {**FORM, "inc_on": "1", "inc_amount": "200", "inc_seen": "200", "confirm": "1"},
    )
    assert done.status_code == 302
    kids = fee["kids"]
    assert monthly(kids[2], JAN).amount == D(4500)
    assert monthly(kids[1], JAN).amount == D(4200)  # the sibling fee goes up too
    assert monthly(kids[2], DEC).amount == D(4300)  # December keeps the old fee
    assert voucher_of(kids[2]).payable == D(8800) + fines(kids[2])  # December's late fine stays as it was
    assert INC.decided(fee["branch"], 2027).amount == D(200)
    # Not asked again, also when January is generated again.
    page = client.post("/fees/generate/", FORM).content.decode()
    assert 'name="inc_amount"' not in page and "Rs 200 more on the monthly fee" in page and "Already have one" in page


def test_amount_must_be_whole_rupees(fee, login_as):
    client = login_as(fee["user"])
    for bad in ["", "abc", "-5", "0", "150.5"]:
        page = client.post("/fees/generate/", {**FORM, "inc_on": "1", "inc_amount": bad}).content.decode()
        assert "whole rupees" in page
    assert not AnnualIncrement.objects.exists()


def test_no_increment_is_recorded_and_not_asked_again(fee, login_as):
    client = login_as(fee["user"])
    client.post("/fees/generate/", {**FORM, "inc_none": "1", "confirm": "1"})
    assert INC.decided(fee["branch"], 2027).amount == 0
    assert monthly(fee["kids"][2], JAN).amount == D(4300)
    assert FeeRate.objects.filter(effective_from=JAN).count() == 0


def test_apply_needs_the_amount_that_was_previewed(fee, login_as):
    client = login_as(fee["user"])
    page = client.post(
        "/fees/generate/",
        {**FORM, "inc_on": "1", "inc_amount": "300", "inc_seen": "200", "confirm": "1"},
    ).content.decode()
    assert "Monthly total from January" in page  # shown again for 300, nothing saved
    assert not AnnualIncrement.objects.exists() and not Voucher.objects.exists()


# --- Who gets it ----------------------------------------------------------------------------------------------


def test_free_discount_agreed_and_sibling_students(fee):
    k = fee["kids"]
    concession(fee, k[0], Concession.Kind.PERCENT, 100)  # free
    concession(fee, k[3], Concession.Kind.AMOUNT, 500)  # Rs 500 off
    S.set_agreed_fee(k[4], D(3000), fee["user"], fee["session"])  # agreed fee
    generate(fee, DEC)
    INC.apply(fee["branch"], 2027, 200, fee["user"])
    TODAY["date"] = dt.date(2027, 1, 2)
    generate(fee, JAN)
    assert S.balance(k[0]) == 0  # free stays free
    assert monthly(k[1], JAN).amount == D(4200)  # sibling 4000 + 200
    assert monthly(k[3], JAN).amount == D(4000)  # 4500 − 500
    assert monthly(k[4], JAN).amount == D(3200)  # agreed 3000 + 200
    assert monthly(k[4], DEC).amount == D(3000)


def test_agreed_fee_of_zero_stays_zero(fee):
    kid = fee["kids"][2]
    S.set_agreed_fee(kid, D(0), fee["user"], fee["session"])
    INC.apply(fee["branch"], 2027, 200, fee["user"])
    TODAY["date"] = dt.date(2027, 1, 2)
    generate(fee, JAN)
    assert S.balance(kid) == 0


def test_new_admission_pays_the_new_fee(fee):
    INC.apply(fee["branch"], 2027, 200, fee["user"])
    TODAY["date"] = dt.date(2027, 1, 5)
    s = Student.objects.create(
        branch=fee["branch"],
        admission_no="4299",
        first_name="New",
        father_name="Newfather",
        father_cnic="3310099999999",
        gender="male",
        admission_date=dt.date(2027, 1, 5),
    )
    Enrolment.objects.create(branch=fee["branch"], student=s, session=fee["session"], section=fee["section"])
    S.issue_voucher(s, fee["session"], JAN, JAN, dt.date(2027, 1, 10), fee["user"])
    assert monthly(s, JAN).amount == D(4500)


# --- January already billed -----------------------------------------------------------------------------------


def test_unpaid_january_is_priced_again_paid_january_stays(fee):
    k = fee["kids"]
    generate(fee, DEC)
    TODAY["date"] = dt.date(2026, 12, 20)
    generate(fee, JAN)  # made before the increment (e.g. while testing)
    paid_v = voucher_of(k[2])
    S.record_payment(k[2], paid_v.payable, dt.date(2026, 12, 20), "cash", fee["user"], voucher=paid_v)
    preview = INC.preview(fee["branch"], fee["session"], 2027, D(200))
    assert preview["vouchers_existing"] == 5 and preview["vouchers_remade"] == 4
    INC.apply(fee["branch"], 2027, 200, fee["user"])
    assert monthly(k[3], JAN).amount == D(4500)
    v = voucher_of(k[3])
    assert v.current == D(4500) + fines(k[3]) and v.payable == D(8800) + fines(k[3])  # Dec 4,300 + Jan 4,500
    assert monthly(k[2], JAN).amount == D(4300)  # paid in advance: no difference taken
    assert S.balance(k[2]) == 0 and voucher_of(k[2]).status == Voucher.Status.PAID
    TODAY["date"] = dt.date(2027, 2, 1)
    generate(fee, FEB)
    assert monthly(k[2], FEB).amount == D(4500)  # the increment starts from February


# --- Undo -----------------------------------------------------------------------------------------------------


def test_undo_puts_everything_back(fee, login_as):
    k = fee["kids"]
    S.set_agreed_fee(k[4], D(3000), fee["user"], fee["session"])
    generate(fee, DEC)
    INC.apply(fee["branch"], 2027, 200, fee["user"])
    TODAY["date"] = dt.date(2027, 1, 2)
    generate(fee, JAN)
    assert voucher_of(k[2]).payable == D(8800) + fines(k[2])
    client = login_as(fee["user"])
    page = client.get("/fees/generate/").content.decode()  # opens on February 2027
    assert "Annual increment 2027" in page and "Undo" in page
    inc = INC.decided(fee["branch"], 2027)
    client.post(f"/fees/annual-increment/{inc.id}/undo/")
    assert INC.decided(fee["branch"], 2027) is None
    assert not FeeRate.objects.filter(effective_from=JAN).exists()
    assert monthly(k[2], JAN).amount == D(4300) and voucher_of(k[2]).payable == D(8600) + fines(k[2])
    assert monthly(k[1], JAN).amount == D(4000)
    assert monthly(k[4], JAN).amount == D(3000)
    # Asked again for January, and can be applied again.
    page = client.post("/fees/generate/", FORM).content.decode()
    assert 'name="inc_amount"' in page
    INC.apply(fee["branch"], 2027, 300, fee["user"])
    assert monthly(k[2], JAN).amount == D(4600) and monthly(k[4], JAN).amount == D(3300)


def test_no_undo_once_a_january_fee_is_paid(fee, login_as):
    kid = fee["kids"][2]
    INC.apply(fee["branch"], 2027, 200, fee["user"])
    TODAY["date"] = dt.date(2027, 1, 2)
    generate(fee, JAN)
    v = voucher_of(kid)
    S.record_payment(kid, D(1000), dt.date(2027, 1, 3), "cash", fee["user"], voucher=v)
    inc = INC.decided(fee["branch"], 2027)
    assert not INC.can_undo(inc)
    client = login_as(fee["user"])
    assert "Undo</button>" not in client.get("/fees/generate/").content.decode()
    client.post(f"/fees/annual-increment/{inc.id}/undo/")
    assert INC.decided(fee["branch"], 2027) is not None


def test_only_once_a_year(fee):
    INC.apply(fee["branch"], 2027, 200, fee["user"])
    with pytest.raises(ValueError):
        INC.apply(fee["branch"], 2027, 200, fee["user"])
    assert FeeRate.objects.filter(effective_from=JAN).count() == 1


# --- WhatsApp text on phones (lead, 23 Dec 2026) ----------------------------------------------------------------


def test_whatsapp_text_names_every_month_and_the_amount_payable_now(fee):
    from apps.fees.views_r96 import whatsapp_text_now

    kid = fee["kids"][2]
    TODAY["date"] = dt.date(2026, 11, 2)
    generate(fee, dt.date(2026, 11, 1))
    TODAY["date"] = dt.date(2026, 12, 2)
    generate(fee, DEC)
    v = voucher_of(kid)
    before = whatsapp_text_now(v)
    assert "Nov, Dec 2026" in before and f"by {v.due_on:%d %b %Y}" in before
    TODAY["date"] = v.due_on + dt.timedelta(days=1)
    now, fine = S.amount_due_now(v)
    after = whatsapp_text_now(v)
    assert "Nov, Dec 2026" in after and "payable now Rs" in after and "by " not in after
    assert f"{now:,.0f}" in after and fine > 0


# --- Vouchers list: each student's latest voucher, no months (lead, 23 Dec 2026) ----------------------------------


def test_vouchers_list_shows_each_students_latest_voucher(fee, login_as):
    k = fee["kids"]
    generate(fee, dt.date(2026, 11, 1))
    TODAY["date"] = dt.date(2026, 12, 2)
    # December only for three students: the other two still show with their November voucher.
    for kid in k[:3]:
        S.issue_voucher(kid, fee["session"], DEC, DEC, dt.date(2026, 12, 10), fee["user"])
    client = login_as(fee["user"])
    page = client.get("/fees/vouchers/").content.decode()
    assert 'name="month"' not in page and 'type="month"' not in page
    numbers = [v.number for v in Voucher.objects.exclude(status="cancelled")]
    shown = [n for n in numbers if str(n) in page]
    assert len(shown) == 5  # one row per student
    assert str(voucher_of(k[0]).number) in page and str(voucher_of(k[4]).number) in page
    assert "Nov, Dec 2026" in page  # the latest voucher names every month still owed
    assert "<b>5</b> vouchers" in page
    # Filters, Excel and the JazzCash list follow the same list.
    assert "No vouchers match these filters." in client.get("/fees/vouchers/?status=paid").content.decode()
    xlsx = client.get("/fees/vouchers/?format=xlsx")
    assert xlsx.status_code == 200
    assert client.get("/fees/jazzcash/vouchers.xlsx").status_code == 200
    # A month in the address still lists that month.
    nov = client.get("/fees/vouchers/?month=2026-11").content.decode()
    assert all(str(v.number) in nov for v in Voucher.objects.filter(first_month=dt.date(2026, 11, 1)))


def test_january_made_before_the_increment_can_be_decided_on_generate(fee, login_as):
    """R100: the live system has January 2027 made (v77/v78) without the increment; Generate vouchers opens on
    February with the Annual increment tick, which raises the unpaid January fees too."""
    generate(fee, DEC)
    TODAY["date"] = dt.date(2026, 12, 20)
    generate(fee, JAN)  # as in the live system: January made with v77, no increment asked
    client = login_as(fee["user"])
    assert "annual increment for 2027 is not decided yet" in client.get("/fees/vouchers/").content.decode()
    assert client.get("/fees/annual-increment/").status_code == 302  # the old page now sits on Generate vouchers
    page = client.get("/fees/generate/").content.decode()
    assert 'value="2027-02"' in page and 'name="inc_on"' in page and "January 2027 vouchers are already made" in page
    feb = {
        "first_month": "2027-02",
        "last_month": "2027-02",
        "due_on": "2027-02-10",
        "inc_on": "1",
        "inc_amount": "200",
    }
    page = client.post("/fees/generate/", feb).content.decode()
    assert "5 students already have a January voucher" in page and not AnnualIncrement.objects.exists()
    client.post("/fees/generate/", {**feb, "inc_seen": "200", "inc_only": "1"})
    assert INC.decided(fee["branch"], 2027).amount == D(200)
    assert monthly(fee["kids"][2], JAN).amount == D(4500)
    assert not Voucher.objects.filter(first_month=FEB).exists()  # the increment alone: no February vouchers
    assert "not decided yet" not in client.get("/fees/vouchers/").content.decode()
    page = client.post("/fees/generate/", FORM).content.decode()
    assert 'name="inc_amount"' not in page and "Rs 200 more on the monthly fee" in page

# ruff: noqa: F811
"""Round 99 + 100 (lead, 23 Dec 2026): Receive is one screen with the voucher's table — × on a month's fine, fees
changed or added, the months to take, one Save payment for all of it (one transaction); search by mobile; the family
in the same table. Generate vouchers opens on the next month, has an amount beside each extra fee, short names, and
the annual increment as a tick."""

import datetime as dt
from decimal import Decimal

import pytest

from apps.accounts.models import Scope
from apps.fees import family
from apps.fees import increment as INC
from apps.fees import services as S
from apps.fees.models import Charge, FamilyVoucher, FeeHead, Payment, Voucher
from apps.people.models import Guardian, StudentGuardian

from .test_round96 import OCT, SEP, TODAY, fee, fixed_today, generate, two_months_unpaid, voucher_of  # noqa: F401

pytestmark = pytest.mark.django_db
D = Decimal


def fine_key_of(kid):
    added, pending = S.fines_due(kid)
    return S.fine_key(added[0][0] if added else pending[0])


def pay_post(voucher, **extra):
    return {"voucher": voucher.id, "amount": "0", "paid_on": "2026-10-05", "pay_with": "cash", **extra}


def test_receive_shows_the_voucher_table(fee, login_as):
    kid, oct_ = two_months_unpaid(fee)
    page = login_as(fee["user"]).get(f"/fees/?q={oct_.number}").content.decode()
    assert "data-fee-table" in page and page.count("data-row ") == 2
    assert "data-remove-fine" in page and "/month/2026-09/edit/" in page and 'name="months"' in page  # R103 Edit


def test_one_save_takes_the_fine_off_adds_a_fee_and_records_the_payment(fee, login_as):
    kid, oct_ = two_months_unpaid(fee)
    svw = FeeHead.objects.get(code="summer_work")
    client = login_as(fee["user"])
    post = pay_post(
        oct_,
        months=["2026-09", "2026-10"],
        remove_fine=[fine_key_of(kid)],
        add_head=svw.id,
        add_amount="500",
        shown_total="9100",  # 4,300 + 4,300 + 500, the fine taken off
    )
    done = client.post("/fees/", post)
    assert done.status_code == 302
    assert Payment.objects.get(student=kid).amount == D(9100)
    assert Charge.objects.get(student=kid, head=svw).amount == D(500)
    assert not Charge.objects.filter(student=kid, source="fine", is_cancelled=False).exists()
    assert S.balance(kid) == 0


def test_nothing_is_saved_when_the_amount_changed(fee, login_as):
    kid, oct_ = two_months_unpaid(fee)
    client = login_as(fee["user"])
    post = pay_post(oct_, months=["2026-09", "2026-10"], remove_fine=[fine_key_of(kid)], shown_total="9999")
    page = client.post("/fees/", post).content.decode()
    assert "The amount changed while this page was open" in page
    assert not Payment.objects.filter(student=kid).exists()
    assert Charge.objects.filter(student=kid, source="fine", is_cancelled=False).exists()  # the removal was undone


def test_part_of_the_months_after_a_fine_is_taken_off(fee, login_as):
    kid, oct_ = two_months_unpaid(fee)
    client = login_as(fee["user"])
    post = pay_post(oct_, months=["2026-09"], remove_fine=[fine_key_of(kid)], shown_total="4300")
    assert client.post("/fees/", post).status_code == 302
    assert Payment.objects.get(student=kid).amount == D(4300)
    assert S.unpaid_months(kid) == [OCT]


def test_without_the_right_no_fine_comes_off(fee, login_as, make_user):
    kid, oct_ = two_months_unpaid(fee)
    clerk = make_user("admissions_officer", Scope.BRANCH, fee["branch"])
    from apps.accounts.models import Role

    perm = Role.objects.get(code="accountant").permissions.get(codename="add_payment")
    Role.objects.get(code="admissions_officer").permissions.add(perm)
    client = login_as(clerk)
    page = client.get(f"/fees/?q={oct_.number}").content.decode()
    assert "data-remove-fine" not in page and "Only the Principal or the Accountant" in page
    post = pay_post(oct_, months=["2026-09"], remove_fine=[fine_key_of(kid)])
    assert client.post("/fees/", post).status_code == 403
    assert not Payment.objects.filter(student=kid).exists()


def test_find_by_mobile_opens_the_voucher_table(fee, login_as):
    kid, oct_ = two_months_unpaid(fee)
    g = Guardian.objects.create(branch=fee["branch"], full_name="Single Father", phone="0300-1234567")
    StudentGuardian.objects.create(student=kid, guardian=g, relationship="father", is_primary_contact=True)
    client = login_as(fee["user"])
    for typed in ["03001234567", "0300-1234567", "+92 300 1234567"]:
        done = client.get("/fees/", {"q": typed})
        assert done.status_code == 302 and done.url.endswith(f"?q={oct_.number}"), typed


def test_family_receive_with_a_fine_taken_off(fee, login_as):
    TODAY["date"] = dt.date(2026, 9, 1)
    family.remake_for(generate(fee, SEP)["created"][0], fee["user"])
    TODAY["date"] = dt.date(2026, 9, 20)  # September is late: Rs 200 fine for each child
    k0, k1 = fee["kids"][0], fee["kids"][1]
    fv = FamilyVoucher.objects.filter(father_cnic=k0.father_cnic).exclude(status="replaced").first()
    client = login_as(fee["user"])
    page = client.get(f"/fees/family/{fv.id}/receive/").content.decode()
    assert page.count("data-fee-table") == 2 and "data-family-total" in page
    key = fine_key_of(k0)
    before = {r["student"].id: r["due"] for r in family.due_now(fv)[0]}
    done = client.post(f"/fees/family/{fv.id}/receive/", {"paid_on": "2026-09-20", "how": "cash", "pay_with": "cash", "remove_fine": [key]})
    assert done.status_code == 302
    assert S.balance(k0) == 0 and S.balance(k1) == 0
    paid = {p.student_id: p.amount for p in Payment.objects.filter(family_voucher=fv)}
    assert paid[k0.id] == before[k0.id] - 200 and paid[k1.id] == before[k1.id]  # only that child's fine came off


# --- Generate vouchers (R100) -----------------------------------------------------------------------------------


def test_generate_opens_on_the_next_month_not_made(fee, login_as):
    client = login_as(fee["user"])
    assert 'value="2026-10"' in client.get("/fees/generate/").content.decode()  # nothing made yet: this month
    generate(fee, OCT)
    assert 'value="2026-11"' in client.get("/fees/generate/").content.decode()


def test_typed_amount_goes_on_every_voucher(fee, login_as):
    ac = FeeHead.objects.get(code="ac")
    client = login_as(fee["user"])
    form = {"first_month": "2026-10", "due_on": "2026-10-10", "heads": [ac.id], f"amt_{ac.id}": ""}
    page = client.post("/fees/generate/", form).content.decode()
    assert "Write the amount for AC" in page  # not in Setup and nothing typed
    page = client.post("/fees/generate/", {**form, f"amt_{ac.id}": "300"}).content.decode()
    assert "900" in page and "Make 3 vouchers" in page  # 300 × 3 vouchers, shown before saving
    client.post("/fees/generate/", {**form, f"amt_{ac.id}": "300", "confirm": "1"})
    assert [c.amount for c in Charge.objects.filter(head=ac)] == [D(300)] * 3


def test_short_names_on_the_voucher(seeded):
    assert dict(FeeHead.objects.values_list("code", "short_name"))["summer_work"] == "SVW"
    short = dict(FeeHead.objects.values_list("code", "short_name"))
    assert short["ac"] == "AC" and short["general"] == "GE" and short["others"] == "Other"


def test_increment_tick_on_generate(fee, login_as):
    TODAY["date"] = dt.date(2026, 12, 20)
    client = login_as(fee["user"])
    jan = {"first_month": "2027-01", "due_on": "2027-01-10", "inc_on": "1", "inc_amount": "200"}
    page = client.post("/fees/generate/", jan).content.decode()
    assert "Students whose fee goes up" in page and not Voucher.objects.exists()
    client.post("/fees/generate/", {**jan, "inc_seen": "200", "confirm": "1"})
    assert INC.decided(fee["branch"], 2027).amount == D(200)
    assert Charge.objects.filter(month=dt.date(2027, 1, 1), head__code="tuition").first().amount > D(4000)
    page = client.get("/fees/generate/").content.decode()  # February: shown as done, with Undo
    assert "Rs 200 more on the monthly fee" in page and "Undo" in page and 'name="inc_on"' not in page

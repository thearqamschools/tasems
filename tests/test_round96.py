"""Round 95 + 96 (lead, 23 Dec 2026): filtered counts; the simpler fee flow — Receive page, Edit from the lists with
the monthly fee locked, Remove fine (Principal / Accountant only, with a reason), Fee record, voucher as a JPG for
WhatsApp, new list columns, one-page voucher prints with "Computer code"."""

import datetime as dt
from decimal import Decimal

import pytest
from django.utils import timezone

from apps.academics.models import ClassLevel, Section
from apps.accounts.models import Role, Scope
from apps.core.templatetags.tasems_tags import voucher_address
from apps.fees import services as S
from apps.fees import views as fee_views
from apps.fees.models import BranchFeeSettings, Charge, FamilyVoucher, Payment, Voucher
from apps.people.models import Enrolment, Student

pytestmark = pytest.mark.django_db
D = Decimal
SEP, OCT = dt.date(2026, 9, 1), dt.date(2026, 10, 1)
TODAY = {"date": dt.date(2026, 10, 14)}


@pytest.fixture(autouse=True)
def fixed_today(monkeypatch):
    monkeypatch.setattr(timezone, "localdate", lambda *args, **kwargs: TODAY["date"])
    yield
    TODAY["date"] = dt.date(2026, 10, 14)


@pytest.fixture
def fee(org, make_user):
    branch, session = org["samanabad"], org["session"]
    section = Section.objects.create(
        branch=branch, session=session, class_level=ClassLevel.objects.get(code="class-4"), name="Rose"
    )
    kids = []
    for n, cnic in enumerate(["3310011111111", "3310011111111", "3310022222222"]):
        s = Student.objects.create(
            branch=branch,
            admission_no=str(4100 + n),
            first_name=f"Pupil{n}",
            father_name="Shared Father" if n < 2 else "Single Father",
            father_cnic=cnic,
            gender="male",
            admission_date=dt.date(2025 + n % 2, 4, 1),
        )
        Enrolment.objects.create(branch=branch, student=s, session=session, section=section)
        kids.append(s)
    accountant = make_user("accountant", Scope.BRANCH, branch)
    return {"branch": branch, "session": session, "kids": kids, "user": accountant, "section": section}


def generate(fee, month=OCT):
    return S.generate_vouchers(
        fee["branch"], fee["session"], month, month, S.default_due_date(fee["branch"], month), fee["user"]
    )


def voucher_of(student):
    return Voucher.objects.filter(student=student).exclude(status="cancelled").order_by("-pk").first()


# --- R95 ---------------------------------------------------------------------------------------------------


def test_r95_student_count_is_inside_the_live_results(fee, login_as):
    client = login_as(fee["user"])
    page = client.get("/students/?q=Pupil1").content.decode()
    results = page[page.index('id="live-results"') :]
    assert "1 student found" in results
    whole = client.get("/students/").content.decode()
    assert "3 students found" in whole[whole.index('id="live-results"') :]


# --- Fines ---------------------------------------------------------------------------------------------------


def test_only_principal_and_accountant_may_remove_a_fine(seeded):
    can = {r.code for r in Role.objects.all() if r.permissions.filter(codename="remove_fine").exists()}
    assert {"principal", "accountant"} <= can
    assert "admissions_officer" not in can and "teacher" not in can


def test_remove_a_pending_fine_with_a_reason(fee, login_as, make_user):
    kid = fee["kids"][2]
    TODAY["date"] = dt.date(2026, 9, 1)
    generate(fee, SEP)
    sep = voucher_of(kid)
    TODAY["date"] = dt.date(2026, 9, 20)  # after the due date: Rs 200 fine comes with the payment
    assert S.amount_due_now(sep) == (D(4500), D(200))

    officer = login_as(make_user("admissions_officer", Scope.BRANCH, fee["branch"]))
    assert officer.post(f"/fees/voucher/{sep.id}/remove-fine/", {"reason": "x"}).status_code == 403

    client = login_as(fee["user"])
    client.post(f"/fees/voucher/{sep.id}/remove-fine/")  # no reason asked (lead, 23 Dec 2026)
    assert S.amount_due_now(sep) == (D(4300), D(0))
    S.record_payment(kid, D(4300), TODAY["date"], "counter", fee["user"], voucher=sep)
    sep.refresh_from_db()
    assert sep.status == Voucher.Status.PAID and S.balance(kid) == 0
    assert not Charge.objects.filter(student=kid, head__code="fine", is_cancelled=False).exists()


def test_remove_a_fine_already_on_the_next_voucher(fee):
    kid = fee["kids"][2]
    TODAY["date"] = dt.date(2026, 9, 1)
    generate(fee, SEP)
    TODAY["date"] = dt.date(2026, 10, 1)
    generate(fee, OCT)  # September unpaid: its fine is now a charge on October's voucher
    oct_ = voucher_of(kid)
    assert oct_.payable == D(8800)
    removed = S.remove_fines(kid, fee["user"], "Waived by the principal")
    assert removed == D(200) and S.balance(kid) == D(8600)


# --- Pages ---------------------------------------------------------------------------------------------------


def test_receive_page_finds_and_pays_a_voucher(fee, login_as):
    generate(fee)
    v = voucher_of(fee["kids"][2])
    client = login_as(fee["user"])
    page = client.get(f"/fees/?q={v.number}").content.decode()
    assert "Pupil2" in page and "Save payment" in page and "4,300" in page
    done = client.post("/fees/", {"voucher": v.id, "amount": "4300", "paid_on": "2026-10-14", "pay_with": "cash",
                                  "thermal": "1"})  # fmt: skip
    payment = Payment.objects.get(voucher=v)
    assert done.status_code == 302 and done.url == f"/fees/?slip={payment.id}"
    assert payment.method == "counter" and payment.amount == D(4300)
    slip = client.get(f"/fees/receipt/{payment.id}/slip/").content.decode()
    assert "80mm" in slip and "Computer code" in slip and "window.print" in slip
    assert client.get("/fees/barcode/").url == "/fees/"  # the old Barcode page opens Receive


def test_edit_keeps_the_monthly_fee_locked_and_remakes_the_family_voucher(fee, login_as):
    generate(fee)
    client = login_as(fee["user"])
    assert FamilyVoucher.objects.filter(status="open").count() == 0
    v = voucher_of(fee["kids"][0])
    page = client.get(f"/fees/voucher/{v.id}/edit/?popup=1").content.decode()
    assert "cannot be changed" in page and "/month/2026-10/edit/" in page  # R103: Edit per month, no "Add a fee" row
    from apps.fees.models import FeeHead

    other = FeeHead.objects.filter(code="others").first() or S.editable_heads().first()
    done = client.post(
        f"/fees/voucher/{v.id}/edit/?popup=1",
        {"popup": "1", "add_head": other.id, "add_amount": "300", "note": "Picnic"},
    )
    assert "window.top.location.reload" in done.content.decode()
    v.refresh_from_db()
    assert v.payable == D(4300 + 300) or v.payable == D(4000 + 300)
    tuition = v.charges.get(head__code="tuition", is_cancelled=False)
    assert tuition.amount in (D(4300), D(4000))  # the monthly fee is not on the form


def test_generate_makes_family_vouchers_by_itself(fee, login_as):
    client = login_as(fee["user"])
    client.post(
        "/fees/generate/", {"first_month": "2026-10", "last_month": "2026-10", "due_on": "2026-10-14", "confirm": "1"}
    )
    fv = FamilyVoucher.objects.get(status="open")
    assert fv.items.count() == 2
    page = client.get("/fees/family/?month=2026-10").content.decode()
    assert "Computer code" in page and "Oct 2026" in page and "3310011111111" not in page
    pdf = client.get(f"/fees/family/{fv.id}/pdf/")
    assert pdf.content.startswith(b"%PDF")


def test_vouchers_list_columns_search_and_status(fee, login_as):
    generate(fee)
    client = login_as(fee["user"])
    page = client.get("/fees/vouchers/?month=2026-10").content.decode()
    for heading in ("Voucher ID", "Computer code", "Student name", "Father name", "Class", "Due date"):
        assert heading in page
    found = client.get("/fees/vouchers/?month=2026-10&q=Single").content.decode()
    assert "Pupil2" in found and "Pupil0" not in found
    v = voucher_of(fee["kids"][2])
    S.record_payment(fee["kids"][2], D(4300), TODAY["date"], "counter", fee["user"], voucher=v)
    open_only = client.get("/fees/vouchers/?month=2026-10&status=open").content.decode()
    assert "Pupil2" not in open_only and "Pupil0" in open_only


def test_record_and_picture(fee, login_as):
    generate(fee)
    client = login_as(fee["user"])
    kid = fee["kids"][0]
    assert client.get(f"/fees/student/{kid.id}/record/?popup=1").status_code == 302  # R106: a page of its own
    page = client.get(f"/fees/student/{kid.id}/record/").content.decode()
    assert "Months to pay" in page and "Oct 2026" in page and "Pupil1" in page  # the brother is shown
    jpg = client.get(f"/fees/voucher/{voucher_of(kid).id}/picture.jpg")
    assert jpg.status_code == 200 and jpg["Content-Type"] == "image/jpeg" and jpg.content[:2] == b"\xff\xd8"


def test_defaulters_columns(fee, login_as):
    TODAY["date"] = dt.date(2026, 9, 1)
    generate(fee, SEP)
    TODAY["date"] = dt.date(2026, 10, 14)
    generate(fee, OCT)
    page = login_as(fee["user"]).get("/fees/defaulters/").content.decode()
    for heading in ("Computer code", "Student name", "Father name", "Parent mobile", "Months unpaid"):
        assert heading in page
    assert "Sep, Oct 2026" in page


# --- Prints --------------------------------------------------------------------------------------------------


def test_voucher_print_one_page_and_computer_code(fee):
    generate(fee)
    v = voucher_of(fee["kids"][2])
    assert BranchFeeSettings.for_branch(fee["branch"]).print_back_side is False
    html = fee_views.render_to_string("fees/voucher_document.html", fee_views._voucher_context(fee["branch"], [v]))
    assert "Computer code:" in html and "Adm. No." not in html
    assert "Received by" not in html and "Fee Payment Options" not in html


def test_voucher_address_has_no_school_name_or_country():
    assert voucher_address("The Arqam Schools, Sanora Colony, Samanabad, Faisalabad, Pakistan") == (
        "Sanora Colony, Samanabad, Faisalabad"
    )
    assert voucher_address("Sanora Colony, Samanabad, Faisalabad") == "Sanora Colony, Samanabad, Faisalabad"


# --- Fix (lead, 23 Dec 2026): a removed fine must come off the voucher's Payable ---------------------------


def test_removed_fine_from_an_earlier_month_comes_off_the_payable(fee):
    kid = fee["kids"][2]
    TODAY["date"] = dt.date(2026, 9, 1)
    generate(fee, SEP)
    sep = voucher_of(kid)
    TODAY["date"] = dt.date(2026, 10, 1)
    generate(fee, OCT)  # September unpaid: its Rs 200 fine is billed on October's voucher
    oct_ = voucher_of(kid)
    assert (oct_.payable, oct_.payable_after_due) == (D(8800), D(9000))
    S.remove_fines(kid, fee["user"], "Waived")
    oct_.refresh_from_db()
    sep.refresh_from_db()
    assert (oct_.payable, oct_.payable_after_due) == (D(8600), D(8800))
    assert oct_.arrears + oct_.current == oct_.payable and S.balance(kid) == D(8600)
    assert sep.late_fine == 0  # September's voucher no longer shows the surcharge


def test_removed_pending_fine_takes_the_surcharge_off_the_voucher(fee):
    kid = fee["kids"][2]
    TODAY["date"] = dt.date(2026, 9, 1)
    generate(fee, SEP)
    sep = voucher_of(kid)
    TODAY["date"] = dt.date(2026, 9, 20)
    S.remove_fines(kid, fee["user"], "Waived")
    sep.refresh_from_db()
    assert (sep.payable, sep.late_fine, sep.payable_after_due) == (D(4300), D(0), D(4300))


def test_family_voucher_follows_a_removed_fine(fee, login_as):
    from apps.fees import family

    TODAY["date"] = dt.date(2026, 9, 1)
    generate(fee, SEP)
    TODAY["date"] = dt.date(2026, 10, 1)
    generate(fee, OCT)
    family.make(fee["branch"], OCT, fee["user"])
    before = FamilyVoucher.objects.get(status="open")
    kid = fee["kids"][0]
    login_as(fee["user"]).post(f"/fees/voucher/{voucher_of(kid).id}/remove-fine/", {"reason": "Waived"})
    after = FamilyVoucher.objects.get(status="open")
    assert after.payable == before.payable - D(200)


def test_voucher_header_leaves_out_the_plain_mobile(fee):
    b = fee["branch"]
    b.phone, b.phone_2, b.mobile_1, b.mobile_2 = "041-2660265", "041-2406479", "0339-2406479", "0300-1234567"
    b.mobile_1_whatsapp, b.mobile_2_whatsapp = True, False
    b.save()
    generate(fee)
    html = fee_views.render_to_string(
        "fees/voucher_document.html", fee_views._voucher_context(b, [voucher_of(fee["kids"][2])])
    )
    assert "041-2660265" in html and "0339-2406479" in html and "0300-1234567" not in html


# --- R96-22 (lead, 23 Dec 2026): Receive lists every unpaid month; take the oldest months first ---------------


def two_months_unpaid(fee):
    kid = fee["kids"][2]
    TODAY["date"] = dt.date(2026, 9, 1)
    generate(fee, SEP)
    TODAY["date"] = dt.date(2026, 10, 1)
    generate(fee, OCT)
    TODAY["date"] = dt.date(2026, 10, 5)  # before October's due date: only September's fine
    return kid, voucher_of(kid)


def test_receive_lists_each_unpaid_month(fee, login_as):
    kid, oct_ = two_months_unpaid(fee)
    page = login_as(fee["user"]).get(f"/fees/?q={oct_.number}").content.decode()
    assert "September 2026" in page and "October 2026" in page and 'name="months"' in page
    assert "4,500" in page and "4,300" in page  # September with its fine, October


def test_take_only_the_oldest_month(fee, login_as):
    kid, oct_ = two_months_unpaid(fee)
    client = login_as(fee["user"])
    post = {"voucher": oct_.id, "amount": "8800", "paid_on": "2026-10-05", "pay_with": "cash", "months": ["2026-09"]}
    done = client.post("/fees/", post)
    assert done.status_code == 302
    payment = Payment.objects.get(student=kid)
    assert payment.amount == D(4500)  # the amount is what the ticked month comes to, whatever was typed
    assert S.balance(kid) == D(4300) and S.unpaid_months(kid) == [OCT]
    oct_.refresh_from_db()
    assert oct_.status == Voucher.Status.OPEN


def test_a_later_month_cannot_skip_an_older_one(fee, login_as):
    kid, oct_ = two_months_unpaid(fee)
    client = login_as(fee["user"])
    post = {"voucher": oct_.id, "amount": "4300", "paid_on": "2026-10-05", "pay_with": "cash", "months": ["2026-10"]}
    page = client.post("/fees/", post).content.decode()
    assert "oldest month first" in page and not Payment.objects.filter(student=kid).exists()


# --- Lead, 23 Dec 2026 (after v77): family print CNIC; Edit pop-up stays open and shows every unpaid month ----------


def test_family_voucher_print_shows_the_fathers_cnic(fee):
    from apps.fees import family

    generate(fee)
    family.make(fee["branch"], OCT, fee["user"])
    fv = FamilyVoucher.objects.get(status="open")
    html = fee_views.family_pdf_html(fee["branch"], [fv])
    assert "CNIC:" in html and "33100-1111111-1" in html


def test_remove_fine_in_the_popup_stays_on_the_edit_page(fee, login_as):
    kid, oct_ = two_months_unpaid(fee)
    client = login_as(fee["user"])
    done = client.post(f"/fees/voucher/{oct_.id}/remove-fine/?popup=1").content.decode()
    assert f"/fees/voucher/{oct_.id}/edit/" in done and "tasems:changed" in done
    page = client.get(f"/fees/voucher/{oct_.id}/edit/?popup=1").content.decode()
    assert "September 2026" in page and "October 2026" in page  # every unpaid month, not only October
    assert page.count("data-row ") == 2  # R99: one row per month, like the voucher
    assert "removed" in page and "<s>200</s>" in page


def two_fines(fee):
    kid, oct_ = two_months_unpaid(fee)
    TODAY["date"] = oct_.due_on + dt.timedelta(days=1)  # September's fine is added, October's is due too
    added, pending = S.fines_due(kid)
    assert len(added) + len(pending) == 2
    return kid, oct_, added, pending


def test_edit_shows_each_month_with_its_own_fine(fee, login_as):
    kid, oct_, added, pending = two_fines(fee)
    page = login_as(fee["user"]).get(f"/fees/voucher/{oct_.id}/edit/?popup=1").content.decode()
    assert page.count("data-row ") == 2 and page.count("data-remove-fine") == 2
    assert "data-row-total>4,500<" in page and "data-grand-total>9,000<" in page  # each month with its fine


def test_remove_fine_takes_off_only_that_months_fine_and_only_on_save(fee, login_as):
    kid, oct_, added, pending = two_fines(fee)
    before = S.amount_due_now(oct_)[0]
    client = login_as(fee["user"])
    sep_key = S.fine_key(added[0][0]) if added else S.fine_key(pending[0])
    done = client.post(f"/fees/voucher/{oct_.id}/edit/?popup=1", {"popup": "1", "remove_fine": [sep_key], "note": ""})
    assert done.status_code == 200 and "tasems:changed" in done.content.decode()
    oct_.refresh_from_db()
    assert S.amount_due_now(oct_)[0] == before - D(200)  # one fine off, the other still owed
    added2, pending2 = S.fines_due(kid)
    assert len(added2) + len(pending2) == 1

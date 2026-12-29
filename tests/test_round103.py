# ruff: noqa: F811
"""Round 102 + 103 (lead, 28 Dec 2026): the Vouchers list (centred, No. of Month(s), Fee record), bank lines on the
voucher, fresh WhatsApp pictures, the fee receipt straight to the receipt printer; and the whole fee of one student on
the Fee record — ticks, advance months, Make voucher, Receive, Edit one month."""

import datetime as dt
from decimal import Decimal

import pytest
from django.template.loader import render_to_string

from apps.accounts.models import Scope
from apps.core import escpos
from apps.fees import services as S
from apps.fees import views as fee_views
from apps.fees.models import Charge, FeeHead, Payment, Voucher

from .test_round96 import OCT, SEP, TODAY, fee, fixed_today, generate, two_months_unpaid, voucher_of  # noqa: F401

pytestmark = pytest.mark.django_db
D = Decimal
NOV = dt.date(2026, 11, 1)


def test_record_has_ticks_voucher_ids_and_edit(fee, login_as):
    kid, oct_ = two_months_unpaid(fee)
    S.record_payment(kid, D(4500), dt.date(2026, 10, 5), "counter", fee["user"], voucher=oct_)  # September paid
    page = login_as(fee["user"]).get(f"/fees/student/{kid.id}/record/").content.decode()
    assert page.count('name="months"') == 1  # only October can be ticked
    assert "05 Oct 2026" in page and str(oct_.number) in page  # paid (history, with the year); the Voucher ID column
    assert "?edit=2026-10" in page and "?edit=2026-09" not in page  # R106: edited in its row; paid locked


def test_advance_months_and_make_voucher(fee, login_as):
    kid, oct_ = two_months_unpaid(fee)
    client = login_as(fee["user"])
    page = client.get(f"/fees/student/{kid.id}/record/?advance=2").content.decode()
    assert "Advance · not billed yet" in page and page.count('name="months"') == 4
    done = client.post(
        f"/fees/student/{kid.id}/record/",
        {"advance": "2", "months": ["2026-09", "2026-10", "2026-11", "2026-12"], "go": "voucher"},
    )
    assert done.status_code == 302
    v = voucher_of(kid)
    assert (v.first_month, v.last_month) == (SEP, dt.date(2026, 12, 1))  # 29 Dec: every month it asks for
    assert Charge.objects.filter(student=kid, voucher=v, head__code="tuition").count() == 2
    assert v.payable == S.balance(kid)  # the earlier months are on it too


def test_months_are_taken_oldest_first(fee, login_as):
    kid, oct_ = two_months_unpaid(fee)
    client = login_as(fee["user"])
    page = client.post(f"/fees/student/{kid.id}/record/", {"months": ["2026-10"], "go": "receive"}, follow=True)
    assert "Take the oldest month first" in page.content.decode()
    pay = {"months": ["2026-09"], "go": "receive", "paid_on": "2026-10-05", "pay_with": "cash"}
    done = client.post(f"/fees/student/{kid.id}/record/", pay)  # R106: received right on the page
    assert done.status_code == 302 and done.url.endswith(f"/fees/student/{kid.id}/record/")
    payment = Payment.objects.get(student=kid)
    assert payment.amount == D(4500) and S.unpaid_months(kid) == [dt.date(2026, 10, 1)]
    assert client.get(f"/fees/?q={oct_.number}&months=2026-10").status_code == 200  # Receive still takes ?months


def test_edit_one_month_adds_and_takes_off_a_fee(fee, login_as):
    kid, oct_ = two_months_unpaid(fee)
    svw = FeeHead.objects.get(code="summer_work")
    client = login_as(fee["user"])
    url = f"/fees/student/{kid.id}/month/2026-09/edit/"
    page = client.get(url).content.decode()
    assert "Summer vacation work" in page and "Annual charges" in page and "cannot be changed" in page
    before = voucher_of(kid).payable
    client.post(url, {f"h_{svw.id}": "500"})
    assert Charge.objects.get(student=kid, head=svw, is_cancelled=False).month == SEP
    assert voucher_of(kid).payable == before + 500 and S.balance(kid) == before + 500
    client.post(url, {f"h_{svw.id}": "0"})
    assert not Charge.objects.filter(student=kid, head=svw, is_cancelled=False).exists()
    assert voucher_of(kid).payable == before


def test_edit_one_month_takes_the_fine_off_and_puts_it_back(fee, login_as):
    kid, oct_ = two_months_unpaid(fee)
    fine = FeeHead.objects.get(code="fine")
    client = login_as(fee["user"])
    url = f"/fees/student/{kid.id}/month/2026-09/edit/"
    owed = S.balance(kid) + sum(v.late_fine for v in S.pending_fines(kid, TODAY["date"]))
    client.post(url, {f"h_{fine.id}": "0"})
    assert S.balance(kid) == owed - 200 and S.fines_due(kid) == ([], [])
    client.post(url, {f"h_{fine.id}": "200"})
    assert S.balance(kid) == owed
    assert Charge.objects.filter(student=kid, head=fine, is_cancelled=False).count() == 1


def test_without_the_right_the_fine_is_locked(fee, login_as, make_user):
    kid, oct_ = two_months_unpaid(fee)
    from apps.accounts.models import Role

    perm = Role.objects.get(code="accountant").permissions.get(codename="add_payment")
    Role.objects.get(code="admissions_officer").permissions.add(perm)
    client = login_as(make_user("admissions_officer", Scope.BRANCH, fee["branch"]))
    fine = FeeHead.objects.get(code="fine")
    url = f"/fees/student/{kid.id}/month/2026-09/edit/"
    assert "only the Principal or the Accountant" in client.get(url).content.decode()
    owed = S.amount_due_now(oct_)[0]
    client.post(url, {f"h_{fine.id}": "0"})
    assert S.amount_due_now(oct_)[0] == owed  # a locked box changes nothing


def test_vouchers_list_months_count_and_fee_record(fee, login_as):
    kid, oct_ = two_months_unpaid(fee)
    page = login_as(fee["user"]).get("/fees/vouchers/").content.decode()
    assert "No. of Month(s)" in page and "Month(s)" in page and f"/fees/student/{kid.id}/record/" in page
    assert '<td class="c num">2</td>' in page


def test_bank_lines_on_the_voucher(fee):
    kid, oct_ = two_months_unpaid(fee)
    context = fee_views._voucher_context(fee["branch"], [oct_])
    context["fs"].bank_name, context["fs"].account_title, context["fs"].account_number = "Askari Bank", "T", "123"
    html = render_to_string("fees/voucher_document.html", context)
    assert (
        "Bank Name: <b>Askari Bank</b>" in html
        and "Account Title: <b>T</b>" in html
        and "Account #: <b>123</b>" in html
    )
    assert "A/C #" not in html


def test_receipt_goes_straight_to_the_receipt_printer(fee, login_as, monkeypatch):
    kid, oct_ = two_months_unpaid(fee)
    sent = []
    monkeypatch.setattr(escpos, "send", lambda printer, data, timeout=5: sent.append((printer, data)))
    monkeypatch.setattr(escpos, "header_raster", lambda: b"")
    fee["branch"].receipt_printer = "192.168.1.50"
    fee["branch"].save(update_fields=["receipt_printer"])
    client = login_as(fee["user"])
    post = {"voucher": oct_.id, "amount": "0", "paid_on": "2026-10-05", "pay_with": "cash", "months": ["2026-09"],
            "thermal": "1"}  # fmt: skip
    done = client.post("/fees/", post)
    assert done.status_code == 302 and "slip=" not in done.url  # no print window
    payment = Payment.objects.get(student=kid)
    assert sent and sent[0][0] == "192.168.1.50" and payment.receipt_no.encode() in sent[0][1]


def test_receipt_falls_back_to_the_print_window_without_a_printer(fee, login_as):
    kid, oct_ = two_months_unpaid(fee)
    client = login_as(fee["user"])
    post = {"voucher": oct_.id, "amount": "0", "paid_on": "2026-10-05", "pay_with": "cash", "months": ["2026-09"],
            "thermal": "1"}  # fmt: skip
    done = client.post("/fees/", post)
    assert "slip=" in done.url
    assert Voucher.objects.filter(pk=oct_.pk).exists()


def test_reprint_goes_to_the_receipt_printer_or_opens_the_slip(fee, login_as, monkeypatch):
    kid, oct_ = two_months_unpaid(fee)
    payment = S.record_payment(kid, D(4500), dt.date(2026, 10, 5), "counter", fee["user"], voucher=oct_)
    client = login_as(fee["user"])
    page = client.get(f"/fees/student/{kid.id}/record/").content.decode()
    assert f"/fees/receipt/{payment.id}/reprint/" in page
    done = client.post(f"/fees/receipt/{payment.id}/reprint/")
    assert done.url.endswith(f"/fees/receipt/{payment.id}/slip/")  # no receipt printer: the browser slip
    sent = []
    monkeypatch.setattr(escpos, "send", lambda printer, data, timeout=5: sent.append(data))
    monkeypatch.setattr(escpos, "header_raster", lambda: b"")
    fee["branch"].receipt_printer = "192.168.1.50"
    fee["branch"].save(update_fields=["receipt_printer"])
    done = client.post(f"/fees/receipt/{payment.id}/reprint/")
    assert done.url.endswith(f"/fees/student/{kid.id}/record/") and len(sent) == 1


def test_a_paid_month_and_a_paid_voucher_are_locked(fee, login_as):
    kid, oct_ = two_months_unpaid(fee)
    S.record_payment(kid, D(4500), dt.date(2026, 10, 5), "counter", fee["user"], voucher=oct_)  # September paid
    client = login_as(fee["user"])
    page = client.get(f"/fees/student/{kid.id}/record/").content.decode()
    assert "?edit=2026-09" not in page and "?edit=2026-10" in page
    svw = FeeHead.objects.get(code="summer_work")
    before = S.balance(kid)
    done = client.post(f"/fees/student/{kid.id}/month/2026-09/edit/", {f"h_{svw.id}": "500"})
    assert done.status_code == 302 and S.balance(kid) == before  # refused on the server too
    S.record_payment(kid, S.balance(kid), dt.date(2026, 10, 6), "counter", fee["user"], voucher=oct_)
    oct_.refresh_from_db()
    assert oct_.status == Voucher.Status.PAID
    assert f"/fees/voucher/{oct_.id}/edit/" not in client.get("/fees/vouchers/").content.decode()
    client.get(f"/fees/voucher/{oct_.id}/edit/")
    assert S.balance(kid) == 0


def test_a_fee_added_later_keeps_one_voucher_id_for_the_month(fee, login_as):
    kid, oct_ = two_months_unpaid(fee)
    sep_voucher = Voucher.objects.filter(student=kid).order_by("pk").first()
    svw = FeeHead.objects.get(code="summer_work")
    client = login_as(fee["user"])
    client.post(f"/fees/student/{kid.id}/month/2026-09/edit/", {f"h_{svw.id}": "500"})
    assert Charge.objects.get(student=kid, head=svw, is_cancelled=False).voucher_id == sep_voucher.id
    assert voucher_of(kid).payable == S.balance(kid)  # the newest voucher still carries it
    page = client.get(f"/fees/student/{kid.id}/record/").content.decode()
    start = page.index('data-month="2026-09"')
    sep_row = page[start : page.index("</tr>", start)]
    assert str(sep_voucher.number) in sep_row and str(oct_.number) not in sep_row  # the late fine is on October's


# --- R106 (lead, 28 Dec 2026): one full page; no skipped month, no part payment, a paid voucher is locked -------------


def test_r106_edit_a_month_in_its_row(fee, login_as):
    kid, oct_ = two_months_unpaid(fee)
    svw = FeeHead.objects.get(code="summer_work")
    client = login_as(fee["user"])
    page = client.get(f"/fees/student/{kid.id}/record/?edit=2026-10").content.decode()
    assert f'name="h_{svw.id}"' in page and 'value="save_month"' in page
    before = S.balance(kid)
    done = client.post(
        f"/fees/student/{kid.id}/record/", {"go": "save_month", "edit_month": "2026-10", f"h_{svw.id}": "300"}
    )
    assert done.status_code == 302 and S.balance(kid) == before + 300
    page = client.get(f"/fees/student/{kid.id}/record/").content.decode()
    assert "SVW" in page and "Months to pay" in page and "Paid (newest first)" in page


def test_r106_no_part_payment_on_receive(fee, login_as):
    kid, oct_ = two_months_unpaid(fee)
    client = login_as(fee["user"])
    post = {"voucher": oct_.id, "amount": "1000", "paid_on": "2026-10-05", "pay_with": "cash", "months": ["2026-09"]}
    client.post("/fees/", post)  # the amount is what the ticked month comes to (Rs 4,500), not what was typed
    assert Payment.objects.get(student=kid).amount == D(4500)
    S.record_payment(kid, S.balance(kid), dt.date(2026, 10, 6), "counter", fee["user"], voucher=oct_)
    one = generate(fee, dt.date(2026, 11, 1))  # noqa: F841
    nov = voucher_of(kid)
    page = client.post("/fees/", {"voucher": nov.id, "amount": "100", "paid_on": "2026-10-06", "pay_with": "cash"})
    assert "No part payment" in page.content.decode()
    assert Payment.objects.filter(student=kid).count() == 2


def test_r106_import_refuses_part_amounts_and_paid_vouchers(fee):
    from apps.fees import exchange

    kid, oct_ = two_months_unpaid(fee)
    rows = [{"voucher": oct_.number, "amount": 1000}, {"voucher": oct_.number, "amount": int(oct_.payable)}]
    import io

    from openpyxl import Workbook

    wb = Workbook()
    ws = wb.active
    ws.append(["Voucher ID", "Amount", "Date"])
    for r in rows:
        ws.append([r["voucher"], r["amount"], "05/10/2026"])
    buf = io.BytesIO()
    wb.save(buf)
    result = exchange.read_paid_file(
        buf.getvalue(), branch=fee["branch"], method="jazzcash", default_date=dt.date(2026, 10, 5), today=TODAY["date"]
    )
    assert "no part payment" in str(result.rows[0].problem) and not result.rows[1].problem
    S.record_payment(kid, S.balance(kid), dt.date(2026, 10, 5), "counter", fee["user"], voucher=oct_)
    result = exchange.read_paid_file(
        buf.getvalue(), branch=fee["branch"], method="jazzcash", default_date=dt.date(2026, 10, 5), today=TODAY["date"]
    )
    assert str(result.rows[1].problem) == "Voucher already paid"


def test_paid_list_and_receipt_show_the_months_own_voucher(fee, login_as):
    kid, oct_ = two_months_unpaid(fee)
    sep_voucher = Voucher.objects.filter(student=kid).order_by("pk").first()
    client = login_as(fee["user"])
    client.post(
        f"/fees/student/{kid.id}/record/",
        {"months": ["2026-09"], "go": "receive", "paid_on": "2026-10-05", "pay_with": "cash"},
    )
    payment = Payment.objects.get(student=kid)
    assert payment.voucher_id == oct_.id  # taken on the newest voucher (it carries September) — money unchanged
    assert payment.voucher_ids == str(sep_voucher.number)
    page = client.get(f"/fees/student/{kid.id}/record/").content.decode()
    history = page[page.index("Paid (newest first)") :]
    assert str(sep_voucher.number) in history and str(oct_.number) not in history
    slip = client.get(f"/fees/receipt/{payment.id}/slip/").content.decode()
    assert str(sep_voucher.number) in slip and str(oct_.number) not in slip


# --- 29 Dec 2026 (lead, v81 test): a voucher for only the ticked months; newest month on top -------------------------


def six_months_unpaid(fee):
    kid = fee["kids"][2]
    for n in range(6):
        m = dt.date(2026, 7 + n, 1) if n < 6 else None
        TODAY["date"] = m
        generate(fee, m)
    TODAY["date"] = dt.date(2026, 12, 5)
    return kid


def test_voucher_for_only_the_oldest_ticked_months(fee, login_as):
    kid = six_months_unpaid(fee)
    client = login_as(fee["user"])
    page = client.get(f"/fees/student/{kid.id}/record/").content.decode()
    assert page.index('data-month="2026-12"') < page.index('data-month="2026-07"')  # newest on top
    old_open = voucher_of(kid)
    done = client.post(
        f"/fees/student/{kid.id}/record/", {"months": ["2026-07", "2026-08", "2026-09"], "go": "voucher"}
    )
    assert done.status_code == 302
    v = voucher_of(kid)
    assert v != old_open and v.upto_month == dt.date(2026, 9, 1)
    old_open.refresh_from_db()
    assert old_open.status == Voucher.Status.SUPERSEDED  # nothing asked twice
    owed_3 = S.owed_upto(kid, dt.date(2026, 9, 1))
    assert v.payable == owed_3 and S.amount_due_now(v, dt.date(2026, 12, 5))[0] == owed_3 + sum(
        p.late_fine for p in S.pending_fines(kid, dt.date(2026, 12, 5)) if p.last_month <= dt.date(2026, 9, 1)
    )
    from apps.fees.reports import owed_by_month

    assert {c.month for c, _a in owed_by_month(v)[0]} <= {dt.date(2026, m, 1) for m in (7, 8, 9)}  # the print
    # one month only is possible too (no more "already on the voucher")
    done = client.post(f"/fees/student/{kid.id}/record/", {"months": ["2026-07"], "go": "voucher"})
    one = voucher_of(kid)
    assert one.upto_month == dt.date(2026, 7, 1) and one.pk != v.pk


def test_receive_the_ticked_months_makes_their_voucher_and_pays_exactly_them(fee, login_as):
    kid = six_months_unpaid(fee)
    client = login_as(fee["user"])
    post = {"months": ["2026-07", "2026-08"], "go": "receive", "paid_on": "2026-12-05", "pay_with": "cash"}
    done = client.post(f"/fees/student/{kid.id}/record/", post)
    assert done.status_code == 302
    payment = Payment.objects.get(student=kid)
    assert payment.amount == D(9000)  # July + August with their fines, nothing more (the open voucher had them)
    assert S.unpaid_months(kid)[0] == dt.date(2026, 9, 1) and voucher_of(kid).status == Voucher.Status.OPEN
    page = client.get(f"/fees/student/{kid.id}/record/").content.decode()
    assert 'data-month="2026-07"' not in page.split("Paid (newest first)")[0]  # paid months leave the table


def test_paid_receipt_send_column_and_back_bar(fee, login_as):
    """Lead 29 Dec 2026: Print + Send headings, the paid receipt as a picture; the back bar returns to where the
    fee page was opened from (kept across Edit/reloads), else Receive."""
    kid, oct_ = two_months_unpaid(fee)
    p = S.record_payment(kid, D(4500), dt.date(2026, 10, 5), "counter", fee["user"], voucher=oct_)
    client = login_as(fee["user"])
    url = f"/fees/student/{kid.id}/record/"
    page = client.get(url).content.decode()
    assert ">Print<" in page and ">Send<" in page  # no parent mobile here: the WhatsApp icon shows "No mobile"
    pic = client.get(f"/fees/receipt/{p.id}/picture.jpg")
    assert pic.status_code == 200 and pic["Content-Type"] == "image/jpeg"
    assert 'href="/fees/"' in page  # unknown origin: Receive
    page = client.get(url, HTTP_REFERER="http://testserver/students/?q=Ali").content.decode()
    assert 'href="/students/?q=Ali"' in page
    page = client.get(url + "?edit=2026-10", HTTP_REFERER="http://testserver" + url).content.decode()
    assert 'href="/students/?q=Ali"' in page  # kept while on fee pages
    page = client.get(url, HTTP_REFERER="http://evil.example/students/").content.decode()
    assert "evil.example" not in page
    text = fee_views.__name__ and __import__("apps.fees.views_r96", fromlist=["x"]).receipt_whatsapp_text(p, [SEP])
    assert "Voucher ID" in text and "Receipt" in text


def test_receive_asks_no_transaction_id_or_note_only_attachment(fee, login_as):
    """Lead 29 Dec 2026: Date paid, How paid (Cash or a bank in one row), attachment for a bank; no ID, no note."""
    kid, oct_ = two_months_unpaid(fee)
    page = login_as(fee["user"]).get(f"/fees/student/{kid.id}/record/").content.decode()
    assert 'name="reference"' not in page and 'name="note"' not in page
    assert 'name="attachment"' in page and "data-bank-only" in page and 'enctype="multipart/form-data"' in page

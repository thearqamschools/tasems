"""Round 96 (lead, 23 Dec 2026): the simpler fee flow.

* Receive (Fees and Barcode in one page): scan or type the Voucher ID, the voucher shows on the same page with
  what to pay today, Remove fine and Edit; Enter saves; a thermal receipt can print by itself; the box is empty for
  the next voucher.
* Edit voucher and the student's Fee record open in a pop-up (the R88 pop-up), also as plain pages.
* Remove fine: only for those with fees.remove_fine (Principal, Accountant), always with a reason.
* The voucher (and the family voucher) as a JPG picture, to send on WhatsApp.
"""

import io
import re
from collections import defaultdict

from django import forms
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.db import transaction
from django.db.models import Q
from django.http import Http404, HttpResponse
from django.shortcuts import redirect, render
from django.urls import reverse
from django.utils import timezone
from django.utils.http import url_has_allowed_host_and_scheme
from django.utils.translation import gettext as _
from django.utils.translation import gettext_lazy
from django.views.decorators.clickjacking import xframe_options_sameorigin
from django.views.decorators.http import require_POST

from apps.core.templatetags.tasems_tags import rupees
from apps.people.models import Enrolment, Student

from . import family, reports
from . import services as S
from .forms import PaymentForm
from .models import BankAccount, BranchFeeSettings, Charge, Concession, Payment, Voucher, month_start
from .views import (
    _branch,
    _edit_form,
    _family_qs,
    _session,
    _setup_warnings,
    _student,
    _voucher,
    _voucher_context,
    render_family_pdf,
)


class ReceiveForm(PaymentForm):
    """R96 Receive card: one row of buttons — Cash or one of the branch's banks (Askari, Bank Alfalah, JazzCash …)
    in place of the Cash / Bank choice and the bank list."""

    pay_with = forms.ChoiceField(widget=forms.RadioSelect, label=gettext_lazy("How paid"))
    field_order = ["amount", "paid_on", "pay_with", "reference", "attachment", "note"]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        banks = list(self.fields["bank"].queryset)
        self.banks = {f"bank-{b.id}": b for b in banks}
        self.fields["pay_with"].choices = [(self.CASH, _("Cash"))] + [(k, b.name) for k, b in self.banks.items()]
        self.fields["pay_with"].initial = self.CASH
        for name in ("how", "bank"):
            self.fields[name].required = False
            self.fields[name].widget = forms.HiddenInput()

    def clean(self):
        choice = self.cleaned_data.get("pay_with") or self.CASH
        bank = self.banks.get(choice)
        self.cleaned_data["how"] = self.BANK if bank else self.CASH
        self.cleaned_data["bank"] = bank
        return super().clean()


def _can(request, branch):
    user = request.user
    return {
        "pay": user.has_branch_perm(S.PAY_PERM, branch.id),
        "fine": user.has_branch_perm(S.FINE_PERM, branch.id),
        "generate": user.has_branch_perm(S.VOUCHER_PERM, branch.id),
    }


def _class_of(student, session=None):
    session = session or _session()
    e = Enrolment.objects.filter(student=student, session=session).select_related("section__class_level").first()
    return e.section if e else None


def card_for(voucher, on_date=None):
    """What the Receive card shows for a voucher: the student's whole amount today, the fine in it, the months."""
    st = voucher.student
    due, pending = S.amount_due_now(voucher, on_date)
    added, _pending = S.fines_due(st, on_date)
    fine = pending + sum((left for _c, left in added), S.ZERO)
    by_month = defaultdict(lambda: S.ZERO)
    for c, left in S.unpaid_charges(st):
        by_month[c.month] += left
    for v in S.pending_fines(st, on_date or timezone.localdate()):
        by_month[v.last_month] += v.late_fine
    newest = S.latest_voucher(st)
    return {
        "voucher": voucher,
        "student": st,
        "section": voucher.section or _class_of(st),
        "due": due,
        "fine": fine,
        "months": sorted(by_month.items()),
        "editable": newest == voucher and voucher.status != Voucher.Status.CANCELLED,
    }


def chosen_months(months, ticked):
    """R96-22 (lead, 23 Dec 2026): the months paid now are always the oldest ones — November before December before
    January; a month can never be paid while an older one is left. Returns (the chosen [(month, amount)], error)."""
    keys = [f"{m:%Y-%m}" for m, _a in months]
    ticked = set(ticked) & set(keys)
    n = len(ticked)
    if n == 0:
        return None, _("Tick at least one month.")
    if set(keys[:n]) != ticked:
        return None, _("Take the oldest month first: a later month cannot be paid while an earlier one is left.")
    return months[:n], ""


def _plain(amount):
    """4500 rather than 4500.00 in the Received box."""
    return int(amount) if amount == int(amount) else amount


def _wants_slip(request):
    return request.POST.get("thermal") == "1"


@login_required
def receive_home(request):
    """R96: Fees home = Receive. Without the right to receive, the scan box only finds (as before)."""
    from .views import find

    branch = _branch(request)
    can = _can(request, branch)
    q = (request.GET.get("q") or "").strip()
    today = timezone.localdate()
    voucher = None
    if request.method == "POST":
        if not can["pay"]:
            raise PermissionDenied
        voucher = _voucher(branch, request.POST.get("voucher") or 0)
        q = str(voucher.number)
    elif q:
        digits = q.replace(" ", "")
        voucher = Voucher.objects.filter(branch=branch, number=int(digits)).first() if digits.isdigit() else None
        if voucher is None:
            return find(request, branch, q)  # family voucher, computer code, name …: as before
        if not can["pay"]:
            return redirect("fees:voucher_pdf", voucher_id=voucher.id)
    card = form = None
    if voucher is not None:
        if voucher.status == Voucher.Status.CANCELLED:
            messages.error(request, _("Voucher %(n)s was cancelled.") % {"n": voucher.number})
            return redirect("fees:index")
        card = card_for(voucher)
        fee_settings = BranchFeeSettings.for_branch(branch)
        data = request.POST.copy() if request.method == "POST" else None
        chosen, month_error = None, ""
        if data is not None and len(card["months"]) > 1 and "months" in data:
            chosen, month_error = chosen_months(card["months"], data.getlist("months"))
            if chosen is not None:  # the amount is what the ticked months come to
                data["amount"] = str(sum((a for _m, a in chosen), S.ZERO))
        full = sum((a for _m, a in chosen), S.ZERO) if chosen else card["due"]
        form = ReceiveForm(
            data,
            request.FILES or None,
            initial={"amount": _plain(card["due"]) if card["due"] > 0 else None, "paid_on": today},
            branch=branch,
            full_amount=full,
            allow_partial=fee_settings.allow_partial_payment,
        )
        if month_error:
            form.is_valid()
            form.add_error(None, month_error)
        if request.method == "POST" and not month_error and form.is_valid():
            d = form.cleaned_data
            if card["due"] <= 0:
                messages.error(request, _("Nothing is owed on this voucher: it is already paid."))
                return redirect("fees:index")
            payment = S.record_payment(
                voucher.student,
                d["amount"],
                d["paid_on"],
                d["method"],
                request.user,
                voucher=voucher,
                reference=d["reference"],
                note=d["note"],
                bank=d["bank"],
                attachment=d["attachment"],
            )
            messages.success(
                request,
                _("Voucher %(v)s: Rs %(a)s received from %(s)s. Receipt %(r)s.")
                % {"v": voucher.number, "a": rupees(d["amount"]), "s": voucher.student.full_name,
                   "r": payment.receipt_no},
            )  # fmt: skip
            url = reverse("fees:index")
            return redirect(f"{url}?slip={payment.id}" if _wants_slip(request) else url)
    slip = None
    if (request.GET.get("slip") or "").isdigit():
        slip = Payment.objects.filter(pk=request.GET["slip"], branch=branch).first()
    month = month_start(today)
    return render(
        request,
        "fees/receive_home.html",
        {
            "q": q if card is None else "",
            "card": card,
            "form": form,
            "can": can,
            "slip": slip,
            "day_summary": reports.collections(branch, today, today),
            "summary": reports.month_summary(branch, month),
            "month": month,
            "today": today,
            "has_banks": BankAccount.objects.filter(branch=branch, is_active=True).exists(),
            "warnings": _setup_warnings(branch),
            "pending_discounts": Concession.objects.filter(branch=branch, status=Concession.Status.PENDING).count(),
            "royalty": bool(request.user.accessible_branch_ids(S.ROYALTY_PERM)),
            "approve": request.user.has_branch_perm(S.APPROVE_PERM, branch.id),
        },
    )


@login_required
def quick_redirect(request):
    """The old Barcode page is now the Receive page (old bookmarks keep working). A POST from an old open page
    still pays the full amount, as before."""
    if request.method == "POST":
        from .views import quick_receive

        return quick_receive(request)
    return redirect("fees:index")


def _popup(request):
    return request.GET.get("popup") == "1" or request.POST.get("popup") == "1"


def _done(request, fallback, stay=None):
    """After a change. In the pop-up (lead, 23 Dec 2026): the pop-up stays open on `stay` with the new amounts, and
    the page behind refreshes only its list when the pop-up is closed (search, filters and scroll stay); without
    `stay` the page behind reloads. Otherwise back to where the person was."""
    if _popup(request):
        return render(request, "fees/popup_done.html", {"fallback": fallback, "stay": stay})
    nxt = request.POST.get("next") or request.GET.get("next")
    if nxt and url_has_allowed_host_and_scheme(nxt, allowed_hosts={request.get_host()}):
        return redirect(nxt)
    return redirect(fallback)


@xframe_options_sameorigin  # R96: opens in the pop-up (an iframe)
@login_required
def edit_voucher(request, voucher_id):
    """R96-3: Edit from the lists (pop-up) or the Receive card. The monthly fee is locked; other fees change or go;
    the late fine is taken off with Remove fine (Principal / Accountant)."""
    branch = _branch(request, S.PAY_PERM)
    voucher = _voucher(branch, voucher_id)
    newest = S.latest_voucher(voucher.student)
    if newest != voucher or voucher.status == Voucher.Status.CANCELLED:
        messages.error(request, _("Only the student's newest voucher can be changed."))
        return _done(request, reverse("fees:vouchers"))
    form = _edit_form(voucher, request.POST if request.method == "POST" else None)
    can = _can(request, branch)
    if request.method == "POST":
        # Lead (23 Dec 2026): Remove fine in the pop-up only marks that month's fine; Save changes saves it together
        # with the other changes.
        ticked = set(request.POST.getlist("remove_fine"))
        if ticked and not can["fine"]:
            raise PermissionDenied
        if form.is_valid():
            d = form.cleaned_data
            try:
                with transaction.atomic():
                    removed = (
                        S.remove_fines(voucher.student, request.user, d["note"], only=ticked) if ticked else S.ZERO
                    )
                    changed = S.edit_voucher(voucher, d["amounts"], d["additions"], request.user, note=d["note"])
            except ValueError as exc:
                messages.error(request, str(exc))
            else:
                if changed or removed:
                    family.remake_for(voucher, request.user)
                    done = [_("Voucher %(n)s saved; its Voucher ID stays the same.") % {"n": voucher.number}]
                    if removed:
                        done.append(_("Late fine of Rs %(a)s taken off.") % {"a": rupees(removed)})
                    messages.success(request, " ".join(done))
                else:
                    messages.info(request, _("Nothing was changed."))
                return _done(request, reverse("fees:vouchers"), stay=_edit_again(voucher))
    return render(
        request,
        "fees/edit_voucher.html",
        {
            "voucher": voucher,
            "card": card_for(voucher),
            "form": form,
            "blocks": _month_blocks(voucher, form),
            "can": can,
            "popup": _popup(request),
            "ticked": set(request.POST.getlist("remove_fine")) if request.method == "POST" else set(),
        },
    )


def _month_blocks(voucher, form):
    """Lead (23 Dec 2026): the Edit pop-up shows every unpaid month like the voucher's table — each fee still owed,
    that month's late fine with its own Remove fine, and the month's total; fines already taken off show as removed.
    [{"month", "lines": [{"label", "amount", "field", "locked"}], "fine": {"key", "amount"}, "removed": [..]}]"""
    student = voucher.student
    fields = {f.name: f for f in form.charge_fields()}
    blocks = {}

    def block(month):
        return blocks.setdefault(month, {"month": month, "lines": [], "fine": None, "removed": [], "total": S.ZERO})

    shown = set()
    for c, left in S.unpaid_charges(student):
        if c.source == Charge.Source.FINE:
            continue
        field = fields.get(f"c_{c.id}")
        shown.add(c.id)
        b = block(c.month)
        b["lines"].append(
            {
                "label": c.head.name,
                "amount": left,
                "field": field,
                "locked": field is None,
                "earlier": c.voucher_id != voucher.id,
            }
        )
        b["total"] += left
    for c in form.charges:  # fees of this voucher already paid can still be changed
        if c.id not in shown:
            block(c.month)["lines"].append(
                {"label": c.head.name, "amount": c.amount, "field": fields[f"c_{c.id}"], "locked": False}
            )
    added, pending = S.fines_due(student)
    for c, left in added:
        b = block(c.month)
        b["fine"] = b["fine"] or {"keys": [], "amount": S.ZERO}
        b["fine"]["keys"].append(S.fine_key(c))
        b["fine"]["amount"] += left
        b["total"] += left
    for v in pending:
        b = block(v.last_month)
        b["fine"] = b["fine"] or {"keys": [], "amount": S.ZERO}
        b["fine"]["keys"].append(S.fine_key(v))
        b["fine"]["amount"] += v.late_fine
        b["total"] += v.late_fine
    if blocks:
        for c in Charge.objects.filter(
            student=student,
            source=Charge.Source.FINE,
            is_cancelled=True,
            cancel_reason__startswith="Fine removed",
            month__in=list(blocks),
        ):
            blocks[c.month]["removed"].append(c.amount)
    return [blocks[m] for m in sorted(blocks)]


def _edit_again(voucher):
    return reverse("fees:edit_voucher", args=[voucher.id]) + "?popup=1"


@xframe_options_sameorigin  # R96: opens in the pop-up (an iframe)
@login_required
@require_POST
def remove_fine(request, voucher_id):
    """R96-3: takes off the late fine(s) the student owes today, with a reason (Principal / Accountant)."""
    branch = _branch(request, S.FINE_PERM)
    voucher = _voucher(branch, voucher_id)
    try:
        removed = S.remove_fines(voucher.student, request.user, request.POST.get("reason", ""))
    except ValueError as exc:
        messages.error(request, str(exc))
    else:
        if removed:
            family.remake_for(voucher, request.user)  # the family voucher follows the smaller amount
            messages.success(
                request,
                _("Late fine of Rs %(a)s taken off for %(s)s.")
                % {"a": rupees(removed), "s": voucher.student.full_name},
            )
        else:
            messages.info(request, _("There is no late fine to take off."))
    return _done(request, f"{reverse('fees:index')}?q={voucher.number}", stay=_edit_again(voucher))


def fee_record(student):
    """R96 Fee record (the old "Student monthly fee record"): one row per month with every fee, the total and how
    that month was paid. Months come from the student's charges (cancelled ones left out)."""
    heads = reports.columns()
    charges = list(
        Charge.objects.filter(student=student, is_cancelled=False)
        .select_related("head", "voucher")
        .prefetch_related("allocations__payment__bank")
        .order_by("-month", "head__sort_order")
    )
    rows = {}
    for c in charges:
        row = rows.setdefault(
            c.month, {"month": c.month, "cells": defaultdict(lambda: S.ZERO), "total": S.ZERO, "left": S.ZERO,
                      "payments": {}, "vouchers": set()},
        )  # fmt: skip
        row["cells"][c.head_id] += c.amount
        row["total"] += c.amount
        paid = sum((a.amount for a in c.allocations.all()), S.ZERO)
        row["left"] += c.amount - paid
        for a in c.allocations.all():
            if not a.payment.is_reversed:
                row["payments"][a.payment_id] = a.payment
        if c.voucher_id:
            row["vouchers"].add(c.voucher.number)
    used = {c.head_id for c in charges if c.amount}
    heads = [h for h in heads if h.id in used]  # only the fees this child was ever billed: the table fits
    out = []
    for row in rows.values():
        payments = sorted(row["payments"].values(), key=lambda p: (p.paid_on, p.pk))
        row["paid_by"] = payments[-1] if payments else None
        row["cells"] = [row["cells"].get(h.id, S.ZERO) for h in heads]
        row["voucher_numbers"] = sorted(row["vouchers"])
        out.append(row)
    return heads, out


@xframe_options_sameorigin  # R96: opens in the pop-up (an iframe)
@login_required
def record(request, student_id):
    """R96: the student's Fee record, in the pop-up from Students, Vouchers and Defaulters."""
    branch = _branch(request)
    st = _student(branch, student_id)
    heads, rows = fee_record(st)
    newest = S.latest_voucher(st)
    card = card_for(newest) if newest else None
    siblings = (
        Student.objects.filter(branch=branch, father_cnic=st.father_cnic, status=Student.Status.ACTIVE)
        .exclude(pk=st.pk)
        .order_by("admission_date", "pk")
        if st.father_cnic
        else []
    )
    return render(
        request,
        "fees/record.html",
        {
            "student": st,
            "section": _class_of(st),
            "heads": heads,
            "rows": rows,
            "card": card,
            "balance": S.balance(st),
            "siblings": siblings,
            "phone": reports.guardian_phones([st.id]).get(st.id),
            "can": _can(request, branch),
            "popup": _popup(request),
        },
    )


# --- Pictures for WhatsApp (R96-12) -----------------------------------------------------------------------


def _pdf_to_jpg(pdf_bytes):
    """The first page as a sharp JPG (200 dpi), cut to the printed part so WhatsApp shows it large."""
    import pypdfium2 as pdfium
    from PIL import Image, ImageChops

    pdf = pdfium.PdfDocument(pdf_bytes)
    try:
        image = pdf[0].render(scale=200 / 72).to_pil().convert("RGB")
    finally:
        pdf.close()
    box = ImageChops.difference(image, Image.new("RGB", image.size, (255, 255, 255))).getbbox()
    if box:
        pad = 24
        left, top = max(box[0] - pad, 0), max(box[1] - pad, 0)
        image = image.crop((left, top, min(box[2] + pad, image.width), min(box[3] + pad, image.height)))
    out = io.BytesIO()
    image.save(out, format="JPEG", quality=90, optimize=True)
    return out.getvalue()


def _jpg_response(body, name):
    response = HttpResponse(body, content_type="image/jpeg")
    safe = re.sub(r"[^A-Za-z0-9 .\-]+", "", name).strip()[:80] or "voucher"
    response["Content-Disposition"] = f'inline; filename="{safe}.jpg"'
    response["Cache-Control"] = "no-store"
    return response


@login_required
def voucher_jpg(request, voucher_id):
    """The parent's copy of the voucher as a picture (one copy, not the whole A4)."""
    from django.conf import settings
    from django.template.loader import render_to_string
    from weasyprint import HTML

    branch = _branch(request)
    voucher = _voucher(branch, voucher_id)
    context = _voucher_context(branch, [voucher])
    context["copies"] = ("STUDENT COPY",)
    context["picture"] = True
    html = render_to_string("fees/voucher_document.html", context)
    pdf = HTML(string=html, base_url=str(settings.BASE_DIR)).write_pdf()
    return _jpg_response(_pdf_to_jpg(pdf), f"Fee voucher {voucher.number} {voucher.student.full_name}")


@login_required
def family_voucher_jpg(request, family_id):
    branch = _branch(request)
    fv = _family_qs(branch).filter(pk=family_id).first()
    if fv is None:
        raise Http404
    pdf = render_family_pdf(branch, [fv], copies=("STUDENT COPY",))
    return _jpg_response(_pdf_to_jpg(pdf), f"Family fee voucher {fv.number} {fv.father_name}")


def _pay_line(amount, due_on):
    """'payable Rs 8,200 by 10 Jan 2027' before the due date; 'payable now Rs 8,400' after it."""
    if due_on and timezone.localdate() <= due_on:
        return f"payable Rs {rupees(amount)} by {due_on:%d %b %Y}"
    return f"payable now Rs {rupees(amount)}"


def whatsapp_text(voucher, months, amount):
    """The short message that goes with the picture on a phone (English, like the printed voucher). On a computer
    no text goes, only the picture (lead, 23 Dec 2026)."""
    st = voucher.student
    return (
        f"Assalamualaikum. Fee voucher of {st.full_name} ({voucher.section or ''}), {months}: "
        f"Voucher ID {voucher.number}, {_pay_line(amount, voucher.due_on)}. The Arqam Schools."
    )


def whatsapp_text_now(voucher):
    """For the student's newest voucher: every month still owed, by name, and what is payable today (the late
    fine included once the due date has passed). Older vouchers keep their own months and amount."""
    months = S.unpaid_months(voucher.student)
    if voucher.status != Voucher.Status.OPEN or not months:
        return whatsapp_text(
            voucher, S.month_names(S.months_between(voucher.first_month, voucher.last_month)), voucher.payable
        )
    amount, _fine = S.amount_due_now(voucher)
    return whatsapp_text(voucher, S.month_names(months), amount)


def family_whatsapp_text(fv, total):
    names = ", ".join(i.voucher.student.full_name for i in fv.items.all())
    if fv.due_on and timezone.localdate() > fv.due_on:
        total = total + (fv.late_fine or 0)
    return (
        f"Assalamualaikum. Family fee voucher for {names}: Voucher ID {fv.number}, {_pay_line(total, fv.due_on)}. "
        f"The Arqam Schools."
    )


# --- Thermal receipt (R96-13c) -----------------------------------------------------------------------------


@xframe_options_sameorigin  # R96: opens in the pop-up (an iframe)
@login_required
def receipt_slip(request, payment_id):
    """An 80 mm receipt for a thermal printer; it prints itself."""
    branch = _branch(request)
    payment = (
        Payment.objects.filter(pk=payment_id, branch=branch)
        .select_related("student", "voucher__section__class_level", "bank", "received_by__employee")
        .first()
    )
    if payment is None:
        raise Http404
    return render(
        request,
        "fees/receipt_slip.html",
        {
            "payment": payment,
            "branch": branch,
            "receiver": reports.receiver_label(payment.received_by),
            "balance": S.balance(payment.student),
            "paid_for": payment.allocations.select_related("charge__head").order_by("charge__month"),
            "fs": BranchFeeSettings.for_branch(branch),
        },
    )


def search_students(qs, q, prefix="student__"):
    """Computer code, name or father name (and the Voucher ID for voucher lists)."""
    q = (q or "").strip()
    if not q:
        return qs
    cond = (
        Q(**{f"{prefix}admission_no__iexact": q})
        | Q(**{f"{prefix}first_name__icontains": q})
        | Q(**{f"{prefix}last_name__icontains": q})
        | Q(**{f"{prefix}father_name__icontains": q})
    )
    if " " in q:
        first, rest = q.split(" ", 1)
        cond |= Q(**{f"{prefix}first_name__icontains": first, f"{prefix}last_name__icontains": rest})
    return qs.filter(cond)

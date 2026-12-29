"""R103 (lead, 28 Dec 2026): the whole fee of one student on the Fee record — every month in a table (paid ones with
the date and how, unpaid ones with a tick), advance months added with one press, Edit for one month with every fee
of that month, Make voucher for the ticked months, Receive, Print and WhatsApp on the same page."""

from django import forms
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.http import Http404
from django.shortcuts import redirect, render
from django.urls import reverse
from django.utils import timezone
from django.utils.translation import gettext as _
from django.views.decorators.clickjacking import xframe_options_sameorigin

from apps.people.models import Enrolment

from . import family, month_edit, reports
from . import services as S
from .models import FeeHead, Payment, Voucher, add_months, month_start
from .views import _branch, _session, _student
from .views_r96 import (
    ReceiveForm,
    _can,
    _class_of,
    _done,
    _popup,
    _print_on_receipt_printer,
    _receive_post,
    _wants_slip,
    receipt_whatsapp_text,
    card_for,
    fee_record,
    whatsapp_text_now,
)

MAX_ADVANCE = 12


def _month(raw):
    try:
        return month_start(timezone.datetime.strptime(raw, "%Y-%m").date())
    except (TypeError, ValueError):
        return None


def _advance_rows(student, count):
    """The next `count` months after the last month billed, priced as they would be billed (not saved)."""
    if count <= 0:
        return []
    last = S.live_charges(student).filter(head__kind=FeeHead.Kind.MONTHLY).order_by("-month").first()
    start = add_months(last.month, 1) if last else month_start(timezone.localdate())
    section = _class_of(student)
    level_id = section.class_level_id if section else None
    book = S.RateBook(student.branch)
    tuition = FeeHead.objects.filter(kind=FeeHead.Kind.MONTHLY, is_active=True).first()
    sibling = S.is_sibling(student, S.first_children(student.branch))
    concessions = S.approved_concessions([student.id])[student.id]
    rows = []
    for n in range(count):
        m = add_months(start, n)
        priced = S.price(tuition, book.rate(tuition, level_id, m), m, sibling, concessions) if tuition else None
        amount = (priced[0] - priced[1]) if priced else S.ZERO
        rows.append({"month": m, "key": f"{m:%Y-%m}", "total": amount, "advance": True})
    return rows


def _pending_fine_by_month(student):
    out = {}
    for v in S.pending_fines(student, timezone.localdate()):
        out[v.last_month] = out.get(v.last_month, S.ZERO) + v.late_fine
    return out


def _rows(student, advance):
    """R106: the months still to pay (oldest first, a late fine due today counted), in the voucher's columns
    (monthly fee + every fee used), then the advance months. Returns (heads, rows, adv)."""
    _all_heads, record = fee_record(student)
    fines = _pending_fine_by_month(student)
    unpaid = sorted((r for r in record if r["left"] > 0 or r["month"] in fines), key=lambda r: r["month"])
    monthly = FeeHead.objects.filter(kind=FeeHead.Kind.MONTHLY, is_active=True).order_by("sort_order")
    fine_head = FeeHead.objects.filter(code="fine").first()
    lines = {r["month"]: dict(((h.id, a) for h, a in month_edit.month_lines(student, r["month"]))) for r in unpaid}
    used = {hid for per in lines.values() for hid, a in per.items() if a}
    heads = list(monthly) + [h for h in month_edit.editable_heads() if h.id in used]
    rows = []
    for r in unpaid:
        per = lines[r["month"]]
        per.update({h.id: month_edit.monthly_fee(student, r["month"]) for h in monthly})
        fine = fines.get(r["month"], S.ZERO)
        left = r["left"] + fine
        total = sum((per.get(h.id, S.ZERO) for h in heads), S.ZERO)
        rows.append(
            {
                "month": r["month"],
                "key": f"{r['month']:%Y-%m}",
                "cells": [{"head": h, "amount": per.get(h.id, S.ZERO)} for h in heads],
                "total": total,
                "left": left,
                "part": left < total,
                "vouchers": r["voucher_numbers"],
                "fine_head": fine_head,
            }
        )
    adv = _advance_rows(student, advance)
    for a in adv:
        a["cells"] = [{"head": h, "amount": a["total"] if h.kind == FeeHead.Kind.MONTHLY else S.ZERO} for h in heads]
    return heads, rows, adv


def _history(student):
    """R106: what was paid, newest first — one line per payment with the months it paid."""
    out = []
    payments = (
        Payment.objects.filter(student=student, is_reversed=False)
        .select_related("voucher", "bank")
        .prefetch_related("allocations__charge")
        .order_by("-paid_on", "-pk")
    )
    for p in payments:
        months = sorted({a.charge.month for a in p.allocations.all()})
        out.append({"p": p, "months": months, "count": len(months), "wa": receipt_whatsapp_text(p, months)})
    return out


def _siblings(branch, st):
    if not st.father_cnic:
        return [], None
    others = (
        type(st)
        .objects.filter(branch=branch, father_cnic=st.father_cnic, status=type(st).Status.ACTIVE)
        .exclude(pk=st.pk)
        .order_by("admission_date", "pk")
    )
    fv = (
        family.FamilyVoucher.objects.filter(branch=branch, father_cnic=st.father_cnic)
        .exclude(status=family.FamilyVoucher.Status.REPLACED)
        .order_by("-month", "-pk")
        .first()
    )
    return [(s, S.balance(s)) for s in others], fv if others else None


def _pay_form(branch, due, data=None):
    return ReceiveForm(
        data,
        initial={"paid_on": timezone.localdate(), "amount": due},
        branch=branch,
        full_amount=due,
    )


BACK_KEY = "fee_page_back"


def _came_from(request):
    """Lead (29 Dec 2026): the back bar leads to the screen the fee page was opened from (Student search with its
    search kept, Vouchers, Defaulters …), not always to Receive. It is taken from the page that opened it and kept
    while the user stays on fee pages (Edit, Make voucher, Receive, a brother or sister); unknown → Receive."""
    from urllib.parse import urlsplit

    from django.urls import Resolver404, resolve
    from django.utils.http import url_has_allowed_host_and_scheme

    labels = {
        "people:student_list": _("Students"),
        "fees:vouchers": _("Vouchers"),
        "fees:family_vouchers": _("Family vouchers"),
        "fees:defaulters": _("Defaulters"),
        "fees:index": _("Receive"),
    }
    ref = request.META.get("HTTP_REFERER", "")
    if ref and url_has_allowed_host_and_scheme(ref, {request.get_host()}, require_https=False):
        parts = urlsplit(ref)
        try:
            name = resolve(parts.path).view_name
        except Resolver404:
            name = ""
        if name not in ("fees:record", "fees:edit_month"):
            url = parts.path + (f"?{parts.query}" if parts.query else "")
            request.session[BACK_KEY] = {"url": url, "label": labels.get(name, "")} if name in labels else None
    kept = request.session.get(BACK_KEY)
    if kept:
        return kept
    return {"url": reverse("fees:index"), "label": _("Receive")}


@login_required
def record(request, student_id):
    """R106 (lead, 28 Dec 2026): the student's whole fee on one page of its own — the student, brothers and sisters
    and the family voucher; the months to pay in the voucher's columns (tick oldest first, edit a month right in its
    row, advance months, Make voucher, Print, WhatsApp); the total and Receive; the paid history, newest first."""
    if _popup(request):  # old links that opened it in the pop-up now open the page itself
        return redirect(reverse("fees:record", args=[student_id]))
    branch = _branch(request)
    st = _student(branch, student_id)
    can = _can(request, branch)
    try:
        advance = max(0, min(int(request.GET.get("advance") or request.POST.get("advance") or 0), MAX_ADVANCE))
    except ValueError:
        advance = 0
    heads, rows, adv = _rows(st, advance)
    newest = S.latest_voucher(st)
    editing = _month(request.GET.get("edit") or request.POST.get("edit_month") or "")
    if editing and (not can["pay"] or f"{editing:%Y-%m}" not in {r["key"] for r in rows}):
        editing = None  # a paid month (or one not owed) is locked
    month_form = None
    if editing:
        month_form = MonthForm(
            request.POST if request.POST.get("go") == "save_month" else None,
            lines=month_edit.month_lines(st, editing),
            can_fine=can["fine"],
        )
    request.pay_form = None
    if request.method == "POST":
        result = _act(request, branch, st, rows, adv, newest, can, month_form, editing, advance)
        if result is not None:
            return result
    due = sum((r["left"] for r in rows), S.ZERO)
    shown = None  # the voucher shown with Print and WhatsApp: the one just made, else the open one
    if (request.GET.get("voucher") or "").isdigit():
        shown = Voucher.objects.filter(pk=request.GET["voucher"], student=st).exclude(status="cancelled").first()
    if shown is None and newest is not None and newest.status == newest.Status.OPEN:
        shown = newest
    siblings, fv = _siblings(branch, st)
    slip = None
    if (request.GET.get("slip") or "").isdigit():
        slip = Payment.objects.filter(pk=request.GET["slip"], branch=branch).first()
    return render(
        request,
        "fees/record.html",
        {
            "back": _came_from(request),
            "student": st,
            "section": _class_of(st),
            "heads": heads,
            "rows": list(reversed(rows)),  # lead, 29 Dec 2026: the newest month on top
            "adv": list(reversed(adv)),
            "shown": shown,
            "shown_months": S.month_names(_months_of(shown)) if shown else "",
            "shown_wa": whatsapp_text_now(shown) if shown else "",
            "advance": advance,
            "more": advance < MAX_ADVANCE,
            "newest": newest,
            "balance": S.balance(st),
            "due": due,
            "siblings": siblings,
            "family_voucher": fv,
            "phone": reports.guardian_phones([st.id]).get(st.id),
            "can": can,
            "editing": f"{editing:%Y-%m}" if editing else "",
            "month_form": month_form,
            "pay_form": request.pay_form or _pay_form(branch, due),
            "history": _history(st),
            "slip": slip,
            "ticked": (
                set(request.POST.getlist("months"))
                if request.method == "POST"
                else ({f"{m:%Y-%m}" for m in _months_of(shown)} if shown and request.GET.get("voucher") else None)
            ),
            "popup": False,
        },
    )


def _here(st, advance=0, extra=""):
    url = reverse("fees:record", args=[st.id])
    query = "&".join(q for q in (f"advance={advance}" if advance else "", extra) if q)
    return f"{url}?{query}" if query else url


def _act(request, branch, st, rows, adv, newest, can, month_form, editing, advance):
    """Save one month, Receive or Make voucher. Months are always the oldest unpaid ones first (lead, 28 Dec 2026:
    no month can be skipped — December, then January, then February)."""
    go = request.POST.get("go")
    if go == "save_month":
        if not can["pay"] or month_form is None:
            raise PermissionDenied
        if not month_form.is_valid():
            return None
        try:
            changes = month_edit.save(st, editing, month_form.amounts(), request.user, month_form.cleaned_data["note"])
        except ValueError as exc:
            messages.error(request, str(exc))
            return redirect(_here(st, advance))
        if changes:
            if newest is not None:
                family.remake_for(S.latest_voucher(st), request.user)
            messages.success(request, _("%(m)s saved.") % {"m": f"{editing:%B %Y}"})
        return redirect(_here(st, advance))
    unpaid = rows + adv
    keys = [r["key"] for r in unpaid]
    ticked = [k for k in keys if k in set(request.POST.getlist("months"))]
    if not ticked:
        messages.error(request, _("Tick at least one month."))
        return None
    if ticked != keys[: len(ticked)]:
        messages.error(
            request, _("Take the oldest month first: a later month cannot be taken while an earlier one is left.")
        )
        return None
    new_months = [r["month"] for r in adv if r["key"] in ticked]
    if go == "receive":
        return _receive(request, branch, st, rows, ticked, new_months, newest, can, advance)
    if not can["generate"]:
        raise PermissionDenied
    voucher, error = _voucher_for(request, branch, st, rows, adv, ticked, newest)
    if voucher is None:
        messages.error(request, error)
        return None
    return redirect(_here(st, 0, f"voucher={voucher.id}"))


def _months_of(voucher):
    """The months a voucher asks for now (paid months left out)."""
    return [m for m, _a in card_for(voucher)["months"]]


def _voucher_for(request, branch, st, rows, adv, ticked, newest):
    """Lead (29 Dec 2026): the voucher for exactly the ticked months (the oldest ones). The open voucher is used when
    it asks for exactly these months; otherwise a new one is made (it replaces the open one). Returns (voucher,
    error)."""
    months = sorted(r["month"] for r in rows + adv if r["key"] in ticked)
    if (
        newest is not None
        and newest.status == newest.Status.OPEN
        and not any(r["key"] in ticked for r in adv)
        and _months_of(newest) == months
    ):
        return newest, ""
    session = _session()
    if session is None or not Enrolment.objects.filter(student=st, session=session).exists():
        return None, _("Place the student in a class for this session first.")
    voucher = S.issue_months(st, session, months, S.default_due_date(branch, months[0]), request.user)
    family.remake_for(voucher, request.user)
    messages.success(
        request,
        _("Voucher %(n)s made for %(m)s: Rs %(a)s.")
        % {"n": voucher.number, "m": S.month_names(months), "a": f"{voucher.payable:,.0f}"},
    )
    return voucher, ""


def adv_rows(request, st):
    try:
        advance = max(0, min(int(request.POST.get("advance") or 0), MAX_ADVANCE))
    except ValueError:
        advance = 0
    return _advance_rows(st, advance)


def _receive(request, branch, st, rows, ticked, new_months, newest, can, advance):
    """R106: receive the ticked months right here — always their whole amount (no part payment); a paid voucher
    cannot be paid again. A month part paid before keeps only what is left on it."""
    if not can["pay"]:
        raise PermissionDenied
    months = sorted(r["month"] for r in rows if r["key"] in ticked)
    usable = (
        newest is not None
        and newest.status == newest.Status.OPEN
        and not new_months
        and set(months) <= set(_months_of(newest))
    )
    if not usable:  # lead, 29 Dec 2026: the voucher for the ticked months is made first, then received
        if not can["generate"]:
            messages.error(request, _("Make the voucher for these months first."))
            return None
        newest, error = _voucher_for(request, branch, st, rows, adv_rows(request, st), ticked, newest)
        if newest is None:
            messages.error(request, error)
            return None
        heads, rows, _adv = _rows(st, 0)
    total = sum((r["left"] for r in rows if r["key"] in ticked), S.ZERO)
    data = request.POST.copy()
    data["amount"] = str(total)
    data.setlist("months", ticked)
    request.POST = data
    payment, form = _receive_post(request, branch, newest, None, None)
    if payment is None:
        request.pay_form = form
        for error in form.non_field_errors() if form is not None else []:
            messages.error(request, error)
        if form is not None and "amount" in form.errors:
            messages.error(request, form.errors["amount"][0])
        return None
    if _wants_slip(request) and not _print_on_receipt_printer(request, branch, payment):
        return redirect(_here(st, 0, f"slip={payment.id}"))
    return redirect(_here(st))


# --- Edit one month --------------------------------------------------------------------------------------------


class MonthForm(forms.Form):
    note = forms.CharField(required=False, max_length=200, label=_("Note (why changed)"))

    def __init__(self, *args, lines, can_fine, **kwargs):
        super().__init__(*args, **kwargs)
        self.lines = []
        for head, amount in lines:
            name = f"h_{head.id}"
            locked = head.kind == FeeHead.Kind.FINE and not can_fine
            self.fields[name] = forms.DecimalField(
                required=False,
                min_value=0,
                max_digits=12,
                decimal_places=0,
                initial=int(amount) if amount == int(amount) else amount,
                label=head.name,
                disabled=locked,
                widget=forms.NumberInput(attrs={"inputmode": "numeric", "min": "0", "step": "1", "class": "amt"}),
            )
            short = head.short_name if head.short_name and head.short_name.lower() not in head.name.lower() else ""
            self.lines.append({"head": head, "short": short, "field": self[name], "now": amount, "locked": locked})

    def amounts(self):
        out = {}
        for line in self.lines:
            if line["locked"] or line["field"].html_name not in self.data:
                continue  # a box that was not sent changes nothing; an emptied box takes the fee off
            value = self.cleaned_data.get(line["field"].name)
            out[line["head"].id] = value if value is not None else S.ZERO
        return out


@xframe_options_sameorigin
@login_required
def edit_month(request, student_id, month):
    """R103: one month's every fee, like the voucher; monthly fee locked; 0 takes a fee off; the late fine can be
    taken off or put back (Principal / Accountant). Save goes back to the Fee record."""
    branch = _branch(request, S.PAY_PERM)
    st = _student(branch, student_id)
    m = _month(month)
    if m is None:
        raise Http404
    if month_edit.is_paid(st, m):  # lead, 28 Dec 2026: a paid month is locked
        messages.error(request, _("%(m)s is paid, so it cannot be changed.") % {"m": f"{m:%B %Y}"})
        back = reverse("fees:record", args=[st.id]) + ("?popup=1" if _popup(request) else "")
        return redirect(back)
    can = _can(request, branch)
    lines = month_edit.month_lines(st, m)
    form = MonthForm(request.POST or None, lines=lines, can_fine=can["fine"])
    back = reverse("fees:record", args=[st.id]) + ("?popup=1" if _popup(request) else "")
    if request.method == "POST" and form.is_valid():
        try:
            changes = month_edit.save(st, m, form.amounts(), request.user, form.cleaned_data["note"])
        except ValueError as exc:
            form.add_error(None, str(exc))
        else:
            if changes:
                newest = S.latest_voucher(st)
                if newest is not None:
                    family.remake_for(newest, request.user)
                messages.success(request, _("%(m)s saved. The voucher shows the new amounts.") % {"m": f"{m:%B %Y}"})
            else:
                messages.info(request, _("Nothing was changed."))
            return _done(request, back, stay=back if _popup(request) else None)
    total = month_edit.monthly_fee(st, m) + sum((a for _h, a in lines), S.ZERO)
    return render(
        request,
        "fees/edit_month.html",
        {
            "student": st,
            "month": m,
            "form": form,
            "monthly": month_edit.monthly_fee(st, m),
            "total": total,
            "back": back,
            "can": can,
            "popup": _popup(request),
        },
    )

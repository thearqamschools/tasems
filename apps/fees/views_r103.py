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
from .models import FeeHead, add_months, month_start
from .views import _branch, _session, _student
from .views_r96 import _can, _class_of, _done, _popup, card_for, fee_record, whatsapp_text_now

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


def _rows(student, advance):
    """Every month of the record (oldest first) with what the table shows, then the advance months."""
    heads, record = fee_record(student)
    rows = []
    for r in sorted(record, key=lambda r: r["month"]):
        paid = r["left"] <= 0
        rows.append(
            {
                "month": r["month"],
                "key": f"{r['month']:%Y-%m}",
                "total": r["total"],
                "left": r["left"],
                "cells": r["cells"],
                "paid": paid,
                "part": not paid and r["left"] < r["total"],
                "paid_by": r["paid_by"],
                "vouchers": r["voucher_numbers"],
            }
        )
    adv = _advance_rows(student, advance)
    for a in adv:
        a["cells"] = [S.ZERO for _h in heads]
        if heads and heads[0].kind == FeeHead.Kind.MONTHLY:
            a["cells"][0] = a["total"]
        else:
            for i, h in enumerate(heads):
                if h.kind == FeeHead.Kind.MONTHLY:
                    a["cells"][i] = a["total"]
    return heads, rows, adv


@xframe_options_sameorigin
@login_required
def record(request, student_id):
    """The Fee record with everything for this student (R103). Without the right to receive or make vouchers it only
    shows."""
    branch = _branch(request)
    st = _student(branch, student_id)
    can = _can(request, branch)
    try:
        advance = max(0, min(int(request.GET.get("advance") or request.POST.get("advance") or 0), MAX_ADVANCE))
    except ValueError:
        advance = 0
    heads, rows, adv = _rows(st, advance)
    newest = S.latest_voucher(st)
    if request.method == "POST":
        result = _act(request, branch, st, rows, adv, newest, can)
        if result is not None:
            return result
    card = card_for(newest) if newest else None
    siblings = []
    if st.father_cnic:
        siblings = (
            type(st)
            .objects.filter(branch=branch, father_cnic=st.father_cnic, status=type(st).Status.ACTIVE)
            .exclude(pk=st.pk)
            .order_by("admission_date", "pk")
        )
    phone = reports.guardian_phones([st.id]).get(st.id)
    return render(
        request,
        "fees/record.html",
        {
            "student": st,
            "section": _class_of(st),
            "heads": heads,
            "rows": rows,
            "adv": adv,
            "advance": advance,
            "more": advance < MAX_ADVANCE,
            "card": card,
            "newest": newest,
            "balance": S.balance(st),
            "siblings": siblings,
            "phone": phone,
            "wa_text": whatsapp_text_now(newest) if newest else "",
            "can": can,
            "popup": _popup(request),
            "ticked": set(request.POST.getlist("months")) if request.method == "POST" else None,
        },
    )


def _act(request, branch, st, rows, adv, newest, can):
    """Receive or Make voucher for the ticked months. The months are always the oldest unpaid ones first (the money
    goes to the oldest month, as on Receive)."""
    unpaid = [r for r in rows if not r["paid"]] + adv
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
    here = reverse("fees:record", args=[st.id]) + ("?popup=1" if _popup(request) else "")
    if request.POST.get("go") == "receive":
        if not can["pay"]:
            raise PermissionDenied
        if new_months:
            messages.error(request, _("Make the voucher for the new months first, then receive."))
            return None
        if newest is None:
            messages.error(request, _("Make a voucher first."))
            return None
        query = "&".join(f"months={k}" for k in ticked)
        return redirect(f"{reverse('fees:index')}?q={newest.number}&{query}")
    if not can["generate"]:
        raise PermissionDenied
    if not new_months:
        if newest is not None:
            messages.info(
                request,
                _("These months are already on voucher %(n)s. Print it or send it on WhatsApp from the top.")
                % {"n": newest.number},
            )
        return redirect(here)
    session = _session()
    if session is None or not Enrolment.objects.filter(student=st, session=session).exists():
        messages.error(request, _("Place the student in a class for this session first."))
        return None
    first, last = new_months[0], new_months[-1]
    voucher = S.issue_voucher(st, session, first, last, S.default_due_date(branch, first), request.user)
    family.remake_for(voucher, request.user)
    messages.success(
        request,
        _("Voucher %(n)s made: %(m)s, with every earlier month still owed. Rs %(a)s payable.")
        % {"n": voucher.number, "m": S.month_names(new_months), "a": f"{voucher.payable:,.0f}"},
    )
    return redirect(here)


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

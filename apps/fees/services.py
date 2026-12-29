"""Fee rules (confirmed by the project lead, 16 Oct 2026 — DECISIONS D-033 to D-036):

* Monthly fee every month; annual charges once a year (April); summer vacation work in July
  when an amount is set; admission, re-admission and registration chosen on a voucher.
* Sibling fee: children with the same father's CNIC in the same branch — the first child
  (earliest admitted) pays the full monthly fee, every brother or sister pays the sibling amount.
* Special discounts apply only after the principal or a director approves them; a student gets
  either the sibling discount or the special discount on a head, whichever is larger.
* Due date: the branch's due day (10th). Vouchers made after that day are due the day they are made;
  the person generating can choose another date.
* Unpaid balance moves to the next voucher, and every voucher not paid in full by its due date
  adds the late fine (Rs 200) once.
"""

import datetime as dt
from collections import defaultdict
from decimal import Decimal

from django.db import transaction
from django.db.models import Q, Sum
from django.utils import timezone
from django.utils.translation import gettext as _

from apps.core.models import AuditEvent
from apps.people.models import Enrolment, Student

from .models import (
    BranchFeeSettings,
    Charge,
    Concession,
    FeeHead,
    FeeRate,
    Payment,
    PaymentAllocation,
    Voucher,
    VoucherCounter,
    month_start,
    months_between,
)

ZERO = Decimal("0")
VIEW_PERM = "fees.view_voucher"
DEFAULTERS_PERM = "fees.view_defaulters"
VOUCHER_PERM = "fees.add_voucher"
PAY_PERM = "fees.add_payment"
REVERSE_PERM = "fees.change_payment"
CANCEL_PERM = "fees.change_voucher"
CHARGE_PERM = "fees.add_charge"
CANCEL_CHARGE_PERM = "fees.change_charge"
CONCESSION_PERM = "fees.add_concession"
APPROVE_PERM = "fees.approve_concession"
ROYALTY_PERM = "fees.view_royalty"
ROYALTY_RECORD_PERM = "fees.add_royaltypayment"
FINE_PERM = "fees.remove_fine"  # R96-3 (lead, 23 Dec 2026): Principal and Accountant may take off a late fine


def default_due_date(branch, first_month, today=None):
    """The due day of the billing month; if that has already passed, today."""
    today = today or timezone.localdate()
    fee_settings = BranchFeeSettings.for_branch(branch)
    due = dt.date(first_month.year, first_month.month, fee_settings.due_day)
    return max(due, today)


# --- Amounts ---------------------------------------------------------------------------------


class RateBook:
    """All of a branch's fee amounts, loaded once."""

    def __init__(self, branch):
        self.rates = defaultdict(list)
        for rate in FeeRate.objects.filter(branch=branch).select_related("head"):
            self.rates[rate.head_id].append(rate)

    def rate(self, head, class_level_id, month):
        best = None
        for r in self.rates.get(head.id, []):
            if r.effective_from > month:
                continue
            if r.class_level_id not in (None, class_level_id):
                continue
            key = (r.class_level_id is not None, r.effective_from)
            if best is None or key > best[0]:
                best = (key, r)
        return best[1] if best else None

    def has_any(self, head):
        return bool(self.rates.get(head.id))

    def amounts(self, head, month):
        """{class level id (None = all classes): amount} in force in `month` (R100: shown on Generate vouchers)."""
        best = {}
        for r in self.rates.get(head.id, []):
            if r.effective_from <= month and (
                r.class_level_id not in best or r.effective_from > best[r.class_level_id].effective_from
            ):
                best[r.class_level_id] = r
        return {level: r.amount for level, r in best.items()}


class TypedRate:
    """R100: an amount typed on Generate vouchers for this run — the same for every class, no sibling amount."""

    sibling_amount = None

    def __init__(self, amount):
        self.amount = amount


def first_children(branch):
    """father's CNIC → id of the child who pays the full fee (earliest admitted active child)."""
    first = {}
    for sid, cnic in (
        Student.objects.filter(branch=branch, status=Student.Status.ACTIVE)
        .exclude(father_cnic="")
        .order_by("admission_date", "pk")
        .values_list("id", "father_cnic")
    ):
        first.setdefault(cnic, sid)
    return first


def is_sibling(student, firsts):
    return bool(student.father_cnic) and firsts.get(student.father_cnic, student.id) != student.id


def approved_concessions(student_ids):
    out = defaultdict(list)
    for c in Concession.objects.filter(student_id__in=student_ids, status=Concession.Status.APPROVED):
        out[c.student_id].append(c)
    return out


def price(head, rate, month, sibling, concessions):
    """(gross, discount, reason) for one head and month, or None if nothing is charged."""
    if rate is None or rate.amount <= 0:
        return None
    gross, discount, reason = rate.amount, ZERO, ""
    # An agreed fee (e.g. carried over from the previous software) replaces every other rule.
    agreed = next((c for c in concessions if c.head_id == head.id and c.kind == "fixed" and c.covers(month)), None)
    if agreed is not None:
        return gross, agreed.discount_on(gross), "Agreed fee"
    if sibling and rate.sibling_amount is not None and rate.sibling_amount < gross:
        discount, reason = gross - rate.sibling_amount, "Sibling"
    for c in concessions:
        if c.head_id == head.id and c.covers(month):
            off = c.discount_on(gross)
            if off > discount:
                discount, reason = off, f"Special discount: {c.reason}"[:120]
    return gross, discount, reason


def automatic_heads(month, heads):
    for head in heads:
        if head.kind == FeeHead.Kind.MONTHLY:
            yield head
        elif head.kind in (FeeHead.Kind.YEARLY, FeeHead.Kind.SEASONAL) and month.month in (head.charge_months or []):
            yield head


def heads_for(months, heads, chosen):
    """(head, month) pairs to charge. Without a choice: the monthly fee, plus yearly/seasonal fees in their
    months. With the ticked fees of "Generate vouchers": the monthly fee every month, a ticked yearly/seasonal
    fee in its months (or once, in the last month, when none of its months is included), other ticked fees once."""
    if chosen is None:
        return [(h, m) for m in months for h in automatic_heads(m, heads)]
    pairs = []
    for head in heads:
        if head.kind == FeeHead.Kind.MONTHLY:
            pairs += [(head, m) for m in months]
        elif head.id in chosen:
            own = [m for m in months if m.month in (head.charge_months or [])]
            pairs += [(head, m) for m in (own or [months[-1]])]
    return pairs


# --- Balances and allocation -----------------------------------------------------------------


def live_charges(student):
    return Charge.objects.filter(student=student, is_cancelled=False)


def live_payments(student):
    return Payment.objects.filter(student=student, is_reversed=False)


def balance(student):
    charged = live_charges(student).aggregate(t=Sum("amount"))["t"] or ZERO
    paid = live_payments(student).aggregate(t=Sum("amount"))["t"] or ZERO
    return charged - paid


def reallocate(student):
    """Matches payments to the oldest charges first. Safe to run any time."""
    PaymentAllocation.objects.filter(payment__student=student).delete()
    charges = list(live_charges(student).select_related("head").order_by("month", "head__sort_order", "pk"))
    payments = list(live_payments(student).order_by("paid_on", "pk"))
    rows, ci, left_on_charge = [], 0, None
    for p in payments:
        left = p.amount
        while left > 0 and ci < len(charges):
            charge = charges[ci]
            if left_on_charge is None:
                left_on_charge = charge.amount
            take = min(left, left_on_charge)
            if take > 0:
                rows.append(PaymentAllocation(branch_id=student.branch_id, payment=p, charge=charge, amount=take))
            left -= take
            left_on_charge -= take
            if left_on_charge <= 0:
                ci, left_on_charge = ci + 1, None
    PaymentAllocation.objects.bulk_create(rows)


def unpaid_charges(student):
    """Charges not yet fully paid, oldest first, with what is left on each."""
    out = []
    for c in live_charges(student).select_related("head").annotate(paid=Sum("allocations__amount")):
        left = c.amount - (c.paid or ZERO)
        if left > 0:
            out.append((c, left))
    out.sort(key=lambda x: (x[0].month, x[0].head.sort_order, x[0].pk))
    return out


def owed_upto(student, upto):
    """What is still owed for the months up to `upto` (lead, 29 Dec 2026: a voucher for only the oldest months)."""
    return sum((left for c, left in unpaid_charges(student) if c.month <= upto), ZERO)


def restate(student):
    """A voucher for only the oldest months keeps asking for exactly those months after a fee or fine changes."""
    v = latest_voucher(student)
    if v is not None and v.upto_month and v.status != Voucher.Status.CANCELLED:
        payable = owed_upto(student, v.upto_month)
        if payable != v.payable:
            v.payable = payable
            v.save(update_fields=["payable", "updated_at"])
    refresh_status(student)


def refresh_status(student):
    """The newest open voucher becomes Paid once nothing is owed; a reversal can reopen it."""
    latest = Voucher.objects.filter(student=student).exclude(status=Voucher.Status.CANCELLED).order_by("-pk").first()
    if latest is None:
        return
    owed = owed_upto(student, latest.upto_month) if latest.upto_month else balance(student)
    if owed <= 0 and latest.status == Voucher.Status.OPEN:
        latest.status = Voucher.Status.PAID
        latest.save(update_fields=["status", "updated_at"])
    elif owed > 0 and latest.status == Voucher.Status.PAID:
        latest.status = Voucher.Status.OPEN
        latest.save(update_fields=["status", "updated_at"])


# --- Late fines ------------------------------------------------------------------------------


def _was_late(voucher):
    """True if what this voucher asked for was not fully paid by its due date. What it asked for
    is everything billed on it and on the student's earlier vouchers."""
    if voucher.payable <= 0:
        return False
    billed = Charge.objects.filter(student_id=voucher.student_id, is_cancelled=False, voucher_id__lte=voucher.pk)
    if voucher.upto_month:  # a voucher for only the oldest months asks for those months only
        billed = billed.filter(month__lte=voucher.upto_month)
    charged = billed.aggregate(t=Sum("amount"))["t"] or ZERO
    paid = (
        Payment.objects.filter(student_id=voucher.student_id, is_reversed=False, paid_on__lte=voucher.due_on).aggregate(
            t=Sum("amount")
        )["t"]
        or ZERO
    )
    return charged - paid > 0


def pending_fines(student, as_of):
    """Vouchers due before `as_of`, not paid in full by their due date and not yet fined."""
    candidates = Voucher.objects.filter(
        student=student, due_on__lt=as_of, late_fine__gt=0, fine_charge__isnull=True
    ).exclude(status=Voucher.Status.CANCELLED)
    return [v for v in candidates.order_by("pk") if _was_late(v)]


def apply_late_fines(student, as_of, user):
    """Adds the late fine once for each voucher in `pending_fines`. Returns how many were added."""
    late = pending_fines(student, as_of)
    if not late:
        return 0
    fine_head = FeeHead.objects.get(code="fine")
    for v in late:
        Charge.objects.create(
            branch_id=student.branch_id,
            student=student,
            head=fine_head,
            month=v.last_month,
            gross=v.late_fine,
            amount=v.late_fine,
            source=Charge.Source.FINE,
            fine_for=v,
            note=f"Late payment of voucher {v.number}",
            created_by=user,
        )
    return len(late)


# --- Vouchers --------------------------------------------------------------------------------


def reserve_numbers(count):
    counter = VoucherCounter.objects.select_for_update().order_by("pk").first()
    if counter is None:
        counter = VoucherCounter.objects.create()
        counter = VoucherCounter.objects.select_for_update().get(pk=counter.pk)
    first = counter.next_number
    counter.next_number = first + count
    counter.save()
    return iter(range(first, first + count))


def enrolled_students(branch, session, section_ids=None, gender=None):
    """Active students placed in a section this session, with their section (only boys or girls if `gender`)."""
    qs = Enrolment.objects.filter(branch=branch, session=session, student__status=Student.Status.ACTIVE).select_related(
        "student", "section", "section__class_level"
    )
    if section_ids:
        qs = qs.filter(section_id__in=section_ids)
    if gender:
        qs = qs.filter(student__gender=gender)
    return qs.order_by("section__class_level__sort_order", "section__name", "roll_no", "student__first_name")


def _issue(
    student,
    section,
    months,
    due_on,
    user,
    numbers,
    book,
    heads,
    firsts,
    concessions,
    extras,
    fee_settings,
    chosen=None,
    amounts=None,
):
    """Creates one voucher. `extras` = [(head, gross, discount, reason, month, note)] chosen by staff;
    `chosen` = ids of the other fees ticked on "Generate vouchers" (None: the usual automatic fees)."""
    today = timezone.localdate()
    apply_late_fines(student, today, user)

    new = []
    level_id = section.class_level_id if section else None
    sibling = is_sibling(student, firsts)
    existing = set(
        live_charges(student).filter(source=Charge.Source.AUTO, month__in=months).values_list("head_id", "month")
    )
    for head, month in heads_for(months, heads, chosen):
        if (head.id, month) in existing:
            continue
        typed = (amounts or {}).get(head.id)
        rate = TypedRate(typed) if typed else book.rate(head, level_id, month)
        priced = price(head, rate, month, sibling, concessions)
        if priced:
            gross, discount, reason = priced
            new.append((head, month, gross, discount, reason, Charge.Source.AUTO, ""))
    for head, gross, discount, reason, month, note in extras:
        new.append((head, month, gross, discount, reason, Charge.Source.MANUAL, note))

    voucher = Voucher.objects.create(
        branch_id=student.branch_id,
        number=next(numbers),
        student=student,
        section=section,
        first_month=months[0],
        last_month=months[-1],
        issued_on=today,
        due_on=due_on,
        late_fine=fee_settings.late_fine,
        created_by=user,
    )
    Charge.objects.bulk_create(
        [
            Charge(
                branch_id=student.branch_id,
                student=student,
                head=head,
                month=month,
                gross=gross,
                discount=discount,
                amount=gross - discount,
                discount_reason=reason,
                source=source,
                note=note,
                voucher=voucher,
                created_by=user,
            )
            for head, month, gross, discount, reason, source, note in new
        ]
    )
    # Charges added since the last voucher (fines, hand-added items) are billed now as well.
    live_charges(student).filter(voucher__isnull=True).update(voucher=voucher)

    current = live_charges(student).filter(voucher=voucher).aggregate(t=Sum("amount"))["t"] or ZERO
    total = balance(student)
    voucher.current = current
    voucher.arrears = total - current
    voucher.payable = max(total, ZERO)
    voucher.status = Voucher.Status.OPEN if total > 0 else Voucher.Status.PAID
    voucher.save()
    Voucher.objects.filter(student=student, status=Voucher.Status.OPEN).exclude(pk=voucher.pk).update(
        status=Voucher.Status.SUPERSEDED
    )
    reallocate(student)
    return voucher


def covered(student_ids, months):
    """Students who already have a voucher for any of these months."""
    q = Q()
    for m in months:
        q |= Q(first_month__lte=m, last_month__gte=m)
    return set(
        Voucher.objects.filter(student_id__in=student_ids)
        .exclude(status=Voucher.Status.CANCELLED)
        .filter(q)
        .values_list("student_id", flat=True)
    )


@transaction.atomic
def generate_vouchers(
    branch, session, first_month, last_month, due_on, user, section_ids=None, chosen=None, gender=None, amounts=None
):
    """Monthly vouchers for every active student of the branch (or of the chosen sections).
    Students who already have a voucher for one of these months are skipped."""
    months = months_between(first_month, last_month)
    enrolments = list(enrolled_students(branch, session, section_ids, gender))
    done = covered([e.student_id for e in enrolments], months)
    todo = [e for e in enrolments if e.student_id not in done]
    numbers = reserve_numbers(len(todo))
    book, heads, firsts = RateBook(branch), list(FeeHead.objects.filter(is_active=True)), first_children(branch)
    concessions = approved_concessions([e.student_id for e in todo])
    fee_settings = BranchFeeSettings.for_branch(branch)
    vouchers = [
        _issue(
            e.student,
            e.section,
            months,
            due_on,
            user,
            numbers,
            book,
            heads,
            firsts,
            concessions[e.student_id],
            [],
            fee_settings,
            chosen,
            amounts,
        )
        for e in todo
    ]
    if vouchers:
        AuditEvent.objects.create(
            actor=user,
            action=AuditEvent.Action.CREATE,
            model_label="fees.Voucher",
            object_id=f"batch:{first_month:%Y-%m}",
            object_repr=f"{len(vouchers)} vouchers {first_month:%b %Y}–{last_month:%b %Y}",
            branch_id=branch.id,
            changes={
                "numbers": f"{vouchers[0].number}–{vouchers[-1].number}",
                "due_on": str(due_on),
                "sections": section_ids or "all",
                "gender": gender or "all",
                "other_fees": sorted(chosen) if chosen is not None else "automatic",
                "typed_amounts": {str(k): str(v) for k, v in (amounts or {}).items()},
            },
        )
    return {"created": vouchers, "skipped": len(done)}


@transaction.atomic
def issue_voucher(student, session, first_month, last_month, due_on, user, extras=()):
    """One student's voucher, e.g. at admission or for several months paid together."""
    enrolment = Enrolment.objects.filter(student=student, session=session).select_related("section").first()
    section = enrolment.section if enrolment else None
    branch = student.branch
    voucher = _issue(
        student,
        section,
        months_between(first_month, last_month),
        due_on,
        user,
        reserve_numbers(1),
        RateBook(branch),
        list(FeeHead.objects.filter(is_active=True)),
        first_children(branch),
        approved_concessions([student.id])[student.id],
        list(extras),
        BranchFeeSettings.for_branch(branch),
    )
    return voucher


@transaction.atomic
def issue_months(student, session, months, due_on, user):
    """Lead (29 Dec 2026): a voucher for exactly the months chosen on the fee page — always the oldest unpaid months
    (no month skipped), never a paid one. Months not billed yet (advance) are billed on it as usual; when later
    months stay owed, the voucher asks only for the chosen ones (`upto_month`). The student's earlier open voucher is
    replaced (Carried to a newer voucher), so nothing can be asked twice."""
    months = sorted(months)
    apply_late_fines(student, timezone.localdate(), user)
    billed = {c.month for c in live_charges(student).filter(head__kind=FeeHead.Kind.MONTHLY)}
    new = [m for m in months if m not in billed]
    if new:
        voucher = issue_voucher(student, session, new[0], new[-1], due_on, user)
        if voucher.first_month != months[0]:
            voucher.first_month = months[0]
            voucher.save(update_fields=["first_month", "updated_at"])
        return voucher
    upto = months[-1]
    later = any(c.month > upto for c, _left in unpaid_charges(student))
    enrolment = Enrolment.objects.filter(student=student, session=session).select_related("section").first()
    voucher = Voucher.objects.create(
        branch_id=student.branch_id,
        number=next(reserve_numbers(1)),
        student=student,
        section=enrolment.section if enrolment else None,
        first_month=months[0],
        last_month=upto,
        issued_on=timezone.localdate(),
        due_on=due_on,
        late_fine=BranchFeeSettings.for_branch(student.branch).late_fine,
        created_by=user,
        upto_month=upto if later else None,
    )
    live_charges(student).filter(voucher__isnull=True, month__lte=upto).update(voucher=voucher)
    current = live_charges(student).filter(voucher=voucher).aggregate(t=Sum("amount"))["t"] or ZERO
    payable = owed_upto(student, upto) if later else balance(student)
    voucher.current, voucher.arrears, voucher.payable = current, max(payable - current, ZERO), max(payable, ZERO)
    voucher.status = Voucher.Status.OPEN if payable > 0 else Voucher.Status.PAID
    voucher.save()
    Voucher.objects.filter(student=student, status=Voucher.Status.OPEN).exclude(pk=voucher.pk).update(
        status=Voucher.Status.SUPERSEDED
    )
    reallocate(student)
    return voucher


def one_time_price(student, head, class_level_id, month):
    """Suggested amount for a head chosen by hand (admission, registration, annual …)."""
    rate = RateBook(student.branch).rate(head, class_level_id, month)
    return rate.amount if rate else ZERO


@transaction.atomic
def cancel_voucher(voucher, user, reason):
    if voucher.payments.filter(is_reversed=False).exists():
        raise ValueError(_("A voucher with payments cannot be cancelled; reverse the payments first."))
    if voucher.status == Voucher.Status.CANCELLED:
        return
    later = Voucher.objects.filter(student=voucher.student, pk__gt=voucher.pk).exclude(status=Voucher.Status.CANCELLED)
    if later.exists():
        raise ValueError(_("Only the student's newest voucher can be cancelled."))
    voucher.charges.filter(is_cancelled=False).exclude(source=Charge.Source.FINE).update(
        is_cancelled=True, cancelled_by=user, cancel_reason=f"Voucher {voucher.number} cancelled: {reason}"[:200]
    )
    # Fines and charges from earlier months go back to being unbilled, for the next voucher.
    voucher.charges.filter(is_cancelled=False).update(voucher=None)
    voucher.status, voucher.cancel_reason = Voucher.Status.CANCELLED, reason[:200]
    voucher.save()
    previous = Voucher.objects.filter(student=voucher.student, status=Voucher.Status.SUPERSEDED).order_by("-pk").first()
    if previous:
        previous.status = Voucher.Status.OPEN
        previous.save(update_fields=["status", "updated_at"])
    reallocate(voucher.student)
    refresh_status(voucher.student)
    AuditEvent.objects.create(
        actor=user,
        action=AuditEvent.Action.UPDATE,
        model_label="fees.Voucher",
        object_id=str(voucher.pk),
        object_repr=str(voucher)[:255],
        branch_id=voucher.branch_id,
        changes={"status": {"from": "open", "to": "cancelled"}, "reason": reason},
    )


@transaction.atomic
def add_charge(student, head, month, gross, user, note="", discount=ZERO, reason=""):
    """A hand-added charge (e.g. Others, Gen. Exp.). It appears on the next voucher."""
    charge = Charge.objects.create(
        branch_id=student.branch_id,
        student=student,
        head=head,
        month=month_start(month),
        gross=gross,
        discount=discount,
        amount=gross - discount,
        discount_reason=reason,
        source=Charge.Source.MANUAL,
        note=note,
        created_by=user,
    )
    reallocate(student)
    refresh_status(student)
    AuditEvent.objects.create(
        actor=user,
        action=AuditEvent.Action.CREATE,
        model_label="fees.Charge",
        object_id=str(charge.pk),
        object_repr=f"{student} — {charge}"[:255],
        branch_id=student.branch_id,
        changes={"amount": str(charge.amount), "note": note},
    )
    return charge


@transaction.atomic
def cancel_charge(charge, user, reason):
    charge.is_cancelled, charge.cancelled_by, charge.cancel_reason = True, user, reason[:200]
    charge.save()
    reallocate(charge.student)
    refresh_status(charge.student)
    AuditEvent.objects.create(
        actor=user,
        action=AuditEvent.Action.UPDATE,
        model_label="fees.Charge",
        object_id=str(charge.pk),
        object_repr=f"{charge.student} — {charge}"[:255],
        branch_id=charge.branch_id,
        changes={"is_cancelled": {"from": False, "to": True}, "reason": reason},
    )


LOCKED_KINDS = (FeeHead.Kind.MONTHLY, FeeHead.Kind.FINE)


def editable_heads():
    """Fees the receiver may change or add on a voucher; the monthly fee and the late fine are fixed."""
    return FeeHead.objects.filter(is_active=True).exclude(kind__in=LOCKED_KINDS)


def latest_voucher(student):
    return Voucher.objects.filter(student=student).exclude(status=Voucher.Status.CANCELLED).order_by("-pk").first()


@transaction.atomic
def edit_voucher(voucher, amounts, additions, user, note=""):
    """While receiving: change the other fees on the student's newest voucher, keeping its Voucher ID.
    `amounts` = {charge_id: new amount} (0 removes it); `additions` = [(head, amount)]."""
    if voucher.status == Voucher.Status.CANCELLED or latest_voucher(voucher.student) != voucher:
        raise ValueError(_("Only the student's newest voucher can be changed."))
    student, delta, changes = voucher.student, ZERO, []
    charges = {c.id: c for c in voucher.charges.filter(is_cancelled=False).select_related("head")}
    for charge_id, new in amounts.items():
        charge = charges.get(charge_id)
        if charge is None:
            raise ValueError("Charge is not on this voucher.")
        if charge.head.kind in LOCKED_KINDS or charge.source == Charge.Source.FINE:
            raise ValueError(_("The monthly fee and the late fine cannot be changed."))
        if new == charge.amount:
            continue
        changes.append(
            {"fee": charge.head.name, "month": f"{charge.month:%Y-%m}", "from": str(charge.amount), "to": str(new)}
        )
        delta += new - charge.amount
        if new <= 0:
            charge.is_cancelled, charge.cancelled_by = True, user
            charge.cancel_reason = (f"Removed while receiving voucher {voucher.number}. {note}").strip()[:200]
        else:
            charge.gross, charge.amount = new + charge.discount, new
        charge.save()
    for head, amount in additions:
        if head.kind in LOCKED_KINDS:
            raise ValueError(_("The monthly fee and the late fine cannot be changed."))
        if amount <= 0:
            continue
        Charge.objects.create(
            branch_id=student.branch_id,
            student=student,
            head=head,
            month=voucher.last_month,
            gross=amount,
            amount=amount,
            source=Charge.Source.MANUAL,
            note=note[:200],
            voucher=voucher,
            created_by=user,
        )
        changes.append({"fee": head.name, "month": f"{voucher.last_month:%Y-%m}", "from": "0", "to": str(amount)})
        delta += amount
    if not changes:
        return []
    voucher.current += delta
    voucher.payable = max(voucher.payable + delta, ZERO)
    voucher.save(update_fields=["current", "payable", "updated_at"])
    reallocate(student)
    restate(student)
    AuditEvent.objects.create(
        actor=user,
        action=AuditEvent.Action.UPDATE,
        model_label="fees.Voucher",
        object_id=str(voucher.pk),
        object_repr=str(voucher)[:255],
        branch_id=voucher.branch_id,
        changes={"fees_changed": changes, "note": note},
    )
    return changes


def fines_due(student, as_of=None):
    """Late fines that today's amount for this student includes: fines already added and not yet paid, and fines
    the system would add when the payment is saved (pending_fines). [(label, amount)]"""
    as_of = as_of or timezone.localdate()
    added = [(c, left) for c, left in unpaid_charges(student) if c.source == Charge.Source.FINE]
    pending = pending_fines(student, as_of)
    return added, pending


@transaction.atomic
def fine_key(item):
    """The key of one fine owed today: "c<charge id>" for a fine already added, "v<voucher id>" for one not added
    yet (pending). The Edit pop-up sends these keys for the fines ticked off."""
    return f"c{item.pk}" if isinstance(item, Charge) else f"v{item.pk}"


def remove_fines(student, user, reason, as_of=None, only=None):
    """R96-3: takes off the late fines the student owes today (with `only`, a set of fine_key()s: just those; lead,
    23 Dec 2026: Remove fine in Edit takes off that month's fine only). A fine already added is cancelled;
    a fine not added yet (it comes with the payment) is recorded as added and cancelled at once, so it is never
    added for that voucher. The monthly fee and every other fee stay as they are. Returns the amount taken off."""
    reason = (reason or "").strip()  # lead, 23 Dec 2026: no reason is asked; the audit log keeps who, when, how much
    added, pending = fines_due(student, as_of)
    if only is not None:
        added = [(c, left) for c, left in added if fine_key(c) in only]
        pending = [v for v in pending if fine_key(v) in only]
    if not added and not pending:
        return ZERO
    note = (f"Fine removed: {reason}" if reason else "Fine removed:")[:200]
    removed, lines = ZERO, []
    for charge, _left in added:
        charge.is_cancelled, charge.cancelled_by, charge.cancel_reason = True, user, note
        charge.save(update_fields=["is_cancelled", "cancelled_by", "cancel_reason", "updated_at"])
        take_fine_off_vouchers(charge)
        removed += charge.amount
        lines.append({"month": f"{charge.month:%Y-%m}", "amount": str(charge.amount), "was": "added"})
    if pending:
        fine_head = FeeHead.objects.get(code="fine")
        for v in pending:
            Charge.objects.create(
                branch_id=student.branch_id,
                student=student,
                head=fine_head,
                month=v.last_month,
                gross=v.late_fine,
                amount=v.late_fine,
                source=Charge.Source.FINE,
                fine_for=v,
                note=f"Late payment of voucher {v.number}",
                created_by=user,
                is_cancelled=True,
                cancelled_by=user,
                cancel_reason=note,
            )
            removed += v.late_fine
            lines.append({"month": f"{v.last_month:%Y-%m}", "amount": str(v.late_fine), "was": "not added yet"})
            Voucher.objects.filter(pk=v.pk).update(late_fine=ZERO)  # the voucher no longer shows the surcharge
    reallocate(student)
    restate(student)
    voucher = latest_voucher(student)
    AuditEvent.objects.create(
        actor=user,
        action=AuditEvent.Action.UPDATE,
        model_label="fees.Voucher" if voucher else "people.Student",
        object_id=str(voucher.pk if voucher else student.pk),
        object_repr=(str(voucher) if voucher else str(student))[:255],
        branch_id=student.branch_id,
        changes={"fine_removed": lines, "total": str(removed), "reason": reason},
    )
    return removed


def take_fine_off_vouchers(charge):
    """R96 fix (lead, 23 Dec 2026: "fine nikala, payable change nahi hui"): a removed fine that was already billed
    comes off the Payable of the voucher that billed it and of every later voucher of the student (they carry it as
    an earlier month); the voucher the fine was for no longer shows the surcharge."""
    if charge.voucher_id:
        for v in Voucher.objects.filter(student_id=charge.student_id, pk__gte=charge.voucher_id).exclude(
            status=Voucher.Status.CANCELLED
        ):
            if v.pk == charge.voucher_id:
                v.current = max(v.current - charge.amount, ZERO)
            else:
                v.arrears = max(v.arrears - charge.amount, ZERO)
            v.payable = max(v.payable - charge.amount, ZERO)
            v.save(update_fields=["current", "arrears", "payable", "updated_at"])
    if charge.fine_for_id:
        Voucher.objects.filter(pk=charge.fine_for_id).update(late_fine=ZERO)


def month_names(months):
    """R96-9: "Oct, Nov, Dec 2026" — the months by name, the year once for each run of months in the same year."""
    months = sorted(set(months))
    if not months:
        return ""
    parts, year, run = [], months[0].year, []
    for m in months:
        if m.year != year:
            parts.append(", ".join(run) + f" {year}")
            year, run = m.year, []
        run.append(f"{m:%b}")
    parts.append(", ".join(run) + f" {year}")
    return ", ".join(parts)


def unpaid_months(student):
    """The months the student still owes something for, oldest first."""
    return sorted({c.month for c, _left in unpaid_charges(student)})


# --- Payments --------------------------------------------------------------------------------


def amount_due_now(voucher, on_date=None):
    """What the parent should pay today against this voucher: the student's whole balance,
    plus the voucher's late fine if it is past due and not yet added."""
    on_date = on_date or timezone.localdate()
    late = pending_fines(voucher.student, on_date)
    if voucher.upto_month:  # lead, 29 Dec 2026: only the months this voucher is for
        fine = sum((v.late_fine for v in late if v.last_month <= voucher.upto_month), ZERO)
        return max(owed_upto(voucher.student, voucher.upto_month) + fine, ZERO), fine
    fine = sum((v.late_fine for v in late), ZERO)
    return max(balance(voucher.student) + fine, ZERO), fine


@transaction.atomic
def record_payment(
    student,
    amount,
    paid_on,
    method,
    user,
    voucher=None,
    reference="",
    note="",
    bank=None,
    attachment=None,
    family_voucher=None,
):
    if voucher is not None and voucher.student_id != student.id:
        raise ValueError("Voucher belongs to another student.")
    if bank is not None and bank.branch_id != student.branch_id:
        raise ValueError("Bank belongs to another branch.")
    payment = Payment(
        branch_id=student.branch_id,
        student=student,
        voucher=voucher,
        amount=amount,
        paid_on=paid_on,
        method=method,
        bank=bank,
        reference=reference,
        note=note,
        received_by=user,
        family_voucher=family_voucher,
    )
    if attachment:
        payment.attachment = attachment
    payment.save()
    # A late payment brings its fine with it (one fine per voucher).
    apply_late_fines(student, paid_on, user)
    reallocate(student)
    refresh_status(student)
    return payment


@transaction.atomic
def reverse_payment(payment, user, reason):
    if payment.is_reversed:
        return
    payment.is_reversed = True
    payment.reversed_by = user
    payment.reversed_at = timezone.now()
    payment.reverse_reason = reason[:200]
    payment.save()
    reallocate(payment.student)
    refresh_status(payment.student)


# --- Special discounts -----------------------------------------------------------------------


@transaction.atomic
def set_agreed_fee(student, amount, user, session=None):
    """Records a student's agreed monthly fee (e.g. from the previous software) as an approved
    'agreed fee' on the monthly fee head. It replaces the sibling rule for this student."""
    tuition = FeeHead.objects.get(code="tuition")
    start = session.starts_on if session else month_start(timezone.localdate())
    Concession.objects.filter(student=student, head=tuition, kind="fixed", status=Concession.Status.APPROVED).update(
        status=Concession.Status.ENDED
    )
    return Concession.objects.create(
        branch_id=student.branch_id,
        student=student,
        head=tuition,
        kind="fixed",
        value=amount,
        starts_on=start,
        reason="Monthly fee from the previous software",
        status=Concession.Status.APPROVED,
        requested_by=user,
        decided_by=user,
        decided_at=timezone.now(),
    )


@transaction.atomic
def discount_at_admission(student, discount_type, user):
    """The discount chosen on the admission form, on the monthly fee from the admission month.
    It applies at once unless head office marked that discount as needing approval."""
    approved = not discount_type.needs_approval
    return Concession.objects.create(
        branch_id=student.branch_id,
        student=student,
        head=FeeHead.objects.get(code="tuition"),
        kind=Concession.Kind.PERCENT,
        value=discount_type.percent,
        starts_on=month_start(student.admission_date),
        reason=discount_type.name,
        discount_type=discount_type,
        status=Concession.Status.APPROVED if approved else Concession.Status.PENDING,
        requested_by=user,
        decided_by=user if approved else None,
        decided_at=timezone.now() if approved else None,
    )


def decide_concession(concession, user, approve):
    concession.status = Concession.Status.APPROVED if approve else Concession.Status.REJECTED
    concession.decided_by = user
    concession.decided_at = timezone.now()
    concession.save()

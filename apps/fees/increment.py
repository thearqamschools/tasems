"""R98: the annual increment of the monthly fee.

Every January the school raises the monthly fee by one amount for the whole branch (e.g. Rs 200). TASEMS asks for it
when January's vouchers are generated, once a year per branch:

- every class's monthly fee amount (and its sibling amount) gets a new amount from 1 January, so earlier months
  (November and December arrears) keep the old fee and new admissions pay the new one;
- an "agreed fee" goes up by the same amount from January; a fee of 0 (free) stays 0;
- January (and later) monthly fees already billed but not paid at all are priced again with the new fee;
  months already paid, even in part, stay as they are (the increment then starts with the next month);
- it can be undone until a January (or later) monthly fee has been paid.
"""

import datetime as dt
from decimal import Decimal

from django.db import transaction
from django.db.models import Sum
from django.utils import timezone

from apps.core.models import AuditEvent

from . import services as S
from .models import AnnualIncrement, Charge, Concession, FeeHead, FeeRate, Voucher

ZERO = Decimal("0")


def tuition():
    return FeeHead.objects.get(code="tuition")


def january(year):
    return dt.date(year, 1, 1)


def year_to_ask(months):
    """The year whose increment must be decided before these months are billed (None: no January among them)."""
    for m in months:
        if m.month == 1:
            return m.year
    return None


def decided(branch, year):
    return AnnualIncrement.objects.filter(branch=branch, year=year, undone_at__isnull=True).first()


def _rates_in_force(branch, head, month):
    """For each class (None = all classes) the monthly fee amount in force in `month`."""
    best = {}
    for r in FeeRate.objects.filter(branch=branch, head=head, effective_from__lte=month):
        cur = best.get(r.class_level_id)
        if cur is None or r.effective_from > cur.effective_from:
            best[r.class_level_id] = r
    return best


def _agreed_fees(branch, head, month):
    return [
        c
        for c in Concession.objects.filter(
            branch=branch, head=head, kind=Concession.Kind.FIXED, status=Concession.Status.APPROVED
        ).select_related("student")
        if c.covers(month) and c.value > 0
    ]


def _unpaid_monthly(branch, head, month):
    """Live monthly-fee lines for `month` onwards that no payment has touched."""
    return list(
        Charge.objects.filter(branch=branch, head=head, month__gte=month, source=Charge.Source.AUTO, is_cancelled=False)
        .annotate(paid=Sum("allocations__amount"))
        .filter(paid__isnull=True)
        .select_related("student", "voucher", "voucher__section")
    )


def _paid_monthly_exists(branch, head, month):
    return Charge.objects.filter(
        branch=branch,
        head=head,
        month__gte=month,
        source=Charge.Source.AUTO,
        is_cancelled=False,
        allocations__isnull=False,
    ).exists()


def preview(branch, session, year, amount):
    """What the increment would do, without saving anything."""
    head, jan = tuition(), january(year)
    before = _rates_in_force(branch, head, dt.date(year - 1, 12, 1))
    classes = []
    for r in sorted(before.values(), key=lambda r: r.class_level.sort_order if r.class_level else -1):
        if r.amount <= 0:
            continue
        classes.append(
            {
                "name": r.class_level.name if r.class_level else "All classes",
                "now": r.amount,
                "new": r.amount + amount,
                "sibling_now": r.sibling_amount,
                "sibling_new": (r.sibling_amount + amount) if r.sibling_amount is not None else None,
            }
        )
    # Every active student's monthly fee for January, before and after.
    enrolments = list(S.enrolled_students(branch, session)) if session else []
    firsts = S.first_children(branch)
    concessions = S.approved_concessions([e.student_id for e in enrolments])
    book = S.RateBook(branch)
    now_total = new_total = ZERO
    raised = free = 0
    for e in enrolments:
        rate = book.rate(head, e.section.class_level_id, jan)
        sib = S.is_sibling(e.student, firsts)
        cs = concessions[e.student_id]
        old = _net(head, rate, jan, sib, cs)
        new = _net(head, _raised(rate, amount), jan, sib, _raised_agreed(cs, head, jan, amount))
        now_total += old
        new_total += new
        if new > old:
            raised += 1
        elif old == 0:
            free += 1
    unpaid = _unpaid_monthly(branch, head, jan)
    jan_vouchers = Voucher.objects.filter(branch=branch, first_month__lte=jan, last_month__gte=jan).exclude(
        status=Voucher.Status.CANCELLED
    )
    return {
        "year": year,
        "amount": amount,
        "classes": classes,
        "students": len(enrolments),
        "raised": raised,
        "free": free,
        "now_total": now_total,
        "new_total": new_total,
        "vouchers_existing": jan_vouchers.values("student_id").distinct().count(),
        "vouchers_remade": len({c.voucher_id for c in unpaid if c.voucher_id}),
    }


class _Rate:
    def __init__(self, amount, sibling_amount):
        self.amount, self.sibling_amount = amount, sibling_amount


def _raised(rate, amount):
    if rate is None or rate.amount <= 0:
        return rate
    sib = rate.sibling_amount + amount if rate.sibling_amount is not None else None
    return _Rate(rate.amount + amount, sib)


class _Agreed:
    def __init__(self, c, value):
        self.head_id, self.kind, self.value, self._c = c.head_id, c.kind, value, c

    def covers(self, month):
        return self._c.covers(month)

    def discount_on(self, gross):
        return max(gross - self.value, ZERO)


def _raised_agreed(concessions, head, month, amount):
    out = []
    for c in concessions:
        if c.head_id == head.id and c.kind == Concession.Kind.FIXED and c.covers(month) and c.value > 0:
            out.append(_Agreed(c, c.value + amount))
        else:
            out.append(c)
    return out


def _net(head, rate, month, sibling, concessions):
    priced = S.price(head, rate, month, sibling, concessions)
    return (priced[0] - priced[1]) if priced else ZERO


def _shift_vouchers(charge, delta):
    """A line of `charge.voucher` changed by `delta`: its own voucher's current and every later voucher's
    arrears (and the payable of all of them) follow, as when a fine is removed (R96-18)."""
    if not charge.voucher_id or not delta:
        return
    for v in Voucher.objects.filter(student_id=charge.student_id, pk__gte=charge.voucher_id).exclude(
        status=Voucher.Status.CANCELLED
    ):
        if v.pk == charge.voucher_id:
            v.current += delta
        else:
            v.arrears += delta
        v.payable = max(v.payable + delta, ZERO)
        v.save(update_fields=["current", "arrears", "payable", "updated_at"])


def _reprice(branch, head, jan, user):
    """Prices every unpaid January-or-later monthly fee line again with the fee amounts now in force.
    Returns [(charge id, old gross, old discount, old reason)] for the lines that changed."""
    book = S.RateBook(branch)
    firsts = S.first_children(branch)
    lines = _unpaid_monthly(branch, head, jan)
    concessions = S.approved_concessions({c.student_id for c in lines})
    changed, students = [], {}
    for c in lines:
        level_id = c.voucher.section.class_level_id if c.voucher and c.voucher.section_id else None
        if level_id is None:
            enrol = c.student.enrolments.select_related("section").order_by("-session__starts_on").first()
            level_id = enrol.section.class_level_id if enrol else None
        priced = S.price(
            head,
            book.rate(head, level_id, c.month),
            c.month,
            S.is_sibling(c.student, firsts),
            concessions[c.student_id],
        )
        if not priced:
            continue
        gross, discount, reason = priced
        if gross == c.gross and discount == c.discount:
            continue
        changed.append([c.pk, str(c.gross), str(c.discount), c.discount_reason])
        delta = (gross - discount) - c.amount
        c.gross, c.discount, c.amount, c.discount_reason = gross, discount, gross - discount, reason
        c.save(update_fields=["gross", "discount", "amount", "discount_reason", "updated_at"])
        _shift_vouchers(c, delta)
        students[c.student_id] = c.student
    _settle(students.values(), user)
    return changed


def _settle(students, user):
    """Payments are matched again, voucher states follow, and the family vouchers of the months touched are remade."""
    from . import family  # noqa: PLC0415

    months = {}
    for st in students:
        S.reallocate(st)
        S.refresh_status(st)
        latest = Voucher.objects.filter(student=st).exclude(status=Voucher.Status.CANCELLED).order_by("-pk").first()
        if latest is not None:
            months.setdefault((latest.branch_id, latest.first_month), latest)
    for v in months.values():
        family.remake_for(v, user)


@transaction.atomic
def apply(branch, year, amount, user):
    """Records the year's increment (0 = none this year) and raises the fee from 1 January."""
    if decided(branch, year):
        raise ValueError("The annual increment for this year is already decided.")
    amount = Decimal(amount)
    changes = {"rates": [], "agreed": [], "lines": []}
    if amount > 0:
        head, jan = tuition(), january(year)
        for level_id, r in _rates_in_force(branch, head, dt.date(year - 1, 12, 1)).items():
            if r.amount <= 0:
                continue
            sib = r.sibling_amount + amount if r.sibling_amount is not None else None
            existing = FeeRate.objects.filter(branch=branch, head=head, class_level_id=level_id, effective_from=jan)
            existing = existing.first()
            if existing:  # someone already set January's amount by hand: raise it, keep the old to undo
                changes["rates"].append(
                    {"id": existing.pk, "amount": str(existing.amount), "sibling": _s(existing.sibling_amount)}
                )
                existing.amount += amount
                if existing.sibling_amount is not None:
                    existing.sibling_amount += amount
                existing.save()
            else:
                new = FeeRate.objects.create(
                    branch=branch,
                    head=head,
                    class_level_id=level_id,
                    amount=r.amount + amount,
                    sibling_amount=sib,
                    effective_from=jan,
                )
                changes["rates"].append({"id": new.pk, "created": True})
        dec31 = dt.date(year - 1, 12, 31)
        for c in _agreed_fees(branch, head, jan):
            if c.starts_on >= jan:  # starts in January or later: raise it in place
                changes["agreed"].append({"id": c.pk, "value": str(c.value)})
                c.value += amount
                c.save(update_fields=["value", "updated_at"])
                continue
            new = Concession.objects.create(
                branch=branch,
                student=c.student,
                head=c.head,
                kind=c.kind,
                value=c.value + amount,
                starts_on=jan,
                ends_on=c.ends_on,
                reason=c.reason,
                status=c.status,
                requested_by=user,
                decided_by=user,
                decided_at=timezone.now(),
                discount_type=c.discount_type,
            )
            changes["agreed"].append({"id": c.pk, "ends_on": _s(c.ends_on), "new": new.pk})
            c.ends_on = dec31
            c.save(update_fields=["ends_on", "updated_at"])
        changes["lines"] = _reprice(branch, head, jan, user)
    inc = AnnualIncrement.objects.create(branch=branch, year=year, amount=amount, changes=changes, applied_by=user)
    AuditEvent.objects.create(
        actor=user,
        action=AuditEvent.Action.CREATE,
        model_label="fees.AnnualIncrement",
        object_id=str(inc.pk),
        object_repr=f"Annual increment {year}: Rs {amount}",
        branch_id=branch.id,
        changes={
            "fee_amounts": len(changes["rates"]),
            "agreed_fees": len(changes["agreed"]),
            "voucher_lines": len(changes["lines"]),
        },
    )
    return inc


def _s(v):
    return None if v is None else str(v)


def _money(v):
    return None if v is None else Decimal(v)


def _date(v):
    return None if v is None else dt.date.fromisoformat(v)


def can_undo(inc):
    """Undo is possible until a January-or-later monthly fee has been paid (fully or in part)."""
    if inc.undone_at or inc.amount <= 0:
        return inc.undone_at is None
    return not _paid_monthly_exists(inc.branch, tuition(), january(inc.year))


@transaction.atomic
def undo(inc, user):
    inc = AnnualIncrement.objects.select_for_update().get(pk=inc.pk)
    if not can_undo(inc):
        raise ValueError("A January fee has already been paid, so the increment can no longer be undone.")
    ch = inc.changes or {}
    for r in ch.get("rates", []):
        if r.get("created"):
            FeeRate.objects.filter(pk=r["id"]).delete()
        else:
            FeeRate.objects.filter(pk=r["id"]).update(amount=Decimal(r["amount"]), sibling_amount=_money(r["sibling"]))
    for a in ch.get("agreed", []):
        if "new" in a:
            Concession.objects.filter(pk=a["new"]).update(status=Concession.Status.ENDED)
            Concession.objects.filter(pk=a["id"]).update(ends_on=_date(a["ends_on"]))
        else:
            Concession.objects.filter(pk=a["id"]).update(value=Decimal(a["value"]))
    if inc.amount > 0:
        _reprice(inc.branch, tuition(), january(inc.year), user)
    inc.undone_at, inc.undone_by = timezone.now(), user
    inc.save(update_fields=["undone_at", "undone_by", "updated_at"])
    AuditEvent.objects.create(
        actor=user,
        action=AuditEvent.Action.UPDATE,
        model_label="fees.AnnualIncrement",
        object_id=str(inc.pk),
        object_repr=f"Annual increment {inc.year} undone",
        branch_id=inc.branch_id,
        changes={"amount": str(inc.amount)},
    )
    return inc

"""R103 (lead, 28 Dec 2026): change one month's fees by hand from the Fee record — every fee of that month like on the
voucher (annual, SVW, AC, GE, other, the late fine …). The monthly fee stays locked; any other fee can be typed, 0
takes it off, and a fine taken off earlier can be put back. Payable of the vouchers follows, like Remove fine (v77)."""

from django.db import transaction
from django.utils import timezone

from apps.core.models import AuditEvent

from . import services as S
from .models import Charge, FeeHead, Voucher

FINE_REMOVED = "Fine removed (Edit month)"


def editable_heads():
    """Every fee that can be typed for a month: all but the monthly fee, in the voucher's order."""
    return list(FeeHead.objects.filter(is_active=True).exclude(kind=FeeHead.Kind.MONTHLY).order_by("sort_order"))


def month_lines(student, month, on_date=None):
    """[(head, amount now)] for every editable fee of `month`, the late fine included (one not added yet counts)."""
    on_date = on_date or timezone.localdate()
    now = {}
    for c in S.live_charges(student).filter(month=month).select_related("head"):
        now[c.head_id] = now.get(c.head_id, S.ZERO) + c.amount
    fine = FeeHead.objects.filter(code="fine").first()
    if fine is not None:
        for v in S.pending_fines(student, on_date):
            if v.last_month == month:
                now[fine.id] = now.get(fine.id, S.ZERO) + v.late_fine
    return [(h, now.get(h.id, S.ZERO)) for h in editable_heads()]


def monthly_fee(student, month):
    return sum((c.amount for c in S.live_charges(student).filter(month=month, head__kind=FeeHead.Kind.MONTHLY)), S.ZERO)


def _shift(student, voucher_id, delta):
    """A line billed on voucher `voucher_id` changed by `delta`: that voucher's own part and every later voucher's
    earlier-months part (they carry it) change, and so does each one's Payable."""
    if not voucher_id or not delta:
        return
    for v in Voucher.objects.filter(student=student, pk__gte=voucher_id).exclude(status=Voucher.Status.CANCELLED):
        if v.pk == voucher_id:
            v.current = max(v.current + delta, S.ZERO)
        else:
            v.arrears = max(v.arrears + delta, S.ZERO)
        v.payable = max(v.payable + delta, S.ZERO)
        v.save(update_fields=["current", "arrears", "payable", "updated_at"])


@transaction.atomic
def save(student, month, amounts, user, note=""):
    """`amounts` = {head id: new amount} for this month. Returns the changes made ([] when nothing changed).
    Raises ValueError for the monthly fee or when the student has no voucher yet."""
    today = timezone.localdate()
    S.apply_late_fines(student, today, user)  # a fine due today becomes a line that can be changed
    newest = S.latest_voucher(student)
    if newest is None:
        raise ValueError("Make a voucher first.")
    heads = {h.id: h for h in editable_heads()}
    changes = []
    for head_id, new in amounts.items():
        head = heads.get(head_id)
        if head is None:
            raise ValueError("The monthly fee cannot be changed.")
        if new is None or new < 0:
            continue
        live = list(S.live_charges(student).filter(month=month, head=head))
        old = sum((c.amount for c in live), S.ZERO)
        if new == old:
            continue
        is_fine = head.kind == FeeHead.Kind.FINE
        # the new line is billed where the old one was (a fine added today and not billed yet stays unbilled, so it
        # comes on the next voucher); a fee that was not there goes on the newest voucher
        target = live[0].voucher_id if live else newest.pk
        for c in live:
            c.is_cancelled, c.cancelled_by = True, user
            c.cancel_reason = (FINE_REMOVED if is_fine else f"Changed to {new} (Edit month). {note}").strip()[:200]
            c.save(update_fields=["is_cancelled", "cancelled_by", "cancel_reason", "updated_at"])
            if is_fine:
                S.take_fine_off_vouchers(c)
            else:
                _shift(student, c.voucher_id, -c.amount)
        if new > 0:
            Charge.objects.create(
                branch_id=student.branch_id,
                student=student,
                head=head,
                month=month,
                gross=new,
                amount=new,
                source=Charge.Source.FINE if is_fine else Charge.Source.MANUAL,
                note=(note or "Edit month")[:200],
                voucher_id=target,
                created_by=user,
            )
            _shift(student, target, new)
        changes.append({"fee": head.name, "month": f"{month:%Y-%m}", "from": str(old), "to": str(new)})
    if changes:
        S.reallocate(student)
        S.refresh_status(student)
        AuditEvent.objects.create(
            actor=user,
            action=AuditEvent.Action.UPDATE,
            model_label="fees.Charge",
            object_id=f"{student.pk}:{month:%Y-%m}",
            object_repr=f"{student} {month:%b %Y}",
            branch_id=student.branch_id,
            changes={"month_edit": changes, "note": note[:200]},
        )
    return changes

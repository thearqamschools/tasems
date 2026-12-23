"""R99 (lead, 23 Dec 2026): one fee table, laid out like the voucher, for Receive, Edit, the family and the fee record.

A row per month still owed: the monthly fee (locked), the other fees (changeable on the newest voucher), that month's
late fine (× takes it off, for those allowed) and the month's total. Nothing here saves anything."""

from collections import OrderedDict

from django.utils import timezone

from . import services as S
from .models import Charge, FeeHead


def _row(rows, month):
    if month not in rows:
        rows[month] = {
            "month": month,
            "key": f"{month:%Y-%m}",
            "tuition": S.ZERO,
            "others": [],
            "fine": None,
            "removed": S.ZERO,
            "total": S.ZERO,
        }
    return rows[month]


def build(student, form=None, on_date=None):
    """The rows and totals of `student`'s unpaid months. `form` is the VoucherEditForm of the newest voucher (or
    None for a table that only shows and takes fines off): its fee boxes go in the Other fees cell of their month."""
    on_date = on_date or timezone.localdate()
    fields = {f.name: f for f in form.charge_fields()} if form is not None else {}
    rows = OrderedDict()
    for c, left in S.unpaid_charges(student):
        if c.source == Charge.Source.FINE:
            continue
        row = _row(rows, c.month)
        if c.head.kind == FeeHead.Kind.MONTHLY:
            row["tuition"] += left
        else:
            field = fields.get(f"c_{c.id}")
            row["others"].append(
                {
                    "label": c.head.short_name or c.head.name,
                    "name": c.head.name,
                    "amount": left,
                    "field": field,
                    # a fee paid in part: the box holds the whole fee, the table counts only what is left
                    "paid": c.amount - left,
                }
            )
        row["total"] += left
    added, pending = S.fines_due(student, on_date)
    for item, amount in [(c, left) for c, left in added] + [(v, v.late_fine) for v in pending]:
        row = _row(rows, item.month if isinstance(item, Charge) else item.last_month)
        row["fine"] = row["fine"] or {"keys": [], "amount": S.ZERO}
        row["fine"]["keys"].append(S.fine_key(item))
        row["fine"]["amount"] += amount
        row["total"] += amount
    if rows:
        for c in Charge.objects.filter(
            student=student,
            source=Charge.Source.FINE,
            is_cancelled=True,
            cancel_reason__startswith="Fine removed",
            month__in=list(rows),
        ):
            rows[c.month]["removed"] += c.amount
    out = [rows[m] for m in sorted(rows)]
    placed = {o["field"].name for r in out for o in r["others"] if o["field"] is not None}
    return {
        # boxes of fees on the voucher that are already paid: kept as they are, so the form still has them
        "hidden": [f for name, f in fields.items() if name not in placed],
        "rows": out,
        "tuition": sum((r["tuition"] for r in out), S.ZERO),
        "others": sum((o["amount"] for r in out for o in r["others"]), S.ZERO),
        "fine": sum((r["fine"]["amount"] for r in out if r["fine"]), S.ZERO),
        "total": sum((r["total"] for r in out), S.ZERO),
    }

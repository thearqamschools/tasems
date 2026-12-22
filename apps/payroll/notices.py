"""Round 91 (project lead, 22 Dec 2026): staff hear about their salary in the staff app.

When the office finalises a month (around the 1st or 2nd of the next month), each staff member with a payslip gets a
notice: the month's net salary, absent / unpaid leave and half days, the cuts, and the pay day. When the office records
the payment, a second notice says it was paid. Both reach the phone through the app's 15-minute check (R74) and show
as a banner on Today with a "Details" link to the month's payslip."""

import datetime as dt

from django.urls import reverse
from django.utils import formats, timezone, translation

# Salary is paid on the 16th of the month after the payroll month (lead, 22 Dec 2026). The payroll month itself is
# still the 1st to the last day.
PAY_DAY = 16
KIND_FINAL = "salary_final"
KIND_PAID = "salary_paid"
# A "paid" notice stays on Today for a week unless the person taps "OK, seen" first.
PAID_SHOWN_DAYS = 7


def pay_day(month):
    """The day a month's salary is paid: the 16th of the next month."""
    nxt = (month.replace(day=1) + dt.timedelta(days=32)).replace(day=1)
    return nxt.replace(day=PAY_DAY)


def payslip_link(slip):
    return reverse("staffapp:salary_month", args=[slip.pk])


def _rs(value):
    from apps.core.templatetags.tasems_tags import rupees

    return f"Rs {rupees(value)}"


def _days(value):
    """2.0 → "2", 2.5 → "2.5"."""
    return f"{value:.1f}".rstrip("0").rstrip(".")


def _month(d, lang):
    with translation.override(lang):
        return formats.date_format(d, "F Y")


def _day(d, lang):
    with translation.override(lang):
        return formats.date_format(d, "j M Y")


def cuts(slip):
    """The amounts taken off a payslip, in order, as (English label, Urdu label, amount); only those above zero."""
    lines = [
        ("Absence cut", "غیر حاضری کی کٹوتی", slip.deduction),
        ("Advance", "ایڈوانس", slip.advance),
        ("Security", "سیکیورٹی", slip.security),
        ("GP Fund", "جی پی فنڈ", slip.gp_fund),
        ("EOBI", "ای او بی آئی", slip.eobi),
        (slip.other_deduction_reason or "Other cut", slip.other_deduction_reason or "دیگر کٹوتی", slip.other_deduction),
    ]
    return [(en, ur, amount) for en, ur, amount in lines if amount]


def _final_text(slip, when):
    unpaid, half = slip.absent_days + slip.leave_days, slip.half_days
    if unpaid or half:
        parts = [f"Absent / unpaid leave {_days(unpaid)}, half days {half}"]
        parts_ur = [f"غیر حاضری / بغیر تنخواہ چھٹی {_days(unpaid)}، آدھے دن {half}"]
    else:
        parts, parts_ur = ["Full month, no absence"], ["پورا مہینہ، کوئی غیر حاضری نہیں"]
    for en, ur, amount in cuts(slip):
        parts.append(f"{en} {_rs(amount)}")
        parts_ur.append(f"{ur} {_rs(amount)}")
    if slip.bonus:
        parts.append(f"Attendance bonus {_rs(slip.bonus)}")
        parts_ur.append(f"حاضری بونس {_rs(slip.bonus)}")
    if slip.other_addition:
        parts.append(f"{slip.other_addition_reason or 'Addition'} {_rs(slip.other_addition)}")
        parts_ur.append(f"{slip.other_addition_reason or 'اضافہ'} {_rs(slip.other_addition)}")
    month = slip.run.month
    body = ". ".join(parts) + f". Payment on {_day(when, 'en')}."
    body_ur = "، ".join(parts_ur) + f"۔ ادائیگی {_day(when, 'ur')} کو۔"
    return {
        "title": f"{_month(month, 'en')} salary final: {_rs(slip.net_pay)}"[:120],
        "body": body[:300],
        "title_ur": f"{_month(month, 'ur')} کی تنخواہ فائنل: {_rs(slip.net_pay)}"[:120],
        "body_ur": body_ur[:300],
    }


def tell_final(run):
    """One notice for each payslip of a month just finalised. Shown until the pay day (or until seen)."""
    from apps.hr.models import StaffNotice

    today = timezone.localdate()
    when = pay_day(run.month)
    notices = [
        StaffNotice(
            branch_id=run.branch_id,
            employee=slip.employee,
            kind=KIND_FINAL,
            date=max(when, today),
            link=payslip_link(slip),
            **_final_text(slip, when),
        )  # fmt: skip
        for slip in run.payslips.select_related("employee", "run")
    ]
    StaffNotice.objects.bulk_create(notices)


def tell_paid(payment):
    """A notice that a month's salary was handed over: amount, how and when."""
    from apps.hr.models import StaffNotice

    slip = payment.payslip
    month = slip.run.month
    with translation.override("ur"):
        how_ur = str(payment.get_method_display())
    StaffNotice.objects.create(
        branch_id=slip.branch_id,
        employee=slip.employee,
        kind=KIND_PAID,
        date=timezone.localdate() + dt.timedelta(days=PAID_SHOWN_DAYS),
        link=payslip_link(slip),
        title=f"{_month(month, 'en')} salary paid: {_rs(payment.amount)}"[:120],
        body=f"{_rs(payment.amount)} by {payment.get_method_display()} on {_day(payment.paid_on, 'en')}."[:300],
        title_ur=f"{_month(month, 'ur')} کی تنخواہ ادا ہو گئی: {_rs(payment.amount)}"[:120],
        body_ur=f"{_rs(payment.amount)}، {how_ur}، {_day(payment.paid_on, 'ur')}۔"[:300],
    )


def withdraw(run):
    """A month reopened: its "salary final" notices not yet seen are put away, so nobody acts on old figures."""
    from apps.hr.models import StaffNotice

    now = timezone.now()
    links = [payslip_link(slip) for slip in run.payslips.all()]
    StaffNotice.objects.filter(kind=KIND_FINAL, link__in=links, seen_at__isnull=True).update(
        seen_at=now, delivered_at=now
    )

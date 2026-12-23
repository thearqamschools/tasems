"""R98/R100: the annual increment — a tick with an amount on Generate vouchers, with its history and Undo."""

from decimal import Decimal, InvalidOperation

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect
from django.urls import reverse
from django.utils import timezone
from django.utils.translation import gettext as _
from django.views.decorators.http import require_POST

from . import increment as INC
from . import services as S
from .models import AnnualIncrement, Voucher
from .views import _branch

MAX_INCREMENT = Decimal("100000")


def _parse(raw):
    """A whole number of rupees above 0, or (None, error)."""
    try:
        amount = Decimal((raw or "").replace(",", "").strip())
    except InvalidOperation:
        amount = None
    if amount is None or amount <= 0 or amount != amount.to_integral_value() or amount > MAX_INCREMENT:
        return None, _("Write the increment in whole rupees, e.g. 200.")
    return amount, None


def _january_billed(branch, year):
    jan = INC.january(year)
    return (
        Voucher.objects.filter(branch=branch, first_month__lte=jan, last_month__gte=jan)
        .exclude(status=Voucher.Status.CANCELLED)
        .exists()
    )


def _open_year(branch):
    """A January already billed whose increment is not decided yet (e.g. January made before v78): the Vouchers list
    points to Generate vouchers, where it can be decided."""
    from django.db.models import Max

    newest = (
        Voucher.objects.filter(branch=branch).exclude(status=Voucher.Status.CANCELLED).aggregate(m=Max("last_month"))
    )
    m = newest["m"]
    if m is None:
        return None
    return m.year if _january_billed(branch, m.year) and not INC.decided(branch, m.year) else None


def increment_box(request, branch, session, months):
    """R100 (lead, 23 Dec 2026): the annual increment is a tick with an amount on Generate vouchers — no page of its
    own. The year is the year of the first month generated. Returns None when nothing is to be shown, else:
    done (the year's decision, with Undo while no January fee is paid), or the tick: asked when January is among
    the months, and also when January is already billed but the year is not decided yet (e.g. January 2027 was made
    with v78 before the increment was set): then the unpaid January fees get the new amount too."""
    year = months[0].year
    record = INC.decided(branch, year)
    if record is not None:
        return {"year": year, "done": record, "can_undo": INC.can_undo(record)}
    today = timezone.localdate()
    jan_in_run = INC.year_to_ask(months) == year
    jan_billed = _january_billed(branch, year)
    early = year > today.year or (year == today.year and today.month <= 3)
    if not (jan_in_run or (jan_billed and early)):
        return None
    post = request.POST if request.method == "POST" else {}
    box = {
        "year": year,
        "jan_in_run": jan_in_run,
        "jan_billed": jan_billed and not jan_in_run,
        "on": post.get("inc_on") == "1",
        "none": post.get("inc_none") == "1",
        "amount": post.get("inc_amount", ""),
    }
    if request.method != "POST":
        return box
    if box["on"]:
        amount, error = _parse(post.get("inc_amount"))
        if error:
            box["error"] = error
        else:
            box["value"] = amount
            box["preview"] = INC.preview(branch, session, year, amount)
            box["seen"] = str(amount)
            box["ready"] = post.get("inc_seen") == str(amount)  # the amount the preview showed
    elif jan_in_run and not box["none"]:
        box["error"] = _(
            "January is among these months: tick Annual increment and write the amount, or tick No increment this year."
        )
    return box


def apply_box(request, branch, box):
    """Saves the ticked increment just before the vouchers are made (or alone, when there are none to make)."""
    if not box or box.get("done"):
        return
    if box.get("on") and box.get("ready"):
        INC.apply(branch, box["year"], box["value"], request.user)
        msg = _("Annual increment %(y)s: the monthly fee is Rs %(a)s more from January.")
        if box.get("jan_billed"):
            msg = _(
                "Annual increment %(y)s: the monthly fee is Rs %(a)s more from January; unpaid January vouchers "
                "now show the new fee."
            )
        messages.success(request, msg % {"y": box["year"], "a": f"{box['value']:,.0f}"})
    elif box.get("none") and box.get("jan_in_run"):
        INC.apply(branch, box["year"], Decimal(0), request.user)
        messages.info(request, _("No annual increment for %(y)s.") % {"y": box["year"]})


def history(branch):
    return [
        {"inc": inc, "can_undo": inc.undone_at is None and INC.can_undo(inc)}
        for inc in AnnualIncrement.objects.filter(branch=branch).select_related("applied_by", "undone_by")
    ]


@login_required
def increments(request):
    """The old Annual increment page (v78): it now sits on Generate vouchers."""
    return redirect(reverse("fees:generate") + "#increment")


@login_required
@require_POST
def undo_increment(request, increment_id):
    branch = _branch(request, S.VOUCHER_PERM)
    inc = get_object_or_404(AnnualIncrement, pk=increment_id, branch=branch, undone_at__isnull=True)
    try:
        INC.undo(inc, request.user)
    except ValueError:
        messages.error(request, _("A January fee has already been paid, so this increment can no longer be undone."))
    else:
        messages.success(
            request,
            _("Annual increment %(y)s undone. The old monthly fee is back; it will be asked again for January.")
            % {"y": inc.year},
        )
    return redirect(reverse("fees:generate") + "#increment")

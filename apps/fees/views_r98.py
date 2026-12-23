"""R98: the annual increment, asked on "Generate vouchers" for January, and its page with Undo."""

from decimal import Decimal, InvalidOperation

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render
from django.utils.translation import gettext as _
from django.views.decorators.http import require_POST

from . import increment as INC
from . import services as S
from .models import AnnualIncrement, Voucher
from .views import _branch, _session

MAX_INCREMENT = Decimal("100000")


def _amount(post):
    """(amount, error) from the increment step: "none" → 0; "raise" → a whole number of rupees above 0."""
    choice = post.get("inc_choice")
    if choice == "none":
        return Decimal(0), None
    if choice != "raise":
        return None, _("Choose how much to raise the monthly fee, or No increment this year.")
    try:
        amount = Decimal((post.get("inc_amount") or "").replace(",", "").strip())
    except InvalidOperation:
        amount = None
    if amount is None or amount <= 0 or amount != amount.to_integral_value() or amount > MAX_INCREMENT:
        return None, _("Write the increment in whole rupees, e.g. 200.")
    return amount, None


def generate_step(request, branch, session, months):
    """Called by Generate vouchers. Returns None when January's increment is already decided (or no January is
    billed); else the context of the increment step. When the step is confirmed it is applied here and None is
    returned, so the vouchers are made straight after with the new fee."""
    year = INC.year_to_ask(months)
    if year is None or INC.decided(branch, year):
        return None
    step = {"year": year, "choice": request.POST.get("inc_choice", "raise"), "amount": request.POST.get("inc_amount")}
    if "inc_preview" not in request.POST and "inc_apply" not in request.POST:
        return step
    amount, error = _amount(request.POST)
    if error:
        step["error"] = error
        return step
    if "inc_apply" in request.POST and request.POST.get("inc_seen") == str(amount):
        INC.apply(branch, year, amount, request.user)
        if amount:
            messages.success(
                request,
                _("Annual increment %(y)s: the monthly fee is Rs %(a)s more from January.")
                % {"y": year, "a": f"{amount:,.0f}"},
            )
        else:
            messages.info(request, _("No annual increment for %(y)s.") % {"y": year})
        return None
    step["preview"] = INC.preview(branch, session, year, amount)
    step["seen"] = str(amount)
    return step


def _open_year(branch):
    """A January already billed whose increment is not decided yet (e.g. January made before v78): offered on the
    Annual increment page, so it can be decided without generating again."""
    from django.db.models import Max

    newest = (
        Voucher.objects.filter(branch=branch).exclude(status=Voucher.Status.CANCELLED).aggregate(m=Max("last_month"))
    )
    m = newest["m"]
    if m is None:
        return None
    year = m.year
    jan = INC.january(year)
    billed = Voucher.objects.filter(branch=branch, first_month__lte=jan, last_month__gte=jan).exclude(
        status=Voucher.Status.CANCELLED
    )
    return year if billed.exists() and not INC.decided(branch, year) else None


@login_required
def increments(request):
    """Fees → Annual increment: what was decided each year, with Undo; and a January already billed but not
    decided yet can be decided here (its unpaid January fees then get the new amount)."""
    branch = _branch(request, S.VOUCHER_PERM)
    step = None
    year = _open_year(branch)
    if year is not None:
        step = {
            "year": year,
            "choice": request.POST.get("inc_choice", "raise"),
            "amount": request.POST.get("inc_amount"),
            "standalone": True,
        }
        if request.method == "POST":
            amount, error = _amount(request.POST)
            if error:
                step["error"] = error
            elif "inc_apply" in request.POST and request.POST.get("inc_seen") == str(amount):
                INC.apply(branch, year, amount, request.user)
                messages.success(
                    request,
                    _(
                        "Annual increment %(y)s: the monthly fee is Rs %(a)s more from January; unpaid January "
                        "vouchers now show the new fee."
                    )
                    % {"y": year, "a": f"{amount:,.0f}"}
                    if amount
                    else _("No annual increment for %(y)s.") % {"y": year},
                )
                return redirect("fees:increments")
            else:
                step["preview"] = INC.preview(branch, _session(), year, amount)
                step["seen"] = str(amount)
    rows = [
        {"inc": inc, "can_undo": inc.undone_at is None and INC.can_undo(inc)}
        for inc in AnnualIncrement.objects.filter(branch=branch).select_related("applied_by", "undone_by")
    ]
    return render(request, "fees/increments.html", {"rows": rows, "branch": branch, "step": step})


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
    return redirect("fees:increments")

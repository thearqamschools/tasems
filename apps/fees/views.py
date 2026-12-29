"""Fee screens for accountants, principals and head office."""

import datetime as dt
import re
import secrets
from decimal import Decimal
from pathlib import Path

from django.conf import settings
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.db import transaction
from django.db.models import Q, Sum
from django.http import FileResponse, Http404, HttpResponse
from django.shortcuts import redirect, render
from django.template.loader import render_to_string
from django.urls import reverse
from django.utils import timezone
from django.utils.translation import gettext as _
from django.views.decorators.http import require_POST

from apps.academics.models import Section
from apps.core import exports, paths
from apps.core.branch import current_branch
from apps.core.models import AuditEvent
from apps.core.templatetags.tasems_tags import rupees
from apps.diary.models import DiaryLayout
from apps.organisation.models import AcademicSession, Branch
from apps.people.models import Enrolment, Student

from . import exchange, family, reports
from . import services as S
from .barcode import voucher_barcode
from .forms import (
    ConcessionForm,
    FamilyReceiveForm,
    GenerateForm,
    IssueForm,
    MonthField,
    PaymentForm,
    QuickReceiveForm,
    ReasonForm,
    RoyaltyPaymentForm,
    VoucherEditForm,
)
from .models import (
    BranchFeeSettings,
    Charge,
    Concession,
    FamilyVoucher,
    FeeHead,
    FeeRate,
    Method,
    Payment,
    PaymentChannel,
    RoyaltyPayment,
    Voucher,
    add_months,
    month_start,
)


def _branch(request, perm=S.VIEW_PERM):
    branch = current_branch(request)
    if branch is None or not request.user.has_branch_perm(perm, branch.id):
        raise PermissionDenied
    return branch


def _need(request, branch, perm):
    if not request.user.has_branch_perm(perm, branch.id):
        raise PermissionDenied


def _session():
    return AcademicSession.objects.filter(is_current=True).first()


def _month(request, key="month"):
    try:
        return MonthField().clean(request.GET.get(key)) if request.GET.get(key) else month_start(timezone.localdate())
    except Exception:  # noqa: BLE001 - a bad value in the address bar just falls back to this month
        return month_start(timezone.localdate())


def _student(branch, student_id):
    student = Student.objects.filter(pk=student_id, branch=branch).first()
    if student is None:
        raise Http404
    return student


def _setup_warnings(branch):
    fee_settings = BranchFeeSettings.for_branch(branch)
    warnings = []
    if not (fee_settings.bank_name and fee_settings.account_number and fee_settings.account_title):
        warnings.append(_("Bank name, account title and account number are not set (Setup → Fee rates and vouchers)."))
    if not FeeRate.objects.filter(branch=branch, head__code="tuition").exists():
        warnings.append(_("No monthly fee is set for this branch (Setup → Fee rates and vouchers)."))
    return warnings


def find(request, branch, q):
    """Voucher number (typed or scanned) → payment screen; computer code or name → student."""
    digits = q.replace(" ", "")
    if digits.isdigit():
        voucher = Voucher.objects.filter(branch=branch, number=int(digits)).first()
        if voucher:
            return redirect("fees:receive", voucher_id=voucher.id)
        fv = FamilyVoucher.objects.filter(branch=branch, number=int(digits)).first()
        if fv and fv.status == FamilyVoucher.Status.REPLACED:  # an old copy (made before v78): the current one opens
            fv = (
                FamilyVoucher.objects.filter(branch=branch, father_cnic=fv.father_cnic, month__gte=fv.month)
                .exclude(status=FamilyVoucher.Status.REPLACED)
                .order_by("-month", "-pk")
                .first()
            ) or fv
        if fv:
            if request.user.has_branch_perm(S.PAY_PERM, branch.id):
                return redirect("fees:family_receive", family_id=fv.id)
            return redirect("fees:family_voucher_pdf", family_id=fv.id)
    can_pay = request.user.has_branch_perm(S.PAY_PERM, branch.id)
    student = Student.objects.filter(branch=branch, admission_no__iexact=q).first()
    if student:
        return _open_student(student, can_pay)
    cond = Q(first_name__icontains=q) | Q(last_name__icontains=q) | Q(father_name__icontains=q)
    if " " in q:
        first, rest = q.split(" ", 1)
        cond |= Q(first_name__icontains=first, last_name__icontains=rest)
    for phone in _phone_forms(q):  # R99-2: the parent's mobile finds every child
        cond |= Q(guardians__phone__icontains=phone)
    matches = list(Student.objects.filter(branch=branch).filter(cond).distinct().order_by("first_name")[:30])
    if len(matches) == 1:
        return _open_student(matches[0], can_pay)
    if not matches:
        messages.error(request, _("No voucher or student found for “%(q)s”.") % {"q": q})
        return redirect("fees:index")
    rows = []
    for st in matches:
        newest = S.latest_voucher(st)
        rows.append(
            {"student": st, "owes": S.balance(st), "voucher": newest, "section": newest.section if newest else None}
        )
    return render(request, "fees/find.html", {"q": q, "rows": rows, "can_pay": can_pay})


def _phone_forms(q):
    """0300-1234567, 03001234567, +92 300 1234567 … → the ways a mobile may be written in the records."""
    digits = re.sub(r"\D", "", q)
    if digits.startswith("92") and len(digits) == 12:
        digits = "0" + digits[2:]
    if not (digits.startswith("03") and len(digits) == 11):
        return []
    return [digits, f"{digits[:4]}-{digits[4:]}", f"+92{digits[1:]}", f"+92 {digits[1:4]} {digits[4:]}"]


def _open_student(student, can_pay):
    """R99: a student found by code, name or mobile opens on Receive (their newest voucher's table) when something is
    owed; otherwise their fee page."""
    newest = S.latest_voucher(student)
    if can_pay and newest is not None and S.balance(student) > 0:
        return redirect(f"{reverse('fees:index')}?q={newest.number}")
    return redirect("fees:student", student_id=student.id)


# --- Vouchers --------------------------------------------------------------------------------


def _next_month(branch):
    """R100 (lead, 23 Dec 2026): Generate vouchers opens on the first month after the newest vouchers made (January
    made → February); with none made yet, this month."""
    from django.db.models import Max

    newest = (
        Voucher.objects.filter(branch=branch).exclude(status=Voucher.Status.CANCELLED).aggregate(m=Max("last_month"))
    )["m"]
    return add_months(newest, 1) if newest else month_start(timezone.localdate())


def _posted_month(request, fallback):
    raw = (request.POST.get("first_month") or "").strip()
    try:
        return dt.date(int(raw[:4]), int(raw[5:7]), 1)
    except (ValueError, IndexError):
        return fallback


@login_required
def generate(request):
    from . import views_r98

    branch = _branch(request, S.VOUCHER_PERM)
    session = _session()
    if session is None:
        messages.error(request, _("No current academic session is set."))
        return redirect("fees:index")
    first = _next_month(branch)
    initial = {
        "first_month": first,
        "due_on": S.default_due_date(branch, first),
        # Annual charges are ticked in April and summer vacation in July, as usual; others when needed.
        "heads": [h for h in FeeHead.objects.filter(is_active=True) if first.month in (h.charge_months or [])],
    }
    book = S.RateBook(branch)
    month = _posted_month(request, first) if request.method == "POST" else first
    setup = {h.id: book.amounts(h, month) for h in FeeHead.objects.filter(is_active=True)}
    form = GenerateForm(request.POST or None, branch=branch, session=session, initial=initial, setup=setup)
    preview = None
    box = views_r98.increment_box(request, branch, session, [month])
    if request.method == "POST" and form.is_valid():
        d = form.cleaned_data
        section_ids = d["section_ids"]
        chosen = {h.id for h in d["heads"]}
        months = S.months_between(d["first_month"], d["last_month"])
        # R100: the annual increment is a tick on this page (R98 asked it in a step of its own)
        box = views_r98.increment_box(request, branch, session, months)
        open_box = bool(box and not box.get("done"))
        inc_waiting = open_box and bool(box.get("error") or (box.get("on") and not box.get("ready")))
        if "inc_only" in request.POST and open_box and box.get("on") and box.get("ready"):
            views_r98.apply_box(request, branch, box)  # the increment alone, e.g. when January is already made
            return redirect(reverse("fees:generate") + "#increment")
        if "confirm" in request.POST and not inc_waiting:
            views_r98.apply_box(request, branch, box)
            result = S.generate_vouchers(
                branch,
                session,
                d["first_month"],
                d["last_month"],
                d["due_on"],
                request.user,
                section_ids,
                chosen,
                d["gender"],
                d["amounts"],
            )
            created = result["created"]
            if created:  # R96-2: the family vouchers are made with the monthly vouchers, by themselves
                family.remake_for(created[0], request.user)
                messages.success(
                    request,
                    _("%(n)s vouchers made (numbers %(a)s to %(b)s). %(s)s students already had one.")
                    % {"n": len(created), "a": created[0].number, "b": created[-1].number, "s": result["skipped"]},
                )
            elif not (box and box.get("on")):
                messages.warning(request, _("No new vouchers: every student already has one for these months."))
            return redirect("fees:vouchers")  # the latest vouchers, the new ones among them
        enrolments = list(S.enrolled_students(branch, session, section_ids, d["gender"]))
        done = S.covered([e.student_id for e in enrolments], months)
        todo = [e for e in enrolments if e.student_id not in done]
        unplaced = (
            Student.objects.filter(branch=branch, status=Student.Status.ACTIVE)
            .exclude(enrolments__session=session)
            .count()
        )
        extras = []  # R100: what each ticked fee comes to on the vouchers of this run, before they are made
        for row in form.amount_rows:
            head = row["head"]
            if head.id not in chosen:
                continue
            typed = d["amounts"].get(head.id)
            each = [
                typed or getattr(book.rate(head, e.section.class_level_id, months[-1]), "amount", S.ZERO) for e in todo
            ]
            each = [a for a in each if a > 0]
            extras.append({"head": head, "typed": typed, "count": len(each), "total": sum(each, S.ZERO)})
        preview = {
            "total": len(enrolments),
            "new": len(todo),
            "done": len(done),
            "unplaced": unplaced,
            "extras": extras,
            # Ticked fees with no amount typed and none in Setup: nothing would be added.
            "no_rate": [h for h in d["heads"] if not book.has_any(h) and h.id not in d["amounts"]],
        }
    return render(
        request,
        "fees/generate.html",
        {
            "form": form,
            "preview": preview,
            "box": box,
            "history": views_r98.history(branch),
            "warnings": _setup_warnings(branch),
        },
    )


def _url(name, *args):
    from django.urls import reverse

    return reverse(name, args=args)


def _class_filters(request, branch):
    """R96-6: Class and Section as two filters (Class = class level, Section = section name)."""
    from apps.academics.models import ClassLevel
    from apps.people.forms import section_order

    session = _session()
    sections = Section.objects.filter(branch=branch, session=session) if session else Section.objects.none()
    return {
        "levels": ClassLevel.objects.filter(is_active=True, sections__in=sections).distinct().order_by("sort_order"),
        "section_names": sorted(set(sections.values_list("name", flat=True)), key=section_order),
        "level_id": request.GET.get("class", ""),
        "section_name": request.GET.get("section", ""),
    }


def latest_vouchers(branch):
    """Lead (23 Dec 2026): the Vouchers list shows no months, only each student's newest voucher (it carries the
    older unpaid months). A student without a voucher in the newest month still shows with their own latest one.
    Students who have left show only while their latest voucher is unpaid."""
    from django.db.models import Max

    newest = (
        Voucher.objects.filter(branch=branch)
        .exclude(status=Voucher.Status.CANCELLED)
        .values("student_id")
        .annotate(last=Max("pk"))
        .values("last")
    )
    return (
        Voucher.objects.filter(pk__in=newest)
        .filter(Q(student__status=Student.Status.ACTIVE) | Q(status=Voucher.Status.OPEN))
        .select_related("student", "section", "section__class_level")
        .order_by("section__class_level__sort_order", "section__name", "student__first_name", "number")
    )


def _filtered_vouchers(request, branch):
    """R96-5/6: search (computer code, name, father name, Voucher ID), Class, Section; Status separately. No month
    (lead, 23 Dec 2026): each student's latest voucher; ?month= in the address still lists one month as before.
    `month` is None for the latest list."""
    from .views_r96 import search_students

    month = _month(request) if request.GET.get("month") else None
    if month is None:
        qs = latest_vouchers(branch)
    else:
        qs = (
            Voucher.objects.filter(branch=branch, first_month__lte=month, last_month__gte=month)
            .exclude(status=Voucher.Status.CANCELLED)
            .select_related("student", "section", "section__class_level")
            .order_by("section__class_level__sort_order", "section__name", "student__first_name", "number")
        )
    q = request.GET.get("q", "").strip()
    if q:
        digits = q.replace(" ", "")
        by_number = qs.filter(number=int(digits)) if digits.isdigit() and len(digits) >= 6 else qs.none()
        qs = by_number if by_number.exists() else search_students(qs, q)
    f = _class_filters(request, branch)
    if f["level_id"].isdigit():
        qs = qs.filter(section__class_level_id=int(f["level_id"]))
    if f["section_name"]:
        qs = qs.filter(section__name=f["section_name"])
    status = request.GET.get("status", "")
    if status == "cancelled" and month is not None:  # still reachable from the address bar, as before
        qs = Voucher.objects.filter(branch=branch, first_month__lte=month, last_month__gte=month, status=status)
    return qs, month, f, status, q


def _status_filter(qs, status):
    """R96 chips: Not paid (open, or carried to a newer voucher) / Paid / All."""
    if status == "open":
        return qs.filter(status__in=[Voucher.Status.OPEN, Voucher.Status.SUPERSEDED])
    if status == "paid":
        return qs.filter(status=Voucher.Status.PAID)
    return qs


def _latest_payments(vouchers):
    """How and when each paid voucher was paid: {voucher id: payment}."""
    out = {}
    for p in (
        Payment.objects.filter(voucher__in=vouchers, is_reversed=False).select_related("bank").order_by("paid_on", "pk")
    ):
        out[p.voucher_id] = p
    return out


@login_required
def vouchers(request):
    from .views_r96 import whatsapp_text, whatsapp_text_now

    branch = _branch(request)
    qs, month, f, status, q = _filtered_vouchers(request, branch)
    if exports.wants_xlsx(request):
        qs = _status_filter(qs, status)
        return exports.xlsx_response(
            _("Vouchers") + (f" {month:%b %Y}" if month else ""),
            [_("Voucher ID"), _("Computer code"), _("Student"), _("Father name"), _("Class"), _("From month"),
             _("Until month"), _("Due date"), _("Payable (Rs)"), _("Status")],
            (
                [v.number, v.student.admission_no, v.student.full_name, v.student.father_name,
                 str(v.section or ""), v.first_month, v.last_month, v.due_on, v.payable, v.get_status_display()]
                for v in qs
            ),
            branch=branch,
        )  # fmt: skip
    counts = {"all": qs.count(), "paid": qs.filter(status=Voucher.Status.PAID).count()}
    counts["open"] = qs.filter(status__in=[Voucher.Status.OPEN, Voucher.Status.SUPERSEDED]).count()
    not_received = qs.filter(status=Voucher.Status.OPEN).aggregate(t=Sum("payable"))["t"] or S.ZERO
    qs = _status_filter(qs, status)
    page = exports.paginate(request, qs, 100)
    rows = list(page.object_list)
    paid_by = _latest_payments(rows)
    phones = reports.guardian_phones([v.student_id for v in rows])
    newest = {}
    for v in (
        Voucher.objects.filter(student_id__in=[r.student_id for r in rows])
        .exclude(status=Voucher.Status.CANCELLED)
        .order_by("student_id", "pk")
        .values("student_id", "pk")
    ):
        newest[v["student_id"]] = v["pk"]
    for v in rows:
        v.paid_by = paid_by.get(v.id)
        v.phone = phones.get(v.student_id)
        v.is_newest = newest.get(v.student_id) == v.pk
        owed = S.unpaid_months(v.student) if v.is_newest and v.status == Voucher.Status.OPEN else []
        # The latest voucher names every month still owed on it (lead, 23 Dec 2026), else its own months.
        months = sorted(set(owed)) if owed else S.months_between(v.first_month, v.last_month)
        v.months_label = S.month_names(months)
        v.months_count = len(months)  # R102-5: how many months the voucher asks for
        v.wa_text = whatsapp_text_now(v) if v.is_newest else whatsapp_text(v, v.months_label, v.payable)
    can_pay = request.user.has_branch_perm(S.PAY_PERM, branch.id)
    return render(
        request,
        "fees/vouchers.html",
        {
            "page": page,
            "rows": rows,
            "month": month,
            **f,
            "q": q,
            "status": status,
            "counts": counts,
            "not_received": not_received,
            "query": request.GET.urlencode(),
            "can_pay": can_pay,
            "can_generate": request.user.has_branch_perm(S.VOUCHER_PERM, branch.id),
            "increment_year": _increment_to_decide(request, branch),
        },
    )


def _increment_to_decide(request, branch):
    """R98: January billed but its annual increment not decided yet → a notice on Vouchers (for who makes vouchers)."""
    if not request.user.has_branch_perm(S.VOUCHER_PERM, branch.id):
        return None
    from .views_r98 import _open_year

    return _open_year(branch)


COPIES = ("SCHOOL COPY", "BANK COPY", "STUDENT COPY")  # the printed voucher is always in English
PLACEHOLDERS = {
    "{bank_name}": "bank_name",
    "{account_title}": "account_title",
    "{account_number}": "account_number",
    "{whatsapp}": "receipt_whatsapp",
}


def _instruction(text, fee_settings, rtl):
    """One printed instruction line as safe HTML: **bold** words, and the branch's details filled in.
    In Urdu lines, numbers are kept left-to-right so 0339-2406479 does not print reversed."""
    import re

    from django.utils.html import escape
    from django.utils.safestring import mark_safe

    html = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", escape(text))
    for token, attr in PLACEHOLDERS.items():
        value = escape(getattr(fee_settings, attr))
        html = html.replace(token, f'<span class="ltr">{value}</span>' if rtl else value)
    return mark_safe(html)


def _voucher_context(branch, voucher_list, for_file=True):
    heads = reports.columns()
    fee_settings = BranchFeeSettings.for_branch(branch)
    channels = PaymentChannel.for_branch(branch)
    for c in channels:
        c.title_filled = fee_settings.fill(c.title)
        c.steps_en_list = [_instruction(x, fee_settings, rtl=False) for x in c.steps_en.splitlines() if x.strip()]
        c.steps_ur_list = [_instruction(x, fee_settings, rtl=True) for x in c.steps_ur.splitlines() if x.strip()]
        c.shows_bank = c.method in ("bank_branch", "bank_transfer")
    from apps.people.models import StudentGuardian

    links = {
        link.student_id: link.guardian
        for link in StudentGuardian.objects.filter(
            student_id__in=[v.student_id for v in voucher_list], is_primary_contact=True
        ).select_related("guardian")
    }
    items = []
    for v in voucher_list:
        guardian = links.get(v.student_id)
        items.append(
            {
                "v": v,
                "table": reports.voucher_table(v, heads),
                "barcode": voucher_barcode(v.number),
                "father": v.student.father_name or (guardian.full_name if guardian else ""),
            }
        )
    return {
        "items": items,
        "heads": heads,
        "branch": branch,
        "fs": fee_settings,
        "channels": channels,
        "back_notes_ur": [x for x in fee_settings.back_notes_ur.splitlines() if x.strip()],
        "back_notes_en": [x for x in fee_settings.back_notes_en.splitlines() if x.strip()],
        "copies": COPIES,
        "layout": DiaryLayout.current(),
        "font_base": paths.font_base() if for_file else f"{settings.STATIC_URL}fonts/",
        "media_base": paths.media_base() if for_file else settings.MEDIA_URL,
    }


def render_vouchers_pdf(branch, voucher_list):
    from weasyprint import HTML

    html = render_to_string("fees/voucher_document.html", _voucher_context(branch, voucher_list))
    return HTML(string=html, base_url=str(settings.BASE_DIR)).write_pdf()


def _pdf_response(pdf, name):
    response = HttpResponse(pdf, content_type="application/pdf")
    response["Content-Disposition"] = f'inline; filename="{name}.pdf"'
    return response


MAX_PRINT = 100  # more than this is made in the background (Reports → print jobs), so the page never times out


def _queue_print(request, branch, kind, title, params):
    from apps.jobs.models import Job

    job = Job.objects.create(branch=branch, kind=kind, title=title, params=params, requested_by=request.user)
    return redirect("jobs:detail", job_id=job.id)


@login_required
def vouchers_pdf(request):
    branch = _branch(request)
    qs, month, _f, status, _q = _filtered_vouchers(request, branch)
    qs = _status_filter(qs, status)
    voucher_list = list(qs.select_related("student")[: MAX_PRINT + 1])
    if not voucher_list:
        raise Http404
    if len(voucher_list) > MAX_PRINT:
        count = qs.count()
        return _queue_print(
            request,
            branch,
            "vouchers",
            _("%(n)s vouchers, %(m)s") % {"n": count, "m": f"{month:%B %Y}" if month else _("latest")},
            {"query": request.GET.urlencode()},
        )
    return _pdf_response(render_vouchers_pdf(branch, voucher_list), f"Vouchers-{month:%Y-%m}" if month else "Vouchers")


def _voucher(branch, voucher_id):
    voucher = Voucher.objects.filter(pk=voucher_id, branch=branch).select_related("student", "section").first()
    if voucher is None:
        raise Http404
    return voucher


@login_required
def voucher_pdf(request, voucher_id):
    branch = _branch(request)
    voucher = _voucher(branch, voucher_id)
    return _pdf_response(render_vouchers_pdf(branch, [voucher]), f"Voucher-{voucher.number}")


@login_required
@require_POST
def cancel_voucher(request, voucher_id):
    branch = _branch(request, S.CANCEL_PERM)
    voucher = _voucher(branch, voucher_id)
    form = ReasonForm(request.POST)
    if not form.is_valid():
        messages.error(request, _("Write why the voucher is being cancelled."))
    else:
        try:
            S.cancel_voucher(voucher, request.user, form.cleaned_data["reason"])
            family.remake_for(voucher, request.user)
            messages.success(request, _("Voucher %(n)s cancelled.") % {"n": voucher.number})
        except ValueError as exc:
            messages.error(request, str(exc))
    return redirect("fees:student", student_id=voucher.student_id)


# --- Student account -------------------------------------------------------------------------


@login_required
def student(request, student_id):
    branch = _branch(request)
    st = _student(branch, student_id)
    user = request.user
    session = _session()
    enrolment = Enrolment.objects.filter(student=st, session=session).select_related("section").first()
    siblings = (
        Student.objects.filter(branch=branch, father_cnic=st.father_cnic, status=Student.Status.ACTIVE)
        .exclude(pk=st.pk)
        .order_by("admission_date", "pk")
        if st.father_cnic
        else []
    )
    return render(
        request,
        "fees/student.html",
        {
            "student": st,
            "enrolment": enrolment,
            "balance": S.balance(st),
            "unpaid": S.unpaid_charges(st),
            "vouchers": st.vouchers.order_by("-pk")[:24],
            "payments": st.fee_payments.select_related("received_by", "voucher").order_by("-paid_on", "-pk")[:24],
            "charges": Charge.objects.filter(student=st)
            .select_related("head")
            .order_by("-month", "head__sort_order")[:60],
            "concessions": st.concessions.select_related("head").order_by("-created_at"),
            "siblings": siblings,
            "pays_full": not S.is_sibling(st, S.first_children(branch)) if st.father_cnic else True,
            "can": {
                "issue": user.has_branch_perm(S.VOUCHER_PERM, branch.id),
                "pay": user.has_branch_perm(S.PAY_PERM, branch.id),
                "reverse": user.has_branch_perm(S.REVERSE_PERM, branch.id),
                "cancel": user.has_branch_perm(S.CANCEL_PERM, branch.id),
                "cancel_charge": user.has_branch_perm(S.CANCEL_CHARGE_PERM, branch.id),
                "concession": user.has_branch_perm(S.CONCESSION_PERM, branch.id),
            },
        },
    )


@login_required
def issue(request, student_id):
    branch = _branch(request, S.VOUCHER_PERM)
    st = _student(branch, student_id)
    session = _session()
    enrolment = (
        Enrolment.objects.filter(student=st, session=session).select_related("section").first() if session else None
    )
    if session is None or enrolment is None:
        messages.error(request, _("Place the student in a class for this session first."))
        return redirect("fees:student", student_id=st.id)
    level_id = enrolment.section.class_level_id
    this_month = month_start(timezone.localdate())
    one_time = [
        (h, S.one_time_price(st, h, level_id, this_month))
        for h in FeeHead.objects.filter(is_active=True, kind__in=[FeeHead.Kind.ONE_TIME, FeeHead.Kind.YEARLY])
    ]
    first_voucher = not st.vouchers.exclude(status=Voucher.Status.CANCELLED).exists()
    initial = {"first_month": this_month, "last_month": this_month, "due_on": S.default_due_date(branch, this_month)}
    for head, _amount in one_time:
        # A new student's first voucher usually carries admission and registration.
        initial[f"h_{head.code}"] = first_voucher and head.code in ("admission", "registration")
    form = IssueForm(request.POST or None, branch=branch, session=session, one_time=one_time, initial=initial)
    if request.method == "POST" and form.is_valid():
        d = form.cleaned_data
        if not request.user.has_branch_perm(S.CHARGE_PERM, branch.id):
            raise PermissionDenied
        extras = []
        for head, _amount in one_time:
            if d.get(f"h_{head.code}") and d.get(f"a_{head.code}"):
                extras.append((head, d[f"a_{head.code}"], 0, "", d["first_month"], ""))
        if d.get("other_head"):
            extras.append((d["other_head"], d["other_amount"], 0, "", d["first_month"], d.get("other_note", "")))
        months = S.months_between(d["first_month"], d["last_month"])
        if S.covered([st.id], months) and not extras:
            messages.error(request, _("This student already has a voucher for these months."))
        else:
            voucher = S.issue_voucher(st, session, d["first_month"], d["last_month"], d["due_on"], request.user, extras)
            family.remake_for(voucher, request.user)
            messages.success(request, _("Voucher %(n)s made.") % {"n": voucher.number})
            return redirect("fees:student", student_id=st.id)
    pairs = [(form[f"h_{h.code}"], form[f"a_{h.code}"]) for h, _amount in one_time]
    return render(request, "fees/issue.html", {"form": form, "student": st, "pairs": pairs})


@login_required
@require_POST
def cancel_charge(request, charge_id):
    branch = _branch(request, S.CANCEL_CHARGE_PERM)
    charge = Charge.objects.filter(pk=charge_id, branch=branch, is_cancelled=False).first()
    if charge is None:
        raise Http404
    form = ReasonForm(request.POST)
    if form.is_valid():
        S.cancel_charge(charge, request.user, form.cleaned_data["reason"])
        messages.success(request, _("Charge cancelled."))
    else:
        messages.error(request, _("Write why the charge is being cancelled."))
    return redirect("fees:student", student_id=charge.student_id)


# --- Payments --------------------------------------------------------------------------------


@login_required
def receive(request, voucher_id):
    branch = _branch(request, S.PAY_PERM)
    voucher = _voucher(branch, voucher_id)
    st = voucher.student
    fee_settings = BranchFeeSettings.for_branch(branch)
    due, fine = S.amount_due_now(voucher)
    today = timezone.localdate()
    form = PaymentForm(
        request.POST or None,
        request.FILES or None,
        initial={"amount": due if due > 0 else None, "paid_on": today, "how": PaymentForm.CASH},
        branch=branch,
        full_amount=due,
        allow_partial=fee_settings.allow_partial_payment,
    )
    if request.method == "POST" and form.is_valid():
        d = form.cleaned_data
        payment = S.record_payment(
            st,
            d["amount"],
            d["paid_on"],
            d["method"],
            request.user,
            voucher=voucher,
            reference=d.get("reference", ""),
            note=d.get("note", ""),
            bank=d["bank"],
            attachment=d["attachment"],
        )
        messages.success(
            request, _("Rs %(a)s received. Receipt %(r)s.") % {"a": rupees(d["amount"]), "r": payment.receipt_no}
        )
        return redirect("fees:receipt", payment_id=payment.id)
    newer = (
        Voucher.objects.filter(student=st, pk__gt=voucher.pk)
        .exclude(status=Voucher.Status.CANCELLED)
        .order_by("-pk")
        .first()
    )
    return render(
        request,
        "fees/receive.html",
        {
            "form": form,
            "edit_form": None if newer or voucher.status == Voucher.Status.CANCELLED else _edit_form(voucher),
            "locked": voucher.charges.filter(is_cancelled=False, head__kind__in=S.LOCKED_KINDS).select_related("head"),
            "voucher": voucher,
            "student": st,
            "due": due,
            "fine": fine,
            "balance": S.balance(st),
            "unpaid": S.unpaid_charges(st),
            "newer": newer,
        },
    )


def _edit_form(voucher, data=None):
    charges = list(
        voucher.charges.filter(is_cancelled=False)
        .exclude(head__kind__in=S.LOCKED_KINDS)
        .exclude(source=Charge.Source.FINE)
        .select_related("head")
    )
    return VoucherEditForm(data, charges=charges, heads=S.editable_heads())


@login_required
def receipt(request, payment_id):
    branch = _branch(request)
    payment = (
        Payment.objects.filter(pk=payment_id, branch=branch)
        .select_related("student", "voucher", "bank", "received_by__employee")
        .first()
    )
    if payment is None:
        raise Http404
    return render(
        request,
        "fees/receipt.html",
        {
            "payment": payment,
            "receiver": reports.receiver_label(payment.received_by),
            "balance": S.balance(payment.student),
            "paid_for": payment.allocations.select_related("charge__head").order_by("charge__month"),
            "branch": branch,
            "can_reverse": request.user.has_branch_perm(S.REVERSE_PERM, branch.id),
        },
    )


@login_required
@require_POST
def reverse_payment(request, payment_id):
    branch = _branch(request, S.REVERSE_PERM)
    payment = Payment.objects.filter(pk=payment_id, branch=branch).first()
    if payment is None:
        raise Http404
    form = ReasonForm(request.POST)
    if form.is_valid():
        S.reverse_payment(payment, request.user, form.cleaned_data["reason"])
        messages.success(request, _("Receipt %(r)s reversed.") % {"r": payment.receipt_no})
    else:
        messages.error(request, _("Write why the payment is being reversed."))
    return redirect("fees:student", student_id=payment.student_id)


# --- Special discounts -----------------------------------------------------------------------


@login_required
def concession_new(request, student_id):
    branch = _branch(request, S.CONCESSION_PERM)
    st = _student(branch, student_id)
    instance = Concession(branch=branch, student=st, requested_by=request.user)
    form = ConcessionForm(
        request.POST or None, instance=instance, initial={"starts_on": month_start(timezone.localdate())}
    )
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, _("Discount request saved. It applies once the principal or a director approves it."))
        return redirect("fees:student", student_id=st.id)
    return render(request, "fees/concession_form.html", {"form": form, "student": st})


@login_required
def concessions(request):
    branch = _branch(request)
    can_decide = request.user.has_branch_perm(S.APPROVE_PERM, branch.id)
    if request.method == "POST":
        if not can_decide:
            raise PermissionDenied
        c = Concession.objects.filter(
            pk=request.POST.get("id"), branch=branch, status=Concession.Status.PENDING
        ).first()
        if c is None:
            raise Http404
        if c.requested_by_id == request.user.id and not request.user.is_superuser:
            messages.error(request, _("Someone else must approve a discount you asked for."))
        else:
            S.decide_concession(c, request.user, approve=request.POST.get("decision") == "approve")
            messages.success(request, _("Decision saved."))
        return redirect("fees:concessions")
    qs = Concession.objects.filter(branch=branch).select_related("student", "head", "requested_by", "decided_by")
    return render(
        request,
        "fees/concessions.html",
        {
            "pending": qs.filter(status=Concession.Status.PENDING),
            "decided": qs.exclude(status=Concession.Status.PENDING)[:100],
            "can_decide": can_decide,
        },
    )


# --- Reports ---------------------------------------------------------------------------------


@login_required
def defaulters(request):
    branch = _branch(request, S.DEFAULTERS_PERM)
    session = _session()
    try:
        min_months = max(1, int(request.GET.get("months", "1")))
    except ValueError:
        min_months = 1
    rows = [
        r for r in reports.outstanding(branch, as_of=month_start(timezone.localdate())) if r["months"] >= min_months
    ]
    students = {s.id: s for s in Student.objects.filter(id__in=[r["student_id"] for r in rows])}
    sections = (
        dict(
            Enrolment.objects.filter(student_id__in=students, session=session)
            .select_related("section", "section__class_level")
            .values_list("student_id", "section_id")
        )
        if session
        else {}
    )
    section_names = {
        s.id: s for s in Section.objects.filter(id__in=set(sections.values())).select_related("class_level")
    }
    phones = reports.guardian_phones(list(students))
    section_filter = request.GET.get("section")
    out = []
    for r in rows:
        sec = section_names.get(sections.get(r["student_id"]))
        if section_filter and str(getattr(sec, "id", "")) != section_filter:
            continue
        out.append({**r, "student": students[r["student_id"]], "section": sec, "phone": phones.get(r["student_id"])})
    # R96-14 (lead, 23 Dec 2026): search, months by name, the newest voucher for WhatsApp and Receive
    from .views_r96 import whatsapp_text_now

    q = (request.GET.get("q") or "").strip()[:60]
    if q:
        low = q.lower()
        out = [
            r for r in out
            if low == (r["student"].admission_no or "").lower()
            or low in r["student"].full_name.lower()
            or low in (r["student"].father_name or "").lower()
        ]  # fmt: skip
    newest = {}
    for v in (
        Voucher.objects.filter(student_id__in=[r["student_id"] for r in out])
        .exclude(status=Voucher.Status.CANCELLED)
        .select_related("student", "section__class_level")
        .order_by("student_id", "-pk")
    ):
        newest.setdefault(v.student_id, v)
    can_fine = request.user.has_branch_perm(S.FINE_PERM, branch.id)
    for r in out:
        r["month_label"] = S.month_names(r["month_list"])
        if can_fine:  # R96-3: Principal / Accountant take off a late fine here, with a reason
            added, pending = S.fines_due(r["student"])
            r["fine"] = sum((left for _c, left in added), S.ZERO) + sum((v.late_fine for v in pending), S.ZERO)
        r["voucher"] = newest.get(r["student_id"])
        if r["voucher"]:
            r["wa_text"] = whatsapp_text_now(r["voucher"])
    out.sort(key=lambda r: (-r["months"], -r["due"]))
    by_family = request.GET.get("by") == "family"
    families = []
    if by_family:
        # One row per family: brothers and sisters share the father's CNIC (students without one stand alone).
        grouped = {}
        for r in out:
            key = r["student"].father_cnic or f"student-{r['student'].id}"
            family = grouped.setdefault(
                key, {"father": r["student"].father_name, "phone": r["phone"], "children": [], "due": S.ZERO}
            )
            family["children"].append(r)
            family["due"] += r["due"]
            family["phone"] = family["phone"] or r["phone"]
        families = sorted(grouped.values(), key=lambda f: -f["due"])
    if exports.wants_xlsx(request):
        if by_family:
            return exports.xlsx_response(
                _("Defaulters by family"),
                [_("Father"), _("Parent mobile"), _("Children"), _("Owed (Rs)")],
                (
                    [f["father"], f["phone"],
                     ", ".join(f"{r['student'].full_name} ({r['section'] or ''})" for r in f["children"]), f["due"]]
                    for f in families
                ),
                branch=branch,
            )  # fmt: skip
        return exports.xlsx_response(
            _("Defaulters"),
            [_("Computer code"), _("Student"), _("Father name"), _("Class"), _("Parent mobile"), _("Months unpaid"),
             _("Months"), _("Owed (Rs)")],
            (
                [r["student"].admission_no, r["student"].full_name, r["student"].father_name, str(r["section"] or ""),
                 r["phone"], r["months"], r["month_label"], r["due"]]
                for r in out
            ),
            branch=branch,
        )  # fmt: skip
    return render(
        request,
        "fees/defaulters.html",
        {
            "by_family": by_family,
            "families": families,
            "rows": out,
            "total": sum((r["due"] for r in out), S.ZERO),
            "min_months": min_months,
            "sections": sorted(section_names.values(), key=lambda s: (s.class_level.sort_order, s.name)),
            "section_filter": section_filter,
            "can_fees": request.user.has_branch_perm(S.VIEW_PERM, branch.id),
            "can_pay": request.user.has_branch_perm(S.PAY_PERM, branch.id),
            "can_fine": can_fine,
            "q": q,
        },
    )


def _date(value, default):
    try:
        return dt.date.fromisoformat(value) if value else default
    except ValueError:
        return default


@login_required
def collections(request):
    branch = _branch(request)
    today = timezone.localdate()
    date_from = _date(request.GET.get("from"), today)
    date_to = _date(request.GET.get("to"), date_from)
    if date_to < date_from:
        date_from, date_to = date_to, date_from
    if (date_to - date_from).days > 92:
        date_to = date_from + dt.timedelta(days=92)
    summary = reports.collections(branch, date_from, date_to)
    if exports.wants_xlsx(request):
        return exports.xlsx_response(
            _("Fee collection")
            + f" {date_from:%d-%m-%Y}"
            + (f" to {date_to:%d-%m-%Y}" if date_to != date_from else ""),
            [_("Date"), _("Receipt"), _("Voucher ID"), _("Computer code"), _("Student"), _("Father name"),
             _("Received in"), _("Bank"), _("Transaction ID / slip number"), _("Received by"), _("Amount (Rs)"),
             _("Reversed")],
            (
                [p.paid_on, p.receipt_no, p.voucher.number if p.voucher else "", p.student.admission_no,
                 p.student.full_name, p.student.father_name, _("Cash") if p.method == "counter" else p.method_label,
                 p.bank.name if p.bank else "", p.reference, p.receiver, p.amount,
                 _("Yes") if p.is_reversed else ""]
                for p in summary["payments"]
            ),
            branch=branch,
        )  # fmt: skip
    return render(
        request,
        "fees/collections.html",
        {"date_from": date_from, "date_to": date_to, "summary": summary, "payments": summary["payments"]},
    )


@login_required
def quick_receive(request):
    """Finance → Barcode: type or scan the Voucher ID, choose the date and Cash/Bank, press Pay.
    The whole amount due on that date is recorded, and the page is ready for the next voucher."""
    branch = _branch(request, S.PAY_PERM)
    today = timezone.localdate()
    form = QuickReceiveForm(
        request.POST or None,
        request.FILES or None,
        initial={"paid_on": today, "how": PaymentForm.CASH},
        branch=branch,
    )
    if request.method == "POST" and form.is_valid():
        d = form.cleaned_data
        digits = d["voucher_number"].replace(" ", "")
        voucher = (
            Voucher.objects.filter(branch=branch, number=int(digits)).select_related("student").first()
            if digits.isdigit()
            else None
        )
        due = S.amount_due_now(voucher, d["paid_on"])[0] if voucher else S.ZERO
        if voucher is None and digits.isdigit():
            fv = FamilyVoucher.objects.filter(branch=branch, number=int(digits)).first()
            if fv is not None:  # a family voucher: show the children and take the whole family's fees there
                return redirect("fees:family_receive", family_id=fv.id)
        if voucher is None:
            form.add_error("voucher_number", _("There is no voucher with this ID in this branch."))
        elif voucher.status == Voucher.Status.CANCELLED:
            form.add_error("voucher_number", _("This voucher was cancelled."))
        elif due <= 0:
            form.add_error("voucher_number", _("Nothing is owed on this voucher: it is already paid."))
        else:
            payment = S.record_payment(
                voucher.student,
                due,
                d["paid_on"],
                d["method"],
                request.user,
                voucher=voucher,
                reference=d.get("reference", ""),
                note=d.get("note", ""),
                bank=d["bank"],
                attachment=d["attachment"],
            )
            messages.success(
                request,
                _("Voucher %(v)s paid: Rs %(a)s from %(s)s. Receipt %(r)s.")
                % {"v": voucher.number, "a": rupees(due), "s": voucher.student.full_name, "r": payment.receipt_no},
            )
            return redirect("fees:index")
    mine = [
        p
        for p in reports.collections(branch, today, today)["payments"]
        if p.received_by_id == request.user.id and not p.is_reversed
    ]
    return render(request, "fees/quick.html", {"form": form, "mine": mine[-10:][::-1]})


@login_required
def payment_attachment(request, payment_id):
    """Receipt photos are private: only people who may see this branch's fees can open them."""
    branch = _branch(request)
    payment = Payment.objects.filter(pk=payment_id, branch=branch).first()
    if payment is None or not payment.attachment:
        raise Http404
    return FileResponse(
        payment.attachment.open("rb"), filename=f"Payment {payment.receipt_no}{Path(payment.attachment.name).suffix}"
    )


@login_required
def royalty(request):
    ids = request.user.accessible_branch_ids(S.ROYALTY_PERM)
    if not ids:
        raise PermissionDenied
    month = _month(request)
    branches = list(Branch.objects.filter(id__in=ids, is_active=True).select_related("head_office", "region"))
    branches.sort(key=lambda b: (b.ownership != Branch.Ownership.FRANCHISE, b.head_office.name, b.name))
    rows = reports.royalty(branches, month)
    balances = reports.royalty_balances(branches, month)
    for r in rows:
        r.paid, r.total_due = balances[r.branch.id]["paid"], balances[r.branch.id]["total_due"]
    franchise = [r for r in rows if r.branch.ownership == Branch.Ownership.FRANCHISE]
    if exports.wants_xlsx(request):
        return exports.xlsx_response(
            _("Royalty statement") + f" {month:%b %Y}",
            [_("Branch"), _("Ownership"), _("Billed for the month"), _("Received in the month"), "%",
             _("Royalty (Rs)"), _("Paid (Rs)"), _("Pending (Rs)"), _("Total due (Rs)")],
            (
                [r.branch.name, r.branch.get_ownership_display(), r.billed, r.collected, r.percent, r.royalty,
                 r.paid, r.royalty - r.paid, r.total_due]
                for r in rows
            ),
        )  # fmt: skip
    return render(
        request,
        "fees/royalty.html",
        {
            "month": month,
            "rows": rows,
            "total_royalty": sum((r.royalty for r in franchise), S.ZERO),
            "total_base": sum((r.collected for r in franchise), S.ZERO),
            "total_paid": sum((r.paid for r in franchise), S.ZERO),
            "total_due": sum((r.total_due for r in franchise), S.ZERO),
        },
    )


def _royalty_branch(request, branch_id):
    if branch_id not in request.user.accessible_branch_ids(S.ROYALTY_PERM):
        raise Http404
    return Branch.objects.get(pk=branch_id)


@login_required
def royalty_branch(request, branch_id):
    """One branch's royalty month by month (due, paid, left, total due) and the payments head office
    recorded, with the form to record a new one for people allowed to."""
    branch = _royalty_branch(request, branch_id)
    month = _month(request)
    can_record = request.user.has_branch_perm(S.ROYALTY_RECORD_PERM, branch.id)
    form = None
    if can_record:
        form = RoyaltyPaymentForm(
            request.POST or None,
            request.FILES or None,
            initial={"month": month, "paid_on": timezone.localdate()},
            branch=branch,
        )
        if request.method == "POST" and form.is_valid():
            payment = form.save(commit=False)
            payment.received_by = request.user
            payment.save()
            messages.success(
                request,
                _("Royalty of Rs %(a)s recorded for %(m)s.")
                % {"a": rupees(payment.amount), "m": f"{payment.month:%B %Y}"},
            )
            return redirect(f"{reverse('fees:royalty_branch', args=[branch.id])}?month={month:%Y-%m}")
    elif request.method == "POST":
        raise PermissionDenied
    ledger = reports.royalty_ledger(branch, month)
    if exports.wants_xlsx(request):
        return exports.xlsx_response(
            _("Royalty"),
            [_("Month"), _("Fees received (Rs)"), _("Royalty (Rs)"), _("Paid (Rs)"), _("Pending (Rs)"),
             _("Total due (Rs)")],
            (
                ([[_("Brought forward from earlier months"), "", "", "", "", ledger["carried"]]]
                 if ledger["carried"] else [])
                + [[f"{r['month']:%b %Y}", r["collected"], r["due"], r["paid"], r["left"], r["total_due"]]
                   for r in ledger["rows"]]
            ),
            branch=branch,
        )  # fmt: skip
    return render(
        request,
        "fees/royalty_branch.html",
        {
            "branch": branch,
            "month": month,
            "ledger": ledger,
            "payments": RoyaltyPayment.objects.filter(branch=branch).select_related("received_by")[:50],
            "form": form,
        },
    )


@login_required
def royalty_attachment(request, payment_id):
    payment = RoyaltyPayment.objects.filter(pk=payment_id).first()
    if payment is None or not payment.attachment:
        raise Http404
    _royalty_branch(request, payment.branch_id)
    return FileResponse(
        payment.attachment.open("rb"), filename=f"Royalty {payment.month:%Y-%m}{Path(payment.attachment.name).suffix}"
    )


# --- Files exchanged with JazzCash and banks -------------------------------------------------


@login_required
def jazzcash_export(request):
    """Unpaid vouchers of a month as an Excel file, to give to JazzCash."""
    branch = _branch(request)
    month = _month(request) if request.GET.get("month") else None
    content, count = exchange.export_open_vouchers(branch, month)
    label = f"{month:%Y-%m}" if month else "unpaid"
    AuditEvent.objects.create(
        actor=request.user,
        action=AuditEvent.Action.UPDATE,
        model_label="fees.Voucher",
        object_id=f"export:{label}",
        object_repr=f"Voucher list for JazzCash {label} ({count} vouchers)",
        branch_id=branch.id,
        changes={"exported": count},
    )
    response = HttpResponse(content, content_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")
    response["Content-Disposition"] = f'attachment; filename="Vouchers-{branch.code}-{label}.xlsx"'
    return response


IMPORT_METHODS = [Method.JAZZCASH, Method.BANK_BRANCH, Method.BANK_TRANSFER, Method.ALFA]


@login_required
def payments_import(request):
    """Step 1: upload the paid list (e.g. from JazzCash) and see every row checked.
    Step 2: record the good rows. Nothing is saved before step 2."""
    from apps.people.views import _import_dir

    branch = _branch(request, S.PAY_PERM)
    today = timezone.localdate()
    methods = [(m.value, m.label) for m in IMPORT_METHODS]
    method = request.POST.get("method") if request.POST.get("method") in dict(methods) else "jazzcash"
    try:
        default_date = dt.date.fromisoformat(request.POST.get("paid_on", "")) if request.POST.get("paid_on") else today
    except ValueError:
        default_date = today
    context = {"methods": methods, "method": method, "paid_on": default_date, "max_rows": exchange.MAX_ROWS}

    def check(content):
        return exchange.read_paid_file(content, branch=branch, method=method, default_date=default_date, today=today)

    if request.method == "POST" and request.POST.get("step") == "check":
        upload = request.FILES.get("file")
        if upload is None or not upload.name.lower().endswith(".xlsx"):
            messages.error(request, _("Choose an Excel file (.xlsx)."))
        elif upload.size > exchange.MAX_BYTES:
            messages.error(request, _("The file is larger than 5 MB. Split it into smaller files."))
        else:
            content = upload.read()
            result = check(content)
            token = ""
            if result.good:
                token = secrets.token_hex(16)
                (_import_dir() / f"{token}.xlsx").write_bytes(content)
                request.session["payments_import"] = {"token": token, "branch": branch.id, "name": upload.name}
            context.update(result=result, token=token, filename=upload.name)

    elif request.method == "POST" and request.POST.get("step") == "import":
        pending = request.session.pop("payments_import", None)
        token = request.POST.get("token", "")
        if not pending or pending["token"] != token or pending["branch"] != branch.id or not token.isalnum():
            messages.error(request, _("This import has expired. Please check the file again."))
            return redirect("fees:payments_import")
        path = _import_dir() / f"{token}.xlsx"
        try:
            content = path.read_bytes()
        except FileNotFoundError:
            messages.error(request, _("This import has expired. Please check the file again."))
            return redirect("fees:payments_import")
        finally:
            path.unlink(missing_ok=True)
        result = check(content)  # checked again: someone may have recorded a payment meanwhile
        payments = exchange.record_paid_rows(
            result.rows, method=method, user=request.user, note=f"Imported from {pending['name']}"
        )
        messages.success(
            request,
            _("%(n)s payments recorded, Rs %(t)s in total. %(s)s rows skipped.")
            % {"n": len(payments), "t": rupees(result.total), "s": len(result.rows) - len(payments)},
        )
        first = min((p.paid_on for p in payments), default=today)
        return redirect(f"{_url('fees:collections')}?from={first:%Y-%m-%d}&to={today:%Y-%m-%d}")

    return render(request, "fees/payments_import.html", context)


# --- Family vouchers (M6) --------------------------------------------------------------------


def family_pdf_html(branch, family_vouchers, copies=None):
    context = _voucher_context(branch, [])
    context["items"] = [
        # R96-9: each child's line names every month its amount is for
        {"fv": fv, "rows": family.child_rows(fv), "barcode": voucher_barcode(fv.number)}
        for fv in family_vouchers
    ]
    if copies:
        context["copies"] = copies
    return render_to_string("fees/family_voucher_document.html", context)


def render_family_pdf(branch, family_vouchers, copies=None):
    from weasyprint import HTML

    html = family_pdf_html(branch, family_vouchers, copies)
    return HTML(string=html, base_url=str(settings.BASE_DIR)).write_pdf()


def _family_qs(branch):
    return FamilyVoucher.objects.filter(branch=branch).prefetch_related(
        "items__voucher__student", "items__voucher__section__class_level"
    )


def _family_month(request, branch):
    """Lead (23 Dec 2026): no month to pick; the newest month whose vouchers are made (?month= still works)."""
    from django.db.models import Max

    if request.GET.get("month") or request.POST.get("month"):
        return _month(request) if request.GET.get("month") else _month_of(request.POST.get("month"))
    newest = (
        Voucher.objects.filter(branch=branch).exclude(status=Voucher.Status.CANCELLED).aggregate(m=Max("first_month"))
    )["m"]
    return newest or month_start(timezone.localdate())


def _month_of(value):
    try:
        return MonthField().clean(value)
    except Exception:  # noqa: BLE001 - a bad value falls back to this month
        return month_start(timezone.localdate())


@login_required
def family_vouchers(request):
    """R96-2/9: one line per child (Computer code, Student name, Class, Months by name, Payable) under the family's
    Voucher ID and father (name and mobile, no CNIC); search, Class, Section and Not paid / Paid like Vouchers."""
    from .views_r96 import family_whatsapp_text

    branch = _branch(request)
    month = _family_month(request, branch)
    can_make = request.user.has_branch_perm(S.VOUCHER_PERM, branch.id)
    if request.method == "POST":
        if not can_make:
            raise PermissionDenied
        made, kept = family.make(branch, month, request.user)
        if made or kept:
            messages.success(
                request,
                _("%(m)s family vouchers made; %(k)s already made and unchanged.") % {"m": len(made), "k": len(kept)},
            )
        else:
            messages.warning(request, _("No families with two or more children have open vouchers for this month."))
        return redirect(f"{_url('fees:family_vouchers')}?month={month:%Y-%m}")
    made = list(_family_qs(branch).filter(month=month).exclude(status=FamilyVoucher.Status.REPLACED))
    pending = [f for f in family.families(branch, month) if f["cnic"] not in {fv.father_cnic for fv in made}]
    f = _class_filters(request, branch)
    q = request.GET.get("q", "").strip().lower()
    status = request.GET.get("status", "open")
    counts = {
        "all": len(made),
        "open": sum(1 for fv in made if fv.status == FamilyVoucher.Status.OPEN),
        "paid": sum(1 for fv in made if fv.status == FamilyVoucher.Status.PAID),
    }

    def keep(fv):
        if status in ("open", "paid") and fv.status != status:
            return False
        kids = [i.voucher for i in fv.items.all()]
        if f["level_id"].isdigit() and not any(
            v.section and str(v.section.class_level_id) == f["level_id"] for v in kids
        ):
            return False
        if f["section_name"] and not any(v.section and v.section.name == f["section_name"] for v in kids):
            return False
        if q:
            words = [str(fv.number), (fv.father_name or "").lower()]
            for v in kids:
                words += [v.student.admission_no.lower(), v.student.full_name.lower(), str(v.number)]
            return any(q in w for w in words)
        return True

    shown = [fv for fv in made if keep(fv)]
    for fv in shown:
        fv.rows = family.child_rows(fv)
        fv.wa_text = family_whatsapp_text(fv, fv.payable)
    return render(
        request,
        "fees/family_vouchers.html",
        {
            "month": month,
            "made": shown,
            "pending": pending,
            "counts": counts,
            "status": status,
            "q": request.GET.get("q", ""),
            **f,
            "open_count": counts["open"],
            "can_make": can_make,
            "can_pay": request.user.has_branch_perm(S.PAY_PERM, branch.id),
        },
    )


@login_required
def family_vouchers_pdf(request):
    branch = _branch(request)
    month = _family_month(request, branch)
    items = list(_family_qs(branch).filter(month=month, status=FamilyVoucher.Status.OPEN).order_by("father_name"))
    if not items:
        raise Http404
    if len(items) > MAX_PRINT:
        return _queue_print(
            request,
            branch,
            "family_vouchers",
            _("%(n)s family vouchers, %(m)s") % {"n": len(items), "m": f"{month:%B %Y}"},
            {"month": month.isoformat()},
        )
    return _pdf_response(render_family_pdf(branch, items), f"Family-vouchers-{month:%Y-%m}")


@login_required
def family_voucher_pdf(request, family_id):
    branch = _branch(request)
    fv = _family_qs(branch).filter(pk=family_id).first()
    if fv is None:
        raise Http404
    return _pdf_response(render_family_pdf(branch, [fv]), f"Family-voucher-{fv.number}")


@login_required
def family_receive(request, family_id):
    """Family fee collection: every child's whole amount due today, in one go. R99 (lead, 23 Dec 2026): each child's
    months in the voucher's table, × on a late fine; one Save takes the fines off and records the payments together."""
    from . import fee_table

    branch = _branch(request, S.PAY_PERM)
    fv = _family_qs(branch).filter(pk=family_id).first()
    if fv is None:
        raise Http404
    can_fine = request.user.has_branch_perm(S.FINE_PERM, branch.id)
    ticked = set(request.POST.getlist("remove_fine")) if request.method == "POST" else set()
    if ticked and not can_fine:
        raise PermissionDenied
    today = timezone.localdate()
    form = FamilyReceiveForm(
        request.POST or None,
        request.FILES or None,
        initial={"paid_on": today, "how": PaymentForm.CASH},
        branch=branch,
    )
    paid_on = today
    if request.method == "POST" and form.is_valid():
        paid_on = form.cleaned_data["paid_on"]
    rows, total = family.due_now(fv, paid_on)
    if request.method == "POST" and form.is_valid():
        if fv.status != FamilyVoucher.Status.OPEN:
            form.add_error(None, _("This family voucher is already paid or was replaced."))
        else:
            d = form.cleaned_data
            payments, removed = [], S.ZERO
            try:
                with transaction.atomic():
                    for r in rows:
                        removed += S.remove_fines(r["student"], request.user, "", only=ticked) if ticked else S.ZERO
                    rows, total = family.due_now(fv, paid_on)
                    shown = (request.POST.get("shown_total") or "").strip()
                    if total <= 0:
                        raise ValueError(_("Nothing is owed by this family."))
                    if shown and shown.replace(".", "", 1).isdigit() and Decimal(shown) != total:
                        raise ValueError(
                            _("The amount changed while this page was open (now Rs %(a)s). Check and save again.")
                            % {"a": rupees(total)}
                        )
                    payments = family.receive(
                        fv,
                        d["paid_on"],
                        d["method"],
                        request.user,
                        bank=d["bank"],
                        reference=d.get("reference", ""),
                        note=d.get("note", ""),
                        attachment=d["attachment"],
                    )
            except ValueError as exc:
                form.add_error(None, str(exc))
                rows, total = family.due_now(fv, paid_on)
            else:
                done = _("Family voucher %(n)s paid: Rs %(a)s for %(c)s children.") % {
                    "n": fv.number,
                    "a": rupees(sum(p.amount for p in payments)),
                    "c": len(payments),
                }
                if removed:
                    done += " " + _("Late fine of Rs %(a)s taken off.") % {"a": rupees(removed)}
                messages.success(request, done)
                if (
                    request.POST.get("thermal") == "1"
                ):  # R103 (lead, 28 Dec 2026): each child's receipt, no print window
                    from .views_r96 import _print_on_receipt_printer

                    for p in payments:
                        if not _print_on_receipt_printer(request, branch, p):
                            if not branch.receipt_printer:
                                messages.info(request, _("No receipt printer is set (Setup → Receipt printer)."))
                            break
                return redirect("fees:family_receive", family_id=fv.id)
    for r in rows:
        r["table"] = fee_table.build(r["student"], None, paid_on)
    return render(
        request,
        "fees/family_receive.html",
        {
            "fv": fv,
            "rows": rows,
            "total": total,
            "form": form,
            "can_fine": can_fine,
            "ticked": ticked,
            "payments": fv.payments.select_related("student").order_by("pk"),
        },
    )

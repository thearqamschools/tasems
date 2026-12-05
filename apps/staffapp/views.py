"""Staff mobile app pages (R25). Only the signed-in person's own things; nothing about other staff, fees or
classes they do not teach."""

import datetime as dt
from functools import wraps

from django import forms
from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
from django.http import Http404, HttpResponse, JsonResponse
from django.shortcuts import redirect, render
from django.template.loader import render_to_string
from django.utils import timezone
from django.utils.translation import gettext as _
from django.views.decorators.cache import never_cache
from django.views.decorators.http import require_POST

from apps.accounts.middleware import MFA_SESSION_KEY
from apps.accounts.throttle import is_locked
from apps.core.net import client_ip
from apps.hr import services as hr
from apps.hr.models import Employee, StaffDay

from . import services as S


def staff_only(view):
    """Signed in through the app, as a working staff member."""

    @wraps(view)
    def wrapper(request, *args, **kwargs):
        user = request.user
        if not user.is_authenticated:
            return redirect("staffapp:login")
        employee = Employee.objects.filter(user=user, status=Employee.Status.ACTIVE).select_related("branch").first()
        if employee is None:
            logout(request)
            messages.error(request, _("This sign-in is not linked to a working staff member. Ask the office."))
            return redirect("staffapp:login")
        request.employee = employee
        return view(request, *args, **kwargs)

    return wrapper


@never_cache
def login_view(request):
    if request.user.is_authenticated and request.session.get(S.APP_SESSION_KEY):
        return redirect("staffapp:home")
    error = ""
    mobile_typed = request.POST.get("mobile", "")
    if request.method == "POST":
        mobile = S.normalise_mobile(mobile_typed)
        found = S.staff_by_mobile(mobile)
        ip = client_ip(request)
        if not mobile:
            error = _("Type your mobile number, e.g. 0300 1234567.")
        elif len(found) > 1:
            error = _("This mobile number is on more than one staff record. Ask the office to correct it.")
        elif not found or found[0].user is None:
            error = _("No app sign-in for this mobile number. Ask the office to make one.")
        elif is_locked(found[0].user.username, ip):
            error = _("Too many failed attempts. Please wait 15 minutes and try again.")
        else:
            user = authenticate(request, username=found[0].user.username, password=request.POST.get("password", ""))
            if user is None:
                error = _("Mobile number or password is incorrect.")
            else:
                login(request, user)
                request.session[S.APP_SESSION_KEY] = True
                request.session[MFA_SESSION_KEY] = False  # the app opens only its own pages (R25: no two-step code)
                request.session.set_expiry(S.STAY_SIGNED_IN)
                return redirect("staffapp:home")
    return render(
        request, "staffapp/login.html", {"error": error, "mobile": mobile_typed, "has_apk": S.apk_file() is not None}
    )


@require_POST
def logout_view(request):
    logout(request)
    return redirect("staffapp:login")


@staff_only
def home(request):
    e = request.employee
    today = timezone.localdate()
    sections = S.class_sections(e)
    from apps.attendance.models import SectionAttendance

    taken = set(SectionAttendance.objects.filter(section__in=sections, date=today).values_list("section_id", flat=True))
    return render(
        request,
        "staffapp/home.html",
        {
            "tab": "today",
            "e": e,
            "today": today,
            "me_today": StaffDay.objects.filter(employee=e, date=today).first(),
            "lectures": S.mark_now(S.lectures_on(e, today)),
            "sections": [(s, s.id in taken, S.may_mark(e, request.user, s, today)) for s in sections],
            "bonus": S.bonus_status(e, today),
        },
    )


def _month(request):
    try:
        return dt.datetime.strptime(request.GET.get("month", ""), "%Y-%m").date()
    except ValueError:
        return timezone.localdate().replace(day=1)


@staff_only
def attendance(request):
    e = request.employee
    first = _month(request)
    first, last = S.month_bounds(first)
    days = list(StaffDay.objects.filter(employee=e, date__gte=first, date__lte=last).order_by("-date"))
    prev_month = (first - dt.timedelta(days=1)).replace(day=1)
    next_month = last + dt.timedelta(days=1)
    return render(
        request,
        "staffapp/attendance.html",
        {
            "tab": "attendance",
            "e": e,
            "month": first,
            "days": days,
            "counts": S.month_summary(days),
            "prev_month": prev_month,
            "next_month": next_month if next_month <= timezone.localdate() else None,
            "bonus": S.bonus_status(e),
        },
    )


@staff_only
def leave(request):
    from apps.organisation.models import AcademicSession

    e = request.employee
    session = AcademicSession.objects.filter(is_current=True).first()
    return render(
        request,
        "staffapp/leave.html",
        {
            "tab": "leave",
            "e": e,
            "balance": hr.leave_balance(e, session),
            "leaves": e.leave_requests.select_related("leave_type").order_by("-starts_on")[:20],
        },
    )


@staff_only
def leave_apply(request):
    """R28 (project lead, 1 Dec 2026): a staff member asks for leave from the app — the type, from, to and the reason;
    it waits as Pending until the principal, director or an admin with the right approves it in TASEMS."""
    from django import forms as dj_forms

    from apps.hr.forms import LeaveForm

    e = request.employee
    form = LeaveForm(request.POST or None)
    form.fields["reason"].widget = dj_forms.Textarea(attrs={"rows": 4, "maxlength": 250})
    form.fields["reason"].label = _("Reason / details")
    if request.method == "POST" and form.is_valid():
        d = form.cleaned_data
        try:
            hr.request_leave(e, d["leave_type"], d["starts_on"], d["ends_on"], d["reason"], request.user)
        except ValueError as exc:
            form.add_error(None, str(exc))
        else:
            messages.success(request, _("Leave request sent. It counts once it is approved."))
            return redirect("staffapp:leave")
    return render(request, "staffapp/leave_apply.html", {"tab": "leave", "e": e, "form": form})


@staff_only
@require_POST
def leave_withdraw(request, leave_id):
    from apps.hr.models import LeaveRequest

    req = LeaveRequest.objects.filter(
        pk=leave_id, employee=request.employee, status=LeaveRequest.Status.PENDING
    ).first()
    if req is None:
        raise Http404
    hr.cancel_leave(req, request.user)
    messages.success(request, _("Leave request withdrawn."))
    return redirect("staffapp:leave")


@staff_only
def classes(request):
    e = request.employee
    links = S.subject_links(e)
    by_section = {}
    for link in links:
        by_section.setdefault(link.section, []).append(link.subject)
    return render(
        request,
        "staffapp/classes.html",
        {
            "tab": "classes",
            "e": e,
            "class_of": S.class_sections(e),
            "teaching": list(by_section.items()),
            "week": S.week(e),
        },
    )


@staff_only
def register(request, section_id):
    from apps.academics.models import Section
    from apps.attendance import services as A
    from apps.attendance.models import AttendanceRecord, Status

    e = request.employee
    today = timezone.localdate()
    section = (
        Section.objects.filter(pk=section_id, branch_id=e.branch_id).select_related("class_level", "session").first()
    )
    if section is None or section not in S.class_sections(e):
        raise Http404
    if not S.may_mark(e, request.user, section, today):
        messages.info(request, _("Attendance can be marked only today, on a school day."))
        return redirect("staffapp:home")
    entries = A.roster(section)
    if request.method == "POST":
        marks = {}
        for en in entries:
            status = request.POST.get(f"s{en.student_id}", Status.PRESENT)
            if status not in Status.values:
                status = Status.PRESENT
            marks[en.student_id] = (status, "")
        A.save_register(section, today, marks, request.user)
        messages.success(request, _("Attendance saved for %(section)s.") % {"section": section})
        return redirect("staffapp:home")
    saved = {r.student_id: r.status for r in AttendanceRecord.objects.filter(section=section, date=today)}
    rows = [(en, saved.get(en.student_id, Status.PRESENT)) for en in entries]
    return render(
        request,
        "staffapp/register.html",
        {
            "tab": "today",
            "e": e,
            "section": section,
            "today": today,
            "rows": rows,
            "statuses": Status.choices,
            "already": bool(saved),
        },  # fmt: skip
    )


def _salary_of(employee):
    """R44: the staff member's own current monthly salary (set by the office under Payroll)."""
    from apps.core.templatetags.tasems_tags import rupees
    from apps.payroll.models import EmployeePay

    pay = EmployeePay.objects.filter(employee=employee).first()
    return f"Rs {rupees(pay.monthly_salary)}" if pay else _("Not set")


@staff_only
def about(request):
    """R31: my personal details as on the staff record, my photo, and my change request (if one is waiting)."""
    from apps.hr import profile as P

    e = request.employee
    rows = [(label, P.shown(e, f)) for f, label, _k in P.EDITABLE]
    fixed = [
        (_("Emp. Code"), e.code),
        (_("Biometric ID"), e.machine_id or _("Not set")),
        (_("Designation"), e.designation),
        (_("Staff type"), e.get_staff_type_display()),
        (_("Joining date"), e.joined_on.strftime("%d %b %Y") if e.joined_on else ""),
        (_("Monthly salary"), _salary_of(e)),
    ]  # fmt: skip  R44: Biometric ID and salary
    asked = e.profile_changes.order_by("-created_at").first()
    return render(
        request,
        "staffapp/about.html",
        {
            "tab": "about",
            "e": e,
            "rows": rows,
            "fixed": fixed,
            "asked": asked,
            "asked_labels": [(P.LABELS.get(k, k), asked.before.get(k, ""), v) for k, v in asked.changes.items()]
            if asked
            else [],
            "qualifications": e.qualifications.all(),
            "certificates": e.certificates.all(),
            "experiences": e.experiences.all(),
        },  # fmt: skip
    )


@staff_only
def about_change(request):
    """R31: change or add my details / photo — sent for approval, not saved on the record."""
    from apps.hr import profile as P

    e = request.employee
    errors = {}
    if request.method == "POST":
        req, errors = P.ask(e, request.POST, request.FILES.get("photo"), request.user)
        if req is not None:
            messages.success(request, _("Sent to the school office. Your details change once they approve."))
            return redirect("staffapp:about")
    fields = [
        {"name": f, "label": label, "kind": k, "value": request.POST.get(f, P.shown(e, f)), "error": errors.get(f, "")}
        for f, label, k in P.EDITABLE
    ]
    return render(
        request,
        "staffapp/about_change.html",
        {"tab": "about", "e": e, "fields": fields, "errors": errors, "other": request.POST.get("other", "")},
    )


@staff_only
@require_POST
def about_withdraw(request):
    from apps.hr import profile as P
    from apps.hr.models import ProfileChange

    req = P.pending_for(request.employee)
    if req is not None:
        req.status = ProfileChange.Status.WITHDRAWN
        req.save(update_fields=["status", "updated_at"])
        messages.success(request, _("Your change request is withdrawn."))
    return redirect("staffapp:about")


# R42 (project lead, 4 Dec 2026): staff add and correct their own education, courses and experience here; saved
# straight away (audited), unlike personal details, which the office approves.
def _about_kinds():
    from apps.hr.forms import CertificateForm, ExperienceForm, QualificationForm
    from apps.hr.models import Certificate, Experience, Qualification

    return {
        "education": (Qualification, QualificationForm, _("Add education"), _("Change education"), _("My education")),
        "course": (Certificate, CertificateForm, _("Add a certificate or course"), _("Change certificate or course"),
                   _("My certificates and courses")),
        "experience": (Experience, ExperienceForm, _("Add experience"), _("Change experience"), _("My experience")),
    }  # fmt: skip


@staff_only
def about_list(request, kind):
    """R46: one page per part (education, courses, experience): tap an entry to change it, or add one."""
    spec = _about_kinds().get(kind)
    if spec is None:
        raise Http404
    items = spec[0].objects.filter(employee=request.employee)
    return render(
        request,
        "staffapp/about_list.html",
        {"tab": "about", "e": request.employee, "kind": kind, "items": items, "title": spec[4], "add": spec[2]},
    )


@staff_only
def about_item(request, kind, item_id=None):
    spec = _about_kinds().get(kind)
    if spec is None:
        raise Http404
    model, form_class, add_title, change_title, list_title = spec
    e = request.employee
    item = None
    if item_id is not None:
        item = model.objects.filter(employee=e, pk=item_id).first()
        if item is None:
            raise Http404
    form = form_class(request.POST or None, instance=item)
    if "notes" in form.fields:
        form.fields["notes"].widget = forms.Textarea(attrs={"rows": 3, "maxlength": 300})
    if "level" in form.fields:
        form.fields["level"].choices = [("", _("— level —")), *model.Level.choices]
    if request.method == "POST" and form.is_valid():
        saved = form.save(commit=False)
        saved.employee, saved.branch_id = e, e.branch_id
        saved.save()
        messages.success(request, _("Saved."))
        return redirect("staffapp:about_list", kind=kind)
    return render(
        request,
        "staffapp/about_item.html",
        {"tab": "about", "e": e, "form": form, "kind": kind, "item": item,
         "title": change_title if item else add_title, "list_title": list_title},
    )  # fmt: skip


@staff_only
@require_POST
def about_item_remove(request, kind, item_id):
    spec = _about_kinds().get(kind)
    if spec is None:
        raise Http404
    item = spec[0].objects.filter(employee=request.employee, pk=item_id).first()
    if item is None:
        raise Http404
    item.delete()
    messages.success(request, _("Removed."))
    return redirect("staffapp:about_list", kind=kind)


@staff_only
def password(request):
    """R33-2: the office gives the first password; the staff member sets their own here. Stays signed in."""
    from django.contrib.auth import update_session_auth_hash
    from django.contrib.auth.forms import PasswordChangeForm

    form = PasswordChangeForm(request.user, request.POST or None)
    for field in form.fields.values():
        field.widget.attrs.update({"autocomplete": "new-password"})
    form.fields["old_password"].widget.attrs["autocomplete"] = "current-password"
    if request.method == "POST" and form.is_valid():
        form.save()
        update_session_auth_hash(request, form.user)  # this phone stays signed in; others must sign in again
        messages.success(request, _("Your password is changed."))
        return redirect("staffapp:home")
    return render(request, "staffapp/password.html", {"tab": "", "e": request.employee, "form": form})


@staff_only
def my_photo(request):
    from django.http import FileResponse

    e = request.employee
    if not e.photo:
        raise Http404
    return FileResponse(e.photo.open("rb"), content_type="image/jpeg")


def download(request):
    """R30: the Android app (.apk) for staff to install, when the school has put it in TASEMS (media/staff-app/)."""
    from django.http import FileResponse

    apk = S.apk_file()
    if apk is None:
        raise Http404
    return FileResponse(
        apk.open("rb"), as_attachment=True, filename="TASEMS-Staff.apk",
        content_type="application/vnd.android.package-archive",
    )  # fmt: skip


def manifest(request):
    from django.templatetags.static import static

    return JsonResponse(
        {
            "name": "TASEMS Staff — The Arqam Schools",
            "short_name": "TASEMS Staff",
            "start_url": S.APP_PREFIX,
            "scope": S.APP_PREFIX,
            "display": "standalone",
            "background_color": "#f4f5fa",
            "theme_color": "#3e4095",
            "icons": [
                {"src": static("img/arqam-logo-192.png"), "sizes": "192x192", "type": "image/png"},
                {"src": static("img/arqam-logo-512.png"), "sizes": "512x512", "type": "image/png"},
            ],
        },
        content_type="application/manifest+json",
    )


def service_worker(request):
    body = render_to_string("staffapp/sw.js", {})
    response = HttpResponse(body, content_type="application/javascript")
    response["Cache-Control"] = "no-cache"
    return response


def offline(request):
    """Shown by the app when TASEMS cannot be reached (kept on the phone by the service worker, R33)."""
    return render(request, "staffapp/offline.html")

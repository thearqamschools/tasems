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
from django.utils.translation import gettext_lazy, pgettext_lazy
from django.views.decorators.cache import never_cache
from django.views.decorators.http import require_POST

from apps.academics import substitutes as SUB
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
    wa_text = _("Assalamualaikum. I need my TASEMS staff app password. My name and school:")  # R57-7
    return render(
        request,
        "staffapp/login.html",
        {"error": error, "mobile": mobile_typed, "has_apk": S.apk_file() is not None, "wa_text": wa_text},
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
    from apps.attendance.services import roster
    from apps.hr import joining as J

    taken = set(SectionAttendance.objects.filter(section__in=sections, date=today).values_list("section_id", flat=True))
    file = J.checklist(e)
    e._file_todo = len(file["todo"])  # R57: the Me tab's number, without working it out twice
    return render(
        request,
        "staffapp/home.html",
        {
            "tab": "today",
            "e": e,
            "today": today,
            "me_today": StaffDay.objects.filter(employee=e, date=today).first(),
            "day": SUB.my_day(e, today),  # R74: lectures, substitute lectures, breaks and free time
            "notices": S.open_notices(e, today),
            # R57: each class with how many students, whether marked today, and whether it can be marked
            "sections": [(s, s.id in taken, S.may_mark(e, request.user, s, today), len(roster(s))) for s in sections],
            "bonus": S.bonus_status(e, today),
            "file": file,
        },
    )


@staff_only
@require_POST
def notice_seen(request, notice_id):
    """R74: "OK, seen" on a notice; for a substitute lecture the Principal's page then shows "Seen"."""
    S.mark_seen(request.employee, notice_id)
    return redirect("staffapp:home")


@never_cache
def notices_new(request):
    """R74: the Android app asks every 15 minutes (in the background) for notices not yet shown on the phone. JSON:
    {"notices": [{"id", "title", "body"}]} in the person's language; each is given only once. Not signed in → []."""
    user = request.user
    employee = (
        Employee.objects.filter(user=user, status=Employee.Status.ACTIVE).first() if user.is_authenticated else None
    )  # fmt: skip
    if employee is None:
        return JsonResponse({"notices": []})
    return JsonResponse({"notices": S.take_new_notices(employee)})


# R57-4: the register's short buttons (English P / A / Lv / Lt with a key; Urdu short words).
REGISTER_SHORT = {
    "present": pgettext_lazy("register", "P"), "absent": pgettext_lazy("register", "A"),
    "leave": pgettext_lazy("register", "Lv"), "late": pgettext_lazy("register", "Lt"),
}  # fmt: skip

# R57: short day names for the calendar and the day buttons (Monday first).
WEEKDAYS_SHORT = [
    pgettext_lazy("weekday", "Mon"), pgettext_lazy("weekday", "Tue"), pgettext_lazy("weekday", "Wed"),
    pgettext_lazy("weekday", "Thu"), pgettext_lazy("weekday", "Fri"), pgettext_lazy("weekday", "Sat"),
    pgettext_lazy("weekday", "Sun"),
]  # fmt: skip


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
    # R57-2: the month as a calendar, Monday first; a tap on a day shows its In / Out.
    today = timezone.localdate()
    by_date = {d.date: d for d in days}
    cal = [None] * first.weekday()
    day = first
    while day <= last:
        cal.append({"date": day, "d": by_date.get(day), "future": day > today, "today": day == today})
        day += dt.timedelta(days=1)
    cal += [None] * (-len(cal) % 7)
    return render(
        request,
        "staffapp/attendance.html",
        {
            "tab": "attendance",
            "e": e,
            "month": first,
            "days": days,
            "counts": S.month_summary(days),
            "cal": cal,
            "weekdays": WEEKDAYS_SHORT,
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
    from apps.organisation.models import AcademicSession

    # R57-3: the type as big buttons, each with the days left this session
    left = {
        t.id: lft for t, _a, _u, _p, lft in hr.leave_balance(e, AcademicSession.objects.filter(is_current=True).first())
    }
    chosen = str(form["leave_type"].value() or "")
    types = [{"id": t.id, "name": t.name, "left": left.get(t.id), "on": str(t.id) == chosen}
             for t in form.fields["leave_type"].queryset]  # fmt: skip
    return render(request, "staffapp/leave_apply.html", {"tab": "leave", "e": e, "form": form, "types": types})


@staff_only
def leave_days(request):
    """R57-3: how many working days a leave from–to counts (the same count the request will get), for the live line
    under the dates."""
    try:
        start = dt.date.fromisoformat(request.GET.get("from", ""))
        end = dt.date.fromisoformat(request.GET.get("to", ""))
    except ValueError:
        return JsonResponse({"days": None})
    if end < start or (end - start).days > 180:
        return JsonResponse({"days": None})
    return JsonResponse({"days": hr.count_leave_days(request.employee, start, end)})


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
    class_of = S.class_sections(e)
    by_section = {s: [] for s in class_of}  # R57-4: one card — my class first, then the classes I teach
    for link in links:
        by_section.setdefault(link.section, []).append(link.subject)
    week = S.week_ahead(e)  # R79: next 7 school days with dates
    return render(
        request,
        "staffapp/classes.html",
        {
            "tab": "classes",
            "e": e,
            "class_of": class_of,
            "teaching": list(by_section.items()),
            "week": week,
            "today": timezone.localdate(),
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
        return redirect("staffapp:register_done", section_id=section.id)  # R79-7: then share it on WhatsApp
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
            "statuses": [(v, label, REGISTER_SHORT[v]) for v, label in Status.choices],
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
    # R57-6: my details in three groups; each line says Missing, or has Change / Add, or Waiting when asked
    asked_now = P.pending_for(e)
    waiting_fields = set(asked_now.changes) if asked_now else set()
    line = {f: (f, label, P.shown(e, f), f in waiting_fields) for f, label, _k in P.EDITABLE}
    groups = [
        (_("Personal"), [line[f] for f in ("full_name", "father_name", "husband_name", "cnic", "date_of_birth",
                                           "qualification")]),
        (_("Contact"), [line[f] for f in ("phone", "alt_phone", "email", "guardian_phone", "guardian_cnic")]),
        (_("Address"), [line[f] for f in ("address", "permanent_address")]),
    ]  # fmt: skip
    rows = [(label, P.shown(e, f)) for f, label, _k in P.EDITABLE]
    fixed = [
        (_("Emp. Code"), e.code),
        (_("Biometric ID"), e.machine_id or _("Not set")),
        (_("Designation"), e.designation),
        (_("Staff type"), e.get_staff_type_display()),
        (_("Joining date"), e.joined_on.strftime("%d %b %Y") if e.joined_on else ""),
    ]  # fmt: skip  R44: Biometric ID; R91: the monthly salary moved to Payroll
    asked = e.profile_changes.order_by("-created_at").first()
    from django.db.models import Count

    from apps.hr import joining as J

    file = J.checklist(e)
    e._file_todo = len(file["todo"])
    waiting = dict(
        e.record_changes.filter(status="pending").values_list("kind").annotate(n=Count("id")).values_list("kind", "n")
    )
    return render(
        request,
        "staffapp/about.html",
        {
            "tab": "about",
            "e": e,
            "rows": rows,
            "groups": groups,
            "fixed": fixed,
            "asked": asked,
            "asked_labels": [(P.LABELS.get(k, k), asked.before.get(k, ""), v) for k, v in asked.changes.items()]
            if asked
            else [],
            # R51/R52
            "waiting": waiting,
            "docs": J.documents_of(e),
            "agreement": e.agreements.filter(accepted_at__isnull=False).first(),
            "resignation": e.resignations.filter(status="pending").first(),
            "confirmed_on": e.confirmed_on,
            "file": file,  # R56
            "counts": {
                k: (n, waiting.get(k, 0))
                for k, n in (
                    ("education", e.qualifications.count()),
                    ("course", e.certificates.count()),
                    ("experience", e.experiences.count()),
                )
            },
            "other_count": len(J.other_documents(e)),
        },  # fmt: skip
    )


@staff_only
def about_change(request):
    """R31: change or add my details / photo — sent for approval, not saved on the record."""
    from apps.hr import profile as P

    e = request.employee
    errors = {}
    # R57-6: one line at a time (?f=phone, or ?f=photo). One request waits at a time, so what is already waiting is
    # kept: its other changes, its photo and its note go with the new one.
    only = request.GET.get("f", "")
    if only not in P.LABELS and only != "photo":
        only = ""
    old = P.pending_for(e)
    asked = dict(old.changes) if old else {}
    if request.method == "POST":
        data = request.POST
        if old is not None:
            data = {
                **asked,
                "other": old.other,
                **{k: v for k, v in request.POST.items() if k != "csrfmiddlewaretoken"},
            }
        photo = request.FILES.get("photo") or (old.photo if old is not None and old.photo else None)
        req, errors = P.ask(e, data, photo, request.user)
        if req is not None:
            messages.success(request, _("Sent to the school office. Your details change once they approve."))
            return redirect("staffapp:about")
    fields = [
        {"name": f, "label": label, "kind": k, "error": errors.get(f, ""),
         "value": request.POST.get(f, asked.get(f, P.shown(e, f)))}
        for f, label, k in P.EDITABLE
        if not only or f == only
    ]  # fmt: skip
    return render(
        request,
        "staffapp/about_change.html",
        {"tab": "about", "e": e, "fields": fields, "errors": errors, "only": only,
         "photo_only": only == "photo", "other": request.POST.get("other", old.other if old else "")},
    )  # fmt: skip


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


# R42/R46: one page per part (education, courses, experience). R52 (project lead, 8 Dec 2026): the staff member does
# not save these directly any more — they send a request with the document; the principal, admin or HR approves, and
# the approved entry is locked until a new request changes it.
TITLES = {
    "education": (
        gettext_lazy("Add education"), gettext_lazy("Change education"), gettext_lazy("My education")
    ),
    "course": (
        gettext_lazy("Add a certificate or course"),
        gettext_lazy("Change certificate or course"),
        gettext_lazy("My certificates and courses"),
    ),
    "experience": (
        gettext_lazy("Add experience"), gettext_lazy("Change experience"), gettext_lazy("My experience")
    ),
}  # fmt: skip


# R57-5: the fields that sit behind "+ More details", so the main ones come first.
MORE_DETAILS = {
    "education": ("subjects", "marks", "grade", "notes"),
    "course": ("duration", "notes"),
    "experience": ("reason_left", "taught", "notes"),
}


def _spec(kind):
    from apps.hr import joining as J

    spec = J.kinds().get(kind)
    if spec is None:
        raise Http404
    return spec


def _model_form(form_class, data, instance=None, initial=None):
    form = form_class(data, instance=instance, initial=initial)
    if "notes" in form.fields:
        form.fields["notes"].widget = forms.Textarea(attrs={"rows": 3, "maxlength": 300})
    if "level" in form.fields:
        form.fields["level"].choices = [("", _("— level —")), *form._meta.model.Level.choices]
    return form


@staff_only
def about_list(request, kind):
    from apps.hr import joining as J

    model, _form, doc_label = _spec(kind)
    rows, adds, refused = J.entry_states(request.employee, kind, model.objects.filter(employee=request.employee))
    levels = dict(model.Level.choices) if hasattr(model, "Level") else {}
    for r in [*adds, *refused]:
        r.data["level_label"] = str(levels.get(r.data.get("level"), ""))
    # R56: each entry as a card with its document, or a box to add it
    cards = [
        {"item": item, "pending": pending, "refused": refused_change, "doc_title": J.document_name(kind, item)}
        for item, pending, refused_change in rows
    ]
    new = [{"req": r, "doc_title": J.document_name(kind, r.data)} for r in adds]
    return render(
        request,
        "staffapp/about_list.html",
        {"tab": "about", "e": request.employee, "kind": kind, "rows": rows, "adds": adds, "refused": refused,
         "cards": cards, "new": new, "doc_label": doc_label, "title": TITLES[kind][2], "add": TITLES[kind][0]},
    )  # fmt: skip


@staff_only
def about_item(request, kind, item_id=None, request_id=None):
    """Add (no item), change an entry, or correct a request still waiting (request_id). Saving sends a request."""
    from apps.hr import joining as J
    from apps.hr.models import RecordChange

    model, form_class, doc_label = _spec(kind)
    e = request.employee
    item = waiting = None
    if item_id is not None:
        item = model.objects.filter(employee=e, pk=item_id).first()
        if item is None:
            raise Http404
        waiting = J.pending_for(e, kind, item.pk)
    elif request_id is not None:
        waiting = RecordChange.objects.filter(
            employee=e, kind=kind, pk=request_id, action=RecordChange.Action.ADD, status=RecordChange.Status.PENDING
        ).first()
        if waiting is None:
            raise Http404
    shown = None if waiting and waiting.action == RecordChange.Action.REMOVE else waiting
    initial = dict(shown.data) if shown else None
    form = _model_form(form_class, request.POST or None, instance=item, initial=initial)
    error = ""
    if request.method == "POST" and form.is_valid():
        req, error = J.ask_record(e, kind, item, form, request.FILES.get("document"), request.user,
                                  replacing=waiting)  # fmt: skip
        if req is not None:
            messages.success(request, _("Sent to the school office. It changes on your record once they approve."))
            return redirect("staffapp:about_list", kind=kind)
    if item is None and waiting is None:
        title = TITLES[kind][0]
    else:
        title = TITLES[kind][1]
    more = MORE_DETAILS.get(kind, ())
    return render(
        request,
        "staffapp/about_item.html",
        {"tab": "about", "e": e, "form": form, "kind": kind, "item": item, "waiting": waiting, "error": error,
         "doc_label": doc_label, "title": title, "list_title": TITLES[kind][2],
         "more": more, "more_open": any(form[f].value() or form[f].errors for f in more if f in form.fields),
         "has_document": bool((shown and shown.document) or (item and item.document))},
    )  # fmt: skip


@staff_only
@require_POST
def about_item_remove(request, kind, item_id):
    """R52: asks the office to remove the entry (it stays until they approve)."""
    from apps.hr import joining as J

    model = _spec(kind)[0]
    item = model.objects.filter(employee=request.employee, pk=item_id).first()
    if item is None:
        raise Http404
    J.ask_remove(request.employee, kind, item, request.user)
    messages.success(request, _("Sent to the school office. It is removed once they approve."))
    return redirect("staffapp:about_list", kind=kind)


@staff_only
@require_POST
def about_request_withdraw(request, request_id):
    from apps.hr.models import RecordChange

    req = RecordChange.objects.filter(
        employee=request.employee, pk=request_id, status=RecordChange.Status.PENDING
    ).first()
    if req is None:
        raise Http404
    req.status = RecordChange.Status.WITHDRAWN
    req.save(update_fields=["status", "updated_at"])
    messages.success(request, _("Your request is withdrawn."))
    return redirect("staffapp:about_list", kind=req.kind)


@staff_only
def entry_document(request, kind, item_id=None, request_id=None):
    """The staff member's own document (of an entry or of a request still waiting)."""
    from django.http import FileResponse

    from apps.hr.models import RecordChange

    model = _spec(kind)[0]
    if request_id is not None:
        owner = RecordChange.objects.filter(employee=request.employee, kind=kind, pk=request_id).first()
    else:
        owner = model.objects.filter(employee=request.employee, pk=item_id).first()
    if owner is None or not owner.document:
        raise Http404
    return FileResponse(owner.document.open("rb"), filename=owner.document.name.rsplit("/", 1)[-1])


# R51: joining documents (CNIC front and back; R55: other documents named by the staff member) — checked in the office.
@staff_only
def documents(request):
    from apps.hr import joining as J

    e = request.employee
    if request.method == "POST":
        kind = request.POST.get("kind", "")
        upload = request.FILES.get("file")
        if not upload:
            messages.error(request, _("Choose a photo or PDF first."))
        else:
            try:
                r = request.POST.get("replaces", "")
                J.upload_document(e, kind, upload, request.user, title=request.POST.get("title", ""),
                                  replaces=int(r) if r.isdigit() else None)  # fmt: skip
                messages.success(request, _("Sent. The school office will check it."))
            except ValueError as exc:
                messages.error(request, str(exc))
        return _back(request, "staffapp:documents")
    return render(request, "staffapp/documents.html",
                  {"tab": "about", "e": e, "docs": J.documents_of(e), "others": J.other_documents(e)})  # fmt: skip


def _back(request, default, **kwargs):
    """R56: back to the page the upload sheet was opened on (only a page of the staff app)."""
    from django.utils.http import url_has_allowed_host_and_scheme

    nxt = request.POST.get("next", "")
    if nxt.startswith("/staff-app/") and url_has_allowed_host_and_scheme(nxt, allowed_hosts={request.get_host()}):
        return redirect(nxt)
    return redirect(default, **kwargs)


@staff_only
@require_POST
def entry_upload(request, kind, item_id=None, request_id=None):
    """R56: the document of an education / certificate / experience entry, sent in one step from the list."""
    from apps.hr import joining as J
    from apps.hr.models import RecordChange

    model = _spec(kind)[0]
    e = request.employee
    item = req = None
    if request_id is not None:
        req = RecordChange.objects.filter(employee=e, kind=kind, pk=request_id).first()
        if req is None:
            raise Http404
    else:
        item = model.objects.filter(employee=e, pk=item_id).first()
        if item is None:
            raise Http404
    upload = request.FILES.get("file")
    if not upload:
        messages.error(request, _("Choose a photo or PDF first."))
    else:
        try:
            J.send_entry_document(e, kind, upload, request.user, item=item, request=req)
            messages.success(request, _("Sent. The school office will check it."))
        except ValueError as exc:
            messages.error(request, str(exc))
    return _back(request, "staffapp:about_list", kind=kind)


@staff_only
def document_file(request, doc_id):
    from django.http import FileResponse

    doc = request.employee.documents.filter(pk=doc_id).first()
    if doc is None:
        raise Http404
    return FileResponse(doc.file.open("rb"), filename=doc.file.name.rsplit("/", 1)[-1])


# R51: the terms of the Appointment and Employment Agreement, accepted with a tick (reference number, date and time).
@staff_only
def terms(request):
    from apps.hr import joining as J

    e = request.employee
    agreement = J.agreement_for(e)
    if request.method == "POST":
        if request.POST.get("accept") != "yes":
            messages.error(request, _("Tick the box to accept the terms."))
        else:
            agreement = J.accept_terms(e, request.user)
            messages.success(
                request, _("Thank you. Your acceptance is saved with Ref. No. %(r)s.") % {"r": agreement.ref_no}
            )
            return redirect("staffapp:terms")
    return render(request, "staffapp/terms.html", {"tab": "about", "e": e, "agreement": agreement})


# R51: items given to me (in place of the paper Item Issuance Form); I confirm I received them.
# R55 (lead, 10 Dec 2026): hidden from the app for now — the office keeps items on the staff page and the printed
# Item Issuance Form. Set SHOW_ITEMS = True to bring the page back.
SHOW_ITEMS = False


@staff_only
def items(request):
    from apps.hr.models import ItemIssue

    if not SHOW_ITEMS:
        return redirect("staffapp:about")
    e = request.employee
    if request.method == "POST":
        item = ItemIssue.objects.filter(employee=e, pk=request.POST.get("id"), received_at__isnull=True).first()
        if item is not None:
            item.received_at = timezone.now()
            item.save(update_fields=["received_at", "updated_at"])
            messages.success(request, _("Thank you — receipt confirmed."))
        return redirect("staffapp:items")
    mine = e.items.all()
    return render(
        request,
        "staffapp/items.html",
        {"tab": "about", "e": e, "with_me": [i for i in mine if not i.returned_on],
         "returned": [i for i in mine if i.returned_on][:20]},
    )  # fmt: skip


# R51: resignation from the app — one month's notice (agreement, term 20).
@staff_only
def resign(request):
    from apps.hr import joining as J
    from apps.hr.models import Resignation

    e = request.employee
    today = timezone.localdate()
    current = e.resignations.filter(status=Resignation.Status.PENDING).first()
    error = ""
    if request.method == "POST":
        if request.POST.get("action") == "withdraw" and current is not None:
            current.status = Resignation.Status.WITHDRAWN
            current.save(update_fields=["status", "updated_at"])
            messages.success(request, _("Your resignation is withdrawn."))
            return redirect("staffapp:about")
        try:
            last_day = dt.date.fromisoformat(request.POST.get("last_day", ""))
        except ValueError:
            last_day = None
        reason = request.POST.get("reason", "").strip()
        if last_day is None or last_day < today:
            error = _("Choose your last working day (today or later).")
        elif not reason:
            error = _("Write the reason.")
        else:
            J.resign(e, last_day, reason, request.user)
            messages.success(request, _("Your resignation is sent to the school office."))
            return redirect("staffapp:about")
    return render(
        request,
        "staffapp/resign.html",
        {"tab": "about", "e": e, "current": current, "error": error, "today": today,
         "notice_day": J.add_months(today, 1),
         "last_day": request.POST.get("last_day") or J.add_months(today, 1).isoformat(),
         "reason": request.POST.get("reason", "")},
    )  # fmt: skip


@staff_only
def password(request):
    """R33-2: the office gives the first password; the staff member sets their own here. Stays signed in."""
    from django.contrib.auth import update_session_auth_hash
    from django.contrib.auth.forms import PasswordChangeForm

    form = PasswordChangeForm(request.user, request.POST or None)
    for field in form.fields.values():
        field.widget.attrs.update({"autocomplete": "new-password"})
    form.fields["old_password"].widget.attrs["autocomplete"] = "current-password"
    # R48: our own labels (Django's Urdu says "پرانا لفظ اجازت" and has none for the confirmation).
    form.fields["old_password"].label = _("Old password")
    form.fields["new_password1"].label = _("New password")
    form.fields["new_password2"].label = _("New password again")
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


# R49 (project lead, 8 Dec 2026): my salary history. R91 (lead, 22 Dec 2026): it becomes "Payroll" — each finalised
# month with net salary, absent / leave and half days, paid or the pay day; tap a month for its payslip with the cuts.
# Every staff member sees only their own months; a month being worked on or cancelled is not shown.
def _my_slips(employee):
    from apps.payroll.models import PayrollRun, Payslip

    return (
        Payslip.objects.filter(employee=employee, run__status=PayrollRun.Status.FINAL)
        .select_related("run", "payment")
        .order_by("-run__month")
    )


def _slip_view(p):
    from apps.payroll import notices as PN

    return {
        "id": p.pk, "month": p.run.month, "net": p.net_pay, "paid": getattr(p, "payment", None),
        "pay_day": PN.pay_day(p.run.month), "unpaid": p.absent_days + p.leave_days, "half": p.half_days,
    }  # fmt: skip


@staff_only
def salary(request):
    e = request.employee
    months = [_slip_view(p) for p in _my_slips(e)[:36]]
    return render(request, "staffapp/salary.html", {"tab": "about", "e": e, "months": months, "monthly": _salary_of(e)})


@staff_only
def salary_month(request, slip_id):
    """R91: one month's payslip: days, salary and each cut or addition, net salary, and the payment."""
    from apps.hr.models import StaffNotice
    from apps.payroll import notices as PN

    e = request.employee
    p = _my_slips(e).filter(pk=slip_id).first()
    if p is None:
        raise Http404
    # Opening the month counts as seeing its salary notices.
    now = timezone.now()
    StaffNotice.objects.filter(employee=e, link=PN.payslip_link(p), seen_at__isnull=True).update(
        seen_at=now, delivered_at=now
    )
    from django.utils.translation import get_language

    ur = get_language() == "ur"
    cuts = [(label_ur if ur else label, amount) for label, label_ur, amount in PN.cuts(p)]
    additions = []
    if p.bonus:
        additions.append((_("Attendance bonus"), p.bonus))
    if p.other_addition:
        additions.append((p.other_addition_reason or _("Addition"), p.other_addition))
    return render(
        request,
        "staffapp/salary_month.html",
        {"tab": "about", "e": e, "p": p, "m": _slip_view(p), "cuts": cuts, "additions": additions},
    )

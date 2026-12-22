"""Hiring screens (R8): CV bank, add a CV, a candidate, vacancies with their board, interview mark sheet, this
week's interviews, hiring report, the Bin, and Setup → Hiring posts."""

import datetime as dt
import io
import secrets
from collections import Counter
from pathlib import Path

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.core.files.base import File
from django.core.files.storage import default_storage
from django.db import transaction
from django.db.models import Count, Q
from django.http import FileResponse, Http404, HttpResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.utils import timezone
from django.utils.translation import gettext as _
from django.utils.translation import gettext_lazy
from django.views.decorators.clickjacking import xframe_options_sameorigin

from apps.core import exports
from apps.core.branch import current_branch

from . import services as S
from .forms import (
    CandidateForm,
    InterviewSheetForm,
    PostForm,
    ReceivedForm,
    StepForm,
    VacancyForm,
    candidate_formsets,
)
from .models import (
    LEVELS,
    MARKS,
    SUBJECTS,
    Application,
    Candidate,
    CandidateCall,
    CandidateCV,
    CVFile,
    InterviewSheet,
    Post,
    Vacancy,
)

PAGE_SIZE = 50
STAGE_FIELDS = {  # which details each step asks for (joining date only when selected, lead 13 Nov 2026)
    "called": ["interview_at"],
    "interview": ["interview_at"],
    "demo": ["interview_at", "demo_class"],
    "selected": ["salary_offered", "joining_on"],
}


def _branch(request, perm=S.VIEW_PERM):
    branch = current_branch(request)
    if branch is None or not request.user.has_branch_perm(perm, branch.id):
        raise PermissionDenied
    return branch


def _can(request, branch):
    def has(perm):
        return request.user.has_branch_perm(perm, branch.id)

    return {
        "add": has(S.ADD_PERM),
        "edit": has(S.EDIT_PERM),
        "bin": has(S.BIN_PERM),
        "vacancy": has(S.VACANCY_PERM),
        "move": has(S.MOVE_PERM),
        "sheet": has(S.SHEET_PERM),
        "sheet_view": has(S.SHEET_VIEW_PERM),
        "staff": has("hr.add_employee"),
    }


def _candidate(branch, pk):
    return get_object_or_404(Candidate, branch=branch, pk=pk)


def _natural_sort(request, items, keys, default="-received"):
    wanted = request.GET.get("sort") or default
    key = wanted.lstrip("-")
    if key not in keys:
        return items
    return sorted(items, key=keys[key], reverse=wanted.startswith("-"))


SORTS = {
    "cvno": lambda c: c.cv_no or 0,
    "received": lambda c: (c.last_received_on, c.id),
    "name": lambda c: c.full_name.lower(),
    "post": lambda c: str(c.post).lower(),
    "qualification": lambda c: (c.qualification or "").lower(),
    "experience": lambda c: c.experience_years or 0,
    "relevance": lambda c: c.relevance,
    # R93-6: sort by what the person can teach (first subject, then level); empty Can teach last
    "teach": lambda c: (not c.subjects, [x.lower() for x in c.subject_labels()], [x.lower() for x in c.level_labels()]),
}


# R84-6 (lead, 19 Dec 2026): tabs on top of the CV bank in place of the drop-downs for the usual lists.
TABS = [
    ("new", gettext_lazy("New (not checked)"), {"relevance": Candidate.Relevance.UNCHECKED}),
    ("relevant", gettext_lazy("Relevant"), {"relevance": Candidate.Relevance.RELEVANT}),
    ("later", gettext_lazy("Keep for later"), {"relevance": Candidate.Relevance.LATER}),
    ("in_process", gettext_lazy("In process"), {"status": Candidate.Status.IN_PROCESS}),
    ("hired", gettext_lazy("Hired"), {"status": Candidate.Status.HIRED}),
    ("all", gettext_lazy("All"), {}),
]


@login_required
def index(request):
    """CV bank: every candidate of the branch, latest CV first; tabs, search and filters (R8-7, R84-6); tick several
    to shortlist them (R84-10); download the CV files as a ZIP (R84-3)."""
    branch = _branch(request)
    can = _can(request, branch)
    if request.method == "POST":
        if request.POST.get("action") != "shortlist" or not can["move"]:
            raise PermissionDenied
        vacancy = Vacancy.objects.filter(branch=branch, pk=request.POST.get("vacancy") or 0, status="open").first()
        ids = [i for i in request.POST.getlist("candidate") if i.isdigit()]
        if vacancy and ids:
            added = S.shortlist(vacancy, Candidate.objects.filter(branch=branch, pk__in=ids), request.user)
            messages.success(request, _("%(n)s shortlisted for %(v)s.") % {"n": added, "v": vacancy})
        else:
            messages.error(request, _("Tick the CVs and choose the vacancy."))
        return redirect(request.get_full_path())
    base = Candidate.objects.filter(branch=branch, binned_at__isnull=True)
    tab = request.GET.get("tab", "")
    tabs = []
    for value, label, where in TABS:
        tabs.append({"value": value, "label": label, "count": base.filter(**where).count()})
    qs = base.select_related("post", "campus")
    where = dict((v, w) for v, _l, w in TABS).get(tab)
    if where:
        qs = qs.filter(**where)
    f = {k: request.GET.get(k, "") for k in ("post", "subject", "level", "campus", "relevance", "status")}
    qs = S.filter_bank(S.search(qs, request.GET.get("q", "")), **f)
    received_from = request.GET.get("from", "")
    if received_from:
        try:
            qs = qs.filter(last_received_on__gte=dt.date.fromisoformat(received_from))
        except ValueError:
            pass
    rows = _natural_sort(request, S.with_cv_files(S.with_cv_numbers(list(qs[:2000]))), SORTS)
    if request.GET.get("download") == "zip":
        return _cv_zip(branch, rows)
    if exports.wants_xlsx(request):
        return exports.xlsx_response(_("CV bank"), *_bank_sheet(rows), branch=branch)
    page = exports.paginate(request, rows, PAGE_SIZE)
    params = request.GET.copy()
    params.pop("page", None)
    tab_params = request.GET.copy()
    for k in ("page", "tab"):
        tab_params.pop(k, None)
    from apps.organisation.models import Campus

    return render(
        request,
        "hiring/index.html",
        {
            "page": page,
            "total": len(rows),
            "f": f,
            "q": request.GET.get("q", ""),
            "tab": tab if where is not None else "all",
            "tabs": tabs,
            "tab_query": tab_params.urlencode(),
            "more_filters": any(v for k, v in f.items() if k not in ("subject", "level")) or bool(received_from),
            "new_count": tabs[0]["count"],
            "received_from": received_from,
            "posts": Post.objects.filter(is_active=True),
            "subjects": SUBJECTS,
            "levels": LEVELS,
            "campuses": Campus.objects.filter(branch=branch, is_active=True),
            "relevances": Candidate.Relevance.choices,
            "statuses": Candidate.Status.choices,
            "binned": Candidate.objects.filter(branch=branch, binned_at__isnull=False).count(),
            "querystring": params.urlencode(),
            "open_vacancies": Vacancy.objects.filter(branch=branch, status=Vacancy.Status.OPEN).select_related("post")
            if can["move"]
            else [],
            "can": can,
        },
    )


def _bank_sheet(rows):
    heads = [_("CV No."), _("Latest CV"), _("Name"), _("Father / spouse name"), _("Mobile"), _("CNIC"),
             _("Applied for"), _("Can teach"), _("Level"), _("Qualification"), _("Experience (years)"),
             _("Address"), _("Relevant?"), _("Status")]  # fmt: skip
    body = (
        [c.cv_no, c.last_received_on, c.full_name, c.father_name, c.mobile, c.cnic, str(c.post),
         ", ".join(c.subject_labels()), ", ".join(c.level_labels()), c.qualification, c.experience_years,
         c.address, c.get_relevance_display(), c.get_status_display()]
        for c in rows
    )  # fmt: skip
    return heads, body


def _safe_name(text, size=60):
    cleaned = "".join(ch if ch.isalnum() or ch in " .&()-" else " " for ch in str(text or ""))
    return " ".join(cleaned.split())[:size] or "-"


def _cv_zip(branch, rows):
    """R84-3 (lead, 19 Dec 2026): the CV files of the list as filtered, one file per CV named
    "CV-<No> - Name - Post", plus the list as Excel, so the Google Drive CV Bank can be kept the same as TASEMS."""
    import tempfile
    import zipfile

    from openpyxl import Workbook

    spool = tempfile.TemporaryFile()
    ids = [c.id for c in rows]
    by_id = {c.id: c for c in rows}
    with zipfile.ZipFile(spool, "w", zipfile.ZIP_DEFLATED) as z:
        used = set()
        cvs = CandidateCV.objects.filter(branch=branch, candidate_id__in=ids).select_related("post")
        for cv in cvs.prefetch_related("files").order_by("number", "id"):
            c = by_id[cv.candidate_id]
            files = list(cv.files.all())
            stem = f"CV-{cv.number or 0:04d} - {_safe_name(c.full_name)} - {_safe_name(cv.post, 30)}"
            for i, f in enumerate(files, start=1):
                suffix = Path(f.file.name).suffix.lower()
                name = f"{stem}{'' if len(files) == 1 else f' ({i})'}{suffix}"
                while name in used:
                    name = name.replace(suffix, f"-{secrets.token_hex(2)}{suffix}")
                used.add(name)
                try:
                    with f.file.open("rb") as handle:
                        z.writestr(name, handle.read())
                except (FileNotFoundError, OSError):
                    continue
        heads, body = _bank_sheet(rows)
        wb = Workbook()
        ws = wb.active
        ws.title = "CV bank"
        ws.append([str(h) for h in heads])
        for line in body:
            ws.append([str(v) if v is not None and not isinstance(v, (int, float, dt.date)) else v for v in line])
        buffer = io.BytesIO()
        wb.save(buffer)
        z.writestr("CV bank.xlsx", buffer.getvalue())
    spool.seek(0)
    stamp = timezone.localdate().strftime("%Y-%m-%d")
    return FileResponse(spool, as_attachment=True, filename=f"CVs {_safe_name(branch.name, 40)} {stamp}.zip")


# --- R84 (lead, 19 Dec 2026): Hiring home and checking new CVs one by one -------------------------------------


@login_required
def home(request):
    """Hiring home (R84-5): what needs doing — new CVs not checked, open vacancies, today's interviews and demos,
    people selected who have not joined yet — each opening its list."""
    branch = _branch(request)
    can = _can(request, branch)
    today = timezone.localdate()
    start = timezone.make_aware(dt.datetime.combine(today, dt.time.min))
    open_apps = Application.objects.filter(branch=branch, stage__in=Application.OPEN_STAGES)
    bank = Candidate.objects.filter(branch=branch, binned_at__isnull=True)
    return render(
        request,
        "hiring/home.html",
        {
            "new": bank.filter(relevance=Candidate.Relevance.UNCHECKED).count(),
            "bank": bank.count(),
            "vacancies": Vacancy.objects.filter(branch=branch, status=Vacancy.Status.OPEN)
            .select_related("post", "campus")
            .annotate(people=Count("applications")),
            "today": open_apps.filter(interview_at__gte=start, interview_at__lt=start + dt.timedelta(days=1))
            .select_related("candidate", "vacancy__post")
            .order_by("interview_at"),
            "selected": open_apps.filter(stage=Application.Stage.SELECTED).select_related("candidate", "vacancy__post"),
            "can": can,
        },
    )


REVIEW_SKIP_KEY = "hiring_review_skipped"


@login_required
def review(request):
    """Check new CVs one by one (R84-7): the CV and its main details on one screen; Relevant / Keep for later / Not
    relevant in one press (keys 1, 2, 3), saved, and the next new CV opens. Skip leaves it for later."""
    branch = _branch(request, S.EDIT_PERM)
    skipped = [i for i in request.session.get(REVIEW_SKIP_KEY, []) if isinstance(i, int)]
    if request.method == "POST":
        c = get_object_or_404(Candidate, branch=branch, pk=request.POST.get("candidate") or 0)
        value = request.POST.get("relevance", "")
        if value == "skip":
            request.session[REVIEW_SKIP_KEY] = (skipped + [c.id])[-500:]
        elif value in Candidate.Relevance.values and value != Candidate.Relevance.UNCHECKED:
            c.relevance, c.relevance_note = value, request.POST.get("relevance_note", "")[:200]
            c.save(update_fields=["relevance", "relevance_note", "updated_at"])
            messages.success(request, _("%(n)s: %(r)s.") % {"n": c.full_name, "r": c.get_relevance_display()})
        return redirect("hiring:review")
    if request.GET.get("again"):
        request.session[REVIEW_SKIP_KEY] = skipped = []
    waiting = Candidate.objects.filter(branch=branch, binned_at__isnull=True, relevance=Candidate.Relevance.UNCHECKED)
    left = waiting.count()
    c = (
        waiting.exclude(pk__in=skipped)
        .select_related("post", "campus")
        .prefetch_related("education", "experience")
        .order_by("last_received_on", "id")
        .first()
    )
    cv = files = None
    if c is not None:
        S.with_cv_numbers([c])
        cv = c.cvs.select_related("post").prefetch_related("files").order_by("-received_on", "-id").first()
        files = list(cv.files.all()) if cv else []
    return render(
        request,
        "hiring/review.html",
        {"c": c, "cv": cv, "files": files, "left": left, "skipped": len(skipped),
         "choices": [(v, label) for v, label in Candidate.Relevance.choices if v != Candidate.Relevance.UNCHECKED]},
    )  # fmt: skip


# --- Add a CV -------------------------------------------------------------------------------------------

PENDING_KEY = "hiring_pending_files"


def _keep_files(request, files):
    """Files of a CV held while the office decides whether it is the same person (a page reload loses uploads)."""
    token = secrets.token_hex(8)
    saved = []
    for f in files:
        path = default_storage.save(f"private/hiring-pending/{token}/{secrets.token_hex(8)}{Path(f.name).suffix}", f)
        saved.append((path, f.name[:150]))
    pending = request.session.get(PENDING_KEY, {})
    pending[token] = saved
    request.session[PENDING_KEY] = pending
    return token


def _take_files(request, token):
    pending = request.session.get(PENDING_KEY, {})
    saved = pending.pop(token, []) if token else []
    request.session[PENDING_KEY] = pending
    return saved


def _attach_files(cv, uploads, kept):
    for f in uploads:
        CVFile.objects.create(branch_id=cv.branch_id, cv=cv, file=f, original_name=f.name[:150])
    for path, name in kept:
        if default_storage.exists(path):
            with default_storage.open(path, "rb") as handle:
                CVFile.objects.create(branch_id=cv.branch_id, cv=cv, file=File(handle, name=name), original_name=name)
            default_storage.delete(path)


def _add_cv(candidate, received, user, uploads, kept, post=None):
    cv = received.save(commit=False)
    cv.branch_id, cv.candidate, cv.entered_by = candidate.branch_id, candidate, user
    cv.post = post or candidate.post
    cv.save()
    _attach_files(cv, uploads, kept)
    if cv.received_on >= candidate.last_received_on or candidate.binned_at:
        candidate.last_received_on = max(candidate.last_received_on, cv.received_on)
        candidate.binned_at = None  # a new CV brings the person back from the Bin; the two years start again
        candidate.save(update_fields=["last_received_on", "binned_at", "updated_at"])
    return cv


@login_required
def add(request):
    """Add a CV (steps 1–3): when and how it came, its photos, the person's details, relevant or not."""
    branch = _branch(request, S.ADD_PERM)
    form = CandidateForm(request.POST or None, branch=branch)
    received = ReceivedForm(request.POST or None, request.FILES or None)
    sets = candidate_formsets(request.POST if request.method == "POST" else None)
    same, token = None, request.POST.get("pending", "")
    if (
        request.method == "POST"
        and form.is_valid()
        and received.is_valid()
        and all(s.is_valid() for s in sets.values())
    ):
        choice = request.POST.get("same_person", "")
        same = S.find_same_person(branch, form.cleaned_data["mobile"], form.cleaned_data["cnic"])
        uploads = received.cleaned_data["files"]
        if same and choice not in ("attach", "new"):
            # Same mobile or CNIC already in the CV bank: ask before saving (R8, one record per person).
            kept_token = _keep_files(request, uploads) if uploads else token
            return render(
                request, "hiring/add.html", _add_context(request, branch, form, received, sets, same, kept_token)
            )
        kept = _take_files(request, token)
        with transaction.atomic():
            if same and choice == "attach":
                candidate = same
                cv = _add_cv(candidate, received, request.user, uploads, kept, post=form.cleaned_data["post"])
                messages.success(
                    request,
                    _("CV No. %(no)s added to %(n)s's record. Write the number on the CV.")
                    % {"no": cv.number, "n": candidate.full_name},
                )
            else:
                candidate = form.save(commit=False)
                candidate.branch, candidate.created_by = branch, request.user
                candidate.last_received_on = received.cleaned_data["received_on"]
                candidate.save()
                for s in sets.values():
                    s.instance = candidate
                    for item in s.save(commit=False):
                        item.branch_id = branch.id
                        item.save()
                    for item in s.deleted_objects:
                        item.delete()
                cv = _add_cv(candidate, received, request.user, uploads, kept)
                messages.success(
                    request,
                    _("CV No. %(no)s saved for %(n)s. Write the number on the CV.")
                    % {"no": cv.number, "n": candidate.full_name},
                )
        if request.POST.get("next") == "add":
            return redirect("hiring:add")
        return redirect("hiring:candidate", candidate.pk)
    return render(request, "hiring/add.html", _add_context(request, branch, form, received, sets, same, token))


def _add_context(request, branch, form, received, sets, same, token):
    context = {"form": form, "received": received, "sets": sets, "same": same, "pending": token, "branch": branch}
    if not form.is_bound:  # R93-5: Add / Import CVs is one page; the import part sits on top of the empty form
        context.update(_import_context(branch))
        context["with_import"] = True
    return context


@login_required
def edit(request, pk):
    branch = _branch(request, S.EDIT_PERM)
    candidate = _candidate(branch, pk)
    form = CandidateForm(request.POST or None, instance=candidate, branch=branch)
    sets = candidate_formsets(request.POST if request.method == "POST" else None, instance=candidate)
    if request.method == "POST" and form.is_valid() and all(s.is_valid() for s in sets.values()):
        with transaction.atomic():
            form.save()
            for s in sets.values():
                for item in s.save(commit=False):
                    item.branch_id = branch.id
                    item.save()
                for item in s.deleted_objects:
                    item.delete()
        messages.success(request, _("Saved."))
        return redirect("hiring:candidate", candidate.pk)
    return render(request, "hiring/edit.html", {"form": form, "sets": sets, "candidate": candidate})


def _save_teaching(request, c):
    """R89-5: Can teach and Level ticked in the CV pop-up / page; says which open vacancies the CV now matches."""
    fits = S.save_teaching(c, request.POST.getlist("subjects"), request.POST.getlist("levels"))
    if fits:
        names = ", ".join(str(v) for v in fits[:4])
        messages.success(request, _("Can teach saved. Now in Matching CVs of: %(v)s.") % {"v": names})
    else:
        messages.success(request, _("Can teach saved. No open vacancy matches it yet."))


def _teach_choices(c):
    from .models import LEVELS, SUBJECTS

    return {
        "subjects": [(k, label, k in (c.subjects or [])) for k, label in SUBJECTS],
        "levels": [(k, label, k in (c.levels or [])) for k, label in LEVELS],
    }


@login_required
def candidate(request, pk):
    branch = _branch(request)
    c = _candidate(branch, pk)
    can = _can(request, branch)
    received = ReceivedForm(request.POST or None, request.FILES or None, prefix="cv")
    if request.method == "POST":
        action = request.POST.get("action")
        if action == "relevance" and can["edit"]:
            value = request.POST.get("relevance")
            if value in Candidate.Relevance.values:
                c.relevance, c.relevance_note = value, request.POST.get("relevance_note", "")[:200]
                c.save(update_fields=["relevance", "relevance_note", "updated_at"])
                messages.success(request, _("Marked %(r)s.") % {"r": c.get_relevance_display()})
        elif action == "teach" and can["edit"]:
            _save_teaching(request, c)
        elif action == "add_cv" and can["add"]:
            if received.is_valid():
                cv = _add_cv(c, received, request.user, received.cleaned_data["files"], [])
                messages.success(request, _("CV No. %(no)s added. Write the number on the CV.") % {"no": cv.number})
            else:
                messages.error(request, _("Check the date and the files."))
        elif action == "bin" and can["bin"] and c.status != Candidate.Status.HIRED:
            c.binned_at = timezone.now()
            c.save(update_fields=["binned_at", "updated_at"])
            messages.success(request, _("%(n)s moved to the Bin. It is deleted after 30 days.") % {"n": c.full_name})
            return redirect("hiring:index")
        elif action == "restore" and can["bin"]:
            c.binned_at = None
            c.save(update_fields=["binned_at", "updated_at"])
            messages.success(request, _("Taken out of the Bin."))
        elif action == "shortlist" and can["move"]:
            vacancy = Vacancy.objects.filter(branch=branch, pk=request.POST.get("vacancy") or 0).first()
            if vacancy:
                S.shortlist(vacancy, [c], request.user)
                messages.success(request, _("Shortlisted for %(v)s.") % {"v": vacancy})
        else:
            raise PermissionDenied
        return redirect("hiring:candidate", c.pk)
    apps = c.applications.select_related("vacancy__post").prefetch_related("steps")
    S.with_cv_numbers([c])
    shown_cv, files = S.latest_files(c)  # R88-5: the CV beside the details
    return render(
        request,
        "hiring/candidate.html",
        {
            "c": c,
            "shown_cv": shown_cv,
            "files": files,
            "cvs": c.cvs.select_related("post", "entered_by").prefetch_related("files"),
            "applications": apps,
            "received": received,
            "open_vacancies": Vacancy.objects.filter(branch=branch, status=Vacancy.Status.OPEN).exclude(
                applications__candidate=c
            ),
            "relevances": Candidate.Relevance.choices,
            "can": can,
            "keep_until": c.last_received_on + dt.timedelta(days=730),
            "unanswered": c.unanswered_calls(),
            "teach": _teach_choices(c),
        },
    )


@login_required
@xframe_options_sameorigin  # R84-7: the PDF opens inside the "check new CVs" screen
def cv_file(request, file_id):
    """CV files are private: only people who may see this branch's CV bank open them."""
    branch = _branch(request)
    f = get_object_or_404(CVFile, branch=branch, pk=file_id)
    return FileResponse(f.file.open("rb"), filename=f.original_name or Path(f.file.name).name)


@login_required
@xframe_options_sameorigin  # R88: opened in a pop-up (an iframe) on the CV bank and vacancy pages
def peek(request, pk):
    """R88-2/3/4: a CV in a pop-up — the CV on one side, the main details and Relevant / Keep for later / Not relevant
    (and Shortlist for the vacancy the list belongs to) on the other; one press saves and closes the pop-up. Without
    JavaScript the same page opens in a new tab."""
    branch = _branch(request)
    c = _candidate(branch, pk)
    can = _can(request, branch)
    vacancy = None
    if (request.GET.get("vacancy") or "").isdigit():
        vacancy = Vacancy.objects.filter(branch=branch, status=Vacancy.Status.OPEN, pk=request.GET["vacancy"]).first()
    in_vacancy = bool(vacancy and c.applications.filter(vacancy=vacancy).exists())
    popup = request.GET.get("popup") == "1"
    if request.method == "POST":
        value = request.POST.get("relevance", "")
        if request.POST.get("action") == "teach" and can["edit"]:
            _save_teaching(request, c)  # R89-5: stays in the pop-up, so Shortlist can follow
            return redirect(request.get_full_path())
        if request.POST.get("action") == "shortlist" and can["move"] and vacancy and not in_vacancy:
            S.shortlist(vacancy, [c], request.user)
            messages.success(request, _("%(n)s shortlisted for %(v)s.") % {"n": c.full_name, "v": vacancy})
        elif value in Candidate.Relevance.values and value != Candidate.Relevance.UNCHECKED and can["edit"]:
            c.relevance, c.relevance_note = value, request.POST.get("relevance_note", "")[:200]
            c.save(update_fields=["relevance", "relevance_note", "updated_at"])
            messages.success(request, _("%(n)s: %(r)s.") % {"n": c.full_name, "r": c.get_relevance_display()})
        else:
            raise PermissionDenied
        if popup:  # close the pop-up: the page behind it opens again with the change and the message
            return render(request, "hiring/peek_done.html")
        return redirect("hiring:candidate", c.pk)
    S.with_cv_numbers([c])
    cv, files = S.latest_files(c)
    return render(
        request,
        "hiring/peek.html",
        {"c": c, "cv": cv, "files": files, "can": can, "vacancy": vacancy, "in_vacancy": in_vacancy, "popup": popup,
         "teach": _teach_choices(c), "fits_vacancy": bool(vacancy and S.matching(vacancy).filter(pk=c.pk).exists()),
         "choices": [(v, label) for v, label in Candidate.Relevance.choices if v != Candidate.Relevance.UNCHECKED]},
    )  # fmt: skip


# --- Vacancies ------------------------------------------------------------------------------------------


@login_required
def vacancies(request):
    branch = _branch(request, "hiring.view_vacancy")
    can = _can(request, branch)
    form = VacancyForm(request.POST or None, branch=branch)
    if request.method == "POST":
        if not can["vacancy"]:
            raise PermissionDenied
        if form.is_valid():
            v = form.save(commit=False)
            v.branch, v.created_by = branch, request.user
            v.save()
            messages.success(request, _("Vacancy opened. Matching CVs are listed below."))
            return redirect("hiring:vacancy", v.pk)
    rows = list(
        Vacancy.objects.filter(branch=branch)
        .select_related("post", "campus")
        .annotate(
            people=Count("applications"),
            # R93-10 (lead, 22 Dec 2026): a card for each open vacancy with how far its people have got
            n_short=Count("applications", filter=Q(applications__stage__in=["shortlisted", "called"])),
            n_interview=Count("applications", filter=Q(applications__stage__in=["interview", "demo"])),
            n_selected=Count("applications", filter=Q(applications__stage__in=["selected", "joined"])),
        )
        .order_by("status", "-created_at")
    )
    open_rows = [v for v in rows if v.status == Vacancy.Status.OPEN]
    for v in open_rows:
        v.n_matching = S.matching(v).count()
    other = [v for v in rows if v.status != Vacancy.Status.OPEN]
    context = {"rows": rows, "open_rows": open_rows, "other": other, "form": form, "can": can}
    return render(request, "hiring/vacancies.html", context)


@login_required
def vacancy(request, pk):
    branch = _branch(request, "hiring.view_vacancy")
    v = get_object_or_404(Vacancy.objects.select_related("post", "campus"), branch=branch, pk=pk)
    can = _can(request, branch)
    can["call"] = request.user.has_branch_perm("hiring.add_candidatecall", branch.id)
    if request.method == "POST":
        action = request.POST.get("action")
        if action in ("no_answer", "spoke"):  # R84-8: the buttons on the board's cards
            app = get_object_or_404(Application, vacancy=v, pk=request.POST.get("application") or 0)
            if not can["call"]:
                raise PermissionDenied
            if action == "no_answer":
                S.log_call(app.candidate, CandidateCall.Result.NO_ANSWER, request.user, application=app)
                messages.success(request, _("%(n)s: did not pick up.") % {"n": app.candidate})
            else:
                note = request.POST.get("note", "")[:200]
                S.log_call(app.candidate, CandidateCall.Result.PICKED, request.user, note, application=app)
                step = StepForm(request.POST)
                when = step.cleaned_data.get("interview_at") if step.is_valid() else None
                if when and can["move"] and app.is_open:
                    S.move(app, Application.Stage.INTERVIEW, request.user, note, interview_at=when)
                    messages.success(
                        request,
                        _("%(n)s: interview on %(d)s.")
                        % {"n": app.candidate, "d": timezone.localtime(when).strftime("%d %b, %I:%M %p")},
                    )
                else:
                    messages.success(request, _("%(n)s: spoke.") % {"n": app.candidate})
            return redirect("hiring:vacancy", v.pk)
        if not can["move"]:
            raise PermissionDenied
        if action == "shortlist":
            ids = [i for i in request.POST.getlist("candidate") if i.isdigit()]
            added = S.shortlist(v, Candidate.objects.filter(branch=branch, pk__in=ids), request.user)
            messages.success(request, _("%(n)s shortlisted.") % {"n": added}) if added else messages.error(
                request, _("Tick the CVs to shortlist.")
            )
        elif action == "move":  # older pages; the step page (hiring:application) is the one used now
            app = get_object_or_404(Application, vacancy=v, pk=request.POST.get("application") or 0)
            step = StepForm(request.POST)
            stage = request.POST.get("stage", "")
            if step.is_valid() and stage in Application.Stage.values and stage != Application.Stage.JOINED:
                details = {f: step.cleaned_data.get(f) for f in STAGE_FIELDS.get(stage, [])}
                S.move(app, stage, request.user, step.cleaned_data.get("note") or "", **details)
                messages.success(request, _("%(n)s: %(s)s.") % {"n": app.candidate, "s": app.get_stage_display()})
            else:
                messages.error(request, _("Check the date and time."))
        elif action in ("close", "reopen") and can["vacancy"]:
            v.status = Vacancy.Status.CLOSED if action == "close" else Vacancy.Status.OPEN
            v.save(update_fields=["status", "updated_at"])
        return redirect("hiring:vacancy", v.pk)
    apps = list(v.applications.select_related("candidate").prefetch_related("steps"))
    S.with_cv_numbers([a.candidate for a in apps])
    for a in apps:
        a.unanswered = a.candidate.unanswered_calls()
        a.sheet_or_none = InterviewSheet.objects.filter(application=a).first() if can["sheet_view"] else None
        a.invite = invite_link(a, branch)
    board = [(value, label, [a for a in apps if a.stage == value]) for value, label in Application.Stage.choices
             if value in Application.BOARD]  # fmt: skip
    out = [a for a in apps if a.stage not in Application.BOARD]
    matching = []
    if v.status == Vacancy.Status.OPEN:
        matching = S.with_cv_files(S.with_cv_numbers(_with_calls(list(S.matching(v)[:100]))))
        S.earlier_interviews(matching, v)  # R93-11: an interview or demo already held for another vacancy
    return render(
        request,
        "hiring/vacancy.html",
        {
            "v": v,
            "board": board,
            "out": out,
            "matching": matching,
            "relevant_count": sum(1 for c in matching if c.relevance == Candidate.Relevance.RELEVANT),
            "steps": [
                (_("Matching CVs"), len(matching)),
                (_("Shortlisted"), sum(1 for a in apps if a.stage in ("shortlisted", "called"))),
                (_("Interview / demo"), sum(1 for a in apps if a.stage in ("interview", "demo"))),
                (_("Selected"), sum(1 for a in apps if a.stage in ("selected", "joined"))),
            ],
            "stages": [(s, label) for s, label in Application.Stage.choices if s != Application.Stage.JOINED],
            "can": can,
        },
    )


def invite_link(app, branch):
    """R84-9 (lead, 19 Dec 2026): a WhatsApp message to the candidate with the interview / demo date and time, what
    to bring, from the school (free wa.me link). "" when there is no time yet or no Pakistani mobile."""
    from apps.core.templatetags.tasems_tags import wa_link
    from apps.notices.messaging import whatsapp_link

    if not app.interview_at or not app.is_open or not wa_link(app.candidate.mobile):
        return ""
    when = timezone.localtime(app.interview_at)
    place = app.vacancy.campus.name if app.vacancy.campus_id else branch.name
    text = _(
        "Assalamualaikum %(n)s,\nThe Arqam Schools (%(p)s): your interview for %(post)s is on %(d)s at %(t)s."
    ) % {"n": app.candidate.full_name, "p": place, "post": app.vacancy.post, "d": when.strftime("%A %d %B %Y"),
         "t": when.strftime("%I:%M %p")}  # fmt: skip
    if app.demo_class:
        text += "\n" + _("Demo lesson: %(c)s.") % {"c": app.demo_class}
    text += "\n" + _("Please bring your CNIC, your CV and copies of your degrees. Thank you.")
    return whatsapp_link(app.candidate.mobile, text)


@login_required
def application(request, application_id):
    """One candidate in one vacancy: calls made (picked up or not, as often as needed) and moving to the next step."""
    branch = _branch(request, "hiring.view_application")
    app = get_object_or_404(
        Application.objects.select_related("candidate", "vacancy__post", "vacancy__campus"), branch=branch,
        pk=application_id,
    )  # fmt: skip
    can = _can(request, branch)
    can["call"] = request.user.has_branch_perm("hiring.add_candidatecall", branch.id)
    if request.method == "POST":
        action = request.POST.get("action")
        if action == "call" and can["call"]:
            result = request.POST.get("result", "")
            if result in CandidateCall.Result.values:
                S.log_call(app.candidate, result, request.user, request.POST.get("note", ""), application=app)
                messages.success(request, _("Call saved: %(r)s.") % {"r": CandidateCall.Result(result).label})
            else:
                messages.error(request, _("Choose what happened on the call."))
        elif action == "move" and can["move"]:
            stage = request.POST.get("stage", "")
            step = StepForm(request.POST)  # not bound to the application: only the step's own details are kept
            if stage in Application.Stage.values and stage != Application.Stage.JOINED and step.is_valid():
                wanted = STAGE_FIELDS.get(stage, [])
                details = {f: step.cleaned_data.get(f) for f in wanted}
                S.move(app, stage, request.user, step.cleaned_data.get("note") or "", **details)
                messages.success(request, _("%(n)s: %(s)s.") % {"n": app.candidate, "s": app.get_stage_display()})
                return redirect("hiring:vacancy", app.vacancy_id)
            messages.error(request, _("Choose the step and check the date and time."))
        else:
            raise PermissionDenied
        return redirect("hiring:application", app.pk)
    app.refresh_from_db()
    return render(
        request,
        "hiring/application.html",
        {
            "app": app,
            "c": app.candidate,
            "steps": app.steps.select_related("by"),
            "calls": app.candidate.calls.select_related("by", "application__vacancy__post"),
            "unanswered": app.candidate.unanswered_calls(),
            "results": CandidateCall.Result.choices,
            "stages": [(v, label) for v, label in Application.Stage.choices if v != Application.Stage.JOINED],
            "stage_fields": STAGE_FIELDS,
            "sheet": InterviewSheet.objects.filter(application=app).first() if can["sheet_view"] else None,
            "invite": invite_link(app, branch),
            "can": can,
        },
    )


def _with_calls(candidates):
    for c in candidates:
        c.unanswered = c.unanswered_calls()
    return candidates


@login_required
def sheet(request, application_id):
    """The Demo and Interview Evaluation (R51; first mark sheet R8-14): 10 criteria × 5 = 50, the result by the rule,
    strengths, improvement, training and the principal's decision."""
    import json

    from .models import CRITERIA, LEGACY_MARKS

    branch = _branch(request, S.SHEET_VIEW_PERM)
    app = get_object_or_404(Application.objects.select_related("candidate", "vacancy__post"), branch=branch,
                            pk=application_id)  # fmt: skip
    current = InterviewSheet.objects.filter(application=app).first()
    can_edit = request.user.has_branch_perm(S.SHEET_PERM, branch.id)
    form = InterviewSheetForm(request.POST or None, instance=current)
    if request.method == "POST":
        if not can_edit:
            raise PermissionDenied
        if form.is_valid():
            s = form.save(commit=False)
            s.branch_id, s.application, s.by = branch.id, app, request.user
            for f, _h, _m in LEGACY_MARKS:  # a first-version sheet saved again becomes a new one
                setattr(s, f, None)
            s.save()
            decision = {"select": "selected", "reject": "rejected"}.get(s.decision)
            note = _("Evaluation: %(t)s / %(o)s, %(r)s") % {"t": s.total, "o": s.OUT_OF, "r": s.result_label}
            if decision and app.stage != decision and app.is_open:
                S.move(app, decision, request.user, note)
            messages.success(request, note)
            return redirect("hiring:vacancy", app.vacancy_id)
    parts = {f: part for f, _h, part in CRITERIA}
    score_fields = [{"field": form[f], "part": parts[f], "n": i} for i, (f, _h, _m) in enumerate(MARKS, 1)]
    legacy = [(label, getattr(current, f), m) for f, label, m in LEGACY_MARKS] if current and current.is_legacy else []
    return render(
        request,
        "hiring/sheet.html",
        {"app": app, "form": form, "current": current, "can_edit": can_edit, "score_fields": score_fields,
         "parts": [("demo", _("A · Demo lesson")), ("interview", _("B · Interview"))], "legacy": legacy,
         "score_names": json.dumps([f for f, _h, _m in MARKS]), "results": InterviewSheet.RESULTS},
    )  # fmt: skip


@login_required
def interviews(request):
    branch = _branch(request, "hiring.view_application")
    today = timezone.localdate()
    start = timezone.make_aware(dt.datetime.combine(today, dt.time.min))
    rows = (
        Application.objects.filter(branch=branch, interview_at__gte=start, stage__in=Application.OPEN_STAGES)
        .select_related("candidate", "vacancy__post")
        .order_by("interview_at")
    )
    return render(request, "hiring/interviews.html", {"rows": rows, "today": today})


@login_required
def report(request):
    branch = _branch(request)
    today = timezone.localdate()
    since = (today.replace(day=1) - dt.timedelta(days=150)).replace(day=1)
    cvs = CandidateCV.objects.filter(branch=branch, received_on__gte=since)
    months = Counter((cv.received_on.year, cv.received_on.month) for cv in cvs.only("received_on"))
    month_rows = []
    d = since
    while d <= today:
        month_rows.append((d, months.get((d.year, d.month), 0)))
        d = (d.replace(day=28) + dt.timedelta(days=4)).replace(day=1)
    by_channel = cvs.values("channel").annotate(n=Count("id")).order_by("-n")
    channel_names = dict(CandidateCV.Channel.choices)
    filled = Vacancy.objects.filter(branch=branch, status=Vacancy.Status.FILLED, filled_on__isnull=False)
    days = [(v.filled_on - v.created_at.date()).days for v in filled]
    return render(
        request,
        "hiring/report.html",
        {
            "month_rows": month_rows,
            "most": max([n for _d, n in month_rows] or [1]) or 1,
            "by_channel": [(channel_names.get(r["channel"], r["channel"]), r["n"]) for r in by_channel],
            "open": Vacancy.objects.filter(branch=branch, status=Vacancy.Status.OPEN).select_related("post"),
            "bank": Candidate.objects.filter(branch=branch, binned_at__isnull=True).count(),
            "relevant": Candidate.objects.filter(branch=branch, binned_at__isnull=True, relevance="relevant").count(),
            "hired": Candidate.objects.filter(branch=branch, status=Candidate.Status.HIRED).count(),
            "days_to_fill": round(sum(days) / len(days)) if days else None,
            "since": since,
        },
    )


@login_required
def bin_view(request):
    branch = _branch(request)
    can = _can(request, branch)
    if request.method == "POST":
        if not can["bin"]:
            raise PermissionDenied
        c = get_object_or_404(Candidate, branch=branch, pk=request.POST.get("candidate") or 0, binned_at__isnull=False)
        if request.POST.get("action") == "restore":
            c.binned_at = None
            c.save(update_fields=["binned_at", "updated_at"])
            messages.success(request, _("%(n)s taken out of the Bin.") % {"n": c.full_name})
        elif request.POST.get("action") == "delete":
            name = c.full_name
            S.delete_candidate(c)
            messages.success(request, _("%(n)s deleted.") % {"n": name})
        return redirect("hiring:bin")
    rows = Candidate.objects.filter(branch=branch, binned_at__isnull=False).select_related("post")
    for c in rows:
        c.goes_on = (c.binned_at + dt.timedelta(days=30)).date()
    return render(request, "hiring/bin.html", {"rows": rows, "can": can})


@login_required
def posts(request):
    """Setup → Hiring posts: the list of posts people apply for (one list for the network)."""
    branch = current_branch(request)
    if branch is None or not request.user.has_branch_perm("hiring.view_post", branch.id):
        raise PermissionDenied
    can_edit = request.user.is_superuser or request.user.has_branch_perm(S.POST_PERM, branch.id)
    form = PostForm(request.POST or None)
    if request.method == "POST":
        if not can_edit:
            raise PermissionDenied
        if request.POST.get("action") == "toggle":
            p = get_object_or_404(Post, pk=request.POST.get("post") or 0)
            p.is_active = not p.is_active
            p.save(update_fields=["is_active", "updated_at"])
        elif form.is_valid():
            form.save()
            messages.success(request, _("Post added."))
        else:
            messages.error(request, _("Give the post a name that is not in the list yet."))
        return redirect("hiring:posts")
    return render(request, "hiring/posts.html", {"rows": Post.objects.all(), "form": form, "can_edit": can_edit})


def staff_link(candidate):
    return f"{reverse('hr:employee_new')}?candidate={candidate.pk}"


# --- Import CVs (Excel or ZIP made with Claude from TASEMS's template; lead, 13 Nov 2026) ---------------
IMPORT_KEY = "hiring_import"


def _import_context(branch):
    from django.template.loader import render_to_string

    posts = [p.name for p in Post.objects.filter(is_active=True)]
    prompt = render_to_string(
        "hiring/claude_prompt.txt",
        {"today": timezone.localdate().strftime("%d/%m/%Y"), "posts": posts,
         "subjects": [str(label) for _c, label in SUBJECTS], "levels": [str(label) for _c, label in LEVELS]},
    )  # fmt: skip
    return {"branch": branch, "prompt": prompt.strip(), "channels": CandidateCV.Channel.choices}


@login_required
def import_cvs(request):
    """Upload a filled CV template (or a ZIP of it with the CV files); check; then import."""
    from . import importer

    branch = _branch(request, S.ADD_PERM)
    context = _import_context(branch)
    if request.method == "POST" and request.POST.get("token"):
        saved = request.session.get(IMPORT_KEY, {}).get(request.POST["token"])
        if not saved or not default_storage.exists(saved["path"]):
            messages.error(request, _("The upload is no longer there. Choose the file again."))
            return redirect("hiring:import")
        with default_storage.open(saved["path"], "rb") as handle:
            content = handle.read()
        result, files = importer.check(saved["name"], content, branch=branch, default_channel=saved.get("channel", ""))
        new, added, numbers = importer.run_import(result, files, branch=branch, user=request.user)
        default_storage.delete(saved["path"])
        messages.success(
            request,
            _(
                "Imported: %(n)s new candidates, %(a)s CVs added to people already in the CV bank. "
                "CV numbers %(f)s to %(t)s."
            )
            % {"n": new, "a": added, "f": min(numbers, default="—"), "t": max(numbers, default="—")},
        )
        if result.skipped:
            messages.info(
                request,
                _("%(s)s CVs were already in TASEMS and were not added again.") % {"s": len(result.skipped)},
            )
        return redirect("hiring:index")
    if request.method == "POST":
        upload = request.FILES.get("file")
        if upload is None or not upload.name.lower().endswith((".xlsx", ".zip")):
            messages.error(request, _("Choose the filled template (.xlsx) or a ZIP of it with the CV files."))
            return redirect("hiring:import")
        if upload.size > 200 * 1024 * 1024:
            messages.error(request, _("The file is larger than 200 MB. Import the CVs in smaller groups."))
            return redirect("hiring:import")
        content = upload.read()
        channel = request.POST.get("channel", "")
        channel = channel if channel in CandidateCV.Channel.values else ""
        result, files = importer.check(upload.name, content, branch=branch, default_channel=channel)
        token = secrets.token_hex(8)
        path = default_storage.save(f"private/hiring-pending/import-{token}{Path(upload.name).suffix.lower()}",
                                    File(io.BytesIO(content), name=upload.name))  # fmt: skip
        pending = request.session.get(IMPORT_KEY, {})
        pending[token] = {"path": path, "name": upload.name, "channel": channel}
        request.session[IMPORT_KEY] = pending
        context.update(result=result, token=token, filename=upload.name, file_count=len(files), channel=channel)
    else:  # R93-5: nothing to check yet: the upload sits at the top of Add / Import CVs
        return redirect("hiring:add")
    return render(request, "hiring/import.html", context)


@login_required
def import_template(request):
    from django.http import HttpResponse

    from . import importer

    _branch(request, S.ADD_PERM)
    response = HttpResponse(
        importer.template_workbook(),
        content_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
    )
    response["Content-Disposition"] = 'attachment; filename="CV-template.xlsx"'
    return response


@login_required
def import_skill(request):
    """The Claude skill: SKILL.md and the CV template in one ZIP (Claude → Settings → Capabilities → Skills)."""
    import zipfile

    from django.http import HttpResponse

    from . import importer

    _branch(request, S.ADD_PERM)
    folder = Path(__file__).resolve().parent / "skill"
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w", zipfile.ZIP_DEFLATED) as z:
        z.write(folder / "SKILL.md", "tasems-cv-reader/SKILL.md")
        z.writestr("tasems-cv-reader/CV-template.xlsx", importer.template_workbook())
    response = HttpResponse(buffer.getvalue(), content_type="application/zip")
    response["Content-Disposition"] = 'attachment; filename="tasems-cv-reader.zip"'
    return response


# --- R51: the Teacher Application Form online -------------------------------------------------------------------


def apply_online(request, token):
    """The public form (no sign-in) from the branch's link or QR code."""
    from apps.core.rls import branch_scope

    from . import online as O

    branch = O.branch_from(token)
    if branch is None:
        raise Http404
    with branch_scope([branch.id]):
        form = O.OnlineForm(request.POST or None, request.FILES or None, branch=branch)
        if request.method == "POST":
            if form.is_robot():
                return render(request, "hiring/apply_done.html", {"branch": branch})
            if O.too_many(branch):
                messages.error(request, _("Many forms were sent in the last hour. Please try again a little later."))
            elif form.is_valid():
                O.save(form)
                return render(request, "hiring/apply_done.html", {"branch": branch})
        return render(request, "hiring/apply.html", {"form": form, "branch": branch})


@login_required
def online_form(request):
    """The office: the branch's link and QR code for the online form, and the latest online applications."""
    import qrcode
    import qrcode.image.svg

    from . import online as O
    from .models import OnlineApplication

    branch = _branch(request, S.ADD_PERM)
    link = request.build_absolute_uri(reverse("apply_online", args=[O.token_for(branch)]))
    svg = qrcode.make(link, image_factory=qrcode.image.svg.SvgPathImage, box_size=10, border=2).to_string(
        encoding="unicode"
    )
    if request.GET.get("download") == "qr":
        response = HttpResponse(svg, content_type="image/svg+xml")
        response["Content-Disposition"] = 'attachment; filename="Teacher-application-form-QR.svg"'
        return response
    recent = OnlineApplication.objects.filter(branch=branch).select_related("cv__candidate", "cv__post")[:30]
    return render(request, "hiring/online_form.html", {"link": link, "qr": svg, "recent": recent, "branch": branch})

"""Joining and staff documents (Rounds 51 and 52, project lead 8 Dec 2026).

* Education, certificates / courses and experience are changed from the staff app only by request (R52): the staff
  member sends the new values with the document (degree, certificate, experience letter); the principal, admin or HR
  approves or rejects. An approved entry is locked — a new request is needed to change it again.
* Joining documents (R51): CNIC front and back, father's / spouse's CNIC front and back are uploaded in the app and
  checked in the office (Verified / Upload again). Hard copies are still taken.
* The Appointment and Employment Agreement: a reference number for the printed agreement, and the staff member's
  "I accept the terms" in the app with the date and time.
* Items issued to staff, probation reminders and resignations sent from the app.

Who checks: whoever may change staff records in the branch (principal, admin, HR — "hr.change_employee").
"""

import datetime as dt
import io
from pathlib import Path

from django.core.files.base import ContentFile
from django.db import transaction
from django.utils import timezone
from django.utils.translation import gettext_lazy as _

from apps.core.models import AuditEvent

from .models import (
    Agreement,
    Certificate,
    Employee,
    Experience,
    Qualification,
    RecordChange,
    Resignation,
    StaffDocument,
)

MAX_UPLOAD = 8 * 1024 * 1024
PROBATION_MONTHS = 3


# --- files ---------------------------------------------------------------------------------------------------------


def document_file(upload):
    """A photo or scan from the phone → a JPEG of at most 1800 px (readable, not huge), or the PDF as it is.
    ValueError with a message for the staff member when it is neither."""
    from PIL import Image, ImageOps, UnidentifiedImageError

    if upload.size > MAX_UPLOAD:
        raise ValueError(_("The file is too large (more than 8 MB)."))
    head = upload.read(5)
    upload.seek(0)
    if head == b"%PDF-":
        return ContentFile(upload.read(), name="document.pdf")
    try:
        image = Image.open(upload)
        image = ImageOps.exif_transpose(image).convert("RGB")
    except (UnidentifiedImageError, OSError):
        raise ValueError(_("Choose a photo (JPG or PNG) or a PDF.")) from None
    image.thumbnail((1800, 1800))
    out = io.BytesIO()
    image.save(out, "JPEG", quality=85)
    return ContentFile(out.getvalue(), name="document.jpg")


def is_pdf(field_file):
    return bool(field_file) and Path(field_file.name).suffix.lower() == ".pdf"


# --- R52: education, certificates / courses, experience by request ------------------------------------------------


def kinds():
    from .forms import CertificateForm, ExperienceForm, QualificationForm

    return {
        "education": (Qualification, QualificationForm, _("Degree or certificate (photo or PDF)")),
        "course": (Certificate, CertificateForm, _("Certificate (photo or PDF)")),
        "experience": (Experience, ExperienceForm, _("Experience letter (photo or PDF)")),
    }


def _json(value):
    if isinstance(value, dt.date):
        return value.isoformat()
    return "" if value is None else value


def entry_values(item, fields):
    return {f: _json(getattr(item, f)) for f in fields}


def _python(model, field, value):
    f = model._meta.get_field(field)
    if value in ("", None):
        return None if f.null else ""
    if f.get_internal_type() == "DateField":
        return dt.date.fromisoformat(value)
    return value


def pending_for(employee, kind, item_id):
    return RecordChange.objects.filter(
        employee=employee, kind=kind, item_id=item_id, status=RecordChange.Status.PENDING
    ).first()


@transaction.atomic
def ask_record(employee, kind, item, form, upload, user, replacing=None):
    """Saves the staff member's request to add (item None) or change an entry. `replacing`: a pending request being
    corrected (it is withdrawn and the new one takes its place). Returns (request, error)."""
    fields = list(form.cleaned_data)
    data = {f: _json(form.cleaned_data[f]) for f in fields}
    if item is not None:  # a ModelForm puts the new values on its instance while validating: read the saved one
        item = type(item).objects.get(pk=item.pk)
    before = entry_values(item, fields) if item else {}
    document = None
    if upload:
        try:
            document = document_file(upload)
        except ValueError as exc:
            return None, str(exc)
    keep_document = replacing.document.name if replacing is not None and replacing.document else ""
    if item is not None and data == before and document is None and not keep_document:
        return None, _("Nothing was changed.")
    old = replacing or (pending_for(employee, kind, item.pk) if item else None)
    if old is not None:
        old.status = RecordChange.Status.WITHDRAWN
        old.save(update_fields=["status", "updated_at"])
    req = RecordChange(
        branch_id=employee.branch_id, employee=employee, kind=kind,
        action=RecordChange.Action.CHANGE if item else RecordChange.Action.ADD,
        item_id=item.pk if item else None, data=data, before=before, requested_by=user,
    )  # fmt: skip
    if document is not None:
        req.document.save(document.name, document, save=False)
    elif keep_document:
        req.document.name = keep_document
    req.save()
    return req, ""


@transaction.atomic
def ask_remove(employee, kind, item, user):
    old = pending_for(employee, kind, item.pk)
    if old is not None:
        old.status = RecordChange.Status.WITHDRAWN
        old.save(update_fields=["status", "updated_at"])
    model, form_class, _label = kinds()[kind]
    return RecordChange.objects.create(
        branch_id=employee.branch_id, employee=employee, kind=kind, action=RecordChange.Action.REMOVE,
        item_id=item.pk, before=entry_values(item, form_class._meta.fields), requested_by=user,
    )  # fmt: skip


@transaction.atomic
def decide_record(req, user, approve, note=""):
    if req.status != RecordChange.Status.PENDING:
        raise ValueError(_("This request has already been decided."))
    model, _form, _label = kinds()[req.kind]
    if approve:
        item = model.objects.filter(pk=req.item_id, employee=req.employee).first() if req.item_id else None
        if req.action != RecordChange.Action.ADD and item is None:
            raise ValueError(_("This entry is no longer on the staff record."))
        if req.action == RecordChange.Action.REMOVE:
            item.delete()
        else:
            item = item or model(branch_id=req.branch_id, employee=req.employee)
            for field, value in req.data.items():
                setattr(item, field, _python(model, field, value))
            if req.document:
                item.document.name = req.document.name
            item.save()
            req.item_id = item.pk
        AuditEvent.objects.create(
            actor=user, action=AuditEvent.Action.UPDATE, model_label="hr.Employee", object_id=str(req.employee_id),
            object_repr=str(req.employee)[:255], branch_id=req.branch_id,
            changes={f"{req.kind} ({req.action}), asked by the staff member": {"from": req.before, "to": req.data},
                     "document": bool(req.document)},
        )  # fmt: skip
    req.status = RecordChange.Status.APPROVED if approve else RecordChange.Status.REJECTED
    req.decided_by, req.decided_at, req.note = user, timezone.now(), (note or "")[:200]
    req.save()
    return req


def entry_states(employee, kind, items):
    """For the app: each entry with its state, plus entries asked for and not yet approved.
    Returns (rows, pending_adds); a row is (item, pending request or None, last rejection or None)."""
    reqs = list(employee.record_changes.filter(kind=kind).order_by("-created_at"))
    rows = []
    for item in items:
        mine = [r for r in reqs if r.item_id == item.pk and r.action != RecordChange.Action.ADD]
        pending = next((r for r in mine if r.status == RecordChange.Status.PENDING), None)
        last = next((r for r in mine if r.status in (RecordChange.Status.APPROVED, RecordChange.Status.REJECTED)), None)
        rows.append((item, pending, last if last and last.status == RecordChange.Status.REJECTED else None))
    adds = [r for r in reqs if r.action == RecordChange.Action.ADD and r.status == RecordChange.Status.PENDING]
    refused = [
        r for r in reqs
        if r.action == RecordChange.Action.ADD and r.status == RecordChange.Status.REJECTED
        and r.decided_at and r.decided_at > timezone.now() - dt.timedelta(days=30)
    ]  # fmt: skip
    return rows, adds, refused


# --- R51: joining documents (CNIC images) -------------------------------------------------------------------------


APP_KINDS = (StaffDocument.Kind.CNIC_FRONT, StaffDocument.Kind.CNIC_BACK)  # R55: asked in the staff app


def documents_of(employee):
    """Per kind: (kind, label, the document shown — pending first, then verified, then the latest rejected, the one
    verified). CNIC front and back always; father's / spouse's CNIC (no longer asked, R55) only if one was uploaded."""
    docs = list(
        employee.documents.exclude(status=StaffDocument.Status.REPLACED)
        .exclude(kind=StaffDocument.Kind.OTHER)
        .order_by("-created_at")
    )
    out = []
    for kind, label in StaffDocument.Kind.choices:
        mine = [d for d in docs if d.kind == kind]
        if kind == StaffDocument.Kind.OTHER or (kind not in APP_KINDS and not mine):
            continue
        pick = (
            next((d for d in mine if d.status == StaffDocument.Status.PENDING), None)
            or next((d for d in mine if d.status == StaffDocument.Status.VERIFIED), None)
            or next(iter(mine), None)
        )
        verified = next((d for d in mine if d.status == StaffDocument.Status.VERIFIED), None)
        out.append((kind, label, pick, verified))
    return out


def other_documents(employee):
    """R55: documents the staff member named themselves (Domicile …), newest first; replaced ones left out."""
    return list(
        employee.documents.filter(kind=StaffDocument.Kind.OTHER)
        .exclude(status=StaffDocument.Status.REPLACED)
        .order_by("-created_at")
    )


@transaction.atomic
def upload_document(employee, kind, upload, user, title="", replaces=None):
    if kind not in APP_KINDS and kind != StaffDocument.Kind.OTHER:
        raise ValueError(_("Unknown document."))
    title = " ".join((title or "").split())[:80]
    if kind == StaffDocument.Kind.OTHER and not title:
        raise ValueError(_("Write the name of the document, e.g. Domicile."))
    content = document_file(upload)
    if kind == StaffDocument.Kind.OTHER:  # each one is its own; "upload again" replaces only that one
        if replaces:
            employee.documents.filter(
                kind=kind, pk=replaces, status__in=[StaffDocument.Status.PENDING, StaffDocument.Status.REJECTED]
            ).update(status=StaffDocument.Status.REPLACED, updated_at=timezone.now())
    else:
        employee.documents.filter(
            kind=kind, status__in=[StaffDocument.Status.PENDING, StaffDocument.Status.REJECTED]
        ).update(status=StaffDocument.Status.REPLACED, updated_at=timezone.now())
    doc = StaffDocument(branch_id=employee.branch_id, employee=employee, kind=kind, uploaded_by=user,
                        title=title if kind == StaffDocument.Kind.OTHER else "")  # fmt: skip
    doc.file.save(content.name, content, save=False)
    doc.save()
    return doc


@transaction.atomic
def decide_document(doc, user, verify, note=""):
    if doc.status != StaffDocument.Status.PENDING:
        raise ValueError(_("This document has already been checked."))
    if verify and doc.kind != StaffDocument.Kind.OTHER:  # the one verified before is now replaced by this one
        doc.employee.documents.filter(kind=doc.kind, status=StaffDocument.Status.VERIFIED).update(
            status=StaffDocument.Status.REPLACED, updated_at=timezone.now()
        )
    doc.status = StaffDocument.Status.VERIFIED if verify else StaffDocument.Status.REJECTED
    doc.decided_by, doc.decided_at, doc.note = user, timezone.now(), (note or "")[:200]
    doc.save()
    return doc


# --- R51: the agreement and the terms accepted in the app -------------------------------------------------------


def agreement_for(employee):
    from .models import TERMS_VERSION

    agreement, _created = Agreement.objects.get_or_create(
        employee=employee, version=TERMS_VERSION, defaults={"branch_id": employee.branch_id}
    )
    return agreement


@transaction.atomic
def accept_terms(employee, user):
    agreement = agreement_for(employee)
    if agreement.accepted_at is None:
        agreement.accepted_at, agreement.accepted_by = timezone.now(), user
        agreement.save(update_fields=["accepted_at", "accepted_by", "updated_at"])
    return agreement


# --- R51: probation, items, resignation -------------------------------------------------------------------------


def add_months(day, months):
    import calendar

    month = day.month - 1 + months
    year, month = day.year + month // 12, month % 12 + 1
    return dt.date(year, month, min(day.day, calendar.monthrange(year, month)[1]))


def review_date(employee):
    return employee.probation_review_on or add_months(employee.joined_on, PROBATION_MONTHS)


REMIND_DAYS = 180  # staff whose review date passed long ago (before R51) are not listed as due


def is_due(employee, today=None):
    """Working, not confirmed, the review date has come — within the last REMIND_DAYS days."""
    today = today or timezone.localdate()
    if employee.status != Employee.Status.ACTIVE or employee.confirmed_on or not employee.joined_on:
        return False
    review = review_date(employee)
    return today - dt.timedelta(days=REMIND_DAYS) <= review <= today


def probation_due(branch_id, today=None):
    """Working staff whose probation review date has come and whose service is not confirmed yet."""
    today = today or timezone.localdate()
    staff = Employee.objects.filter(
        branch_id=branch_id, status=Employee.Status.ACTIVE, confirmed_on__isnull=True,
        joined_on__gte=today - dt.timedelta(days=REMIND_DAYS + 400),
    )  # fmt: skip
    return [e for e in staff if is_due(e, today)]


def items_with(employee):
    return employee.items.filter(returned_on__isnull=True).order_by("-issued_on", "-id")


@transaction.atomic
def resign(employee, last_day, reason, user):
    employee.resignations.filter(status=Resignation.Status.PENDING).update(
        status=Resignation.Status.WITHDRAWN, updated_at=timezone.now()
    )
    return Resignation.objects.create(
        branch_id=employee.branch_id, employee=employee, last_day=last_day, reason=reason[:1000], sent_by=user
    )


def waiting_counts(branch_id):
    """For the office: how many requests, documents and resignations wait (one number on "Detail changes")."""
    from .models import ProfileChange

    return (
        ProfileChange.objects.filter(branch_id=branch_id, status=ProfileChange.Status.PENDING).count()
        + RecordChange.objects.filter(branch_id=branch_id, status=RecordChange.Status.PENDING).count()
        + StaffDocument.objects.filter(branch_id=branch_id, status=StaffDocument.Status.PENDING).count()
        + Resignation.objects.filter(branch_id=branch_id, status=Resignation.Status.PENDING).count()
    )


# --- R56: the staff app's "Still to do" list and uploads from the list (lead, 10 Dec 2026) ----------------------

# What an entry's document is called in the list ("Matric certificate", "Experience letter — Al-Huda School").
DOC_NAMES = {"education": _("certificate"), "course": _("certificate"), "experience": _("Experience letter")}
PERSONAL_NEEDED = (("father_name", _("father's name")), ("cnic", _("CNIC")), ("date_of_birth", _("date of birth")),
                   ("address", _("present address")))  # fmt: skip


def entry_name(kind, values):
    """A short name for an entry (an entry or the values of a request)."""
    get = values.get if isinstance(values, dict) else (lambda f, d="": getattr(values, f, d))
    if kind == "education":
        return get("degree", "") or str(dict(Qualification.Level.choices).get(get("level", ""), ""))
    if kind == "course":
        return get("name", "")
    return get("organisation", "")


def document_name(kind, values):
    name = entry_name(kind, values)
    if kind == "experience":
        return f"{DOC_NAMES[kind]} — {name}" if name else str(DOC_NAMES[kind])
    return f"{name} {DOC_NAMES[kind]}".strip()


def checklist(employee):
    """The staff member's file: what is still to do (with where to do it), what waits for the office, and how many
    parts are done. Each line: {"key", "title", "sub", "state" (todo / again / waiting / done), "do" (upload /
    open / add), "kind", "item", "request", "doc_kind", "note", "at"}."""
    from django.urls import reverse

    lines = []

    def line(key, title, state, sub="", do="", **extra):
        lines.append({"key": key, "title": title, "state": state, "sub": sub, "do": do, **extra})

    # 1. the terms
    accepted = employee.agreements.filter(accepted_at__isnull=False).first()
    line("terms", _("Accept the terms"), "done" if accepted else "todo", _('Read and tick "I accept"'), "open",
         url=reverse("staffapp:terms"))  # fmt: skip
    # 2. personal details
    asked = employee.profile_changes.filter(status="pending").first()
    missing = [str(label) for f, label in PERSONAL_NEEDED if not getattr(employee, f)]
    if asked:
        line("personal", _("Personal details"), "waiting", _("Change sent"), at=asked.created_at)
    elif missing:
        line("personal", _("Personal details"), "todo", _("Missing: %(m)s") % {"m": ", ".join(missing)}, "add",
             url=reverse("staffapp:about_change"))  # fmt: skip
    else:
        line("personal", _("Personal details"), "done")
    # 3. CNIC front and back
    for kind, label, doc, verified in documents_of(employee):
        if kind not in APP_KINDS:
            continue
        if doc is not None and doc.status == StaffDocument.Status.PENDING:
            line(kind, label, "waiting", at=doc.created_at)
        elif verified is not None:
            line(kind, label, "done")
        elif doc is not None and doc.status == StaffDocument.Status.REJECTED:
            line(kind, label, "again", doc.note, "upload", doc_kind=kind, note=doc.note)
        else:
            line(kind, label, "todo", _("Photo or PDF"), "upload", doc_kind=kind)
    # 4. education, certificates, experience: each entry needs its document
    for kind, (model, _form, _label) in kinds().items():
        items = list(model.objects.filter(employee=employee))
        rows, adds, refused = entry_states(employee, kind, items)
        if kind == "education" and not items and not adds:
            line("education", _("Education"), "todo", _("Add Matric, Inter, degree …"), "add",
                 url=reverse("staffapp:about_add", args=["education"]))  # fmt: skip
        for item, pending, rejected in rows:
            name = document_name(kind, item)
            if pending is not None:
                line(f"{kind}-{item.pk}", name if pending.document and not item.document else entry_name(kind, item),
                     "waiting", _("Sent"), at=pending.created_at)  # fmt: skip
            elif item.document:
                line(f"{kind}-{item.pk}", name, "done")
            elif rejected is not None:
                line(f"{kind}-{item.pk}", name, "again", rejected.note, "upload", kind=kind, item=item.pk,
                     note=rejected.note)  # fmt: skip
            else:
                line(f"{kind}-{item.pk}", name, "todo", _("Document missing"), "upload", kind=kind, item=item.pk)
        for r in adds:
            name = entry_name(kind, r.data)
            if r.document:
                line(f"{kind}-r{r.pk}", name, "waiting", _("Sent"), at=r.created_at)
            else:
                line(f"{kind}-r{r.pk}", document_name(kind, r.data), "todo", _("Sent without its document"), "upload",
                     kind=kind, request=r.pk)  # fmt: skip
    # 5. other documents (e.g. Domicile)
    for doc in other_documents(employee):
        if doc.status == StaffDocument.Status.PENDING:
            line(f"other-{doc.pk}", doc.title, "waiting", at=doc.created_at)
        elif doc.status == StaffDocument.Status.REJECTED:
            line(f"other-{doc.pk}", doc.title, "again", doc.note, "upload", doc_kind="other", replaces=doc.pk,
                 note=doc.note)  # fmt: skip
        else:
            line(f"other-{doc.pk}", doc.title, "done")
    todo = [x for x in lines if x["state"] in ("again", "todo")]
    todo.sort(key=lambda x: x["state"] != "again")  # asked again first
    waiting = [x for x in lines if x["state"] == "waiting"]
    done = sum(1 for x in lines if x["state"] == "done")
    parts = {}  # per part of "My file": how many to do / waiting
    for x in lines:
        key = x["key"].split("-")[0]
        part = "docs" if key in ("cnic_front", "cnic_back", "other") else key
        counts = parts.setdefault(part, {"todo": 0, "waiting": 0})
        if x["state"] in ("todo", "again"):
            counts["todo"] += 1
        elif x["state"] == "waiting":
            counts["waiting"] += 1
    return {"todo": todo, "waiting": waiting, "done": done, "total": len(lines), "parts": parts,
            "percent": round(100 * done / len(lines)) if lines else 100}  # fmt: skip


@transaction.atomic
def send_entry_document(employee, kind, upload, user, item=None, request=None):
    """R56: the document of an entry (or of a request still waiting), sent from the list in one step. For an entry
    it is a change request with the same details and the document; a request waiting gets the document added."""
    content = document_file(upload)
    model, form_class, _label = kinds()[kind]
    if request is not None:
        if request.status != RecordChange.Status.PENDING or request.action == RecordChange.Action.REMOVE:
            raise ValueError(_("This request is no longer waiting."))
        request.document.save(content.name, content, save=False)
        request.save()
        return request
    pending = pending_for(employee, kind, item.pk)
    if pending is not None and pending.action == RecordChange.Action.REMOVE:
        raise ValueError(_("You asked to remove this entry."))
    if pending is not None:  # a change already waiting: the document goes with it
        pending.document.save(content.name, content, save=False)
        pending.save()
        return pending
    fields = list(form_class._meta.fields)
    values = entry_values(item, fields)
    req = RecordChange(branch_id=employee.branch_id, employee=employee, kind=kind,
                       action=RecordChange.Action.CHANGE, item_id=item.pk, data=values, before=values,
                       requested_by=user)  # fmt: skip
    req.document.save(content.name, content, save=False)
    req.save()
    return req

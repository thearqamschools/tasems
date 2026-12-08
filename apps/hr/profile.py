"""Staff members' own changes to their personal details and photo (R31, project lead 2 Dec 2026).

The staff app sends a ProfileChange; nothing on the staff record changes until someone with the right to change
staff records approves it. EMP.code, designation, joining date, staff type, campus and status are shown in the app
but cannot be asked for (lead: "theek hai")."""

import datetime as dt
import io
import re

from django.core.files.base import ContentFile
from django.db import transaction
from django.utils import timezone
from django.utils.translation import gettext_lazy as _

from apps.core.models import AuditEvent

from .models import Employee, ProfileChange

# (field, label, kind) — the details a staff member may ask to change.
EDITABLE = [
    ("full_name", _("Full name"), "text"),
    ("father_name", _("Father's name"), "text"),
    ("husband_name", _("Spouse's name"), "text"),
    ("cnic", _("CNIC"), "cnic"),
    ("date_of_birth", _("Date of birth"), "date"),
    ("phone", _("Mobile"), "mobile"),
    ("alt_phone", _("Other phone"), "text"),
    ("guardian_phone", _("Father's / spouse's phone"), "text"),
    ("guardian_cnic", _("Father's / spouse's CNIC"), "cnic"),
    ("email", _("E-mail"), "email"),
    ("address", _("Present address"), "long"),
    ("permanent_address", _("Permanent address"), "long"),
    ("qualification", _("Last qualification"), "text"),
]
LABELS = {f: label for f, label, _k in EDITABLE}
MAX_PHOTO = 8 * 1024 * 1024


def shown(employee, field):
    value = getattr(employee, field)
    if isinstance(value, dt.date):
        return value.isoformat()
    return value or ""


def clean(field, kind, raw):
    """The value as it will be saved, or ValueError with a message for the staff member."""
    text = (raw or "").strip()
    if kind == "cnic" and text:
        digits = re.sub(r"\D", "", text)
        if len(digits) != 13:
            raise ValueError(_("CNIC must have 13 digits, e.g. 33100-1234567-1."))
        return digits
    if kind == "mobile" and text:
        from apps.staffapp.services import normalise_mobile

        mobile = normalise_mobile(text)
        if not mobile:
            raise ValueError(_("Write the mobile number like 03001234567."))
        return mobile
    if kind == "date" and text:
        try:
            day = dt.date.fromisoformat(text)
        except ValueError:
            raise ValueError(_("Choose the date from the calendar.")) from None
        if not dt.date(1940, 1, 1) <= day <= timezone.localdate():
            raise ValueError(_("This date of birth is not possible."))
        return day.isoformat()
    if kind == "email" and text and not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", text):
        raise ValueError(_("This e-mail address is not complete."))
    limit = Employee._meta.get_field(field).max_length
    return text[:limit] if limit else text


def photo_jpeg(upload):
    """A photo from the phone → a JPEG of at most 800 px, turned the right way up; ValueError if not a picture."""
    from PIL import Image, ImageOps, UnidentifiedImageError

    if upload.size > MAX_PHOTO:
        raise ValueError(_("The photo is too large (more than 8 MB)."))
    try:
        image = Image.open(upload)
        image = ImageOps.exif_transpose(image).convert("RGB")
    except (UnidentifiedImageError, OSError):
        raise ValueError(_("This file is not a photo. Choose a JPG or PNG picture.")) from None
    image.thumbnail((800, 800))
    out = io.BytesIO()
    image.save(out, "JPEG", quality=85)
    return ContentFile(out.getvalue(), name="photo.jpg")


def pending_for(employee):
    return ProfileChange.objects.filter(employee=employee, status=ProfileChange.Status.PENDING).first()


@transaction.atomic
def ask(employee, data, photo, user):
    """Saves the staff member's request: only fields that differ from the record. Returns (request or None, errors)."""
    changes, before, errors = {}, {}, {}
    for field, _label, kind in EDITABLE:
        if field not in data:
            continue
        try:
            value = clean(field, kind, data.get(field))
        except ValueError as exc:
            errors[field] = str(exc)
            continue
        if value != shown(employee, field):
            changes[field], before[field] = value, shown(employee, field)
    jpeg = None
    if photo:
        try:
            jpeg = photo_jpeg(photo)
        except ValueError as exc:
            errors["photo"] = str(exc)
    other = (data.get("other") or "").strip()[:2000]
    if errors:
        return None, errors
    if not changes and jpeg is None and not other:
        return None, {"general": _("Nothing was changed.")}
    old = pending_for(employee)
    if old is not None:  # one request at a time: the new one replaces the one still waiting
        old.status = ProfileChange.Status.WITHDRAWN
        old.save(update_fields=["status", "updated_at"])
    req = ProfileChange(branch_id=employee.branch_id, employee=employee, changes=changes, before=before, other=other,
                        requested_by=user)  # fmt: skip
    if jpeg is not None:
        req.photo.save("photo.jpg", jpeg, save=False)
    req.save()
    return req, {}


@transaction.atomic
def decide(req, user, approve, note=""):
    if req.status != ProfileChange.Status.PENDING:
        raise ValueError(_("This request has already been decided."))
    e = req.employee
    if approve:
        for field, value in req.changes.items():
            if field not in LABELS:
                continue
            if field == "date_of_birth":
                value = dt.date.fromisoformat(value) if value else None
            setattr(e, field, value)
        if req.photo:
            e.photo.save("photo.jpg", ContentFile(req.photo.read(), name="photo.jpg"), save=False)
        e.save()
        AuditEvent.objects.create(
            actor=user, action=AuditEvent.Action.UPDATE, model_label="hr.Employee", object_id=str(e.pk),
            object_repr=str(e)[:255], branch_id=e.branch_id,
            changes={"asked by the staff member": {k: {"from": req.before.get(k, ""), "to": v}
                                                   for k, v in req.changes.items()},
                     "photo": bool(req.photo)},
        )  # fmt: skip
    req.status = ProfileChange.Status.APPROVED if approve else ProfileChange.Status.REJECTED
    req.decided_by, req.decided_at, req.note = user, timezone.now(), (note or "")[:200]
    req.save()
    return req

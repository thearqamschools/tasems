"""Round 52 (project lead, 8 Dec 2026): in the staff app, education, certificates / courses and experience change only
by request; the principal, admin or HR approves; an approved entry can only be changed by a new request. Each entry
has its document (photo or PDF); CNIC front and back and father's / spouse's CNIC are uploaded and checked. Documents
are private."""

import io

import pytest
from django.core.files.uploadedfile import SimpleUploadedFile
from PIL import Image

from apps.accounts.models import Scope
from apps.hr.models import Employee, Qualification, RecordChange, StaffDocument

from .test_exam_documents import exam_setup  # noqa: F401 (fixture)
from .test_rls import app_role  # noqa: F401 (fixture)
from .test_round25 import app, sign_in  # noqa: F401 (fixture)

pytestmark = pytest.mark.django_db


def jpeg(name="doc.jpg"):
    out = io.BytesIO()
    Image.new("RGB", (40, 30), "white").save(out, "JPEG")
    return SimpleUploadedFile(name, out.getvalue(), content_type="image/jpeg")


def office_client(user):
    from django.test import Client

    c = Client()
    c.force_login(user)
    session = c.session
    session["mfa_verified"] = True
    session.save()
    return c


@pytest.fixture
def office(app, make_user, settings, tmp_path):  # noqa: F811
    settings.MEDIA_ROOT = tmp_path
    return office_client(make_user("principal", Scope.BRANCH, app["branch"]))


def test_education_by_request_with_document_and_approval(app, client, office):  # noqa: F811
    teacher = app["teacher"]
    sign_in(client)
    data = {"level": "bachelor", "degree": "BS English", "institute": "GCU", "year": "2015", "document": jpeg()}
    r = client.post("/staff-app/about/education/add/", data)
    assert r.status_code == 302
    req = RecordChange.objects.get(employee=teacher)
    assert req.status == "pending" and req.document and not Qualification.objects.filter(employee=teacher).exists()
    page = client.get("/staff-app/about/education/").content.decode()
    assert "BS English" in page and "waiting for approval" in page
    queue = office.get("/staff/changes/").content.decode()
    assert "BS English" in queue
    assert office.get("/staff/").status_code == 200
    office.post("/staff/changes/", {"type": "record", "id": req.id, "decision": "approve"})
    q = Qualification.objects.get(employee=teacher)
    assert q.degree == "BS English" and q.document.name == req.document.name
    # approved = locked: a change is a new request; the entry stays as approved until the office decides
    ask = client.post(f"/staff-app/about/education/{q.id}/", {"level": "master", "degree": "MA English"})
    assert ask.status_code == 302
    q.refresh_from_db()
    assert q.level == "bachelor"
    second = RecordChange.objects.get(employee=teacher, status="pending")
    office.post("/staff/changes/", {"type": "record", "id": second.id, "decision": "reject", "note": "Send the degree"})
    q.refresh_from_db()
    assert q.level == "bachelor"
    assert "Change not approved" in client.get("/staff-app/about/education/").content.decode()


def test_entry_documents_are_private(app, client, office, make_user):  # noqa: F811
    teacher = app["teacher"]
    sign_in(client)
    client.post("/staff-app/about/education/add/", {"level": "matric", "degree": "Matric", "document": jpeg()})
    req = RecordChange.objects.get(employee=teacher)
    office.post("/staff/changes/", {"type": "record", "id": req.id, "decision": "approve"})
    q = Qualification.objects.get(employee=teacher)
    assert client.get(f"/staff-app/about/education/{q.id}/document/").status_code == 200
    assert office.get(f"/staff/{teacher.id}/education/{q.id}/document/").status_code == 200
    other = make_user("class_teacher", Scope.BRANCH, app["branch"])
    assert office_client(other).get(f"/staff/{teacher.id}/education/{q.id}/document/").status_code in (302, 403, 404)
    assert "private/" in q.document.name


def test_cnic_images_uploaded_and_checked(app, client, office):  # noqa: F811
    teacher = app["teacher"]
    sign_in(client)
    page = client.get("/staff-app/about/documents/").content.decode()
    assert "CNIC" in page and "father" not in page.lower()  # R55: father's / spouse's CNIC no longer asked
    bad = client.post(
        "/staff-app/about/documents/", {"kind": "cnic_front", "file": SimpleUploadedFile("x.txt", b"hello")}
    )
    assert "Choose a photo" in bad.content.decode() or bad.status_code == 302
    client.post("/staff-app/about/documents/", {"kind": "cnic_front", "file": jpeg()})
    doc = StaffDocument.objects.get(employee=teacher, kind="cnic_front")
    assert doc.status == "pending"
    # rejecting needs a reason the staff member sees
    office.post("/staff/changes/", {"type": "document", "id": doc.id, "decision": "reject"})
    doc.refresh_from_db()
    assert doc.status == "pending"
    office.post("/staff/changes/", {"type": "document", "id": doc.id, "decision": "approve"})
    doc.refresh_from_db()
    assert doc.status == "verified"
    assert office.get(f"/staff/documents/{doc.id}/").status_code == 200
    assert client.get(f"/staff-app/about/documents/{doc.id}/").status_code == 200
    client.logout()
    assert client.get(f"/staff-app/about/documents/{doc.id}/").status_code in (302, 404)


def test_existing_entries_count_as_approved(app, client):  # noqa: F811
    teacher = app["teacher"]
    Qualification.objects.create(branch=teacher.branch, employee=teacher, level="master", degree="M.Ed")
    sign_in(client)
    page = client.get("/staff-app/about/education/").content.decode()
    assert "M.Ed" in page and "waiting for approval" not in page


def test_guardian_phone_and_cnic_on_staff_record(app, office):  # noqa: F811
    teacher = app["teacher"]
    teacher.guardian_phone, teacher.guardian_cnic = "03001112223", "3310012345671"
    teacher.save()
    html = office.get(f"/staff/{teacher.id}/").content.decode()
    assert "03001112223" in html and "33100-1234567-1" in html
    assert Employee._meta.get_field("guardian_cnic").max_length == 13

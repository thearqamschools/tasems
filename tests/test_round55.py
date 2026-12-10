"""Round 55 (project lead, 10 Dec 2026): staff app — the note above the terms no longer shows; My documents asks CNIC
front and back only, plus other documents the staff member names (e.g. Domicile); "Items with me" hidden."""

import pytest

from apps.hr.models import StaffDocument

from .test_exam_documents import exam_setup  # noqa: F401 (fixture)
from .test_round25 import app, sign_in  # noqa: F401 (fixture)
from .test_round52 import jpeg, office, office_client  # noqa: F401 (fixture)

pytestmark = pytest.mark.django_db


def test_terms_page_has_no_template_note(app, client):  # noqa: F811
    sign_in(client)
    page = client.get("/staff-app/about/terms/").content.decode()
    assert "Duties and appointment" in page and "R51:" not in page and "{#" not in page


def test_other_documents_named_by_the_staff_member(app, client, office):  # noqa: F811
    teacher = app["teacher"]
    sign_in(client)
    page = client.get("/staff-app/about/documents/").content.decode()
    assert "Add another document" in page and "Name of the document" in page  # R57: "+ Add another document"
    client.post("/staff-app/about/documents/", {"kind": "other", "title": "", "file": jpeg()})
    assert not StaffDocument.objects.filter(employee=teacher).exists()  # a name is needed
    client.post("/staff-app/about/documents/", {"kind": "guardian_front", "file": jpeg()})
    assert not StaffDocument.objects.filter(employee=teacher).exists()  # no longer asked
    client.post("/staff-app/about/documents/", {"kind": "other", "title": " Domicile ", "file": jpeg()})
    client.post("/staff-app/about/documents/", {"kind": "other", "title": "Character certificate", "file": jpeg()})
    dom, cc = StaffDocument.objects.filter(employee=teacher).order_by("id")
    assert (dom.title, dom.kind, cc.status) == ("Domicile", "other", "pending")
    assert "Domicile" in client.get("/staff-app/about/documents/").content.decode()
    queue = office.get("/staff/changes/").content.decode()
    assert "Domicile" in queue and "Character certificate" in queue
    office.post("/staff/changes/", {"type": "document", "id": cc.id, "decision": "approve"})
    office.post("/staff/changes/", {"type": "document", "id": dom.id, "decision": "reject", "note": "Not clear"})
    dom.refresh_from_db()
    cc.refresh_from_db()
    assert dom.status == "rejected" and cc.status == "verified"  # verifying one does not replace the other
    client.post("/staff-app/about/documents/",
                {"kind": "other", "title": "Domicile", "replaces": str(dom.id), "file": jpeg()})  # fmt: skip
    dom.refresh_from_db()
    assert dom.status == "replaced"
    assert StaffDocument.objects.filter(employee=teacher, title="Domicile", status="pending").count() == 1
    assert "Domicile" in office.get(f"/staff/{teacher.id}/").content.decode()

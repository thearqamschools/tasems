"""Round 56 (project lead, 10 Dec 2026, mock-up approved): About me shows how complete the file is, what is still to
do (each with its upload) and what waits for the office; Education / Certificates / Experience show each entry's
document or a box to add it, sent in one step. Round 54: the timetable page shows teachers with their Emp. code."""

import pytest

from apps.hr import joining as J
from apps.hr.models import Qualification, RecordChange

from .test_exam_documents import exam_setup  # noqa: F401 (fixture)
from .test_round25 import app, sign_in  # noqa: F401 (fixture)
from .test_round52 import jpeg, office, office_client  # noqa: F401 (fixture)

pytestmark = pytest.mark.django_db


def test_still_to_do_and_progress(app, client):  # noqa: F811
    teacher = app["teacher"]
    q = Qualification.objects.create(branch=teacher.branch, employee=teacher, level="matric", degree="Matric")
    file = J.checklist(teacher)
    titles = [t["title"] for t in file["todo"]]
    assert "Accept the terms" in [str(t) for t in titles] and "Matric certificate" in titles
    assert file["done"] < file["total"]
    sign_in(client)
    page = client.get("/staff-app/about/").content.decode()
    assert "Still to do" in page and "Your file is" in page and "Matric certificate" in page
    assert f'data-action="/staff-app/about/education/{q.id}/upload/"' in page


def test_entry_document_sent_in_one_step_then_waiting(app, client, office):  # noqa: F811
    teacher = app["teacher"]
    q = Qualification.objects.create(branch=teacher.branch, employee=teacher, level="matric", degree="Matric")
    sign_in(client)
    listing = client.get("/staff-app/about/education/").content.decode()
    assert "Add Matric certificate" in listing
    r = client.post(f"/staff-app/about/education/{q.id}/upload/", {"file": jpeg(), "next": "/staff-app/about/"})
    assert r.status_code == 302 and r["Location"] == "/staff-app/about/"
    req = RecordChange.objects.get(employee=teacher, item_id=q.id)
    assert req.action == "change" and req.document and req.data == req.before
    file = J.checklist(teacher)
    assert "Matric certificate" in [t["title"] for t in file["waiting"]]
    assert "Sent · waiting for the office" in client.get("/staff-app/about/education/").content.decode()
    office.post("/staff/changes/", {"type": "record", "id": req.id, "decision": "approve"})
    q.refresh_from_db()
    assert q.document and q.degree == "Matric"
    assert "Matric certificate" not in [t["title"] for t in J.checklist(teacher)["todo"]]
    # someone else's entry, or an outside "next", is refused
    assert client.post("/staff-app/about/education/99999/upload/", {"file": jpeg()}).status_code == 404
    out = client.post(f"/staff-app/about/education/{q.id}/upload/", {"file": jpeg(), "next": "https://evil.example/"})
    assert out["Location"] == "/staff-app/about/education/"


def test_document_for_a_request_still_waiting(app, client):  # noqa: F811
    teacher = app["teacher"]
    sign_in(client)
    client.post("/staff-app/about/experience/add/",
                {"organisation": "Al-Huda School", "designation": "Teacher", "started_on": "2015-04-01"})  # fmt: skip
    req = RecordChange.objects.get(employee=teacher, kind="experience")
    assert not req.document
    todo = [t["title"] for t in J.checklist(teacher)["todo"]]
    assert "Experience letter — Al-Huda School" in todo
    client.post(f"/staff-app/about/experience/request/{req.id}/upload/", {"file": jpeg()})
    req.refresh_from_db()
    assert req.document and req.status == "pending"


def test_timetable_page_shows_emp_code(app, office):  # noqa: F811
    teacher = app["teacher"]
    page = office.get("/academics/timetable/").content.decode()
    assert f"({teacher.code}) {teacher.full_name}" in page

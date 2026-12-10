"""Round 42 (project lead, 4 Dec 2026): staff app About me — "Emp. C: 7"; Education (levels as in the system),
Certificates and courses, and Experience, which staff add, change and remove themselves; "At school" notes that the
office sets it."""

import pytest

from apps.core.models import AuditEvent
from apps.hr.models import Certificate, Employee, Experience, Qualification

from .test_exam_documents import exam_setup  # noqa: F401 (fixture)
from .test_rls import app_role  # noqa: F401 (fixture)
from .test_round25 import app, sign_in  # noqa: F401 (fixture)

pytestmark = pytest.mark.django_db


def approve_all(employee):
    """R52 (8 Dec 2026): what staff send from the app waits for the office's approval."""
    from apps.hr import joining as J
    from apps.hr.models import RecordChange

    for req in RecordChange.objects.filter(employee=employee, status="pending"):
        J.decide_record(req, employee.user, True)


def test_about_page_layout(app, client):  # noqa: F811
    sign_in(client)
    html = client.get("/staff-app/about/").content.decode()
    assert '<bdi dir="ltr">Emp. Code: <span class="num">T1</span></bdi>' in html and "EMP.code" not in html
    # R56: "My file" (links to each part) comes before Personal information and At school
    start = html.index("My file")
    parts = ("My file", ">Education<", "Certificates and courses", ">Experience<", "Personal information", "At school")
    order = [html.index(h, start) for h in parts]
    assert order == sorted(order)
    assert '<span class="sa-h2-note">(These are set by the office.)</span>' in html
    assert "/staff-app/about/education/" in html and "/staff-app/about/course/" in html  # R46: one pencil per part
    assert "/staff-app/about/experience/" in html


def test_staff_add_change_and_remove_their_own_education(app, client):  # noqa: F811
    sign_in(client)
    teacher = app["teacher"]
    form = client.get("/staff-app/about/education/add/").content.decode()
    for level in ("Matric", "Intermediate", "Bachelor&#x27;s", "Master&#x27;s", "PhD"):
        assert level in form
    r = client.post("/staff-app/about/education/add/", {"level": "bachelor", "degree": "BS English",
                                                        "institute": "GC University", "year": "2015"})  # fmt: skip
    assert r.status_code == 302 and r["Location"].endswith("/staff-app/about/education/")
    assert not Qualification.objects.filter(employee=teacher).exists()  # R52: waits for approval
    approve_all(teacher)
    q = Qualification.objects.get(employee=teacher)
    assert q.branch_id == teacher.branch_id and q.degree == "BS English"
    assert AuditEvent.objects.filter(model_label="hr.Employee", object_id=str(teacher.pk)).exists()
    html = client.get("/staff-app/about/education/").content.decode()  # R56: on its own page
    assert "BS English" in html and "GC University" in html
    client.post(f"/staff-app/about/education/{q.id}/", {"level": "master", "degree": "MA English", "year": "2017"})
    approve_all(teacher)
    q.refresh_from_db()
    assert q.level == "master" and q.degree == "MA English"
    client.post("/staff-app/about/course/add/", {"name": "Phonics training", "duration": "3 months"})
    approve_all(teacher)
    assert Certificate.objects.get(employee=teacher).name == "Phonics training"
    wrong = {"organisation": "City School", "started_on": "2020-05-01", "ended_on": "2019-01-01"}
    bad = client.post("/staff-app/about/experience/add/", wrong)
    assert bad.status_code == 200 and "This is before the start date." in bad.content.decode()
    client.post("/staff-app/about/experience/add/", {"organisation": "City School", "designation": "Teacher",
                                                     "started_on": "2018-04-01", "ended_on": "2020-03-31"})  # fmt: skip
    approve_all(teacher)
    x = Experience.objects.get(employee=teacher)
    assert "2018–2020" in client.get("/staff-app/about/experience/").content.decode()  # R56: on its own page
    r = client.post(f"/staff-app/about/experience/{x.id}/remove/")
    assert r.status_code == 302 and Experience.objects.filter(pk=x.pk).exists()  # removal is asked for too
    approve_all(teacher)
    assert not Experience.objects.filter(pk=x.pk).exists()
    assert client.get("/staff-app/about/nonsense/add/").status_code == 404


def test_cannot_touch_someone_elses_record(app, client):  # noqa: F811
    other = Employee.objects.create(branch=app["branch"], code="T2", full_name="Other Teacher", gender="male",
                                    designation="Teacher", staff_type="teaching", joined_on="2026-04-01")  # fmt: skip
    theirs = Qualification.objects.create(branch=app["branch"], employee=other, level="matric")
    sign_in(client)
    assert client.get(f"/staff-app/about/education/{theirs.id}/").status_code == 404
    assert client.post(f"/staff-app/about/education/{theirs.id}/remove/").status_code == 404
    assert client.post(f"/staff-app/about/education/{theirs.id}/", {"level": "phd"}).status_code == 404
    theirs.refresh_from_db()
    assert theirs.level == "matric"

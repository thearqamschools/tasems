"""Round 44 (project lead, 5 Dec 2026): staff app About me — "Emp. Code: 7", Biometric ID and the current monthly
salary under At school, and Notes on education, courses and experience (also shown to the office)."""

from decimal import Decimal

import pytest

from apps.hr.models import Experience, Qualification
from apps.payroll.models import EmployeePay

from .test_exam_documents import exam_setup  # noqa: F401 (fixture)
from .test_rls import app_role  # noqa: F401 (fixture)
from .test_round25 import app, sign_in  # noqa: F401 (fixture)

pytestmark = pytest.mark.django_db


def test_code_biometric_id_and_salary(app, client):  # noqa: F811
    teacher = app["teacher"]
    sign_in(client)
    html = client.get("/staff-app/about/").content.decode()
    assert 'Emp. Code: <span class="num">T1</span>' in html and "Emp. C:" not in html
    # R91 (lead, 22 Dec 2026): the monthly salary moved from Me to Payroll.
    assert "Biometric ID" in html and "Monthly salary" not in html and html.count("Not set") == 1
    teacher.machine_id = "107"
    teacher.save()
    EmployeePay.objects.create(branch=teacher.branch, employee=teacher, monthly_salary=Decimal("45000"))
    html = client.get("/staff-app/about/").content.decode()
    assert "<span>107</span>" in html and "Rs 45,000" not in html
    assert "Rs 45,000" in client.get("/staff-app/about/salary/").content.decode()


def test_notes_on_education_and_experience(app, client, login_as):  # noqa: F811
    sign_in(client)
    form = client.get("/staff-app/about/education/add/").content.decode()
    assert '<textarea name="notes"' in form
    client.post("/staff-app/about/education/add/", {"level": "master", "degree": "M.Ed", "notes": "Gold medal"})
    client.post("/staff-app/about/experience/add/", {"organisation": "City School", "notes": "Head of English"})
    from .test_round42 import approve_all

    approve_all(app["teacher"])
    assert Qualification.objects.get(employee=app["teacher"]).notes == "Gold medal"
    assert Experience.objects.get(employee=app["teacher"]).notes == "Head of English"
    # R56: entries are shown on their own pages (Education, Experience), not on About me.
    assert '<small class="sa-note">Gold medal</small>' in client.get("/staff-app/about/education/").content.decode()
    assert (
        '<small class="sa-note">Head of English</small>' in client.get("/staff-app/about/experience/").content.decode()
    )

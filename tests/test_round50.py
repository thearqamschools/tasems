"""Round 50 (project lead, 8 Dec 2026): TASEMS makes the employee code — one running number for the whole network with
the branch's letters in front (SMB-1001, then GLB-1002), unique across all branches; existing codes stay."""

import datetime as dt
import io

import pytest
from openpyxl import Workbook

from apps.hr import codes
from apps.hr.models import Employee

from .test_hr import hr  # noqa: F401 (fixture)

pytestmark = pytest.mark.django_db

NEW = {
    "full_name": "New Teacher",
    "father_name": "Her Father",
    "gender": "female",
    "designation": "Junior Teacher",
    "staff_type": "teaching",
    "joined_on": "2026-12-01",
}


def staff(branch, code):
    return Employee.objects.create(
        branch=branch, code=code, full_name=code, gender="male", designation="Teacher", staff_type="teaching",
        joined_on=dt.date(2025, 1, 1),
    )  # fmt: skip


def test_next_code_is_one_series_across_branches_with_branch_letters(org):
    smb, glb = org["samanabad"], org["fsd_franchise"]
    smb.staff_code_prefix, glb.staff_code_prefix = "smb", "GLB"
    smb.save()
    glb.save()
    assert smb.staff_code_prefix == "SMB"
    staff(smb, "41")
    staff(glb, "E1000")
    assert codes.next_code(smb) == "SMB-1001"
    staff(smb, "SMB-1001")
    assert codes.next_code(glb) == "GLB-1002"
    org["lhr_franchise"].staff_code_prefix = ""
    assert codes.next_code(org["lhr_franchise"]) == "1002"
    assert codes.next_codes(glb, 2, taken=["GLB-1002"]) == ["GLB-1003", "GLB-1004"]


def test_add_staff_fills_the_code_and_refuses_a_code_used_in_another_branch(hr, org, login_as):  # noqa: F811
    smb = org["samanabad"]
    smb.staff_code_prefix = "SMB"
    smb.save()
    staff(org["lhr_franchise"], "L-7")
    client = login_as(hr["principal"])
    page = client.get("/staff/new/")
    assert page.context["form"].initial["code"] == "SMB-8"
    r = client.post("/staff/new/", {**NEW, "code": "l-7"})
    assert "already used" in r.content.decode() and not Employee.objects.filter(full_name="New Teacher").exists()
    client.post("/staff/new/", {**NEW, "code": ""})  # left empty: the next code
    e = Employee.objects.get(full_name="New Teacher")
    assert e.code == "SMB-8"
    # an existing person keeps an old code that another branch also has
    old = staff(smb, "5")
    staff(org["fsd_franchise"], "5")
    edit = client.post(f"/staff/{old.id}/edit/", {**NEW, "full_name": "Old Staff", "code": "5", "status": "active"})
    assert edit.status_code == 302


def test_import_gives_codes_to_rows_without_one(hr, org, login_as):  # noqa: F811
    smb = org["samanabad"]
    smb.staff_code_prefix = "SMB"
    smb.save()
    staff(org["fsd_franchise"], "20")
    wb = Workbook()
    wb.active.append(["Employee Code", "Full Name *", "Gender *", "Designation *", "Staff Type *", "Joining Date *"])
    wb.active.append(["", "Qari Sahib", "Male", "Hifz Teacher", "Qari", "01/04/2020"])
    wb.active.append(["SMB-30", "Guard", "M", "Guard", "Support", "01/05/2021"])
    wb.active.append([None, "Clerk", "M", "Clerk", "Admin", "01/06/2021"])
    buf = io.BytesIO()
    wb.save(buf)
    buf.seek(0)
    buf.name = "staff.xlsx"
    client = login_as(hr["principal"])
    page = client.post("/staff/import/", {"step": "check", "file": buf})
    assert page.context["result"].ok
    client.post("/staff/import/", {"step": "import", "token": page.context["token"]})
    got = dict(Employee.objects.filter(branch=smb).values_list("full_name", "code"))
    assert got["Guard"] == "SMB-30" and got["Qari Sahib"] == "SMB-31" and got["Clerk"] == "SMB-32"


def test_import_refuses_a_code_used_in_another_branch(hr, org, login_as):  # noqa: F811
    staff(org["fsd_franchise"], "X-1")
    wb = Workbook()
    wb.active.append(["Employee Code", "Full Name *", "Gender *", "Designation *", "Staff Type *", "Joining Date *"])
    wb.active.append(["x-1", "Someone", "Male", "Teacher", "Teacher", "01/04/2020"])
    buf = io.BytesIO()
    wb.save(buf)
    buf.seek(0)
    buf.name = "staff.xlsx"
    page = login_as(hr["principal"]).post("/staff/import/", {"step": "check", "file": buf})
    assert not page.context["result"].ok


def test_head_office_sets_the_letters_on_the_branch(org):
    from apps.setup.forms import BranchForm

    b = org["fsd_franchise"]
    form = BranchForm(instance=b, head_offices=[org["fsd"]])
    assert "staff_code_prefix" in form.fields


def test_staff_page_formsets_do_not_change_the_app_request_fields():
    """The office's staff form (formsets) must not add "employee" to the fields the staff app's requests use."""
    from apps.hr.forms import CertificateForm, ExperienceForm, QualificationForm, staff_formsets

    staff_formsets()
    for form in (QualificationForm, CertificateForm, ExperienceForm):
        assert "employee" not in form._meta.fields

"""Round 87 (lead, 21 Dec 2026, voice notes): the online Teacher Application Form made simple — no post or campus at
the top, fewer personal questions, qualifications and jobs added one by one, other questions and essay taken out, the
CV file required."""

import pytest

from apps.hiring import online as O
from apps.hiring.models import Candidate

from .test_exam_documents import exam_setup  # noqa: F401 (fixture)
from .test_rls import app_role  # noqa: F401 (fixture)
from .test_round25 import app  # noqa: F401 (fixture)
from .test_round51 import cv_pdf, hire, online_data  # noqa: F401 (fixture)

pytestmark = pytest.mark.django_db


def test_form_has_only_the_lead_s_questions(hire, client):  # noqa: F811
    page = client.get(f"/apply/{O.token_for(hire['branch'])}/").content.decode()
    for gone in ("Post applied for", "Any campus", "Spouse", "Children", "Permanent address", "Other questions",
                 "My Self", "motivated", "social media"):  # fmt: skip
        assert gone not in page, gone
    for shown in ("Personal information", "Qualification, Skills & Certifications", "CGPA / Grade / Marks",
                  "Completion year", "Add another qualification", "Add more experience", "Teaching preference",
                  "Attach your CV", "Declaration", 'enctype="multipart/form-data"'):  # fmt: skip
        assert shown in page, shown
    order = [page.index(t) for t in ("Father&#x27;s name", "CNIC", "Date of birth", "Gender", "Phone 1", "Phone 2",
                                       "Email address", "Marital status", "Current address")]  # fmt: skip
    assert order == sorted(order)
    q = [page.index(t) for t in ('name="edu0_level"', 'name="edu0_institute"', 'name="edu0_subjects"',
                                   'name="edu0_grade"', 'name="edu0_year"')]  # fmt: skip
    assert q == sorted(q)


def test_cv_file_is_required_and_checked(hire, client):  # noqa: F811
    url = f"/apply/{O.token_for(hire['branch'])}/"
    page = client.post(url, online_data(cv_files="")).content.decode()
    assert "Attach your CV (a PDF or photos of it)." in page
    from django.core.files.uploadedfile import SimpleUploadedFile

    exe = SimpleUploadedFile("cv.exe", b"MZ", content_type="application/octet-stream")
    assert "Upload photos (JPG, PNG) or a PDF." in client.post(url, online_data(cv_files=exe)).content.decode()
    assert not Candidate.objects.filter(full_name="Hina Tariq").exists()


def test_several_qualifications_highest_one_kept(hire, client):  # noqa: F811
    url = f"/apply/{O.token_for(hire['branch'])}/"
    data = online_data(edu1_level="master", edu1_institute="PU", edu1_subjects="English", edu1_grade="3.5",
                       edu1_year="2022", edu2_level="inter", edu2_institute="Govt College", edu2_year="2016",
                       exp0_institution="", exp0_position="", exp0_years="", exp0_subjects="")  # fmt: skip
    client.post(url, data)
    c = Candidate.objects.get(full_name="Hina Tariq")
    assert c.education.count() == 3 and c.experience.count() == 0
    assert c.qualification == "Master / MS English (3.5)"


def test_level_needed_when_a_box_is_filled(hire, client):  # noqa: F811
    url = f"/apply/{O.token_for(hire['branch'])}/"
    page = client.post(url, online_data(edu1_institute="PU")).content.decode()
    assert "Choose the level." in page
    assert not Candidate.objects.filter(full_name="Hina Tariq").exists()

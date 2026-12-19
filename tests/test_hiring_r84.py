"""Round 84 (lead, 19 Dec 2026): importing the same CVs again skips them; Came By for the whole file; CV bank tabs,
tick to shortlist and Download CVs (ZIP); Hiring home; checking new CVs one by one; buttons on the vacancy board
cards; WhatsApp invite."""

import datetime as dt
import io
import zipfile

import pytest
from django.core.files.uploadedfile import SimpleUploadedFile
from django.utils import timezone

from apps.accounts.models import Scope
from apps.hiring import services as S
from apps.hiring.models import Application, Candidate, CandidateCV, Post, Vacancy

from .test_hiring import _filled_template, cv_data, photo

pytestmark = pytest.mark.django_db


@pytest.fixture
def hiring(org, make_user, settings, tmp_path):
    settings.MEDIA_ROOT = tmp_path
    branch = org["samanabad"]
    return {
        "branch": branch,
        "director": make_user("branch_owner", Scope.BRANCH, branch, first_name="Demo", last_name="Director"),
        "teacher": make_user("class_teacher", Scope.BRANCH, branch),
        "teacher_post": Post.objects.get(name="Teacher"),
    }


def _zip(rows, files=()):
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w") as z:
        z.writestr("TASEMS-CVs.xlsx", _filled_template(rows))
        for name in files:
            z.writestr(name, b"%PDF-1.4 cv")
    return SimpleUploadedFile("cvs.zip", buffer.getvalue(), content_type="application/zip")


def _row(name, mobile, date="14/11/2026", channel="", file=""):
    return [file, date, channel, "Teacher", "", name, "", "Female", mobile] + [""] * 13


def _check_and_import(client, upload, **extra):
    page = client.post("/hiring/import/", {"file": upload, **extra}).content.decode()
    token = page.split('name="token" value="')[1].split('"')[0] if 'name="token"' in page else None
    if token:
        client.post("/hiring/import/", {"token": token})
    return page


def test_import_again_skips_cvs_already_in_tasems(hiring, login_as):
    client = login_as(hiring["director"])
    rows = [_row("Sana Iqbal", "0300-1112223", file="CV-0001.pdf"), _row("No Phone", "", file="CV-0002.pdf")]
    _check_and_import(client, _zip(rows, ["CV-0001.pdf", "CV-0002.pdf"]), channel="whatsapp")
    assert CandidateCV.objects.count() == 2
    assert set(CandidateCV.objects.values_list("channel", flat=True)) == {"whatsapp"}  # Came By for the whole file
    again = rows + [_row("Bushra New", "0300-9998887"), _row("Sana Iqbal", "0300-1112223", date="18/12/2026")]
    page = _check_and_import(client, _zip(again, ["CV-0001.pdf", "CV-0002.pdf"]))
    assert "2 already in TASEMS (skipped)" in page and "Already in TASEMS (CV No. 1)" in page and "Import 2 CVs" in page
    assert Candidate.objects.count() == 3  # Bushra is new; No Phone (same name, same date) is not doubled
    sana = Candidate.objects.get(full_name="Sana Iqbal")
    assert sana.cvs.count() == 2 and sana.last_received_on == dt.date(2026, 12, 18)  # a newer CV is still added
    third = _check_and_import(client, _zip(again))
    assert "Every CV in this file is already in TASEMS" in third and CandidateCV.objects.count() == 4


def test_cv_bank_tabs_tick_shortlist_and_zip(hiring, login_as):
    client = login_as(hiring["director"])
    post = hiring["teacher_post"]
    client.post("/hiring/add/", {**cv_data(post, relevance="unchecked"), "files": [photo()]})
    client.post("/hiring/add/", cv_data(post, full_name="Bushra Riaz", mobile="0300-5555555"))
    v = Vacancy.objects.create(branch=hiring["branch"], post=post, created_by=hiring["director"])
    page = client.get("/hiring/?tab=new").content.decode()
    body = page[page.index("<tbody>") :]
    assert "New (not checked) <span" in page and "Ayesha Noreen" in body and "Bushra Riaz" not in body
    assert "Check new CVs one by one" in page and 'form="bulk-shortlist"' in page
    ids = list(Candidate.objects.values_list("id", flat=True))
    client.post("/hiring/?tab=all", {"action": "shortlist", "vacancy": v.id, "candidate": ids})
    assert Application.objects.filter(vacancy=v).count() == 2
    answer = client.get("/hiring/?tab=all&download=zip")
    z = zipfile.ZipFile(io.BytesIO(b"".join(answer.streaming_content)))
    names = z.namelist()
    assert "CV bank.xlsx" in names and "CV-0001 - Ayesha Noreen - Teacher.jpg" in names
    assert login_as(hiring["teacher"]).get("/hiring/?download=zip").status_code == 403


def test_hiring_home_and_check_one_by_one(hiring, login_as):
    client = login_as(hiring["director"])
    post = hiring["teacher_post"]
    client.post("/hiring/add/", {**cv_data(post, relevance="unchecked", received_on="2026-11-01"), "files": [photo()]})
    client.post("/hiring/add/", cv_data(post, full_name="Bushra Riaz", mobile="0300-5555555", relevance="unchecked"))
    home = client.get("/hiring/home/").content.decode()
    assert "New CVs not checked yet" in home and "/hiring/review/" in home and "Hiring home" in home
    first = client.get("/hiring/review/").content.decode()
    assert "Ayesha Noreen" in first and "2 new CVs left to check" in first  # oldest CV first
    ayesha = Candidate.objects.get(full_name="Ayesha Noreen")
    client.post("/hiring/review/", {"candidate": ayesha.id, "relevance": "relevant", "relevance_note": "Near school"})
    ayesha.refresh_from_db()
    assert ayesha.relevance == "relevant" and ayesha.relevance_note == "Near school"
    bushra = Candidate.objects.get(full_name="Bushra Riaz")
    assert "Bushra Riaz" in client.get("/hiring/review/").content.decode()
    client.post("/hiring/review/", {"candidate": bushra.id, "relevance": "skip"})
    done = client.get("/hiring/review/").content.decode()
    assert "Only skipped CVs are left (1)" in done
    assert "Bushra Riaz" in client.get("/hiring/review/?again=1").content.decode()
    assert login_as(hiring["teacher"]).get("/hiring/review/").status_code == 403


def test_board_card_buttons_and_whatsapp_invite(hiring, login_as):
    client = login_as(hiring["director"])
    post = hiring["teacher_post"]
    client.post("/hiring/add/", cv_data(post))
    c = Candidate.objects.get()
    v = Vacancy.objects.create(branch=hiring["branch"], post=post, created_by=hiring["director"])
    S.shortlist(v, [c], hiring["director"])
    app = Application.objects.get()
    board = client.get(f"/hiring/vacancies/{v.id}/").content.decode()
    assert "Spoke" in board and "Did not pick up" in board and "WhatsApp invite" not in board
    client.post(f"/hiring/vacancies/{v.id}/", {"action": "no_answer", "application": app.id})
    assert c.unanswered_calls() == 1
    when = (timezone.localdate() + dt.timedelta(days=2)).isoformat() + "T10:00"
    client.post(f"/hiring/vacancies/{v.id}/", {"action": "spoke", "application": app.id, "interview_at": when})
    app.refresh_from_db()
    assert app.stage == "interview" and app.interview_at and c.unanswered_calls() == 0
    board = client.get(f"/hiring/vacancies/{v.id}/").content.decode()
    assert "WhatsApp invite" in board and "https://wa.me/923001234567?text=" in board
    assert "The%20Arqam%20Schools" in board
    assert "10%3A00%20AM" in board
    assert "WhatsApp invite" in client.get(f"/hiring/application/{app.id}/").content.decode()

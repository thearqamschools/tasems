"""Round 88 (lead, 21 Dec 2026, voice note): see a CV quickly from the lists (a pop-up), mark it and shortlist it with
one press; a CV's own page shows the CV beside the details; a bigger Notes box."""

import pytest
from django.core.files.uploadedfile import SimpleUploadedFile
from django.utils import timezone

from apps.hiring.models import Application, Candidate, CandidateCV, CVFile

from .test_exam_documents import exam_setup  # noqa: F401 (fixture)
from .test_rls import app_role  # noqa: F401 (fixture)
from .test_round25 import app  # noqa: F401 (fixture)
from .test_round51 import hire  # noqa: F401 (fixture)

pytestmark = pytest.mark.django_db


@pytest.fixture
def zara(hire):  # noqa: F811
    """A second candidate with a CV file, not yet in the vacancy."""
    branch, post = hire["branch"], hire["post"]
    user = hire["app"].updated_by
    c = Candidate.objects.create(
        branch=branch, full_name="Zara Noor", post=post, mobile="03009990001", qualification="BS English",
        last_received_on=timezone.localdate(), created_by=user,
    )  # fmt: skip
    cv = CandidateCV.objects.create(branch=branch, candidate=c, received_on=timezone.localdate(), post=post,
                                    entered_by=user)  # fmt: skip
    CVFile.objects.create(branch=branch, cv=cv, file=SimpleUploadedFile("zara.pdf", b"%PDF-1.4 x"),
                          original_name="zara.pdf")  # fmt: skip
    return c


def test_lists_have_cv_button_and_whole_row_opens(hire, zara):  # noqa: F811
    office, v = hire["client"], hire["app"].vacancy
    page = office.get(f"/hiring/vacancies/{v.id}/").content.decode()
    assert f'data-href="/hiring/{zara.id}/"' in page
    assert f'href="/hiring/{zara.id}/cv/?vacancy={v.id}"' in page and "data-peek" in page
    bank = office.get("/hiring/?tab=all").content.decode()
    assert f'href="/hiring/{zara.id}/cv/"' in bank and "No file" in bank  # Sana has no file


def test_popup_marks_and_shortlists_in_one_press(hire, zara):  # noqa: F811
    office, v = hire["client"], hire["app"].vacancy
    url = f"/hiring/{zara.id}/cv/?vacancy={v.id}&popup=1"
    r = office.get(url)
    page = r.content.decode()
    assert r["X-Frame-Options"] == "SAMEORIGIN"
    assert "Zara Noor" in page and "<iframe" in page and "Keep for later" in page and "Shortlist for" in page
    done = office.post(url, {"relevance": "relevant", "relevance_note": "Near school"})
    assert "window.top.location.reload()" in done.content.decode()
    zara.refresh_from_db()
    assert zara.relevance == "relevant" and zara.relevance_note == "Near school"
    office.post(url, {"action": "shortlist"})
    assert Application.objects.filter(vacancy=v, candidate=zara).exists()
    assert "Already in this vacancy" in office.get(url).content.decode()
    # opened in a tab (no pop-up): back to the CV's own page
    r = office.post(f"/hiring/{zara.id}/cv/", {"relevance": "later"})
    assert r.status_code == 302 and r["Location"] == f"/hiring/{zara.id}/"


def test_cv_page_shows_the_cv_beside_details_and_one_press_relevance(hire, zara):  # noqa: F811
    office = hire["client"]
    page = office.get(f"/hiring/{zara.id}/").content.decode()
    assert 'class="review-grid"' in page and "<iframe" in page and "One press saves." in page
    office.post(f"/hiring/{zara.id}/", {"action": "relevance", "relevance": "not_relevant", "relevance_note": ""})
    zara.refresh_from_db()
    assert zara.relevance == "not_relevant"


def test_notes_box_bigger(hire, zara):  # noqa: F811
    page = hire["client"].get(f"/hiring/{zara.id}/edit/").content.decode()
    assert 'rows="6"' in page and "span-2" in page

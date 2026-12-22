"""Round 93-1 (lead, 22 Dec 2026, voice note: "mobile number click karein to WhatsApp pe open ho jaye"): on the hiring
screens a candidate's mobile number opens a WhatsApp chat with that person (03xx → wa.me/923xx)."""

import pytest

from .test_exam_documents import exam_setup  # noqa: F401 (fixture)
from .test_rls import app_role  # noqa: F401 (fixture)
from .test_round25 import app  # noqa: F401 (fixture)
from .test_round51 import hire  # noqa: F401 (fixture)
from .test_round88 import zara  # noqa: F401 (fixture)

pytestmark = pytest.mark.django_db

WA = 'href="https://wa.me/923009990001"'


def test_mobile_opens_whatsapp_on_cv_bank_popup_and_cv_page(hire, zara):  # noqa: F811
    office = hire["client"]
    assert zara.mobile.replace("-", "") == "03009990001"
    for url in ("/hiring/?tab=all", f"/hiring/{zara.id}/cv/?popup=1", f"/hiring/{zara.id}/"):
        page = office.get(url).content.decode()
        assert WA in page, url
        assert 'target="_blank" rel="noopener"' in page


def test_no_link_for_a_number_that_is_not_a_pakistani_mobile(hire, zara):  # noqa: F811
    zara.mobile = "041-2660265"
    zara.save()
    page = hire["client"].get(f"/hiring/{zara.id}/").content.decode()
    assert "wa.me/" not in page and 'href="tel:041-2660265"' in page


def test_repeat_online_cv_goes_back_to_new(hire, client):  # noqa: F811
    """R93-2 (lead "kr do", 22 Dec 2026): a known person who sends a new online CV is back in New (not checked); the
    earlier mark is kept in the reason."""
    from apps.hiring import online as O
    from apps.hiring.models import Candidate

    from .test_round51 import online_data

    url = f"/apply/{O.token_for(hire['branch'])}/"
    client.post(url, online_data())
    c = Candidate.objects.get(full_name="Hina Tariq")
    assert c.relevance == Candidate.Relevance.UNCHECKED
    c.relevance, c.relevance_note = Candidate.Relevance.LATER, "no seat now"
    c.save()
    client.post(url, online_data())
    c.refresh_from_db()
    assert Candidate.objects.filter(full_name="Hina Tariq").count() == 1 and c.cvs.count() == 2
    assert c.relevance == Candidate.Relevance.UNCHECKED
    assert c.relevance_note == "Earlier: Keep for later. no seat now"

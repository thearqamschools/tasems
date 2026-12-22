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


def test_hiring_tabs_five_and_more_and_add_import_one_page(hire):  # noqa: F811
    """R93-4/5: Hiring Home, CV Bank, Vacancies, Interviews, Add / Import CVs as tabs; the rest under More; the
    import part sits on top of the Add a CV form, and the bare import address leads there."""
    office = hire["client"]
    page = office.get("/hiring/add/").content.decode()
    assert "Add / Import CVs" in page and 'class="more-menu tabs-more"' in page
    tabs = page[page.index('class="section-tabs') : page.index("</nav>", page.index('class="section-tabs'))]
    assert tabs.lower().index("hiring report") > tabs.index("More")
    assert page.index("Many CVs at once") < page.index('id="add-one"')
    assert 'action="/hiring/import/"' in page
    r = office.get("/hiring/import/")
    assert r.status_code == 302 and r["Location"] == "/hiring/add/"


def test_cv_bank_filter_row_sort_and_chips(hire, zara):  # noqa: F811
    """R93-6/7/9: Can teach and Level next to the search; sort by Can teach; chips; the CV button with an icon;
    Pre-school and Helping teacher can be chosen."""
    office = hire["client"]
    zara.subjects, zara.levels = ["pre_school", "helping_teacher"], ["early_years"]
    zara.save()
    page = office.get("/hiring/?tab=all&subject=pre_school").content.decode()
    row = page[page.index('class="bank-search-row"') :]
    assert row.index('name="q"') < row.index('name="subject"') < row.index('name="level"')
    assert 'value="pre_school" selected' in page and "Helping teacher" in page
    assert '<span class="chip">Pre-school</span>' in page and '<span class="chip lv">Early Years</span>' in page
    assert 'class="cv-pill"' in page and "sort=teach" in page
    assert "data-tick-bar hidden" in page or "data-tick-bar" not in page
    assert office.get("/hiring/?tab=all&sort=-teach").status_code == 200


def test_popup_chips_to_tap(hire, zara):  # noqa: F811
    """R93-8: Can teach / Level as chips to tap, the Relevant buttons in the footer."""
    page = hire["client"].get(f"/hiring/{zara.id}/cv/?popup=1").content.decode()
    assert 'class="peek in-popup"' in page and 'class="peek-foot"' in page
    assert 'label class="pick"' in page and 'value="pre_school"' in page and 'value="helping_teacher"' in page


def test_vacancy_relevant_first_level_not_filled_and_earlier_interview(hire, zara):  # noqa: F811
    """R93-10/11: vacancy cards with counts; in a vacancy, Relevant CVs first, a CV with the subject but no level
    listed with "Level not filled", and an interview already held for another vacancy shown."""
    from django.utils import timezone

    from apps.hiring import services as S
    from apps.hiring.models import Application, Candidate, Vacancy

    office, branch, post = hire["client"], hire["branch"], hire["post"]
    user = hire["app"].vacancy.created_by
    urdu = Vacancy.objects.create(branch=branch, post=post, subject="urdu", level="middle", created_by=user)
    zara.subjects, zara.levels, zara.relevance = ["urdu"], [], Candidate.Relevance.LATER
    zara.save()
    other = Candidate.objects.create(
        branch=branch, full_name="Rida Khan", mobile="0300-9990002", post=post, subjects=["urdu"], levels=["middle"],
        relevance=Candidate.Relevance.RELEVANT, last_received_on=zara.last_received_on, created_by=user,
    )  # fmt: skip
    assert list(S.matching(urdu)) == [other, zara]  # Relevant first; Zara has no level but is listed
    Application.objects.create(
        branch=branch, vacancy=hire["app"].vacancy, candidate=other, stage=Application.Stage.REJECTED,
        interview_at=timezone.now(), updated_by=user,
    )  # fmt: skip
    page = office.get(f"/hiring/vacancies/{urdu.id}/").content.decode()
    assert page.index("Rida Khan") < page.index("Zara Noor")
    assert "Level not filled" in page and 'class="earlier"' in page and 'class="vacancy-steps"' in page
    cards = office.get("/hiring/vacancies/").content.decode()
    assert 'class="vacancy-card"' in cards and "Matching CVs" in cards

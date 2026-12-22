"""Round 89 (lead, 21 Dec 2026): CV lists fit the screen (CV button next to the name, mobile on one line, long text
cut short); Can teach and Level filled from the CV pop-up or page, so the CV shows in that vacancy's Matching CVs; a
PDF CV fitted to its box."""

import pytest

from apps.hiring import services as S
from apps.hiring.models import Vacancy

from .test_exam_documents import exam_setup  # noqa: F401 (fixture)
from .test_rls import app_role  # noqa: F401 (fixture)
from .test_round25 import app  # noqa: F401 (fixture)
from .test_round51 import hire  # noqa: F401 (fixture)
from .test_round88 import zara  # noqa: F401 (fixture)

pytestmark = pytest.mark.django_db


def test_cv_button_next_to_name_and_short_text(hire, zara):  # noqa: F811
    office = hire["client"]
    zara.address = "House 12, Street 4, Very Long Colony Name, Near The Big Mosque, Samanabad, Faisalabad"
    zara.save()
    bank = office.get("/hiring/?tab=all").content.decode()
    row = bank[bank.index(f'data-href="/hiring/{zara.id}/"') :]
    row = row[: row.index("</tr>")]
    assert row.index("Zara Noor") < row.index(f"/hiring/{zara.id}/cv/") < row.index("03009990001")
    assert 'class="num nowrap"' in row and 'class="clip" title="House 12' in row
    assert 'table class="cv-bank"' in bank


def test_can_teach_from_the_popup_puts_the_cv_in_matching(hire, zara):  # noqa: F811
    office, branch, post = hire["client"], hire["branch"], hire["post"]
    v = Vacancy.objects.create(branch=branch, post=post, subject="english", level="primary",
                               created_by=hire["app"].vacancy.created_by)  # fmt: skip
    url = f"/hiring/{zara.id}/cv/?vacancy={v.id}&popup=1"
    page = office.get(url).content.decode()
    assert "Add Can teach / Level" in page and "Not in this vacancy" in page
    assert "#view=FitH" in page  # R89-6
    r = office.post(url, {"action": "teach", "subjects": ["english", "bogus"], "levels": ["primary"]})
    assert r.status_code == 302 and r["Location"] == url
    zara.refresh_from_db()
    assert zara.subjects == ["english"] and zara.levels == ["primary"]
    page = office.get(url).content.decode()
    assert "Now in Matching CVs of" in page and "Shortlist for" in page and "Not in this vacancy" not in page
    assert S.matching(v).filter(pk=zara.pk).exists()


def test_can_teach_on_the_cv_page(hire, zara):  # noqa: F811
    office = hire["client"]
    r = office.post(f"/hiring/{zara.id}/", {"action": "teach", "subjects": ["maths", "urdu"], "levels": ["middle"]})
    assert r.status_code == 302
    zara.refresh_from_db()
    assert zara.subjects == ["urdu", "maths"] and zara.levels == ["middle"]
    page = office.get(f"/hiring/{zara.id}/").content.decode()
    assert "Change Can teach / Level" in page and 'value="maths" checked' in page

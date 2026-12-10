"""Round 46 (project lead, 5 Dec 2026): staff app About me — education, courses and experience as cards in the
Personal information style with one pencil each (no buttons on the rows); a page per part where a line is tapped to
change it and one "+ Add" button; a clear back bar on the inner pages."""

import pytest

from apps.hr.models import Certificate, Qualification

from .test_exam_documents import exam_setup  # noqa: F401 (fixture)
from .test_rls import app_role  # noqa: F401 (fixture)
from .test_round25 import app, sign_in  # noqa: F401 (fixture)

pytestmark = pytest.mark.django_db


def test_cards_list_page_and_back_bar(app, client):  # noqa: F811
    teacher = app["teacher"]
    q = Qualification.objects.create(branch=teacher.branch, employee=teacher, level="bachelor", degree="BS English")
    Certificate.objects.create(branch=teacher.branch, employee=teacher, name="Phonics", year=2019)
    sign_in(client)
    about = client.get("/staff-app/about/").content.decode()
    for part in ("education", "course", "experience"):
        assert f'href="/staff-app/about/{part}/"' in about
    assert f'href="/staff-app/about/education/{q.id}/"' not in about  # R56: parts are links in "My file"
    order = [about.index(h) for h in ('href="/staff-app/about/education/"', 'href="/staff-app/about/course/"',
                                      'href="/staff-app/about/experience/"', "At school")]  # fmt: skip
    assert order == sorted(order)
    page = client.get("/staff-app/about/education/").content.decode()
    assert "My education" in page and f'href="/staff-app/about/education/{q.id}/"' in page
    assert 'href="/staff-app/about/education/add/"' in page and 'class="sa-back" href="/staff-app/about/"' in page
    item = client.get(f"/staff-app/about/education/{q.id}/").content.decode()
    assert 'class="sa-back" href="/staff-app/about/education/"' in item and "My education" in item
    assert client.get("/staff-app/about/nonsense/").status_code == 404

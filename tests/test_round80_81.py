"""Round 80 (lead, 17 Dec 2026, video): sharing a class test result to WhatsApp sent a document / "The file you picked
was not a document". App 1.2 takes the file from the page itself (checked to be a real picture or PDF).
Round 81: Class tests and Notes as one slim strip on My classes (R97: no longer on Today)."""

import pytest

from .test_exam_documents import exam_setup  # noqa: F401 (fixture)
from .test_rls import app_role  # noqa: F401 (fixture)
from .test_round25 import app, sign_in  # noqa: F401 (fixtures)

pytestmark = pytest.mark.django_db


def test_classes_shows_the_slim_strip_and_today_does_not(app, client):  # noqa: F811
    sign_in(client)
    today = client.get("/staff-app/").content.decode()  # R97: no tests/notes strip on Today
    assert 'class="sa-ct-links"' not in today and "<strong>Class tests</strong>" not in today
    for url in ("/staff-app/classes/",):
        page = client.get(url).content.decode()
        assert (
            'class="sa-ct-links"' in page
            and "<strong>Notes</strong>" in page
            and "<strong>Class tests</strong>" in page
        )
        assert "<strong>Student notes</strong>" not in page


def test_share_buttons_use_the_page_file_first():
    from pathlib import Path

    from django.conf import settings

    text = (Path(settings.BASE_DIR) / "templates/staffapp/_share_buttons.html").read_text()
    assert "bridge.shareData" in text and "type !== a.dataset.mime" in text  # app 1.2: checked bytes from the page
    assert "bridge.shareFile" in text and "data-wa" not in text  # 1.1 keeps working; R90-6: no link for 1.0
    java = (Path(settings.BASE_DIR) / "android/staff-app/src/pk/thearqam/staff/ShareBridge.java").read_text()
    assert "public void shareData" in java and "looksRight" in java and "newRawUri" not in java

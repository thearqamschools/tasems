"""Round 48 (project lead, 10 Dec 2026: "haan ji, Round 48 bhi kar do"): staff app in Urdu — lecture times read left to
right, and the Change password labels in our own Urdu."""

from pathlib import Path

import pytest
from django.conf import settings

from .test_exam_documents import exam_setup  # noqa: F401 (fixture)
from .test_rls import app_role  # noqa: F401 (fixture)
from .test_round25 import app, sign_in  # noqa: F401 (fixture)

pytestmark = pytest.mark.django_db


def test_password_labels_in_urdu(app, client):  # noqa: F811
    sign_in(client)
    client.cookies[settings.LANGUAGE_COOKIE_NAME] = "ur"
    html = client.get("/staff-app/password/").content.decode()
    assert "پرانا پاس ورڈ" in html and "نیا پاس ورڈ دوبارہ" in html and "لفظ اجازت" not in html


def test_lecture_times_stay_left_to_right():
    css = (Path(settings.BASE_DIR) / "static/css/tasems.css").read_text()
    rule = css.split(".sa-time {", 1)[1].split("}", 1)[0]
    assert "direction: ltr" in rule and '[dir="rtl"] .sa-time { text-align: right; }' in css

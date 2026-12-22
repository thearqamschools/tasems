"""Round 90 (lead, 22 Dec 2026, screenshots + voice notes): the day's attendance picture and sharing.

R90-1: long names stay on one line in the picture, and the totals (total, present, absent, leave) show — at the top
and at the end (the end was cut off when names took two lines).
R90-2: "Share attendance" sends the picture itself on WhatsApp, not a link, also from a phone browser or a computer.
R90-3: two buttons — "Share absent & leave" (a message with the totals and only the absent and leave students) and
"Share attendance" (the picture); no PDF button.
"""

from pathlib import Path
from types import SimpleNamespace as N
from urllib.parse import unquote

import pytest
from django.conf import settings

from apps.attendance import day_sheet as DS

from .test_exam_documents import exam_setup  # noqa: F401 (fixture)
from .test_round25 import TUESDAY, app, sign_in  # noqa: F401 (fixture)


def test_long_names_get_smaller_type_not_a_second_line():
    assert DS._name_size(N(full_name="Qasim Ali")) == ""
    assert DS._name_size(N(full_name="Muhammad Arham Zeeshan Ali")) == "s1"
    assert DS._name_size(N(full_name="Muhammad Abdul Rehman Siddiqui")) == "s2"
    html = (Path(settings.BASE_DIR) / "templates/attendance/day_sheet.html").read_text()
    assert "white-space: nowrap" in html and 'class="nm {{ l.size }}"' in html and 'class="tot"' in html


def test_share_buttons_send_the_picture_without_the_app():
    text = (Path(settings.BASE_DIR) / "templates/staffapp/_share_buttons.html").read_text()
    assert "navigator.share" in text and "files: [file]" in text  # phone browser: the picture in the share menu
    assert "ClipboardItem" in text and "link.download" in text  # computer: copied and saved, then WhatsApp
    assert "bridge.shareData" in text and "bridge.shareFile" in text  # the apps keep their own way


@pytest.mark.django_db
def test_attendance_done_has_absent_message_and_picture_no_pdf(app, client):  # noqa: F811
    section, kids = app["section"], app["kids"]
    sign_in(client)
    client.post(f"/staff-app/register/{section.id}/", {f"s{kids[0].id}": "absent", f"s{kids[1].id}": "leave"})
    page = client.get(f"/staff-app/register/{section.id}/done/").content.decode()
    assert "Share absent & leave</a>" in page and "Share attendance</a>" in page
    assert "sheet.pdf" not in page and "Send a link instead" not in page and "sheet.jpg?t=" not in page  # R90-5
    assert page.index("Share absent") < page.index("Share attendance</a>")
    data = DS.day(section, TUESDAY)
    from apps.staffapp.views_r77 import _absent_text

    msg = _absent_text(section, TUESDAY, data, app["teacher"])
    assert "Total students" not in msg and "Present:" not in msg  # R90-4: no count lines
    assert "*Absent (1)*" in msg and "*Leave (1)*" in msg
    assert kids[0].full_name in msg and kids[1].full_name in msg
    assert all(k.full_name not in msg for k in kids[2:])
    assert unquote(page.split('href="https://wa.me/?text=')[1].split('"')[0]).startswith("*")

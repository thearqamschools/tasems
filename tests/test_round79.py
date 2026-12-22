"""Round 79 (project lead, 15 Dec 2026): staff app.

R79-1/2/3: My week = the next 7 school days with dates; free time between lectures, minutes under each time, and a
substitute lecture given for a later day shows on that day at once. Assembly and breaks are one thin line.
R79-4: small Class tests / Student notes boxes; Add note and New test as real buttons under each class.
R79-5: student list with the computer code first; marks rows code · name · marks · A.
R79-6: new class test — class cards, then subject chips, preselected from "New test" on a class.
R79-7: after saving attendance, share the day's sheet as a picture or PDF (signed link for people without the app).
Bug: Share in app 1.1 sent nothing — the sheet must come from the app's own address (an app sign-in may not open
/exams/…, which answered with the Today page instead of the picture).
"""

import datetime as dt

import pytest

from apps.academics.models import Period, Subject, Substitution, TimetableEntry
from apps.attendance import day_sheet as DS
from apps.exams.models import ClassTest
from apps.hr.models import Employee
from apps.people.models import StudentNote
from apps.staffapp import services as S

from .test_exam_documents import exam_setup  # noqa: F401 (fixture)
from .test_round25 import TUESDAY, app, sign_in  # noqa: F401 (fixture)

pytestmark = pytest.mark.django_db
THURSDAY = TUESDAY + dt.timedelta(days=2)


def _second_period_and_sub(app):  # noqa: F811
    branch, section = app["branch"], app["section"]
    first = Period.objects.get(branch=branch, number=1)
    Period.objects.create(branch=branch, bell_set=first.bell_set, number=2, starts_at=dt.time(8, 40),
                          ends_at=dt.time(9, 15))  # fmt: skip
    third = Period.objects.create(branch=branch, bell_set=first.bell_set, number=3, starts_at=dt.time(9, 15),
                                  ends_at=dt.time(9, 50))  # fmt: skip
    english = Subject.objects.get(code="english")
    away = Employee.objects.create(branch=branch, code="T2", full_name="Hina Away", gender="female",
                                   designation="Teacher", staff_type="teaching", joined_on=dt.date(2026, 4, 1),
                                   phone="03001112222")  # fmt: skip
    entry = TimetableEntry.objects.create(branch=branch, section=section, weekday=THURSDAY.weekday(), period=third,
                                          subject=english, teacher_staff=away)  # fmt: skip
    Substitution.objects.create(branch=branch, date=THURSDAY, entry=entry, absent=away, substitute=app["teacher"],
                                assigned_by=app["principal"])  # fmt: skip


def test_my_week_has_dates_free_time_minutes_and_substitutes_in_advance(app, client):  # noqa: F811
    _second_period_and_sub(app)
    week = S.week_ahead(app["teacher"], TUESDAY)
    assert len(week) == 7 and week[0]["date"] == TUESDAY and all(d["date"].weekday() < 5 for d in week)
    tue = week[0]
    assert [r["kind"] for r in tue["rows"]][:2] == ["lecture", "free"] and tue["rows"][0]["minutes"] == 40
    thu = next(d for d in week if d["date"] == THURSDAY)
    assert thu["subs"] == 1 and any(r["kind"] == "sub" for r in thu["rows"])  # given 2 days ahead, shows now
    sign_in(client)
    page = client.get("/staff-app/classes/").content.decode()
    assert "Thursday, 3 Dec" in page and "sa-dot-sub" in page and "(40 min)" in page and "Free time" in page
    assert "sa-class-btns" in page and "Add note" in page and "New test" in page  # R79-4 buttons
    assert "Marks, result, share on WhatsApp" not in page  # R79-4: small boxes, no detail text


def test_today_breaks_are_one_thin_line(app, client):  # noqa: F811
    first = Period.objects.get(branch=app["branch"], number=1)
    brk = Period.objects.create(branch=app["branch"], bell_set=first.bell_set, number=0, starts_at=dt.time(8, 40),
                                ends_at=dt.time(9, 0))  # fmt: skip
    brk.set_kind("break")
    brk.save()
    sign_in(client)
    page = client.get("/staff-app/").content.decode()
    assert 'class="sa-break"' in page and "sa-break-time" in page and "20 min" in page


def test_new_test_picker_and_note_student_list(app, client):  # noqa: F811
    section, kids = app["section"], app["kids"]
    english = Subject.objects.get(code="english")
    sign_in(client)
    page = client.get(f"/staff-app/tests/?pick={section.id}-{english.id}").content.decode()
    assert 'name="cls"' in page and f'value="{section.id}" checked' in page
    assert f'value="{section.id}-{english.id}" checked' in page and "<select" not in page
    StudentNote.objects.create(branch=app["branch"], student=kids[0], section=section, date=TUESDAY,
                               kind="complaint", category="homework", level="normal", text="x",
                               created_by=app["user"])  # fmt: skip
    page = client.get(f"/staff-app/notes/new/?section={section.id}").content.decode()
    assert "sa-stu-row" in page and "1 complaint · 30 days" in page
    row = page[page.index("sa-stu-row") :]
    assert row.index(kids[0].admission_no) < row.index(kids[0].full_name)  # code first, then the name


def test_share_comes_from_the_app_address_and_is_a_real_picture(app, client):  # noqa: F811
    section, kids = app["section"], app["kids"]
    english = Subject.objects.get(code="english")
    sign_in(client)
    client.post("/staff-app/tests/", {"pick": f"{section.id}-{english.id}", "topic": "Ch. 1", "total": "10",
                                      "date": TUESDAY.isoformat()})  # fmt: skip
    test = ClassTest.objects.get()
    client.post(f"/staff-app/tests/{test.id}/", {f"m{kids[0].id}": "8", "then": "result"})
    page = client.get(f"/staff-app/tests/{test.id}/result/").content.decode()
    assert (
        f'href="/staff-app/tests/{test.id}/sheet.jpg?download=1"' in page and "Send a link instead" not in page
    )  # R90-6
    # the app's own sign-in fetches it (the old /exams/ address sent this sign-in back to Today)
    jpg = client.get(f"/staff-app/tests/{test.id}/sheet.jpg?download=1")
    assert jpg.status_code == 200 and jpg["Content-Type"] == "image/jpeg" and jpg.content[:2] == b"\xff\xd8"
    assert client.get(f"/staff-app/tests/{test.id}/sheet.pdf").content[:4] == b"%PDF"


def test_attendance_share_after_saving(app, client):  # noqa: F811
    section, kids = app["section"], app["kids"]
    sign_in(client)
    url = f"/staff-app/register/{section.id}/"
    r = client.post(url, {f"s{kids[0].id}": "absent", f"s{kids[1].id}": "leave"})
    assert r.status_code == 302 and r["Location"] == f"/staff-app/register/{section.id}/done/"
    page = client.get(r["Location"]).content.decode()
    assert "Share attendance</a>" in page and kids[0].full_name in page and "wa.me" in page  # R90: was Share picture
    assert "Share today" in client.get(url).content.decode()  # already saved: share again from the register
    jpg = client.get(f"/staff-app/register/{section.id}/sheet.jpg?download=1")
    assert jpg.status_code == 200 and jpg.content[:2] == b"\xff\xd8"
    data = DS.day(section, TUESDAY)
    assert data["absent"] == 1 and data["leave"] == 1 and data["total"] == len(data["lines"])
    html = DS.sheet_html(section, TUESDAY, app["teacher"])
    assert "ATTENDANCE" in html and "Sana Teacher" in html and html.index(kids[0].admission_no) < html.index("ABSENT")
    # a shared link works without signing in, for that class and day only
    token = DS.share_token(section, TUESDAY, app["teacher"])
    anon = client.__class__()
    assert anon.get(f"/staff-app/register/{section.id}/sheet.pdf?t={token}").content[:4] == b"%PDF"
    assert anon.get(f"/staff-app/register/{section.id + 999}/sheet.pdf?t={token}").status_code in (302, 404)
    assert anon.get(f"/staff-app/register/{section.id}/sheet.pdf?t=bad").status_code == 302  # to sign in

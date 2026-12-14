"""Rounds 70–72 (project lead, 12 Dec 2026): the class-teacher warning counts staff records (with or without a
login); "— No teacher for now —" on a lecture; combined lectures across sections of one class; error page."""

import pytest

from apps.academics import timetable as T
from apps.academics.models import ClassLevel, Section, SectionSubject, Subject, TimetableEntry

from .test_round60 import _staff, school  # noqa: F401 (fixture)

pytestmark = pytest.mark.django_db


def _second_three(school):  # noqa: F811
    return Section.objects.create(
        branch=school["branch"], session=school["three"].session, class_level=ClassLevel.objects.get(code="class-3"),
        name="Daisy",
    )  # fmt: skip


def _teach(section, subject, teacher):
    SectionSubject.objects.update_or_create(
        branch_id=section.branch_id, section=section, subject=subject, defaults={"teacher_staff": teacher}
    )


def _first_lecture(section, day=0):
    return next(p for p in T.periods_for(section, day) if not p.is_break)


# ---- R70-A ----
def test_class_teacher_without_login_is_not_counted_missing(school, login_as):  # noqa: F811
    three, four = school["three"], school["four"]
    three.class_teacher_staff = school["aisha"]  # a staff record with no TASEMS login
    three.save()
    client = login_as(school["principal"])
    page = client.get("/setup/sections/").content.decode()
    assert "1 section has no class teacher" in page  # only Four-Lily, where nobody is chosen
    assert "1 class teacher has no TASEMS login yet" in page and "no login" in page
    only = client.get("/setup/sections/?show=missing").content.decode()
    assert str(four.name) in only and "Aisha Khan" not in only
    assert "Aisha Khan" in client.get("/setup/sections/?show=nologin").content.decode()


# ---- R70-B ----
def test_no_teacher_for_now(school, login_as):  # noqa: F811
    english = Subject.objects.get(code="english")
    three, four = school["three"], school["four"]
    for s in (three, four):
        _teach(s, english, school["aisha"])
    p3, p4 = _first_lecture(three), _first_lecture(four)
    T.save_grid(four, {(0, p4.id): english}, None)
    # Aisha already teaches Four at that time; with "No teacher for now" it is not a clash
    T.save_grid(three, {(0, p3.id): (english, T.NO_TEACHER)}, None)
    e = TimetableEntry.objects.get(section=three)
    assert e.no_teacher and e.teacher_staff_id is None and T.teacher_for(e, T._teacher_map([three])) is None
    client = login_as(school["principal"])
    page = client.get(f"/academics/section/{three.id}/timetable/").content.decode()
    assert "English" in page and "No teacher<" not in page and "Aisha Khan" not in page.split("tt-sheet", 1)[1]
    editor = client.get(f"/academics/section/{three.id}/timetable/?edit=1").content.decode()
    assert '<option value="none" selected>' in editor and "No teacher for now" in editor
    loads = {r["teacher"].id: r["count"] for r in T.teacher_loads(school["branch"], three.session)}
    assert loads[school["aisha"].id] == 1  # only Four's lecture


# ---- R70-C ----
def test_combined_lecture(school, login_as):  # noqa: F811
    english = Subject.objects.get(code="english")
    rose, daisy = school["three"], _second_three(school)
    for s in (rose, daisy):
        _teach(s, english, school["aisha"])
    pr, pd = _first_lecture(rose), _first_lecture(daisy)
    T.save_grid(daisy, {(0, pd.id): english}, None)
    with pytest.raises(ValueError):  # not combined: Aisha would be in two places
        T.save_grid(rose, {(0, pr.id): english}, None)
    T.save_grid(rose, {(0, pr.id): (english, None, {daisy.id})}, None)
    a, b = TimetableEntry.objects.get(section=rose), TimetableEntry.objects.get(section=daisy)
    assert a.group and a.group == b.group and b.subject == english
    assert T.clashes(school["branch"], rose.session) == []
    loads = {r["teacher"].id: r["count"] for r in T.teacher_loads(school["branch"], rose.session)}
    assert loads[school["aisha"].id] == 1  # one lecture, two sections
    grid = T.teacher_grid(school["branch"], rose.session, school["aisha"])
    assert grid["count"] == 1 and "Three-Daisy + Three-Rose" in grid["rows"][0]["cells"][0][0].where
    client = login_as(school["principal"])
    page = client.get(f"/academics/section/{rose.id}/timetable/").content.decode()
    assert "Combined:" in page and "Three-Daisy" in page
    editor = client.get(f"/academics/section/{rose.id}/timetable/?edit=1").content.decode()
    assert f'name="g_0_{pr.id}" value="{daisy.id}" data-name="Three-Daisy" checked' in editor
    # saving Daisy again keeps the lecture combined (the tick shows from Daisy's side too)
    T.save_grid(daisy, {(0, pd.id): (english, None, {rose.id})}, None)
    assert TimetableEntry.objects.filter(group=a.group).count() == 2
    # untick: Rose keeps the lecture, Daisy's box is emptied
    T.save_grid(rose, {(0, pr.id): (english, None, set())}, None)
    assert not TimetableEntry.objects.filter(section=daisy).exists()
    assert TimetableEntry.objects.get(section=rose).group is None


def test_combined_only_with_the_same_time_and_class(school):  # noqa: F811
    import datetime as dt

    from apps.academics.models import BellSet, Period

    english = Subject.objects.get(code="english")
    rose, four = school["three"], school["four"]
    pr = _first_lecture(rose)
    T.save_grid(rose, {(0, pr.id): (english, None, {four.id})}, None)  # another class: ignored
    assert TimetableEntry.objects.filter(section=four).count() == 0
    daisy = _second_three(school)
    daisy.gender_group = "girls"
    daisy.save()
    level = ClassLevel.objects.get(code="class-3")
    own = BellSet.objects.create(branch=school["branch"], name="Girls 3", from_level=level, to_level=level,
                                 gender_group="girls")  # fmt: skip
    Period.objects.create(branch=school["branch"], bell_set=own, days="", number=1, starts_at=dt.time(7, 5),
                          ends_at=dt.time(7, 40))  # fmt: skip
    assert T.bell_set_for(daisy) == own
    with pytest.raises(ValueError) as e:
        T.save_grid(rose, {(0, pr.id): (english, None, {daisy.id})}, None)
    assert "cannot be combined" in str(e.value.args[0])


# ---- R72 ----
def test_server_error_page_is_plain_and_logged(client, settings):
    from django.template.loader import render_to_string

    html = render_to_string("500.html")
    assert "Something went wrong" in html and "The Arqam Schools" in html and "errors.log" in html


# ---- R71 ----
def test_print_pdf_and_excel_timetables(school, login_as):  # noqa: F811
    import io

    from openpyxl import load_workbook

    english = Subject.objects.get(code="english")
    rose = school["three"]
    _teach(rose, english, school["aisha"])
    T.save_grid(rose, {(0, _first_lecture(rose).id): english}, None)
    client = login_as(school["principal"])
    url = "/academics/timetable/print/"
    page = client.get(url + "?what=school&how=print").content.decode()
    assert "A4 landscape" in page and "Class Three-Rose" in page and "Four-Lily" in page and "English" in page
    assert "THE ARQAM SCHOOLS" in page and "Printed on" in page and "(35 min)" in page
    one = client.get(f"{url}?what=section&section={rose.id}&how=print").content.decode()
    assert "Three-Rose" in one and "Four-Lily" not in one
    level = rose.class_level_id
    assert "Four-Lily" not in client.get(f"{url}?what=class&level={level}&how=print").content.decode()
    for what in ("teachers", f"teacher&teacher={school['aisha'].id}"):
        assert "Aisha Khan" in client.get(f"{url}?what={what}&how=print").content.decode()
    assert client.get(url + "?what=grand&how=print").status_code == 200
    assert client.get(url + "?what=grand_teachers&how=print").status_code == 200
    pdf = client.get(f"{url}?what=section&section={rose.id}&how=pdf")
    assert pdf["Content-Type"] == "application/pdf" and pdf.content[:4] == b"%PDF"
    from weasyprint import HTML

    html = client.get(f"{url}?what=section&section={rose.id}&how=print").content.decode()
    assert len(HTML(string=html).render().pages) == 1  # R73: one class, one A4 page
    xlsx = client.get(url + "?what=school&how=xlsx")
    assert "attachment" in xlsx["Content-Disposition"]
    book = load_workbook(io.BytesIO(xlsx.content))
    assert len(book.sheetnames) == 2 and book.active.page_setup.orientation == "landscape"
    assert client.get(url + "?what=nothing&how=print").status_code == 404
    assert client.get(url + "?what=school&how=a3").status_code == 404
    index = client.get("/academics/timetable/?tab=print").content.decode()
    assert "data-pd data-no-auto" in index and "Grand timetable" in index and "Pick sections" in index
    picked = client.get(f"{url}?what=picked&teacher={school['aisha'].id}&how=print").content.decode()
    assert "Aisha Khan" in picked and "Teacher timetable" in picked
    assert "Aisha Khan" not in client.get(f"{url}?what=picked&how=print").content.decode()  # nobody ticked
    classes = client.get("/academics/timetable/?tab=classes").content.decode()
    assert 'form="pick-classes"' in classes and "data-pick-bar" in classes


def test_detail_changes_opens_with_a_withdrawn_request(school, login_as):  # noqa: F811
    """The lead's errors.log: a request the staff member withdrew has nobody in "decided by", and the Recent list
    crashed on it (Failed lookup for key [username] in None)."""
    from apps.hr.models import ProfileChange

    ProfileChange.objects.create(branch=school["branch"], employee=school["aisha"], changes={"father_name": "X"},
                                 requested_by=school["principal"], status=ProfileChange.Status.WITHDRAWN)  # fmt: skip
    response = login_as(school["principal"]).get("/staff/changes/")
    assert response.status_code == 200 and "Withdrawn" in response.content.decode()


def test_no_platform_only_strftime_codes():
    """R73 fix (lead, 14 Dec 2026): "%-d" works on Linux but Windows' strftime rejects it, so the timetable print
    failed on the school computer. No date format in the code may use the glibc-only "%-" or Windows-only "%#"."""
    import re
    from pathlib import Path

    root = Path(__file__).resolve().parent.parent
    bad = [
        f"{f.relative_to(root)}:{i}"
        for top in ("apps", "config", "tasems")
        if (root / top).exists()
        for f in (root / top).rglob("*.py")
        for i, line in enumerate(f.read_text(encoding="utf-8").splitlines(), 1)
        if re.search(r"strftime\([^)]*%[-#][a-zA-Z]", line)
    ]
    assert not bad, bad

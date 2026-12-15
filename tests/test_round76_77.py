"""Rounds 76–77 (project lead, 15 Dec 2026).

R76-1: "Who is free?" — counts, free teachers as chips, busy teachers grouped by class.
R76-2: saving a timetable with a clash can keep both lectures; the clash shows under Clashes.
R76-3: the computer code before student names on attendance and other student lists.
R77-1: class tests in the staff app — absent students filled from attendance, marks, the A4 result sheet as JPG/PDF
(a signed link works without signing in), the office list for the Principal / Coordinator, and the student's progress.
R77-2: student notes — a teacher writes a complaint or good work; serious ones reach the Principal's app; the office
sees them all, writes the action, and the student's page shows them.
"""

import datetime as dt
from decimal import Decimal

import pytest

from apps.academics import timetable as T
from apps.academics.models import SectionSubject, Subject, TimetableEntry
from apps.accounts.models import Scope
from apps.attendance.models import AttendanceRecord, Status
from apps.exams import class_tests as CT
from apps.exams.models import ClassTest, ClassTestMark
from apps.hr.models import Employee, StaffNotice
from apps.people.models import Student, StudentNote

from .test_exam_documents import exam_setup  # noqa: F401 (fixture)
from .test_round25 import PASSWORD, TUESDAY, app, sign_in  # noqa: F401 (fixture)
from .test_round60 import _staff, school  # noqa: F401 (fixture)
from .test_round74_75 import _lecture

pytestmark = pytest.mark.django_db


# --- R76 -----------------------------------------------------------------------------------------------------------


def test_who_is_free_shows_counts_chips_and_busy_by_class(school, login_as):  # noqa: F811
    english = Subject.objects.get(code="english")
    _lecture(school["three"], english, 1, school["aisha"])
    client = login_as(school["principal"])
    page = client.get("/academics/timetable/?tab=teachers&day=0").content.decode()
    assert "who-free" in page and "1 busy" in page and "who-chip free" in page
    assert '<div class="who-level"><h4>Three</h4>' in page and "Saba Noor" in page
    assert page.index("who-chips") < page.index("who-busy")  # free first, then busy by class


def test_save_with_a_clash_keeps_both_lectures(school, login_as):  # noqa: F811
    english, maths = Subject.objects.get(code="english"), Subject.objects.get(code="mathematics")
    first = _lecture(school["three"], english, 1, school["aisha"])
    four = school["four"]
    SectionSubject.objects.create(branch_id=four.branch_id, section=four, subject=maths, teacher_staff=school["aisha"])
    cell = {(0, first.period_id): (maths, None)}
    with pytest.raises(ValueError):
        T.save_grid(four, cell, school["principal"])
    kept = []
    T.save_grid(four, cell, school["principal"], keep_clash=True, kept_out=kept)
    assert kept and "Aisha Khan" in str(kept[0])
    assert TimetableEntry.objects.filter(section=school["three"]).count() == 1  # the other class keeps its lecture
    assert TimetableEntry.objects.filter(section=four).count() == 1
    assert T.clashes(four.branch, four.session)  # shown under Clashes
    # the page: the clash warning offers "Save anyway (show as a clash)"
    client = login_as(school["principal"])
    TimetableEntry.objects.filter(section=four).delete()
    url = f"/academics/section/{four.id}/timetable/"
    page = client.post(url, {f"c_0_{first.period_id}": maths.id}).content.decode()
    assert "Save anyway (show as a clash)" in page
    r = client.post(url, {f"c_0_{first.period_id}": maths.id, "keep": "1"}, follow=True)
    assert "Saved with a clash" in r.content.decode()
    assert TimetableEntry.objects.filter(section=four).count() == 1


def test_computer_code_before_names_on_attendance_lists(app, login_as):  # noqa: F811
    from apps.core.templatetags.tasems_tags import code_chip

    kid = app["kids"][0]
    assert f">{kid.admission_no}</span>" in code_chip(kid) and code_chip(object()) == ""
    AttendanceRecord.objects.create(branch=app["branch"], student=kid, section=app["section"], date=TUESDAY,
                                    status=Status.ABSENT, marked_by=app["principal"])  # fmt: skip
    client = login_as(app["principal"])
    page = client.get(f"/attendance/absent/?date={TUESDAY.isoformat()}").content.decode()
    assert 'class="st-code num"' in page and page.index(f">{kid.admission_no}<") < page.index(kid.full_name)


# --- R77-1 class tests -----------------------------------------------------------------------------------------------


def test_class_test_in_the_staff_app(app, client):  # noqa: F811
    kids, section = app["kids"], app["section"]
    english = Subject.objects.get(code="english")
    AttendanceRecord.objects.create(branch=app["branch"], student=kids[1], section=section, date=TUESDAY,
                                    status=Status.ABSENT, marked_by=app["principal"])  # fmt: skip
    sign_in(client)
    assert "Class tests" in client.get("/staff-app/classes/").content.decode()
    page = client.get("/staff-app/tests/").content.decode()
    assert f'value="{section.id}-{english.id}"' in page
    r = client.post("/staff-app/tests/", {"pick": f"{section.id}-{english.id}", "topic": "Ch. 4 – Plants",
                                          "total": "20", "date": TUESDAY.isoformat()})  # fmt: skip
    test = ClassTest.objects.get()
    assert r.status_code == 302 and test.teacher == app["teacher"] and test.total_marks == 20
    page = client.get(f"/staff-app/tests/{test.id}/").content.decode()
    assert "Absent today (from attendance)" in page and kids[0].admission_no in page
    # above the total: nothing saved
    r = client.post(f"/staff-app/tests/{test.id}/", {f"m{kids[0].id}": "25", f"a{kids[1].id}": "1"})
    assert "not numbers or are above the total" in r.content.decode() and not ClassTestMark.objects.exists()
    r = client.post(f"/staff-app/tests/{test.id}/", {f"m{kids[0].id}": "17", f"a{kids[1].id}": "1", "then": "result"})
    assert r.status_code == 302 and r["Location"].endswith(f"/tests/{test.id}/result/")
    test.refresh_from_db()
    assert test.finished_at and ClassTestMark.objects.get(student=kids[0]).obtained == Decimal("17")
    page = client.get(f"/staff-app/tests/{test.id}/result/").content.decode()
    assert "85%" in page and "Share picture (WhatsApp)" in page and "data-app-share" in page
    # older app without the share bridge: WhatsApp opens with a link to the picture (lead, 15 Dec 2026)
    assert 'data-wa="https://wa.me/?text=' in page and "sheet.jpg%3Ft%3D" in page
    data = CT.result(test)
    assert data["appeared"] == 1 and data["absent"] == 1 and data["average"] == 85 and data["passed_pct"] == 100
    # the shared link works without signing in, only for this test and only with a good signature
    token = CT.share_token(test)
    anon = client.__class__()
    jpg = anon.get(f"/exams/class-tests/{test.id}/sheet.jpg?t={token}")
    assert jpg.status_code == 200 and jpg["Content-Type"] == "image/jpeg" and jpg.content[:2] == b"\xff\xd8"
    pdf = anon.get(f"/exams/class-tests/{test.id}/sheet.pdf?t={token}&download=1")
    assert pdf.status_code == 200 and pdf.content[:4] == b"%PDF" and "attachment" in pdf["Content-Disposition"]
    assert anon.get(f"/exams/class-tests/{test.id}/sheet.pdf?t=bad").status_code == 404
    assert anon.get(f"/exams/class-tests/{test.id}/sheet.pdf").status_code == 404
    other = ClassTest.objects.create(branch=test.branch, section=section, subject=english, date=TUESDAY, topic="x",
                                     total_marks=10, created_by=app["principal"])  # fmt: skip
    assert anon.get(f"/exams/class-tests/{other.id}/sheet.pdf?t={token}").status_code == 404


def test_teacher_cannot_open_another_teachers_test(app, client, make_user):  # noqa: F811
    urdu = Subject.objects.get(code="urdu")
    test = ClassTest.objects.create(branch=app["branch"], section=app["section"], subject=urdu, date=TUESDAY,
                                    topic="Sabaq 6", total_marks=10, created_by=app["principal"])  # fmt: skip
    sign_in(client)
    assert client.get(f"/staff-app/tests/{test.id}/").status_code == 404


def test_office_class_tests_for_coordinator_and_progress(app, login_as, make_user):  # noqa: F811
    english = Subject.objects.get(code="english")
    kid = app["kids"][0]
    test = ClassTest.objects.create(branch=app["branch"], section=app["section"], subject=english, date=TUESDAY,
                                    topic="Unit 5", total_marks=20, teacher=app["teacher"],
                                    created_by=app["user"])  # fmt: skip
    ClassTestMark.objects.create(branch=app["branch"], test=test, student=kid, obtained=Decimal("6"))
    coordinator = make_user("academic_coordinator", Scope.BRANCH, app["branch"])
    client = login_as(coordinator)
    page = client.get("/exams/class-tests/").content.decode()
    assert "Unit 5" in page and "New class test" in page
    r = client.post("/exams/class-tests/new/", {"pick": f"{app['section'].id}-{english.id}", "topic": "Unit 6",
                                               "total": "10", "date": TUESDAY.isoformat()})  # fmt: skip
    made = ClassTest.objects.get(topic="Unit 6")
    assert r.status_code == 302 and made.teacher == app["teacher"]  # the section's English teacher
    r = client.post(f"/exams/class-tests/{made.id}/", {f"m{kid.id}": "9", f"a{app['kids'][1].id}": "1"})
    assert r.status_code == 302 and ClassTestMark.objects.filter(test=made).count() == 2
    assert client.get(f"/exams/class-tests/{made.id}/sheet.pdf").status_code == 200
    # the student's progress: class tests by subject, and on the printed progress report
    summary = CT.student_summary(kid)
    assert summary[0]["tests"] == 2 and summary[0]["average"] == 60  # (30% + 90%) / 2
    page = client.get(f"/students/{kid.id}/").content.decode()
    assert "Class tests by subject" in page and 'href="#progress"' in page
    report = client.get(f"/exams/progress/{kid.id}/").content.decode()
    assert "Class tests" in report and "60%" in report
    teacher = make_user("class_teacher", Scope.BRANCH, app["branch"])
    assert login_as(teacher).get("/exams/class-tests/").status_code == 403


# --- R77-2 student notes ---------------------------------------------------------------------------------------------


def test_student_note_from_the_app_reaches_the_principal(app, client, login_as, make_user):  # noqa: F811
    kid, section = app["kids"][0], app["section"]
    principal = app["principal"]
    boss = Employee.objects.create(branch=app["branch"], code="P1", full_name="Principal Sahib", gender="male",
                                   designation="Principal", staff_type="teaching", joined_on=dt.date(2026, 4, 1),
                                   user=principal)  # fmt: skip
    sign_in(client)
    page = client.get(f"/staff-app/notes/new/?section={section.id}").content.decode()
    assert kid.admission_no in page and kid.full_name in page
    r = client.post("/staff-app/notes/new/", {"section": section.id, "student": kid.id, "kind": "complaint",
                                              "category": "fight", "level": "serious",
                                              "text": "Pushed a class fellow on the stairs."})  # fmt: skip
    assert r.status_code == 302
    note = StudentNote.objects.get()
    assert note.teacher == app["teacher"] and note.level == "serious" and note.status == "new"
    notice = StaffNotice.objects.get(employee=boss, kind="student_note")
    assert "Serious complaint" in notice.title and kid.admission_no in notice.body
    # a normal complaint without "Tell the Principal now" sends nothing more
    client.post(
        "/staff-app/notes/new/",
        {
            "section": section.id,
            "student": kid.id,
            "kind": "complaint",
            "category": "homework",
            "level": "normal",
            "text": "No homework.",
        },
    )
    client.post("/staff-app/notes/new/", {"section": section.id, "student": kid.id, "kind": "good",
                                          "text": "Helped a class fellow."})  # fmt: skip
    assert StaffNotice.objects.filter(kind="student_note").count() == 1
    assert StudentNote.objects.get(kind="good").category == "good"
    assert (
        "Already 2 complaints"
        in client.get(f"/staff-app/notes/new/?section={section.id}&student={kid.id}").content.decode()
    )
    assert "Pushed a class fellow" in client.get("/staff-app/notes/").content.decode()  # her own class
    # the office: the Principal sees all, opening marks them seen, and writes the action
    office = login_as(principal)
    page = office.get("/students/notes/").content.decode()
    assert "Pushed a class fellow" in page and "note-new" in page and "Write action" in page
    note.refresh_from_db()
    assert note.seen_at is not None
    office.post(f"/students/notes/{note.id}/action/", {"action": "Parents called"})
    note.refresh_from_db()
    assert note.action == "Parents called" and note.status == "action"
    page = office.get(f"/students/{kid.id}/").content.decode()
    assert "Student notes" in page and "Parents called" in page
    # an Admin (admissions officer) may see them; a subject teacher login may not
    admin = make_user("admissions_officer", Scope.BRANCH, app["branch"])
    assert login_as(admin).get("/students/notes/").status_code == 200
    other = make_user("subject_teacher", Scope.BRANCH, app["branch"])
    assert login_as(other).get("/students/notes/").status_code == 403


def test_attention_list_three_complaints_in_30_days(app):  # noqa: F811
    from apps.people import notes as N

    kid = app["kids"][0]
    for d in (1, 5, 20):
        StudentNote.objects.create(branch=app["branch"], student=kid, date=TUESDAY - dt.timedelta(days=d),
                                   category="late", text="Late", created_by=app["principal"])  # fmt: skip
    rows = N.attention(app["branch"].id, TUESDAY)
    assert rows and rows[0][0] == kid and rows[0][1] == 3 and rows[0][2] == [("Late", 3)]
    assert N.attention(app["branch"].id, TUESDAY + dt.timedelta(days=15)) == []  # one is now older than 30 days
    assert Student.objects.filter(teacher_notes__isnull=False).distinct().count() == 1

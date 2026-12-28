"""Staff records, attendance from the biometric machine, and leave."""

import datetime as dt
import io

import pytest
from django.utils import timezone
from openpyxl import Workbook

from apps.accounts.models import Scope
from apps.hr import services as S
from apps.hr.models import DutyTime, Employee, Holiday, HRSettings, LeaveType, Punch, StaffDay

pytestmark = pytest.mark.django_db
TODAY = dt.date(2026, 10, 16)  # Friday
SUN, MON, TUE, WED, THU = (dt.date(2026, 10, d) for d in (11, 12, 13, 14, 15))


@pytest.fixture(autouse=True)
def fixed_today(monkeypatch):
    moment = timezone.make_aware(dt.datetime(2026, 10, 16, 18, 0))
    monkeypatch.setattr(timezone, "localdate", lambda *a, **k: TODAY)
    monkeypatch.setattr(timezone, "now", lambda: moment)


@pytest.fixture
def hr(org, make_user):
    branch = org["samanabad"]
    HRSettings.objects.filter(branch=branch).update(grace_minutes=10, half_day_after=dt.time(10, 0))
    # Since round 7 the times are kept per staff type (Setup → Staff duty times).
    DutyTime.objects.filter(branch=branch).update(grace_minutes=10, half_day_after=dt.time(10, 0))
    principal = make_user("principal", Scope.BRANCH, branch)
    counter = {"n": 0}

    def employee(**extra):
        counter["n"] += 1
        data = {
            "branch": branch,
            "code": f"E{counter['n']}",
            "machine_id": str(counter["n"]),
            "full_name": f"Staff {counter['n']}",
            "gender": "female",
            "designation": "Teacher",
            "staff_type": "teaching",
            "joined_on": dt.date(2025, 1, 1),
        }
        data.update(extra)
        e = Employee.objects.create(**data)
        if e.machine_id:  # on the machine since joining, so days without a punch are absent
            Employee.objects.filter(pk=e.pk).update(machine_id_since=e.joined_on)
            e.refresh_from_db()
        return e

    return {"branch": branch, "principal": principal, "employee": employee, "session": org["session"]}


def punch(e, date, hh, mm, user):
    at = timezone.make_aware(dt.datetime.combine(date, dt.time(hh, mm)))
    return Punch.objects.create(branch=e.branch, employee=e, at=at, created_by=user)


def status(e, date):
    return StaffDay.objects.get(employee=e, date=date).status


def test_status_from_punches(hr):
    on_time, late, half, absent = (hr["employee"]() for _ in range(4))
    p = hr["principal"]
    punch(on_time, WED, 7, 50, p)  # within 10 minutes' grace
    punch(on_time, WED, 14, 5, p)
    punch(late, WED, 8, 1, p)
    punch(half, WED, 10, 30, p)
    S.rebuild_days(hr["branch"], WED, WED)
    assert [status(e, WED) for e in (on_time, late, half, absent)] == ["present", "late", "half_day", "absent"]
    day = StaffDay.objects.get(employee=on_time, date=WED)
    assert (day.first_in, day.last_out, day.hours) == (dt.time(7, 50), dt.time(14, 5), 6.2)


def test_off_days_holidays_and_today(hr):
    e = hr["employee"]()
    Holiday.objects.create(date=TUE, name="Test holiday")
    S.rebuild_days(hr["branch"], SUN, TODAY)
    assert status(e, SUN) == "off" and status(e, TUE) == "holiday" and status(e, MON) == "absent"
    assert not StaffDay.objects.filter(employee=e, date=TODAY).exists()  # not in yet today
    punch(e, SUN, 9, 0, hr["principal"])
    S.rebuild_days(hr["branch"], SUN, SUN)
    assert status(e, SUN) == "present"


def test_without_duty_time_everyone_who_came_is_present(hr):
    HRSettings.objects.filter(branch=hr["branch"]).update(duty_starts=None, half_day_after=None)
    DutyTime.objects.filter(branch=hr["branch"]).delete()
    e = hr["employee"]()
    punch(e, WED, 11, 0, hr["principal"])
    S.rebuild_days(hr["branch"], WED, WED)
    assert status(e, WED) == "present"


def test_approved_leave_and_balance(hr, make_user):
    e = hr["employee"]()
    clerk = make_user("principal", Scope.BRANCH, hr["branch"])
    casual = LeaveType.objects.get(code="casual")
    casual.days_per_year = 10
    casual.save()
    req = S.request_leave(e, casual, MON, THU, "Family", clerk)
    assert req.days == 4
    with pytest.raises(ValueError):
        S.request_leave(e, casual, WED, WED, "Again", clerk)  # overlaps
    with pytest.raises(ValueError):
        S.decide_leave(req, clerk, approve=True)  # cannot approve own request
    S.decide_leave(req, hr["principal"], approve=True)
    assert status(e, TUE) == "leave"
    balance = {t.code: (allowed, used) for t, allowed, used, _p, _left in S.leave_balance(e, hr["session"])}
    assert balance["casual"] == (10, 4)
    S.cancel_leave(req, hr["principal"])
    assert status(e, TUE) == "absent"


def test_correction_is_kept_and_audited(hr):
    e = hr["employee"]()
    S.rebuild_days(hr["branch"], WED, WED)
    S.correct_day(e, WED, "present", "Machine was off", hr["principal"], first_in=dt.time(7, 40))
    S.rebuild_days(hr["branch"], WED, WED)
    assert status(e, WED) == "present"
    S.remove_correction(e, WED, hr["principal"])
    assert status(e, WED) == "absent"


DAT = b"  101\t2026-10-14 07:52:10\t1\t0\t1\t0\n  102\t2026-10-14 08:15:00\t1\t0\t1\t0\n  999\t2026-10-14 08:00:00\t1\n"


def test_machine_files_in_three_formats(hr):
    a, b = hr["employee"](machine_id="101"), hr["employee"](machine_id="102")
    check = S.check_punches(hr["branch"], S.read_machine_file(DAT, "attlog.dat"))
    assert len(check.matched) == 2 and check.unknown_ids == {"999": 1}
    assert S.save_punches(hr["branch"], check, hr["principal"], "attlog.dat") == 2
    assert status(a, WED) == "present" and status(b, WED) == "late"

    csv = b"AC-No.,Name,Time\n101,Staff,15/10/2026 07:30\n102,Staff,15/10/2026 07:31 AM\n"
    check = S.check_punches(hr["branch"], S.read_machine_file(csv, "export.csv"))
    S.save_punches(hr["branch"], check, hr["principal"], "export.csv")
    assert status(b, THU) == "present"

    wb = Workbook()
    wb.active.append(["Emp No", "Date", "Time"])
    wb.active.append([101, dt.date(2026, 10, 13), dt.time(7, 44)])
    buf = io.BytesIO()
    wb.save(buf)
    check = S.check_punches(hr["branch"], S.read_machine_file(buf.getvalue(), "x.xlsx"))
    assert len(check.matched) == 1
    again = S.check_punches(hr["branch"], S.read_machine_file(DAT, "attlog.dat"))
    assert again.already == 2  # importing the same file twice adds nothing


def test_samanabad_settings_are_seeded(seeded):
    hr = HRSettings.objects.get(branch__code="fsd-samanabad")
    assert (hr.duty_starts, hr.duty_ends, hr.working_days) == (dt.time(7, 45), dt.time(13, 45), [0, 1, 2, 3, 4, 5])
    assert not LeaveType.objects.filter(is_paid=True).exists()


def test_month_sheet_counts_unpaid_days(hr):
    e = hr["employee"]()
    punch(e, WED, 7, 30, hr["principal"])
    req = S.request_leave(e, LeaveType.objects.get(code="casual"), MON, TUE, "Family", e.branch and hr["principal"])
    from apps.accounts.models import User

    S.decide_leave(req, User.objects.create_superuser("hr-admin", password="x-Unused-123"), approve=True)
    S.rebuild_days(hr["branch"], dt.date(2026, 10, 1), TODAY)
    dates, rows = S.month_sheet(hr["branch"], dt.date(2026, 10, 1))
    totals = rows[0]["totals"]
    assert len(dates) == 31 and totals["present"] == 1 and totals["leave"] == 2
    # absent on every other working day up to Thursday 15th, plus 2 days of unpaid leave
    assert totals["unpaid"] == totals["absent"] + 2


# --- Screens ---------------------------------------------------------------------------------


def test_principal_adds_staff_and_imports_machine_file(hr, login_as):
    client = login_as(hr["principal"])
    assert client.get("/staff/").status_code == 200
    client.post(
        "/staff/new/",
        {
            "code": "T-1",
            "full_name": "Test Teacher",
            "father_name": "Test Father",
            "gender": "female",
            "cnic": "33100-1234567-1",
            "phone": "0300-1234567",
            "designation": "Junior Teacher",
            "staff_type": "teaching",
            "joined_on": "2025-04-01",
            "machine_id": "101",
        },
    )
    e = Employee.objects.get(code="T-1")
    assert (e.cnic, e.phone) == ("3310012345671", "03001234567")
    upload = io.BytesIO(DAT)
    upload.name = "attlog.dat"
    page = client.post("/staff/attendance/import/", {"step": "check", "file": upload})
    assert page.context["check"].unknown_ids == {"102": 1, "999": 1}
    client.post("/staff/attendance/import/", {"step": "import", "token": page.context["token"]})
    assert status(e, WED) == "present"
    day = client.get("/staff/attendance/?date=2026-10-14").content.decode()
    assert "Test Teacher" in day and "07:52" in day
    client.post(
        "/staff/attendance/?date=2026-10-13", {"employee": e.id, "status": "present", "note": "Machine was off"}
    )
    assert StaffDay.objects.get(employee=e, date=TUE).is_corrected
    sheet = client.get("/staff/attendance/month/?month=2026-10&format=xlsx")
    assert sheet.status_code == 200 and sheet["Content-Type"].startswith("application/vnd.openxml")


def test_staff_import_from_excel(hr, login_as):
    wb = Workbook()
    wb.active.append(
        ["Employee Code *", "Full Name *", "Gender *", "Designation *", "Staff Type *", "Joining Date *", "Machine ID"]
    )
    wb.active.append(["S-1", "Qari Sahib", "Male", "Hifz Teacher", "Qari", "01/04/2020", 7])
    wb.active.append(["S-2", "Guard", "M", "Guard", "Support", dt.date(2021, 5, 1), ""])
    buf = io.BytesIO()
    wb.save(buf)
    buf.seek(0)
    buf.name = "staff.xlsx"
    client = login_as(hr["principal"])
    page = client.post("/staff/import/", {"step": "check", "file": buf})
    assert page.context["result"].ok
    client.post("/staff/import/", {"step": "import", "token": page.context["token"]})
    assert Employee.objects.get(code="S-1").staff_type == "hifz" and Employee.objects.get(code="S-1").machine_id == "7"


def test_self_service_leave(hr, login_as, make_user):
    teacher = make_user("class_teacher", Scope.BRANCH, hr["branch"])
    e = hr["employee"](user=teacher)
    client = login_as(teacher)
    assert "My attendance" in client.get("/staff/me/").content.decode()
    client.post(
        "/staff/me/leave/",
        {
            "leave_type": LeaveType.objects.get(code="sick").id,
            "starts_on": "2026-10-19",
            "ends_on": "2026-10-20",
            "reason": "Fever",
        },
    )
    req = e.leave_requests.get()
    assert req.days == 2 and req.status == "pending"
    assert client.get("/staff/").status_code == 403  # teachers do not see the staff register
    login_as(hr["principal"]).post("/staff/leave/", {"id": req.id, "decision": "approve"})
    req.refresh_from_db()
    assert req.status == "approved"


def test_other_branch_cannot_see_staff(hr, org, login_as, make_user):
    e = hr["employee"]()
    other = login_as(make_user("principal", Scope.BRANCH, org["fsd_franchise"]))
    assert other.get(f"/staff/{e.id}/").status_code == 404


def test_staff_form_designations_cv_and_privacy(hr, login_as, make_user, org, tmp_path, settings):
    from django.core.files.uploadedfile import SimpleUploadedFile

    settings.MEDIA_ROOT = tmp_path
    client = login_as(hr["principal"])
    page = client.get("/staff/new/").content.decode()
    assert "Vice Principal" in page and "Janitorial staff" in page and "Name (Urdu)" not in page
    data = {
        "code": "T1",
        "full_name": "Sana Tariq",
        "father_name": "Tariq Mehmood",
        "husband_name": "",
        "gender": "female",
        "designation": "Senior Teacher",
        "staff_type": "teaching",
        "joined_on": "2026-04-01",
        "address": "Samanabad",
        "permanent_address": "Jhang",
    }
    bad = client.post("/staff/new/", {**data, "cv": SimpleUploadedFile("cv.exe", b"MZ")}).content.decode()
    assert "JPG, PNG or PDF" in bad
    done = client.post("/staff/new/", {**data, "cv": SimpleUploadedFile("cv.pdf", b"%PDF-1.4 cv")})
    e = Employee.objects.get(code="T1")
    assert done.status_code == 302 and e.cv and e.permanent_address == "Jhang"
    assert "private/staff-cv/" in e.cv.name and "cv.pdf" not in e.cv.name  # random name, private folder
    assert client.get(f"/staff/{e.id}/cv/").status_code == 200
    outsider = login_as(make_user("principal", Scope.BRANCH, org["fsd_franchise"]))
    assert outsider.get(f"/staff/{e.id}/cv/").status_code in (403, 404)


def test_staff_import_keeps_numbers_and_can_leave_out_impossible_rows(hr, login_as):
    wb = Workbook()
    wb.active.append(
        ["Employee Code *", "Full Name *", "Gender *", "Designation *", "Staff Type *", "Joining Date *", "Mobile"]
    )
    wb.active.append(["S-1", "Qari Sahib", "Male", "Hifz Teacher", "Qari", "01/04/2020", "041-2660265"])
    wb.active.append(["S-2", "Guard", "M", "Guard", "Support", "not a date", ""])
    buf = io.BytesIO()
    wb.save(buf)
    buf.seek(0)
    buf.name = "staff.xlsx"
    client = login_as(hr["principal"])
    page = client.post("/staff/import/", {"step": "check", "file": buf})
    body = page.content.decode()
    assert "Imported as written" in body and "Skip the problems and import 1 staff member" in body
    client.post("/staff/import/", {"step": "import", "token": page.context["token"], "skip": "1"})
    qari = Employee.objects.get(code="S-1")
    assert qari.alt_phone == "041-2660265" and not Employee.objects.filter(code="S-2").exists()


def test_r101_holiday_added_later_turns_absent_into_holiday(hr, login_as, org, make_user):
    """R101 (lead, 28 Dec 2026): a holiday added after its date has passed shows as Holiday at once; removing it
    works the day out again; a day corrected by hand stays as corrected."""
    absent, came, corrected = (hr["employee"]() for _ in range(3))
    punch(came, TUE, 7, 55, hr["principal"])
    S.rebuild_days(hr["branch"], MON, THU)
    S.correct_day(corrected, TUE, "absent", "Told to stay home", hr["principal"])
    assert status(absent, TUE) == "absent" and status(absent, WED) == "absent"
    client = login_as(hr["principal"])
    page = client.post(
        "/academics/holidays/",
        {"starts_on": "2026-10-13", "ends_on": "2026-10-14", "name": "Rain", "students_off": "on", "staff_off": "on"},
        follow=True,
    ).content.decode()
    assert "4 staff attendance days changed to Holiday" in page  # all Absent days but the hand-corrected one
    assert status(absent, TUE) == "holiday" and status(absent, WED) == "holiday"
    assert status(came, TUE) == "present"  # came in on the holiday
    assert status(corrected, TUE) == "absent"  # hand correction kept
    assert status(absent, MON) == "absent" and status(absent, THU) == "absent"
    h = Holiday.objects.get(branch=hr["branch"], date=WED)
    client.post("/academics/holidays/", {"remove": h.id})
    assert status(absent, WED) == "absent" and status(absent, TUE) == "holiday"


def test_r101_students_only_or_network_holiday(hr, login_as, make_user):
    e = hr["employee"]()
    S.rebuild_days(hr["branch"], MON, THU)
    client = login_as(hr["principal"])
    client.post("/academics/holidays/", {"starts_on": "2026-10-12", "name": "Parents day", "students_off": "on"})
    assert status(e, MON) == "absent"  # staff were not off
    admin = login_as(make_user("network_admin", Scope.NETWORK))
    admin.post(
        "/academics/holidays/",
        {"starts_on": "2026-10-15", "name": "Network day", "students_off": "on", "staff_off": "on", "everywhere": "on"},
    )
    assert status(e, THU) == "holiday"

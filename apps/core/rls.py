"""Database-level branch isolation (PostgreSQL row-level security) — the second lock.

The first lock is in the application (`Model.objects.for_user`). This second lock is in
the database itself: during a signed-in web request, PostgreSQL only returns or accepts
rows whose `branch_id` belongs to the user's branches, even if application code forgets
to filter. Background jobs and management commands run without the restriction.

It only works when the application connects as an ordinary database role. A PostgreSQL
superuser, or a role with BYPASSRLS, ignores these rules — `manage.py check_security`
reports that. See docs/DEPLOYMENT.md.
"""

from contextlib import contextmanager

from django.db import connection

# Every table that has a branch_id column (branch-owned data).
RLS_TABLES = [
    "organisation_campus",
    "academics_section",
    "people_guardian",
    "people_student",
    "people_enrolment",
    "people_sectionmove",
    "attendance_attendancerecord",
    "attendance_sectionattendance",
    "diary_diary",
    "exams_mark",
    "exams_resultremark",
    "exams_rating",
    "exams_examrating",
    "academics_bellset",
    "fees_feerate",
    "fees_voucher",
    "fees_charge",
    "fees_payment",
    "fees_paymentallocation",
    "fees_concession",
    "fees_familyvoucher",
    "fees_familyvoucheritem",
    "jobs_job",
    "academics_sectionsubject",
    "academics_period",
    "academics_timetableentry",
    "accounting_income",
    "accounting_openingbalance",
    "payroll_employeepay",
    "payroll_payrollrun",
    "payroll_payslip",
    "inventory_item",
    "inventory_stockmove",
    "inventory_sale",
    "inventory_saleline",
    "events_event",
    "events_eventclass",
    "events_ticketsale",
    "events_eventexpense",
    "payroll_salarychange",
    "payroll_manualdays",
    "payroll_salarypayment",
    "payroll_payrollrules",
    "payroll_payadjustment",
    "payroll_advance",
    "payroll_advancemonth",
    "payroll_advancerecovery",
    "payroll_securityrelease",
    "hifz_hifzlesson",
    "hifz_paratest",
    "hr_employee",
    "hr_leaverequest",
    "hr_punch",
    "hr_staffday",
    "hr_qualification",
    "hr_certificate",
    "hr_experience",
    "hr_attendancemachine",
    "hr_profilechange",
    "hr_recordchange",
    "hr_staffdocument",
    "hr_agreement",
    "hr_itemissue",
    "hr_resignation",
    "hr_dutytime",
    "hiring_candidate",
    "hiring_candidatecv",
    "hiring_cvfile",
    "hiring_education",
    "hiring_experience",
    "hiring_vacancy",
    "hiring_application",
    "hiring_applicationstep",
    "hiring_interviewsheet",
    "hiring_candidatecall",
    "hiring_onlineapplication",
    "admissions_inquiry",
    "admissions_followup",
    "academics_teacheraway",  # R74
    "academics_substitution",
    "hr_staffnotice",
    "exams_classtest",  # R77
    "exams_classtestmark",
    "people_studentnote",
]

# Policies are created by migrations: core/, exams/, fees/, hr/ and admissions/0002_row_level_security.py.


@contextmanager
def branch_scope(branch_ids):
    """Within this block the database only shows rows of `branch_ids`."""
    ids = ",".join(str(int(i)) for i in sorted(branch_ids))
    with connection.cursor() as cursor:
        cursor.execute(
            "SELECT set_config('tasems.enforce', 'on', false), set_config('tasems.branches', %s, false)", [ids]
        )
    try:
        yield
    finally:
        # Every request sets its own scope first, so a failed reset cannot leak access;
        # resetting keeps reused connections clean for non-request work.
        try:
            with connection.cursor() as cursor:
                cursor.execute(
                    "SELECT set_config('tasems.enforce', '', false), set_config('tasems.branches', '', false)"
                )
        except Exception:  # noqa: BLE001 - connection may be closed or in a failed transaction
            connection.close()


@contextmanager
def unrestricted():
    """Lifts the branch restriction for one small look-up and puts it back as it was. Only for a look-up that must
    happen before anyone is signed in — the staff app finding the staff record of a mobile number (R25) — or that
    must see the whole network: the employee codes in use, for the next code and the "already used" check (R50)."""
    with connection.cursor() as cursor:
        cursor.execute("SELECT current_setting('tasems.enforce', true), current_setting('tasems.branches', true)")
        enforce, branches = cursor.fetchone()
        cursor.execute("SELECT set_config('tasems.enforce', '', false)")
    try:
        yield
    finally:
        with connection.cursor() as cursor:
            cursor.execute(
                "SELECT set_config('tasems.enforce', %s, false), set_config('tasems.branches', %s, false)",
                [enforce or "", branches or ""],
            )


class RowLevelSecurityMiddleware:
    """Applies the user's branches to the database for the whole request."""

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        user = getattr(request, "user", None)
        if user is None or not user.is_authenticated:
            branch_ids = set()
        else:
            from apps.parents.services import branch_ids_for

            # A parent (who may also be staff) also reads their children's branches; the
            # parent screens then narrow every query to their own children.
            branch_ids = set(user.accessible_branch_ids()) | branch_ids_for(user)
            if request.session.get("staff_app"):  # the staff app: the person's own branch (R25)
                from apps.hr.models import Employee

                branch_ids |= set(
                    Employee.objects.filter(user=user, status=Employee.Status.ACTIVE).values_list(
                        "branch_id", flat=True
                    )
                )
        with branch_scope(branch_ids):
            return self.get_response(request)

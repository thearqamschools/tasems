from django.urls import reverse
from django.utils.translation import gettext as _
from django.utils.translation import ngettext

from apps.core.branch import accessible_branches, current_branch
from apps.organisation.models import AcademicSession

MAX_SWITCHER_BRANCHES = 400


def _has_print_jobs(user):
    from apps.jobs.models import Job

    return Job.objects.filter(requested_by=user).exists()


def _menu(user, branch):
    """The sidebar: groups of (url, label, icon). Only pages this user may open are listed; every
    item uses the same permission the page itself checks, so the menu never leads to a refusal."""

    def perm(name):
        return branch is not None and user.has_branch_perm(name, branch.id)

    groups = []

    def group(label, items):
        items = [i for i in items if i]
        if items:
            groups.append((label, items))

    reports = branch is not None and any(
        perm(p)
        for p in (
            "people.view_student",
            "attendance.view_attendancerecord",
            "fees.view_voucher",
            "fees.view_defaulters",
            "admissions.view_inquiry",
            "exams.view_mark",
            "hr.view_employee",
            "accounting.view_expense",
        )
    )
    group(
        _("Overview"),
        [
            (reverse("home"), _("Dashboard"), "layout-dashboard"),
            reports and (reverse("reports:index"), _("Reports"), "file-text"),
            branch is not None
            and perm("attendance.view_attendancerecord")
            and (reverse("insights:attention"), _("Needs attention"), "triangle-alert"),
            branch is not None and (reverse("notices:index"), _("Notices"), "inbox"),
            _has_print_jobs(user) and (reverse("jobs:index"), _("My print jobs"), "printer"),
        ],
    )

    attendance_items = []
    if perm("attendance.view_attendancerecord"):
        attendance_items = [
            (reverse("attendance:today"), _("Attendance"), "calendar-check"),
            (reverse("attendance:absentees"), _("Absent students"), "circle-alert"),
        ]
        if len(user.accessible_branch_ids("attendance.view_attendancerecord")) > 1:
            attendance_items.append((reverse("attendance:branches"), _("All my branches"), "building-2"))
    group(
        _("Students"),
        [
            perm("people.view_student") and (reverse("people:student_list"), _("Students"), "users"),
            perm("admissions.view_inquiry") and (reverse("admissions:index"), _("Admission inquiries"), "user-plus"),
            perm("admissions.view_inquiry") and (reverse("admissions:report"), _("Admissions report"), "file-text"),
            *attendance_items,
            perm("people.add_student")
            and (reverse("people:student_import"), _("Import from Excel"), "file-spreadsheet"),
            perm("people.add_enrolment") and (reverse("people:promotion"), _("Promotion"), "graduation-cap"),
            perm("people.change_student") and (reverse("people:students_move"), _("Move students"), "users"),
        ],
    )
    group(
        _("Academics"),
        [
            perm("diary.view_diary") and (reverse("diary:day"), _("Daily Diary"), "notebook-pen"),
            perm("exams.view_mark") and (reverse("exams:index"), _("Exams & Results"), "graduation-cap"),
            perm("academics.view_section") and (reverse("academics:index"), _("Timetable"), "clock"),
            perm("academics.view_section") and (reverse("academics:holidays"), _("Holiday calendar"), "calendar-check"),
            perm("hifz.view_hifzlesson") and (reverse("hifz:index"), _("Hifz"), "book-open"),
            perm("academics.view_section")
            and user.subject_sections.exists()
            and (reverse("academics:my_timetable"), _("My timetable"), "calendar-check"),
        ],
    )
    fees = perm("fees.view_voucher")
    group(
        _("School Fee"),
        [
            perm("fees.add_payment") and (reverse("fees:quick"), _("Barcode"), "scan-barcode"),
            fees and (reverse("fees:index"), _("Fees"), "wallet"),
            perm("fees.add_voucher") and (reverse("fees:generate"), _("Generate vouchers"), "receipt"),
            fees and (reverse("fees:vouchers"), _("Vouchers"), "list-checks"),
            fees and (reverse("fees:family_vouchers"), _("Family vouchers"), "users"),
            perm("fees.view_defaulters") and (reverse("fees:defaulters"), _("Defaulters"), "triangle-alert"),
            fees and (reverse("fees:collections"), _("Daily collection"), "coins"),
            fees and (reverse("fees:concessions"), _("Discounts"), "badge-percent"),
        ],
    )
    group(
        _("Finance"),
        [
            perm("accounting.view_expense") and (reverse("accounting:index"), _("Expenses"), "receipt"),
            perm("accounting.view_expense") and (reverse("accounting:book"), _("Cash & bank book"), "landmark"),
            perm("accounting.view_expense")
            and (reverse("accounting:profit_loss"), _("Profit & loss"), "file-spreadsheet"),
            perm("inventory.view_item") and (reverse("inventory:index"), _("Shop & stock"), "package"),
            perm("inventory.add_sale") and (reverse("inventory:sell"), _("Sell"), "shopping-cart"),
            bool(user.accessible_branch_ids("fees.view_royalty"))
            and (reverse("fees:royalty"), _("Royalty"), "landmark"),
        ],
    )
    group(
        _("Events"),
        [
            perm("events.view_event") and (reverse("events:index"), _("Events & Tickets"), "calendar-check"),
        ],
    )
    staff = perm("hr.view_employee")
    group(
        _("Staff"),
        [
            staff and (reverse("hr:index"), _("Staff"), "briefcase"),
            staff and (reverse("hr:day"), _("Staff attendance"), "user-check"),
            staff and (reverse("hr:month"), _("Monthly sheet"), "file-spreadsheet"),
            staff and (reverse("hr:leaves"), _("Leave"), "inbox"),
            perm("hr.change_employee") and (reverse("hr:changes"), _("Detail changes"), "user-check"),
            perm("payroll.view_payrollrun") and (reverse("payroll:index"), _("Payroll"), "wallet"),
            getattr(user, "employee", None) is not None and (reverse("hr:mine"), _("My attendance"), "clock"),
        ],
    )
    hiring = perm("hiring.view_candidate")
    group(
        _("Hiring"),
        [
            hiring and (reverse("hiring:index"), _("CV bank"), "file-text"),
            perm("hiring.add_candidate") and (reverse("hiring:add"), _("Add a CV"), "user-plus"),
            perm("hiring.add_candidate") and (reverse("hiring:import"), _("Import CVs"), "file-spreadsheet"),
            perm("hiring.view_vacancy") and (reverse("hiring:vacancies"), _("Vacancies"), "briefcase"),
            perm("hiring.view_application") and (reverse("hiring:interviews"), _("Interviews"), "calendar-check"),
            hiring and (reverse("hiring:report"), _("Hiring report"), "file-spreadsheet"),
            hiring and (reverse("hiring:bin"), _("Bin"), "x"),
        ],
    )
    can_setup = (
        user.is_superuser
        or perm("academics.change_section")
        or perm("fees.change_feerate")
        or bool(user.accessible_branch_ids("accounts.view_user"))
        or bool(user.accessible_branch_ids("organisation.change_branch"))
    )
    group(
        _("Settings"),
        [
            can_setup and (reverse("setup:hub"), _("Setup"), "settings"),
            user.is_staff and ("/admin/", _("Advanced setup"), "file-text"),
            user.is_staff and (reverse("design_system"), _("Design system"), "palette"),
        ],
    )
    return groups


SMALL_WORDS = {"a", "an", "and", "as", "at", "by", "for", "from", "in", "of", "on", "or", "the", "to", "with"}


def title_case(text):
    """Menu labels: every word starts with a capital, except small joining words (of, and, by …) after the
    first. Letters after the first are kept, so "CV bank" stays "CV Bank"; Urdu text is unchanged."""
    words = str(text).split(" ")
    out = []
    for i, w in enumerate(words):
        if w and (i == 0 or w.lower() not in SMALL_WORDS):
            w = w[0].upper() + w[1:]
        out.append(w)
    return " ".join(out)


def _waiting(user, branch):
    """R32 (project lead, 2 Dec 2026): what is waiting for this person's decision — leave requests for those who
    approve leave, staff detail changes (R31) for those who change staff records. ({url: count}, [(url, text)])."""
    counts, waiting = {}, []
    if branch is None:
        return counts, waiting
    from apps.hr.models import LeaveRequest, ProfileChange

    if user.has_branch_perm("hr.approve_leaverequest", branch.id):
        n = LeaveRequest.objects.filter(branch=branch, status=LeaveRequest.Status.PENDING).count()
        if n:
            url = reverse("hr:leaves")
            counts[url] = n
            text = ngettext(
                "%(n)s leave request is waiting for approval", "%(n)s leave requests are waiting for approval", n
            )
            waiting.append((url, text % {"n": n}))
    if user.has_branch_perm("hr.change_employee", branch.id):
        from apps.hr import joining as J
        from apps.hr.models import RecordChange, Resignation, StaffDocument

        url = reverse("hr:changes")
        details = ProfileChange.objects.filter(branch=branch, status=ProfileChange.Status.PENDING).count()
        records = RecordChange.objects.filter(branch=branch, status=RecordChange.Status.PENDING).count()
        docs = StaffDocument.objects.filter(branch=branch, status=StaffDocument.Status.PENDING).count()
        resignations = Resignation.objects.filter(branch=branch, status=Resignation.Status.PENDING).count()
        if details + records + docs + resignations:
            counts[url] = details + records + docs + resignations
        if resignations:
            text = ngettext("%(n)s resignation is waiting", "%(n)s resignations are waiting", resignations)
            waiting.append((url, text % {"n": resignations}))
        if details:
            text = ngettext(
                "%(n)s staff member asked to change their details",
                "%(n)s staff members asked to change their details",
                details,
            )
            waiting.append((url, text % {"n": details}))
        if records:  # R52: education, certificates, experience
            text = ngettext(
                "%(n)s education / certificate / experience request is waiting",
                "%(n)s education / certificate / experience requests are waiting",
                records,
            )
            waiting.append((url, text % {"n": records}))
        if docs:  # R51: CNIC images to verify
            text = ngettext("%(n)s staff document to check", "%(n)s staff documents to check", docs)
            waiting.append((url, text % {"n": docs}))
        due = J.probation_due(branch.id)  # R51: confirm or extend probation
        if due:
            first = due[0]
            target = reverse("hr:employee", args=[first.pk]) + "#joining"
            text = ngettext(
                "%(n)s staff member's probation review is due — confirm or extend",
                "%(n)s staff members' probation reviews are due — confirm or extend",
                len(due),
            )
            waiting.append((target, text % {"n": len(due)}))
    return counts, waiting


def navigation(request):
    user = getattr(request, "user", None)
    if user is None or not user.is_authenticated:
        return {}
    branch = current_branch(request)
    path = request.path
    groups = _menu(user, branch)

    # The active item is the one whose address matches the current page most closely.
    urls = [url for _label, items in groups for url, _l, _i in items]
    home = reverse("home")
    matches = [u for u in urls if (path == u if u == home else path.startswith(u))]
    active = max(matches, key=len) if matches else None

    counts, waiting = _waiting(user, branch)
    nav_groups = []
    for label, items in groups:
        entries = [
            {"url": u, "label": title_case(text), "icon": ic, "active": u == active, "count": counts.get(u, 0)}
            for u, text, ic in items
        ]
        nav_groups.append(
            {
                "label": title_case(label),
                "items": entries,
                "open": any(e["active"] for e in entries),
                "count": sum(e["count"] for e in entries),
            }  # fmt: skip
        )

    switchable = list(
        accessible_branches(user)
        .select_related("head_office", "region")
        .order_by("head_office__name", "region__name", "name")[:MAX_SWITCHER_BRANCHES]
    )
    return {
        "current_branch": branch,
        "current_session": AcademicSession.objects.filter(is_current=True).first(),
        # Top-bar search opens the student list (same search as on that page).
        "can_search_students": branch is not None and user.has_branch_perm("people.view_student", branch.id),
        "switchable_branches": switchable,
        "nav_groups": nav_groups,
        "waiting": waiting if path == home else [],
        # Flat list kept for any page that still reads it.
        "nav_items": [e for g in nav_groups for e in g["items"]],
    }

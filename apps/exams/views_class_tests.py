"""R77 (lead, 15 Dec 2026): class tests in the office — the list for the Principal, Vice Principal and Coordinator,
a new test for any class, marks and the result, and the A4 result sheet as PDF or JPG."""

import datetime as dt

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.http import Http404
from django.shortcuts import redirect, render
from django.urls import reverse
from django.utils import timezone
from django.utils.translation import gettext as _

from apps.core.branch import current_branch

from . import class_tests as CT
from .models import ClassTest

VIEW = "exams.view_classtest"


def _branch(request, perm=VIEW):
    branch = current_branch(request)
    if branch is None or not request.user.has_branch_perm(perm, branch.id):
        raise PermissionDenied
    return branch


def _employee(request, branch):
    from apps.hr.models import Employee

    return Employee.objects.filter(user=request.user, branch=branch).first()


@login_required
def index(request):
    """Every class test of the branch, newest first, with filters (class, subject, teacher, dates)."""
    branch = _branch(request)
    qs = ClassTest.objects.filter(branch=branch).select_related("section__class_level", "subject", "teacher")
    sections = CT.office_choices(branch)
    f = {k: request.GET.get(k, "") for k in ("section", "subject", "teacher", "from", "to")}
    if f["section"].isdigit():
        qs = qs.filter(section_id=int(f["section"]))
    if f["subject"].isdigit():
        qs = qs.filter(subject_id=int(f["subject"]))
    if f["teacher"].isdigit():
        qs = qs.filter(teacher_id=int(f["teacher"]))
    for key, op in (("from", "date__gte"), ("to", "date__lte")):
        try:
            qs = qs.filter(**{op: dt.date.fromisoformat(f[key])})
        except ValueError:
            pass
    tests = list(qs.prefetch_related("marks")[:200])
    for t in tests:
        marks = [m for m in t.marks.all() if not m.is_absent and m.obtained is not None]
        t.appeared = len(marks)
        got = sum(float(m.obtained) for m in marks)
        t.avg = round(got * 100 / (float(t.total_marks) * len(marks))) if marks else None
    subjects = sorted({s for _sec, subs in sections for s in subs}, key=lambda s: s.name)
    teachers = sorted({t.teacher for t in ClassTest.objects.filter(branch=branch).select_related("teacher")
                       if t.teacher}, key=lambda e: e.full_name)  # fmt: skip
    return render(request, "exams/class_tests.html", {
        "tests": tests, "sections": [s for s, _subs in sections], "subjects": subjects, "teachers": teachers,
        "f": f, "can_manage": CT.can_manage_all(request.user, branch.id), "options": sections,
        "today": timezone.localdate(),
    })  # fmt: skip


@login_required
def new(request):
    """A manager makes a test for any class (POST from the list page)."""
    branch = _branch(request, CT.MANAGE)
    if request.method != "POST":
        return redirect("exams:class_tests")
    pairs = {f"{s.id}-{sub.id}": (s, sub) for s, subs in CT.office_choices(branch) for sub in subs}
    pair = pairs.get(request.POST.get("pick", ""))
    total = CT.parse_total(request.POST.get("total", ""))
    topic = request.POST.get("topic", "").strip()
    try:
        day = dt.date.fromisoformat(request.POST.get("date", ""))
    except ValueError:
        day = None
    today = timezone.localdate()
    if pair is None or total is None or not topic or day is None or day > today:
        messages.error(request, _("Not saved: choose the class and subject, write the chapter, the total marks "
                                  "(1–500) and a date up to today."))  # fmt: skip
        return redirect("exams:class_tests")
    section, subject = pair
    from apps.academics.models import SectionSubject

    link = SectionSubject.objects.filter(section=section, subject=subject).select_related("teacher_staff").first()
    teacher = link.teacher_staff if link else None
    test = CT.make_test(section, subject, day, topic, total, request.user, teacher=teacher)
    return redirect("exams:class_test", test_id=test.id)


@login_required
def detail(request, test_id):
    """Marks of one test (the teacher, its maker or a manager may change them, any time) and its result."""
    branch = _branch(request)
    test = (
        ClassTest.objects.filter(pk=test_id, branch=branch)
        .select_related("section__class_level", "section__session", "subject", "teacher", "section__branch")
        .first()
    )
    if test is None:
        raise Http404
    can_edit = CT.may_edit(test, request.user, _employee(request, branch))
    rows = CT.rows(test)
    if request.method == "POST":
        if not can_edit:
            raise PermissionDenied
        data = CT.posted(request, rows)
        errors = CT.save_marks(test, data, request.user)
        if not errors:
            messages.success(request, _("Marks saved."))
            return redirect("exams:class_test", test_id=test.id)
        messages.error(request, _("Not saved: some marks are not numbers or are above the total."))
        for r in rows:
            sid = r["student"].id
            r["value"], r["absent"], r["error"] = data[sid][0], data[sid][1], errors.get(sid)
    data = CT.result(test)
    lines = {x["student"].id: x for x in data["lines"]}
    for r in rows:
        r["line"] = lines.get(r["student"].id, {})
    return render(request, "exams/class_test.html", {
        "test": test, "rows": rows, "r": data, "can_edit": can_edit,
        "total": CT._num(test.total_marks),
        "pdf": reverse("exams:class_test_sheet", args=[test.id, "pdf"]),
        "jpg": reverse("exams:class_test_sheet", args=[test.id, "jpg"]),
    })  # fmt: skip


def sheet(request, test_id, fmt):
    """The A4 result sheet. Signed in: anyone who may see class tests (or the test's teacher). With the link's `t`
    (made for sharing, valid LINK_DAYS days): no sign-in, so the phone can hand the file to WhatsApp."""
    from apps.core.rls import unrestricted
    from apps.staffapp.views_r77 import sheet_response

    if fmt not in ("pdf", "jpg"):
        raise Http404
    token_id = CT.test_from_token(request.GET.get("t", "")) if request.GET.get("t") else None
    if token_id == test_id:
        with unrestricted():  # only this one test, its section and its students are read
            test = (
                ClassTest.objects.filter(pk=test_id)
                .select_related("section__class_level", "section__session", "section__branch", "subject", "teacher")
                .first()
            )
            if test is None:
                raise Http404
            return sheet_response(test, fmt, download=request.GET.get("download") == "1")
    if not request.user.is_authenticated:
        raise Http404
    test = (
        ClassTest.objects.filter(pk=test_id)
        .select_related("section__class_level", "section__session", "section__branch", "subject", "teacher")
        .first()
    )
    if test is None:
        raise Http404
    from apps.hr.models import Employee

    employee = Employee.objects.filter(user=request.user, branch_id=test.branch_id).first()
    if not (request.user.has_branch_perm(VIEW, test.branch_id) or CT.may_edit(test, request.user, employee)):
        raise Http404
    return sheet_response(test, fmt, download=request.GET.get("download") == "1")

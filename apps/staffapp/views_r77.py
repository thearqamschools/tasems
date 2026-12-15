"""R77 (lead, 15 Dec 2026): class tests and student notes in the staff app."""

import datetime as dt

from django.contrib import messages
from django.http import Http404, HttpResponse
from django.shortcuts import redirect, render
from django.urls import reverse
from django.utils import timezone
from django.utils.translation import gettext as _

from apps.exams import class_tests as CT
from apps.exams.models import ClassTest
from apps.people import notes as N
from apps.people.models import StudentNote

from .views import staff_only


def _date(text, default=None):
    try:
        return dt.date.fromisoformat(text)
    except (TypeError, ValueError):
        return default


@staff_only
def tests(request):
    """My class tests and a form for a new one (class · subject, chapter, total marks, date)."""
    e = request.employee
    options = CT.choices(e, request.user)
    pairs = {f"{s.id}-{sub.id}": (s, sub) for s, subs in options for sub in subs}
    today = timezone.localdate()
    form = {"pick": request.GET.get("pick", ""), "topic": "", "total": "", "date": today.isoformat()}
    errors = {}
    if request.method == "POST":
        form = {k: request.POST.get(k, "").strip() for k in ("pick", "topic", "total", "date")}
        pair = pairs.get(form["pick"])
        total = CT.parse_total(form["total"])
        day = _date(form["date"])
        if pair is None:
            errors["pick"] = _("Choose the class and subject.")
        if not form["topic"]:
            errors["topic"] = _("Write the chapter or topic.")
        if total is None:
            errors["total"] = _("Total marks: a number from 1 to 500.")
        if day is None or day > today or day < today - dt.timedelta(days=120):
            errors["date"] = _("The test date: today or a day in the last four months.")
        if not errors:
            section, subject = pair
            teacher = e if CT.teaches(e, section, subject) else None
            test = CT.make_test(section, subject, day, form["topic"], total, request.user, teacher=teacher)
            return redirect("staffapp:test_marks", test_id=test.id)
    recent = list(CT.tests_for(e, request.user).prefetch_related("marks")[:30])
    for t in recent:
        t.done_count = len(t.marks.all())
    return render(request, "staffapp/tests.html", {
        "tab": "classes", "e": e, "options": options, "form": form, "errors": errors, "recent": recent,
        "today": today, "earliest": today - dt.timedelta(days=120),
    })  # fmt: skip


def _test(request, test_id):
    e = request.employee
    test = (
        ClassTest.objects.filter(pk=test_id, branch_id=e.branch_id)
        .select_related("section__class_level", "section__session", "subject", "teacher", "section__branch")
        .first()
    )
    if test is None or not CT.may_edit(test, request.user, e):
        raise Http404
    return test


@staff_only
def test_marks(request, test_id):
    """Marks for each student (computer code order); absent that day = Absent to start with."""
    test = _test(request, test_id)
    rows = CT.rows(test)
    errors = {}
    if request.method == "POST":
        data = CT.posted(request, rows)
        errors = CT.save_marks(test, data, request.user)
        if not errors:
            if request.POST.get("then") == "result":
                return redirect("staffapp:test_result", test_id=test.id)
            messages.success(request, _("Marks saved. You can finish them later."))
            return redirect("staffapp:tests")
        for r in rows:  # show what was typed, with the mistakes
            sid = r["student"].id
            r["value"], r["absent"] = data[sid][0], data[sid][1]
            r["error"] = errors.get(sid)
    done = sum(1 for r in rows if r["absent"] or r["value"] != "")
    return render(request, "staffapp/test_marks.html", {
        "tab": "classes", "e": request.employee, "test": test, "rows": rows, "errors": errors, "done": done,
        "away": sum(1 for r in rows if r["from_attendance"]), "total": CT._num(test.total_marks),
    })  # fmt: skip


@staff_only
def test_result(request, test_id):
    test = _test(request, test_id)
    token = CT.share_token(test)
    share_text = _("%(c)s %(s)s class test result (%(d)s)") % {
        "c": test.section, "s": test.subject.name, "d": test.date.strftime("%d-%m-%Y")}  # fmt: skip
    return render(request, "staffapp/test_result.html", {
        "tab": "classes", "e": request.employee, "test": test, "r": CT.result(test),
        "jpg": reverse("exams:class_test_sheet", args=[test.id, "jpg"]) + f"?t={token}&download=1",
        "pdf": reverse("exams:class_test_sheet", args=[test.id, "pdf"]) + f"?t={token}&download=1",
        "share_text": share_text, "wa": _whatsapp_link(request, test, token, share_text),
    })  # fmt: skip


def _whatsapp_link(request, test, token, text):
    """Lead, 15 Dec 2026: Share did nothing on the older app (1.0), which has no share bridge. There the button opens
    WhatsApp with the text and a link to the result picture (the link works for 3 days without signing in)."""
    from urllib.parse import quote

    from django.conf import settings

    path = reverse("exams:class_test_sheet", args=[test.id, "jpg"]) + f"?t={token}"
    base = getattr(settings, "PUBLIC_URL", "")
    link = base + path if base else request.build_absolute_uri(path)
    return "https://wa.me/?text=" + quote(f"{text}\n{link}")


# --- Student notes ------------------------------------------------------------------------------------------------


@staff_only
def notes(request):
    """Notes I wrote, and (class teacher) the notes about my class's students."""
    e = request.employee
    rows = list(N.visible(request.user, e.branch_id, e)[:60])
    return render(request, "staffapp/notes.html", {
        "tab": "classes", "e": e, "rows": rows, "sections": N.sections_for(e),
    })  # fmt: skip


@staff_only
def note_add(request):
    """Pick the class, then the student, then write the note (type, category, level, text, tell the Principal)."""
    from apps.attendance.services import roster

    e = request.employee
    sections = N.sections_for(e)
    by_id = {s.id: s for s in sections}
    picked = request.POST.get("section") or request.GET.get("section") or ""
    section = by_id.get(int(picked)) if picked.isdigit() else None
    students = sorted((en.student for en in roster(section)), key=CT.code_key) if section else []
    sid = request.GET.get("student") or request.POST.get("student") or ""
    student = next((s for s in students if str(s.id) == sid), None)
    form = {"kind": StudentNote.Kind.COMPLAINT, "category": "", "level": StudentNote.Level.NORMAL, "text": "",
            "tell": ""}  # fmt: skip
    errors = {}
    if request.method == "POST" and student is not None:
        form = {k: request.POST.get(k, "").strip() for k in ("kind", "category", "level", "text", "tell")}
        if form["kind"] not in StudentNote.Kind.values:
            errors["kind"] = _("Choose Complaint or Good work.")
        if form["kind"] == StudentNote.Kind.COMPLAINT and form["category"] not in StudentNote.Category.values:
            errors["category"] = _("Choose a category.")
        if form["level"] not in StudentNote.Level.values:
            form["level"] = StudentNote.Level.NORMAL
        if not form["text"]:
            errors["text"] = _("Write the note.")
        if not errors:
            N.add(student, section, form["kind"], form["category"], form["level"], form["text"], request.user,
                  employee=e, tell_principal=form["tell"] == "1")  # fmt: skip
            messages.success(request, _("Note saved for %(n)s.") % {"n": student.full_name})
            return redirect(f"{reverse('staffapp:note_add')}?section={section.id}")
    recent = N.recent_complaints(student) if student else []
    return render(request, "staffapp/note_add.html", {
        "tab": "classes", "e": e, "sections": sections, "section": section, "students": students,
        "student": student, "form": form, "errors": errors, "recent": recent,
        "recent_cats": sorted({n.get_category_display() for n in recent}),
        "categories": [c for c in StudentNote.Category.choices if c[0] != StudentNote.Category.GOOD],
        "levels": StudentNote.Level.choices, "kinds": StudentNote.Kind.choices,
    })  # fmt: skip


def sheet_response(test, fmt, download=False):
    if fmt == "jpg":
        body, mime = CT.sheet_jpg(test), "image/jpeg"
    else:
        body, mime = CT.sheet_pdf(test), "application/pdf"
    response = HttpResponse(body, content_type=mime)
    how = "attachment" if download else "inline"
    response["Content-Disposition"] = f'{how}; filename="{CT.file_name(test, fmt)}"'
    response["Cache-Control"] = "private, no-store"
    return response

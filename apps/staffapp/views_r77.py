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

from . import services as S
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
        "today": today, "earliest": today - dt.timedelta(days=120), "yesterday": today - dt.timedelta(days=1),
        "quick_totals": (10, 20, 25, 50),
        "pick_options": [(sec, [(sub, f"{sec.id}-{sub.id}") for sub in subs]) for sec, subs in options],
        "class_of": S.class_sections(e),
        "picked_section": [int(form["pick"].split("-")[0])] if form["pick"].split("-")[0].isdigit() else [],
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
        "jpg": reverse("staffapp:test_sheet", args=[test.id, "jpg"]) + "?download=1",
        "pdf": reverse("staffapp:test_sheet", args=[test.id, "pdf"]) + "?download=1",
        "share_text": share_text, "wa": _whatsapp_link(request, test, token, share_text),
    })  # fmt: skip


def _whatsapp_link(request, test, token, text):
    """Lead, 15 Dec 2026: Share did nothing on the older app (1.0), which has no share bridge. There the button opens
    WhatsApp with the text and a link to the result picture (the link works for 3 days without signing in)."""
    from urllib.parse import quote

    from django.conf import settings

    path = reverse("exams:class_test_sheet", args=[test.id, "jpg"]) + f"?t={token}"  # for people without the app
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
        "flags": N.flags_for(students) if students and not student else {},
        "categories": [c for c in StudentNote.Category.choices if c[0] != StudentNote.Category.GOOD],
        "levels": StudentNote.Level.choices, "kinds": StudentNote.Kind.choices,
    })  # fmt: skip


@staff_only
def test_sheet(request, test_id, fmt):
    """The result sheet for the app's own Share / PDF buttons. Lead, 15 Dec 2026: WhatsApp showed the file but sent
    nothing — the app fetched the sheet from /exams/…, which an app sign-in may not open (it was sent the Today page
    instead of the picture). Served here, inside the app's own address, it is the real JPG / PDF."""
    if fmt not in ("pdf", "jpg"):
        raise Http404
    return sheet_response(_test(request, test_id), fmt, download=request.GET.get("download") == "1")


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


# --- R79-7: share the day's attendance ------------------------------------------------------------------------------


def _my_class(request, section_id):
    from apps.academics.models import Section

    e = request.employee
    section = (
        Section.objects.filter(pk=section_id, branch_id=e.branch_id)
        .select_related("class_level", "session", "branch")
        .first()
    )
    if section is None or section not in S.class_sections(e):
        raise Http404
    return section


def _att_whatsapp_link(request, section, date, teacher, text):
    from urllib.parse import quote

    from django.conf import settings

    from apps.attendance import day_sheet as DS

    path = reverse("staffapp:register_sheet", args=[section.id, "jpg"]) + f"?t={DS.share_token(section, date, teacher)}"
    base = getattr(settings, "PUBLIC_URL", "")
    link = base + path if base else request.build_absolute_uri(path)
    return "https://wa.me/?text=" + quote(f"{text}\n{link}")


def _absent_text(section, date, data, teacher):
    """R90-3 (lead, 22 Dec 2026): "Share absent & leave" — a short WhatsApp message with the class's totals and only
    the students who are absent or on leave (computer code and name)."""

    def names(status):
        rows = [line["student"] for line in data["lines"] if line["status"] == status]
        if not rows:
            return [_("None")]
        return [f"{i}. {s.admission_no or '—'} – {s.full_name}" for i, s in enumerate(rows, 1)]

    head = [
        f"*{section.class_level} · {section.name} — " + _("Attendance") + "*",
        date.strftime("%a, %d %b %Y"),
        "",
        _("Total students: %(n)s") % {"n": data["total"]},
        _("Present: %(n)s") % {"n": data["came"]},
        _("Absent: %(n)s") % {"n": data["absent"]},
        _("Leave: %(n)s") % {"n": data["leave"]},
    ]
    if data["late"]:
        head.append(_("Late (counted present): %(n)s") % {"n": data["late"]})
    body = ["", "*" + _("Absent") + f" ({data['absent']})*", *names("absent")]
    body += ["", "*" + _("Leave") + f" ({data['leave']})*", *names("leave")]
    foot = [""] + ([_("Class teacher: %(n)s") % {"n": teacher.full_name}] if teacher else []) + ["The Arqam Schools"]
    return "\n".join(head + body + foot)


def _absent_text_en(*args):
    """The message is always in English, like the attendance picture."""
    from django.utils import translation

    with translation.override("en"):
        return _absent_text(*args)


@staff_only
def register_done(request, section_id):
    """After the register is saved: the day's counts, Share absent & leave (a message) and Share attendance (the
    picture) (lead, 15 and 22 Dec 2026)."""
    from urllib.parse import quote

    from apps.attendance import day_sheet as DS

    section = _my_class(request, section_id)
    today = timezone.localdate()
    data = DS.day(section, today)
    if not data["total"]:
        return redirect("staffapp:register", section_id=section.id)
    text = _("%(c)s attendance (%(d)s)") % {"c": section, "d": today.strftime("%d-%m-%Y")}
    return render(request, "staffapp/register_done.html", {
        "tab": "today", "e": request.employee, "section": section, "today": today, "d": data,
        "away": [line for line in data["lines"] if line["status"] in ("absent", "leave")],
        "jpg": reverse("staffapp:register_sheet", args=[section.id, "jpg"]) + "?download=1",
        "share_text": text, "share_name": "attendance",  # R90-3: no PDF button here
        "absent_wa": "https://wa.me/?text=" + quote(_absent_text_en(section, today, data, request.employee)),
        "wa": _att_whatsapp_link(request, section, today, request.employee, text),
    })  # fmt: skip


def register_sheet(request, section_id, fmt):
    """The day's attendance sheet (JPG / PDF): for the class teacher signed in to the app (today), or with a shared
    link's `t` (valid 3 days, that class and day only) for people without the app."""
    from apps.academics.models import Section
    from apps.attendance import day_sheet as DS
    from apps.core.rls import unrestricted
    from apps.hr.models import Employee

    if fmt not in ("pdf", "jpg"):
        raise Http404
    download = request.GET.get("download") == "1"
    token = DS.from_token(request.GET.get("t", "")) if request.GET.get("t") else None
    if token and token[0] == section_id:
        _sid, date, emp_id = token
        with unrestricted():  # only this class's register on that day is read
            section = Section.objects.filter(pk=section_id).select_related("class_level", "session", "branch").first()
            if section is None:
                raise Http404
            teacher = Employee.objects.filter(pk=emp_id).first() if emp_id else None
            return _att_response(section, date, teacher, fmt, download)
    return _register_sheet_signed_in(request, section_id, fmt, download)


@staff_only
def _register_sheet_signed_in(request, section_id, fmt, download):
    section = _my_class(request, section_id)
    return _att_response(section, timezone.localdate(), request.employee, fmt, download)


def _att_response(section, date, teacher, fmt, download):
    from apps.attendance import day_sheet as DS

    if fmt == "jpg":
        body, mime = DS.sheet_jpg(section, date, teacher), "image/jpeg"
    else:
        body, mime = DS.sheet_pdf(section, date, teacher), "application/pdf"
    response = HttpResponse(body, content_type=mime)
    how = "attachment" if download else "inline"
    response["Content-Disposition"] = f'{how}; filename="{DS.file_name(section, date, fmt)}"'
    response["Cache-Control"] = "private, no-store"
    return response

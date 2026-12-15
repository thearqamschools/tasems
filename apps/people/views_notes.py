"""R77 (lead, 15 Dec 2026): Students → Student notes — complaints and good work written by teachers in the staff app,
for the Director, Principal, Vice Principal, Coordinator and Admin. Opening the page marks the shown notes as seen;
the action taken is written on each note."""

import datetime as dt

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.http import Http404
from django.shortcuts import redirect, render
from django.utils import timezone
from django.utils.translation import gettext as _
from django.views.decorators.http import require_POST

from apps.core.branch import current_branch

from . import notes as N
from .models import StudentNote


def _branch(request, perm=N.VIEW):
    branch = current_branch(request)
    if branch is None or not request.user.has_branch_perm(perm, branch.id):
        raise PermissionDenied
    return branch


@login_required
def index(request):
    branch = _branch(request)
    qs = StudentNote.objects.filter(branch=branch).select_related(
        "student", "section__class_level", "teacher", "action_by"
    )
    today = timezone.localdate()
    f = {k: request.GET.get(k, "") for k in ("section", "kind", "category", "teacher", "status", "from", "to")}
    if f["section"].isdigit():
        qs = qs.filter(section_id=int(f["section"]))
    if f["kind"] in StudentNote.Kind.values:
        qs = qs.filter(kind=f["kind"])
    if f["category"] in StudentNote.Category.values:
        qs = qs.filter(category=f["category"])
    if f["teacher"].isdigit():
        qs = qs.filter(teacher_id=int(f["teacher"]))
    if f["status"] == "new":
        qs = qs.filter(seen_at__isnull=True)
    elif f["status"] == "open":
        qs = qs.filter(kind=StudentNote.Kind.COMPLAINT, action="")
    elif f["status"] == "action":
        qs = qs.exclude(action="")
    for key, op in (("from", "date__gte"), ("to", "date__lte")):
        try:
            qs = qs.filter(**{op: dt.date.fromisoformat(f[key])})
        except ValueError:
            pass
    rows = sorted(qs.order_by("-date", "-id")[:200], key=lambda n: n.seen_at is not None)  # new ones on top
    stats = N.stats(branch.id, today)
    labels = dict(StudentNote.Category.choices)
    for row in stats["by_category"]:
        row["label"] = labels.get(row["category"], row["category"])
    can_act = request.user.has_branch_perm(N.ACT, branch.id)
    response = render(request, "people/student_notes.html", {
        "rows": rows, "f": f, "stats": stats, "attention": N.attention(branch.id, today), "can_act": can_act,
        "sections": sorted({n.section for n in StudentNote.objects.filter(branch=branch).select_related(
            "section__class_level") if n.section}, key=lambda s: (s.class_level.sort_order, s.name)),
        "teachers": sorted({n.teacher for n in StudentNote.objects.filter(branch=branch).select_related("teacher")
                            if n.teacher}, key=lambda e: e.full_name),
        "kinds": StudentNote.Kind.choices, "categories": StudentNote.Category.choices,
    })  # fmt: skip
    if can_act:  # shown to someone who acts on them = seen (after the page is drawn, so "New" still shows once)
        N.mark_seen(StudentNote.objects.filter(pk__in=[n.pk for n in rows]), request.user)
    return response


@login_required
@require_POST
def action(request, note_id):
    branch = _branch(request, N.ACT)
    note = StudentNote.objects.filter(pk=note_id, branch=branch).first()
    if note is None:
        raise Http404
    N.write_action(note, request.POST.get("action", ""), request.user)
    messages.success(request, _("Action saved for %(n)s.") % {"n": note.student.full_name})
    from django.utils.http import url_has_allowed_host_and_scheme

    nxt = request.POST.get("next", "")
    ok = url_has_allowed_host_and_scheme(nxt, allowed_hosts={request.get_host()}, require_https=request.is_secure())
    return redirect(nxt if nxt and ok else "people:student_notes")

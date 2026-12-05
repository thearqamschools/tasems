"""Timetable, subject teachers and bell times (M7)."""

import json

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.db.models import Count, Q
from django.forms import modelformset_factory
from django.http import Http404
from django.shortcuts import redirect, render
from django.urls import reverse
from django.utils.translation import gettext as _

from apps.core.branch import current_branch
from apps.core.templatetags.tasems_tags import person_name
from apps.organisation.models import AcademicSession

from . import timetable as T
from .forms import PeriodForm
from .models import Period, Section, Subject, TimetableEntry

VIEW_PERM, EDIT_PERM = "academics.view_section", "academics.change_section"


def _branch(request, perm=VIEW_PERM):
    branch = current_branch(request)
    if branch is None or not request.user.has_branch_perm(perm, branch.id):
        raise PermissionDenied
    return branch


def _session():
    return AcademicSession.objects.filter(is_current=True).first()


def _section(branch, section_id):
    section = Section.objects.filter(pk=section_id, branch=branch).select_related("class_level", "session").first()
    if section is None:
        raise Http404
    return section


@login_required
def index(request):
    branch = _branch(request)
    session = _session()
    sections = (
        Section.objects.filter(branch=branch, session=session, is_active=True)
        .select_related("class_level", "class_teacher", "class_teacher_staff")
        .annotate(
            cells=Count("timetable", distinct=True),
            subjects=Count(
                "subject_teachers",
                filter=Q(subject_teachers__teacher__isnull=False) | Q(subject_teachers__teacher_staff__isnull=False),
                distinct=True,
            ),
        )
        .order_by("class_level__sort_order", "name")
        if session
        else []
    )
    teachers = T.teachers_of(branch).filter(subject_sections__section__session=session).distinct() if session else []
    return render(
        request,
        "academics/index.html",
        {
            "branch": branch,
            "session": session,
            "sections": sections,
            "teachers": teachers,
            "periods": Period.objects.filter(branch=branch).exists(),
            "clashes": T.clashes(branch, session) if session else [],
            "can_edit": request.user.has_branch_perm(EDIT_PERM, branch.id),
        },
    )


@login_required
def periods(request):
    """Bell times (R18-3): several sets, each for some classes in a campus, with its own periods and breaks."""
    from .forms import BellSetForm
    from .models import BellSet

    branch = _branch(request, EDIT_PERM)
    sets = list(BellSet.objects.filter(branch=branch).select_related("from_level", "to_level", "campus"))
    chosen = request.GET.get("set", "")
    bell = None
    if chosen.isdigit():
        bell = next((b for b in sets if b.id == int(chosen)), None)
        if bell is None:
            raise Http404
    elif chosen != "new" and sets:
        bell = sets[0]
    PeriodFormSet = modelformset_factory(Period, form=PeriodForm, extra=3, can_delete=True)
    if request.method == "POST" and request.POST.get("action") == "load_school":
        from . import bell_presets

        loaded, kept = bell_presets.load(branch)
        if loaded:
            messages.success(request, _("School bell times loaded: %(n)s.") % {"n": ", ".join(loaded)})
        if kept:
            messages.success(
                request,
                _("Times updated; the subjects and teachers on timetables are kept: %(n)s.") % {"n": ", ".join(kept)},
            )
        return redirect("academics:periods")
    if request.method == "POST" and request.POST.get("action") == "delete" and bell is not None:
        if TimetableEntry.objects.filter(period__bell_set=bell).exists():
            messages.error(request, _("Timetables use this set; change them first."))
        else:
            bell.periods.all().delete()
            bell.delete()
            messages.success(request, _("Bell-time set removed."))
        return redirect("academics:periods")
    form = BellSetForm(request.POST or None, instance=bell, branch=branch, prefix="set")
    formset = PeriodFormSet(
        request.POST or None,
        queryset=Period.objects.filter(bell_set=bell).order_by("-days", "number") if bell else Period.objects.none(),
    )
    if request.method == "POST" and form.is_valid() and formset.is_valid():
        bell = form.save(commit=False)
        bell.branch = branch
        bell.save()
        for f in formset.forms:
            f.instance.branch, f.instance.bell_set = branch, bell
        formset.save()
        clash = [
            b.name for b in BellSet.objects.filter(branch=branch).exclude(pk=bell.pk)
            if b.campus_id == bell.campus_id and _ranges_meet(b, bell)
        ]  # fmt: skip
        if clash:
            messages.warning(
                request,
                _("“%(a)s” covers some of the same classes in the same campus as: %(b)s. The narrower set is used.")
                % {"a": bell.name, "b": ", ".join(clash)},
            )
        messages.success(request, _("Bell times “%(n)s” saved.") % {"n": bell.name})
        return redirect(f"{reverse('academics:periods')}?set={bell.id}")
    return render(
        request,
        "academics/periods.html",
        {"form": form, "formset": formset, "branch": branch, "sets": sets, "bell": bell, "new": chosen == "new"},
    )


def _ranges_meet(a, b):
    def bounds(x):
        return (x.from_level.sort_order if x.from_level_id else 0, x.to_level.sort_order if x.to_level_id else 999)

    (a1, a2), (b1, b2) = bounds(a), bounds(b)
    return a1 <= b2 and b1 <= a2


@login_required
def section_subjects(request, section_id):
    branch = _branch(request)
    section = _section(branch, section_id)
    can_edit = request.user.has_branch_perm(EDIT_PERM, branch.id)
    rows = T.subjects_of(section)
    teachers = list(T.teachers_of(branch))
    if request.method == "POST":
        if not can_edit:
            raise PermissionDenied
        by_id = {t.id: t for t in teachers}

        def pick(value):
            if not value:
                return None
            if not value.isdigit() or int(value) not in by_id:
                raise PermissionDenied  # only this branch's teachers can be chosen
            return by_id[int(value)]

        # R17-9: the class teacher is chosen on this page too
        if "class_teacher" in request.POST:
            from .teachers import set_class_teacher

            set_class_teacher(section, pick(request.POST.get("class_teacher", "")))
            section.save(update_fields=["class_teacher", "class_teacher_staff", "updated_at"])
        chosen = {}
        for subject, _teacher in rows:
            chosen[subject] = pick(request.POST.get(f"s_{subject.id}", ""))
        extra = request.POST.get("add_subject")
        if extra:
            subject = Subject.objects.filter(pk=extra, is_active=True).first()
            if subject and subject not in chosen:
                chosen[subject] = pick(request.POST.get("add_teacher", ""))
        T.save_subject_teachers(section, chosen, request.user)
        messages.success(request, _("Class teacher and subject teachers saved for %(s)s.") % {"s": section})
        return redirect("academics:section_subjects", section_id=section.id)
    taken = {s.id for s, _t in rows}
    return render(
        request,
        "academics/section_subjects.html",
        {
            "section": section,
            "rows": rows,
            "teachers": teachers,
            "can_edit": can_edit,
            "other_subjects": Subject.objects.filter(is_active=True).exclude(pk__in=taken),
        },
    )


@login_required
def section_timetable(request, section_id):
    """R41: the class timetable like the school's paper form — lectures down the side, the days across with each
    day's own bell times — where every lecture gets a subject and a teacher (the section's subject teacher unless
    another one is chosen). A teacher cannot be in two places at once."""
    branch = _branch(request)
    section = _section(branch, section_id)
    can_edit = request.user.has_branch_perm(EDIT_PERM, branch.id)
    subject_rows = T.subjects_of(section)
    subjects = [s for s, _t in subject_rows]
    editing = can_edit and (request.GET.get("edit") == "1" or request.method == "POST")
    staff = list(T.teachers_of(branch)) if editing else []
    errors = []
    posted = {}
    if request.method == "POST":
        if not can_edit:
            raise PermissionDenied
        by_id = {s.id: s for s in subjects}
        staff_by_id = {t.id: t for t in staff}
        cells = {}
        for day, _label in T.days_of(section):
            for p in T.periods_for(section, day):
                if p.is_break:
                    continue
                value = request.POST.get(f"c_{day}_{p.id}", "")
                who = request.POST.get(f"t_{day}_{p.id}", "")
                subject = by_id.get(int(value)) if value.isdigit() else None
                teacher = staff_by_id.get(int(who)) if who.isdigit() else None
                if who and who.isdigit() and teacher is None:
                    raise PermissionDenied  # only this branch's teachers
                cells[(day, p.id)] = (subject, teacher) if subject else None
                posted[(day, p.id)] = (value, who)
        try:
            T.save_grid(section, cells, request.user)
        except ValueError as exc:
            errors = exc.args[0]
        else:
            messages.success(request, _("Timetable saved for %(s)s.") % {"s": section})
            return redirect("academics:section_timetable", section_id=section.id)
    grid = T.grid(section)
    if posted:  # show what was typed after a refused save
        for row in grid["rows"]:
            for c in row["cells"]:
                if c.get("period") is not None and (c["day"], c["period"].id) in posted:
                    c["posted"] = posted[(c["day"], c["period"].id)]
    default_teachers = {s.id: person_name(t) for s, t in subject_rows if t}
    return render(
        request,
        "academics/section_timetable.html",
        {
            "section": section,
            "grid": grid,
            "bell": T.bell_set_for(section),
            "subjects": subjects,
            "staff": staff,
            "default_teachers_json": json.dumps(default_teachers),
            "editing": editing,
            "errors": errors,
            "can_edit": can_edit,
            "missing_teachers": [s for s, t in subject_rows if t is None],
        },
    )


def _teacher_page(request, branch, teacher, mine=False):
    session = _session()
    return render(
        request,
        "academics/teacher_timetable.html",
        {"teacher": teacher, "grid": T.teacher_grid(branch, session, teacher) if session else None, "mine": mine},
    )


@login_required
def teacher_timetable(request, user_id):
    """One teacher's week; `user_id` is the teacher's staff record (R17-8)."""
    branch = _branch(request)
    teacher = T.teachers_of(branch).filter(pk=user_id).first()
    if teacher is None:
        raise Http404
    return _teacher_page(request, branch, teacher)


@login_required
def my_timetable(request):
    branch = _branch(request)
    staff = getattr(request.user, "employee", None)
    return _teacher_page(request, branch, staff if staff is not None else request.user, mine=True)


# --- Holiday calendar (M7) -------------------------------------------------------------------

HOLIDAY_ADD, HOLIDAY_CHANGE = "hr.add_holiday", "hr.change_holiday"


def _network_holidays_allowed(user):
    from apps.accounts.models import RoleAssignment, Scope

    return (
        user.is_superuser
        or RoleAssignment.objects.filter(
            user=user, is_active=True, scope=Scope.NETWORK, role__permissions__codename="add_holiday"
        ).exists()
    )


@login_required
def holidays(request):
    import datetime as dt

    from django.db.models import Q

    from apps.core.models import AuditEvent
    from apps.hr.models import Holiday

    from .forms import HolidayForm

    branch = _branch(request)
    session = _session()
    can_add = request.user.has_branch_perm(HOLIDAY_ADD, branch.id)
    network = _network_holidays_allowed(request.user)
    form = HolidayForm(request.POST or None, network=network)
    if request.method == "POST" and "remove" in request.POST:
        holiday = (
            Holiday.objects.filter(pk=request.POST["remove"]).filter(Q(branch=branch) | Q(branch__isnull=True)).first()
        )
        if holiday is None or not (
            request.user.has_branch_perm(HOLIDAY_CHANGE, branch.id) if holiday.branch_id else network
        ):
            raise PermissionDenied
        holiday.delete()
        messages.success(
            request, _("Holiday removed: %(d)s %(n)s.") % {"d": f"{holiday.date:%d %b %Y}", "n": holiday.name}
        )
        return redirect("academics:holidays")
    if request.method == "POST":
        if not can_add:
            raise PermissionDenied
        if form.is_valid():
            d = form.cleaned_data
            target = None if d.get("everywhere") else branch
            day, added, skipped = d["starts_on"], 0, 0
            while day <= d["ends_on"]:
                _h, created = Holiday.objects.get_or_create(
                    branch=target,
                    date=day,
                    defaults={"name": d["name"], "students_off": d["students_off"], "staff_off": d["staff_off"]},
                )
                added, skipped = added + created, skipped + (not created)
                day += dt.timedelta(days=1)
            AuditEvent.objects.create(
                actor=request.user,
                action=AuditEvent.Action.CREATE,
                model_label="hr.Holiday",
                object_id=f"{d['starts_on']}..{d['ends_on']}",
                object_repr=d["name"][:255],
                branch_id=target.id if target else None,
                changes={"days": added, "students_off": d["students_off"], "staff_off": d["staff_off"]},
            )
            messages.success(
                request,
                _("%(n)s holiday days added; %(s)s days already had a holiday.") % {"n": added, "s": skipped},
            )
            return redirect("academics:holidays")
    start = session.starts_on if session else dt.date.today().replace(month=1, day=1)
    end = session.ends_on if session else start.replace(year=start.year + 1)
    rows = list(
        Holiday.objects.filter(Q(branch=branch) | Q(branch__isnull=True), date__gte=start, date__lte=end).order_by(
            "date", "branch_id"
        )
    )
    for h in rows:
        h.can_remove = request.user.has_branch_perm(HOLIDAY_CHANGE, branch.id) if h.branch_id else network
    return render(
        request,
        "academics/holidays.html",
        {
            "branch": branch,
            "session": session,
            "rows": rows,
            "form": form,
            "can_add": can_add,
            "today": dt.date.today(),
        },
    )

"""Timetable, subject teachers and bell times (M7)."""

import datetime as dt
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

from . import printing as P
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
    """R60: the timetable home in three steps — bell times, subject teachers, timetables — with a Classes, Teachers
    and Clashes tab."""

    from .models import TimetableSetting

    branch = _branch(request)
    session = _session()
    can_edit = request.user.has_branch_perm(EDIT_PERM, branch.id)
    setting = TimetableSetting.objects.filter(branch=branch).first()
    if request.method == "POST" and request.POST.get("action") == "limit":
        if not can_edit:
            raise PermissionDenied
        value = request.POST.get("max_periods_week", "").strip()
        setting = setting or TimetableSetting(branch=branch)
        setting.max_periods_week = int(value) if value.isdigit() and 0 < int(value) < 100 else None
        setting.save()
        messages.success(request, _("Saved."))
        return redirect(f"{reverse('academics:index')}?tab=teachers")
    tab = request.GET.get("tab", "classes")
    if tab not in ("classes", "teachers", "clashes", "print"):
        tab = "classes"
    rows, steps = T.overview(branch, session) if session else ([], {})
    clashes = T.clashes(branch, session) if session else []
    context = {
        "branch": branch,
        "session": session,
        "rows": rows,
        "steps": steps,
        "sets": Period.objects.filter(branch=branch, bell_set__isnull=False).values("bell_set").distinct().count(),
        "clashes": clashes,
        "tab": tab,
        "can_edit": can_edit,
        "limit": setting.max_periods_week if setting else None,
        "can_substitute": request.user.has_branch_perm("academics.assign_substitute", branch.id),  # R74
    }
    if session:  # R71: the Print / download panel
        open_sections = list(
            Section.objects.filter(branch=branch, session=session, is_active=True)
            .select_related("class_level")
            .order_by("class_level__sort_order", "name")
        )
        levels = []
        for s in open_sections:
            if not levels or levels[-1].id != s.class_level_id:
                levels.append(s.class_level)
        counts = {}
        for s in open_sections:
            counts[s.class_level_id] = counts.get(s.class_level_id, 0) + 1
        for level in levels:
            level.print_count = counts.get(level.id, 0)
        context["print_sections"], context["print_levels"] = open_sections, levels
        if tab == "print":  # R73: only teachers with lectures can be picked
            teaching = [r["teacher"] for r in T.teacher_loads(branch, session) if r["count"]]
            context["print_teachers"] = sorted(
                (t for t in teaching if t._meta.model_name == "employee"), key=person_name
            )
            context["print_teaching"] = len(teaching)
    if tab == "clashes" and session:  # R83: one card per clash, fixed right here
        from . import clash_fix as CF

        view = request.GET.get("view", "all")
        view = view if view in ("all", "teacher", "day") else "all"
        card_list, _n = CF.cards(branch, session)
        context.update({
            "clash_groups": CF.grouped(card_list, view), "clash_cards": len(card_list), "clash_view": view,
            "fixed_today": CF.fixed_today(branch), "last_fix": CF.last_fix(request, branch),
            "days_short": [(d, CF.SHORT_DAYS[d]) for d in range(6 if any(5 in c["days"] for c in card_list) else 5)],
        })  # fmt: skip
    if tab == "teachers" and session:
        loads = T.teacher_loads(branch, session)
        limit = context["limit"]
        clash_keys = defaultdict_count(clashes)
        for r in loads:
            r["over"] = bool(limit and r["count"] > limit)
            r["pct"] = min(100, round(100 * r["count"] / limit)) if limit else None
            r["clashes"] = clash_keys.get(T.teacher_key(r["teacher"]), 0)
        today = dt.date.today().weekday()
        try:
            day = int(request.GET.get("day", today if today < 5 else 0))
        except ValueError:
            day = 0
        day = day if 0 <= day <= 4 else 0  # R62: no Saturday
        slots = T.lecture_slots(branch, day)
        chosen = request.GET.get("slot", "")
        slot = next((s for s in slots if f"{s[0]:%H%M}-{s[1]:%H%M}" == chosen), slots[0] if slots else None)
        free, busy = T.who_is_free(branch, session, day, slot[0], slot[1]) if slot else ([], [])
        from .models import WEEKDAYS

        # R76-1: Busy grouped by class (Play Group … Ten), each class's sections in order, so 60+ names read easily
        groups = {}
        for t, s, sub in busy:
            groups.setdefault(s.class_level, []).append((t, s, sub))
        busy_groups = [
            (level, sorted(rows, key=lambda r: (str(r[1]), T.teacher_name(r[0]))))
            for level, rows in sorted(groups.items(), key=lambda kv: kv[0].sort_order)
        ]
        context.update({
            "loads": loads, "days": WEEKDAYS[:5], "day": day, "slots": slots, "slot": slot,
            "slot_key": f"{slot[0]:%H%M}-{slot[1]:%H%M}" if slot else "", "free": free, "busy": busy,
            "busy_groups": busy_groups, "free_today": day == today,
        })  # fmt: skip
    return render(request, "academics/index.html", context)


@login_required
def clash_fix(request):
    """R83 (lead, 18 Dec 2026): fix a clash from the Clashes tab — give one lecture to a free teacher, make a
    combined lecture, or undo the last fix."""
    from . import clash_fix as CF

    if request.method != "POST":
        return redirect(f"{reverse('academics:index')}?tab=clashes")
    branch = _branch(request)
    session = _session()
    if not request.user.has_branch_perm(EDIT_PERM, branch.id) or session is None:
        raise PermissionDenied
    action = request.POST.get("action")
    try:
        if action == "give":
            lectures = request.POST.getlist("lecture")
            try:
                pick = int(request.POST.get("give", ""))
                ids = lectures[pick]
            except (ValueError, IndexError):
                raise ValueError(_("Choose which lecture goes to another teacher.")) from None
            days = {int(d) for d in request.POST.getlist("day") if d.isdigit()}
            text = CF.give(request, branch, session, ids, request.POST.get(f"teacher_{pick}"), days)
            messages.success(request, _("Fixed — %(t)s.") % {"t": text})
        elif action == "combine":
            text = CF.combine(request, branch, session, request.POST.getlist("lecture"))
            messages.success(request, _("Fixed — %(t)s.") % {"t": text})
        elif action == "undo":
            text = CF.undo(request, branch)
            messages.success(request, _("Undone: %(t)s") % {"t": text})
    except ValueError as e:
        messages.error(request, str(e))
    view = request.POST.get("view", "")
    suffix = f"&view={view}" if view in ("teacher", "day") else ""
    return redirect(f"{reverse('academics:index')}?tab=clashes{suffix}")


def defaultdict_count(clashes):
    out = {}
    for t, _day, _period, _entries in clashes:
        key = T.teacher_key(t)
        out[key] = out.get(key, 0) + 1
    return out


DAY_PARAM = {"every": "", "mon_thu": "mon_thu", "fri": "fri"}  # R62: no Saturday tab


@login_required
def periods(request):
    """Bell times (R18-3; R60): several sets, each for some classes in a campus. A set is shown one day at a time —
    Every day, Monday–Thursday, Friday, Saturday — numbered by start time, with checks; Excel to download and upload."""

    from django.http import HttpResponse

    from . import bells as B
    from .forms import BellSetForm
    from .models import BellSet

    branch = _branch(request, EDIT_PERM)
    url = reverse("academics:periods")
    if request.GET.get("excel") == "1":
        response = HttpResponse(
            B.export(branch), content_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
        )
        response["Content-Disposition"] = 'attachment; filename="TASEMS-bell-times.xlsx"'
        return response
    action = request.POST.get("action", "") if request.method == "POST" else ""
    # --- Excel upload: read, show what would change, save only on “Save changes” ---
    if action == "upload":
        upload = request.FILES.get("file")
        if upload is None or upload.size > 5 * 1024 * 1024:
            messages.error(request, _("Choose the filled Excel file (at most 5 MB)."))
            return redirect(url)
        request.session["bell_upload"] = B.parse(branch, upload.read())
        return redirect(f"{url}?preview=1")
    if action in ("apply", "cancel"):
        plan = request.session.pop("bell_upload", None)
        if action == "apply" and plan and not plan["errors"]:
            saved = B.apply(branch, plan["sets"])
            messages.success(request, _("Bell times saved from Excel: %(n)s.") % {"n": ", ".join(saved)})
        return redirect(url)
    if request.GET.get("preview") == "1":
        plan = request.session.get("bell_upload")
        if not plan:
            return redirect(url)
        return render(request, "academics/periods_preview.html", {"plan": plan, "branch": branch})

    sets = B.ordered(BellSet.objects.filter(branch=branch).select_related("from_level", "to_level", "campus"))
    chosen = request.GET.get("set", "")
    bell = None
    if chosen.isdigit():
        bell = next((b for b in sets if b.id == int(chosen)), None)
        if bell is None:
            raise Http404
    elif chosen != "new" and sets:
        bell = sets[0]
    day_param = request.GET.get("day", "mon_thu")
    if day_param not in DAY_PARAM:
        day_param = "mon_thu"
    day = DAY_PARAM[day_param]
    here = f"{url}?set={bell.id}&day={day_param}" if bell else url

    if action == "delete" and bell is not None:
        if TimetableEntry.objects.filter(period__bell_set=bell).exists():
            messages.error(request, _("Timetables use this set; change them first."))
        else:
            bell.periods.all().delete()
            bell.delete()
            messages.success(request, _("Bell-time set removed."))
        return redirect(url)
    if action == "merge" and bell is not None:
        if B.merge_to_every_day(bell, request.POST.get("period", "")):
            messages.success(request, _("Moved to Every day; it is written once now."))
        return redirect(here)
    if action == "copy" and bell is not None:
        target = DAY_PARAM.get(request.POST.get("to", ""), None)
        n = B.copy_day(bell, day, target) if target is not None else None
        if n is None:
            messages.error(request, _("That day already has its own bell times; nothing was copied."))
        else:
            messages.success(request, _("%(n)s rows copied to %(d)s.") % {"n": n, "d": B.day_label(target)})
            day_param = next(k for k, v in DAY_PARAM.items() if v == target)
            here = f"{url}?set={bell.id}&day={day_param}"
        return redirect(here)

    form = BellSetForm(request.POST if action == "details" else None, instance=bell, branch=branch, prefix="set")
    if action == "details" and form.is_valid():
        bell = form.save(commit=False)
        bell.branch = branch
        bell.save()
        clash = [
            b.name for b in BellSet.objects.filter(branch=branch).exclude(pk=bell.pk)
            if b.campus_id == bell.campus_id and b.gender_group == bell.gender_group and _ranges_meet(b, bell)
        ]  # fmt: skip
        if clash:
            messages.warning(
                request,
                _("“%(a)s” covers some of the same classes in the same campus as: %(b)s. The narrower set is used.")
                % {"a": bell.name, "b": ", ".join(clash)},
            )
        messages.success(request, _("Bell times “%(n)s” saved.") % {"n": bell.name})
        return redirect(f"{url}?set={bell.id}&day={day_param}")

    all_periods = list(Period.objects.filter(bell_set=bell)) if bell else []
    own = sorted((p for p in all_periods if p.days == day), key=lambda p: (p.starts_at, p.ends_at))
    shown_every = [] if day == "" else [p for p in all_periods if p.days == ""]
    view_rows = B.day_view(all_periods, day or "mon_thu")
    last = view_rows[-1] if view_rows else None
    lectures = [p for p in view_rows if not p.is_break]
    length = (
        dt.datetime.combine(dt.date.today(), lectures[-1].ends_at)
        - dt.datetime.combine(dt.date.today(), lectures[-1].starts_at)
        if lectures
        else dt.timedelta(minutes=35)
    )
    before_dispersal = bool(last and last.kind == "dispersal")  # R68: nothing comes after Dispersal
    next_start = (last.starts_at if before_dispersal else last.ends_at) if last else dt.time(8, 30)
    next_end = (dt.datetime.combine(dt.date.today(), next_start) + length).time()
    PeriodFormSet = modelformset_factory(Period, form=PeriodForm, extra=0 if own else 1, can_delete=True)
    formset = PeriodFormSet(
        request.POST if action == "save" else None,
        queryset=Period.objects.filter(pk__in=[p.pk for p in own]).order_by("starts_at", "ends_at"),
        prefix="p",
    )
    if action == "save" and bell is not None and formset.is_valid():
        saved = formset.save(commit=False)
        for obj in formset.deleted_objects:
            obj.delete()
        for i, obj in enumerate(saved):
            obj.branch, obj.bell_set, obj.days = branch, bell, day
            if obj.pk is None:
                obj.number = 500 + i
            obj.save()
        B.renumber(bell)
        messages.success(request, _("Bell times “%(n)s” saved for %(d)s.") % {"n": bell.name, "d": B.day_label(day)})
        return redirect(here)

    # one list in time order: every-day rows (read-only here) and this day's own rows
    lines = [{"every": True, "period": p, "starts": p.starts_at} for p in shown_every]
    for f in formset.forms:
        if f.instance.pk:
            lines.append({"form": f, "starts": f.instance.starts_at, "is_break": f.instance.is_break})
    lines.sort(key=lambda r: r["starts"])
    n = 0
    for r in lines:
        brk = r["period"].is_break if "period" in r else r["is_break"]
        if not brk:
            n += 1
            r["number"] = n
    extra = [f for f in formset.forms if not f.instance.pk]
    counts = {k: sum(1 for p in all_periods if p.days == k) for k in B.DAY_KEYS}
    tabs = [
        {"param": p, "label": label, "count": counts[k], "on": k == day}
        for (k, label), p in zip(B.day_tabs(), ["every", "mon_thu", "fri"], strict=False)
    ]
    strip = []
    if view_rows:
        total = sum(_minutes(p.ends_at) - _minutes(p.starts_at) for p in view_rows) or 1
        k = 0
        for p in view_rows:
            if not p.is_break:
                k += 1
            strip.append({
                "p": p, "w": max(_minutes(p.ends_at) - _minutes(p.starts_at), 1) * 100 / total,
                "text": p.kind_icon if p.is_break else str(k), "brk": p.is_break,
                "kind": _strip_kind(p),
            })  # fmt: skip
    session = _session()
    used = B.used_by(branch, session).get(bell.id, []) if bell else []
    return render(
        request,
        "academics/periods.html",
        {
            "form": form,
            "formset": formset,
            "branch": branch,
            "sets": sets,
            "bell": bell,
            "new": chosen == "new" or not sets,
            "lines": lines,
            "extra": extra,
            "tabs": tabs,
            "day": day,
            "day_param": day_param,
            "day_label": B.day_label(day),
            "checks": B.checks(bell) if bell else [],
            "kind_icons": json.dumps({k: icon for k, _t, _s, icon in Period.KINDS if icon}),
            "strip": strip,
            "strip_end": view_rows[-1].ends_at if view_rows else None,
            "next_start": next_start,
            "next_end": next_end,
            "before_dispersal": before_dispersal,
            "used": used,
            "copy_targets": [
                (p, label)
                for (k, label), p in zip(B.day_tabs(), ["every", "mon_thu", "fri"], strict=False)
                if k not in (day, "") and not counts[k]
            ]
            if own and day
            else [],  # fmt: skip
            "details_open": chosen == "new" or not sets or bool(form.errors),
        },
    )


def _strip_kind(p):
    if not p.is_break:
        return "lecture"
    return "break" if p.kind == "break" else "assembly"


def _minutes(t):
    return t.hour * 60 + t.minute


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
        T.save_periods_week(section, {subj: request.POST.get(f"w_{subj.id}", "") for subj in chosen})
        messages.success(request, _("Class teacher and subject teachers saved for %(s)s.") % {"s": section})
        return redirect("academics:section_subjects", section_id=section.id)
    taken = {s.id for s, _t in rows}
    weeks = dict(section.subject_teachers.values_list("subject_id", "periods_week"))
    placed = dict(section.timetable.values("subject_id").annotate(n=Count("id")).values_list("subject_id", "n"))
    return render(
        request,
        "academics/section_subjects.html",
        {
            "section": section,
            "rows": [(s, t, weeks.get(s.id), placed.get(s.id, 0)) for s, t in rows],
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
    can_replace = False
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
                if who == T.NO_TEACHER:  # R70-B
                    teacher = T.NO_TEACHER
                together = {int(x) for x in request.POST.getlist(f"g_{day}_{p.id}") if x.isdigit()}  # R70-C
                cells[(day, p.id)] = (subject, teacher, together) if subject else None
                posted[(day, p.id)] = (value, who, {str(x) for x in together})
        kept = []
        try:
            emptied = T.save_grid(
                section, cells, request.user, replace=request.POST.get("replace") == "1",
                keep_clash=request.POST.get("keep") == "1", kept_out=kept,
            )  # fmt: skip
        except ValueError as exc:
            errors = exc.args[0]
            can_replace = len(exc.args) > 1 and exc.args[1]
        else:
            messages.success(request, _("Timetable saved for %(s)s.") % {"s": section})
            if kept:  # R76-2
                messages.warning(
                    request,
                    _("Saved with a clash (shown under Timetable → Clashes until it is fixed): %(l)s")
                    % {"l": " ".join(str(k) for k in kept)},
                )
            for other, lines in (emptied or {}).items():  # R65
                messages.info(
                    request,
                    _("Emptied in %(s)s (the teacher is now here): %(l)s.") % {"s": other, "l": "; ".join(lines)},
                )
            return redirect("academics:section_timetable", section_id=section.id)
    grid = T.grid(section)
    if editing:  # each box's teacher choice and the sections it can be combined with (R70-B/C)
        candidates = T.combine_candidates(section)
        for row in grid["rows"]:
            for c in row["cells"]:
                if c.get("period") is None or row["kind"] != "lecture":
                    continue
                e, typed = c.get("entry"), posted.get((c["day"], c["period"].id))
                if typed:
                    c["posted"] = typed
                    c["who"], ticked = typed[1], typed[2]
                else:
                    c["who"] = (
                        T.NO_TEACHER
                        if e and e.no_teacher
                        else (str(e.teacher_staff_id) if e and e.teacher_staff_id else "")
                    )
                    ticked = {str(x.id) for x in c.get("partners", [])}
                c["combine"] = [(x, str(x.id) in ticked) for x in candidates]
    default_teachers = {s.id: person_name(t) for s, t in subject_rows if t}
    palette = []
    if editing:
        weeks = dict(section.subject_teachers.values_list("subject_id", "periods_week"))
        placed = dict(section.timetable.values("subject_id").annotate(n=Count("id")).values_list("subject_id", "n"))
        palette = [
            {"subject": s, "teacher": t, "colour": i % 10, "week": weeks.get(s.id), "placed": placed.get(s.id, 0)}
            for i, (s, t) in enumerate(subject_rows)
        ]
        editor = {
            "subjects": {
                str(p["subject"].id): {
                    "name": p["subject"].name, "short": p["subject"].short, "colour": p["colour"],
                    "teacher": person_name(p["teacher"]) if p["teacher"] else "",
                    "key": T.key_text(p["teacher"]) if p["teacher"] else "", "week": p["week"],
                }
                for p in palette
            },
            "staff": {str(t.id): {"name": person_name(t), "key": T.key_text(t)} for t in staff},
            "busy": T.busy_elsewhere(section),
        }  # fmt: skip
    return render(
        request,
        "academics/section_timetable.html",
        {
            "section": section,
            "grid": grid,
            "grids": [grid] if editing else [],
            "sheet": None if editing else P.section_page(section),  # R73: on screen as on paper
            "bell": T.bell_set_for(section),
            "subjects": subjects,
            "staff": staff,
            "default_teachers_json": json.dumps(default_teachers),
            "palette": palette,
            "day_lists": T.day_lists(section) if not editing else [],
            "today": dt.date.today().weekday(),
            "editor_json": json.dumps(editor) if editing else "{}",
            "editing": editing,
            "errors": errors,
            "can_replace": can_replace,
            "can_edit": can_edit,
            "missing_teachers": [s for s, t in subject_rows if t is None],
        },
    )


def _teacher_page(request, branch, teacher, mine=False):
    session = _session()
    return render(
        request,
        "academics/teacher_timetable.html",
        {
            "teacher": teacher,
            "grid": T.teacher_grid(branch, session, teacher, with_free=True) if session else None,
            "week_subs": _week_subs(teacher),
            "mine": mine,
            "today": dt.date.today().weekday(),
        },
    )


def _week_subs(teacher):
    """R74: this week's substitute lectures of a teacher (a combined lecture once)."""
    from apps.hr.models import Employee

    from .models import Substitution

    if not isinstance(teacher, Employee):
        return []
    today = dt.date.today()
    monday = today - dt.timedelta(days=today.weekday())
    rows = Substitution.objects.filter(substitute=teacher, date__gte=monday, date__lte=monday + dt.timedelta(days=4))
    seen, out = set(), []
    for s in rows.select_related("entry__period", "entry__section__class_level", "entry__subject", "absent").order_by(
        "date", "entry__period__starts_at"
    ):
        key = (s.date, s.entry.group or s.entry_id)
        if key not in seen:
            seen.add(key)
            out.append(s)
    return out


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


@login_required
def timetable_print(request):
    """R71 (lead, 12 Dec 2026): timetables to print, as PDF or as Excel. `what`: section, class (all its sections),
    sections (ticked), school (every section), teacher, teachers (all), mine (the signed-in teacher), grand (whole
    school by section) or grand_teachers; `how`: print, pdf or xlsx. One section or teacher per A4 landscape page.
    R73: the printed page is always in English, like the date sheet (Urdu letters are too tall for one page)."""
    from django.utils import translation

    with translation.override("en"):
        return _timetable_print(request)


def _timetable_print(request):
    from django.conf import settings
    from django.http import HttpResponse
    from django.template.loader import render_to_string
    from django.templatetags.static import static

    branch = _branch(request)
    session = _session()
    what, how = request.GET.get("what", "school"), request.GET.get("how", "print")
    if how not in ("print", "pdf", "xlsx") or session is None:
        raise Http404
    ids = [int(x) for x in request.GET.getlist("section") if x.isdigit()]
    level = request.GET.get("level", "")
    pages, name = [], "Timetables"
    if what in ("section", "sections", "class", "school"):
        chosen = P.sections_of(branch, session, what="sections" if what == "section" else what,
                               level=int(level) if level.isdigit() else None, ids=ids)  # fmt: skip
        if what == "section" and chosen:
            name = f"Timetable {chosen[0]}"
        elif what == "class" and chosen:
            name = f"Timetables {chosen[0].class_level}"
        pages = [P.section_page(s) for s in chosen]
    elif what in ("teacher", "teachers", "picked", "mine"):
        if what == "mine":
            people = [getattr(request.user, "employee", None) or request.user]
        elif what == "teacher":
            who = request.GET.get("teacher", "")
            people = list(T.teachers_of(branch).filter(pk=int(who))) if who.isdigit() else []
        else:
            people = sorted((r["teacher"] for r in T.teacher_loads(branch, session) if r["count"]), key=person_name)
            if what == "picked":  # R73: only the ticked teachers (staff records)
                picked = {int(x) for x in request.GET.getlist("teacher") if x.isdigit()}
                people = [t for t in people if t._meta.model_name == "employee" and t.id in picked]
        if len(people) == 1:
            name = f"Timetable {person_name(people[0])}"
        pages = [P.teacher_page(branch, session, t) for t in people]
    elif what == "grand":
        pages, name = [P.grand_by_section(branch, session)], "Grand timetable"
    elif what == "grand_teachers":
        pages, name = [P.grand_by_teacher(branch, session)], "Grand timetable teachers"
    else:
        raise Http404
    safe = "".join(ch if ch.isalnum() or ch in " -" else "-" for ch in name).strip().replace(" ", "-")
    if how == "xlsx":
        response = HttpResponse(
            P.workbook(branch, pages), content_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
        )
        response["Content-Disposition"] = f'attachment; filename="{safe}.xlsx"'
        return response
    from django.utils import timezone

    from apps.core import paths

    logo = "static/img/arqam-logo-512.png" if how == "pdf" else static("img/arqam-logo-512.png")
    context = {
        "pages": pages, "branch": branch, "mode": how, "doc_title": name, "logo": logo, "brand": P.brand(branch),
        "font_base": paths.font_base() if how == "pdf" else static("fonts/"),
        "printed": (lambda d: f"{d.day} {d:%b %Y}")(timezone.localdate()),  # no %-d: Windows strftime rejects it
    }  # fmt: skip
    html = render_to_string("academics/print_timetables.html", context, request=request)
    if how == "print":
        return HttpResponse(html)
    from weasyprint import HTML

    response = HttpResponse(
        HTML(string=html, base_url=str(settings.BASE_DIR)).write_pdf(), content_type="application/pdf"
    )
    response["Content-Disposition"] = f'inline; filename="{safe}.pdf"'
    return response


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


def _changed_days_text(to_holiday, from_holiday):
    """R101: what the holiday change did to staff attendance already worked out."""
    parts = []
    if to_holiday:
        parts.append(_(" %(n)s staff attendance days changed to Holiday.") % {"n": to_holiday})
    if from_holiday:
        parts.append(_(" %(n)s staff attendance days worked out again (no longer Holiday).") % {"n": from_holiday})
    return "".join(parts)


@login_required
def holidays(request):
    from apps.core.models import AuditEvent
    from apps.hr import services as hr_services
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
        # R101: a past day off the calendar is worked out again from punches / leave.
        _now, back = hr_services.holiday_changed(holiday.branch, holiday.date, holiday.date)
        messages.success(
            request,
            _("Holiday removed: %(d)s %(n)s.") % {"d": f"{holiday.date:%d %b %Y}", "n": holiday.name}
            + _changed_days_text(0, back),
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
            # R101 (lead, 28 Dec 2026): staff already marked Absent on these past days show Holiday at once.
            changed, back = (0, 0)
            if added and d["staff_off"]:
                changed, back = hr_services.holiday_changed(target, d["starts_on"], d["ends_on"])
            messages.success(
                request,
                _("%(n)s holiday days added; %(s)s days already had a holiday.") % {"n": added, "s": skipped}
                + _changed_days_text(changed, back),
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


# --- R74 (lead, 15 Dec 2026): substitutes for teachers who are away ------------------------------------------------


def _school_day(value, default):
    try:
        day = dt.date.fromisoformat(value) if value else default
    except ValueError:
        day = default
    while day.weekday() >= 5:  # R62: no Saturday or Sunday
        day += dt.timedelta(days=1)
    return day


def _step(day, by):
    day += dt.timedelta(days=by)
    while day.weekday() >= 5:
        day += dt.timedelta(days=by)
    return day


def _clock_or_none(value):
    try:
        return dt.time.fromisoformat(value) if value else None
    except ValueError:
        return None


def _whatsapp_text(date, data):
    lines = [_("Substitutes — %(d)s") % {"d": date.strftime("%A %d %b %Y")}]
    for p in data["people"]:
        if not p["lectures"]:
            continue
        lines.append("")
        lines.append(f"*{p['employee'].full_name}* ({p['label']})")
        for i in p["lectures"]:
            sub = i["sub"]
            who = sub.substitute.full_name if sub and sub.substitute_id else (sub.note if sub and sub.note else "—")
            lines.append(f"{i['starts']:%H:%M}–{i['ends']:%H:%M} · {i['where']} · {i['subject'].name}: {who}")
    return "\n".join(lines)


@login_required
def substitutes(request):
    """R74: the teachers away on a day, each of their lectures with the free teachers to choose from; assigning sends
    the substitute a notice in the staff app."""
    from apps.hr.models import Employee
    from apps.hr.services import mark_absent_now

    from . import substitutes as SUB
    from .models import TeacherAway

    branch = _branch(request, SUB.ASSIGN_PERM)
    session = _session()
    today = dt.date.today()
    date = _school_day(request.POST.get("date") or request.GET.get("date"), today)
    chosen = request.POST.get("t") or request.GET.get("t")
    back = f"{reverse('academics:substitutes')}?date={date.isoformat()}" + (f"&t={chosen}" if chosen else "")
    if request.method == "POST":
        action = request.POST.get("action")
        staff = Employee.objects.filter(branch=branch)
        try:
            if action in ("assign", "remove", "note"):
                entry_id = int(request.POST.get("entry") or 0)
                who = None
                if action == "assign":
                    who = staff.filter(pk=request.POST.get("substitute") or 0).first()
                    if who is None:
                        raise ValueError(_("Choose a teacher."))
                note = request.POST.get("note", "").strip() if action == "note" else ""
                if action == "note" and not note:
                    raise ValueError(_("Write what was done, e.g. combined with another section."))
                item = SUB.assign(branch, session, date, entry_id, who, request.user, note)
                if who:
                    text = _("%(name)s will take %(where)s at %(t)s. A notice is sent to the staff app.")
                    values = {"name": who.full_name, "where": item["where"], "t": item["starts"].strftime("%H:%M")}
                    messages.success(request, text % values)
                else:
                    messages.success(request, _("Saved."))
            elif action == "assign_all":
                n = SUB.assign_best(branch, session, date, request.user, int(request.POST.get("employee") or 0) or None)
                messages.success(request, _("%(n)s lectures given to the suggested teachers.") % {"n": n})
            elif action == "away":
                who = staff.filter(pk=request.POST.get("employee") or 0, status=Employee.Status.ACTIVE).first()
                if who is None:
                    raise ValueError(_("Choose a teacher."))
                reason = request.POST.get("reason")
                if reason not in TeacherAway.Reason.values:
                    reason = TeacherAway.Reason.OTHER
                SUB.mark_away(branch, date, who, reason, request.user, request.POST.get("note", "").strip(),
                              _clock_or_none(request.POST.get("from_time")),
                              _clock_or_none(request.POST.get("to_time")))  # fmt: skip
                messages.success(request, _("%(name)s is marked away.") % {"name": who.full_name})
                back = f"{reverse('academics:substitutes')}?date={date.isoformat()}&t={who.id}"
            elif action == "unaway":
                who = staff.filter(pk=request.POST.get("employee") or 0).first()
                if who is not None:
                    SUB.unmark_away(branch, date, who)
                    messages.success(request, _("%(name)s is no longer marked away.") % {"name": who.full_name})
        except ValueError as error:
            messages.error(request, str(error))
        return redirect(back)
    if date == today:
        mark_absent_now(branch)
    data = SUB.board(branch, session, date) if session else {"people": [], "away_count": 0, "total": 0,
                                                             "covered": 0, "open": 0}  # fmt: skip
    person = next((p for p in data["people"] if str(p["employee"].id) == str(chosen)), None)
    if person is None and data["people"]:
        person = data["people"][0]
    if person:
        for item in person["lectures"]:
            shown = {c["teacher"].id for c in item.get("candidates", [])[:3]}
            item["others"] = [
                b for b in SUB.busy_teachers(branch, session, date, item) if b["teacher"].id not in shown
            ]  # fmt: skip
        person["free_rows"] = _absent_free_rows(person, date, session)
    away_ids = {p["employee"].id for p in data["people"]}
    context = {
        "date": date, "today": today, "prev": _step(date, -1), "next": _step(date, 1), "data": data,
        "person": person, "is_today": date == today,
        "teachers": [t for t in T.teachers_of(branch) if t.id not in away_ids],
        "reasons": TeacherAway.Reason.choices, "whatsapp": _whatsapp_text(date, data),
    }  # fmt: skip
    if request.GET.get("print"):
        return render(request, "academics/substitutes_print.html", context)
    if request.GET.get("month"):
        return render(request, "academics/substitutes_month.html", _month_report(branch, request.GET["month"], date))
    return render(request, "academics/substitutes.html", context)


def _month_report(branch, month, date):
    """R74-5: one month — per teacher, the substitute lectures they took and the lectures of theirs that needed one
    (a combined lecture once)."""
    from .models import Substitution

    try:
        first = dt.date.fromisoformat(f"{month}-01")
    except ValueError:
        first = date.replace(day=1)
    last = (first.replace(day=28) + dt.timedelta(days=4)).replace(day=1) - dt.timedelta(days=1)
    rows = {}
    seen = set()
    for s in Substitution.objects.filter(branch=branch, date__gte=first, date__lte=last).select_related(
        "entry", "absent", "substitute"
    ):
        key = (s.date, s.entry.group or s.entry_id)
        if key in seen:
            continue
        seen.add(key)
        away = rows.setdefault(s.absent_id, {"teacher": s.absent, "took": 0, "needed": 0, "open": 0})
        away["needed"] += 1
        if not s.covered:
            away["open"] += 1
        if s.substitute_id:
            rows.setdefault(s.substitute_id, {"teacher": s.substitute, "took": 0, "needed": 0, "open": 0})["took"] += 1
    prev = (first - dt.timedelta(days=1)).replace(day=1)
    return {
        "first": first, "rows": sorted(rows.values(), key=lambda r: (-r["took"], r["teacher"].full_name)),
        "prev": prev, "next": last + dt.timedelta(days=1), "total": len(seen),
    }  # fmt: skip


def _absent_free_rows(person, date, session):
    """The away teacher's own free periods, shown greyed between their lectures ("nothing to cover")."""
    from . import substitutes as SUB

    bell, _s = SUB.home_bell_set(person["employee"], session)
    if bell is None:
        return []
    taken = [(i["starts"], i["ends"]) for i in person["lectures"]]
    return [
        p for p in sorted(Period.objects.filter(bell_set=bell, is_break=False), key=lambda p: p.starts_at)
        if p.applies_on(date.weekday()) and not any(a < p.ends_at and p.starts_at < b for a, b in taken)
    ]  # fmt: skip

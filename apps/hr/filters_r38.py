"""R38 (project lead, 3 Dec 2026): filters on Staff attendance (the day) and the Monthly sheet.

What is shown on the page is what goes into Excel, PDF and Print, with the chosen filters written under the title.
"""

from django.utils.translation import gettext as _

from .models import Employee, StaffDay

NOTHING = "none"  # the day's status filter: "Nothing recorded"


def chosen(request, branch, with_status=False):
    """The filters picked on the page (only values that exist), with the choices to show in the filter bar."""
    from apps.organisation.models import Campus

    people = Employee.objects.filter(branch=branch)
    designations = sorted({d.strip() for d in people.values_list("designation", flat=True) if d and d.strip()})
    campuses = list(Campus.objects.filter(branch=branch).order_by("name"))
    statuses = list(StaffDay.Status.choices) + [(NOTHING, _("Nothing recorded"))]
    g = request.GET
    f = {
        "designation": g.get("designation", "").strip() if g.get("designation", "").strip() in designations else "",
        "type": g.get("type", "") if g.get("type", "") in Employee.StaffType.values else "",
        "campus": g.get("campus", "") if g.get("campus", "") in {str(c.id) for c in campuses} else "",
        "status": (g.get("status", "") if with_status and g.get("status", "") in dict(statuses) else ""),
        "q": g.get("q", "").strip()[:60],
    }
    options = {
        "designations": designations,
        "types": Employee.StaffType.choices,
        "campuses": campuses,
        "statuses": statuses if with_status else [],
    }
    return f, options


def keep(e, day, f):
    """True when the staff member (and their day, for the status filter) passes the filters."""
    if f["designation"] and (e.designation or "").strip() != f["designation"]:
        return False
    if f["type"] and e.staff_type != f["type"]:
        return False
    if f["campus"] and str(e.campus_id or "") != f["campus"]:
        return False
    if f["status"]:
        if f["status"] == NOTHING:
            if day is not None:
                return False
        elif day is None or day.status != f["status"]:
            return False
    if f["q"]:
        q = f["q"].lower()
        if q not in (e.full_name or "").lower() and q not in str(e.code or "").lower():
            return False
    return True


def any_chosen(f):
    return any(f.values())


def describe(f, options):
    """The filter line written under the report's title, e.g. "Designation: Teacher · Campus: Girls"."""
    parts = []
    if f["designation"]:
        parts.append(f"Designation: {f['designation']}")
    if f["type"]:
        parts.append(f"Staff type: {dict(options['types'])[f['type']]}")
    if f["campus"]:
        parts.append(f"Campus: {next(str(c) for c in options['campuses'] if str(c.id) == f['campus'])}")
    if f["status"]:
        parts.append(f"Status: {dict(options['statuses'])[f['status']]}")
    if f["q"]:
        parts.append(f"Search: {f['q']}")
    return " · ".join(str(p) for p in parts)


def counts_for(rows):
    """The day's figures for the rows shown (after the filters)."""
    from collections import defaultdict

    counts = defaultdict(int)
    for _e, d in rows:
        counts[d.status if d else NOTHING] += 1
    counts["in"] = counts["present"] + counts["late"] + counts["half_day"]
    return dict(counts)

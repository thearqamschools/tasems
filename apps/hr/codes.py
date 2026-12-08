"""R50 (project lead, 8 Dec 2026): the employee code is made by TASEMS — one running number for the whole network
with the branch's letters in front (SMB-1001, then GLB-1002 in another branch), and unique across all branches.
Existing staff keep their codes; the series continues after the highest number already used anywhere."""

import re

from django.db import connection

from apps.core.rls import unrestricted

from .models import Employee

NUMBER = re.compile(r"(\d+)\s*$")


def _all_codes():
    # Every branch's codes (only the code text), so the series and the "already used" check cover the network.
    with unrestricted():
        return list(Employee.objects.values_list("code", flat=True))


def number_of(code):
    m = NUMBER.search(code or "")
    return int(m.group(1)) if m else 0


def make(branch, number):
    prefix = (branch.staff_code_prefix or "").strip().upper()
    return f"{prefix}-{number}" if prefix else str(number)


def next_codes(branch, count=1, taken=()):
    """The next `count` free codes for a new staff member of `branch`."""
    codes = _all_codes() + list(taken)
    used = {c.strip().lower() for c in codes}
    n = max((number_of(c) for c in codes), default=0)
    out = []
    while len(out) < count:
        n += 1
        code = make(branch, n)
        if code.lower() not in used:
            out.append(code)
    return out


def next_code(branch):
    return next_codes(branch)[0]


def is_used(code, exclude_pk=None):
    """Another staff member, in any branch, already has this code."""
    with unrestricted():
        return Employee.objects.filter(code__iexact=(code or "").strip()).exclude(pk=exclude_pk).exists()


def lock():
    """Inside a transaction: one new code at a time for the whole network (two offices saving at the same moment)."""
    with connection.cursor() as cursor:
        cursor.execute("SELECT pg_advisory_xact_lock(5050)")

"""R57: small helpers for the staff app pages."""

from django import template

register = template.Library()


@register.simple_tag
def file_todo(employee):
    """How many things are still to do in the staff member's file (the red number on the Me tab). Worked out once per
    page."""
    if employee is None:
        return 0
    n = getattr(employee, "_file_todo", None)
    if n is None:
        from apps.hr import joining as J

        n = len(J.checklist(employee)["todo"])
        employee._file_todo = n
    return n

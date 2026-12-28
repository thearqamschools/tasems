"""R79-7 (lead, 15 Dec 2026): the day's class attendance as an A4 portrait picture or PDF, in the class test result's
design, so the class teacher can send it to the class's WhatsApp group after saving the register."""

import datetime as dt

from django.conf import settings
from django.core import signing
from django.template.loader import render_to_string

from apps.core import paths

from .models import AttendanceRecord, Status

SIGN_SALT = "tasems.attendance.daysheet"
LINK_DAYS = 3


def _key(student):
    code = (student.admission_no or "").strip()
    return (0, int(code), "") if code.isdigit() else (1, 0, code.lower())


def _name_size(student):
    """R90-1 (lead, 22 Dec 2026): a long name stays on one line in the picture; longer names get smaller type."""
    n = len((student.full_name or "").strip())
    return "" if n <= 22 else "s1" if n <= 27 else "s2"


def day(section, date):
    """{"lines": [{"student", "status", "label"}], counts …} from the saved register (computer-code order)."""
    records = list(AttendanceRecord.objects.filter(section=section, date=date).select_related("student"))
    records.sort(key=lambda r: _key(r.student))
    labels = dict(Status.choices)
    counts = {v: 0 for v in Status.values}
    for r in records:
        counts[r.status] = counts.get(r.status, 0) + 1
    total = len(records)
    came = counts[Status.PRESENT] + counts[Status.LATE]
    return {
        "lines": [
            {
                "student": r.student,
                "status": r.status,
                "label": labels.get(r.status, r.status),
                "size": _name_size(r.student),
            }
            for r in records
        ],
        "total": total, "present": counts[Status.PRESENT], "absent": counts[Status.ABSENT],
        "leave": counts[Status.LEAVE], "late": counts[Status.LATE],
        "pct": round(came * 100 / total) if total else None, "came": came,
    }  # fmt: skip


def _fit(count):
    count = max(count, 1)
    total = min(8.2, 196.0 / (count + 1))
    return {"row_h": f"{max(3.4, total):.1f}mm", "font": "9.5pt" if total >= 6.2 else "8pt" if total >= 4.8 else "7pt"}


def sheet_html(section, date, teacher=None, phone=False, taller=1.0):
    from django.utils import translation

    from apps.exams.class_tests import columns, phone_fit  # R82, R104
    from apps.exams.views_year import _campus_line

    data = day(section, date)
    fit = phone_fit(data["total"], 84, taller) if phone else _fit(data["total"])
    with translation.override("en"):  # printed in English, like the date sheet
        return render_to_string(
            "attendance/day_sheet.html",
            {
                "section": section, "date": date, "d": data, "teacher": teacher,
                "campus": _campus_line(section.branch),
                "logo": paths.file_uri(paths.Path(settings.BASE_DIR) / "static" / "img" / "arqam-logo-512.png"),
                "font_base": paths.font_base(),
                "columns": columns(data["lines"], fit.get("cols", 1)),
                **fit,
            },
        )  # fmt: skip


def sheet_pdf(section, date, teacher=None, phone=False, taller=1.0):
    from weasyprint import HTML

    html = sheet_html(section, date, teacher, phone, taller)
    return HTML(string=html, base_url=str(settings.BASE_DIR)).write_pdf()


def sheet_jpg(section, date, teacher=None):
    """The WhatsApp picture (R82 phone page); never cut, two columns for a big class (R104)."""
    from apps.exams.class_tests import phone_jpg

    return phone_jpg(lambda taller: sheet_pdf(section, date, teacher, phone=True, taller=taller))


def file_name(section, date, ext):
    import re

    base = f"Attendance {section} {date:%d-%m-%Y}"
    return re.sub(r"[^A-Za-z0-9 .\-]+", "", base).strip()[:90] + f".{ext}"


def share_token(section, date, teacher=None):
    return signing.dumps(
        {"s": section.pk, "d": date.isoformat(), "e": teacher.pk if teacher else None}, salt=SIGN_SALT, compress=True
    )


def from_token(token):
    """(section id, date, employee id or None) from a shared link, or None."""
    try:
        data = signing.loads(token, salt=SIGN_SALT, max_age=dt.timedelta(days=LINK_DAYS))
        return data["s"], dt.date.fromisoformat(data["d"]), data.get("e")
    except (signing.BadSignature, KeyError, ValueError, TypeError):
        return None

"""The school's own bell times (R41, project lead 4 Dec 2026, "Arqam-School-Timings-Winter"): six sets, each with
Monday–Thursday and Friday bells. Loaded into a branch from the Bell times page (or `manage.py load_bell_times`).
Rows: (label, note, starts, ends, is_break) — a row with no label is a lecture; the note is the Play Group and
Nursery activity."""

import datetime as dt

from django.db import transaction

WINTER = {
    "PG & Nursery": {
        "mon_thu": [
            ("Assembly", "", "08:30", "08:40", True),
            ("Circle Time", "", "08:40", "09:00", True),
            ("", "Board Reading + Activity", "09:00", "09:35", False),
            ("", "Book Work", "09:35", "10:10", False),
            ("", "EVS", "10:10", "10:45", False),
            ("Break", "", "10:45", "11:00", True),
            ("", "Notebook", "11:00", "11:30", False),
            ("", "Notebook + Kids' Book", "11:30", "12:00", False),
            ("", "Reinforcement", "12:00", "12:30", False),
            ("", "Revision + Wrap Up", "12:30", "12:50", False),
            ("Dispersal", "", "12:50", "13:00", True),
        ],
        "fri": [
            ("Assembly", "", "08:30", "08:40", True),
            ("Circle Time", "", "08:40", "09:00", True),
            ("", "Board Reading + Activity", "09:00", "09:35", False),
            ("", "Book Work", "09:35", "10:10", False),
            ("", "EVS", "10:10", "10:45", False),
            ("Break", "", "10:45", "11:00", True),
            ("", "Notebook", "11:00", "11:25", False),
            ("", "Wrap Up", "11:25", "11:35", False),
            ("Dispersal", "", "11:35", "11:45", True),
        ],
    },
    "Prep": {
        "mon_thu": [
            ("Assembly", "", "08:30", "08:40", True),
            ("Circle Time", "", "08:40", "09:00", True),
            ("", "", "09:00", "09:35", False),
            ("", "", "09:35", "10:10", False),
            ("", "", "10:10", "10:45", False),
            ("Break", "", "10:45", "11:00", True),
            ("", "", "11:00", "11:30", False),
            ("", "", "11:30", "12:00", False),
            ("", "", "12:00", "12:30", False),
            ("", "", "12:30", "13:00", False),
            ("", "", "13:00", "13:35", False),
            ("Dispersal", "", "13:35", "13:45", True),
        ],
        "fri": [
            ("Assembly", "", "08:30", "08:40", True),
            ("Circle Time", "", "08:40", "09:00", True),
            ("", "", "09:00", "09:35", False),
            ("", "", "09:35", "10:10", False),
            ("", "", "10:10", "10:45", False),
            ("Break", "", "10:45", "11:00", True),
            ("", "", "11:00", "11:25", False),
            ("", "", "11:25", "11:50", False),
            ("Dispersal", "", "11:50", "12:00", True),
        ],
    },
    "Class 1–2": {
        "mon_thu": [
            ("Assembly", "", "08:30", "08:40", True),
            ("Assembly Manual", "", "08:40", "09:00", True),
            ("", "", "09:00", "09:35", False),
            ("", "", "09:35", "10:10", False),
            ("", "", "10:10", "10:45", False),
            ("Break", "", "10:45", "11:00", True),
            ("", "", "11:00", "11:30", False),
            ("", "", "11:30", "12:00", False),
            ("", "", "12:00", "12:30", False),
            ("", "", "12:30", "13:00", False),
            ("", "", "13:00", "13:35", False),
            ("Dispersal", "", "13:35", "13:45", True),
        ],
        "fri": [
            ("Assembly", "", "08:30", "08:40", True),
            ("Assembly Manual", "", "08:40", "09:00", True),
            ("", "", "09:00", "09:35", False),
            ("", "", "09:35", "10:10", False),
            ("", "", "10:10", "10:45", False),
            ("Break", "", "10:45", "11:00", True),
            ("", "", "11:00", "11:25", False),
            ("", "", "11:25", "11:50", False),
            ("Dispersal", "", "11:50", "12:00", True),
        ],
    },
    "Classes 3–5": {
        "mon_thu": [
            ("Assembly", "", "08:30", "08:40", True),
            ("Assembly Manual", "", "08:40", "09:00", True),
            ("", "", "09:00", "09:35", False),
            ("", "", "09:35", "10:10", False),
            ("", "", "10:10", "10:45", False),
            ("Break", "", "10:45", "11:00", True),
            ("", "", "11:00", "11:30", False),
            ("", "", "11:30", "12:00", False),
            ("", "", "12:00", "12:30", False),
            ("", "", "12:30", "13:00", False),
            ("", "", "13:00", "13:35", False),
            ("Dispersal", "", "13:35", "13:45", True),
        ],
        "fri": [
            ("Assembly", "", "08:30", "08:40", True),
            ("Assembly Manual", "", "08:40", "09:00", True),
            ("", "", "09:00", "09:35", False),
            ("", "", "09:35", "10:10", False),
            ("", "", "10:10", "10:45", False),
            ("Break", "", "10:45", "11:00", True),
            ("", "", "11:00", "11:25", False),
            ("", "", "11:25", "11:50", False),
            ("Dispersal", "", "11:50", "12:00", True),
        ],
    },
    "Girls 6–10": {
        "mon_thu": [
            ("Assembly", "", "08:30", "08:40", True),
            ("", "", "08:40", "09:15", False),
            ("", "", "09:15", "09:50", False),
            ("", "", "09:50", "10:25", False),
            ("", "", "10:25", "11:00", False),
            ("Break", "", "11:00", "11:15", True),
            ("", "", "11:15", "11:50", False),
            ("", "", "11:50", "12:25", False),
            ("", "", "12:25", "13:00", False),
            ("", "", "13:00", "13:35", False),
            ("Dispersal", "", "13:35", "13:45", True),
        ],
        "fri": [
            ("Assembly", "", "08:30", "08:40", True),
            ("", "", "08:40", "09:10", False),
            ("", "", "09:10", "09:40", False),
            ("", "", "09:40", "10:10", False),
            ("", "", "10:10", "10:40", False),
            ("", "", "10:40", "11:00", False),
            ("Break", "", "11:00", "11:15", True),
            ("", "", "11:15", "11:50", False),
            ("Dispersal", "", "11:50", "12:00", True),
        ],
    },
    "Boys 6–10": {
        "mon_thu": [
            ("Assembly", "", "08:30", "08:40", True),
            ("", "", "08:40", "09:15", False),
            ("", "", "09:15", "09:50", False),
            ("", "", "09:50", "10:25", False),
            ("", "", "10:25", "11:00", False),
            ("", "", "11:00", "11:35", False),
            ("Break", "", "11:35", "11:50", True),
            ("", "", "11:50", "12:25", False),
            ("", "", "12:25", "13:00", False),
            ("", "", "13:00", "13:35", False),
            ("Dispersal", "", "13:35", "13:45", True),
        ],
        "fri": [
            ("Assembly", "", "08:30", "08:40", True),
            ("", "", "08:40", "09:10", False),
            ("", "", "09:10", "09:40", False),
            ("", "", "09:40", "10:10", False),
            ("", "", "10:10", "10:40", False),
            ("", "", "10:40", "11:15", False),
            ("Break", "", "11:15", "11:30", True),
            ("", "", "11:30", "11:50", False),
            ("Dispersal", "", "11:50", "12:00", True),
        ],
    },
}

# set name → (from class code, to class code, boys/girls)
COVERS = {
    "PG & Nursery": ("play-group", "nursery", ""),
    "Prep": ("prep", "prep", ""),
    "Class 1–2": ("class-1", "class-2", ""),
    "Classes 3–5": ("class-3", "class-5", ""),
    "Girls 6–10": ("class-6", "class-10", "girls"),
    "Boys 6–10": ("class-6", "class-10", "boys"),
}
NAMES = {"PG & Nursery": "Play Group & Nursery"}


def _t(s):
    h, m = map(int, s.split(":"))
    return dt.time(h, m)


@transaction.atomic
def load(branch, preset=WINTER):
    """Create or refresh the school's bell-time sets for `branch`. A set that timetables already use keeps its
    periods (changing them would empty those timetables): returns (loaded names, kept names)."""
    from .models import BellSet, ClassLevel, Period, TimetableEntry

    levels = {c.code: c for c in ClassLevel.objects.all()}
    loaded, kept = [], []
    for key, days in preset.items():
        name = NAMES.get(key, key)
        low, high, gender = COVERS[key]
        bell, _new = BellSet.objects.get_or_create(branch=branch, name=name)
        bell.from_level, bell.to_level, bell.gender_group = levels.get(low), levels.get(high), gender
        bell.campus = None
        bell.save()
        if TimetableEntry.objects.filter(period__bell_set=bell).exists():
            kept.append(name)
            continue
        bell.periods.all().delete()
        for day_key, rows in days.items():
            Period.objects.bulk_create(
                Period(branch=branch, bell_set=bell, days=day_key, number=i, label=label, note=note,
                       starts_at=_t(a), ends_at=_t(b), is_break=brk)
                for i, (label, note, a, b, brk) in enumerate(rows, 1)
            )  # fmt: skip
        loaded.append(name)
    return loaded, kept

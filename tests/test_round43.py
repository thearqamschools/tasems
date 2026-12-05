"""Round 43: the approved winter bells (Classes 3–5 break after P4 on Mon–Thu, new Friday times) and loading them over
timetables that already use the old bells keeps every subject on the same lecture."""

import copy
import datetime as dt

from apps.academics import bell_presets
from apps.academics import timetable as T
from apps.academics.models import BellSet, Period, Subject, TimetableEntry
from tests.test_round41 import _lecture, _staff, school  # noqa: F401


def _times(section, day):
    return [(p.label, p.starts_at.strftime("%H:%M"), p.ends_at.strftime("%H:%M")) for p in T.periods_for(section, day)]


def test_approved_times(school):  # noqa: F811
    three = _times(school["three"], 0)
    assert ("", "10:45", "11:15") in three and ("Break", "11:15", "11:30") in three
    fri3 = _times(school["three"], 4)
    assert ("", "10:30", "10:55") in fri3 and ("Break", "10:55", "11:10") in fri3 and ("", "11:10", "11:50") in fri3
    assert ("Break", "10:45", "10:55") in _times(school["rose"], 4)
    assert ("Break", "11:10", "11:20") in _times(school["pansy"], 4)
    nursery = BellSet.objects.get(branch=school["branch"], name="Play Group & Nursery")
    fri = Period.objects.filter(bell_set=nursery, days="fri", is_break=False).order_by("number")
    assert [(p.starts_at, p.ends_at) for p in fri][-1] == (dt.time(11, 15), dt.time(11, 35))
    assert fri.count() == 5


def test_reload_keeps_subjects_on_their_lecture(school):  # noqa: F811
    branch, three = school["branch"], school["three"]
    old = copy.deepcopy(bell_presets.WINTER)
    old["Classes 3–5"]["mon_thu"][5:7] = [  # the bells before R43: break 10:45, P4 11:00
        ("Break", "", "10:45", "11:00", True),
        ("", "", "11:00", "11:30", False),
    ]
    bell_presets.load(branch, old)
    english, urdu = Subject.objects.get(code="english"), Subject.objects.get(code="urdu")
    p4, p8 = _lecture(three, 0, 4), _lecture(three, 0, 8)
    assert p4.starts_at == dt.time(11, 0)
    T.save_grid(three, {(0, p4.id): english, (0, p8.id): urdu}, school["principal"])

    loaded, kept = bell_presets.load(branch)
    assert "Classes 3–5" in kept
    assert TimetableEntry.objects.filter(section=three).count() == 2
    p4 = _lecture(three, 0, 4)
    assert (p4.starts_at, p4.ends_at) == (dt.time(10, 45), dt.time(11, 15))
    assert TimetableEntry.objects.get(section=three, period=p4).subject == english
    assert TimetableEntry.objects.get(section=three, period=_lecture(three, 0, 8)).subject == urdu
    labels = [p.label for p in T.periods_for(three, 0)]
    assert labels.index("Break") == 6  # Assembly, Assembly Manual, P1–P4, Break

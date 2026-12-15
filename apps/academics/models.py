"""Academic structure.

Network-wide (set by head office): class levels and subjects — The Arqam Schools
uses one syllabus across Pakistan.
Branch-owned: sections for each session (e.g. Class 5-A at Samanabad, 2026-27).
"""

import datetime as dt

from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import models
from django.utils.translation import gettext_lazy as _

from apps.core.audit import audited
from apps.core.models import BranchOwnedModel, TimeStampedModel


@audited
class ClassLevel(TimeStampedModel):
    class Stage(models.TextChoices):
        EARLY_YEARS = "early_years", _("Early Years")
        PRIMARY = "primary", _("Primary")
        MIDDLE = "middle", _("Middle School")
        HIGH = "high", _("High School / Matric")
        HIFZ = "hifz", _("Hifz-e-Quran")

    code = models.SlugField(max_length=30, unique=True)
    name = models.CharField(max_length=60)
    name_ur = models.CharField(_("name (Urdu)"), max_length=60, blank=True)
    stage = models.CharField(max_length=20, choices=Stage.choices)
    sort_order = models.PositiveSmallIntegerField(unique=True)
    separate_by_gender = models.BooleanField(
        default=False, help_text=_("Boys and girls study in separate campuses/sections from this class onwards.")
    )
    attends_on_saturday = models.BooleanField(
        default=False, help_text=_("This class comes to school on Saturdays, so attendance is taken that day.")
    )
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ["sort_order"]

    def __str__(self):
        return self.name


@audited
class Subject(TimeStampedModel):
    code = models.SlugField(max_length=40, unique=True)
    name = models.CharField(max_length=80)
    short_name = models.CharField(
        _("short name"),
        max_length=12,
        blank=True,
        help_text=_("e.g. Math, Bio, COMP, I.S, TQ — used where space is short."),
    )  # R19-5
    name_ur = models.CharField(_("name (Urdu)"), max_length=80, blank=True)
    is_rtl = models.BooleanField(
        default=False, help_text=_("Content is written right-to-left (Urdu, Islamiat, Arabic, Nazra).")
    )
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return self.name

    @property
    def short(self):
        """The short name where space is short (R19-5), else the name."""
        return self.short_name or self.name


@audited
class CurriculumSubject(TimeStampedModel):
    """Which subjects are taught in which class (network-wide)."""

    class_level = models.ForeignKey(ClassLevel, on_delete=models.PROTECT, related_name="curriculum")
    subject = models.ForeignKey(Subject, on_delete=models.PROTECT, related_name="curriculum")
    sort_order = models.PositiveSmallIntegerField(default=0)

    class Meta:
        ordering = ["class_level__sort_order", "sort_order"]
        constraints = [models.UniqueConstraint(fields=["class_level", "subject"], name="unique_subject_per_class")]

    def __str__(self):
        return f"{self.class_level} — {self.subject}"


@audited
class Section(BranchOwnedModel):
    class GenderGroup(models.TextChoices):
        MIXED = "mixed", _("Boys and Girls")
        BOYS = "boys", _("Boys")
        GIRLS = "girls", _("Girls")

    session = models.ForeignKey("organisation.AcademicSession", on_delete=models.PROTECT, related_name="sections")
    class_level = models.ForeignKey(ClassLevel, on_delete=models.PROTECT, related_name="sections")
    name = models.CharField(max_length=20, help_text=_("Usually Rose, Jasmine, Daisy, Pansy or Tulip"))
    gender_group = models.CharField(max_length=10, choices=GenderGroup.choices, default=GenderGroup.MIXED)
    # Required on the form (project lead, 28 Oct 2026); empty only on sections made before that.
    campus = models.ForeignKey(
        "organisation.Campus",
        on_delete=models.PROTECT,
        null=True,
        blank=True,
        related_name="sections",
        help_text=_(
            "Building where this section studies. Usually Play Group to Five (boys and girls) study in the girls "
            "campus; after that boys study in the boys campus and girls in the girls campus."
        ),
    )
    class_teacher = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True, related_name="class_sections"
    )
    # R17-8: the class teacher is chosen from the staff records, with or without a login; the login (class_teacher
    # above) follows the staff record by itself once the person has one.
    class_teacher_staff = models.ForeignKey(
        "hr.Employee", on_delete=models.SET_NULL, null=True, blank=True, related_name="class_sections",
        verbose_name=_("class teacher"),
    )  # fmt: skip
    capacity = models.PositiveSmallIntegerField(null=True, blank=True)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ["class_level__sort_order", "name"]
        constraints = [
            models.UniqueConstraint(fields=["branch", "session", "class_level", "name"], name="unique_section")
        ]
        indexes = [models.Index(fields=["branch", "session"])]

    def __str__(self):
        return f"{self.class_level}-{self.name}"

    @property
    def class_teacher_name(self):
        if self.class_teacher_staff_id:
            return self.class_teacher_staff.full_name
        if self.class_teacher_id:
            return self.class_teacher.get_full_name() or self.class_teacher.username
        return ""

    @property
    def class_teacher_label(self):
        """ "(EMP.code) Name" (R27-1, project lead 1 Dec 2026); a login with no staff record: the name only."""
        staff = self.class_teacher_staff if self.class_teacher_staff_id else None
        if staff is None and self.class_teacher_id:
            staff = getattr(self.class_teacher, "employee", None)
        if staff is not None:
            return f"({staff.code}) {staff.full_name}"
        return self.class_teacher_name

    def clean(self):
        if self.campus_id and self.branch_id:
            if self.campus.branch_id != self.branch_id:
                raise ValidationError({"campus": _("Campus belongs to a different branch.")})
            # Boys and girls sections may study in a girls or boys campus (e.g. Play Group to Class 5 in the girls
            # campus); a boys-only section cannot be in a girls campus, and the other way round.
            if (
                "mixed" not in (self.campus.gender_group, self.gender_group)
                and self.gender_group != self.campus.gender_group
            ):
                raise ValidationError(
                    {"campus": _("This campus is for %(g)s only.") % {"g": self.campus.get_gender_group_display()}}
                )
        if self.class_level_id and self.class_level.separate_by_gender and self.gender_group == self.GenderGroup.MIXED:
            raise ValidationError({"gender_group": _("From this class onwards, sections are for boys or girls only.")})
        if self.class_teacher_id and self.branch_id:
            if self.branch_id not in self.class_teacher.accessible_branch_ids():
                raise ValidationError({"class_teacher": _("This teacher is not assigned to this branch.")})


# --- Subject teachers and timetable (M7) ------------------------------------------------------

WEEKDAYS = [
    (0, _("Monday")),
    (1, _("Tuesday")),
    (2, _("Wednesday")),
    (3, _("Thursday")),
    (4, _("Friday")),
    (5, _("Saturday")),
]


@audited
class SectionSubject(BranchOwnedModel):
    """Who teaches a subject to a section this session."""

    section = models.ForeignKey(Section, on_delete=models.CASCADE, related_name="subject_teachers")
    subject = models.ForeignKey(Subject, on_delete=models.PROTECT, related_name="+")
    teacher = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True, related_name="subject_sections"
    )
    teacher_staff = models.ForeignKey(
        "hr.Employee", on_delete=models.SET_NULL, null=True, blank=True, related_name="subject_sections"
    )  # R17-8: chosen from the staff records; the login above follows it
    periods_week = models.PositiveSmallIntegerField(
        _("periods a week"), null=True, blank=True
    )  # R60: how many lectures of this subject the class should get in a week (empty = not set)

    class Meta:
        ordering = ["section", "subject__name"]
        constraints = [models.UniqueConstraint(fields=["section", "subject"], name="one_teacher_per_section_subject")]

    def __str__(self):
        return f"{self.section} {self.subject}: {self.teacher or '—'}"


@audited
class BellSet(BranchOwnedModel):
    """A set of bell times (R18-3, project lead 26 Nov 2026): the periods of some classes in a campus, e.g. Play Group
    to Two; Three to Five (girls campus); Six to Ten boys campus, Six to Ten girls campus. Empty classes = every class;
    empty campus = every campus. A section takes the set that fits it most closely."""

    name = models.CharField(_("name"), max_length=60)
    from_level = models.ForeignKey(
        ClassLevel, on_delete=models.PROTECT, null=True, blank=True, related_name="+", verbose_name=_("from class")
    )
    to_level = models.ForeignKey(
        ClassLevel, on_delete=models.PROTECT, null=True, blank=True, related_name="+", verbose_name=_("to class")
    )
    campus = models.ForeignKey(
        "organisation.Campus", on_delete=models.PROTECT, null=True, blank=True, related_name="+",
        verbose_name=_("campus"),
    )  # fmt: skip
    gender_group = models.CharField(
        _("boys / girls"),
        max_length=10,
        blank=True,
        choices=[("boys", _("Boys sections")), ("girls", _("Girls sections"))],
        help_text=_("Empty = boys and girls sections alike."),
    )  # fmt: skip  R41: Girls 6–10 and Boys 6–10 have their own bell times

    class Meta:
        ordering = ["name"]

    @property
    def order_key(self):
        """R60: sets in class order — by their first class, girls before boys — so a new set falls in its place."""
        if self.from_level_id:
            first = self.from_level.sort_order
        else:
            first = -1 if self.to_level_id else 10_000  # a set for every class is the fallback: last
        return (first, {"girls": 1, "boys": 2}.get(self.gender_group, 0), self.name.lower())

    @property
    def covers_label(self):
        """e.g. “Three – Five · girls sections”."""
        low = self.from_level.name if self.from_level_id else _("first class")
        high = self.to_level.name if self.to_level_id else _("last class")
        text = low if self.from_level_id and self.from_level_id == self.to_level_id else f"{low} – {high}"
        if self.gender_group:
            text += " · " + str(self.get_gender_group_display()).lower()
        return text

    def __str__(self):
        return self.name

    def covers(self, section):
        order = section.class_level.sort_order
        if self.from_level_id and order < self.from_level.sort_order:
            return False
        if self.to_level_id and order > self.to_level.sort_order:
            return False
        if self.gender_group and section.gender_group != self.gender_group:
            return False
        return not self.campus_id or self.campus_id == section.campus_id

    @property
    def width(self):
        """How many classes it covers (a narrower set fits a section more closely)."""
        low = self.from_level.sort_order if self.from_level_id else 0
        high = self.to_level.sort_order if self.to_level_id else 999
        return high - low


@audited
class Period(BranchOwnedModel):
    """One period or break of a bell-time set (R18-3). R41: a period can be for every day, for Monday to Thursday
    (and Saturday), or for Friday only, since Friday is a shorter day with its own bell times."""

    class Days(models.TextChoices):
        EVERY_DAY = "", _("Every day")
        MON_THU = "mon_thu", _("Monday–Thursday")
        FRIDAY = "fri", _("Friday")
        SATURDAY = "sat", _("Saturday")  # R60: empty = Saturday follows Monday–Thursday

    number = models.PositiveSmallIntegerField(help_text=_("Order in the day: 1, 2, 3 …"))
    label = models.CharField(max_length=30, blank=True, help_text=_("e.g. Break, Assembly. Empty for a period."))
    starts_at = models.TimeField()
    ends_at = models.TimeField()
    is_break = models.BooleanField(default=False)
    bell_set = models.ForeignKey(BellSet, on_delete=models.CASCADE, null=True, blank=True, related_name="periods")
    days = models.CharField(_("days"), max_length=8, blank=True, default="", choices=Days.choices)
    note = models.CharField(
        _("note"), max_length=60, blank=True, help_text=_("e.g. Board Reading + Activity (Play Group and Nursery).")
    )

    class Meta:
        ordering = ["days", "number"]
        constraints = [
            models.UniqueConstraint(fields=["bell_set", "days", "number"], name="unique_period_number_per_set_day"),
        ]

    # R68 (lead, 12 Dec 2026): each row is one of these types, chosen from a list. Only a Period is a lecture
    # (numbered 1, 2, 3 …); the others are breaks with their own icon. Stored as the row's name + "break" flag, so
    # timetables, Excel and the school's preset bell times keep working.
    KINDS = [
        ("assembly", _("Assembly"), "Assembly", "🏫"),
        ("assembly_manual", _("Assembly Manual"), "Assembly Manual", "📖"),
        ("circle_time", _("Circle Time"), "Circle Time", "⭕"),
        ("period", _("Period"), "", ""),
        ("break", _("Break"), "Break", "☕"),
        ("dispersal", _("Dispersal"), "Dispersal", "🎒"),
    ]
    KIND_LABEL = {k: stored for k, _t, stored, _i in KINDS}
    KIND_ICON = {k: icon for k, _t, _s, icon in KINDS}
    _LABEL_KIND = {stored.lower(): k for k, _t, stored, _i in KINDS if stored}

    @classmethod
    def kind_of(cls, label, is_break):
        if not is_break:
            return "period"
        return cls._LABEL_KIND.get(" ".join((label or "").lower().split()), "break")

    @property
    def kind(self):
        return self.kind_of(self.label, self.is_break)

    @property
    def kind_icon(self):
        return self.KIND_ICON.get(self.kind, "")

    @property
    def kind_name(self):
        """The type in the reader's language (the stored label stays English)."""
        return {k: t for k, t, _s, _i in self.KINDS}[self.kind]

    def set_kind(self, kind):
        self.label = self.KIND_LABEL.get(kind, "")
        self.is_break = kind != "period"

    def applies_on(self, weekday):
        """Whether this bell rings on `weekday` (0 = Monday). R62 (lead, 11 Dec 2026): Saturday is off — no bell rings
        on Saturday or Sunday, and Saturday rows entered earlier are not used."""
        if weekday >= 5 or self.days == self.Days.SATURDAY:
            return False
        if self.days == self.Days.FRIDAY:
            return weekday == 4
        if self.days == self.Days.MON_THU:
            return weekday < 4
        return True

    def __str__(self):
        name = self.kind_name if self.is_break else _("Period %(n)s") % {"n": self.number}
        return f"{name} ({self.starts_at:%H:%M}–{self.ends_at:%H:%M})"

    def clean(self):
        if self.starts_at and self.ends_at and self.ends_at <= self.starts_at:
            raise ValidationError({"ends_at": _("The period must end after it starts.")})


@audited
class TimetableEntry(BranchOwnedModel):
    """One cell of a class timetable: this section has this subject in this period on this day.
    The teacher is the one chosen for this lecture, otherwise the section's teacher for that subject
    (SectionSubject)."""

    section = models.ForeignKey(Section, on_delete=models.CASCADE, related_name="timetable")
    weekday = models.PositiveSmallIntegerField(choices=WEEKDAYS)
    period = models.ForeignKey(Period, on_delete=models.CASCADE, related_name="entries")
    subject = models.ForeignKey(Subject, on_delete=models.PROTECT, related_name="+")
    teacher_staff = models.ForeignKey(
        "hr.Employee",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="timetable_entries",
        verbose_name=_("teacher"),
    )  # fmt: skip  R41: this lecture's teacher when not the section's teacher for the subject
    # R70-B (lead, 12 Dec 2026): "— No teacher for now —": only the subject shows until a teacher is decided
    no_teacher = models.BooleanField(default=False)
    # R70-C: a combined lecture — the same id on each section's entry that sits together (one teacher, one time)
    group = models.UUIDField(null=True, blank=True, db_index=True)

    class Meta:
        ordering = ["weekday", "period__number"]
        constraints = [
            models.UniqueConstraint(fields=["section", "weekday", "period"], name="one_subject_per_section_slot")
        ]

    def __str__(self):
        return f"{self.section} {self.get_weekday_display()} {self.period.number}: {self.subject}"


class TimetableSetting(BranchOwnedModel):
    """R60: the branch's timetable settings. Empty = no limit."""

    max_periods_week = models.PositiveSmallIntegerField(
        _("most lectures a week for one teacher"), null=True, blank=True
    )

    class Meta:
        constraints = [models.UniqueConstraint(fields=["branch"], name="one_timetable_setting_per_branch")]

    def __str__(self):
        return f"{self.branch} timetable settings"


# --- R74 (lead, 15 Dec 2026): free periods and substitutes ---------------------------------------------------------


@audited
class TeacherAway(BranchOwnedModel):
    """A teacher marked away on one day by the Principal (or Vice Principal / Coordinator), for the whole day or some
    lectures. Approved leave and "Absent" days come from Staff attendance by themselves; this is for the rest (e.g.
    official duty at an exam centre, or sent home ill)."""

    class Reason(models.TextChoices):
        SICK = "sick", _("Sick")
        LEAVE = "leave", _("Leave")
        DUTY = "duty", _("Official duty")
        OTHER = "other", _("Other")

    date = models.DateField(_("date"))
    employee = models.ForeignKey("hr.Employee", on_delete=models.CASCADE, related_name="+", verbose_name=_("teacher"))
    reason = models.CharField(_("reason"), max_length=10, choices=Reason.choices, default=Reason.OTHER)
    note = models.CharField(_("note"), max_length=120, blank=True)
    from_time = models.TimeField(_("from"), null=True, blank=True, help_text=_("Empty = the whole day."))
    to_time = models.TimeField(_("to"), null=True, blank=True)
    is_cancelled = models.BooleanField(default=False)
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="+")

    class Meta:
        ordering = ["date"]
        constraints = [models.UniqueConstraint(fields=["employee", "date"], name="one_teacher_away_per_day")]

    def __str__(self):
        return f"{self.employee} away {self.date}"

    def covers(self, starts, ends):
        """Whether the teacher is away at that time (the whole day when no times are given)."""
        if self.is_cancelled:
            return False
        if self.from_time is None and self.to_time is None:
            return True
        return (self.from_time or dt.time.min) < ends and starts < (self.to_time or dt.time.max)


@audited
class Substitution(BranchOwnedModel):
    """R74: who takes one lecture of a teacher who is away, on one date. Empty substitute = not covered (or covered
    another way, written in the note, e.g. "Combined with Six-Tulip"). A combined lecture has a row for each of its
    sections with the same substitute."""

    date = models.DateField(_("date"))
    entry = models.ForeignKey(TimetableEntry, on_delete=models.CASCADE, related_name="substitutions")
    absent = models.ForeignKey(
        "hr.Employee", on_delete=models.PROTECT, related_name="+", verbose_name=_("teacher away")
    )
    substitute = models.ForeignKey(
        "hr.Employee", on_delete=models.PROTECT, null=True, blank=True, related_name="substitutions",
        verbose_name=_("substitute"),
    )  # fmt: skip
    note = models.CharField(_("note"), max_length=120, blank=True)
    assigned_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="+")
    assigned_at = models.DateTimeField(null=True, blank=True)
    seen_at = models.DateTimeField(null=True, blank=True, help_text=_("When the substitute tapped “OK, seen”."))

    class Meta:
        ordering = ["date"]
        constraints = [models.UniqueConstraint(fields=["entry", "date"], name="one_substitute_per_lecture_day")]
        indexes = [models.Index(fields=["branch", "date"])]
        permissions = [("assign_substitute", "Can assign substitute teachers")]

    def __str__(self):
        return f"{self.date} {self.entry}: {self.substitute or '—'}"

    @property
    def covered(self):
        return bool(self.substitute_id or self.note)

"""Staff records, staff attendance from the biometric machines, and leave.

Staff attendance (DECISIONS D-011, D-042):
* The face-recognition machines stay. Their export (punches: machine ID + date and time) is
  imported; each punch is kept as it came.
* Each working day becomes one StaffDay per employee: first time in, last time out and a status
  (present, late, half day, absent, on leave, holiday, off). Days are worked out again whenever
  punches, leave or settings change — except days a principal corrected by hand, which keep the
  correction (with its reason) until it is removed.
* Duty time, grace minutes and working days are per-branch settings; until duty time is set,
  anyone who punched in is simply "present".
"""

import datetime as dt
import secrets
from pathlib import Path

from django.conf import settings
from django.core.exceptions import ValidationError
from django.core.validators import MaxValueValidator
from django.db import models
from django.db.models import Q
from django.utils.translation import gettext_lazy as _

from apps.core.audit import audited
from apps.core.models import BranchOwnedModel, TimeStampedModel

WEEKDAYS = [_("Monday"), _("Tuesday"), _("Wednesday"), _("Thursday"), _("Friday"), _("Saturday"), _("Sunday")]


def default_working_days():
    return [0, 1, 2, 3, 4, 5]  # Monday–Saturday; Sunday off (to confirm for staff)


# Designations in order of seniority (project lead, 19 Oct 2026). Stored in English, shown translated.
DESIGNATIONS = [
    ("Director", _("Director")),
    ("Principal", _("Principal")),
    ("Vice Principal", _("Vice Principal")),
    ("Coordinator", _("Coordinator")),
    ("Accountant", _("Accountant")),
    ("Admin", _("Admin")),
    ("Senior Teacher", _("Senior Teacher")),
    ("Junior Teacher", _("Junior Teacher")),
    ("Qari", _("Qari")),
    ("Guard", _("Guard")),
    ("Aapa", _("Aapa")),
    ("Janitorial staff", _("Janitorial staff")),
    ("Office boy", _("Office boy")),
    ("Helping staff / Other", _("Helping staff / Other")),
    ("Lawyer", _("Lawyer")),
]


def photo_path(instance, filename):
    """Private folder and a random name (R31): a staff photo is opened only through TASEMS."""
    return f"private/staff-photo/{instance.branch_id}/{secrets.token_hex(16)}.jpg"


def cv_path(employee, filename):
    """Private folder and a random name, so a CV cannot be guessed; it is opened only through TASEMS."""
    extension = Path(filename).suffix.lower()
    return f"private/staff-cv/{employee.branch_id}/{secrets.token_hex(16)}{extension}"


def doc_path(instance, filename):
    """Staff documents (R51/R52): CNIC images, degree and experience letters — private folder, random name."""
    return f"private/staff-docs/{instance.branch_id}/{secrets.token_hex(16)}{Path(filename).suffix.lower()}"


@audited
class Employee(BranchOwnedModel):
    class StaffType(models.TextChoices):
        TEACHING = "teaching", _("Teacher")
        HIFZ = "hifz", _("Hifz teacher (Qari)")
        ADMIN = "admin", _("Administration / office")
        SUPPORT = "support", _("Support staff")

    class Status(models.TextChoices):
        ACTIVE = "active", _("Working")
        RESIGNED = "resigned", _("Resigned")
        TERMINATED = "terminated", _("Services ended")
        RETIRED = "retired", _("Retired")
        LEFT = "left", _("Left (other reason)")

    code = models.CharField(_("EMP.code"), max_length=20, help_text=_("Our own employee code, for records."))
    machine_id = models.CharField(
        _("biometric machine ID"),
        max_length=20,
        blank=True,
        help_text=_(
            "The number this person is enrolled under on the attendance machine. Empty: attendance is entered by "
            "hand and the machine never marks this person."
        ),
    )
    machine_id_since = models.DateField(
        null=True, blank=True, editable=False, help_text="The day the Biometric machine ID was first typed in."
    )
    full_name = models.CharField(max_length=150)
    full_name_ur = models.CharField(_("full name (Urdu)"), max_length=150, blank=True)
    father_name = models.CharField(_("father's name"), max_length=150, blank=True)
    husband_name = models.CharField(_("spouse's name"), max_length=150, blank=True)
    gender = models.CharField(max_length=10, choices=[("male", _("Male")), ("female", _("Female"))])
    cnic = models.CharField(_("CNIC"), max_length=13, blank=True)
    date_of_birth = models.DateField(null=True, blank=True)
    phone = models.CharField(_("mobile"), max_length=11, blank=True)
    alt_phone = models.CharField(_("other phone"), max_length=20, blank=True)
    # R51 (lead's order of personal details, 8 Dec 2026): father's / spouse's phone and CNIC
    guardian_phone = models.CharField(_("father's / spouse's phone"), max_length=20, blank=True)
    guardian_cnic = models.CharField(_("father's / spouse's CNIC"), max_length=13, blank=True)
    email = models.EmailField(blank=True)
    address = models.TextField(_("present address"), blank=True)
    permanent_address = models.TextField(blank=True)
    designation = models.CharField(
        max_length=80, help_text=_("Logins and what the person may do follow the designation.")
    )
    staff_type = models.CharField(max_length=10, choices=StaffType.choices)
    campus = models.ForeignKey("organisation.Campus", on_delete=models.PROTECT, null=True, blank=True, related_name="+")
    qualification = models.CharField(_("last qualification"), max_length=150, blank=True)
    joined_on = models.DateField(_("joining date"))
    left_on = models.DateField(_("leaving date"), null=True, blank=True, help_text=_("Last working day"))
    leaving_note = models.CharField(_("leaving note"), max_length=250, blank=True)
    status = models.CharField(max_length=12, choices=Status.choices, default=Status.ACTIVE, db_index=True)
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="employee",
        help_text=_("The person's TASEMS login, if they have one."),
    )
    notes = models.TextField(blank=True)
    # One month's salary kept as security, collected over 1-3 months from the first pay (project lead, 31 Oct 2026).
    keep_security = models.BooleanField(_("keep salary security"), default=False)
    security_months = models.PositiveSmallIntegerField(
        _("security collected in"), default=1, choices=[(1, _("1 month")), (2, _("2 months")), (3, _("3 months"))]
    )
    security_from = models.DateField(_("security from month"), null=True, blank=True)
    cv = models.FileField(_("CV"), upload_to=cv_path, blank=True, help_text=_("JPG, PNG or PDF, up to 5 MB."))
    photo = models.FileField(_("photo"), upload_to=photo_path, blank=True)  # R31: from the staff app, approved
    # R51: probation (3 to 6 months, agreement term 2). TASEMS reminds the office; the principal confirms or extends.
    confirmed_on = models.DateField(_("service confirmed on"), null=True, blank=True)
    probation_review_on = models.DateField(
        _("probation review on"), null=True, blank=True, help_text=_("Empty: 3 months after joining.")
    )

    class Meta:
        ordering = ["full_name"]
        constraints = [
            models.UniqueConstraint(fields=["branch", "code"], name="unique_employee_code_per_branch"),
            models.UniqueConstraint(
                fields=["branch", "machine_id"], condition=~Q(machine_id=""), name="unique_machine_id_per_branch"
            ),
        ]
        indexes = [models.Index(fields=["branch", "status"])]

    def __str__(self):
        return f"{self.full_name} [{self.code}]"

    def clean(self):
        if self.left_on and self.joined_on and self.left_on < self.joined_on:
            raise ValidationError({"left_on": _("Leaving date is before the joining date.")})
        if self.status == self.Status.ACTIVE and self.left_on:
            raise ValidationError({"status": _("A person with a leaving date cannot be marked as working.")})
        if self.campus_id and self.branch_id and self.campus.branch_id != self.branch_id:
            raise ValidationError({"campus": _("Campus belongs to a different branch.")})

    def save(self, *args, **kwargs):
        # R7-5: the machine marks a person only from the day their machine ID is known (or their first punch).
        if self.machine_id and not self.machine_id_since:
            from django.utils import timezone

            self.machine_id_since = timezone.localdate()
            if kwargs.get("update_fields") is not None:
                kwargs["update_fields"] = list(set(kwargs["update_fields"]) | {"machine_id_since"})
        elif not self.machine_id:
            self.machine_id_since = None
            if kwargs.get("update_fields") is not None:
                kwargs["update_fields"] = list(set(kwargs["update_fields"]) | {"machine_id_since"})
        super().save(*args, **kwargs)

    def employed_on(self, date):
        return self.joined_on <= date and (self.left_on is None or date <= self.left_on)


@audited
class HRSettings(TimeStampedModel):
    """Duty time and working days for one branch (Advanced setup → HR settings)."""

    branch = models.OneToOneField("organisation.Branch", on_delete=models.CASCADE, related_name="hr_settings")
    duty_starts = models.TimeField(null=True, blank=True, help_text=_("e.g. 07:45. Empty: late is not worked out."))
    duty_ends = models.TimeField(null=True, blank=True)
    grace_minutes = models.PositiveSmallIntegerField(
        default=0, validators=[MaxValueValidator(120)], help_text=_("Minutes after duty time still counted on time.")
    )
    half_day_after = models.TimeField(
        null=True, blank=True, help_text=_("Arriving after this time counts as a half day. Empty: not used.")
    )
    working_days = models.JSONField(
        default=default_working_days, help_text=_("Weekday numbers, Monday = 0 … Sunday = 6.")
    )
    # R74 (lead, 15 Dec 2026): no In by the school's first bell + these minutes → Absent for the day (until an In
    # comes). Empty = not used.
    absent_after_bell = models.PositiveSmallIntegerField(
        _("absent if no In, minutes after the first bell"), null=True, blank=True, default=30,
        validators=[MaxValueValidator(240)],
        help_text=_("e.g. 30: first bell 8:30, no In by 9:00 → Absent. Empty: not used."),
    )  # fmt: skip

    class Meta:
        verbose_name = "HR settings"
        verbose_name_plural = "HR settings"

    def __str__(self):
        return f"HR settings — {self.branch}"

    @classmethod
    def for_branch(cls, branch):
        return cls.objects.filter(branch=branch).first() or cls(branch=branch)


class DutyTime(BranchOwnedModel):
    """In and Out time of one staff type from a date (project lead, 6 Nov 2026: each of the four staff types has its
    own times; summer and winter times change during the year, so each set applies from its own date and earlier
    days keep the times of their date)."""

    staff_type = models.CharField(_("staff type"), max_length=10, choices=Employee.StaffType.choices)
    starts_from = models.DateField(_("from"))
    duty_starts = models.TimeField(_("In time"))
    duty_ends = models.TimeField(_("Out time"))
    grace_minutes = models.PositiveSmallIntegerField(_("grace minutes"), default=0, validators=[MaxValueValidator(120)])
    half_day_after = models.TimeField(_("half day after"), null=True, blank=True)
    label = models.CharField(_("name"), max_length=60, blank=True, help_text=_("e.g. Winter times"))
    per_day = models.JSONField(
        default=dict,
        blank=True,
        help_text="Times of a day of the week that differ (R14-1, e.g. Friday): "
        '{"4": {"in": "08:00", "out": "12:30", "half": "10:30"}}; Monday = 0. A day not here keeps the times above.',
    )

    class Meta:
        ordering = ["staff_type", "-starts_from"]
        constraints = [
            models.UniqueConstraint(fields=["branch", "staff_type", "starts_from"], name="one_duty_time_per_date")
        ]

    def __str__(self):
        return (
            f"{self.get_staff_type_display()} {self.duty_starts:%H:%M}–{self.duty_ends:%H:%M} from {self.starts_from}"
        )

    def for_weekday(self, weekday):
        """These times, or the times set for that day of the week (R14-1, project lead 20 Nov 2026)."""
        day = (self.per_day or {}).get(str(weekday))
        if not day:
            return self
        from types import SimpleNamespace

        def clock(text):
            return dt.time.fromisoformat(text) if text else None

        return SimpleNamespace(
            duty_starts=clock(day.get("in")) or self.duty_starts,
            duty_ends=clock(day.get("out")) or self.duty_ends,
            half_day_after=clock(day.get("half")) or self.half_day_after,
            grace_minutes=self.grace_minutes,
            starts_from=self.starts_from,
            label=self.label,
            weekday=weekday,
        )


@audited
class Holiday(TimeStampedModel):
    """A day off for the whole network (branch empty) or one branch: for students (no registers or diary),
    for staff (not counted absent), or both (M7 holiday calendar)."""

    branch = models.ForeignKey("organisation.Branch", on_delete=models.CASCADE, null=True, blank=True, related_name="+")
    date = models.DateField(db_index=True)
    name = models.CharField(max_length=100)
    students_off = models.BooleanField(_("students off"), default=True)
    staff_off = models.BooleanField(_("staff off"), default=True)

    class Meta:
        ordering = ["date"]
        constraints = [
            models.UniqueConstraint(fields=["branch", "date"], name="one_holiday_per_day", nulls_distinct=False)
        ]

    def __str__(self):
        return f"{self.date:%d %b %Y} {self.name}"


@audited
class LeaveType(TimeStampedModel):
    code = models.SlugField(max_length=20, unique=True)
    name = models.CharField(max_length=60)
    name_ur = models.CharField(_("name (Urdu)"), max_length=60, blank=True)
    days_per_year = models.PositiveSmallIntegerField(
        null=True, blank=True, help_text=_("Allowed days per academic session. Empty: no limit set.")
    )
    is_paid = models.BooleanField(default=True)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return self.name


@audited
class LeaveRequest(BranchOwnedModel):
    class Status(models.TextChoices):
        PENDING = "pending", _("Waiting for approval")
        APPROVED = "approved", _("Approved")
        REJECTED = "rejected", _("Not approved")
        CANCELLED = "cancelled", _("Cancelled")

    employee = models.ForeignKey(Employee, on_delete=models.PROTECT, related_name="leave_requests")
    leave_type = models.ForeignKey(LeaveType, on_delete=models.PROTECT, related_name="+")
    starts_on = models.DateField()
    ends_on = models.DateField()
    days = models.PositiveSmallIntegerField(default=0, help_text=_("Working days in the period"))
    reason = models.CharField(max_length=250)
    status = models.CharField(max_length=10, choices=Status.choices, default=Status.PENDING, db_index=True)
    requested_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="+")
    decided_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.PROTECT, null=True, blank=True, related_name="+"
    )
    decided_at = models.DateTimeField(null=True, blank=True)
    decision_note = models.CharField(max_length=200, blank=True)

    class Meta:
        ordering = ["-starts_on"]
        permissions = [("approve_leaverequest", "Can approve or reject leave")]

    def __str__(self):
        return f"{self.employee} — {self.leave_type} {self.starts_on:%d %b}–{self.ends_on:%d %b %Y}"

    def clean(self):
        if self.starts_on and self.ends_on and self.ends_on < self.starts_on:
            raise ValidationError({"ends_on": _("The last day is before the first day.")})
        if self.starts_on and self.ends_on and (self.ends_on - self.starts_on).days > 180:
            raise ValidationError({"ends_on": _("Leave longer than 180 days must be split.")})


class Punch(BranchOwnedModel):
    """One check-in or check-out from the attendance machine (or entered by hand)."""

    class Source(models.TextChoices):
        MACHINE = "machine", _("Attendance machine file")
        MANUAL = "manual", _("Entered by hand")

    employee = models.ForeignKey(Employee, on_delete=models.CASCADE, related_name="punches")
    at = models.DateTimeField()
    source = models.CharField(max_length=10, choices=Source.choices, default=Source.MACHINE)
    batch = models.CharField(max_length=40, blank=True, help_text=_("Which import it came from"))
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="+")

    class Meta:
        ordering = ["at"]
        constraints = [models.UniqueConstraint(fields=["employee", "at"], name="one_punch_per_moment")]
        indexes = [models.Index(fields=["branch", "at"])]


class StaffDay(BranchOwnedModel):
    class Status(models.TextChoices):
        PRESENT = "present", _("Present")
        LATE = "late", _("Late")
        HALF_DAY = "half_day", _("Half day")
        ABSENT = "absent", _("Absent")
        LEAVE = "leave", _("On leave")
        HOLIDAY = "holiday", _("Holiday")
        OFF = "off", _("Off day")

    employee = models.ForeignKey(Employee, on_delete=models.CASCADE, related_name="days")
    date = models.DateField()
    first_in = models.TimeField(null=True, blank=True)
    last_out = models.TimeField(null=True, blank=True)
    status = models.CharField(max_length=10, choices=Status.choices)
    leave = models.ForeignKey(LeaveRequest, on_delete=models.SET_NULL, null=True, blank=True, related_name="+")
    # Round 7 (project lead, 6 Nov 2026): out before the duty end, and a day with only one punch.
    early_left = models.BooleanField(default=False)
    missing = models.CharField(
        max_length=3, blank=True, choices=[("out", _("In, no Out")), ("in", _("Out, no In"))], default=""
    )
    is_corrected = models.BooleanField(default=False, help_text=_("Set by hand; kept when days are worked out again"))
    note = models.CharField(max_length=200, blank=True)
    corrected_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.PROTECT, null=True, blank=True, related_name="+"
    )

    class Meta:
        ordering = ["date"]
        constraints = [models.UniqueConstraint(fields=["employee", "date"], name="one_staff_day")]
        indexes = [models.Index(fields=["branch", "date", "status"])]

    def __str__(self):
        return f"{self.employee} {self.date}: {self.status}"

    CODES = {
        "present": "P",
        "late": "L",
        "half_day": "H",
        "absent": "A",
        "leave": "LV",
        "holiday": "HD",
        "off": "–",
    }

    @property
    def code(self):
        return self.CODES.get(self.status, "")

    @property
    def mark(self):
        """The code with e (early left) or ! (In with no Out / Out with no In), for the monthly sheet."""
        return self.code + ("e" if self.early_left else "") + ("!" if self.missing else "")

    @property
    def hours(self):
        if self.first_in and self.last_out and self.last_out > self.first_in:
            delta = dt.datetime.combine(self.date, self.last_out) - dt.datetime.combine(self.date, self.first_in)
            return round(delta.total_seconds() / 3600, 1)
        return None

    @property
    def hours_text(self):
        """R94: time between In and Out as "6h 10m" for the day page ("" when a punch is missing)."""
        if self.first_in and self.last_out and self.last_out > self.first_in:
            delta = dt.datetime.combine(self.date, self.last_out) - dt.datetime.combine(self.date, self.first_in)
            minutes = int(delta.total_seconds() // 60)
            return f"{minutes // 60}h {minutes % 60:02d}m"
        return ""


# Qualifications, certificates and experience of a staff member (project lead, 31 Oct 2026).
@audited  # R42; R52: staff ask for changes in the staff app, the office approves
class Qualification(BranchOwnedModel):
    class Level(models.TextChoices):
        MATRIC = "matric", _("Matric")
        O_LEVEL = "o_level", _("O Level")
        INTER = "inter", _("Intermediate")
        A_LEVEL = "a_level", _("A Level")
        DIPLOMA = "diploma", _("Diploma")
        BACHELOR = "bachelor", _("Bachelor's")
        MASTER = "master", _("Master's")
        MPHIL = "mphil", _("MPhil")
        PHD = "phd", _("PhD")
        OTHER = "other", _("Other")

    employee = models.ForeignKey(Employee, on_delete=models.CASCADE, related_name="qualifications")
    level = models.CharField(_("level"), max_length=10, choices=Level.choices)
    degree = models.CharField(_("degree / title"), max_length=120, blank=True, help_text=_("e.g. BS English, F.Sc"))
    subjects = models.CharField(_("subjects / major"), max_length=150, blank=True)
    institute = models.CharField(_("board / university"), max_length=150, blank=True)
    year = models.PositiveSmallIntegerField(_("year passed"), null=True, blank=True)
    marks = models.CharField(_("marks % / CGPA"), max_length=20, blank=True)
    grade = models.CharField(_("grade / division"), max_length=20, blank=True)
    notes = models.CharField(_("notes"), max_length=300, blank=True)  # R44
    document = models.FileField(_("document"), upload_to=doc_path, blank=True)  # R52: photo or scan

    class Meta:
        ordering = ["employee", "year", "id"]


@audited  # R42; R52: staff ask for changes in the staff app, the office approves
class Certificate(BranchOwnedModel):
    employee = models.ForeignKey(Employee, on_delete=models.CASCADE, related_name="certificates")
    name = models.CharField(_("certificate / course"), max_length=150)
    institute = models.CharField(_("institute"), max_length=150, blank=True)
    year = models.PositiveSmallIntegerField(_("year"), null=True, blank=True)
    duration = models.CharField(_("duration"), max_length=40, blank=True, help_text=_("e.g. 3 months"))
    notes = models.CharField(_("notes"), max_length=300, blank=True)  # R44
    document = models.FileField(_("document"), upload_to=doc_path, blank=True)  # R52: photo or scan

    class Meta:
        ordering = ["employee", "year", "id"]


@audited  # R42; R52: staff ask for changes in the staff app, the office approves
class Experience(BranchOwnedModel):
    employee = models.ForeignKey(Employee, on_delete=models.CASCADE, related_name="experiences")
    organisation = models.CharField(_("organisation / school"), max_length=150)
    designation = models.CharField(_("designation / post"), max_length=100, blank=True)
    started_on = models.DateField(_("from"), null=True, blank=True)
    ended_on = models.DateField(_("to"), null=True, blank=True, help_text=_("Empty: still working there"))
    reason_left = models.CharField(_("reason for leaving"), max_length=200, blank=True)
    taught = models.CharField(_("classes / subjects taught"), max_length=150, blank=True)
    notes = models.CharField(_("notes"), max_length=300, blank=True)  # R44
    document = models.FileField(_("document"), upload_to=doc_path, blank=True)  # R52: photo or scan

    class Meta:
        ordering = ["employee", "-started_on", "id"]


class AttendanceMachine(BranchOwnedModel):
    """A ZKTeco attendance machine on the office network (Setup → Attendance machine). TASEMS reads its punches;
    staff are matched by their Biometric machine ID (project lead, 31 Oct 2026)."""

    name = models.CharField(_("name"), max_length=80, default="Attendance machine")
    host = models.CharField(
        _("IP address"), max_length=60, help_text=_("e.g. 192.168.1.201 (on the machine: M/OK → Comm → Ethernet)")
    )
    port = models.PositiveIntegerField(_("port"), default=4370)
    comm_key = models.PositiveIntegerField(
        _("comm key (password)"), default=0, help_text=_("0 when the machine has none")
    )
    # How often TASEMS reads by itself (R12-2, project lead 18 Nov 2026): never (only "Get attendance now"), every
    # 15, 30 or 60 minutes. No 5-minute option: reading ~40,000 records that often can make the machine stop answering.
    READ_EVERY = [(0, _("Never — only when “Get attendance now” is pressed")), (15, _("Every 15 minutes")),
                  (30, _("Every 30 minutes")), (60, _("Every hour"))]  # fmt: skip
    read_every = models.PositiveSmallIntegerField(_("read by itself"), choices=READ_EVERY, default=0)
    paused_until = models.DateTimeField(null=True, blank=True, help_text="No reading by itself before this time.")
    is_active = models.BooleanField(_("in use"), default=True)
    added_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="+")
    last_read_at = models.DateTimeField(null=True, blank=True)
    last_result = models.CharField(max_length=300, blank=True)
    last_ok = models.BooleanField(default=False)
    unknown_ids = models.JSONField(default=dict, blank=True)
    users = models.JSONField(default=dict, blank=True, help_text="Machine user number → name, as last read.")

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return f"{self.name} ({self.host})"

    @property
    def auto_read(self):
        return bool(self.read_every)

    def is_due(self, now):
        """Read by itself now? Only when set to, the time has come, and not waiting after the machine did not answer."""
        if not self.is_active or not self.read_every:
            return False
        if self.paused_until and self.paused_until > now:
            return False
        return self.last_read_at is None or (now - self.last_read_at).total_seconds() >= self.read_every * 60 - 30


class ProfileChange(BranchOwnedModel):
    """R31 (project lead, 2 Dec 2026): a staff member asks, from the staff app, to change or add their own personal
    details or photo. Nothing changes on the staff record until the office approves."""

    class Status(models.TextChoices):
        PENDING = "pending", _("Waiting for approval")
        APPROVED = "approved", _("Approved")
        REJECTED = "rejected", _("Rejected")
        WITHDRAWN = "withdrawn", _("Withdrawn")

    employee = models.ForeignKey(Employee, on_delete=models.CASCADE, related_name="profile_changes")
    changes = models.JSONField(default=dict, help_text="field → new value")
    before = models.JSONField(default=dict, help_text="field → value when asked")
    photo = models.FileField(upload_to=photo_path, blank=True)
    other = models.TextField(_("anything else"), blank=True)
    status = models.CharField(max_length=10, choices=Status.choices, default=Status.PENDING, db_index=True)
    requested_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="+")
    decided_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.PROTECT, null=True, blank=True, related_name="+"
    )
    decided_at = models.DateTimeField(null=True, blank=True)
    note = models.CharField(max_length=200, blank=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.employee} — {self.get_status_display()}"


# --- Round 51 / 52 (project lead, 8 Dec 2026): joining documents, terms, items issued, resignation --------------------

DOC_TYPES = ".jpg .jpeg .png .pdf"


class RecordChange(BranchOwnedModel):
    """R52: a staff member asks to add, change or remove an education, certificate / course or experience entry from
    the staff app, with its document. Nothing changes until the principal, admin or HR approves; approved entries are
    locked (only a new request can change them)."""

    class Kind(models.TextChoices):
        EDUCATION = "education", _("Education")
        COURSE = "course", _("Certificate or course")
        EXPERIENCE = "experience", _("Experience")

    class Action(models.TextChoices):
        ADD = "add", _("Add")
        CHANGE = "change", _("Change")
        REMOVE = "remove", _("Remove")

    Status = ProfileChange.Status

    employee = models.ForeignKey(Employee, on_delete=models.CASCADE, related_name="record_changes")
    kind = models.CharField(max_length=10, choices=Kind.choices)
    action = models.CharField(max_length=6, choices=Action.choices)
    item_id = models.PositiveIntegerField(null=True, blank=True, help_text="The entry changed or removed.")
    data = models.JSONField(default=dict, blank=True, help_text="field → new value")
    before = models.JSONField(default=dict, blank=True, help_text="field → value when asked")
    document = models.FileField(upload_to=doc_path, blank=True)
    status = models.CharField(max_length=10, choices=Status.choices, default=Status.PENDING, db_index=True)
    requested_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="+")
    decided_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.PROTECT, null=True, blank=True, related_name="+"
    )
    decided_at = models.DateTimeField(null=True, blank=True)
    note = models.CharField(max_length=200, blank=True)

    class Meta:
        ordering = ["-created_at"]


class StaffDocument(BranchOwnedModel):
    """R51/R52: a document the staff member uploads in the staff app (CNIC front and back; R55: other documents they
    name themselves, e.g. Domicile — father's / spouse's CNIC is no longer asked, older uploads stay).
    The principal, admin or HR marks it Verified, or asks for it again with a reason. Hard copies are still taken."""

    class Kind(models.TextChoices):
        CNIC_FRONT = "cnic_front", _("CNIC — front")
        CNIC_BACK = "cnic_back", _("CNIC — back")
        GUARDIAN_CNIC_FRONT = "guardian_front", _("Father's / spouse's CNIC — front")
        GUARDIAN_CNIC_BACK = "guardian_back", _("Father's / spouse's CNIC — back")
        OTHER = "other", _("Other document")  # R55: named by the staff member, e.g. Domicile

    class Status(models.TextChoices):
        PENDING = "pending", _("Waiting to be checked")
        VERIFIED = "verified", _("Verified")
        REJECTED = "rejected", _("Upload again")
        REPLACED = "replaced", _("Replaced")

    employee = models.ForeignKey(Employee, on_delete=models.CASCADE, related_name="documents")
    kind = models.CharField(max_length=16, choices=Kind.choices)
    file = models.FileField(upload_to=doc_path)
    status = models.CharField(max_length=10, choices=Status.choices, default=Status.PENDING, db_index=True)
    uploaded_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="+")
    decided_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.PROTECT, null=True, blank=True, related_name="+"
    )
    decided_at = models.DateTimeField(null=True, blank=True)
    note = models.CharField(max_length=200, blank=True)
    title = models.CharField(_("document name"), max_length=80, blank=True)  # R55: for "Other document"

    class Meta:
        ordering = ["employee", "kind", "-created_at"]

    @property
    def label(self):
        return self.title if self.kind == self.Kind.OTHER and self.title else self.get_kind_display()

    @property
    def is_pdf(self):
        return self.file.name.lower().endswith(".pdf")


TERMS_VERSION = "2026-12"  # the Appointment and Employment Agreement (teaching staff) approved by the lead, Dec 2026


class Agreement(BranchOwnedModel):
    """R51: the Appointment and Employment Agreement of one staff member: its reference number (printed on the paper
    agreement) and when the staff member accepted the terms in the staff app. The signed paper stays the main record."""

    employee = models.ForeignKey(Employee, on_delete=models.CASCADE, related_name="agreements")
    version = models.CharField(max_length=20, default=TERMS_VERSION)
    ref_no = models.CharField(_("Ref. No."), max_length=30, unique=True, blank=True)
    printed_at = models.DateTimeField(null=True, blank=True)
    accepted_at = models.DateTimeField(_("accepted in the staff app"), null=True, blank=True)
    accepted_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.PROTECT, null=True, blank=True, related_name="+"
    )

    class Meta:
        ordering = ["-created_at"]
        constraints = [models.UniqueConstraint(fields=["employee", "version"], name="one_agreement_per_version")]

    def save(self, *args, **kwargs):
        super().save(*args, **kwargs)
        if not self.ref_no:  # e.g. AGR-2026-00042: the year and a number no other agreement has
            self.ref_no = f"AGR-{self.created_at:%Y}-{self.pk:05d}"
            super().save(update_fields=["ref_no"])


ITEM_SUGGESTIONS = [
    _("Board markers (red, blue, green, black)"),
    _("Attendance register"),
    _("Cabinet keys (wall, table)"),
    _("Marker colours, painting colours, pencil colours"),
    _("Duster"),
    _("Scissors"),
    _("Stapler"),
    _("Books (course, reference)"),
    _("Class decoration items"),
]  # fmt: skip  from the school's Teacher's Item Issuance Form


class ItemIssue(BranchOwnedModel):
    """R51: an item given to a staff member (in place of the paper Item Issuance Form). The staff member confirms
    receiving it in the staff app; the items not returned are printed on the clearance form when they leave."""

    class Condition(models.TextChoices):
        NEW = "new", _("New")
        USED = "used", _("Used")

    employee = models.ForeignKey(Employee, on_delete=models.CASCADE, related_name="items")
    name = models.CharField(_("item"), max_length=120)
    quantity = models.PositiveSmallIntegerField(_("quantity"), default=1)
    condition = models.CharField(_("condition"), max_length=4, choices=Condition.choices, default=Condition.NEW)
    issued_on = models.DateField(_("issued on"))
    issued_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="+")
    note = models.CharField(_("note"), max_length=200, blank=True)
    received_at = models.DateTimeField(_("receipt confirmed"), null=True, blank=True)
    returned_on = models.DateField(_("returned on"), null=True, blank=True)
    returned_to = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.PROTECT, null=True, blank=True, related_name="+"
    )

    class Meta:
        ordering = ["returned_on", "-issued_on", "-id"]


class Resignation(BranchOwnedModel):
    """R51: a resignation sent from the staff app (one month's notice, agreement term 20). The office accepts it —
    which records the leaving on the last working day — or it is withdrawn."""

    class Status(models.TextChoices):
        PENDING = "pending", _("Waiting")
        ACCEPTED = "accepted", _("Accepted")
        WITHDRAWN = "withdrawn", _("Withdrawn")
        DECLINED = "declined", _("Not accepted")

    employee = models.ForeignKey(Employee, on_delete=models.CASCADE, related_name="resignations")
    last_day = models.DateField(_("last working day asked for"))
    reason = models.TextField(_("reason"), max_length=1000)
    status = models.CharField(max_length=10, choices=Status.choices, default=Status.PENDING, db_index=True)
    sent_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="+")
    decided_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.PROTECT, null=True, blank=True, related_name="+"
    )
    decided_at = models.DateTimeField(null=True, blank=True)
    note = models.CharField(max_length=200, blank=True)

    class Meta:
        ordering = ["-created_at"]

    @property
    def notice_days(self):
        from django.utils import timezone

        return (self.last_day - timezone.localtime(self.created_at).date()).days


class StaffNotice(BranchOwnedModel):
    """R74: a message for one staff member in the staff app — shown as a banner on Today and as a phone notification.
    The Android app asks for new ones every 15 minutes in the background (lead's choice, 15 Dec 2026: no Firebase)."""

    employee = models.ForeignKey(Employee, on_delete=models.CASCADE, related_name="notices")
    kind = models.CharField(max_length=20, default="substitute")
    date = models.DateField(help_text=_("The day it is about"))
    title = models.CharField(max_length=120)
    body = models.CharField(max_length=300)
    title_ur = models.CharField(max_length=120, blank=True)
    body_ur = models.CharField(max_length=300, blank=True)
    link = models.CharField(max_length=200, blank=True, help_text=_("R91: page shown by the banner's Details link"))
    delivered_at = models.DateTimeField(null=True, blank=True, help_text=_("Shown on the phone by the app"))
    seen_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ["-created_at"]
        indexes = [models.Index(fields=["employee", "seen_at"])]

    def __str__(self):
        return f"{self.employee}: {self.title}"

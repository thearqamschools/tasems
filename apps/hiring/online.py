"""The Teacher Application Form online (R51, project lead 8 Dec 2026: "online form: yes").

Each branch has its own link (and a QR code for posters and WhatsApp). A candidate fills a short form (R87, lead
21 Dec 2026: no post or campus, qualifications and jobs added one by one, the CV file attached); TASEMS saves the
person in the CV bank as a CV that "came by: Online", with education, experience and the CV file, and keeps the rest
of the answers with that CV. Nobody signs in. Protection against junk: a hidden field people do not fill, a minimum
time on the page, and at most a set number of online forms per branch per hour.
"""

import datetime as dt

from django import forms
from django.core import signing
from django.db import transaction
from django.utils import timezone
from django.utils.translation import gettext_lazy as _

from apps.organisation.models import Branch

from . import services as S
from .forms import MultipleFileField
from .models import LEVELS, SUBJECTS, Candidate, CandidateCV, CVFile, Education, Experience, OnlineApplication, Post

SALT = "tasems.hiring.online-form"
PER_HOUR = 30  # online forms per branch per hour; more are asked to try later
MIN_SECONDS = 20  # a person needs more than this to fill the form
# R87 (lead, 21 Dec 2026): the level of each qualification, lowest first (the order picks the highest one)
DEGREES = [
    ("matric", _("Matric")),
    ("inter", _("Intermediate")),
    ("bachelor", _("Bachelor / BS")),
    ("master", _("Master / MS")),
    ("mphil", _("M.Phil / PhD")),
    ("other", _("Other")),
]
RANK = {key: i for i, (key, _label) in enumerate(DEGREES) if key != "other"}
MARITAL = [("single", _("Single")), ("married", _("Married")), ("other", _("Other"))]
# R87: qualifications and jobs are added one by one ("+ Add"); the page holds this many boxes, the rest stay hidden
EDUCATION_ROWS = 6
EXPERIENCE_ROWS = 6
MAX_CV_FILES = 5
POST_NAME = "Teacher"  # R87: the form has no "Post applied for"; the office can change the post on the CV


def token_for(branch):
    return signing.dumps(branch.pk, salt=SALT, compress=True)


def branch_from(token):
    try:
        pk = signing.loads(token, salt=SALT)
    except signing.BadSignature:
        return None
    return Branch.objects.filter(pk=pk).first()


def started_stamp():
    return signing.dumps(timezone.now().timestamp(), salt=SALT + ".t")


def seconds_since(stamp):
    try:
        return timezone.now().timestamp() - float(signing.loads(stamp, salt=SALT + ".t", max_age=6 * 3600))
    except (signing.BadSignature, TypeError, ValueError):
        return None


def too_many(branch):
    since = timezone.now() - dt.timedelta(hours=1)
    return (
        CandidateCV.objects.filter(branch=branch, channel=CandidateCV.Channel.ONLINE, created_at__gte=since).count()
        >= PER_HOUR
    )


def _text(label, required=False, max_length=150, **attrs):
    return forms.CharField(label=label, required=required, max_length=max_length,
                           widget=forms.TextInput(attrs=attrs) if attrs else None)  # fmt: skip


def _area(label, required=False, rows=3, max_length=2000, **attrs):
    return forms.CharField(label=label, required=required, max_length=max_length,
                           widget=forms.Textarea(attrs={"rows": rows, **attrs}))  # fmt: skip


class OnlineForm(forms.Form):
    """The Teacher Application Form, simple and short (R87, lead 21 Dec 2026): personal information, qualifications
    with skills, experience, teaching preference, salary, references, the CV file and the declaration."""

    # hidden from people; a robot fills it
    website = forms.CharField(required=False, widget=forms.TextInput(attrs={"tabindex": "-1", "autocomplete": "off"}))
    started = forms.CharField(widget=forms.HiddenInput)

    # 1 Personal information (R87 order)
    full_name = _text(_("Name"), required=True, autocomplete="name")
    father_name = _text(_("Father's name"), required=True)
    cnic = _text(_("CNIC"), max_length=15, inputmode="numeric", placeholder="33100-0000000-0")
    date_of_birth = forms.DateField(label=_("Date of birth"), required=False,
                                    widget=forms.DateInput(attrs={"type": "date"}))  # fmt: skip
    gender = forms.ChoiceField(label=_("Gender"), choices=[("female", _("Female")), ("male", _("Male"))],
                               widget=forms.RadioSelect)  # fmt: skip
    mobile = _text(_("Phone 1"), required=True, max_length=20, inputmode="tel", autocomplete="tel",
                   placeholder="0300-1234567")  # fmt: skip
    phone2 = _text(_("Phone 2"), max_length=20, inputmode="tel")
    email = forms.EmailField(label=_("Email address"), required=False,
                             widget=forms.EmailInput(attrs={"autocomplete": "email"}))  # fmt: skip
    marital_status = forms.ChoiceField(label=_("Marital status"), choices=MARITAL, required=False,
                                       widget=forms.RadioSelect)  # fmt: skip
    address = _area(_("Current address"), required=True, rows=2, max_length=250)
    # 2 Qualification, Skills & Certifications (the qualification boxes are added in __init__)
    skills = _area(_("Skills & Certifications"), placeholder=_("e.g. MS Office, B.Ed, Tajweed course"))
    # 4 Teaching preference
    subjects = forms.MultipleChoiceField(label=_("Subjects you can teach"), choices=SUBJECTS, required=False,
                                         widget=forms.CheckboxSelectMultiple)  # fmt: skip
    levels = forms.MultipleChoiceField(label=_("Class levels"), choices=LEVELS, required=False,
                                       widget=forms.CheckboxSelectMultiple)  # fmt: skip
    # 5 Salary
    previous_salary = forms.IntegerField(label=_("Previous salary (Rs)"), required=False, min_value=0,
                                         max_value=10_000_000)  # fmt: skip
    expected_salary = forms.IntegerField(label=_("Expected salary (Rs)"), required=False, min_value=0,
                                         max_value=10_000_000)  # fmt: skip
    # 7 Attach your CV (required)
    cv_files = MultipleFileField(label=_("Attach your CV"), required=True,
                                 help_text=_("PDF or photos of your CV, up to 8 MB each"))  # fmt: skip
    declaration = forms.BooleanField(
        label=_("I confirm that the information given in this form is true and complete. I understand that any false "
                "information may lead to my application being rejected, or to my appointment being cancelled later.")
    )  # fmt: skip

    def __init__(self, *args, branch, **kwargs):
        super().__init__(*args, **kwargs)
        self.branch = branch
        if not self.is_bound:
            self.initial["started"] = started_stamp()
        for i in range(EDUCATION_ROWS):
            self.fields[f"edu{i}_level"] = forms.ChoiceField(label=_("Level"), required=False,
                                                             choices=[("", _("— choose —")), *DEGREES])  # fmt: skip
            self.fields[f"edu{i}_institute"] = _text(_("Institution"))
            self.fields[f"edu{i}_subjects"] = _text(_("Subjects"), max_length=100, placeholder=_("e.g. Physics, Maths"))
            self.fields[f"edu{i}_grade"] = _text(_("CGPA / Grade / Marks"), max_length=40)
            self.fields[f"edu{i}_year"] = forms.IntegerField(
                label=_("Completion year"), required=False, min_value=1950, max_value=2100,
                widget=forms.NumberInput(attrs={"inputmode": "numeric", "placeholder": _("e.g. 2024")}),
            )  # fmt: skip
        for i in range(EXPERIENCE_ROWS):
            self.fields[f"exp{i}_institution"] = _text(_("Institution"))
            self.fields[f"exp{i}_position"] = _text(_("Position"), max_length=100)
            self.fields[f"exp{i}_years"] = forms.DecimalField(label=_("Years"), required=False, min_value=0,
                                                              max_value=60, decimal_places=1)  # fmt: skip
            self.fields[f"exp{i}_subjects"] = _text(_("Subjects taught"))
        for i in range(2):
            for part, label in (("name", _("Name")), ("designation", _("Designation")),
                                ("institution", _("Institution")), ("contact", _("Contact"))):  # fmt: skip
                self.fields[f"ref{i}_{part}"] = _text(label, max_length=100)

    def clean_mobile(self):
        value = self.cleaned_data["mobile"]
        if len(S.digits(value)) < 10:
            raise forms.ValidationError(_("Write the full mobile number, e.g. 0300-1234567."))
        return value

    def clean_cnic(self):
        value = self.cleaned_data["cnic"]
        if value and len(S.digits(value)) != 13:
            raise forms.ValidationError(_("A CNIC has 13 digits."))
        return value

    def clean_cv_files(self):
        files = self.cleaned_data["cv_files"]
        if not files:
            raise forms.ValidationError(_("Attach your CV (a PDF or photos of it)."))
        if len(files) > MAX_CV_FILES:
            raise forms.ValidationError(_("Attach at most %(n)s files.") % {"n": MAX_CV_FILES})
        return files

    def clean(self):
        d = super().clean()
        for i in range(EDUCATION_ROWS):
            filled = any(str(d.get(f"edu{i}_{p}") or "").strip() for p in ("institute", "subjects", "grade", "year"))
            if filled and not d.get(f"edu{i}_level"):
                self.add_error(f"edu{i}_level", _("Choose the level."))
        return d

    # --- helpers for the template: the boxes (a box with something in it, or with an error, is shown) ---
    def _boxes(self, prefix, parts, rows):
        out = []
        for i in range(rows):
            fields = [self[f"{prefix}{i}_{p}"] for p in parts]
            used = any(str(f.value() or "").strip() for f in fields) or any(f.errors for f in fields)
            out.append({"n": i + 1, "fields": fields, "used": used})
        return out

    def education_rows(self):
        return self._boxes("edu", ("level", "institute", "subjects", "grade", "year"), EDUCATION_ROWS)

    def experience_rows(self):
        return self._boxes("exp", ("institution", "position", "years", "subjects"), EXPERIENCE_ROWS)

    def reference_rows(self):
        return [[self[f"ref{i}_{p}"] for p in ("name", "designation", "institution", "contact")] for i in range(2)]

    def is_robot(self):
        if self.data.get("website"):
            return True
        seconds = seconds_since(self.data.get("started"))
        return seconds is None or seconds < MIN_SECONDS


ANSWER_FIELDS = ["date_of_birth", "phone2", "marital_status", "skills", "previous_salary", "expected_salary"]


def online_user():
    """Who "entered" an online CV: a TASEMS account that cannot sign in."""
    from django.contrib.auth import get_user_model

    user, created = get_user_model().objects.get_or_create(
        username="online-form", defaults={"first_name": "Online form", "is_active": False}
    )
    if created:
        user.set_unusable_password()
        user.save(update_fields=["password"])
    return user


def teacher_post():
    """R87: online CVs come in as Teacher (the Teacher Application Form); the office changes the post if needed."""
    return (
        Post.objects.filter(name__iexact=POST_NAME).first()
        or Post.objects.filter(is_active=True, is_teaching=True).order_by("id").first()
        or Post.objects.order_by("id").first()
    )


@transaction.atomic
def save(form):
    """The candidate (or the person already in the CV bank with this mobile / CNIC), a new CV "came by: Online",
    education, experience and the other answers. Returns the CV."""
    d, branch, today = form.cleaned_data, form.branch, timezone.localdate()
    user = online_user()
    labels = dict(DEGREES)
    education, ranked = [], []
    for i in range(EDUCATION_ROWS):
        level = d[f"edu{i}_level"]
        if not level:
            continue
        institute, subjects = d[f"edu{i}_institute"].strip(), d[f"edu{i}_subjects"].strip()
        grade, year = d[f"edu{i}_grade"].strip(), d[f"edu{i}_year"]
        degree = f"{labels[level]} {subjects}".strip() + (f" ({grade})" if grade else "")
        education.append(Education(branch=branch, degree=degree[:120], institute=institute, year=year))
        ranked.append((RANK.get(level, -1), year or 0, degree))
    experience = [
        Experience(
            branch=branch,
            organisation=d[f"exp{i}_institution"].strip(),
            post=d[f"exp{i}_position"].strip(),
            years=d[f"exp{i}_years"],
        )  # fmt: skip
        for i in range(EXPERIENCE_ROWS)
        if d[f"exp{i}_institution"].strip()
    ]
    highest = max(ranked)[2] if ranked else ""  # the highest level; the later year when two are the same
    years = sum((e.years or 0) for e in experience) or None
    candidate = S.find_same_person(branch, d["mobile"], d["cnic"])
    if candidate is None:  # a new person: everything from the form
        candidate = Candidate(branch=branch, created_by=user, post=teacher_post())
        for field in ("full_name", "father_name", "gender", "mobile", "cnic", "email", "subjects", "levels"):
            setattr(candidate, field, d[field])
        candidate.address, candidate.qualification = d["address"][:250], highest[:120]
        candidate.experience_years = years
    else:  # already in the CV bank (same mobile or CNIC): the office's record is kept; empty details are filled in
        candidate.binned_at = None  # a person in the Bin who applies again comes back to the CV bank
        for field in ("email", "cnic", "father_name", "qualification"):
            if not getattr(candidate, field):
                setattr(candidate, field, {"qualification": highest[:120]}.get(field, d.get(field)) or "")
        candidate.subjects = sorted(set(candidate.subjects or []) | set(d["subjects"]))
        candidate.levels = sorted(set(candidate.levels or []) | set(d["levels"]))
        if candidate.experience_years is None:
            candidate.experience_years = years
        # R93-2 (lead, 22 Dec 2026 "kr do"): a new online CV of a known person goes back to "New (not checked)", so
        # the office looks at it again; the earlier mark is kept in the reason so nothing is lost.
        if candidate.relevance != Candidate.Relevance.UNCHECKED:
            earlier = _("Earlier: %(mark)s") % {"mark": candidate.get_relevance_display()}
            note = f"{earlier}. {candidate.relevance_note}" if candidate.relevance_note else earlier
            candidate.relevance, candidate.relevance_note = Candidate.Relevance.UNCHECKED, note[:200]
    candidate.salary_asked = d["expected_salary"] or candidate.salary_asked
    candidate.last_received_on = today
    candidate.save()
    have_degrees = {e.lower() for e in candidate.education.values_list("degree", flat=True)}
    for item in education:
        if item.degree.lower() not in have_degrees:
            item.candidate = candidate
            item.save()
    have_places = {e.lower() for e in candidate.experience.values_list("organisation", flat=True)}
    for item in experience:
        if item.organisation.lower() not in have_places:
            item.candidate = candidate
            item.save()
    S.refresh_status(candidate)
    cv = CandidateCV.objects.create(
        branch=branch, candidate=candidate, received_on=today, channel=CandidateCV.Channel.ONLINE, post=candidate.post,
        note=_("Online application form")[:200], entered_by=user,
    )  # fmt: skip
    for f in d["cv_files"]:
        CVFile.objects.create(branch=branch, cv=cv, file=f, original_name=f.name[:150])
    answers = {f: (d[f].isoformat() if isinstance(d[f], dt.date) else d[f]) for f in ANSWER_FIELDS}
    answers["references"] = [
        {p: d[f"ref{i}_{p}"].strip() for p in ("name", "designation", "institution", "contact")}
        for i in range(2)
        if d[f"ref{i}_name"].strip()
    ]
    answers["experience_subjects"] = [d[f"exp{i}_subjects"].strip() for i in range(EXPERIENCE_ROWS)
                                      if d[f"exp{i}_institution"].strip()]  # fmt: skip
    OnlineApplication.objects.create(branch=branch, cv=cv, answers=answers, declared_at=timezone.now())
    return cv

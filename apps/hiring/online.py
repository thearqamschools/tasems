"""The Teacher Application Form online (R51, project lead 8 Dec 2026: "online form: yes").

Each branch has its own link (and a QR code for posters and WhatsApp). A candidate fills the same questions as the paper
form; TASEMS saves the person in the CV bank as a CV that "came by: Online", with education and experience, and keeps
the rest of the answers with that CV. Nobody signs in. Protection against junk: a hidden field people do not fill, a
minimum time on the page, and at most a set number of online forms per branch per hour.
"""

import datetime as dt

from django import forms
from django.core import signing
from django.db import transaction
from django.utils import timezone
from django.utils.translation import gettext_lazy as _

from apps.organisation.models import Branch, Campus

from . import services as S
from .models import LEVELS, SUBJECTS, Candidate, CandidateCV, Education, Experience, OnlineApplication, Post

SALT = "tasems.hiring.online-form"
PER_HOUR = 30  # online forms per branch per hour; more are asked to try later
MIN_SECONDS = 20  # a person needs more than this to fill the form
DEGREES = [
    ("matric", _("Matriculation")),
    ("inter", _("Intermediate")),
    ("bachelor", _("Bachelor / BS")),
    ("master", _("Master / MS")),
    ("other", _("Others")),
]
MARITAL = [("single", _("Single")), ("married", _("Married")), ("other", _("Other"))]
EXPERIENCE_ROWS = 3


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
    """The paper Teacher Application Form's questions, in the lead's order (8 Dec 2026)."""

    # hidden from people; a robot fills it
    website = forms.CharField(required=False, widget=forms.TextInput(attrs={"tabindex": "-1", "autocomplete": "off"}))
    started = forms.CharField(widget=forms.HiddenInput)

    post = forms.ModelChoiceField(label=_("Post applied for"), queryset=Post.objects.none())
    campus = forms.ModelChoiceField(label=_("Campus"), queryset=Campus.objects.none(), required=False)
    # 1 Personal information
    full_name = _text(_("Name"), required=True, autocomplete="name")
    father_name = _text(_("Father's name"), required=True)
    spouse_name = _text(_("Spouse's name (if married)"))
    gender = forms.ChoiceField(label=_("Gender"), choices=[("female", _("Female")), ("male", _("Male"))],
                               widget=forms.RadioSelect)  # fmt: skip
    cnic = _text(_("CNIC"), max_length=15, inputmode="numeric", placeholder="33100-0000000-0")
    date_of_birth = forms.DateField(label=_("Date of birth"), required=False,
                                    widget=forms.DateInput(attrs={"type": "date"}))  # fmt: skip
    mobile = _text(_("Phone 1"), required=True, max_length=20, inputmode="tel", autocomplete="tel")
    phone2 = _text(_("Phone 2 / Mobile 2"), max_length=20, inputmode="tel")
    guardian_phone = _text(_("Father's / spouse's phone"), max_length=20, inputmode="tel")
    email = forms.EmailField(label=_("Email address"), required=False)
    marital_status = forms.ChoiceField(label=_("Marital status"), choices=MARITAL, required=False,
                                       widget=forms.RadioSelect)  # fmt: skip
    children = _text(_("Children (number and ages)"), max_length=100)
    address = _area(_("Current address"), required=True, rows=2, max_length=250)
    # 3 Skills and certifications
    skills = _area(_("Additional skills, training or certificates relevant to teaching"))
    # 5 Teaching preference
    subjects = forms.MultipleChoiceField(label=_("Subjects you can teach"), choices=SUBJECTS, required=False,
                                         widget=forms.CheckboxSelectMultiple)  # fmt: skip
    levels = forms.MultipleChoiceField(label=_("Preferred class levels"), choices=LEVELS, required=False,
                                       widget=forms.CheckboxSelectMultiple)  # fmt: skip
    # 6 Salary
    previous_salary = forms.IntegerField(label=_("Previous salary (Rs)"), required=False, min_value=0,
                                         max_value=10_000_000)  # fmt: skip
    expected_salary = forms.IntegerField(label=_("Expected salary (Rs)"), required=False, min_value=0,
                                         max_value=10_000_000)  # fmt: skip
    # 8 Other questions
    travel = _area(_("How do you travel to school each day?"), rows=2, max_length=300)
    motivation = _area(_("What motivated you to choose this institution for your teaching career?"))
    social_media = _area(
        _("What activities do you engage in on social media? Please share your social media accounts."),
        rows=2, max_length=500,
    )  # fmt: skip
    strengths = _area(_("What are your key strengths and areas for improvement?"))
    # 9 Essay
    essay_en = _area(_("My Self (in English)"), required=True, rows=6, max_length=4000)
    essay_ur = _area(_("میرا تعارف (in Urdu)"), required=True, rows=6, max_length=4000, dir="rtl", lang="ur")
    declaration = forms.BooleanField(
        label=_("I confirm that the information given in this form is true and complete. I understand that any false "
                "information may lead to my application being rejected, or to my appointment being cancelled later.")
    )  # fmt: skip

    def __init__(self, *args, branch, **kwargs):
        super().__init__(*args, **kwargs)
        self.branch = branch
        self.fields["post"].queryset = Post.objects.filter(is_active=True)
        self.fields["campus"].queryset = Campus.objects.filter(branch=branch, is_active=True)
        self.fields["campus"].empty_label = _("Any campus")
        if not self.is_bound:
            self.initial["started"] = started_stamp()
        for key, _label in DEGREES:
            self.fields[f"edu_{key}_institute"] = _text(_("Institution"))
            self.fields[f"edu_{key}_subject"] = _text(_("Subject"), max_length=100)
            self.fields[f"edu_{key}_grade"] = _text(_("Grade / marks"), max_length=40)
            self.fields[f"edu_{key}_year"] = forms.IntegerField(label=_("Year"), required=False, min_value=1950,
                                                                max_value=2100)  # fmt: skip
        for i in range(EXPERIENCE_ROWS):
            self.fields[f"exp{i}_institution"] = _text(_("Institution name"))
            self.fields[f"exp{i}_position"] = _text(_("Position held"), max_length=100)
            self.fields[f"exp{i}_years"] = forms.DecimalField(label=_("Duration (years)"), required=False, min_value=0,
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

    # --- helpers for the template: the field groups ---
    def degree_rows(self):
        return [(label, [self[f"edu_{key}_{p}"] for p in ("institute", "subject", "grade", "year")])
                for key, label in DEGREES]  # fmt: skip

    def experience_rows(self):
        return [[self[f"exp{i}_{p}"] for p in ("institution", "position", "years", "subjects")]
                for i in range(EXPERIENCE_ROWS)]  # fmt: skip

    def reference_rows(self):
        return [[self[f"ref{i}_{p}"] for p in ("name", "designation", "institution", "contact")] for i in range(2)]

    def is_robot(self):
        if self.data.get("website"):
            return True
        seconds = seconds_since(self.data.get("started"))
        return seconds is None or seconds < MIN_SECONDS


ANSWER_FIELDS = [
    "spouse_name", "date_of_birth", "phone2", "guardian_phone", "marital_status", "children", "skills",
    "previous_salary", "expected_salary", "travel", "motivation", "social_media", "strengths", "essay_en", "essay_ur",
]  # fmt: skip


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


@transaction.atomic
def save(form):
    """The candidate (or the person already in the CV bank with this mobile / CNIC), a new CV "came by: Online",
    education, experience and the other answers. Returns the CV."""
    d, branch, today = form.cleaned_data, form.branch, timezone.localdate()
    user = online_user()
    education = []
    for key, label in DEGREES:
        institute, subject = d[f"edu_{key}_institute"].strip(), d[f"edu_{key}_subject"].strip()
        grade, year = d[f"edu_{key}_grade"].strip(), d[f"edu_{key}_year"]
        if institute or subject or grade or year:
            degree = f"{label} {subject}".strip() + (f" ({grade})" if grade else "")
            education.append(Education(branch=branch, degree=degree[:120], institute=institute, year=year))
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
    highest = next((e.degree for e in reversed(education) if e.degree), "")
    years = sum((e.years or 0) for e in experience) or None
    candidate = S.find_same_person(branch, d["mobile"], d["cnic"])
    if candidate is None:  # a new person: everything from the form
        candidate = Candidate(branch=branch, created_by=user)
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
    candidate.post, candidate.campus = d["post"], d["campus"] or candidate.campus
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
        branch=branch, candidate=candidate, received_on=today, channel=CandidateCV.Channel.ONLINE, post=d["post"],
        note=_("Online application form")[:200], entered_by=user,
    )  # fmt: skip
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

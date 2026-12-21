"""Round 51 (project lead, 8 Dec 2026): hiring and joining — the terms accepted in the app with a Ref. No., the
agreement and the clearance form printed from TASEMS, items issued and "Items with me", probation confirm / extend,
resignation from the app, the Demo and Interview Evaluation (10 × 5 = 50, with its rule) and the online
application form."""

import datetime as dt
import time

import pytest
from django.utils import timezone

from apps.accounts.models import Scope
from apps.hiring import online as O
from apps.hiring.models import (
    MARKS,
    Application,
    Candidate,
    CandidateCV,
    InterviewSheet,
    OnlineApplication,
    Post,
    Vacancy,
)
from apps.hr import joining as J
from apps.hr.models import Agreement, ItemIssue, Resignation

from .test_exam_documents import exam_setup  # noqa: F401 (fixture)
from .test_rls import app_role  # noqa: F401 (fixture)
from .test_round25 import app, sign_in  # noqa: F401 (fixture)
from .test_round52 import office, office_client  # noqa: F401 (fixture)

pytestmark = pytest.mark.django_db


def test_terms_accepted_in_the_app_with_ref_no_and_agreement_pdf(app, client, office):  # noqa: F811
    teacher = app["teacher"]
    sign_in(client)
    page = client.get("/staff-app/about/terms/").content.decode()
    assert "Terms and conditions" in page and "I accept" in page
    client.post("/staff-app/about/terms/", {})  # no tick: nothing saved
    assert not Agreement.objects.filter(employee=teacher, accepted_at__isnull=False).exists()
    client.post("/staff-app/about/terms/", {"accept": "yes"})
    a = Agreement.objects.get(employee=teacher)
    assert a.accepted_at and a.ref_no == f"AGR-{timezone.localdate().year}-{a.pk:05d}"
    assert a.ref_no in client.get("/staff-app/about/terms/").content.decode()
    pdf = office.get(f"/staff/{teacher.id}/agreement.pdf")
    assert pdf.status_code == 200 and pdf["Content-Type"] == "application/pdf"
    a.refresh_from_db()
    assert a.printed_at is not None
    assert client.get(f"/staff/{teacher.id}/agreement.pdf").status_code in (302, 403)


def test_items_issued_confirmed_returned_and_clearance(app, client, office):  # noqa: F811
    teacher = app["teacher"]
    office.post(f"/staff/{teacher.id}/joining/", {"action": "issue", "name": "Board markers", "quantity": "3"})
    office.post(f"/staff/{teacher.id}/joining/", {"action": "issue", "name": "Cabinet keys", "condition": "used"})
    markers, keys = ItemIssue.objects.filter(employee=teacher).order_by("id")
    assert markers.quantity == 3 and keys.condition == "used" and markers.issued_by is not None
    sign_in(client)  # R55: "Items with me" is hidden in the app for now
    assert client.get("/staff-app/about/items/").status_code == 302
    assert "Items with me" not in client.get("/staff-app/about/").content.decode()
    office.post(f"/staff/{teacher.id}/joining/", {"action": "return", "id": keys.id})
    keys.refresh_from_db()
    assert keys.returned_on == timezone.localdate()
    assert [i.name for i in J.items_with(teacher)] == ["Board markers"]
    pdf = office.get(f"/staff/{teacher.id}/clearance.pdf")
    assert pdf.status_code == 200 and pdf["Content-Type"] == "application/pdf"


def test_probation_due_confirm_and_extend(app, office):  # noqa: F811
    teacher = app["teacher"]
    today = timezone.localdate()
    teacher.joined_on = J.add_months(today, -4)
    teacher.save()
    assert J.is_due(teacher) and teacher in J.probation_due(teacher.branch_id)
    home = office.get("/").content.decode()
    assert "probation review" in home
    office.post(f"/staff/{teacher.id}/joining/", {"action": "extend"})
    teacher.refresh_from_db()
    assert teacher.probation_review_on > today and not J.is_due(teacher)
    office.post(f"/staff/{teacher.id}/joining/", {"action": "confirm"})
    teacher.refresh_from_db()
    assert teacher.confirmed_on == today
    # staff whose review passed long before R51 are not listed
    teacher.confirmed_on, teacher.probation_review_on, teacher.joined_on = None, None, dt.date(2020, 1, 1)
    teacher.save()
    assert not J.is_due(teacher)
    assert J.add_months(dt.date(2026, 1, 31), 1) == dt.date(2026, 2, 28)


def test_resignation_from_the_app_and_office_accepts(app, client, office):  # noqa: F811
    teacher = app["teacher"]
    sign_in(client)
    last = (timezone.localdate() + dt.timedelta(days=30)).isoformat()
    bad = client.post("/staff-app/about/resign/", {"last_day": last, "reason": ""}).content.decode()
    assert "Write the reason." in bad
    client.post("/staff-app/about/resign/", {"last_day": last, "reason": "Moving to Lahore"})
    res = Resignation.objects.get(employee=teacher)
    assert (
        res.status == "pending" and res.notice_days == (res.last_day - timezone.localtime(res.created_at).date()).days
    )
    assert "Moving to Lahore" in office.get("/staff/changes/").content.decode()
    r = office.post("/staff/changes/", {"type": "resignation", "id": res.id, "decision": "approve"})
    assert r.status_code == 302 and f"resignation={res.id}" in r["Location"]
    res.refresh_from_db()
    assert res.status == "accepted"
    assert last in office.get(r["Location"]).content.decode()


@pytest.fixture
def hire(app, make_user):  # noqa: F811
    branch = app["branch"]
    director = make_user("branch_owner", Scope.BRANCH, branch)
    post = Post.objects.get(name="Teacher")
    c = Candidate.objects.create(branch=branch, full_name="Sana", post=post, mobile="03001234500",
                                 last_received_on=timezone.localdate(), created_by=director)  # fmt: skip
    v = Vacancy.objects.create(branch=branch, post=post, created_by=director)
    a = Application.objects.create(branch=branch, vacancy=v, candidate=c, updated_by=director, stage="interview")
    return {"client": office_client(director), "app": a, "branch": branch, "post": post}


def scores(**kw):
    return {f: str(kw.get(f, 3)) for f, _h, _m in MARKS}


def test_evaluation_10_criteria_and_rule(hire):
    client, a = hire["client"], hire["app"]
    base = {"held_on": "2026-12-08", "interviewers": "Principal", "decision": "waiting"}
    page = client.get(f"/hiring/sheet/{a.id}/").content.decode()
    assert "Demo and interview evaluation" in page and "Knowledge of the topic and subject" in page
    # all Average = 30 → Conditional, which needs the training written
    bad = client.post(f"/hiring/sheet/{a.id}/", {**base, **scores()}).content.decode()
    assert "write the training needed" in bad
    client.post(f"/hiring/sheet/{a.id}/", {**base, **scores(), "training": "Classroom management"})
    s = InterviewSheet.objects.get()
    assert s.total == 30 and s.result == "conditional" and s.OUT_OF == 50
    client.post(f"/hiring/sheet/{a.id}/", {**base, **scores(**dict.fromkeys([f for f, _h, _m in MARKS], 4))})
    s.refresh_from_db()
    assert s.total == 40 and s.result == "recommended"
    fives = {**dict.fromkeys([f for f, _h, _m in MARKS], 5), "c_values": 1}
    client.post(f"/hiring/sheet/{a.id}/", {**base, **scores(**fives)})
    s.refresh_from_db()
    assert s.total == 46 and s.result == "not_recommended"  # criterion 9 Poor
    s2 = InterviewSheet(c_knowledge=None, subject_knowledge=8, teaching=7)  # a first-version sheet
    assert s2.is_legacy and s2.total == 15 and s2.result is None


def cv_pdf(name="cv.pdf"):
    from django.core.files.uploadedfile import SimpleUploadedFile

    return SimpleUploadedFile(name, b"%PDF-1.4 test cv", content_type="application/pdf")


def online_data(post=None, **extra):
    """The online form as R87 (21 Dec 2026) left it: no post or campus, boxes for qualifications and jobs, a CV file."""
    data = {
        "started": O.signing.dumps(time.time() - 120, salt=O.SALT + ".t"), "website": "",
        "full_name": "Hina Tariq", "father_name": "Tariq Mahmood", "gender": "female", "mobile": "0301-7654321",
        "cnic": "33100-1234567-2", "address": "Samanabad", "subjects": ["english"], "levels": ["primary"],
        "edu0_level": "bachelor", "edu0_institute": "GCUF", "edu0_subjects": "English", "edu0_year": "2020",
        "exp0_institution": "City School", "exp0_position": "Teacher", "exp0_years": "2", "exp0_subjects": "English",
        "ref0_name": "Ms. Amna", "ref0_contact": "0300-0000000", "expected_salary": "30000",
        "skills": "MS Office, B.Ed", "declaration": "on", "cv_files": cv_pdf(),
    }  # fmt: skip
    data.update(extra)
    return data


def test_online_application_form(hire, client):
    branch, post = hire["branch"], hire["post"]
    token = O.token_for(branch)
    assert client.get("/apply/nonsense/").status_code == 404
    page = client.get(f"/apply/{token}/").content.decode()
    assert "Teacher Application Form" in page and "Attach your CV" in page
    assert "Received" not in client.post(f"/apply/{token}/", online_data(post, declaration="")).content.decode()
    done = client.post(f"/apply/{token}/", online_data(post)).content.decode()
    assert "your application has been received" in done
    c = Candidate.objects.get(full_name="Hina Tariq")
    cv = c.cvs.get()
    assert cv.channel == CandidateCV.Channel.ONLINE and cv.number and c.relevance == "unchecked"
    assert c.post.name == "Teacher" and cv.post == c.post and cv.files.count() == 1
    assert c.education.get().degree.startswith("Bachelor / BS English") and c.experience.get().years == 2
    assert c.salary_asked == 30000 and cv.entered_by.username == "online-form" and not cv.entered_by.is_active
    o = OnlineApplication.objects.get()
    assert o.answers["references"][0]["name"] == "Ms. Amna" and o.answers["skills"] == "MS Office, B.Ed"
    # a robot (hidden field filled or too fast) gets the thank-you page but nothing is saved
    client.post(f"/apply/{token}/", online_data(post, website="spam", full_name="Bot"))
    fast = online_data(post, full_name="Fast", mobile="0302-1111111")
    fast["started"] = O.started_stamp()
    client.post(f"/apply/{token}/", fast)
    assert not Candidate.objects.filter(full_name__in=["Bot", "Fast"]).exists()
    # the same person again: one record, a second CV
    client.post(f"/apply/{token}/", online_data(post, full_name="Hina T."))
    c.refresh_from_db()
    assert c.full_name == "Hina Tariq" and c.cvs.count() == 2
    office_page = hire["client"].get("/hiring/online-form/").content.decode()
    # the token carries the second it was made, so compare the branch it opens, not the text
    import re

    from apps.hiring import online as online_form

    shown = re.search(r"/apply/([\w:-]+)/", office_page).group(1)
    assert online_form.branch_from(shown) == online_form.branch_from(token)
    assert "<svg" in office_page and "Hina Tariq" in office_page
    answers = hire["client"].get(f"/hiring/{c.id}/").content.decode()
    assert "Ms. Amna" in answers and "MS Office, B.Ed" in answers


def test_item_issuance_form_pdf(app, client, office, monkeypatch):  # noqa: F811
    """R53: the Teacher's Item Issuance Form — items given are filled in once, the usual ones not given follow."""
    from django.template import loader

    teacher = app["teacher"]
    office.post(f"/staff/{teacher.id}/joining/", {"action": "issue", "name": "Board markers", "quantity": "3"})
    seen = {}
    real = loader.render_to_string

    def capture(template, context=None, request=None):
        seen["html"] = real(template, context, request=request)
        return seen["html"]

    monkeypatch.setattr(loader, "render_to_string", capture)
    pdf = office.get(f"/staff/{teacher.id}/item-issuance.pdf")
    assert pdf.status_code == 200 and pdf["Content-Type"] == "application/pdf"
    html = seen["html"]
    assert "Item Issuance Form" in html and teacher.full_name in html
    assert html.count("Board markers") == 1  # given, so not repeated among the usual items
    assert client.get(f"/staff/{teacher.id}/item-issuance.pdf").status_code in (302, 403)

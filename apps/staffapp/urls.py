from django.urls import path

from . import views, views_r77

app_name = "staffapp"

urlpatterns = [
    path("", views.home, name="home"),
    path("sign-in/", views.login_view, name="login"),
    path("sign-out/", views.logout_view, name="logout"),
    path("attendance/", views.attendance, name="attendance"),
    path("leave/", views.leave, name="leave"),
    path("leave/apply/", views.leave_apply, name="leave_apply"),
    path("leave/days/", views.leave_days, name="leave_days"),
    path("leave/<int:leave_id>/withdraw/", views.leave_withdraw, name="leave_withdraw"),
    path("classes/", views.classes, name="classes"),
    path("tests/", views_r77.tests, name="tests"),  # R77: class tests
    path("tests/<int:test_id>/", views_r77.test_marks, name="test_marks"),
    path("tests/<int:test_id>/result/", views_r77.test_result, name="test_result"),
    path("tests/<int:test_id>/sheet.<str:fmt>", views_r77.test_sheet, name="test_sheet"),
    path("notes/", views_r77.notes, name="notes"),  # R77: student notes
    path("notes/new/", views_r77.note_add, name="note_add"),
    path("about/", views.about, name="about"),
    path("about/change/", views.about_change, name="about_change"),
    path("about/withdraw/", views.about_withdraw, name="about_withdraw"),
    path("about/documents/", views.documents, name="documents"),
    path("about/documents/<int:doc_id>/", views.document_file, name="document_file"),
    path("about/terms/", views.terms, name="terms"),
    path("about/items/", views.items, name="items"),
    path("about/salary/", views.salary, name="salary"),  # R49: my salary history; R91: "Payroll"
    path("about/salary/<int:slip_id>/", views.salary_month, name="salary_month"),  # R91: one month's payslip
    path("about/resign/", views.resign, name="resign"),
    path("about/request/<int:request_id>/withdraw/", views.about_request_withdraw, name="about_request_withdraw"),
    path("about/<slug:kind>/", views.about_list, name="about_list"),
    path("about/<slug:kind>/request/<int:request_id>/", views.about_item, name="about_request"),
    path("about/<slug:kind>/request/<int:request_id>/document/", views.entry_document, name="request_document"),
    path("about/<slug:kind>/<int:item_id>/document/", views.entry_document, name="entry_document"),
    path("about/<slug:kind>/<int:item_id>/upload/", views.entry_upload, name="entry_upload"),  # R56
    path("about/<slug:kind>/request/<int:request_id>/upload/", views.entry_upload, name="request_upload"),
    path("about/<slug:kind>/add/", views.about_item, name="about_add"),
    path("about/<slug:kind>/<int:item_id>/", views.about_item, name="about_item"),
    path("about/<slug:kind>/<int:item_id>/remove/", views.about_item_remove, name="about_item_remove"),
    path("photo/", views.my_photo, name="photo"),
    path("password/", views.password, name="password"),
    path("download/", views.download, name="download"),
    path("register/<int:section_id>/", views.register, name="register"),
    path("register/<int:section_id>/done/", views_r77.register_done, name="register_done"),  # R79-7
    path("register/<int:section_id>/sheet.<str:fmt>", views_r77.register_sheet, name="register_sheet"),
    path("notices/new/", views.notices_new, name="notices_new"),  # R74: the app's 15-minute check
    path("notices/<int:notice_id>/seen/", views.notice_seen, name="notice_seen"),
    path("manifest.webmanifest", views.manifest, name="manifest"),
    path("sw.js", views.service_worker, name="sw"),
    path("offline/", views.offline, name="offline"),
]

from django.urls import path

from . import views

app_name = "staffapp"

urlpatterns = [
    path("", views.home, name="home"),
    path("sign-in/", views.login_view, name="login"),
    path("sign-out/", views.logout_view, name="logout"),
    path("attendance/", views.attendance, name="attendance"),
    path("leave/", views.leave, name="leave"),
    path("leave/apply/", views.leave_apply, name="leave_apply"),
    path("leave/<int:leave_id>/withdraw/", views.leave_withdraw, name="leave_withdraw"),
    path("classes/", views.classes, name="classes"),
    path("register/<int:section_id>/", views.register, name="register"),
    path("manifest.webmanifest", views.manifest, name="manifest"),
    path("sw.js", views.service_worker, name="sw"),
]

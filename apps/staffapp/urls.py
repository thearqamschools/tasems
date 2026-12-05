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
    path("about/", views.about, name="about"),
    path("about/change/", views.about_change, name="about_change"),
    path("about/withdraw/", views.about_withdraw, name="about_withdraw"),
    path("about/<slug:kind>/", views.about_list, name="about_list"),
    path("about/<slug:kind>/add/", views.about_item, name="about_add"),
    path("about/<slug:kind>/<int:item_id>/", views.about_item, name="about_item"),
    path("about/<slug:kind>/<int:item_id>/remove/", views.about_item_remove, name="about_item_remove"),
    path("photo/", views.my_photo, name="photo"),
    path("password/", views.password, name="password"),
    path("download/", views.download, name="download"),
    path("register/<int:section_id>/", views.register, name="register"),
    path("manifest.webmanifest", views.manifest, name="manifest"),
    path("sw.js", views.service_worker, name="sw"),
    path("offline/", views.offline, name="offline"),
]

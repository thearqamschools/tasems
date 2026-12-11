from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import include, path
from django.utils.translation import gettext_lazy as _

from apps.accounts.views import admin_login_redirect
from apps.core import views as core_views
from apps.hiring import views as hiring_views

admin.site.site_header = _("TASEMS setup")
admin.site.site_title = _("TASEMS setup")
admin.site.login = admin_login_redirect  # one sign-in (with two-step check) for the whole system

urlpatterns = [
    path("", core_views.home, name="home"),
    path("waiting/", core_views.waiting, name="waiting"),
    path("healthz", core_views.health, name="health"),
    path("branch/switch/", core_views.switch_branch, name="switch_branch"),
    path("design-system/", core_views.design_system, name="design_system"),
    path("delete/<slug:kind>/<int:pk>/", core_views.delete_record, name="delete_record"),
    path("setup/", include("apps.setup.urls")),
    path("accounts/", include("apps.accounts.urls")),
    path("students/", include("apps.people.urls")),
    path("attendance/", include("apps.attendance.urls")),
    path("diary/", include("apps.diary.urls")),
    path("exams/", include("apps.exams.urls")),
    path("fees/", include("apps.fees.urls")),
    path("expenses/", include("apps.accounting.urls")),
    path("reports/", include("apps.reports.urls")),
    path("print-jobs/", include("apps.jobs.urls")),
    path("academics/", include("apps.academics.urls")),
    path("notices/", include("apps.notices.urls")),
    path("payroll/", include("apps.payroll.urls")),
    path("inventory/", include("apps.inventory.urls")),
    path("events/", include("apps.events.urls")),
    path("hifz/", include("apps.hifz.urls")),
    path("attention/", include("apps.insights.urls")),
    path("staff/", include("apps.hr.urls")),
    path("hiring/", include("apps.hiring.urls")),
    path("apply/<str:token>/", hiring_views.apply_online, name="apply_online"),  # R51: public application form
    path("parents/", include("apps.parents.urls")),
    path("admissions/", include("apps.admissions.urls")),
    path("staff-app/", include("apps.staffapp.urls")),
    path("i18n/", include("django.conf.urls.i18n")),
    path("admin/", admin.site.urls),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)

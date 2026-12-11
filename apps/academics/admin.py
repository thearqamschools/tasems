from django.contrib import admin

from apps.core.admin_mixins import ScopedAdminMixin

from .models import ClassLevel, CurriculumSubject, Section, Subject


class CurriculumInline(admin.TabularInline):
    model = CurriculumSubject
    extra = 0


@admin.register(ClassLevel)
class ClassLevelAdmin(admin.ModelAdmin):
    list_display = ("name", "name_ur", "stage", "sort_order", "is_active")
    list_filter = ("stage",)
    inlines = [CurriculumInline]


@admin.register(Subject)
class SubjectAdmin(admin.ModelAdmin):
    list_display = ("name", "name_ur", "code", "is_rtl", "is_active")
    search_fields = ("name", "code")
    change_list_template = "admin/academics/subject/change_list.html"

    def changelist_view(self, request, extra_context=None):
        # R61 (lead, 11 Dec 2026): two copies of a subject are merged on Setup, not deleted here — say so on the list
        from django.urls import reverse

        from .merge import duplicates

        extra_context = {**(extra_context or {}), "merge_url": reverse("setup:merge_subjects")}
        extra_context["duplicate_names"] = [g[0].name for g in duplicates()]
        return super().changelist_view(request, extra_context)

    def get_deleted_objects(self, objs, request):
        out = super().get_deleted_objects(objs, request)
        if out[3]:  # protected: used by classes, timetable lines, papers … — point to the merge instead
            from django.contrib import messages
            from django.urls import reverse
            from django.utils.html import format_html
            from django.utils.translation import gettext as _

            messages.warning(
                request,
                format_html(
                    "{} <a href=\"{}\">{}</a>",
                    _("A subject that classes, the timetable or marks use cannot be deleted. If it is entered twice, "
                      "merge the two copies into one instead:"),
                    reverse("setup:merge_subjects"),
                    _("Merge duplicate subjects"),
                ),
            )  # fmt: skip
        return out


@admin.register(Section)
class SectionAdmin(ScopedAdminMixin, admin.ModelAdmin):
    list_display = ("__str__", "branch", "session", "class_teacher", "capacity", "is_active")
    list_filter = ("session", "class_level", "branch")
    autocomplete_fields = ("class_teacher",)

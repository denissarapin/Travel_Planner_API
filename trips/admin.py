from django.contrib import admin

from trips.models import ProjectPlace, TravelProject


class ProjectPlaceInline(admin.TabularInline):
    model = ProjectPlace
    extra = 0
    readonly_fields = [
        "external_id",
        "title",
    ]


@admin.register(TravelProject)
class TravelProjectAdmin(admin.ModelAdmin):
    list_display = ["id", "name", "start_date", "completed"]
    search_fields = ["name"]
    list_filter = ["completed"]
    inlines = [ProjectPlaceInline]


@admin.register(ProjectPlace)
class ProjectPlaceAdmin(admin.ModelAdmin):
    list_display = ["id", "project", "external_id", "title", "visited"]
    search_fields = ["title", "external_id"]
    list_filter = ["visited"]
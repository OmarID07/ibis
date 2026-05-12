from django.contrib import admin
from .models import Stream, Host, Show, Episode, Schedule, ContactMessage


@admin.register(Stream)
class StreamAdmin(admin.ModelAdmin):
    list_display = ("name", "stream_type", "country", "region", "genre", "display_order", "is_active", "listeners_count")
    list_filter = ("stream_type", "region", "country", "genre", "is_active")
    search_fields = ("name", "country", "city", "genre", "language")
    list_editable = ("is_active", "display_order")
    ordering = ("region", "country", "name")


@admin.register(Host)
class HostAdmin(admin.ModelAdmin):
    list_display = ("name", "role", "email", "is_active")
    list_filter = ("is_active",)
    search_fields = ("name", "role")


@admin.register(Show)
class ShowAdmin(admin.ModelAdmin):
    list_display = ("title", "category", "host", "is_active")
    list_filter = ("is_active", "category")
    search_fields = ("title", "category")


@admin.register(Episode)
class EpisodeAdmin(admin.ModelAdmin):
    list_display = ("title", "show", "air_date", "duration_minutes")
    list_filter = ("show",)
    search_fields = ("title", "show__title")


@admin.register(Schedule)
class ScheduleAdmin(admin.ModelAdmin):
    list_display = ("day_of_week", "start_time", "end_time", "show")
    list_filter = ("day_of_week",)


@admin.register(ContactMessage)
class ContactMessageAdmin(admin.ModelAdmin):
    list_display = ("name", "email", "phone", "created_at")
    search_fields = ("name", "email")

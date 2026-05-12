from django.contrib import admin
from .models import MapBookmark, MapMarker, AreaOfInterest


@admin.register(MapMarker)
class MapMarkerAdmin(admin.ModelAdmin):
    list_display  = ("title", "severity", "latitude", "longitude", "is_active", "created_by", "created_at")
    list_filter   = ("severity", "is_active", "created_at")
    search_fields = ("title", "description")
    list_editable = ("is_active",)


@admin.register(MapBookmark)
class MapBookmarkAdmin(admin.ModelAdmin):
    list_display  = ("name", "latitude", "longitude", "zoom_level", "layer", "created_by", "created_at")
    list_filter   = ("layer", "created_at")
    search_fields = ("name", "description")


@admin.register(AreaOfInterest)
class AreaOfInterestAdmin(admin.ModelAdmin):
    list_display  = ("name", "color", "opacity", "is_active", "created_by", "created_at")
    list_filter   = ("is_active", "created_at")
    search_fields = ("name", "description")

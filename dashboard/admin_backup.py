from django.contrib import admin
from django.utils.html import format_html
from .models import FIT, EventType, Location, Incident

@admin.register(FIT)
class FITAdmin(admin.ModelAdmin):
    list_display = ('name',)
    search_fields = ('name',)

@admin.register(EventType)
class EventTypeAdmin(admin.ModelAdmin):
    list_display = ('name',)
    search_fields = ('name',)

@admin.register(Location)
class LocationAdmin(admin.ModelAdmin):
    list_display = ('name', 'country', 'coordinates')
    search_fields = ('name', 'country')
    fields = ('name', 'country', 'coordinates')

@admin.register(Incident)
class IncidentAdmin(admin.ModelAdmin):
    list_display = ('event_type', 'fit', 'location', 'date', 'image_preview')
    list_filter = ('event_type', 'fit', 'location', 'date')
    search_fields = ('description',)
    date_hierarchy = 'date'
    fields = ('event_type', 'fit', 'location', 'date', 'description', 'image', 'image_preview')
    readonly_fields = ('image_preview',)

    def image_preview(self, obj):
        if obj.image:
            return format_html('<img src="{}" width="150" style="border-radius: 4px;" />', obj.image.url)
        return "No image"
    image_preview.short_description = 'Image Preview'

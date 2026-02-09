from django.contrib import admin
from django.utils.html import format_html
from .models import (
    Country, FIT, Location, EventType, Incident,
    IncidentComment, IncidentAttachment, ActivityLog,
    Report, SpatialAnalysis, TrackedPhone, PhoneLocationHistory,
    CCTVCamera, PhotoFinderSearch, PhotoFinderMatch
)

@admin.register(Country)
class CountryAdmin(admin.ModelAdmin):
    list_display = ['name', 'code', 'created_at']
    search_fields = ['name', 'code']
    list_filter = ['created_at']

@admin.register(FIT)
class FITAdmin(admin.ModelAdmin):
    list_display = ('name', 'created_at')
    search_fields = ('name',)
    list_filter = ['created_at']

@admin.register(EventType)
class EventTypeAdmin(admin.ModelAdmin):
    list_display = ('name', 'severity', 'color_code', 'created_at')
    search_fields = ('name',)
    list_filter = ['severity', 'created_at']

@admin.register(Location)
class LocationAdmin(admin.ModelAdmin):
    list_display = ('name', 'country', 'coordinates', 'created_by', 'created_at')
    search_fields = ('name', 'country__name', 'address')
    fields = ('name', 'country', 'coordinates', 'address', 'elevation', 'created_by')
    raw_id_fields = ['created_by']
    list_filter = ['country', 'created_at']

class IncidentCommentInline(admin.TabularInline):
    model = IncidentComment
    extra = 1
    raw_id_fields = ['user']

class IncidentAttachmentInline(admin.TabularInline):
    model = IncidentAttachment
    extra = 1
    raw_id_fields = ['uploaded_by']

@admin.register(Incident)
class IncidentAdmin(admin.ModelAdmin):
    list_display = ('event_type', 'fit', 'location', 'date', 'status', 'priority', 'created_by', 'is_verified', 'image_preview')
    list_filter = ('event_type', 'fit', 'location', 'date', 'status', 'priority', 'is_verified')
    search_fields = ('description', 'tags')
    date_hierarchy = 'date'
    raw_id_fields = ['created_by', 'assigned_to', 'verified_by']
    inlines = [IncidentCommentInline, IncidentAttachmentInline]
    
    fieldsets = (
        ('Basic Information', {
            'fields': ('event_type', 'fit', 'location', 'date', 'time', 'description', 'image', 'image_preview')
        }),
        ('Status & Priority', {
            'fields': ('status', 'priority', 'casualties', 'damage_estimate')
        }),
        ('Assignment', {
            'fields': ('created_by', 'assigned_to', 'tags')
        }),
        ('Verification', {
            'fields': ('is_verified', 'verified_by', 'verified_at')
        }),
    )
    readonly_fields = ('image_preview',)

    def image_preview(self, obj):
        if obj.image:
            return format_html('<img src="{}" width="150" style="border-radius: 4px;" />', obj.image.url)
        return "No image"
    image_preview.short_description = 'Image Preview'

@admin.register(IncidentComment)
class IncidentCommentAdmin(admin.ModelAdmin):
    list_display = ['incident', 'user', 'created_at']
    search_fields = ['comment']
    list_filter = ['created_at']
    raw_id_fields = ['incident', 'user']

@admin.register(IncidentAttachment)
class IncidentAttachmentAdmin(admin.ModelAdmin):
    list_display = ['incident', 'description', 'uploaded_by', 'uploaded_at']
    search_fields = ['description']
    list_filter = ['uploaded_at']
    raw_id_fields = ['incident', 'uploaded_by']

@admin.register(ActivityLog)
class ActivityLogAdmin(admin.ModelAdmin):
    list_display = ['user', 'action', 'model_name', 'timestamp']
    search_fields = ['description', 'model_name']
    list_filter = ['action', 'model_name', 'timestamp']
    raw_id_fields = ['user']
    date_hierarchy = 'timestamp'

@admin.register(Report)
class ReportAdmin(admin.ModelAdmin):
    list_display = ['title', 'report_type', 'date_from', 'date_to', 'generated_by', 'generated_at']
    search_fields = ['title', 'description']
    list_filter = ['report_type', 'generated_at']
    raw_id_fields = ['generated_by']
    filter_horizontal = ['incidents']
    date_hierarchy = 'generated_at'

@admin.register(SpatialAnalysis)
class SpatialAnalysisAdmin(admin.ModelAdmin):
    list_display = ['name', 'analysis_type', 'location', 'radius', 'created_by', 'created_at']
    search_fields = ['name', 'description']
    list_filter = ['analysis_type', 'created_at']
    raw_id_fields = ['location', 'created_by']
    filter_horizontal = ['incidents']
    date_hierarchy = 'created_at'


class PhoneLocationHistoryInline(admin.TabularInline):
    model = PhoneLocationHistory
    extra = 0
    readonly_fields = ['latitude', 'longitude', 'accuracy', 'speed', 'timestamp']
    can_delete = False


@admin.register(TrackedPhone)
class TrackedPhoneAdmin(admin.ModelAdmin):
    list_display = ['phone_number', 'alias', 'device_model', 'gmail', 'is_online', 'battery_display', 'movement_state', 'last_seen']
    list_filter = ['is_online', 'movement_state', 'device_manufacturer', 'carrier', 'created_at']
    search_fields = ['phone_number', 'alias', 'gmail', 'device_model']
    readonly_fields = ['last_seen', 'last_sync', 'created_at']
    raw_id_fields = ['created_by']
    date_hierarchy = 'last_seen'
    inlines = [PhoneLocationHistoryInline]
    
    fieldsets = (
        ('Device Information', {
            'fields': ('phone_number', 'alias', 'gmail', 'device_manufacturer', 'device_model', 'android_version', 'carrier')
        }),
        ('Location Data', {
            'fields': ('latitude', 'longitude', 'accuracy', 'speed', 'heading')
        }),
        ('Device Status', {
            'fields': ('battery_level', 'battery_charging', 'is_online', 'wifi_connected', 'network_type', 'signal_strength', 'movement_state')
        }),
        ('Timestamps', {
            'fields': ('last_seen', 'last_sync', 'created_at', 'created_by')
        }),
    )
    
    def battery_display(self, obj):
        icon = '🔋' if obj.battery_charging else '🔋'
        color = 'green' if obj.battery_level > 50 else 'orange' if obj.battery_level > 20 else 'red'
        return format_html(
            '<span style="color: {};">{} {}%</span>',
            color, icon, obj.battery_level
        )
    battery_display.short_description = 'Battery'


@admin.register(PhoneLocationHistory)
class PhoneLocationHistoryAdmin(admin.ModelAdmin):
    list_display = ['phone', 'latitude', 'longitude', 'accuracy', 'speed', 'timestamp']
    list_filter = ['phone', 'timestamp']
    search_fields = ['phone__phone_number', 'phone__alias']
    readonly_fields = ['phone', 'latitude', 'longitude', 'accuracy', 'speed', 'timestamp']
    date_hierarchy = 'timestamp'
    
    def has_add_permission(self, request):
        return False
    
    def has_change_permission(self, request, obj=None):
        return False

@admin.register(CCTVCamera)
class CCTVCameraAdmin(admin.ModelAdmin):
    list_display = ['camera_id', 'name', 'location', 'status', 'resolution', 'installation_date']
    list_filter = ['status', 'recording_enabled', 'installation_date']
    search_fields = ['camera_id', 'name', 'location__name']
    list_editable = ['status']
    readonly_fields = ['camera_id', 'created_at', 'updated_at']
    fieldsets = (
        ('Camera Information', {
            'fields': ('camera_id', 'name', 'location', 'status')
        }),
        ('Technical Details', {
            'fields': ('resolution', 'field_of_view', 'recording_enabled', 'stream_url')
        }),
        ('Location', {
            'fields': ('latitude', 'longitude')
        }),
        ('Metadata', {
            'fields': ('installation_date', 'created_at', 'updated_at')
        }),
    )

@admin.register(PhotoFinderSearch)
class PhotoFinderSearchAdmin(admin.ModelAdmin):
    list_display = ['id', 'person_name', 'user', 'status', 'total_matches', 'confidence_threshold', 'created_at']
    list_filter = ['status', 'created_at', 'search_location']
    search_fields = ['person_name', 'user__username', 'description']
    readonly_fields = ['user', 'created_at', 'completed_at', 'total_matches']
    date_hierarchy = 'created_at'
    fieldsets = (
        ('Search Information', {
            'fields': ('user', 'person_name', 'description', 'search_photo')
        }),
        ('Search Parameters', {
            'fields': ('search_date_from', 'search_date_to', 'search_location', 'confidence_threshold')
        }),
        ('Results', {
            'fields': ('status', 'total_matches', 'created_at', 'completed_at')
        }),
    )
    
    def has_add_permission(self, request):
        return False

@admin.register(PhotoFinderMatch)
class PhotoFinderMatchAdmin(admin.ModelAdmin):
    list_display = ['id', 'search', 'camera', 'confidence_score', 'timestamp', 'location_name', 'verified']
    list_filter = ['verified', 'timestamp', 'camera__status']
    search_fields = ['search__person_name', 'location_name', 'camera__name']
    readonly_fields = ['search', 'camera', 'matched_photo', 'timestamp', 'confidence_score', 
                       'latitude', 'longitude', 'location_name', 'facial_features', 'metadata']
    list_editable = ['verified']
    date_hierarchy = 'timestamp'
    fieldsets = (
        ('Match Information', {
            'fields': ('search', 'camera', 'matched_photo', 'confidence_score')
        }),
        ('Location & Time', {
            'fields': ('timestamp', 'latitude', 'longitude', 'location_name')
        }),
        ('Technical Data', {
            'fields': ('facial_features', 'metadata'),
            'classes': ('collapse',)
        }),
        ('Verification', {
            'fields': ('verified', 'verified_by', 'notes')
        }),
    )
    
    def has_add_permission(self, request):
        return False

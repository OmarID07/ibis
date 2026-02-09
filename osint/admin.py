from django.contrib import admin
from .models import SearchHistory, PhotoAnalysis

@admin.register(SearchHistory)
class SearchHistoryAdmin(admin.ModelAdmin):
    list_display = ['user', 'search_type', 'query', 'timestamp']
    list_filter = ['search_type', 'timestamp']
    search_fields = ['user__username', 'query']
    date_hierarchy = 'timestamp'


@admin.register(PhotoAnalysis)
class PhotoAnalysisAdmin(admin.ModelAdmin):
    list_display = ['user', 'original_filename', 'ai_detection_status', 'ai_confidence_score', 'analysis_completed', 'timestamp']
    list_filter = ['ai_detection_status', 'analysis_completed', 'timestamp']
    search_fields = ['user__username', 'original_filename']
    date_hierarchy = 'timestamp'
    readonly_fields = ['timestamp', 'updated_at']


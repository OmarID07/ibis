from django.contrib import admin
from .models import DataSource, Entity, Relationship, Pattern, Indicator, AnalysisReport


@admin.register(DataSource)
class DataSourceAdmin(admin.ModelAdmin):
    list_display = ('name', 'source_type', 'status', 'last_sync', 'created_at')
    list_filter = ('source_type', 'status', 'created_at')
    search_fields = ('name', 'description')
    readonly_fields = ('id', 'created_at', 'updated_at')


@admin.register(Entity)
class EntityAdmin(admin.ModelAdmin):
    list_display = ('name', 'entity_type', 'threat_level', 'confidence_score', 'is_flagged')
    list_filter = ('entity_type', 'threat_level', 'is_flagged', 'created_at')
    search_fields = ('name', 'aliases', 'location_name')
    readonly_fields = ('id', 'created_at', 'updated_at', 'first_seen', 'last_seen')
    fieldsets = (
        ('Basic Info', {
            'fields': ('id', 'name', 'entity_type', 'aliases', 'description', 'classification')
        }),
        ('Location', {
            'fields': ('latitude', 'longitude', 'location_name')
        }),
        ('Intelligence', {
            'fields': ('confidence_score', 'threat_level', 'is_flagged', 'sources')
        }),
        ('Details', {
            'fields': ('attributes', 'identifiers', 'date_of_birth')
        }),
        ('Timestamps', {
            'fields': ('first_seen', 'last_seen', 'created_at', 'updated_at', 'created_by')
        }),
    )


@admin.register(Relationship)
class RelationshipAdmin(admin.ModelAdmin):
    list_display = ('source_entity', 'relationship_type', 'target_entity', 'confidence_score', 'strength')
    list_filter = ('relationship_type', 'strength', 'created_at')
    search_fields = ('source_entity__name', 'target_entity__name')
    readonly_fields = ('id', 'created_at', 'updated_at')


@admin.register(Pattern)
class PatternAdmin(admin.ModelAdmin):
    list_display = ('name', 'pattern_type', 'risk_assessment', 'confidence_score', 'size')
    list_filter = ('pattern_type', 'risk_assessment', 'created_at')
    search_fields = ('name', 'description')
    readonly_fields = ('id', 'created_at', 'first_detected', 'last_updated')
    filter_horizontal = ('entities', 'relationships')


@admin.register(Indicator)
class IndicatorAdmin(admin.ModelAdmin):
    list_display = ('indicator_value', 'indicator_type', 'severity', 'is_active', 'confidence')
    list_filter = ('indicator_type', 'severity', 'is_active', 'false_positive', 'created_at')
    search_fields = ('indicator_value', 'description')
    readonly_fields = ('id', 'created_at', 'first_seen', 'last_seen')


@admin.register(AnalysisReport)
class AnalysisReportAdmin(admin.ModelAdmin):
    list_display = ('title', 'report_type', 'status', 'priority', 'confidence_level')
    list_filter = ('report_type', 'status', 'priority', 'created_at')
    search_fields = ('title', 'description', 'key_findings')
    readonly_fields = ('id', 'created_at', 'updated_at')
    filter_horizontal = ('entities', 'patterns', 'indicators')

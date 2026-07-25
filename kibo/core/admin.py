from django.contrib import admin
from .models import Boundary, Beacon, Document, Treaty, MapLayer

@admin.register(Boundary)
class BoundaryAdmin(admin.ModelAdmin):
    list_display = ['name', 'country_a', 'country_b', 'total_length_km', 'status', 'created_at']
    list_filter = ['status']
    search_fields = ['name', 'country_a', 'country_b']

@admin.register(Beacon)
class BeaconAdmin(admin.ModelAdmin):
    list_display = ['beacon_code', 'boundary', 'latitude', 'longitude', 'condition', 'last_inspected']
    list_filter = ['condition', 'material']
    search_fields = ['beacon_code']

@admin.register(Document)
class DocumentAdmin(admin.ModelAdmin):
    list_display = ['title', 'doc_type', 'boundary', 'year', 'uploaded_at']
    list_filter = ['doc_type']
    search_fields = ['title']

@admin.register(Treaty)
class TreatyAdmin(admin.ModelAdmin):
    list_display = ['title', 'signatory_countries', 'signed_date', 'ratification_status']
    list_filter = ['ratification_status']
    search_fields = ['title', 'signatory_countries']

@admin.register(MapLayer)
class MapLayerAdmin(admin.ModelAdmin):
    list_display = ['name', 'boundary', 'geometry_type', 'is_published', 'created_at']

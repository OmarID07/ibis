from django.db import models
from django.conf import settings


class TerrainLayer(models.Model):
    name = models.CharField(max_length=100)
    description = models.TextField(blank=True)
    dem_file = models.FileField(upload_to='cesium/dem/', help_text='GeoTIFF DEM file')
    quantized_mesh_url = models.CharField(max_length=500, blank=True)
    bounds = models.JSONField(blank=True, null=True)
    min_zoom = models.IntegerField(default=0)
    max_zoom = models.IntegerField(default=14)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name


class Asset3D(models.Model):
    SOURCE_CHOICES = [
        ('blender', 'Blender Export'),
        ('cesium_ion', 'Cesium Ion'),
        ('upload', 'Manual Upload'),
        ('unreal', 'Unreal Engine'),
    ]
    name = models.CharField(max_length=100)
    source = models.CharField(max_length=20, choices=SOURCE_CHOICES)
    gltf_file = models.FileField(upload_to='cesium/assets/', blank=True, null=True)
    thumbnail = models.ImageField(upload_to='cesium/thumbnails/', blank=True)
    position_lon = models.FloatField(blank=True, null=True)
    position_lat = models.FloatField(blank=True, null=True)
    altitude = models.FloatField(default=0)
    rotation_yaw = models.FloatField(default=0)
    rotation_pitch = models.FloatField(default=0)
    rotation_roll = models.FloatField(default=0)
    scale = models.FloatField(default=1.0)
    tags = models.CharField(max_length=200, blank=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name


class AnalysisResult(models.Model):
    """
    General-purpose result store used by:
      - terrain analysis (slope, aspect, viewshed, profile)
      - Unreal Engine webhook events
    result_type  : free-form string tag  e.g. 'slope', 'unreal_render'
    data         : JSON payload
    terrain_layer: optional FK (None for Unreal/webhook results)
    """
    result_type = models.CharField(max_length=60)
    data = models.JSONField(default=dict)
    terrain_layer = models.ForeignKey(
        'TerrainLayer', on_delete=models.SET_NULL,
        null=True, blank=True, related_name='analysis_results',
    )
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL,
        null=True, blank=True,
    )
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.result_type} — {self.created_at:%Y-%m-%d %H:%M}"


class Annotation(models.Model):
    """
    Map annotations created in the Cesium viewer or synced from Unreal Engine.
    owner is nullable so Unreal-synced annotations (no user session) can be saved.
    """
    GEOMETRY_CHOICES = [
        ('Point',   'Point'),
        ('Line',    'Line'),
        ('Polygon', 'Polygon'),
    ]
    SOURCE_CHOICES = [
        ('cesium', 'Cesium Viewer'),
        ('unreal', 'Unreal Engine'),
    ]

    label = models.CharField(max_length=255, blank=True)
    geometry_type = models.CharField(max_length=20, choices=GEOMETRY_CHOICES, default='Point')
    # coordinates stored as JSON: {"lon": float, "lat": float} for points,
    # or a list of {lon, lat} dicts for lines/polygons
    coordinates = models.JSONField(blank=True, null=True)
    properties = models.JSONField(blank=True, null=True)
    source = models.CharField(max_length=20, choices=SOURCE_CHOICES, default='cesium')
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL,
        null=True, blank=True, related_name='cesium_annotations',
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.label or f"Annotation {self.pk}"
from django.db import models
from django.conf import settings


class TerrainLayer(models.Model):
    name = models.CharField(max_length=100)
    description = models.TextField(blank=True)
    dem_file = models.FileField(upload_to='cesium/dem/', help_text='GeoTIFF DEM file')
    quantized_mesh_url = models.CharField(max_length=500, blank=True, help_text='URL where terrain tiles are served')
    bounds = models.JSONField(blank=True, null=True)  # store as GeoJSON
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
    ]
    name = models.CharField(max_length=100)
    source = models.CharField(max_length=20, choices=SOURCE_CHOICES)
    gltf_file = models.FileField(upload_to='cesium/assets/', help_text='GLTF/GLB file')
    thumbnail = models.ImageField(upload_to='cesium/thumbnails/', blank=True)
    position_lon = models.FloatField()
    position_lat = models.FloatField()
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
    ANALYSIS_TYPES = [
        ('slope', 'Slope'),
        ('aspect', 'Aspect'),
        ('viewshed', 'Viewshed'),
        ('cutfill', 'Cut/Fill'),
        ('profile', 'Profile'),
    ]
    terrain_layer = models.ForeignKey(TerrainLayer, on_delete=models.CASCADE)
    analysis_type = models.CharField(max_length=20, choices=ANALYSIS_TYPES)
    input_geometry = models.JSONField(default=dict)  # store as GeoJSON
    result_data = models.JSONField(default=dict)
    created_at = models.DateTimeField(auto_now_add=True)
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True)

    def __str__(self):
        return f"{self.analysis_type} on {self.terrain_layer.name}"



class Annotation(models.Model):
    title = models.CharField(max_length=255)
    description = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.title
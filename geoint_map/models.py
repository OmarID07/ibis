from django.db import models
from django.conf import settings


SEVERITY_CHOICES = [
    ("low",      "Low"),
    ("medium",   "Medium"),
    ("high",     "High"),
    ("critical", "Critical"),
]

MARKER_SHAPE = [
    ("circle",   "Circle"),
    ("square",   "Square"),
    ("triangle", "Triangle"),
    ("star",     "Star"),
]


class MapBookmark(models.Model):
    """Saved map views / named locations."""
    name        = models.CharField(max_length=120)
    description = models.TextField(blank=True)
    latitude    = models.FloatField()
    longitude   = models.FloatField()
    zoom_level  = models.IntegerField(default=10)
    layer       = models.CharField(max_length=60, default="esri_satellite")
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True)
    created_at  = models.DateTimeField(auto_now_add=True)
    updated_at  = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]
        verbose_name = "Map Bookmark"

    def __str__(self):
        return f"{self.name} ({self.latitude:.4f}, {self.longitude:.4f})"


class MapMarker(models.Model):
    """Pinned intelligence markers on the map."""
    title       = models.CharField(max_length=180)
    description = models.TextField(blank=True)
    latitude    = models.FloatField()
    longitude   = models.FloatField()
    severity    = models.CharField(max_length=20, choices=SEVERITY_CHOICES, default="medium")
    shape       = models.CharField(max_length=20, choices=MARKER_SHAPE,    default="circle")
    color       = models.CharField(max_length=10, default="#e63946")
    is_active   = models.BooleanField(default=True)
    created_by  = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True)  # Changed to settings.AUTH_USER_MODEL
    created_at  = models.DateTimeField(auto_now_add=True)
    updated_at  = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]
        verbose_name = "Map Marker"

    def __str__(self):
        return f"{self.title} [{self.severity}]"


class AreaOfInterest(models.Model):
    """GeoJSON polygon area saved by operators."""
    name        = models.CharField(max_length=180)
    description = models.TextField(blank=True)
    geojson     = models.JSONField()          # stores the polygon/rectangle GeoJSON feature
    color       = models.CharField(max_length=10, default="#2563eb")
    opacity     = models.FloatField(default=0.25)
    is_active   = models.BooleanField(default=True)
    created_by  = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True)  # Changed to settings.AUTH_USER_MODEL
    created_at  = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]
        verbose_name = "Area of Interest"
        verbose_name_plural = "Areas of Interest"

    def __str__(self):
        return self.name
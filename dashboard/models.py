from django.db import models
from django.contrib.auth import get_user_model
from django.utils import timezone
# from django.contrib.gis.db import models as gis_models
# from django.contrib.gis.db import models as geomodels

User = get_user_model()

# Create your models here.

class Country(models.Model):
    name = models.CharField(max_length=100)
    code = models.CharField(max_length=10, blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True, null=True)
    updated_at = models.DateTimeField(auto_now=True, null=True)

    class Meta:
        verbose_name_plural = "Countries"
        ordering = ['name']

    def __str__(self):
        return self.name


class FIT(models.Model):
    name = models.CharField(max_length=100)
    description = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True, null=True)
    updated_at = models.DateTimeField(auto_now=True, null=True)

    class Meta:
        verbose_name = "FIT"
        verbose_name_plural = "FITs"
        ordering = ['name']

    def __str__(self):
        return self.name


class Location(models.Model):
    name = models.CharField(max_length=100)
    country = models.ForeignKey(Country, on_delete=models.CASCADE)
    coordinates = models.CharField(max_length=200, null=True, blank=True)  # Store as "lat,lng"
    address = models.TextField(blank=True, null=True)
    elevation = models.FloatField(blank=True, null=True, help_text="Elevation in meters")
    created_at = models.DateTimeField(auto_now_add=True, null=True)
    updated_at = models.DateTimeField(auto_now=True, null=True)
    created_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='locations_created')

    class Meta:
        ordering = ['name']

    def __str__(self):
        return self.name

    def get_latitude(self):
        if self.coordinates:
            try:
                return float(self.coordinates.split(',')[0])
            except:
                return None
        return None

    def get_longitude(self):
        if self.coordinates:
            try:
                return float(self.coordinates.split(',')[1])
            except:
                return None
        return None


class EventType(models.Model):
    SEVERITY_CHOICES = [
        ('low', 'Low'),
        ('medium', 'Medium'),
        ('high', 'High'),
        ('critical', 'Critical'),
    ]
    
    name = models.CharField(max_length=100)
    description = models.TextField(blank=True, null=True)
    severity = models.CharField(max_length=20, choices=SEVERITY_CHOICES, default='medium')
    color_code = models.CharField(max_length=7, default='#3498db', help_text="Hex color code")
    created_at = models.DateTimeField(auto_now_add=True, null=True)
    updated_at = models.DateTimeField(auto_now=True, null=True)

    class Meta:
        ordering = ['name']

    def __str__(self):
        return self.name


class Incident(models.Model):
    STATUS_CHOICES = [
        ('reported', 'Reported'),
        ('investigating', 'Investigating'),
        ('confirmed', 'Confirmed'),
        ('resolved', 'Resolved'),
        ('closed', 'Closed'),
    ]

    PRIORITY_CHOICES = [
        ('low', 'Low'),
        ('medium', 'Medium'),
        ('high', 'High'),
        ('urgent', 'Urgent'),
    ]

    event_type = models.ForeignKey(EventType, on_delete=models.CASCADE, related_name='incident_types')
    fit = models.ForeignKey(FIT, on_delete=models.CASCADE, related_name='fit_incidents')
    location = models.ForeignKey(Location, on_delete=models.CASCADE, related_name='location_incidents')
    date = models.DateField()
    time = models.TimeField(blank=True, null=True)
    description = models.TextField(blank=True, null=True)
    image = models.ImageField(upload_to='incident_images/', null=True, blank=True)
    
    # Enhanced fields
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='reported')
    priority = models.CharField(max_length=20, choices=PRIORITY_CHOICES, default='medium')
    casualties = models.IntegerField(default=0, help_text="Number of casualties")
    damage_estimate = models.DecimalField(max_digits=12, decimal_places=2, blank=True, null=True, help_text="Estimated damage in currency")
    
    # Collaboration fields
    created_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='incidents_created')
    assigned_to = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='incidents_assigned')
    created_at = models.DateTimeField(auto_now_add=True, null=True)
    updated_at = models.DateTimeField(auto_now=True, null=True)
    
    # Analysis fields
    tags = models.CharField(max_length=500, blank=True, help_text="Comma-separated tags")
    is_verified = models.BooleanField(default=False)
    verified_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='incidents_verified')
    verified_at = models.DateTimeField(blank=True, null=True)

    class Meta:
        ordering = ['-date', '-created_at']

    def __str__(self):
        return f"{self.event_type.name} at {self.location.name} on {self.date}"


class IncidentComment(models.Model):
    incident = models.ForeignKey(Incident, on_delete=models.CASCADE, related_name='comments')
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    comment = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['created_at']

    def __str__(self):
        return f"Comment by {self.user.username} on {self.incident}"


class IncidentAttachment(models.Model):
    incident = models.ForeignKey(Incident, on_delete=models.CASCADE, related_name='attachments')
    file = models.FileField(upload_to='incident_attachments/')
    description = models.CharField(max_length=255, blank=True)
    uploaded_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True)
    uploaded_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Attachment for {self.incident}"


class ActivityLog(models.Model):
    ACTION_CHOICES = [
        ('create', 'Created'),
        ('update', 'Updated'),
        ('delete', 'Deleted'),
        ('view', 'Viewed'),
        ('export', 'Exported'),
        ('comment', 'Commented'),
    ]

    user = models.ForeignKey(User, on_delete=models.SET_NULL, null=True)
    action = models.CharField(max_length=20, choices=ACTION_CHOICES)
    model_name = models.CharField(max_length=50)
    object_id = models.IntegerField()
    description = models.TextField()
    timestamp = models.DateTimeField(auto_now_add=True)
    ip_address = models.GenericIPAddressField(blank=True, null=True)

    class Meta:
        ordering = ['-timestamp']

    def __str__(self):
        return f"{self.user} {self.action} {self.model_name} at {self.timestamp}"


class Report(models.Model):
    REPORT_TYPES = [
        ('incident_summary', 'Incident Summary'),
        ('analytical', 'Analytical Report'),
        ('statistical', 'Statistical Report'),
        ('custom', 'Custom Report'),
    ]

    title = models.CharField(max_length=255)
    report_type = models.CharField(max_length=50, choices=REPORT_TYPES)
    description = models.TextField(blank=True)
    date_from = models.DateField()
    date_to = models.DateField()
    incidents = models.ManyToManyField(Incident, blank=True)
    generated_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True)
    generated_at = models.DateTimeField(auto_now_add=True)
    file = models.FileField(upload_to='reports/', blank=True, null=True)

    class Meta:
        ordering = ['-generated_at']

    def __str__(self):
        return f"{self.title} - {self.generated_at.strftime('%Y-%m-%d')}"


class SpatialAnalysis(models.Model):
    ANALYSIS_TYPES = [
        ('buffer', 'Buffer Analysis'),
        ('proximity', 'Proximity Analysis'),
        ('hotspot', 'Hotspot Analysis'),
        ('density', 'Density Analysis'),
        ('cluster', 'Cluster Analysis'),
    ]

    name = models.CharField(max_length=255)
    analysis_type = models.CharField(max_length=50, choices=ANALYSIS_TYPES)
    description = models.TextField(blank=True)
    location = models.ForeignKey(Location, on_delete=models.CASCADE)
    radius = models.FloatField(help_text="Radius in kilometers")
    incidents = models.ManyToManyField(Incident, blank=True)
    results = models.JSONField(blank=True, null=True)
    created_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']
        verbose_name_plural = "Spatial Analyses"

    def __str__(self):
        return f"{self.name} - {self.analysis_type}"


class TrackedPhone(models.Model):
    """Model to store tracked phone data via Android Device Manager"""
    phone_number = models.CharField(max_length=20, unique=True)
    alias = models.CharField(max_length=100, blank=True)
    gmail = models.EmailField()
    device_manufacturer = models.CharField(max_length=50)
    device_model = models.CharField(max_length=100)
    android_version = models.CharField(max_length=10)
    carrier = models.CharField(max_length=50)
    
    # Location data
    latitude = models.FloatField()
    longitude = models.FloatField()
    accuracy = models.FloatField(help_text="Accuracy in meters")
    speed = models.FloatField(default=0, help_text="Speed in m/s")
    heading = models.FloatField(help_text="Direction in degrees")
    
    # Device status
    battery_level = models.IntegerField(default=100)
    battery_charging = models.BooleanField(default=False)
    is_online = models.BooleanField(default=True)
    wifi_connected = models.BooleanField(default=False)
    network_type = models.CharField(max_length=10, default="4G")
    signal_strength = models.IntegerField(default=85)
    movement_state = models.CharField(max_length=20, default="stationary")
    
    # Timestamps
    last_seen = models.DateTimeField(auto_now=True)
    last_sync = models.DateTimeField(auto_now=True)
    created_at = models.DateTimeField(auto_now_add=True)
    created_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)
    
    class Meta:
        ordering = ['-last_seen']
        verbose_name = "Tracked Phone"
        verbose_name_plural = "Tracked Phones"
    
    def __str__(self):
        return f"{self.alias or self.phone_number} - {self.device_manufacturer} {self.device_model}"


class PhoneLocationHistory(models.Model):
    """Store location history for tracked phones"""
    phone = models.ForeignKey(TrackedPhone, on_delete=models.CASCADE, related_name='location_history')
    latitude = models.FloatField()
    longitude = models.FloatField()
    accuracy = models.FloatField()
    speed = models.FloatField()
    timestamp = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['-timestamp']
        verbose_name = "Phone Location History"
        verbose_name_plural = "Phone Location Histories"
    
    def __str__(self):
        return f"{self.phone.alias} - {self.timestamp}"


class CCTVCamera(models.Model):
    """Model for CCTV cameras nationwide"""
    name = models.CharField(max_length=200)
    camera_id = models.CharField(max_length=50, unique=True)
    location = models.ForeignKey(Location, on_delete=models.CASCADE, related_name='cctv_cameras')
    latitude = models.FloatField()
    longitude = models.FloatField()
    status = models.CharField(max_length=20, choices=[
        ('online', 'Online'),
        ('offline', 'Offline'),
        ('maintenance', 'Maintenance')
    ], default='online')
    installation_date = models.DateField(null=True, blank=True)
    last_maintenance = models.DateField(null=True, blank=True)
    resolution = models.CharField(max_length=20, default='1080p')
    field_of_view = models.IntegerField(default=90, help_text="Field of view in degrees")
    recording_enabled = models.BooleanField(default=True)
    stream_url = models.URLField(max_length=500, blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['name']
        verbose_name = "CCTV Camera"
        verbose_name_plural = "CCTV Cameras"
    
    def __str__(self):
        return f"{self.name} ({self.camera_id})"


class PhotoFinderSearch(models.Model):
    """Model to store photo finder searches"""
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='photo_searches')
    search_photo = models.ImageField(upload_to='photo_finder/searches/')
    person_name = models.CharField(max_length=200, blank=True, null=True)
    description = models.TextField(blank=True, null=True)
    search_date_from = models.DateTimeField(null=True, blank=True)
    search_date_to = models.DateTimeField(null=True, blank=True)
    search_location = models.ForeignKey(Location, on_delete=models.SET_NULL, null=True, blank=True)
    status = models.CharField(max_length=20, choices=[
        ('pending', 'Pending'),
        ('processing', 'Processing'),
        ('completed', 'Completed'),
        ('failed', 'Failed')
    ], default='pending')
    total_matches = models.IntegerField(default=0)
    confidence_threshold = models.FloatField(default=0.75, help_text="Minimum confidence score 0-1")
    created_at = models.DateTimeField(auto_now_add=True)
    completed_at = models.DateTimeField(null=True, blank=True)
    
    class Meta:
        ordering = ['-created_at']
        verbose_name = "Photo Finder Search"
        verbose_name_plural = "Photo Finder Searches"
    
    def __str__(self):
        return f"Search by {self.user.username} - {self.created_at.strftime('%Y-%m-%d %H:%M')}"


class PhotoFinderMatch(models.Model):
    """Model to store individual matches from photo finder"""
    search = models.ForeignKey(PhotoFinderSearch, on_delete=models.CASCADE, related_name='matches')
    camera = models.ForeignKey(CCTVCamera, on_delete=models.CASCADE)
    matched_photo = models.ImageField(upload_to='photo_finder/matches/')
    timestamp = models.DateTimeField()
    confidence_score = models.FloatField(help_text="Match confidence 0-1")
    latitude = models.FloatField()
    longitude = models.FloatField()
    location_name = models.CharField(max_length=200)
    facial_features = models.JSONField(null=True, blank=True, help_text="Store facial encoding")
    metadata = models.JSONField(null=True, blank=True, help_text="Additional metadata")
    verified = models.BooleanField(default=False)
    verified_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='verified_matches')
    notes = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['-timestamp']
        verbose_name = "Photo Finder Match"
        verbose_name_plural = "Photo Finder Matches"
    
    def __str__(self):
        return f"Match at {self.location_name} - {self.timestamp.strftime('%Y-%m-%d %H:%M')} ({self.confidence_score:.0%})"

#clandestine photo capture
class FieldCapture(models.Model):
    photo = models.ImageField(upload_to='field/')
    latitude = models.FloatField(null=True, blank=True)
    longitude = models.FloatField(null=True, blank=True)
    description = models.TextField(blank=True)
    classification = models.CharField(
        max_length=20,
        choices=[
            ('UNCLASSIFIED', 'Unclassified'),
            ('CONFIDENTIAL', 'Confidential'),
            ('SECRET', 'Secret'),
            ('TOP-SECRET', 'Top Secret'),
        ],
        default='UNCLASSIFIED'
    )
    location_name = models.CharField(max_length=200, blank=True)
    threat_level = models.CharField(
        max_length=20,
        choices=[('LOW', 'Low'), ('MEDIUM', 'Medium'), ('HIGH', 'High'), ('CRITICAL', 'Critical')],
        default='LOW'
    )  # optional, if you use it
    captured_at = models.DateTimeField(auto_now_add=True)
    captured_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)

    class Meta:
        ordering = ['-captured_at']

    def __str__(self):
        return f"Capture {self.id} - {self.captured_at}"
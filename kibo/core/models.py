from django.db import models
from django.utils import timezone


class Boundary(models.Model):
    STATUS_CHOICES = [
        ('active', 'Active'),
        ('disputed', 'Disputed'),
        ('demarcating', 'Under Demarcation'),
        ('historical', 'Historical'),
    ]
    name = models.CharField(max_length=200)
    country_a = models.CharField(max_length=100)
    country_b = models.CharField(max_length=100)
    total_length_km = models.FloatField(null=True, blank=True)
    status = models.CharField(max_length=50, choices=STATUS_CHOICES, default='active')
    legal_basis = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name_plural = 'Boundaries'
        ordering = ['name']

    def __str__(self):
        return f"{self.name} ({self.country_a} / {self.country_b})"

    def beacon_count(self):
        return self.beacons.count()

    def treaty_count(self):
        return self.treaties.count()


class Beacon(models.Model):
    CONDITION_CHOICES = [
        ('good', 'Good'),
        ('fair', 'Fair'),
        ('damaged', 'Damaged'),
        ('missing', 'Missing'),
        ('reinstated', 'Reinstated'),
    ]
    MATERIAL_CHOICES = [
        ('concrete', 'Concrete'),
        ('metal', 'Metal'),
        ('stone', 'Stone'),
        ('composite', 'Composite'),
        ('other', 'Other'),
    ]
    boundary = models.ForeignKey(Boundary, on_delete=models.CASCADE, related_name='beacons')
    beacon_code = models.CharField(max_length=50, unique=True)
    latitude = models.FloatField()
    longitude = models.FloatField()
    elevation_m = models.FloatField(null=True, blank=True)
    material = models.CharField(max_length=50, choices=MATERIAL_CHOICES, default='concrete')
    condition = models.CharField(max_length=50, choices=CONDITION_CHOICES, default='good')
    year_placed = models.IntegerField(null=True, blank=True)
    responsible_authority = models.CharField(max_length=200, blank=True)
    remarks = models.TextField(blank=True)
    last_inspected = models.DateField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Beacon {self.beacon_code} – {self.boundary.name}"


class Document(models.Model):
    DOC_TYPE_CHOICES = [
        ('survey_report', 'Survey Report'),
        ('map', 'Map'),
        ('photograph', 'Photograph'),
        ('legal', 'Legal Instrument'),
        ('other', 'Other'),
    ]
    boundary = models.ForeignKey(Boundary, on_delete=models.CASCADE, related_name='documents', null=True, blank=True)
    title = models.CharField(max_length=300)
    doc_type = models.CharField(max_length=50, choices=DOC_TYPE_CHOICES, default='other')
    country_pair = models.CharField(max_length=200, blank=True)
    year = models.IntegerField(null=True, blank=True)
    description = models.TextField(blank=True)
    version = models.CharField(max_length=20, default='1.0')
    uploaded_at = models.DateTimeField(auto_now_add=True)
    uploaded_by = models.CharField(max_length=100, blank=True)

    def __str__(self):
        return self.title


class Treaty(models.Model):
    STATUS_CHOICES = [
        ('in_force', 'In Force'),
        ('signed', 'Signed'),
        ('ratified', 'Ratified'),
        ('superseded', 'Superseded'),
        ('pending', 'Pending'),
    ]
    boundary = models.ForeignKey(Boundary, on_delete=models.CASCADE, related_name='treaties', null=True, blank=True)
    title = models.CharField(max_length=300)
    treaty_type = models.CharField(max_length=100, blank=True)
    signatory_countries = models.TextField(help_text='Comma-separated list of countries')
    signed_date = models.DateField(null=True, blank=True)
    entry_into_force = models.DateField(null=True, blank=True)
    depositary = models.CharField(max_length=200, blank=True)
    ratification_status = models.CharField(max_length=50, choices=STATUS_CHOICES, default='signed')
    description = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.title

    class Meta:
        verbose_name_plural = 'Treaties'


class MapLayer(models.Model):
    boundary = models.ForeignKey(Boundary, on_delete=models.CASCADE, related_name='map_layers')
    name = models.CharField(max_length=200)
    geometry_type = models.CharField(max_length=50, default='LineString')
    geojson_data = models.TextField(blank=True)
    created_by = models.CharField(max_length=100, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    is_published = models.BooleanField(default=False)

    def __str__(self):
        return f"{self.name} ({self.boundary.name})"

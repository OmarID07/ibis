"""
Intelligence Analysis Models - ArcGIS AllSource-inspired
Supports entity extraction, relationship mapping, threat analysis, and pattern recognition
"""
from django.db import models
from django.contrib.auth import get_user_model
from django.utils import timezone
from django.contrib.postgres.fields import ArrayField
from django.contrib.postgres.indexes import GinIndex
import json
import uuid

User = get_user_model()


class DataSource(models.Model):
    """Represents an external data source for multi-source fusion"""
    SOURCE_TYPES = [
        ('osint', 'Open Source Intelligence'),
        ('sigint', 'Signals Intelligence'),
        ('humint', 'Human Intelligence'),
        ('imagery', 'Imagery Intelligence (IMINT)'),
        ('geoint', 'Geospatial Intelligence (GEOINT)'),
        ('masint', 'Measurement & Signature Intelligence'),
        ('social', 'Social Media'),
        ('api', 'External API'),
        ('sensor', 'Sensor Data'),
        ('other', 'Other'),
    ]
    
    STATUS_CHOICES = [
        ('active', 'Active'),
        ('inactive', 'Inactive'),
        ('error', 'Error'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name = models.CharField(max_length=200)
    source_type = models.CharField(max_length=20, choices=SOURCE_TYPES)
    description = models.TextField(blank=True)
    url = models.URLField(blank=True)
    api_key = models.CharField(max_length=500, blank=True)  # Encrypted in production
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='active')
    last_sync = models.DateTimeField(null=True, blank=True)
    sync_frequency_minutes = models.IntegerField(default=60)
    metadata = models.JSONField(default=dict, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    created_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True)
    
    class Meta:
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['source_type', 'status']),
        ]
    
    def __str__(self):
        return f"{self.name} ({self.get_source_type_display()})"


class Entity(models.Model):
    """Represents an intelligence entity (person, location, organization, object, event)"""
    ENTITY_TYPES = [
        ('person', 'Person'),
        ('organization', 'Organization'),
        ('location', 'Location'),
        ('event', 'Event'),
        ('object', 'Object/Asset'),
        ('communication', 'Communication'),
        ('financial', 'Financial'),
        ('facility', 'Facility'),
        ('weapon', 'Weapon'),
        ('vessel', 'Vessel'),
        ('aircraft', 'Aircraft'),
        ('vehicle', 'Vehicle'),
        ('other', 'Other'),
    ]
    
    CLASSIFICATION_LEVELS = [
        ('public', 'Public'),
        ('restricted', 'Restricted'),
        ('confidential', 'Confidential'),
        ('secret', 'Secret'),
        ('top_secret', 'Top Secret'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name = models.CharField(max_length=500)
    entity_type = models.CharField(max_length=50, choices=ENTITY_TYPES)
    aliases = models.JSONField(default=list, blank=True)  # Alternative names
    description = models.TextField(blank=True)
    classification = models.CharField(max_length=20, choices=CLASSIFICATION_LEVELS, default='restricted')
    
    # Location data
    latitude = models.FloatField(null=True, blank=True)
    longitude = models.FloatField(null=True, blank=True)
    location_name = models.CharField(max_length=500, blank=True)
    
    # Attribution & sources
    confidence_score = models.FloatField(default=0.5, help_text="0.0-1.0 confidence in this entity")
    sources = models.ManyToManyField(DataSource, blank=True, related_name='entities')
    
    # Attributes
    attributes = models.JSONField(default=dict, blank=True)  # Flexible key-value store
    identifiers = models.JSONField(default=dict, blank=True)  # Passport #, SSN, etc.
    
    # Temporal
    date_of_birth = models.DateField(null=True, blank=True)
    first_seen = models.DateTimeField(auto_now_add=True)
    last_seen = models.DateTimeField(auto_now=True)
    
    # Flags
    is_flagged = models.BooleanField(default=False)
    threat_level = models.CharField(max_length=20, choices=[('low', 'Low'), ('medium', 'Medium'), ('high', 'High'), ('critical', 'Critical')], default='low')
    
    created_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['entity_type', 'threat_level']),
            models.Index(fields=['is_flagged']),
            GinIndex(fields=['aliases']),
        ]
    
    def __str__(self):
        return f"{self.name} ({self.get_entity_type_display()})"


class Relationship(models.Model):
    """Represents a relationship between two entities"""
    RELATIONSHIP_TYPES = [
        ('affiliated_with', 'Affiliated With'),
        ('associated_with', 'Associated With'),
        ('communicates_with', 'Communicates With'),
        ('manages', 'Manages'),
        ('owned_by', 'Owned By'),
        ('located_at', 'Located At'),
        ('member_of', 'Member Of'),
        ('related_to', 'Related To'),
        ('suspect_contact', 'Suspect Contact'),
        ('financial_transaction', 'Financial Transaction'),
        ('meeting', 'Meeting'),
        ('child_of', 'Child Of'),
        ('parent_of', 'Parent Of'),
        ('spouse_of', 'Spouse Of'),
        ('other', 'Other'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    source_entity = models.ForeignKey(Entity, on_delete=models.CASCADE, related_name='outgoing_relationships')
    target_entity = models.ForeignKey(Entity, on_delete=models.CASCADE, related_name='incoming_relationships')
    relationship_type = models.CharField(max_length=50, choices=RELATIONSHIP_TYPES)
    description = models.TextField(blank=True)
    
    confidence_score = models.FloatField(default=0.5)
    strength = models.CharField(max_length=20, choices=[('weak', 'Weak'), ('moderate', 'Moderate'), ('strong', 'Strong')], default='moderate')
    
    # Temporal
    start_date = models.DateTimeField(null=True, blank=True)
    end_date = models.DateTimeField(null=True, blank=True)
    
    attributes = models.JSONField(default=dict, blank=True)
    sources = models.ManyToManyField(DataSource, blank=True)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['-created_at']
        unique_together = ('source_entity', 'target_entity', 'relationship_type')
        indexes = [
            models.Index(fields=['relationship_type', 'strength']),
        ]
    
    def __str__(self):
        return f"{self.source_entity.name} {self.get_relationship_type_display()} {self.target_entity.name}"


class Pattern(models.Model):
    """Represents identified patterns, networks, or behavioral signatures"""
    PATTERN_TYPES = [
        ('network', 'Network/Network Cluster'),
        ('temporal', 'Temporal Pattern'),
        ('spatial', 'Spatial Pattern'),
        ('behavioral', 'Behavioral Signature'),
        ('communication', 'Communication Pattern'),
        ('financial', 'Financial Flow'),
        ('supply_chain', 'Supply Chain'),
        ('threat_actor_ttps', 'Threat Actor TTPs'),
        ('anomaly', 'Anomaly'),
        ('other', 'Other'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name = models.CharField(max_length=500)
    pattern_type = models.CharField(max_length=50, choices=PATTERN_TYPES)
    description = models.TextField()
    
    # Composition
    entities = models.ManyToManyField(Entity, related_name='patterns')
    relationships = models.ManyToManyField(Relationship, blank=True, related_name='patterns')
    
    confidence_score = models.FloatField(default=0.5)
    significance_score = models.FloatField(default=0.5, help_text="0.0-1.0 how significant is this pattern?")
    
    # Temporal analysis
    first_detected = models.DateTimeField(auto_now_add=True)
    last_updated = models.DateTimeField(auto_now=True)
    time_span_days = models.IntegerField(null=True, blank=True)
    
    # Pattern characteristics
    size = models.IntegerField(help_text="Number of entities in pattern")
    density = models.FloatField(null=True, blank=True, help_text="Network density 0.0-1.0")
    centrality_measures = models.JSONField(default=dict, blank=True)
    
    # Analysis
    analysis = models.TextField(blank=True)
    risk_assessment = models.CharField(max_length=20, choices=[('low', 'Low'), ('medium', 'Medium'), ('high', 'High'), ('critical', 'Critical')], default='low')
    
    created_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['-significance_score', '-created_at']
        indexes = [
            models.Index(fields=['pattern_type', 'risk_assessment']),
        ]
    
    def __str__(self):
        return f"{self.name} ({self.get_pattern_type_display()})"


class Indicator(models.Model):
    """Represents indicators of compromise or suspicious indicators"""
    INDICATOR_TYPES = [
        ('ip_address', 'IP Address'),
        ('domain', 'Domain'),
        ('email', 'Email Address'),
        ('file_hash', 'File Hash'),
        ('url', 'URL'),
        ('phone_number', 'Phone Number'),
        ('bank_account', 'Bank Account'),
        ('cryptocurrency', 'Cryptocurrency Address'),
        ('certificate', 'SSL Certificate'),
        ('malware_signature', 'Malware Signature'),
        ('other', 'Other'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    indicator_value = models.CharField(max_length=1000)
    indicator_type = models.CharField(max_length=50, choices=INDICATOR_TYPES)
    
    related_entity = models.ForeignKey(Entity, on_delete=models.SET_NULL, null=True, blank=True, related_name='indicators')
    
    # Intelligence
    description = models.TextField(blank=True)
    severity = models.CharField(max_length=20, choices=[('low', 'Low'), ('medium', 'Medium'), ('high', 'High'), ('critical', 'Critical')], default='medium')
    confidence = models.FloatField(default=0.5)
    
    # Context
    first_seen = models.DateTimeField(auto_now_add=True)
    last_seen = models.DateTimeField(auto_now=True)
    sources = models.ManyToManyField(DataSource, blank=True, related_name='indicators')
    
    # Tracking
    is_active = models.BooleanField(default=True)
    false_positive = models.BooleanField(default=False)
    
    tags = ArrayField(models.CharField(max_length=100), default=list, blank=True)
    metadata = models.JSONField(default=dict, blank=True)
    
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['-created_at']
        unique_together = ('indicator_value', 'indicator_type')
        indexes = [
            models.Index(fields=['indicator_type', 'is_active', 'severity']),
            GinIndex(fields=['tags']),
        ]
    
    def __str__(self):
        return f"{self.indicator_value} ({self.get_indicator_type_display()})"


class AnalysisReport(models.Model):
    """Represents comprehensive analysis reports combining multiple entities, patterns, and findings"""
    REPORT_TYPES = [
        ('threat_assessment', 'Threat Assessment'),
        ('network_analysis', 'Network Analysis'),
        ('temporal_analysis', 'Temporal Analysis'),
        ('spatial_analysis', 'Spatial Analysis'),
        ('case_briefing', 'Case Briefing'),
        ('incident_report', 'Incident Report'),
        ('pattern_discovery', 'Pattern Discovery'),
        ('anomaly_report', 'Anomaly Report'),
        ('other', 'Other'),
    ]
    
    STATUS_CHOICES = [
        ('draft', 'Draft'),
        ('review', 'Under Review'),
        ('published', 'Published'),
        ('archived', 'Archived'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    title = models.CharField(max_length=500)
    report_type = models.CharField(max_length=50, choices=REPORT_TYPES)
    description = models.TextField()
    
    # Content
    entities = models.ManyToManyField(Entity, blank=True, related_name='analysis_reports')
    patterns = models.ManyToManyField(Pattern, blank=True, related_name='analysis_reports')
    indicators = models.ManyToManyField(Indicator, blank=True, related_name='analysis_reports')
    
    # Analysis & findings
    key_findings = models.TextField()
    recommendations = models.TextField(blank=True)
    confidence_level = models.FloatField(default=0.5)
    
    # Status & metadata
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='draft')
    priority = models.CharField(max_length=20, choices=[('low', 'Low'), ('medium', 'Medium'), ('high', 'High'), ('critical', 'Critical')], default='medium')
    
    # Temporal
    analysis_start_date = models.DateTimeField()
    analysis_end_date = models.DateTimeField()
    
    # Attribution
    created_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    # Attachments (for files, images, etc)
    attachments = models.JSONField(default=list, blank=True)
    
    class Meta:
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['report_type', 'status']),
            models.Index(fields=['priority', 'confidence_level']),
        ]
    
    def __str__(self):
        return f"{self.title} ({self.get_status_display()})"

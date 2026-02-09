from django.db import models
from django.contrib.auth import get_user_model

User = get_user_model()

class SearchHistory(models.Model):
    SEARCH_TYPE_CHOICES = [
        ('username', 'Username Search'),
        ('email', 'Email Search'),
        ('phone', 'Phone Search'),
        ('whatsapp', 'WhatsApp Search'),
        ('hashtag', 'Hashtag/Keyword Search'),
        ('social_searcher', 'Social Searcher'),
    ]
    
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='osint_searches')
    search_type = models.CharField(max_length=20, choices=SEARCH_TYPE_CHOICES)
    query = models.CharField(max_length=255)
    results = models.JSONField(default=dict)
    timestamp = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['-timestamp']
        verbose_name_plural = 'Search Histories'
    
    def __str__(self):
        return f"{self.user.username} - {self.search_type} - {self.query}"


class PhotoAnalysis(models.Model):
    """Model to store photo analysis results including AI detection and reverse image search"""
    
    AI_DETECTION_CHOICES = [
        ('real', 'Real Image'),
        ('ai_generated', 'AI Generated'),
        ('uncertain', 'Uncertain'),
        ('pending', 'Pending Analysis'),
    ]
    
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='photo_analyses')
    photo = models.ImageField(upload_to='osint_photos/%Y/%m/%d/')
    original_filename = models.CharField(max_length=255)
    
    # AI Detection Results
    ai_detection_status = models.CharField(max_length=20, choices=AI_DETECTION_CHOICES, default='pending')
    ai_confidence_score = models.FloatField(null=True, blank=True)  # 0-100
    ai_detection_details = models.JSONField(default=dict, blank=True)
    
    # Reverse Image Search Results
    reverse_search_results = models.JSONField(default=dict, blank=True)
    social_media_matches = models.JSONField(default=list, blank=True)
    
    # Metadata
    image_hash = models.CharField(max_length=128, blank=True)  # For duplicate detection
    exif_data = models.JSONField(default=dict, blank=True)
    image_metadata = models.JSONField(default=dict, blank=True)  # dimensions, format, etc.
    
    # Analysis status
    analysis_completed = models.BooleanField(default=False)
    analysis_error = models.TextField(blank=True)
    
    timestamp = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['-timestamp']
        verbose_name_plural = 'Photo Analyses'
    
    def __str__(self):
        return f"{self.user.username} - {self.original_filename} - {self.ai_detection_status}"


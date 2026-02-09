from django.db import models
from django.contrib.auth import get_user_model
from django.utils import timezone

User = get_user_model()

class Artist(models.Model):
    """Store artist/author information"""
    name = models.CharField(max_length=255)
    bio = models.TextField(blank=True, null=True)
    country = models.CharField(max_length=100, blank=True, null=True)
    birth_date = models.DateField(blank=True, null=True)
    genres = models.CharField(max_length=500, blank=True, null=True)  # Comma-separated
    spotify_id = models.CharField(max_length=100, blank=True, null=True)
    image_url = models.URLField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['name']
    
    def __str__(self):
        return self.name


class Track(models.Model):
    """Store track/song information"""
    title = models.CharField(max_length=255)
    artist = models.ForeignKey(Artist, on_delete=models.CASCADE, related_name='tracks')
    album = models.CharField(max_length=255, blank=True, null=True)
    duration_ms = models.IntegerField(help_text="Duration in milliseconds")
    release_date = models.DateField(blank=True, null=True)
    genre = models.CharField(max_length=200, blank=True, null=True)
    language = models.CharField(max_length=50, blank=True, null=True)
    
    # Platform links
    spotify_id = models.CharField(max_length=100, blank=True, null=True)
    spotify_url = models.URLField(blank=True, null=True)
    youtube_id = models.CharField(max_length=100, blank=True, null=True)
    youtube_url = models.URLField(blank=True, null=True)
    apple_music_url = models.URLField(blank=True, null=True)
    soundcloud_url = models.URLField(blank=True, null=True)
    
    # Metadata
    isrc = models.CharField(max_length=50, blank=True, null=True, help_text="International Standard Recording Code")
    popularity = models.IntegerField(default=0, help_text="Popularity score 0-100")
    preview_url = models.URLField(blank=True, null=True, help_text="30-second preview URL")
    cover_art_url = models.URLField(blank=True, null=True)
    
    # Audio features
    tempo = models.FloatField(blank=True, null=True)
    key = models.IntegerField(blank=True, null=True)
    mode = models.IntegerField(blank=True, null=True)  # 0=minor, 1=major
    energy = models.FloatField(blank=True, null=True)
    danceability = models.FloatField(blank=True, null=True)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['-popularity', 'title']
        unique_together = ['title', 'artist']
    
    def __str__(self):
        return f"{self.title} - {self.artist.name}"
    
    def get_duration_display(self):
        """Convert milliseconds to MM:SS format"""
        seconds = self.duration_ms // 1000
        minutes = seconds // 60
        seconds = seconds % 60
        return f"{minutes}:{seconds:02d}"


class AudioFingerprint(models.Model):
    """Store audio fingerprints for recognition"""
    track = models.ForeignKey(Track, on_delete=models.CASCADE, related_name='fingerprints')
    fingerprint_hash = models.CharField(max_length=255, db_index=True)
    time_offset = models.FloatField(help_text="Time offset in seconds within the track")
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        indexes = [
            models.Index(fields=['fingerprint_hash']),
            models.Index(fields=['track', 'time_offset']),
        ]
    
    def __str__(self):
        return f"Fingerprint for {self.track.title} at {self.time_offset}s"


class RecognitionHistory(models.Model):
    """Store user recognition history"""
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='recognitions', null=True, blank=True)
    track = models.ForeignKey(Track, on_delete=models.SET_NULL, null=True, blank=True)
    
    # Recognition details
    confidence_score = models.FloatField(help_text="Confidence score 0-1")
    matched_at = models.DateTimeField(default=timezone.now)
    duration_recorded = models.FloatField(help_text="Duration of recorded audio in seconds")
    
    # Audio file
    audio_file = models.FileField(upload_to='recognition_samples/', blank=True, null=True)
    
    # Location data
    latitude = models.FloatField(blank=True, null=True)
    longitude = models.FloatField(blank=True, null=True)
    location_name = models.CharField(max_length=255, blank=True, null=True)
    
    class Meta:
        ordering = ['-matched_at']
        verbose_name_plural = "Recognition histories"
    
    def __str__(self):
        track_name = self.track.title if self.track else "Unknown"
        return f"{track_name} - {self.matched_at.strftime('%Y-%m-%d %H:%M')}"


class UserFavorite(models.Model):
    """Store user favorite tracks"""
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='favorite_tracks')
    track = models.ForeignKey(Track, on_delete=models.CASCADE, related_name='favorited_by')
    added_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        unique_together = ['user', 'track']
        ordering = ['-added_at']
    
    def __str__(self):
        return f"{self.user.username} - {self.track.title}"


from django.contrib import admin
from .models import Artist, Track, AudioFingerprint, RecognitionHistory, UserFavorite


@admin.register(Artist)
class ArtistAdmin(admin.ModelAdmin):
    list_display = ['name', 'country', 'genres', 'created_at']
    search_fields = ['name', 'country', 'genres']
    list_filter = ['country', 'created_at']
    date_hierarchy = 'created_at'


@admin.register(Track)
class TrackAdmin(admin.ModelAdmin):
    list_display = ['title', 'artist', 'album', 'genre', 'popularity', 'created_at']
    search_fields = ['title', 'artist__name', 'album', 'genre']
    list_filter = ['genre', 'release_date', 'popularity']
    date_hierarchy = 'created_at'
    raw_id_fields = ['artist']


@admin.register(AudioFingerprint)
class AudioFingerprintAdmin(admin.ModelAdmin):
    list_display = ['track', 'fingerprint_hash', 'time_offset', 'created_at']
    search_fields = ['fingerprint_hash', 'track__title']
    list_filter = ['created_at']
    raw_id_fields = ['track']


@admin.register(RecognitionHistory)
class RecognitionHistoryAdmin(admin.ModelAdmin):
    list_display = ['user', 'track', 'confidence_score', 'matched_at', 'location_name']
    search_fields = ['user__username', 'track__title', 'location_name']
    list_filter = ['matched_at', 'confidence_score']
    date_hierarchy = 'matched_at'
    raw_id_fields = ['user', 'track']


@admin.register(UserFavorite)
class UserFavoriteAdmin(admin.ModelAdmin):
    list_display = ['user', 'track', 'added_at']
    search_fields = ['user__username', 'track__title']
    list_filter = ['added_at']
    date_hierarchy = 'added_at'
    raw_id_fields = ['user', 'track']


"""
URL patterns for audio recognition with full CRUD functionality
"""
from django.urls import path
from . import views

urlpatterns = [
    # Main recognition page
    path('', views.audio_recognition_home, name='audio_recognition_home'),
    
    # Recognition API
    path('recognize/', views.recognize_audio, name='recognize_audio'),
    
    # Track CRUD operations
    path('tracks/', views.all_tracks, name='all_tracks'),
    path('track/<int:track_id>/', views.track_detail, name='track_detail'),
    path('track/<int:track_id>/update/', views.track_update, name='track_update'),
    path('track/<int:track_id>/delete/', views.track_delete, name='track_delete'),
    
    # Artist views
    path('artist/<int:artist_id>/', views.artist_detail, name='artist_detail'),
    
    # User features
    path('favorites/', views.favorites_list, name='favorites_list'),
    path('favorite/toggle/', views.toggle_favorite, name='toggle_favorite'),
    path('history/', views.recognition_history, name='recognition_history'),
    path('statistics/', views.statistics, name='statistics'),
    
    # Search API
    path('api/search/', views.search_api, name='search_api'),
]

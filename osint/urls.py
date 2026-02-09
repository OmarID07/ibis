from django.urls import path
from . import views

app_name = 'osint'

urlpatterns = [
    path('', views.osint_dashboard, name='dashboard'),
    path('username/', views.username_search, name='username_search'),
    path('email/', views.email_search, name='email_search'),
    path('phone/', views.phone_search, name='phone_search'),
    path('hashtag/', views.hashtag_search, name='hashtag_search'),
    path('social-searcher/', views.social_searcher, name='social_searcher'),
    path('history/', views.search_history, name='history'),
    path('delete/<int:search_id>/', views.delete_search, name='delete_search'),
    
    # Photo Analysis URLs
    path('photo-analysis/', views.photo_analysis_dashboard, name='photo_analysis'),
    path('detect-ai/', views.detect_ai_image, name='detect_ai'),
    path('reverse-search/', views.reverse_image_search, name='reverse_search'),
    path('combined-analysis/', views.combined_photo_analysis, name='combined_analysis'),
    path('photo/<int:photo_id>/', views.photo_detail, name='photo_detail'),
    path('photo/delete/<int:photo_id>/', views.delete_photo_analysis, name='delete_photo'),
]

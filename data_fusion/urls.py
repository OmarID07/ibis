from django.urls import path
from . import views

app_name = 'data_fusion'

urlpatterns = [
    path('', views.dashboard_view, name='data_fusion_dashboard'), 
    path('ingest/', views.DataIngestionView.as_view(), name='data_ingest'),
    path('correlate/', views.CorrelationView.as_view(), name='correlate'),
    path('detect-patterns/', views.PatternDetectionView.as_view(), name='detect_patterns'),
]

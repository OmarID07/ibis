from django.urls import path
from . import views

app_name = 'threat_analysis'

urlpatterns = [
    # HTML Views
    path('dashboard/', views.dashboard_view, name='dashboard'),
    path('anomalies-details/', views.anomaly_details_view, name='anomaly_details'),
    path('threat-report/<str:entity_id>/', views.threat_report_detail_view, name='threat_report_detail'),
    
    # API Endpoints
    path('api/anomalies/', views.AnomalyDetectionView.as_view(), name='api_anomalies'),
    path('api/behavior/', views.BehaviorAnalysisView.as_view(), name='api_behavior_analysis'),
    path('api/threat-report/<str:entity_id>/', views.ThreatReportView.as_view(), name='api_threat_report'),
    path('api/threat-score/<str:entity_id>/', views.EntityThreatScoreView.as_view(), name='api_threat_score'),
]

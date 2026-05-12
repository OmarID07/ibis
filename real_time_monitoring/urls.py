from django.urls import path
from . import views

urlpatterns = [
    path('alert/create/', views.CreateAlertView.as_view(), name='create_alert'),
    path('monitoring/status/', views.MonitoringStatusView.as_view(), name='monitoring_status'),
]

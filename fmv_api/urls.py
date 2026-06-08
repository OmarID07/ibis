from django.urls import path
from . import views

urlpatterns = [
    path('health/', views.health_check, name='fmv_health'),
    path('parse/', views.parse_fmv, name='parse_fmv'),
    path('settings/', views.get_video_settings, name='fmv_settings'),
    path('export/geojson/', views.export_path_geojson, name='export_geojson'),
]

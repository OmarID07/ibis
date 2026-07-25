"""
URL configuration for kdfgeoint project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/5.2/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from drf_spectacular.views import SpectacularAPIView, SpectacularSwaggerView, SpectacularRedocView

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', include('geoint_app.urls')),
    path('', include('account.urls')),
    path("dashboard/", include("dashboard.urls")),
    path('kibo/', include('ibis_project.urls')),
    path("osint/", include("osint.urls")),
    path("audio/", include("audio_recognition.urls")),
    path("green-garden/", include("green_garden.urls")),
    path('map/', include('geoint_map.urls', namespace='geoint_map')),
    path('api/cesium/', include('cesium_tools.urls', namespace='cesium_tools')),
  
    # ArcGIS AllSource APIs
    path('api/intelligence/', include('intelligence.urls')),
    path('api/fusion/', include('data_fusion.urls')),
    path('api/threat/', include('threat_analysis.urls')),
    path('api/monitoring/', include('real_time_monitoring.urls')),
    
    
    # REST Framework
    path('api/auth/', include('rest_framework.urls')),
    # FMV API
    path('api/fmv/', include('fmv_api.urls')),
    
    # API Documentation
    path('api/schema/', SpectacularAPIView.as_view(), name='schema'),
    path('api/docs/', SpectacularSwaggerView.as_view(url_name='schema'), name='swagger-ui'),
    path('api/redoc/', SpectacularRedocView.as_view(url_name='schema'), name='redoc'),

    # kdfgeoint/urls.py
    path('threat-analysis/', include('threat_analysis.urls')),

    path('data-fusion/', include('data_fusion.urls')),
    
    # path("reverse-image/", include("reverse_image_search.urls")),
    # path('accounts/', include('allauth.urls')),  # 👈 this is the important line
] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)


from django.urls import path

from . import views

urlpatterns = [
    path('upload/', views.upload_image, name='reverse_upload'),
    path('result/', views.search_result, name='reverse_result'),
    path('dashboard/', views.dashboard_reverse_image_search, name='reverse_dashboard'),
]

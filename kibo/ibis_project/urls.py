from django.contrib import admin
from django.urls import path
from core import views

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', views.dashboard, name='dashboard'),
    path('boundaries/', views.boundary_list, name='boundary_list'),
    path('boundaries/new/', views.boundary_create, name='boundary_create'),
    path('boundaries/<int:pk>/', views.boundary_detail, name='boundary_detail'),
    path('beacons/', views.beacon_list, name='beacon_list'),
    path('beacons/new/', views.beacon_create, name='beacon_create'),
    path('documents/', views.document_list, name='document_list'),
    path('documents/new/', views.document_create, name='document_create'),
    path('treaties/', views.treaty_list, name='treaty_list'),
    path('treaties/new/', views.treaty_create, name='treaty_create'),
    path('map/', views.map_view, name='map_view'),
]

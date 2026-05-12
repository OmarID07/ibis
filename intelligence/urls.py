from django.urls import path, include
from rest_framework.routers import DefaultRouter
from . import views

router = DefaultRouter()
router.register(r'entities', views.EntityViewSet)
router.register(r'patterns', views.PatternViewSet)

urlpatterns = [
    path('api/', include(router.urls)),
    path('network/', views.entity_network_view, name='entity_network'),
]

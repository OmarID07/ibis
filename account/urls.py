from django.urls import path
from . import views


app_name = "account"

urlpatterns = [
    # Authentication
    path('login/', views.login_view, name='login_view'),
    path('logout/', views.logout_view, name='logout'),
    path('forget/', views.forget, name='forget'),
    path('password-reset-done/', views.password_reset_done, name='password_reset_done'),
    path('reset/<uidb64>/<token>/', views.password_reset_confirm, name='password_reset_confirm'),
    path('password-reset-complete/', views.password_reset_complete, name='password_reset_complete'),
    
    # Role-based dashboards
    path('admin/dashboard/', views.adminpage, name='adminpage'),
    path('editor/dashboard/', views.editorpage, name='editorpage'),
    path('viewer/dashboard/', views.viewerpage, name='viewerpage'),
    
    # User Management
    path('admin/users/', views.user_list, name='user_list'),
    path('admin/users/add/', views.add_user_view, name='add_user'),
    path('admin/users/<int:user_id>/edit/', views.edit_user, name='edit_user'),
    path('admin/users/<int:user_id>/delete/', views.delete_user, name='delete_user'),
    
    # Incident Management (will be implemented)
    path('admin/incidents/', views.incident_list, name='incident_list'),
    path('admin/incidents/add/', views.add_incident, name='add_incident'),
    path('admin/incidents/<int:incident_id>/', views.incident_detail, name='incident_detail'),
    
    # Reports
    path('admin/reports/', views.reports_list, name='reports_list'),
    path('admin/reports/generate/', views.generate_report, name='generate_report'),
    
    # Analytics & Maps
    path('admin/analytics/', views.analytics_view, name='analytics'),
    path('admin/map/', views.map_view, name='map_view'),
    
    # Profile Management
    path('profile/', views.profile_view, name='profile_view'),
    path('profile/edit/', views.profile_edit, name='profile_edit'),
    path('profile/settings/', views.profile_settings, name='profile_settings'),
]
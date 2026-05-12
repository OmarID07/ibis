from django.urls import path
from . import views
from .views import incident_geojson
from .views import filtered_incidents

app_name = 'dashboard'

urlpatterns = [
    path("", views.dashboard_view, name="dashboard"),
    path("api/event-type-data/", views.event_type_data, name="event_type_data"),
    path("api/time-chart-data/", views.time_chart_data, name="time_chart_data"),
    path("api/incidents-geojson/", incident_geojson, name="incident_geojson"),
    path("api/incidents/", views.filtered_incidents, name="filtered_incidents"),
    path("api/incident/<int:incident_id>/", views.get_incident_details, name="get_incident_details"),
    path('api/event-types/', views.get_event_types, name='get_event_types'),
    path('api/fits/', views.get_fits, name='get_fits'),
    path('api/locations/', views.get_locations, name='get_locations'),
    
    # List views
    path('incidents/', views.incidents_list, name='incidents_list'),
    path('incidents/add/', views.incident_add, name='incident_add'),
    path('incidents/bulk-upload/', views.bulk_upload_incidents, name='bulk_upload_incidents'),
    path('incidents/template/', views.download_incident_template, name='download_incident_template'),
    path('incidents/edit/<int:incident_id>/', views.incident_edit, name='incident_edit'),
    path('locations/', views.locations_list, name='locations_list'),
    path('locations/edit/<int:location_id>/', views.location_edit, name='location_edit'),
    path('locations/delete/<int:location_id>/', views.location_delete, name='location_delete'),
    path('event-types/', views.event_types_list, name='event_types_list'),
    path('fits/', views.fits_list, name='fits_list'),
    path('fits/edit/<int:fit_id>/', views.fit_edit, name='fit_edit'),
    path('fits/delete/<int:fit_id>/', views.fit_delete, name='fit_delete'),
    path('countries/', views.countries_list, name='countries_list'),
    path('countries/edit/<int:country_id>/', views.country_edit, name='country_edit'),
    path('countries/delete/<int:country_id>/', views.country_delete, name='country_delete'),
    path('analytics/', views.analytics_view, name='analytics'),
    path('export/', views.export_data_view, name='export_data'),
    
    # Export views
    path('export/incidents/csv/', views.export_incidents_csv, name='export_incidents_csv'),
    path('export/incidents/geojson/', views.export_incidents_geojson, name='export_incidents_geojson'),
    path('export/incidents/pdf/', views.export_incidents_pdf, name='export_incidents_pdf'),
    path('export/locations/csv/', views.export_locations_csv, name='export_locations_csv'),
    path('export/locations/geojson/', views.export_locations_geojson, name='export_locations_geojson'),
    path('export/locations/pdf/', views.export_locations_pdf, name='export_locations_pdf'),
    path('export/event-types/csv/', views.export_event_types_csv, name='export_event_types_csv'),
    path('export/event-types/pdf/', views.export_event_types_pdf, name='export_event_types_pdf'),
    path('export/fits/csv/', views.export_fits_csv, name='export_fits_csv'),
    path('export/fits/pdf/', views.export_fits_pdf, name='export_fits_pdf'),
    path('export/countries/csv/', views.export_countries_csv, name='export_countries_csv'),
    path('export/countries/pdf/', views.export_countries_pdf, name='export_countries_pdf'),
    
    # User management
    path('users/', views.users_list, name='users_list'),
    path('users/add/', views.user_add, name='user_add'),
    path('users/edit/<int:user_id>/', views.user_edit, name='user_edit'),
    path('users/delete/<int:user_id>/', views.user_delete, name='user_delete'),
    
    # CCTV Photo Finder
    path('photo-finder/', views.photo_finder_view, name='photo_finder'),
    path('photo-finder/search/', views.photo_finder_search, name='photo_finder_search'),
    path('photo-finder/results/<int:search_id>/', views.photo_finder_results, name='photo_finder_results'),
    
    path('fmv/', views.fmv_view, name='fmv'),
    path('oriented-imagery/', views.oriented_imagery_view, name='oriented_imagery'),
    path('phone-tracker/', views.phone_tracker_view, name='phone_tracker'),
    path('map-3d/', views.map_3d_view, name='map_3d'),
    
    # Phone Tracking API
    path('api/phone/add/', views.add_phone_api, name='add_phone_api'),
    path('api/phone/list/', views.get_tracked_phones_api, name='get_tracked_phones_api'),
    path('api/phone/update/', views.update_phone_location_api, name='update_phone_location_api'),
    path('api/phone/remove/<int:phone_id>/', views.remove_phone_api, name='remove_phone_api'),

    #cladensitine photo
    path('api/field-capture/', views.field_capture_save, name='field_capture_save'),

]

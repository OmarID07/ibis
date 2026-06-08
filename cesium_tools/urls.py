"""
cesium_tools/urls.py
────────────────────
All URL routes for the cesium_tools app.
Include in your project's urls.py with:
    path("cesium/", include("cesium_tools.urls")),
"""

from django.urls import path
from . import views

app_name = "cesium_tools"

urlpatterns = [

    # ── Page views ────────────────────────────────────────────────────────────
    path("",            views.cesium_viewer,  name="viewer"),
    path("map/",        views.map_3d_view,    name="map_3d"),

    # ── Terrain layers ────────────────────────────────────────────────────────
    path("api/terrain/layers/",   views.list_terrain_layers, name="terrain_layers"),
    path("api/terrain/",          views.cesium_terrain_api,  name="terrain_api"),   # legacy compat

    # ── Terrain analysis ──────────────────────────────────────────────────────
    path("api/analysis/slope/",    views.analyze_slope,    name="analyze_slope"),
    path("api/analysis/aspect/",   views.analyze_aspect,   name="analyze_aspect"),
    path("api/analysis/profile/",  views.analyze_profile,  name="analyze_profile"),
    path("api/analysis/viewshed/", views.analyze_viewshed, name="analyze_viewshed"),

    # ── 3-D assets ────────────────────────────────────────────────────────────
    path("api/assets/",                     views.list_assets,   name="list_assets"),
    path("api/assets/import/",              views.import_asset,  name="import_asset"),
    path("api/assets/<int:asset_id>/",      views.update_asset,  name="update_asset"),
    path("api/assets/<int:asset_id>/delete/", views.delete_asset, name="delete_asset"),

    # ── Annotations ───────────────────────────────────────────────────────────
    path("api/annotations/", views.cesium_annotations_api, name="annotations"),

    # ── Cesium platform config ────────────────────────────────────────────────
    path("api/cesium/capabilities/",               views.cesium_platform_capabilities, name="capabilities"),
    path("api/cesium/ion-assets/",                 views.ion_assets_list,              name="ion_assets"),
    path("api/cesium/ion-assets/<int:asset_id>/",  views.ion_asset_info,               name="ion_asset_info"),

    # ── Unreal Engine bridge ──────────────────────────────────────────────────
    path("api/unreal/webhook/", views.unreal_webhook, name="unreal_webhook"),

    # ── Health ────────────────────────────────────────────────────────────────
    path("api/health/", views.health_check, name="health"),

        # ── Incident Analysis ─────────────────────────────────────────────────
    path("api/incidents/",          views.incidents_geojson,      name="incidents_geojson"),
    path("api/incidents/hotspots/", views.incidents_hotspots,     name="incidents_hotspots"),
    path("api/incidents/trends/",   views.incidents_time_trends,  name="incidents_time_trends"),
    path("api/incidents/radius/",   views.incidents_radius_search,name="incidents_radius_search"),
]
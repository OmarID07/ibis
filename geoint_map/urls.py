from django.urls import path
from . import views

app_name = "geoint_map"

urlpatterns = [
    # ── Main map page ─────────────────────────────────────────────
    path("",                    views.map_view,       name="map"),

    # ── Marker endpoints ──────────────────────────────────────────
    path("api/markers/",        views.markers_api,    name="markers_api"),
    path("api/markers/create/", views.marker_create,  name="marker_create"),
    path("api/markers/<int:pk>/delete/", views.marker_delete, name="marker_delete"),

    # ── Bookmark endpoints ────────────────────────────────────────
    path("api/bookmarks/",             views.bookmarks_api,    name="bookmarks_api"),
    path("api/bookmarks/create/",      views.bookmark_create,  name="bookmark_create"),
    path("api/bookmarks/<int:pk>/delete/", views.bookmark_delete, name="bookmark_delete"),

    # ── Area of Interest endpoints ────────────────────────────────
    path("api/aoi/create/",            views.aoi_create,  name="aoi_create"),
    path("api/aoi/<int:pk>/delete/",   views.aoi_delete,  name="aoi_delete"),
]

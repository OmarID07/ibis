import json
from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods

from .models import MapBookmark, MapMarker, AreaOfInterest


# ── Main map view ─────────────────────────────────────────────────────────────

@login_required
def map_view(request):
    """Primary full-screen satellite map view."""
    bookmarks = MapBookmark.objects.filter(created_by=request.user).order_by("-created_at")[:20]
    markers   = MapMarker.objects.filter(is_active=True)
    areas     = AreaOfInterest.objects.filter(is_active=True)

    context = {
        "bookmarks":      bookmarks,
        "markers":        markers,
        "areas":          areas,
        "markers_json":   json.dumps(_markers_to_geojson(markers)),
        "areas_json":     json.dumps(_areas_to_geojson(areas)),
    }
    return render(request, "geoint_map/map.html", context)


# ── Marker API ────────────────────────────────────────────────────────────────

@login_required
@require_http_methods(["GET"])
def markers_api(request):
    """Return all active markers as GeoJSON FeatureCollection."""
    markers = MapMarker.objects.filter(is_active=True)
    return JsonResponse(_markers_to_geojson(markers), safe=False)


@login_required
@require_http_methods(["POST"])
def marker_create(request):
    try:
        data = json.loads(request.body)
        marker = MapMarker.objects.create(
            title=data.get("title", "Unnamed Marker"),
            description=data.get("description", ""),
            latitude=float(data["lat"]),
            longitude=float(data["lng"]),
            severity=data.get("severity", "medium"),
            color=data.get("color", "#e63946"),
            shape=data.get("shape", "circle"),
            created_by=request.user,
        )
        return JsonResponse({"status": "ok", "id": marker.id, "message": "Marker saved."})
    except Exception as exc:
        return JsonResponse({"status": "error", "message": str(exc)}, status=400)


@login_required
@require_http_methods(["DELETE"])
def marker_delete(request, pk):
    marker = get_object_or_404(MapMarker, pk=pk, created_by=request.user)
    marker.delete()
    return JsonResponse({"status": "ok", "message": "Marker deleted."})


# ── Bookmark API ──────────────────────────────────────────────────────────────

@login_required
@require_http_methods(["POST"])
def bookmark_create(request):
    try:
        data = json.loads(request.body)
        bm = MapBookmark.objects.create(
            name=data.get("name", "Unnamed Location"),
            description=data.get("description", ""),
            latitude=float(data["lat"]),
            longitude=float(data["lng"]),
            zoom_level=int(data.get("zoom", 10)),
            layer=data.get("layer", "esri_satellite"),
            created_by=request.user,
        )
        return JsonResponse({
            "status": "ok", "id": bm.id,
            "name": bm.name, "lat": bm.latitude,
            "lng": bm.longitude, "zoom": bm.zoom_level,
            "layer": bm.layer,
        })
    except Exception as exc:
        return JsonResponse({"status": "error", "message": str(exc)}, status=400)


@login_required
@require_http_methods(["DELETE"])
def bookmark_delete(request, pk):
    bm = get_object_or_404(MapBookmark, pk=pk, created_by=request.user)
    bm.delete()
    return JsonResponse({"status": "ok"})


@login_required
@require_http_methods(["GET"])
def bookmarks_api(request):
    bms = MapBookmark.objects.filter(created_by=request.user).values(
        "id", "name", "latitude", "longitude", "zoom_level", "layer"
    )
    return JsonResponse(list(bms), safe=False)


# ── Area of Interest API ──────────────────────────────────────────────────────

@login_required
@require_http_methods(["POST"])
def aoi_create(request):
    try:
        data = json.loads(request.body)
        aoi = AreaOfInterest.objects.create(
            name=data.get("name", "Unnamed Area"),
            description=data.get("description", ""),
            geojson=data["geojson"],
            color=data.get("color", "#2563eb"),
            opacity=float(data.get("opacity", 0.25)),
            created_by=request.user,
        )
        return JsonResponse({"status": "ok", "id": aoi.id})
    except Exception as exc:
        return JsonResponse({"status": "error", "message": str(exc)}, status=400)


@login_required
@require_http_methods(["DELETE"])
def aoi_delete(request, pk):
    aoi = get_object_or_404(AreaOfInterest, pk=pk, created_by=request.user)
    aoi.delete()
    return JsonResponse({"status": "ok"})


# ── Helpers ───────────────────────────────────────────────────────────────────

def _markers_to_geojson(markers):
    features = []
    for m in markers:
        features.append({
            "type": "Feature",
            "geometry": {"type": "Point", "coordinates": [m.longitude, m.latitude]},
            "properties": {
                "id":          m.id,
                "title":       m.title,
                "description": m.description,
                "severity":    m.severity,
                "color":       m.color,
                "shape":       m.shape,
                "created_at":  m.created_at.strftime("%Y-%m-%d %H:%M"),
            },
        })
    return {"type": "FeatureCollection", "features": features}


def _areas_to_geojson(areas):
    features = []
    for a in areas:
        feat = dict(a.geojson)
        feat.setdefault("properties", {})
        feat["properties"].update({"id": a.id, "name": a.name, "color": a.color, "opacity": a.opacity})
        features.append(feat)
    return {"type": "FeatureCollection", "features": features}

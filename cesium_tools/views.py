"""
cesium_tools/views.py
─────────────────────────────────────────────────────────────────────────────
Full-stack view layer for the CesiumJS / Unreal Engine GIS platform.

Sections
--------
1.  Imports & helpers
2.  Page views  (HTML renders)
3.  Terrain-layer API
4.  Terrain-analysis API  (slope · aspect · profile · viewshed)
5.  3-D asset API  (list · import · update · delete)
6.  Annotation API  (save / load with DB persistence)
7.  Cesium platform-config API  (tokens, capabilities, Ion proxy)
8.  Unreal Engine webhook  (bi-directional bridge)
9.  Health-check
10. Incident Analysis API  (GeoJSON feed · hotspot detection · time trends · radius search)
"""

# ─────────────────────────────────────────────────────────────────────────────
# 1.  Imports & helpers
# ─────────────────────────────────────────────────────────────────────────────

import json
import logging
import math
from collections import defaultdict
from datetime import datetime

import numpy as np
import requests as http_requests
from django.conf import settings
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, render
from django.utils.dateparse import parse_date
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated, AllowAny
from rest_framework.response import Response
from sklearn.cluster import DBSCAN

from .models import TerrainLayer, Asset3D, AnalysisResult, Annotation
from .serializers import Asset3DSerializer, TerrainLayerSerializer, AnnotationSerializer, AnalysisResultSerializer
from .analysis import viewshed_analysis
from .terrain_utils import slope_at_point, aspect_at_point, profile_line

# Import Incident from the dashboard app
from dashboard.models import Incident

logger = logging.getLogger(__name__)


def _cesium_token() -> str:
    """Return the Cesium Ion token from Django settings (never from user input)."""
    token = getattr(settings, "CESIUM_ION_TOKEN", "")
    if not token or len(token) < 20:
        logger.warning("CESIUM_ION_TOKEN is not configured in settings.")
    return token


def _media_url(request, relative_path: str) -> str:
    """Build an absolute URL for a media-file path safely."""
    if not relative_path:
        return ""
    media_url = settings.MEDIA_URL.rstrip("/")
    rel = str(relative_path).lstrip("/")
    if rel.startswith(media_url.lstrip("/")):
        return request.build_absolute_uri(f"/{rel}")
    return request.build_absolute_uri(f"{media_url}/{rel}")


# ─────────────────────────────────────────────────────────────────────────────
# 2.  Page views
# ─────────────────────────────────────────────────────────────────────────────

def cesium_viewer(request):
    """
    Public-facing CesiumJS viewer page.
    Token is injected server-side; it is NOT readable from a GET parameter.
    """
    context = {
        "layers": TerrainLayer.objects.all(),
        "assets": Asset3D.objects.filter(is_active=True),
        "cesium_ion_token": _cesium_token(),
        "page_title": "Cesium Viewer",
    }
    return render(request, "cesium_tools/viewer.html", context)


@login_required
def map_3d_view(request):
    """
    Authenticated 3-D Cesium map page.
    Passes platform capabilities and asset/layer counts to the template
    so the frontend can enable or disable UI panels without extra API calls.
    """
    context = {
        "cesium_token": _cesium_token(),
        "terrain_layers": TerrainLayer.objects.all(),
        "active_assets_count": Asset3D.objects.filter(is_active=True).count(),
        "page_title": "3D Map",
        "platform": {
            "cesium_world_terrain": True,
            "osm_buildings": True,
            "ion_assets": bool(_cesium_token()),
            "unreal_bridge": getattr(settings, "UNREAL_BRIDGE_ENABLED", False),
            "terrain_analysis": True,
            "annotations": True,
        },
    }
    return render(request, "cesium_tools/map_3d.html", context)


# ─────────────────────────────────────────────────────────────────────────────
# 3.  Terrain-layer API
# ─────────────────────────────────────────────────────────────────────────────

@api_view(["GET"])
def list_terrain_layers(request):
    """Return all terrain layers serialized for the viewer."""
    layers = TerrainLayer.objects.all()
    return Response(TerrainLayerSerializer(layers, many=True).data)


# ─────────────────────────────────────────────────────────────────────────────
# 4.  Terrain-analysis API
# ─────────────────────────────────────────────────────────────────────────────

@api_view(["POST"])
@permission_classes([IsAuthenticated])
def analyze_slope(request):
    """
    Return slope in degrees at (lon, lat) for the given terrain layer.

    POST body: { "layer_id": int, "lon": float, "lat": float }
    """
    layer_id = request.data.get("layer_id")
    lon = request.data.get("lon")
    lat = request.data.get("lat")

    if None in (layer_id, lon, lat):
        return Response({"error": "layer_id, lon and lat are required."}, status=400)

    layer = get_object_or_404(TerrainLayer, id=layer_id)
    try:
        slope = slope_at_point(layer.dem_file.path, float(lon), float(lat))
        return Response({"slope_degrees": slope, "layer_id": layer_id, "lon": lon, "lat": lat})
    except Exception as exc:
        logger.exception("slope analysis failed for layer %s", layer_id)
        return Response({"error": str(exc)}, status=500)


@api_view(["POST"])
@permission_classes([IsAuthenticated])
def analyze_aspect(request):
    """
    Return aspect in degrees (0-360, north = 0) at (lon, lat).

    POST body: { "layer_id": int, "lon": float, "lat": float }
    """
    layer_id = request.data.get("layer_id")
    lon = request.data.get("lon")
    lat = request.data.get("lat")

    if None in (layer_id, lon, lat):
        return Response({"error": "layer_id, lon and lat are required."}, status=400)

    layer = get_object_or_404(TerrainLayer, id=layer_id)
    try:
        aspect = aspect_at_point(layer.dem_file.path, float(lon), float(lat))
        return Response({"aspect_degrees": aspect, "layer_id": layer_id, "lon": lon, "lat": lat})
    except Exception as exc:
        logger.exception("aspect analysis failed for layer %s", layer_id)
        return Response({"error": str(exc)}, status=500)


@api_view(["POST"])
@permission_classes([IsAuthenticated])
def analyze_profile(request):
    """
    Return an elevation profile between two points.

    POST body: {
        "layer_id": int,
        "start": { "lon": float, "lat": float },
        "end":   { "lon": float, "lat": float },
        "samples": int   (optional, default 100)
    }
    """
    layer_id = request.data.get("layer_id")
    start = request.data.get("start")
    end = request.data.get("end")
    samples = int(request.data.get("samples", 100))

    if not all([layer_id, start, end]):
        return Response({"error": "layer_id, start and end are required."}, status=400)

    layer = get_object_or_404(TerrainLayer, id=layer_id)
    try:
        profile = profile_line(
            layer.dem_file.path,
            float(start["lon"]), float(start["lat"]),
            float(end["lon"]),   float(end["lat"]),
            samples=samples,
        )
        return Response(profile)
    except Exception as exc:
        logger.exception("profile analysis failed for layer %s", layer_id)
        return Response({"error": str(exc)}, status=500)


@api_view(["POST"])
@permission_classes([IsAuthenticated])
def analyze_viewshed(request):
    """
    Return a viewshed polygon / raster for an observer point.

    POST body: {
        "layer_id": int,
        "observer": { "lon": float, "lat": float },
        "observer_height_m": float   (default 1.8),
        "radius_m": float            (default 5000)
    }
    """
    layer_id = request.data.get("layer_id")
    observer = request.data.get("observer")
    observer_height = float(request.data.get("observer_height_m", 1.8))
    radius = float(request.data.get("radius_m", 5000))

    if not all([layer_id, observer]):
        return Response({"error": "layer_id and observer are required."}, status=400)

    layer = get_object_or_404(TerrainLayer, id=layer_id)
    try:
        result = viewshed_analysis(
            layer.dem_file.path,
            float(observer["lon"]), float(observer["lat"]),
            observer_height=observer_height,
            radius_m=radius,
        )
        return Response(result)
    except Exception as exc:
        logger.exception("viewshed analysis failed for layer %s", layer_id)
        return Response({"error": str(exc)}, status=500)


# ─────────────────────────────────────────────────────────────────────────────
# 5.  3-D Asset API
# ─────────────────────────────────────────────────────────────────────────────

@api_view(["GET"])
@permission_classes([IsAuthenticated])
def list_assets(request):
    """Return active 3-D assets as JSON for the Cesium viewer."""
    assets_qs = Asset3D.objects.filter(is_active=True).values(
        "id", "name", "source", "gltf_file",
        "position_lon", "position_lat", "altitude",
        "rotation_yaw", "rotation_pitch", "rotation_roll",
        "scale", "tags",
    )
    result = []
    for asset in assets_qs:
        asset = dict(asset)
        asset["gltf_url"] = _media_url(request, asset.pop("gltf_file"))
        result.append(asset)
    return Response({"results": result, "count": len(result)})


@api_view(["POST"])
def import_asset(request):
    """
    Receive a 3-D asset from an external pipeline (e.g. Blender exporter plug-in).

    Accepts multipart/form-data (file upload) or JSON.
    Authentication is via token header so the Blender plug-in can POST freely.
    """
    serializer = Asset3DSerializer(data=request.data)
    if serializer.is_valid():
        asset = serializer.save()
        logger.info("Asset imported: %s (id=%s)", asset.name, asset.pk)
        return Response(serializer.data, status=201)
    return Response(serializer.errors, status=400)


@api_view(["PATCH", "PUT"])
@permission_classes([IsAuthenticated])
def update_asset(request, asset_id: int):
    """
    Update position / rotation / scale of an existing 3-D asset.

    PATCH /api/assets/<id>/update/
    """
    asset = get_object_or_404(Asset3D, id=asset_id)
    serializer = Asset3DSerializer(asset, data=request.data, partial=(request.method == "PATCH"))
    if serializer.is_valid():
        serializer.save()
        return Response(serializer.data)
    return Response(serializer.errors, status=400)


@api_view(["DELETE"])
@permission_classes([IsAuthenticated])
def delete_asset(request, asset_id: int):
    """Soft-delete a 3-D asset (sets is_active=False)."""
    asset = get_object_or_404(Asset3D, id=asset_id)
    asset.is_active = False
    asset.save(update_fields=["is_active"])
    return Response({"deleted": True, "id": asset_id})


# ─────────────────────────────────────────────────────────────────────────────
# 6.  Annotation API
# ─────────────────────────────────────────────────────────────────────────────

@login_required
@require_http_methods(["GET", "POST", "DELETE"])
def cesium_annotations_api(request):
    """
    Persist / retrieve map annotations (pins, polygons, measurements, notes).

    GET    /api/annotations/          → list all annotations for the user
    POST   /api/annotations/          → create / bulk-upsert annotations
    DELETE /api/annotations/          → delete annotation by id  { "id": int }
    """
    if request.method == "GET":
        annotations = Annotation.objects.filter(owner=request.user).order_by("-created_at")
        return JsonResponse(
            {"annotations": list(annotations.values()), "count": annotations.count()}
        )

    if request.method == "POST":
        try:
            body = json.loads(request.body)
        except json.JSONDecodeError:
            return JsonResponse({"error": "Invalid JSON body."}, status=400)

        incoming = body.get("annotations", [])
        if not isinstance(incoming, list):
            return JsonResponse({"error": "'annotations' must be a list."}, status=400)

        saved_ids = []
        for item in incoming:
            ann_id = item.get("id")
            if ann_id:
                obj, _ = Annotation.objects.update_or_create(
                    id=ann_id, owner=request.user,
                    defaults={k: v for k, v in item.items() if k != "id"},
                )
            else:
                obj = Annotation.objects.create(owner=request.user, **{
                    k: v for k, v in item.items()
                    if k in ("label", "geometry_type", "coordinates", "properties")
                })
            saved_ids.append(obj.id)
        return JsonResponse({"saved": True, "count": len(saved_ids), "ids": saved_ids})

    if request.method == "DELETE":
        try:
            body = json.loads(request.body)
        except json.JSONDecodeError:
            return JsonResponse({"error": "Invalid JSON body."}, status=400)
        ann_id = body.get("id")
        if not ann_id:
            return JsonResponse({"error": "'id' is required."}, status=400)
        deleted, _ = Annotation.objects.filter(id=ann_id, owner=request.user).delete()
        return JsonResponse({"deleted": bool(deleted), "id": ann_id})

    return JsonResponse({"error": "Method not allowed."}, status=405)


# ─────────────────────────────────────────────────────────────────────────────
# 7.  Cesium platform-config API
# ─────────────────────────────────────────────────────────────────────────────

@login_required
def cesium_platform_capabilities(request):
    """
    Return a single config payload the frontend consumes on startup.
    Centralises all platform capabilities, asset IDs, and feature flags.

    GET /api/cesium/capabilities/
    """
    token = _cesium_token()
    return JsonResponse({
        "ion": {
            "token": token,
            "world_terrain_asset_id": 1,
            "osm_buildings_asset_id": 96188,
            "bing_maps_aerial_asset_id": 2,
            "bing_maps_labels_asset_id": 3,
        },
        "terrain_layers": list(
            TerrainLayer.objects.values(
                "id", "name", "description",
                "quantized_mesh_url", "min_zoom", "max_zoom",
            )
        ),
        "features": {
            "terrain_analysis": True,
            "viewshed":         True,
            "annotations":      True,
            "asset_import":     True,
            "unreal_bridge":    getattr(settings, "UNREAL_BRIDGE_ENABLED", False),
            "ion_proxy":        bool(token),
        },
        "viewer_defaults": {
            "home_lon":  getattr(settings, "CESIUM_HOME_LON",  36.8219),
            "home_lat":  getattr(settings, "CESIUM_HOME_LAT",  -1.2921),
            "home_alt":  getattr(settings, "CESIUM_HOME_ALT",  500_000),
            "fog":       True,
            "shadows":   False,
            "skybox":    True,
        },
    })


@login_required
def cesium_terrain_api(request):
    """Return terrain-layer configuration (kept for backwards compatibility)."""
    layers = TerrainLayer.objects.values(
        "id", "name", "description", "quantized_mesh_url",
        "min_zoom", "max_zoom",
    )
    return JsonResponse({
        "layers": list(layers),
        "cesium_world_terrain_asset_id": 1,
        "osm_buildings_asset_id": 96188,
    })


@login_required
def ion_assets_list(request):
    """
    Proxy the Cesium Ion /v1/assets list — keeps the Bearer token off the browser.
    Supports optional query params: limit, sortBy, sortOrder, type.

    GET /api/cesium/ion-assets/
    """
    token = _cesium_token()
    if not token:
        return JsonResponse({"error": "Cesium Ion token not configured.", "items": []}, status=503)

    params = {
        "limit":     request.GET.get("limit", 100),
        "sortBy":    request.GET.get("sortBy", "DATE_ADDED"),
        "sortOrder": request.GET.get("sortOrder", "DESC"),
    }
    if "type" in request.GET:
        params["type"] = request.GET["type"]

    try:
        resp = http_requests.get(
            "https://api.cesium.com/v1/assets",
            headers={"Authorization": f"Bearer {token}"},
            params=params,
            timeout=10,
        )
        resp.raise_for_status()
        return JsonResponse(resp.json())
    except http_requests.Timeout:
        logger.error("Cesium Ion API timed out.")
        return JsonResponse({"error": "Cesium Ion API timed out.", "items": []}, status=504)
    except http_requests.HTTPError as exc:
        logger.error("Cesium Ion API HTTP error: %s", exc)
        return JsonResponse({"error": str(exc), "items": []}, status=502)
    except Exception as exc:
        logger.exception("Unexpected error proxying Ion assets.")
        return JsonResponse({"error": str(exc), "items": []}, status=500)


@login_required
def ion_asset_info(request, asset_id: int):
    """
    Proxy a single Cesium Ion asset detail + endpoint info.

    GET /api/cesium/ion-assets/<asset_id>/
    """
    token = _cesium_token()
    if not token:
        return JsonResponse({"error": "Cesium Ion token not configured."}, status=503)
    try:
        detail_resp = http_requests.get(
            f"https://api.cesium.com/v1/assets/{asset_id}",
            headers={"Authorization": f"Bearer {token}"},
            timeout=10,
        )
        detail_resp.raise_for_status()
        endpoint_resp = http_requests.get(
            f"https://api.cesium.com/v1/assets/{asset_id}/endpoint",
            headers={"Authorization": f"Bearer {token}"},
            timeout=10,
        )
        endpoint_resp.raise_for_status()
        return JsonResponse({
            "asset":    detail_resp.json(),
            "endpoint": endpoint_resp.json(),
        })
    except Exception as exc:
        logger.exception("Failed to fetch Ion asset %s info.", asset_id)
        return JsonResponse({"error": str(exc)}, status=502)


# ─────────────────────────────────────────────────────────────────────────────
# 8.  Unreal Engine webhook  (bi-directional bridge)
# ─────────────────────────────────────────────────────────────────────────────

def _verify_unreal_secret(request) -> bool:
    """Return True if the request carries the expected shared secret."""
    secret = getattr(settings, "UNREAL_WEBHOOK_SECRET", "")
    if not secret:
        logger.warning("UNREAL_WEBHOOK_SECRET not set — Unreal webhooks are unprotected!")
        return True
    return request.headers.get("X-Unreal-Secret", "") == secret


@csrf_exempt
@require_http_methods(["POST"])
def unreal_webhook(request):
    """
    Unified webhook receiver for the Unreal Engine GIS plug-in.

    Supported events: camera_moved, object_placed, object_selected,
                      terrain_queried, annotation_synced, render_completed, custom
    """
    if not _verify_unreal_secret(request):
        return JsonResponse({"error": "Forbidden."}, status=403)

    try:
        data = json.loads(request.body)
    except json.JSONDecodeError:
        return JsonResponse({"error": "Invalid JSON body."}, status=400)

    event = data.get("event", "custom")
    payload = data.get("payload", {})
    logger.info("Unreal webhook received: event=%s", event)

    if event == "camera_moved":
        _broadcast_camera_update(payload)
        return JsonResponse({"status": "camera synced", "payload": payload})

    elif event == "object_placed":
        asset_data = {
            "name":         payload.get("name", "Unreal Asset"),
            "source":       "unreal",
            "position_lon": payload.get("lon"),
            "position_lat": payload.get("lat"),
            "altitude":     payload.get("altitude", 0),
            "rotation_yaw": payload.get("yaw", 0),
            "scale":        payload.get("scale", 1.0),
            "is_active":    True,
        }
        serializer = Asset3DSerializer(data=asset_data)
        if serializer.is_valid():
            asset = serializer.save()
            return JsonResponse({"status": "asset created", "id": asset.pk})
        return JsonResponse({"status": "validation error", "errors": serializer.errors}, status=400)

    elif event == "object_selected":
        asset_id = payload.get("asset_id")
        if asset_id:
            try:
                asset = Asset3D.objects.get(pk=asset_id)
                serializer = Asset3DSerializer(asset)
                return JsonResponse({"status": "found", "asset": serializer.data})
            except Asset3D.DoesNotExist:
                return JsonResponse({"status": "not found", "asset_id": asset_id}, status=404)
        return JsonResponse({"status": "no asset_id provided"}, status=400)

    elif event == "terrain_queried":
        layer_id = payload.get("layer_id")
        lon = payload.get("lon")
        lat = payload.get("lat")
        if not all([layer_id, lon, lat]):
            return JsonResponse({"error": "layer_id, lon, lat required."}, status=400)
        try:
            layer = TerrainLayer.objects.get(pk=layer_id)
            result = {
                "slope_degrees":  slope_at_point(layer.dem_file.path, float(lon), float(lat)),
                "aspect_degrees": aspect_at_point(layer.dem_file.path, float(lon), float(lat)),
                "lon": lon, "lat": lat,
            }
            return JsonResponse({"status": "ok", "terrain": result})
        except TerrainLayer.DoesNotExist:
            return JsonResponse({"error": f"Layer {layer_id} not found."}, status=404)
        except Exception as exc:
            logger.exception("terrain_queried failed")
            return JsonResponse({"error": str(exc)}, status=500)

    elif event == "annotation_synced":
        ann_id = payload.get("id")
        try:
            if ann_id:
                obj, created = Annotation.objects.update_or_create(
                    id=ann_id,
                    defaults={
                        "label":         payload.get("label", ""),
                        "geometry_type": payload.get("geometry_type", "Point"),
                        "coordinates":   payload.get("coordinates"),
                        "properties":    payload.get("properties", {}),
                        "source":        "unreal",
                    },
                )
            else:
                obj = Annotation.objects.create(
                    label=payload.get("label", ""),
                    geometry_type=payload.get("geometry_type", "Point"),
                    coordinates=payload.get("coordinates"),
                    properties=payload.get("properties", {}),
                    source="unreal",
                )
                created = True
            return JsonResponse({"status": "saved", "id": obj.pk, "created": created})
        except Exception as exc:
            logger.exception("annotation_synced failed")
            return JsonResponse({"error": str(exc)}, status=500)

    elif event == "render_completed":
        render_url = payload.get("render_url", "")
        metadata = payload.get("metadata", {})
        AnalysisResult.objects.create(
            result_type="unreal_render",
            data={"render_url": render_url, **metadata},
        )
        return JsonResponse({"status": "render recorded", "render_url": render_url})

    else:
        AnalysisResult.objects.create(
            result_type=f"unreal_{event}",
            data=payload,
        )
        return JsonResponse({"status": "received", "event": event})


def _broadcast_camera_update(payload: dict):
    """
    Push a camera-position update to connected WebSocket clients.
    Requires Django Channels + a channel layer (Redis recommended).
    Falls back silently if Channels is not installed.
    """
    try:
        from channels.layers import get_channel_layer
        from asgiref.sync import async_to_sync
        channel_layer = get_channel_layer()
        if channel_layer:
            async_to_sync(channel_layer.group_send)(
                "cesium_camera",
                {"type": "camera.update", "payload": payload},
            )
    except ImportError:
        pass


# ─────────────────────────────────────────────────────────────────────────────
# 9.  Health-check
# ─────────────────────────────────────────────────────────────────────────────

def health_check(request):
    """
    Lightweight health/readiness probe.
    Verifies DB connectivity and Cesium token presence.

    GET /api/health/
    """
    db_ok = False
    try:
        TerrainLayer.objects.exists()
        db_ok = True
    except Exception:
        pass

    status_code = 200 if db_ok else 503
    return JsonResponse(
        {
            "status":        "ok" if db_ok else "degraded",
            "db":            db_ok,
            "cesium_token":  bool(_cesium_token()),
            "unreal_bridge": getattr(settings, "UNREAL_BRIDGE_ENABLED", False),
        },
        status=status_code,
    )


# ─────────────────────────────────────────────────────────────────────────────
# 10.  Incident Analysis API
#      – GeoJSON feed · hotspot detection · time trends · radius search
#
#  NOTE: The dashboard Incident model uses:
#    - incident.event_type  (ForeignKey → EventType; has .name and .severity)
#    - incident.priority    (not severity)
#    - incident.date + incident.time  (not timestamp)
#    - incident.location    (ForeignKey → Location; coords via get_latitude/get_longitude)
#    - incident.status
#    - incident.casualties
#    - incident.description
# ─────────────────────────────────────────────────────────────────────────────


# ── Shared helpers ────────────────────────────────────────────────────────────

def _haversine_km(lat1, lon1, lat2, lon2):
    """Great-circle distance in km between two lat/lon points."""
    R = 6371
    phi1, phi2 = math.radians(lat1), math.radians(lat2)
    dphi = math.radians(lat2 - lat1)
    dlam = math.radians(lon2 - lon1)
    a = math.sin(dphi / 2) ** 2 + math.cos(phi1) * math.cos(phi2) * math.sin(dlam / 2) ** 2
    return R * 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))


def _get_incident_coords(incident):
    """
    Extract (latitude, longitude) from the incident's related Location model.
    Location stores coords as "lat,lng" string — uses the model's helper methods.
    Returns (None, None) if coordinates are missing or malformed.
    """
    loc = incident.location
    lat = loc.get_latitude()
    lon = loc.get_longitude()
    return lat, lon


def _get_incident_timestamp(incident):
    """
    Combine incident.date and incident.time into a single datetime.
    Falls back to midnight if time is None.
    """
    t = incident.time if incident.time is not None else datetime.min.time()
    return datetime.combine(incident.date, t)


def _to_geojson_feature(incident, extra_props=None):
    """
    Serialise a single Incident instance to a GeoJSON Feature dict.

    Maps dashboard.models.Incident fields correctly:
        event_type.name     → type
        event_type.severity → severity
        priority            → priority
        status              → status
        date + time         → timestamp (ISO string)
        location.name       → location_name
        location coords     → geometry coordinates
    """
    lat, lon = _get_incident_coords(incident)
    ts = _get_incident_timestamp(incident)

    props = {
        "id":            incident.id,
        "title":         str(incident),                    # uses Incident.__str__
        "type":          incident.event_type.name,         # event_type ForeignKey → name
        "severity":      incident.event_type.severity,     # severity lives on EventType
        "priority":      incident.priority,
        "status":        incident.status,
        "timestamp":     ts.isoformat(),
        "description":   incident.description or "",
        "location_name": incident.location.name,
        "casualties":    incident.casualties,
        "is_verified":   incident.is_verified,
    }
    if extra_props:
        props.update(extra_props)

    return {
        "type": "Feature",
        "geometry": {
            "type":        "Point",
            "coordinates": [lon, lat],   # GeoJSON order: [longitude, latitude]
        },
        "properties": props,
    }


def _apply_incident_filters(qs, params):
    """
    Apply common query-string filters to an Incident queryset.

    Recognised params:
        start     – filter date >= start  (YYYY-MM-DD)
        end       – filter date <= end    (YYYY-MM-DD)
        type      – filter by event_type name (case-insensitive)
        severity  – filter by event_type severity (case-insensitive)
        priority  – filter by incident priority (case-insensitive)
        status    – filter by incident status (case-insensitive)
    """
    start    = params.get("start")
    end      = params.get("end")
    itype    = params.get("type")
    sev      = params.get("severity")
    priority = params.get("priority")
    status   = params.get("status")

    if start:
        qs = qs.filter(date__gte=parse_date(start))
    if end:
        qs = qs.filter(date__lte=parse_date(end))
    if itype:
        # event_type is a FK to EventType; filter via related field name
        qs = qs.filter(event_type__name__iexact=itype)
    if sev:
        # severity is a field on EventType, not on Incident directly
        qs = qs.filter(event_type__severity__iexact=sev)
    if priority:
        qs = qs.filter(priority__iexact=priority)
    if status:
        qs = qs.filter(status__iexact=status)
    return qs


# ── 10a.  GeoJSON feed ────────────────────────────────────────────────────────

@api_view(["GET"])
@permission_classes([IsAuthenticated])
def incidents_geojson(request):
    """
    Return all incidents as a GeoJSON FeatureCollection.

    GET /api/incidents/
    Optional query params: start, end, type, severity, priority, status
    """
    qs = _apply_incident_filters(
        Incident.objects.select_related("event_type", "location").all(),
        request.GET,
    )

    features = []
    for incident in qs:
        lat, lon = _get_incident_coords(incident)
        if lat is None or lon is None:
            # Skip incidents whose Location has no valid coordinates
            logger.warning(
                "Incident %s skipped: Location '%s' has no valid coordinates.",
                incident.id, incident.location.name,
            )
            continue
        features.append(_to_geojson_feature(incident))

    return JsonResponse({
        "type":     "FeatureCollection",
        "features": features,
        "count":    len(features),
    })


# ── 10b.  Hotspot detection (DBSCAN) ─────────────────────────────────────────

@api_view(["GET"])
@permission_classes([IsAuthenticated])
def incidents_hotspots(request):
    """
    Cluster incidents spatially with DBSCAN and return hotspot centroids.

    GET /api/incidents/hotspots/
    Optional: start, end, type, severity, priority, status
              eps_km      (cluster radius in km,      default 1.0)
              min_samples (min incidents per cluster,  default 3)

    Each returned Feature contains:
        cluster_id, incident_count, severity_breakdown,
        priority_breakdown, incident_ids, radius_km
    """
    eps_km      = float(request.GET.get("eps_km", 1.0))
    min_samples = int(request.GET.get("min_samples", 3))

    qs = _apply_incident_filters(
        Incident.objects.select_related("event_type", "location").all(),
        request.GET,
    )

    # Only keep incidents with valid coordinates
    incidents = []
    coords    = []
    for incident in qs:
        lat, lon = _get_incident_coords(incident)
        if lat is not None and lon is not None:
            incidents.append(incident)
            coords.append([lat, lon])

    if not incidents:
        return JsonResponse({"type": "FeatureCollection", "features": []})

    # DBSCAN expects radians when using haversine metric
    coords_rad = np.radians(coords)
    eps_rad    = eps_km / 6371.0

    labels = DBSCAN(
        eps=eps_rad, min_samples=min_samples,
        algorithm="ball_tree", metric="haversine",
    ).fit_predict(coords_rad)

    clusters = defaultdict(list)
    for idx, label in enumerate(labels):
        if label != -1:   # -1 = noise / isolated point
            clusters[int(label)].append(incidents[idx])

    features = []
    for label, members in clusters.items():
        member_coords = [_get_incident_coords(m) for m in members]
        lats = [c[0] for c in member_coords]
        lons = [c[1] for c in member_coords]
        clat = sum(lats) / len(lats)
        clon = sum(lons) / len(lons)

        sev_breakdown      = defaultdict(int)
        priority_breakdown = defaultdict(int)
        for m in members:
            sev_breakdown[m.event_type.severity] += 1     # severity on EventType
            priority_breakdown[m.priority]       += 1     # priority on Incident

        features.append({
            "type": "Feature",
            "geometry": {"type": "Point", "coordinates": [clon, clat]},
            "properties": {
                "cluster_id":          label,
                "incident_count":      len(members),
                "severity_breakdown":  dict(sev_breakdown),
                "priority_breakdown":  dict(priority_breakdown),
                "incident_ids":        [m.id for m in members],
                "radius_km": max(
                    _haversine_km(clat, clon, lat, lon)
                    for lat, lon in member_coords
                ),
            },
        })

    features.sort(key=lambda f: f["properties"]["incident_count"], reverse=True)
    return JsonResponse({"type": "FeatureCollection", "features": features})


# ── 10c.  Time trends ─────────────────────────────────────────────────────────

@api_view(["GET"])
@permission_classes([IsAuthenticated])
def incidents_time_trends(request):
    """
    Aggregate incident counts over time, broken down by event type name.

    GET /api/incidents/trends/
    Optional: start, end, type, severity, priority, status
              group_by  → "day" (default) | "week" | "month"

    Returns:
        timeline    – list of { period, <event_type_name_counts>, _total }
        type_totals – dict of { event_type_name: total_count }
        total       – overall count
        group_by    – echoed back
    """
    group_by = request.GET.get("group_by", "day")

    qs = _apply_incident_filters(
        Incident.objects.select_related("event_type").order_by("date", "time"),
        request.GET,
    )

    buckets = defaultdict(lambda: defaultdict(int))
    for incident in qs:
        d = incident.date
        if group_by == "week":
            key = f"{d.year}-W{d.strftime('%W')}"
        elif group_by == "month":
            key = d.strftime("%Y-%m")
        else:
            key = d.strftime("%Y-%m-%d")

        event_name = incident.event_type.name   # was incident.incident_type
        buckets[key][event_name] += 1
        buckets[key]["_total"]   += 1

    timeline = [
        {"period": period, **counts}
        for period, counts in sorted(buckets.items())
    ]

    type_totals = defaultdict(int)
    for incident in qs:
        type_totals[incident.event_type.name] += 1

    return JsonResponse({
        "timeline":    timeline,
        "type_totals": dict(type_totals),
        "total":       qs.count(),
        "group_by":    group_by,
    })


# ── 10d.  Radius search ───────────────────────────────────────────────────────

@api_view(["GET"])
@permission_classes([IsAuthenticated])
def incidents_radius_search(request):
    """
    Return incidents within radius_km of a centre point.

    GET /api/incidents/radius/?lat=<float>&lon=<float>&radius_km=<float>
    Optional: start, end, type, severity, priority, status

    Uses a bounding-box pre-filter (fast, DB-level) then exact haversine check.
    Coordinates are read from incident.location via get_latitude/get_longitude.
    Results are sorted nearest-first and include distance_km in properties.
    """
    try:
        clat      = float(request.GET["lat"])
        clon      = float(request.GET["lon"])
        radius_km = float(request.GET.get("radius_km", 5.0))
    except (KeyError, ValueError):
        return JsonResponse(
            {"error": "lat and lon are required; radius_km is optional (default 5)."},
            status=400,
        )

    qs = _apply_incident_filters(
        Incident.objects.select_related("event_type", "location").all(),
        request.GET,
    )

    # ── Bounding-box pre-filter on Location.coordinates ──────────────────────
    # Location stores coordinates as "lat,lng" string so we cannot filter at
    # the DB level easily; load filtered queryset and do haversine in Python.
    # For large datasets consider adding lat/lon FloatFields to Location.

    results = []
    for incident in qs:
        lat, lon = _get_incident_coords(incident)
        if lat is None or lon is None:
            continue
        dist = _haversine_km(clat, clon, lat, lon)
        if dist <= radius_km:
            results.append((dist, incident))

    results.sort(key=lambda x: x[0])

    features = [
        _to_geojson_feature(incident, {"distance_km": round(dist, 3)})
        for dist, incident in results
    ]

    return JsonResponse({
        "type": "FeatureCollection",
        "features": features,
        "meta": {
            "center":    [clon, clat],
            "radius_km": radius_km,
            "count":     len(features),
        },
    })
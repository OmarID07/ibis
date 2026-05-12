from django.contrib import messages
from django.http import JsonResponse
from django.shortcuts import redirect, render
from .forms import ContactMessageForm
from .models import Host, Schedule, Show, Stream

import requests


def home(request):
    # Filters
    q = request.GET.get("q", "").strip()
    stream_type = request.GET.get("type", "")
    region = request.GET.get("region", "")
    country = request.GET.get("country", "")

    streams_qs = Stream.objects.filter(is_active=True)

    if stream_type:
        streams_qs = streams_qs.filter(stream_type=stream_type)
    if region:
        streams_qs = streams_qs.filter(region=region)
    if country:
        streams_qs = streams_qs.filter(country__icontains=country)
    if q:
        streams_qs = streams_qs.filter(name__icontains=q)

    streams = streams_qs.order_by("region", "country", "display_order", "name")
    shows = Show.objects.filter(is_active=True).select_related("host")
    hosts = Host.objects.filter(is_active=True)
    schedule = Schedule.objects.select_related("show").order_by("day_of_week", "start_time")

    # If empty, provide a small curated global sample (placeholder data)
    if not streams:
        streams = [
            Stream(
                name="BBC World Service",
                stream_type="radio",
                country="United Kingdom",
                city="London",
                region="europe",
                language="English",
                genre="News",
                description="Global news, analysis and information from the BBC.",
                stream_url="https://example.com/bbc-world-service.mp3",
            ),
            Stream(
                name="Al Jazeera English",
                stream_type="tv",
                country="Qatar",
                city="Doha",
                region="middle_east",
                language="English",
                genre="News",
                description="International news channel with global coverage.",
                stream_url="https://example.com/aljazeera-english.m3u8",
            ),
        ]

    form = ContactMessageForm()

    context = {
        "streams": streams,
        "active_filters": {
            "q": q,
            "type": stream_type,
            "region": region,
            "country": country,
        },
        "shows": shows,
        "hosts": hosts,
        "schedule": schedule,
        "form": form,
    }
    return render(request, "green_garden/green_garden.html", context)


def contact(request):
    if request.method == "POST":
        form = ContactMessageForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "Message received. We will get back to you.")
            return redirect("green_garden:home")
        messages.error(request, "Please correct the errors below.")
        return redirect("green_garden:home")
    return redirect("green_garden:home")


def stations_api(request):
    """Proxy a list of worldwide radio stations for the map UI.

    Uses the public Radio Browser API to fetch popular stations with
    coordinates and resolved stream URLs.
    """

    # Limit how many stations we load for performance
    try:
        limit = int(request.GET.get("limit", 800))
    except ValueError:
        limit = 800
    # Allow a reasonably large, but bounded, number for global coverage
    limit = max(100, min(limit, 1000))

    # Use the generic search endpoint for a broader, more global station set
    api_url = "https://de1.api.radio-browser.info/json/stations/search"

    try:
        resp = requests.get(
            api_url,
            params={"limit": limit, "hidebroken": True, "has_geo_info": True},
            timeout=8,
        )
        resp.raise_for_status()
        raw = resp.json()
    except Exception as e:
        return JsonResponse({"error": str(e)}, status=502)

    stations = []
    seen_ids = set()
    for s in raw:
        # Use stationuuid when available to avoid duplicates
        uid = s.get("stationuuid") or f"{s.get('name')}|{s.get('country')}|{s.get('url') or ''}"
        if uid in seen_ids:
            continue
        seen_ids.add(uid)
        # Radio Browser uses geo_lat / geo_long for coordinates
        lat = s.get("geo_lat") or s.get("latitude") or s.get("lat")
        lng = s.get("geo_long") or s.get("longitude") or s.get("lon") or s.get("long")
        url = s.get("url_resolved") or s.get("url")
        if lat is None or lng is None or not url:
            continue

        # Ensure numeric coordinates and bitrate for clean JSON on the frontend
        try:
            lat_val = float(lat)
            lng_val = float(lng)
        except (TypeError, ValueError):
            continue

        bitrate_raw = s.get("bitrate") or 0
        try:
            bitrate_val = int(bitrate_raw)
        except (TypeError, ValueError):
            bitrate_val = 0

        stations.append(
            {
                "name": s.get("name") or "Unknown Station",
                "country": s.get("country") or "",
                "state": s.get("state") or "",
                "language": (s.get("language") or "").split(",")[0],
                "tags": s.get("tags") or "",
                "bitrate": bitrate_val,
                "lat": lat_val,
                "lng": lng_val,
                "stream_url": url,
                "favicon": s.get("favicon") or "",
            }
        )

    return JsonResponse(stations, safe=False)

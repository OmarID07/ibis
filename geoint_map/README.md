# geoint_map — KDF Satellite Intelligence Map App

A plug-and-play Django app that delivers a full-screen, real-time satellite map
powered entirely by **free tile providers** (ESRI, NASA GIBS, OpenStreetMap).
No paid API keys required.

---

## Features

| Feature | Detail |
|---|---|
| 🛰️ 6 Satellite Layers | ESRI World Imagery, NASA MODIS, NASA VIIRS, OSM, ESRI Topo, ESRI Ocean |
| 📍 Intel Markers | Place, colour-code, and severity-tag markers with live CRUD |
| 🔖 Bookmarks | Save any map view (position + zoom + layer) for quick recall |
| ✏️ Draw Tool | Draw polygons/rectangles as Areas of Interest (saved to DB) |
| 📏 Measure Tool | Click 2 points to measure distance in km |
| 🌐 Labels Overlay | CartoDB place-name labels on top of any satellite layer |
| 🌍 Lat/Lng Grid | Toggle a graticule overlay |
| 🕐 UTC Clock | Live UTC clock in the toolbar |
| 📡 Coordinate HUD | Real-time lat/lng/zoom display under mouse |

---

## Installation

### 1 — Copy the app into your project

```
your_project/
├── manage.py
├── your_project/
│   ├── settings.py
│   └── urls.py
└── geoint_map/          ← drop this folder here
```

### 2 — Add to INSTALLED_APPS (settings.py)

```python
INSTALLED_APPS = [
    ...
    'geoint_map',
]
```

### 3 — Include the URLs (project urls.py)

```python
from django.urls import path, include

urlpatterns = [
    ...
    path('map/', include('geoint_map.urls', namespace='geoint_map')),
]
```

### 4 — Run migrations

```bash
python manage.py migrate
```

### 5 — (Optional) Add a sidebar link

In your existing sidebar template add:

```html
<li class="nav-item">
  <a href="{% url 'geoint_map:map' %}">
    <i class="fas fa-satellite"></i>
    <p>Satellite Map</p>
  </a>
</li>
```

### 6 — Visit the map

```
http://127.0.0.1:8000/map/
```

The page requires the user to be logged in (`@login_required`).

---

## Free Tile Providers Used

| Layer | Provider | Max Zoom | API Key? |
|---|---|---|---|
| World Imagery | ESRI / ArcGIS Online | 19 | ❌ None |
| MODIS Terra True Color | NASA GIBS | 9 | ❌ None |
| VIIRS Corrected Reflectance | NASA GIBS | 9 | ❌ None |
| Street Map | OpenStreetMap | 19 | ❌ None |
| Topographic Map | ESRI | 19 | ❌ None |
| Ocean Base | ESRI | 13 | ❌ None |
| Place Labels | CartoDB Light Labels | 19 | ❌ None |

> **NASA GIBS Note:** MODIS/VIIRS imagery is updated daily but capped at zoom 9.
> For higher-resolution real-time imagery consider Sentinel Hub (free tier with key).

---

## Models

### MapMarker
| Field | Type | Notes |
|---|---|---|
| title | CharField | Required |
| description | TextField | Optional |
| latitude / longitude | FloatField | Decimal degrees |
| severity | CharField | low / medium / high / critical |
| color | CharField | Hex color e.g. #e63946 |
| is_active | BooleanField | Toggle visibility |
| created_by | FK(User) | Auto-assigned |

### MapBookmark
Saves a map view: lat, lng, zoom level, and active layer key.

### AreaOfInterest
Stores GeoJSON Feature polygons/rectangles drawn on the map.

---

## API Endpoints

| Method | URL | Description |
|---|---|---|
| GET | `/map/` | Full-screen map page |
| GET | `/map/api/markers/` | List markers as GeoJSON |
| POST | `/map/api/markers/create/` | Create a marker |
| DELETE | `/map/api/markers/<id>/delete/` | Delete a marker |
| GET | `/map/api/bookmarks/` | List bookmarks |
| POST | `/map/api/bookmarks/create/` | Create a bookmark |
| DELETE | `/map/api/bookmarks/<id>/delete/` | Delete a bookmark |
| POST | `/map/api/aoi/create/` | Create Area of Interest |
| DELETE | `/map/api/aoi/<id>/delete/` | Delete Area of Interest |

All POST endpoints accept JSON body and require CSRF token.

---

## Requirements

- Django ≥ 4.0
- Python ≥ 3.9
- No additional pip packages needed (Leaflet loaded from CDN)

---

## Credits

- Map engine: [Leaflet.js](https://leafletjs.com/) (BSD-2)
- Draw plugin: [Leaflet.draw](https://github.com/Leaflet/Leaflet.draw) (MIT)
- Satellite tiles: ESRI World Imagery, NASA GIBS, OpenStreetMap, CartoDB

<!-- FMV Quick Reference Card -->

# FMV Geolocation Quick Start

## 🎯 Quick Example: Use This Data to Test

### Recording Location (Use ONE):

**Option 1: Coordinates**
```
Latitude: -1.2921
Longitude: 36.8219
```

**Option 2: Address** 
```
Recording Location: Nairobi, Kenya
```

### Flight Path (Copy & Paste):

```
-1.2921,36.8219,150
-1.2950,36.8250,155
-1.2980,36.8280,160
-1.3020,36.8310,165
-1.3050,36.8340,170
-1.3080,36.8370,175
-1.3100,36.8390,180
-1.3110,36.8400,185
```

---

## 📍 Kenya Reference Coordinates

### Nairobi (City Center)
- Lat: -1.2854
- Lon: 36.8172

### Mombasa (Port City)
- Lat: -4.0435
- Lon: 39.6682

### Kisumu (Lake Victoria)
- Lat: -0.1022
- Lon: 34.7617

### Kenyatta National Airport
- Lat: -1.3192
- Lon: 36.7478

---

## 🛸 Pre-made Flight Paths

### Simple 5-Point Path (Nairobi)
```
-1.2921,36.8219,100
-1.2930,36.8230,105
-1.2940,36.8240,110
-1.2950,36.8250,115
-1.2960,36.8260,120
```

### Grid Survey (2x3)
```
-1.2900,36.8200,150
-1.2900,36.8220,150
-1.2900,36.8240,150
-1.2920,36.8240,150
-1.2920,36.8220,150
-1.2920,36.8200,150
```

### Spiral Pattern
```
-1.2921,36.8219,100
-1.2921,36.8230,105
-1.2930,36.8240,110
-1.2945,36.8235,115
-1.2950,36.8215,120
-1.2940,36.8205,115
-1.2925,36.8208,110
-1.2921,36.8219,105
```

---

## 🎬 How To:

1. **Upload Video**
   - Select "📁 Upload Video File"
   - Choose your MP4/WebM video

2. **Add Location**
   - Enter Latitude: `-1.2921`
   - Enter Longitude: `36.8219`
   - OR Enter Address: `Nairobi, Kenya`

3. **Add Path (Optional)**
   - Paste one of the flight paths above
   - Or enter your own waypoints

4. **Load Video**
   - Click "Load Video" button
   - Video plays + map shows tracking

5. **Watch Real-time**
   - Play video
   - Green marker follows path on map
   - Telemetry updates in HUD

---

## 🗺️ Expected Results

✅ **Green Start Marker** appears at first waypoint
✅ **Red End Marker** appears at last waypoint  
✅ **Cyan Dashed Line** shows the flight path
✅ **Green Tracking Marker** moves along path as video plays
✅ **Telemetry Updates** LAT/LON/ALT/HDG/SPD in real-time

---

## 📋 Troubleshooting

| Problem | Solution |
|---------|----------|
| Map blank | Enter lat/lon in correct format (-X.XXXX, X.XXXX) |
| No path line | Paste path data with correct format (lat,lon,alt) |
| Marker not moving | Play video, check path has 2+ waypoints |
| Geocoding failed | Use coordinates instead of address |

---

## 🔗 Useful Links

- **Coordinate Finder**: https://maps.google.com (right-click for coordinates)
- **Map Tool**: https://www.openstreetmap.org
- **Lat/Lon Validator**: https://www.latlong.net

---

## 💡 Tips

- Start with simple 3-5 point paths
- Keep altitude in reasonable range (50-500m for ground UAVs)
- Coordinates separated by ~50-100m work well
- Test with provided examples first

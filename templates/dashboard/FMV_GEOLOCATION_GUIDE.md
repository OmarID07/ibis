# FMV (Full Motion Video) Geolocation Guide

## Overview
The enhanced FMV module now displays video recording locations and flight paths on the map in real-time as the video plays.

## Features

### 1. **Recording Location**
Set where the video was recorded using:
- **Coordinates**: Enter latitude and longitude directly
- **Address Geocoding**: Enter location name (e.g., "Nairobi, Kenya") for automatic coordinate lookup

### 2. **Flight Path Tracking**
Display the UAV/camera movement path as a polyline on the map with:
- **Start Point** (Green marker with "S")
- **End Point** (Red marker with "E")
- **Path Line** (Cyan dashed line)
- **Real-time Position Marker** (Green marker that moves along the path)

### 3. **Real-time Telemetry**
As the video plays, the telemetry panel updates with:
- Current latitude/longitude from the flight path
- Altitude from waypoint data
- Calculated heading (direction of movement)
- Calculated speed (distance between waypoints)
- Current UTC time

### 4. **Interactive Map**
- Click on map to manually set recording location
- Zoom and pan to inspect the flight path
- Switch between satellite and street view
- Scale indicator showing map distances

## How to Use

### Step 1: Upload Video
1. Open the FMV Analysis dashboard
2. Select "📁 Upload Video File" from the source dropdown
3. Choose your video file from your computer

### Step 2: Set Recording Location
In the upload modal, enter **one** of the following:

**Option A: Coordinates (Recommended)**
```
Latitude: -1.2921
Longitude: 36.8219
```

**Option B: Address (Auto-Geocoding)**
```
Recording Location: Nairobi, Kenya
```
The system will automatically look up the coordinates.

### Step 3: Add Flight Path (Optional)
Enter GPS waypoints in the "Flight Path" field. One waypoint per line:

**Format:** `latitude,longitude,altitude`

**Example:**
```
-1.2921,36.8219,150
-1.2950,36.8250,155
-1.2980,36.8280,160
-1.3020,36.8310,165
-1.3050,36.8340,170
```

### Step 4: Load Video
Click "Load Video" button. The video will load and the map will:
- Display the recording start location
- Show the entire flight path as a cyan dashed line
- Mark the start and end points
- Fit the map to show the entire path

### Step 5: Play and Track
1. Press Play button to start the video
2. As the video plays:
   - The green marker on the map follows the flight path
   - Telemetry updates in real-time (LAT, LON, ALT, HDG, SPD)
   - Current waypoint is shown in the map popup

## Example Flight Path Data

### Nairobi UAV Flight (5 waypoints)
```
-1.2921,36.8219,150
-1.2950,36.8250,155
-1.2980,36.8280,160
-1.3020,36.8310,165
-1.3050,36.8340,170
```

### Mombasa Coastal Survey (8 waypoints)
```
-4.0435,39.6682,100
-4.0440,39.6700,105
-4.0450,39.6720,110
-4.0460,39.6740,115
-4.0465,39.6760,120
-4.0460,39.6780,115
-4.0450,39.6800,110
-4.0435,39.6820,100
```

### Large Area Scan (12 waypoints - Grid Pattern)
```
0.0236,37.9062,200
0.0236,37.9100,200
0.0250,37.9100,200
0.0250,37.9062,200
0.0264,37.9062,200
0.0264,37.9100,200
0.0278,37.9100,200
0.0278,37.9062,200
0.0292,37.9062,200
0.0292,37.9100,200
0.0236,37.9062,200
0.0236,37.9020,200
```

## Telemetry Display

The HUD (Heads-Up Display) in the video shows:

| Field | Description | Example |
|-------|-------------|---------|
| LAT | Latitude from current waypoint | -1.292100 |
| LON | Longitude from current waypoint | 36.821900 |
| ALT | Altitude in meters | 152 m |
| HDG | Heading/Direction (0-360°) | 45° |
| SPD | Speed in km/h (calculated) | 45 km/h |
| UTC | Current time in UTC | 14:35:22 |

## Calculations

### Heading (HDG)
Calculated using the bearing formula between consecutive waypoints:
- 0° = North
- 90° = East
- 180° = South
- 270° = West

### Speed (SPD)
Calculated from:
- Distance between consecutive waypoints (Haversine formula)
- Time interval based on video duration
- Result displayed in km/h

### Position Updates
The map marker position updates based on:
- Current video playback time
- Total video duration
- Number of waypoints
- Linear interpolation between waypoints

## Advanced Features

### Manual Location Setting
Click directly on the map to:
1. Select a new recording location
2. Confirm the coordinates
3. Update the telemetry display

### Video Controls
- **Play/Pause**: Start/stop video and path tracking
- **Speed Control**: 0.5×, 1×, 2× playback speeds
- **Progress Bar**: Scrub through video (map updates accordingly)
- **Backward/Forward**: Jump ±5 seconds in video

### Annotation Tools
- Draw annotations on the video while monitoring the map
- Annotations don't affect the geolocation tracking
- Clear all annotations without losing path data

## Map Layers

### Satellite View (Default)
- High-resolution satellite imagery
- Political boundaries overlay
- Best for geographic orientation
- Zoom levels: 2-22

### Street View
- OpenStreetMap data
- Road and building labels
- Best for urban areas
- Zoom levels: 2-22

### Scale
- Metric scale indicator (bottom-left)
- Shows actual distances on the ground
- Updates as you zoom

## Data Export

### Export Flight Path
Currently showing in "Analysis Tools" panel. The export includes:
- Video metadata
- Number of annotations
- Number of captured frames
- Recording location
- Flight path waypoints (if tracked)

### Captured Frames
Export individual frames at specific points:
1. Pause video at desired moment
2. Click "Capture" button
3. Click frame thumbnail to download

## Troubleshooting

### Map Not Showing Path
- Ensure you entered flight path data in correct format
- Check that coordinates are valid numbers
- Verify lat/lon are not swapped
- Altitude can be 0 if not available

### Telemetry Not Updating
- Ensure video is playing (not paused)
- Check that flight path has at least 2 waypoints
- Verify video duration is set correctly

### Geocoding Failed
- Check internet connection
- Use exact location names (e.g., "Nairobi Central Business District")
- If address doesn't work, enter coordinates manually
- OSM Nominatim has rate limits; try again later if too many queries

### Marker Not Moving
- Ensure "Flight Path" was added (check for cyan dashed line)
- Check video is playing (look for moving progress bar)
- Try clicking on map to manually set location

## Tips & Best Practices

1. **Always start with recording location**: This sets the base map view
2. **Use accurate altitude data**: Critical for 3D analysis
3. **Keep waypoint intervals consistent**: Better for speed calculations
4. **Use meaningful location names**: Helps with documentation
5. **Capture key frames**: Important points in the video for reference
6. **Export data regularly**: Keep backups of analysis

## Supported Video Formats
- MP4 (H.264)
- WebM
- Any HTML5-compatible video format

## Coordinate Format
- Latitude: -90 to +90 (South is negative)
- Longitude: -180 to +180 (West is negative)
- Altitude: Meters above sea level

## Speed Calculation Accuracy
Speed is calculated from:
- Great-circle distance (Haversine formula)
- Waypoint time intervals
- For more accurate speed: use tighter waypoint spacing

## Map Projection
- Web Mercator (EPSG:3857)
- Standard for web mapping
- Distortion increases at high latitudes

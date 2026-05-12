# CCTV Photo Finder System

## Overview
The CCTV Photo Finder is a nationwide facial recognition system integrated into the KDF GEOINT platform. It allows users to search for individuals across a network of CCTV cameras deployed throughout Kenya.

## Features

### 1. Photo Upload & Search
- **Drag & Drop Interface**: Upload photos easily with a modern drag-and-drop zone
- **Live Preview**: See uploaded photo before searching
- **Search Parameters**:
  - Person name (optional)
  - Date range filtering
  - Location-based search
  - Confidence threshold adjustment (60%-90%)
  - Additional notes/description

### 2. Facial Recognition
- Searches across nationwide CCTV camera network
- AI-powered facial matching with confidence scoring
- Filters results by confidence threshold
- Timestamps and location tracking for each match

### 3. Results Display
- **Map Visualization**: Interactive Leaflet map showing match locations
- **Match Cards**: Display matched images with:
  - Confidence percentage badges (color-coded)
  - Camera information
  - Timestamp
  - GPS coordinates
  - Location name
- **Verification System**: Mark matches as verified
- **Export Options**: PDF and CSV export

### 4. Statistics Dashboard
- Total searches performed
- Total matches found
- Active cameras online
- Total network size

### 5. Search History
- Recent searches sidebar
- Quick access to previous results
- Search status tracking (pending/processing/completed/failed)

## Database Models

### CCTVCamera
- `camera_id`: Unique identifier (e.g., CAM-NAI-0001)
- `name`: Camera name/location
- `location`: Foreign key to Location model
- `latitude/longitude`: GPS coordinates
- `status`: online/offline/maintenance
- `resolution`: 720p/1080p/4K/1440p
- `field_of_view`: Degrees (60-120)
- `recording_enabled`: Boolean
- `stream_url`: RTSP stream URL
- `installation_date`: When camera was installed

### PhotoFinderSearch
- `user`: Foreign key to User (who performed search)
- `search_photo`: Uploaded image file
- `person_name`: Optional name of person being searched
- `description`: Additional search notes
- `search_date_from/to`: Date range for search
- `search_location`: Optional location filter
- `confidence_threshold`: Minimum match confidence (0-1)
- `status`: pending/processing/completed/failed
- `total_matches`: Count of matches found
- `created_at/completed_at`: Timestamps

### PhotoFinderMatch
- `search`: Foreign key to PhotoFinderSearch
- `camera`: Foreign key to CCTVCamera that captured the match
- `matched_photo`: Image file of the match
- `timestamp`: When the match occurred
- `confidence_score`: Match confidence (0-1)
- `latitude/longitude`: GPS coordinates of match
- `location_name`: Human-readable location
- `facial_features`: JSON field for AI feature data
- `metadata`: JSON field for additional data
- `verified`: Boolean verification status
- `verified_by`: Foreign key to User who verified
- `notes`: Verification notes

## URL Endpoints

```python
/dashboard/photo-finder/                              # Main search interface
/dashboard/photo-finder/search/                        # POST: Process search request
/dashboard/photo-finder/results/<search_id>/          # Display search results
```

## Usage Instructions

### For Analysts/Operators:

1. **Access Photo Finder**:
   - Navigate to Dashboard
   - Click "Photo Finder" in Intelligence Tools section

2. **Upload Photo**:
   - Drag and drop a photo OR click to browse
   - Preview will show before submission
   - Remove and re-upload if needed

3. **Configure Search**:
   - Enter person name (optional but recommended)
   - Set date range if searching historical footage
   - Select specific location (optional)
   - Adjust confidence threshold:
     - 60-70%: More results, lower accuracy
     - 75%: Balanced (recommended)
     - 80-90%: Fewer results, higher accuracy

4. **Review Results**:
   - View matches on interactive map
   - Click match cards to see details
   - Check confidence score badges:
     - 🟢 Green (85%+): High confidence
     - 🟡 Yellow (70-84%): Medium confidence
     - 🔵 Blue (<70%): Lower confidence
   - Verify legitimate matches
   - Export results as PDF or CSV

5. **Access History**:
   - Right sidebar shows recent searches
   - Click to view previous results
   - Track search status

### For Administrators:

1. **Manage Cameras** (Admin Panel):
   - Add/edit CCTV cameras
   - Update camera status (online/offline/maintenance)
   - Configure stream URLs
   - Set GPS coordinates

2. **Review Searches**:
   - Monitor all photo finder searches
   - View search statistics
   - Audit user activity

3. **Verify Matches**:
   - Review match verification
   - Add notes to matches
   - Track which analysts verified matches

## Sample Data

The system includes 98+ pre-seeded CCTV cameras across 15 major Kenyan locations:
- Nairobi (CBD, Westlands, Kilimani, Parklands, Industrial Area)
- Mombasa (CBD, Nyali)
- Kisumu, Nakuru, Eldoret
- Thika, Ruiru, Kikuyu, Ngong, Machakos

Camera coverage includes:
- Main streets and highways
- Bus stations and transport hubs
- Market areas
- Shopping malls
- Government buildings
- Police stations
- Hospitals
- University campuses
- Airports and railway stations
- Border crossings

## Technical Implementation

### Current Status
- ✅ Frontend templates (photo_finder.html, photo_finder_results.html)
- ✅ Backend views (search, results, processing)
- ✅ Database models with migrations
- ✅ Admin panel registration
- ✅ Sidebar navigation integration
- ✅ Sample data seeding (98 cameras)
- ⚠️ Facial recognition simulation (uses random matching for demo)

### Next Steps for Production

1. **Integrate Real Facial Recognition**:
   ```python
   # Option 1: face_recognition library (dlib)
   pip install face_recognition
   
   # Option 2: OpenCV with deep learning
   pip install opencv-python opencv-contrib-python
   
   # Option 3: Cloud APIs (AWS Rekognition, Azure Face API, Google Vision)
   ```

2. **Real-time CCTV Integration**:
   - Connect to actual RTSP streams
   - Process live video feeds
   - Store snapshots to database

3. **Performance Optimization**:
   - Implement Celery for async processing
   - Cache frequently accessed data
   - Optimize image storage (S3/CDN)

4. **Security Enhancements**:
   - Role-based access control
   - Audit logging for all searches
   - Encrypted photo storage
   - Two-factor authentication

## Security & Privacy

⚠️ **Important Notes**:
- This system processes sensitive biometric data
- Ensure compliance with data protection regulations
- Implement proper access controls
- Maintain audit logs of all searches
- Secure storage of uploaded and matched photos
- Limit access to authorized personnel only

## Support

For technical support or feature requests, contact:
- KDF GEOINT Development Team
- System Administrator

---

**Version**: 1.0.0  
**Last Updated**: 2025  
**Status**: Demo/Development (Facial recognition simulated)

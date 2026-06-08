from django.http import JsonResponse, FileResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_POST, require_http_methods
from django.core.files.storage import default_storage
import tempfile
import os
import json
import sys
from pathlib import Path

# Import QGIS_FMV modules for telemetry extraction
try:
    sys.path.insert(0, str(Path(__file__).parent.parent))
    from QGIS_FMV.klvdata.streamparser import StreamParser
    from QGIS_FMV.klvdata.element import UnknownElement
    from QGIS_FMV.utils.QgsFmvKlvReader import StreamMetaReader, BufferedMetaReader
    QGIS_FMV_AVAILABLE = True
except ImportError as e:
    QGIS_FMV_AVAILABLE = False
    print(f"Warning: QGIS_FMV modules not available: {e}")

@csrf_exempt
@require_http_methods(["GET"])
def health_check(request):
    """
    Health check endpoint - verify QGIS_FMV integration status
    """
    return JsonResponse({
        'status': 'ok',
        'qgis_fmv_available': QGIS_FMV_AVAILABLE,
        'message': 'QGIS_FMV integration service active'
    })

@csrf_exempt
@require_POST
def parse_fmv(request):
    """
    Accepts a video file, extracts telemetry using QGIS_FMV KLV parser, returns JSON.
    Supports TS (Transport Stream) files with embedded KLV telemetry.
    """
    file = request.FILES.get('file')
    if not file:
        return JsonResponse({'error': 'No file uploaded'}, status=400)

    if not QGIS_FMV_AVAILABLE:
        return JsonResponse({
            'error': 'QGIS_FMV modules not available',
            'message': 'KLV parsing requires QGIS_FMV dependencies'
        }, status=503)

    tmp_path = None
    try:
        # Save uploaded file to a temp location
        with tempfile.NamedTemporaryFile(delete=False, suffix='.ts') as tmp:
            for chunk in file.chunks():
                tmp.write(chunk)
            tmp_path = tmp.name

        # Extract KLV telemetry from TS file
        telemetry_points = extract_klv_telemetry(tmp_path)

        return JsonResponse({
            'status': 'success',
            'telemetry': telemetry_points,
            'point_count': len(telemetry_points),
            'message': f'Extracted {len(telemetry_points)} telemetry points'
        })

    except Exception as e:
        return JsonResponse({
            'error': str(e),
            'message': 'Failed to parse FMV telemetry'
        }, status=500)
    finally:
        # Clean up temp file
        if tmp_path and os.path.exists(tmp_path):
            try:
                os.remove(tmp_path)
            except:
                pass

def extract_klv_telemetry(file_path):
    """
    Extract KLV telemetry from TS file using QGIS_FMV parser.
    Returns list of telemetry points with lat, lon, alt, heading, timestamp, etc.
    """
    if not QGIS_FMV_AVAILABLE:
        return []

    telemetry_points = []
    try:
        # Use StreamMetaReader from QGIS_FMV
        meta_reader = StreamMetaReader(file_path)
        
        # Read all frames and extract telemetry
        frame_count = 0
        while True:
            try:
                packet_data = meta_reader.GetPacketInformation(frame_count)
                if packet_data is None:
                    break

                # Parse telemetry from packet
                point = {
                    'frame': frame_count,
                    'latitude': packet_data.get('latitude', None),
                    'longitude': packet_data.get('longitude', None),
                    'altitude': packet_data.get('altitude', None),
                    'heading': packet_data.get('heading', None),
                    'speed': packet_data.get('speed', None),
                    'timestamp': packet_data.get('timestamp', None),
                    'sensor_width': packet_data.get('sensor_width', None),
                    'sensor_height': packet_data.get('sensor_height', None),
                    'field_of_view': packet_data.get('field_of_view', None),
                }
                telemetry_points.append(point)
                frame_count += 1

            except StopIteration:
                break
            except Exception as frame_err:
                # Log frame error but continue
                print(f"Error parsing frame {frame_count}: {frame_err}")
                frame_count += 1
                continue

        return telemetry_points

    except Exception as e:
        print(f"KLV extraction error: {e}")
        return []

@csrf_exempt
@require_http_methods(["GET"])
def get_video_settings(request):
    """
    Get QGIS_FMV plugin settings (layer names, DTM path, etc.)
    """
    if not QGIS_FMV_AVAILABLE:
        return JsonResponse({'error': 'QGIS_FMV not available'}, status=503)

    try:
        from QGIS_FMV.QgsFmv import Fmv
        from qgis.PyQt.QtCore import QSettings
        
        # Placeholder - would need QGIS instance
        settings_data = {
            'platform_layer': 'Platform',
            'footprint_layer': 'Footprint',
            'trajectory_layer': 'Trajectory',
            'framecenter_layer': 'Frame Center',
            'supported_formats': ['mp4', 'ts', 'mts', 'm2ts', 'mov', 'avi', 'webm', 'mkv']
        }
        return JsonResponse(settings_data)

    except Exception as e:
        return JsonResponse({
            'error': str(e),
            'message': 'Failed to retrieve QGIS_FMV settings'
        }, status=500)

@csrf_exempt
@require_POST
def export_path_geojson(request):
    """
    Export video flight path as GeoJSON feature collection
    """
    try:
        data = json.loads(request.body)
        path_points = data.get('path_points', [])

        if not path_points:
            return JsonResponse({'error': 'No path points provided'}, status=400)

        # Create GeoJSON FeatureCollection
        features = []
        for i, point in enumerate(path_points):
            feature = {
                'type': 'Feature',
                'properties': {
                    'frame': i,
                    'altitude': point.get('altitude'),
                    'heading': point.get('heading'),
                    'speed': point.get('speed'),
                    'timestamp': point.get('timestamp'),
                },
                'geometry': {
                    'type': 'Point',
                    'coordinates': [point.get('longitude'), point.get('latitude')]
                }
            }
            features.append(feature)

        # Create LineString for path
        coordinates = [[p.get('longitude'), p.get('latitude')] for p in path_points if p.get('longitude') and p.get('latitude')]
        if coordinates:
            line_feature = {
                'type': 'Feature',
                'properties': {
                    'name': 'Flight Path',
                    'point_count': len(path_points),
                    'start': path_points[0].get('timestamp') if path_points else None,
                },
                'geometry': {
                    'type': 'LineString',
                    'coordinates': coordinates
                }
            }
            features.insert(0, line_feature)

        geojson = {
            'type': 'FeatureCollection',
            'features': features
        }

        return JsonResponse(geojson)

    except Exception as e:
        return JsonResponse({
            'error': str(e),
            'message': 'Failed to export path as GeoJSON'
        }, status=500)

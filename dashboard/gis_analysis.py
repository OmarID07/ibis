import os
from shapely.geometry import shape
import rasterio
import fiona
import numpy as np

# --- VECTOR ANALYSIS ---
def buffer_geojson(geojson_path, distance):
    """Buffer all features in a GeoJSON file by the given distance (meters)."""
    with fiona.open(geojson_path, 'r') as src:
        crs = src.crs
        features = [shape(feat['geometry']) for feat in src]
    buffered = [feat.buffer(distance) for feat in features]
    return buffered, crs

def intersection_geojson(geojson_path1, geojson_path2):
    """Intersect features from two GeoJSON files."""
    with fiona.open(geojson_path1, 'r') as src1, fiona.open(geojson_path2, 'r') as src2:
        features1 = [shape(feat['geometry']) for feat in src1]
        features2 = [shape(feat['geometry']) for feat in src2]
    intersections = [f1.intersection(f2) for f1 in features1 for f2 in features2 if f1.intersects(f2)]
    return intersections

# --- RASTER ANALYSIS ---
def raster_stats(raster_path):
    """Return basic stats for a raster (min, max, mean, std)."""
    with rasterio.open(raster_path) as src:
        arr = src.read(1, masked=True)
        stats = {
            'min': float(arr.min()),
            'max': float(arr.max()),
            'mean': float(arr.mean()),
            'std': float(arr.std())
        }
    return stats

# --- 3D MESH PLACEHOLDER ---
def mesh_volume_placeholder(obj_path):
    """Placeholder for 3D mesh volume calculation."""
    return {'volume': None, 'note': '3D mesh analysis requires further implementation.'}

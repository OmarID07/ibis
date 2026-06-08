import numpy as np
import rasterio
from rasterio.warp import transform_bounds
from rasterio.mask import mask
from pyproj import Transformer
from shapely.geometry import Point, Polygon
import logging

logger = logging.getLogger(__name__)

def get_dem_array(dem_path):
    """Load DEM as numpy array with georeference info"""
    with rasterio.open(dem_path) as src:
        dem = src.read(1).astype(np.float32)
        dem[dem == src.nodata] = np.nan
        return dem, src.transform, src.crs, src

def slope_at_point(dem_path, lon, lat):
    """Calculate slope (degrees) at given lon/lat"""
    dem, transform, crs, _ = get_dem_array(dem_path)
    
    # Transform lon/lat to DEM's CRS
    transformer = Transformer.from_crs("EPSG:4326", crs, always_xy=True)
    x, y = transformer.transform(lon, lat)
    
    # Get pixel coordinates
    row, col = ~transform * (x, y)
    row, col = int(round(row)), int(round(col))
    
    if row <= 0 or row >= dem.shape[0]-1 or col <= 0 or col >= dem.shape[1]-1:
        return None
    
    # Slope using 3x3 finite difference (Horn's method)
    dz_dx = (dem[row, col+1] - dem[row, col-1]) / (2 * abs(transform[0]))
    dz_dy = (dem[row+1, col] - dem[row-1, col]) / (2 * abs(transform[4]))
    slope_rad = np.arctan(np.sqrt(dz_dx**2 + dz_dy**2))
    return np.degrees(slope_rad)

def aspect_at_point(dem_path, lon, lat):
    """Calculate aspect (direction of slope) in degrees from north"""
    dem, transform, crs, _ = get_dem_array(dem_path)
    transformer = Transformer.from_crs("EPSG:4326", crs, always_xy=True)
    x, y = transformer.transform(lon, lat)
    row, col = int(round(~transform * (x, y)[0])), int(round(~transform * (x, y)[1]))
    
    if row <= 0 or row >= dem.shape[0]-1 or col <= 0 or col >= dem.shape[1]-1:
        return None
    
    dz_dx = (dem[row, col+1] - dem[row, col-1]) / (2 * abs(transform[0]))
    dz_dy = (dem[row+1, col] - dem[row-1, col]) / (2 * abs(transform[4]))
    aspect_rad = np.arctan2(dz_dy, -dz_dx)
    aspect_deg = np.degrees(aspect_rad)
    aspect_deg = (450 - aspect_deg) % 360
    return aspect_deg

def profile_line(dem_path, start_lon, start_lat, end_lon, end_lat, num_points=100):
    """Extract elevation profile along a line"""
    dem, transform, crs, src = get_dem_array(dem_path)
    transformer = Transformer.from_crs("EPSG:4326", crs, always_xy=True)
    
    lons = np.linspace(start_lon, end_lon, num_points)
    lats = np.linspace(start_lat, end_lat, num_points)
    elevations = []
    
    for lon, lat in zip(lons, lats):
        x, y = transformer.transform(lon, lat)
        row, col = int(round(~transform * (x, y)[0])), int(round(~transform * (x, y)[1]))
        if 0 <= row < dem.shape[0] and 0 <= col < dem.shape[1]:
            elevations.append(float(dem[row, col]))
        else:
            elevations.append(np.nan)
    
    return {
        'distances': np.linspace(0, np.sqrt((end_lon-start_lon)**2 + (end_lat-start_lat)**2) * 111320, num_points).tolist(),
        'elevations': elevations
    }

def viewshed_simple(dem_path, observer_lon, observer_lat, observer_height=1.8, max_distance=1000):
    """
    Simple viewshed using ray casting (naive, for demo; for production use richdem or grass)
    Returns list of visible points as (lon, lat, visible)
    """
    # Placeholder – you would implement Bresenham line algorithm over DEM grid.
    # For actual implementation, consider using `richdem` library.
    raise NotImplementedError("Full viewshed requires `richdem`. Install with: pip install richdem")
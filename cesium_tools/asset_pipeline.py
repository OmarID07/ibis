import os
import tempfile
import requests
from django.core.files import File
from django.core.files.temp import NamedTemporaryFile
from .models import Asset3D

def import_blender_asset(blender_file_path, name, lon, lat, altitude=0):
    """
    Handle Blender export to GLTF/GLB.
    This expects you have already exported your Blender model to GLB.
    If you want direct .blend conversion, use Blender's command line:
        blender --background file.blend --python export_gltf.py
    """
    # Just copy the GLB file to asset storage
    with open(blender_file_path, 'rb') as f:
        asset = Asset3D(
            name=name,
            source='blender',
            position_lon=lon,
            position_lat=lat,
            altitude=altitude
        )
        asset.gltf_file.save(os.path.basename(blender_file_path), File(f), save=False)
        asset.save()
    return asset

def import_from_cesium_ion(asset_id, access_token, name, lon, lat, altitude=0):
    """Download a glTF asset from Cesium ion and store in Django"""
    # First get asset endpoint
    headers = {'Authorization': f'Bearer {access_token}'}
    resp = requests.get(f'https://api.cesium.com/v1/assets/{asset_id}/endpoint', headers=headers)
    data = resp.json()
    
    # Download the GLTF (may be a .gltf with .bin resources – this is simplified)
    gltf_url = data['url']
    gltf_resp = requests.get(gltf_url, headers=headers)
    
    # Save to temporary file then to Django storage
    temp = NamedTemporaryFile(delete=True, suffix='.gltf')
    temp.write(gltf_resp.content)
    temp.flush()
    
    asset = Asset3D(
        name=name,
        source='cesium_ion',
        position_lon=lon,
        position_lat=lat,
        altitude=altitude
    )
    asset.gltf_file.save(f'{name}.gltf', File(temp))
    asset.save()
    return asset
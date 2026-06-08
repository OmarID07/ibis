// Initialize Cesium viewer
Cesium.Ion.defaultAccessToken = 'eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJqdGkiOiI1OTNlYTdhZi1lYWZlLTQ4M2QtYjdlZi05Y2NlYzY4Yjk2NWEiLCJpZCI6NDM5NzU1LCJpc3MiOiJodHRwczovL2FwaS5jZXNpdW0uY29tIiwiYXVkIjoidW5kZWZpbmVkX2RlZmF1bHQiLCJpYXQiOjE3ODA0NjkwNTR9.4UcTMh0Lwsnd7WnRVscFNfZ0YqviXrJg0kMlO5TSOTA'; // or read from context

const viewer = new Cesium.Viewer('cesiumContainer', {
    terrainProvider: Cesium.createWorldTerrain(),
    baseLayerPicker: true,
    geocoder: true,
    timeline: false,
    animation: false
});

window.cesiumViewer = viewer;

// Function to load custom terrain from Django server (quantized-mesh)
function loadTerrainLayer(layerId, url) {
    // Example: url = '/media/terrain_tiles/{layer_id}/'
    viewer.terrainProvider = new Cesium.CesiumTerrainProvider({
        url: url,
        requestVertexNormals: true
    });
}

// Slope analysis on click
const handler = new Cesium.ScreenSpaceEventHandler(viewer.scene.canvas);
handler.setInputAction(async (click) => {
    const cartesian = viewer.camera.pickEllipsoid(click.position, viewer.scene.globe.ellipsoid);
    if (!cartesian) return;
    const cartographic = viewer.scene.globe.ellipsoid.cartesianToCartographic(cartesian);
    const lon = Cesium.Math.toDegrees(cartographic.longitude);
    const lat = Cesium.Math.toDegrees(cartographic.latitude);
    
    const layerId = window.currentTerrainLayerId;
    const response = await fetch('/cesium/api/analyze/slope/', {
        method: 'POST',
        headers: {'Content-Type': 'application/json'},
        body: JSON.stringify({layer_id: layerId, lon, lat})
    });
    const data = await response.json();
    document.getElementById('result').innerHTML = `Slope at (${lat.toFixed(4)}, ${lon.toFixed(4)}): ${data.slope_degrees?.toFixed(2)}°`;
}, Cesium.ScreenSpaceEventType.LEFT_CLICK);

// Place asset
document.getElementById('placeAssetBtn').onclick = async () => {
    // Get center of view
    const center = viewer.camera.positionCartographic;
    const lon = Cesium.Math.toDegrees(center.longitude);
    const lat = Cesium.Math.toDegrees(center.latitude);
    const assetId = document.getElementById('assetSelect').value;
    // First fetch asset data from API
    const resp = await fetch(`/cesium/api/assets/`);
    const assets = await resp.json();
    const asset = assets.find(a => a.id == assetId);
    if (!asset) return;
    
    // Add entity to Cesium
    viewer.entities.add({
        position: Cesium.Cartesian3.fromDegrees(lon, lat, asset.altitude),
        model: { uri: asset.gltf_file, scale: asset.scale },
        name: asset.name,
        description: `Source: ${asset.source}`
    });
};
# Threat Analysis Dashboard Templates

Complete HTML template solution for displaying threat analysis data on your Django application's dashboard.

## Files Created

### Templates
- `threat_analysis/dashboard.html` - Main threat analysis dashboard
- `threat_analysis/anomaly_details.html` - Detailed anomaly analysis view
- `threat_analysis/threat_report_detail.html` - Entity threat report detail view
- `threat_analysis/error.html` - Error handling template
- `threat_analysis/widget.html` - Reusable widget for main dashboard

### Static Files
- `css/threat_analysis.css` - Complete styling for all threat analysis components
- `js/threat_analysis.js` - JavaScript for API interactions and dashboard functionality

## Features

### Dashboard View (`dashboard.html`)
- **Threat Summary Cards**: Display critical threats, high-risk entities, anomalies, and patterns
- **Anomaly Detection Section**: Real-time anomaly detection with severity indicators
- **Behavioral Patterns Section**: Detected behavioral changes and pattern analysis
- **Entity Threat Reports**: Comprehensive table of threat reports with scores

### Styling Features
- Dark theme with cyan, green, orange, and red accent colors
- Threat level indicators (Critical, High, Medium, Low)
- Responsive design for mobile and desktop
- Animated status indicators with pulse effects
- Hover effects and smooth transitions

### JavaScript Features
- API integration for fetching threat data
- Real-time data loading and refresh
- Notification system for user feedback
- Auto-refresh capability (optional - 5 minute intervals)
- CSRF token handling for secure requests
- Date formatting and relative time display

## URL Configuration

The following URLs are automatically available:

```python
# HTML Views
/threat-analysis/dashboard/                    # Main dashboard
/threat-analysis/anomalies-details/            # Anomaly details
/threat-analysis/threat-report/<entity_id>/    # Entity threat report

# API Endpoints
/threat-analysis/api/anomalies/                # Get anomalies (POST)
/threat-analysis/api/behavior/                 # Get patterns (POST)
/threat-analysis/api/threat-report/<entity_id>/    # Get report (GET)
/threat-analysis/api/threat-score/<entity_id>/     # Get score (GET)
```

## Usage

### Basic Integration

1. **In your main dashboard template** (`templates/dashboard/admin_dashboard.html`):

```html
{% include 'threat_analysis/widget.html' %}
```

2. **Add link to full dashboard**:

```html
<a href="{% url 'threat_analysis:dashboard' %}" class="btn btn-info">
    View Threat Analysis Dashboard
</a>
```

3. **In your main URLs** (`urls.py`):

```python
from django.urls import path, include

urlpatterns = [
    # ... other patterns
    path('threat-analysis/', include('threat_analysis.urls')),
]
```

### JavaScript API

The threat analysis module exports functions for manual control:

```javascript
// Load all threat data
ThreatAnalysis.loadThreatData();

// Load specific data types
ThreatAnalysis.loadAnomalies();
ThreatAnalysis.loadBehavioralPatterns();

// Run analysis operations
ThreatAnalysis.runAnomalyDetection();
ThreatAnalysis.runBehaviorAnalysis();

// Get entity threat score
ThreatAnalysis.getEntityThreatScore(entityId).then(score => {
    console.log(score.threatLevel, score.threatScore);
});

// Start auto-refresh (every 5 minutes)
ThreatAnalysis.startAutoRefresh();

// Show notification
ThreatAnalysis.showNotification('Message here', 'success');
```

## Styling Customization

### Colors

Edit the CSS variables in `threat_analysis.css`:

```css
:root {
    --bg-deep:    #050a0f;
    --bg-panel:   #0b1520;
    --bg-card:    #0f1e2e;
    --border:     #1a3a52;
    --accent:     #00d4ff;
    --accent2:    #00ff9f;
    --accent3:    #ff4d6a;
    --accent4:    #ffaa00;
    --text-pri:   #e8f4fd;
}
```

### Threat Level Styling

Add custom styles for different threat levels:

```css
.threat-level-critical { border-left: 4px solid #ff4d6a; }
.threat-level-high { border-left: 4px solid #ffaa00; }
.threat-level-medium { border-left: 4px solid #00d4ff; }
.threat-level-low { border-left: 4px solid #00ff9f; }
```

## API Response Format

### Anomalies Endpoint

```json
{
    "status": "success",
    "anomalies_detected": 5,
    "anomalies": [
        {
            "entity_id": "123",
            "entity_name": "Entity Name",
            "description": "Unusual activity detected",
            "severity": "high",
            "timestamp": "2024-01-15T10:30:00Z",
            "confidence": 0.95
        }
    ]
}
```

### Behavioral Patterns Endpoint

```json
{
    "status": "success",
    "patterns_detected": 3,
    "time_window_days": 30,
    "patterns": [
        {
            "entity_id": "123",
            "entity_name": "Entity Name",
            "pattern_type": "schedule_change",
            "description": "Unusual schedule deviation detected",
            "time_window": 30,
            "deviation": 25.5
        }
    ]
}
```

## Requirements

### Python/Django
- Django 3.2+
- Django REST Framework (for API views)
- Python 3.8+

### JavaScript
- Requires modern browser with ES6 support
- No external JS dependencies required

### CSS
- Bootstrap 5 (included via Kaiadmin template)
- Font Awesome 5 (included via Kaiadmin template)

## Security

- Login required for all views (`@login_required` decorator)
- CSRF token validation on all POST requests
- Database queries use `.get_object_or_404()` for safety
- Error messages sanitized before display

## Performance

- Asynchronous data loading for responsive UI
- Parallel data fetching for dashboard load
- Configurable auto-refresh intervals
- Efficient query using `select_related()` where applicable

## Troubleshooting

### API Endpoints Not Found
- Ensure `threat_analysis` app is in `INSTALLED_APPS`
- Check that URL configuration includes `path('threat-analysis/', include('threat_analysis.urls'))`
- Verify API endpoint paths match the pattern: `/threat-analysis/api/...`

### Styling Not Applied
- Verify static files are collected: `python manage.py collectstatic`
- Check CSS file path is correct
- Clear browser cache (Ctrl+Shift+Delete)

### JavaScript Errors
- Check browser console for errors (F12)
- Verify CSRF token is present in page HTML
- Ensure API endpoints return valid JSON

### Data Not Loading
- Check Django logs for backend errors
- Verify threat_analysis.engine is working correctly
- Ensure Entity objects exist in database
- Check database connectivity

## Customization

### Adding Custom Sections

Add new sections to `dashboard.html`:

```html
<div class="threat-card">
    <h4>Custom Section</h4>
    <div id="customContent"></div>
</div>
```

Load data with JavaScript:

```javascript
async function loadCustomData() {
    const response = await fetch('/your-api-endpoint/');
    const data = await response.json();
    document.getElementById('customContent').innerHTML = renderData(data);
}
```

### Extending API Endpoints

Add new API views in `views.py`:

```python
class CustomThreatAnalysisView(APIView):
    def post(self, request):
        # Your custom logic
        return Response({'status': 'success', 'data': []})
```

Add to `urls.py`:

```python
path('api/custom-analysis/', views.CustomThreatAnalysisView.as_view(), name='custom_analysis'),
```

## Support

For issues or questions:
1. Check the documentation above
2. Review browser console for JavaScript errors
3. Check Django logs for backend errors
4. Verify all files are in correct directories
5. Ensure all dependencies are installed

## License

Part of KDF GEOINT project

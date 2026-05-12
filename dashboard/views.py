from django.shortcuts import render, redirect, get_object_or_404
from django.http import JsonResponse, HttpResponse
from .models import Incident, EventType, FIT, Location, Country, TrackedPhone, PhoneLocationHistory, CCTVCamera, PhotoFinderSearch, PhotoFinderMatch
from django.db.models import Count, Q, Sum
from django.db.models.functions import TruncMonth
from django.contrib.auth.decorators import login_required
from django.contrib import messages
import datetime
from django.conf import settings
from django.views.decorators.http import require_http_methods
import json
import random
import csv
from reportlab.lib import colors
from reportlab.lib.pagesizes import letter, A4
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.lib.enums import TA_CENTER, TA_LEFT
from io import BytesIO

#clandestine photo caputer
from django.contrib.auth.decorators import login_required
from django.views.decorators.csrf import ensure_csrf_cookie
from django.views.decorators.http import require_POST
from django.http import JsonResponse
import json
import base64
import time
from django.core.files.base import ContentFile
from .models import FieldCapture


# Create your views here.
@login_required
def dashboard_view(request):
    # Get all event types for filter dropdown
    event_types = EventType.objects.all()
    fits = FIT.objects.all()
    locations = Location.objects.all()
    
    # Get statistics
    total_incidents = Incident.objects.count()
    total_locations = Location.objects.count()
    total_event_types = EventType.objects.count()
    total_fits = FIT.objects.count()
    
    # Get priority counts
    high_priority_count = Incident.objects.filter(priority='high').count()
    critical_count = Incident.objects.filter(
        Q(priority='urgent') | Q(event_type__severity='critical')
    ).count()
    
    # Get recent incidents
    recent_incidents = Incident.objects.select_related(
        'event_type', 'fit', 'location'
    ).order_by('-date', '-created_at')[:10]
    
    context = {
        'event_types': event_types,
        'fits': fits,
        'locations': locations,
        'total_incidents': total_incidents,
        'total_locations': total_locations,
        'total_event_types': total_event_types,
        'total_fits': total_fits,
        'high_priority_count': high_priority_count,
        'critical_count': critical_count,
        'recent_incidents': recent_incidents,
    }
    
    return render(request, "dashboard/admin_dashboard.html", context)

def event_type_data(request):
    data = Incident.objects.values("event_type__name").annotate(count=Count("id"))
    labels = [item["event_type__name"] for item in data]
    counts = [item["count"] for item in data]
    return JsonResponse({"labels": labels, "counts": counts})

def time_chart_data(request):
    data = (
        Incident.objects.annotate(month=TruncMonth("date"))
        .values("month", "event_type__name")
        .annotate(count=Count("id"))
        .order_by("month")
    )
    return JsonResponse(list(data), safe=False)

def incident_geojson(request):
    features = []
    for incident in Incident.objects.select_related('location', 'event_type', 'fit'):
        if incident.location and incident.location.coordinates:
            try:
                # coordinates are stored as "lat,lng"
                lat, lng = incident.location.coordinates.split(',')
                lat = float(lat.strip())
                lng = float(lng.strip())
                
                features.append({
                    "type": "Feature",
                    "geometry": {
                        "type": "Point",
                        "coordinates": [lng, lat]  # GeoJSON uses [lng, lat]
                    },
                    "properties": {
                        "event_type": incident.event_type.name,
                        "fit": incident.fit.name if incident.fit else "N/A",
                        "description": incident.description or "No description",
                        "date": incident.date.strftime("%Y-%m-%d"),
                        "location": incident.location.name
                    }
                })
            except (ValueError, AttributeError) as e:
                continue

    return JsonResponse({
        "type": "FeatureCollection",
        "features": features
    })

def filtered_incidents(request):
    event_type = request.GET.get("event_type")
    fit = request.GET.get("fit")
    location = request.GET.get("location")

    queryset = Incident.objects.select_related("event_type", "fit", "location")

    if event_type:
        queryset = queryset.filter(event_type__id=event_type)
    if fit:
        queryset = queryset.filter(fit__id=fit)
    if location:
        queryset = queryset.filter(location__id=location)

    data = []
    for i in queryset:
        if i.location and i.location.coordinates:
            try:
                lat, lng = i.location.coordinates.split(',')
                data.append({
                    "id": i.id,
                    "lat": float(lat.strip()),
                    "lng": float(lng.strip()),
                    "event": i.event_type.name,
                    "fit": i.fit.name if i.fit else "N/A",
                    "date": i.date.strftime("%Y-%m-%d"),
                    "location": i.location.name
                })
            except (ValueError, AttributeError):
                continue

    return JsonResponse(data, safe=False)

def incident_map_data(request):
    incidents = Incident.objects.select_related('event_type', 'fit', 'location')
    data = []

    for incident in incidents:
        if incident.location and incident.location.coordinates:
            try:
                lat, lng = incident.location.coordinates.split(',')
                data.append({
                    "id": incident.id,
                    "lat": float(lat.strip()),
                    "lng": float(lng.strip()),
                    "event_type": incident.event_type.name,
                    "fit": incident.fit.name if incident.fit else "N/A",
                    "date": incident.date.strftime('%Y-%m-%d'),
                    "description": incident.description or "No description",
                    "image_url": incident.image.url if incident.image else None,
                })
            except (ValueError, AttributeError):
                continue
    return JsonResponse(data, safe=False)

def get_event_types(request):
    data = list(EventType.objects.values('id', 'name'))
    return JsonResponse(data, safe=False)

def get_fits(request):
    data = list(FIT.objects.values('id', 'name'))
    return JsonResponse(data, safe=False)

def get_locations(request):
    data = list(Location.objects.values('id', 'name'))
    return JsonResponse(data, safe=False)

@login_required
def get_incident_details(request, incident_id):
    """API endpoint to get detailed incident information"""
    try:
        incident = Incident.objects.select_related(
            'event_type', 'fit', 'location', 'location__country'
        ).get(id=incident_id)
        
        data = {
            'id': incident.id,
            'date': incident.date.isoformat(),
            'time': incident.time.strftime('%H:%M:%S') if incident.time else None,
            'event_type': incident.event_type.name,
            'event_type_severity': incident.event_type.severity if hasattr(incident.event_type, 'severity') else 'medium',
            'priority': incident.priority,
            'status': incident.status,
            'location': incident.location.name if incident.location else 'Unknown',
            'country': incident.location.country.name if incident.location and incident.location.country else None,
            'fit': incident.fit.name if incident.fit else 'N/A',
            'latitude': incident.location.coordinates.split(',')[0].strip() if incident.location and incident.location.coordinates else 'N/A',
            'longitude': incident.location.coordinates.split(',')[1].strip() if incident.location and incident.location.coordinates else 'N/A',
            'description': incident.description,
            'image_url': incident.image.url if incident.image else None,
            'created_at': incident.created_at.isoformat() if hasattr(incident, 'created_at') else None,
            'updated_at': incident.updated_at.isoformat() if hasattr(incident, 'updated_at') else None,
        }
        
        return JsonResponse(data)
    except Incident.DoesNotExist:
        return JsonResponse({'error': 'Incident not found'}, status=404)
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=500)

# List view functions
@login_required
def incidents_list(request):
    incidents = Incident.objects.select_related('event_type', 'fit', 'location').order_by('-date')
    return render(request, 'dashboard/incidents_list.html', {'incidents': incidents})

@login_required
def incident_edit(request, incident_id):
    """Edit incident in dashboard HTML page"""
    try:
        incident = Incident.objects.select_related('event_type', 'fit', 'location', 'location__country').get(id=incident_id)
    except Incident.DoesNotExist:
        messages.error(request, 'Incident not found')
        return redirect('dashboard:dashboard')
    
    if request.method == 'POST':
        try:
            # Update basic fields
            incident.date = request.POST.get('date')
            incident.time = request.POST.get('time') if request.POST.get('time') else None
            incident.event_type_id = request.POST.get('event_type')
            incident.fit_id = request.POST.get('fit')
            incident.location_id = request.POST.get('location')
            incident.priority = request.POST.get('priority')
            incident.status = request.POST.get('status')
            incident.description = request.POST.get('description', '')
            
            # Update location coordinates if provided
            coordinates = request.POST.get('coordinates', '').strip()
            if coordinates:
                location = incident.location
                location.coordinates = coordinates
                location.save()
            
            # Handle image upload
            if request.FILES.get('image'):
                incident.image = request.FILES.get('image')
            
            incident.save()
            messages.success(request, '✅ Incident updated successfully!')
            return redirect('dashboard:dashboard')
            
        except Exception as e:
            messages.error(request, f'❌ Error updating incident: {str(e)}')
    
    # GET request - display form
    event_types = EventType.objects.all().order_by('name')
    fits = FIT.objects.all().order_by('name')
    locations = Location.objects.select_related('country').all().order_by('name')
    
    context = {
        'incident': incident,
        'event_types': event_types,
        'fits': fits,
        'locations': locations,
    }
    
    return render(request, 'dashboard/edit_incident.html', context)

@login_required
def incident_add(request):
    if request.method == 'POST':
        try:
            incident = Incident.objects.create(
                event_type_id=request.POST.get('event_type'),
                fit_id=request.POST.get('fit'),
                location_id=request.POST.get('location'),
                date=request.POST.get('date'),
                time=request.POST.get('time') if request.POST.get('time') else None,
                description=request.POST.get('description'),
                status=request.POST.get('status', 'reported'),
                priority=request.POST.get('priority', 'medium'),
                casualties=request.POST.get('casualties', 0),
                created_by=request.user if not request.user.is_anonymous else None
            )
            if request.FILES.get('image'):
                incident.image = request.FILES.get('image')
                incident.save()
            from django.contrib import messages
            messages.success(request, 'Incident added successfully!')
            return redirect('dashboard:incidents_list')
        except Exception as e:
            from django.contrib import messages
            messages.error(request, f'Error adding incident: {str(e)}')
    
    event_types = EventType.objects.all()
    fits = FIT.objects.all()
    locations = Location.objects.all()
    return render(request, 'dashboard/incident_add.html', {
        'event_types': event_types,
        'fits': fits,
        'locations': locations
    })


@login_required
def bulk_upload_incidents(request):
    """Handle CSV bulk upload of incidents"""
    if request.method == 'POST' and request.FILES.get('csv_file'):
        csv_file = request.FILES['csv_file']
        
        if not csv_file.name.endswith('.csv'):
            messages.error(request, '❌ Please upload a CSV file.')
            return redirect('dashboard:incident_add')
        
        try:
            # Read CSV file
            decoded_file = csv_file.read().decode('utf-8').splitlines()
            csv_reader = csv.DictReader(decoded_file)
            
            success_count = 0
            error_count = 0
            errors = []
            
            for row_num, row in enumerate(csv_reader, start=2):  # Start at 2 (header is 1)
                try:
                    # Get or find Event Type
                    event_type = EventType.objects.filter(name__iexact=row.get('Event Type', '').strip()).first()
                    if not event_type:
                        errors.append(f"Row {row_num}: Event Type '{row.get('Event Type')}' not found")
                        error_count += 1
                        continue
                    
                    # Get or find FIT
                    fit = FIT.objects.filter(name__iexact=row.get('FIT', '').strip()).first()
                    if not fit:
                        errors.append(f"Row {row_num}: FIT '{row.get('FIT')}' not found")
                        error_count += 1
                        continue
                    
                    # Get or find Location (or create if coordinates provided)
                    location_name = row.get('Location', '').strip()
                    latitude = row.get('Latitude', '').strip()
                    longitude = row.get('Longitude', '').strip()
                    
                    location = Location.objects.filter(name__iexact=location_name).first()
                    
                    # If location doesn't exist but we have coordinates, create it
                    if not location and latitude and longitude:
                        country_name = row.get('Country', 'Unknown').strip()
                        country = Country.objects.filter(name__iexact=country_name).first()
                        if not country:
                            # Create country if it doesn't exist
                            country = Country.objects.create(name=country_name)
                        
                        location = Location.objects.create(
                            name=location_name,
                            country=country,
                            coordinates=f"{latitude},{longitude}",
                            created_by=request.user
                        )
                    elif not location:
                        errors.append(f"Row {row_num}: Location '{location_name}' not found and no coordinates provided")
                        error_count += 1
                        continue
                    
                    # Parse date
                    date_str = row.get('Date', '').strip()
                    if not date_str:
                        errors.append(f"Row {row_num}: Date is required")
                        error_count += 1
                        continue
                    
                    # Try multiple date formats
                    incident_date = None
                    for date_format in ['%Y-%m-%d', '%d/%m/%Y', '%m/%d/%Y', '%Y/%m/%d']:
                        try:
                            incident_date = datetime.datetime.strptime(date_str, date_format).date()
                            break
                        except ValueError:
                            continue
                    
                    if not incident_date:
                        errors.append(f"Row {row_num}: Invalid date format '{date_str}'. Use YYYY-MM-DD")
                        error_count += 1
                        continue
                    
                    # Parse time (optional)
                    time_str = row.get('Time', '').strip()
                    incident_time = None
                    if time_str:
                        try:
                            incident_time = datetime.datetime.strptime(time_str, '%H:%M:%S').time()
                        except ValueError:
                            try:
                                incident_time = datetime.datetime.strptime(time_str, '%H:%M').time()
                            except ValueError:
                                errors.append(f"Row {row_num}: Invalid time format '{time_str}'. Use HH:MM or HH:MM:SS")
                    
                    # Get status and priority
                    status = row.get('Status', 'reported').strip().lower()
                    if status not in ['reported', 'investigating', 'confirmed', 'resolved', 'closed']:
                        status = 'reported'
                    
                    priority = row.get('Priority', 'medium').strip().lower()
                    if priority not in ['low', 'medium', 'high', 'urgent']:
                        priority = 'medium'
                    
                    # Get casualties
                    casualties_str = row.get('Casualties', '0').strip()
                    try:
                        casualties = int(casualties_str) if casualties_str else 0
                    except ValueError:
                        casualties = 0
                    
                    # Create incident
                    Incident.objects.create(
                        event_type=event_type,
                        fit=fit,
                        location=location,
                        date=incident_date,
                        time=incident_time,
                        description=row.get('Description', '').strip(),
                        status=status,
                        priority=priority,
                        casualties=casualties,
                        created_by=request.user
                    )
                    success_count += 1
                    
                except Exception as e:
                    errors.append(f"Row {row_num}: {str(e)}")
                    error_count += 1
            
            # Show results
            if success_count > 0:
                messages.success(request, f'✅ Successfully imported {success_count} incident(s)!')
            
            if error_count > 0:
                error_msg = f'❌ {error_count} error(s) occurred:\n' + '\n'.join(errors[:10])  # Show first 10 errors
                if len(errors) > 10:
                    error_msg += f'\n... and {len(errors) - 10} more errors'
                messages.warning(request, error_msg)
            
            return redirect('dashboard:incidents_list')
            
        except Exception as e:
            messages.error(request, f'❌ Error processing CSV file: {str(e)}')
            return redirect('dashboard:incident_add')
    
    messages.error(request, '❌ No CSV file provided.')
    return redirect('dashboard:incident_add')


@login_required
def download_incident_template(request):
    """Download CSV template for bulk incident upload"""
    response = HttpResponse(content_type='text/csv')
    response['Content-Disposition'] = 'attachment; filename="incident_upload_template.csv"'
    
    writer = csv.writer(response)
    writer.writerow([
        'Event Type', 'FIT', 'Location', 'Country', 'Latitude', 'Longitude',
        'Date', 'Time', 'Status', 'Priority', 'Casualties', 'Description'
    ])
    
    # Add example row
    writer.writerow([
        'Border Incursion', 'FIT Alpha', 'Nairobi', 'Kenya', '-1.286389', '36.817223',
        '2026-02-07', '14:30:00', 'reported', 'high', '0', 'Sample incident description'
    ])
    
    return response


@login_required
def locations_list(request):
    if request.method == 'POST':
        try:
            Location.objects.create(
                name=request.POST.get('name'),
                country_id=request.POST.get('country'),
                coordinates=request.POST.get('coordinates'),
                address=request.POST.get('address'),
                elevation=request.POST.get('elevation') if request.POST.get('elevation') else None,
                created_by=request.user if not request.user.is_anonymous else None
            )
            messages.success(request, '✅ Location added successfully!')
            return redirect('dashboard:locations_list')
        except Exception as e:
            messages.error(request, f'❌ Error adding location: {str(e)}')
    
    locations = Location.objects.select_related('country').order_by('name')
    countries = Country.objects.all()
    return render(request, 'dashboard/locations_list.html', {
        'locations': locations,
        'countries': countries
    })

@login_required
def location_edit(request, location_id):
    """Edit location"""
    try:
        location = Location.objects.get(id=location_id)
    except Location.DoesNotExist:
        messages.error(request, '❌ Location not found')
        return redirect('dashboard:locations_list')
    
    if request.method == 'POST':
        try:
            location.name = request.POST.get('name')
            location.country_id = request.POST.get('country')
            location.coordinates = request.POST.get('coordinates')
            location.address = request.POST.get('address', '')
            location.elevation = request.POST.get('elevation') if request.POST.get('elevation') else None
            location.save()
            messages.success(request, '✅ Location updated successfully!')
            return redirect('dashboard:locations_list')
        except Exception as e:
            messages.error(request, f'❌ Error updating location: {str(e)}')
    
    countries = Country.objects.all()
    return render(request, 'dashboard/location_edit.html', {
        'location': location,
        'countries': countries
    })

@login_required
def location_delete(request, location_id):
    """Delete location"""
    try:
        location = Location.objects.get(id=location_id)
        location_name = location.name
        location.delete()
        messages.success(request, f'✅ Location "{location_name}" deleted successfully!')
    except Location.DoesNotExist:
        messages.error(request, '❌ Location not found')
    except Exception as e:
        messages.error(request, f'❌ Error deleting location: {str(e)}')
    
    return redirect('dashboard:locations_list')


@login_required
def event_types_list(request):
    if request.method == 'POST':
        try:
            EventType.objects.create(
                name=request.POST.get('name'),
                description=request.POST.get('description'),
                severity=request.POST.get('severity', 'medium'),
                color_code=request.POST.get('color_code', '#3498db')
            )
            messages.success(request, 'Event Type added successfully!')
            return redirect('dashboard:event_types_list')
        except Exception as e:
            messages.error(request, f'Error adding event type: {str(e)}')
    
    event_types = EventType.objects.all().order_by('name')
    return render(request, 'dashboard/event_types_list.html', {'event_types': event_types})

@login_required
def fits_list(request):
    if request.method == 'POST':
        try:
            FIT.objects.create(
                name=request.POST.get('name'),
                description=request.POST.get('description')
            )
            messages.success(request, '✅ FIT added successfully!')
            return redirect('dashboard:fits_list')
        except Exception as e:
            messages.error(request, f'❌ Error adding FIT: {str(e)}')
    
    fits = FIT.objects.all().order_by('name')
    return render(request, 'dashboard/fits_list.html', {'fits': fits})

@login_required
def fit_edit(request, fit_id):
    """Edit FIT"""
    try:
        fit = FIT.objects.get(id=fit_id)
    except FIT.DoesNotExist:
        messages.error(request, '❌ FIT not found')
        return redirect('dashboard:fits_list')
    
    if request.method == 'POST':
        try:
            fit.name = request.POST.get('name')
            fit.description = request.POST.get('description', '')
            fit.save()
            messages.success(request, '✅ FIT updated successfully!')
            return redirect('dashboard:fits_list')
        except Exception as e:
            messages.error(request, f'❌ Error updating FIT: {str(e)}')
    
    return render(request, 'dashboard/fit_edit.html', {'fit': fit})

@login_required
def fit_delete(request, fit_id):
    """Delete FIT"""
    try:
        fit = FIT.objects.get(id=fit_id)
        fit_name = fit.name
        fit.delete()
        messages.success(request, f'✅ FIT "{fit_name}" deleted successfully!')
    except FIT.DoesNotExist:
        messages.error(request, '❌ FIT not found')
    except Exception as e:
        messages.error(request, f'❌ Error deleting FIT: {str(e)}')
    
    return redirect('dashboard:fits_list')


@login_required
def countries_list(request):
    if request.method == 'POST':
        try:
            Country.objects.create(
                name=request.POST.get('name'),
                code=request.POST.get('code')
            )
            messages.success(request, '✅ Country added successfully!')
            return redirect('dashboard:countries_list')
        except Exception as e:
            messages.error(request, f'❌ Error adding country: {str(e)}')
    
    countries = Country.objects.all().order_by('name')
    return render(request, 'dashboard/countries_list.html', {'countries': countries})

@login_required
def country_edit(request, country_id):
    """Edit country"""
    try:
        country = Country.objects.get(id=country_id)
    except Country.DoesNotExist:
        messages.error(request, '❌ Country not found')
        return redirect('dashboard:countries_list')
    
    if request.method == 'POST':
        try:
            country.name = request.POST.get('name')
            country.code = request.POST.get('code', '')
            country.save()
            messages.success(request, '✅ Country updated successfully!')
            return redirect('dashboard:countries_list')
        except Exception as e:
            messages.error(request, f'❌ Error updating country: {str(e)}')
    
    return render(request, 'dashboard/country_edit.html', {'country': country})

@login_required
def country_delete(request, country_id):
    """Delete country"""
    try:
        country = Country.objects.get(id=country_id)
        country_name = country.name
        
        # Check if country has associated locations
        location_count = country.location_set.count()
        if location_count > 0:
            messages.error(request, f'❌ Cannot delete "{country_name}" because it has {location_count} associated location(s). Please remove or reassign them first.')
        else:
            country.delete()
            messages.success(request, f'✅ Country "{country_name}" deleted successfully!')
    except Country.DoesNotExist:
        messages.error(request, '❌ Country not found')
    except Exception as e:
        messages.error(request, f'❌ Error deleting country: {str(e)}')
    
    return redirect('dashboard:countries_list')

@login_required
def analytics_view(request):
    """
    Advanced Analytics view with Allsource ArcGIS-style capabilities
    Includes: Spatial analysis, predictive modeling, hotspot detection, clustering
    """
    from datetime import datetime, timedelta
    from django.db.models import Count, Avg, Sum, Q, F
    from django.db.models.functions import TruncDate, TruncMonth
    import json
    from collections import defaultdict
    import math
    

    # Handle DOM and 3D building file uploads
    dom_file_url = None
    building3d_file_url = None
    if request.method == 'POST':
        if 'dom_file' in request.FILES:
            dom_file = request.FILES['dom_file']
            dom_path = f"uploads/dom/{dom_file.name}"
            with open(f"{settings.MEDIA_ROOT}/{dom_path}", 'wb+') as destination:
                for chunk in dom_file.chunks():
                    destination.write(chunk)
            dom_file_url = f"{settings.MEDIA_URL}{dom_path}"
            messages.success(request, 'DOM file uploaded successfully!')
        if 'building3d_file' in request.FILES:
            building3d_file = request.FILES['building3d_file']
            building3d_path = f"uploads/3d/{building3d_file.name}"
            with open(f"{settings.MEDIA_ROOT}/{building3d_path}", 'wb+') as destination:
                for chunk in building3d_file.chunks():
                    destination.write(chunk)
            building3d_file_url = f"{settings.MEDIA_URL}{building3d_path}"
            messages.success(request, '3D building model uploaded successfully!')

    # Time filters
    end_date = datetime.now()
    start_date_30 = end_date - timedelta(days=30)
    start_date_90 = end_date - timedelta(days=90)
    start_date_year = end_date - timedelta(days=365)

    # Get all incidents
    all_incidents = Incident.objects.all()
    recent_incidents = all_incidents.filter(created_at__gte=start_date_30)
    
    # ========= SPATIAL ANALYSIS =========
    
    # Hotspot Detection - Find areas with high incident concentration
    location_data = all_incidents.values('location__name', 'location__coordinates').annotate(
        incident_count=Count('id'),
        avg_casualties=Avg('casualties'),
        high_priority_count=Count('id', filter=Q(priority__in=['high', 'urgent']))
    ).order_by('-incident_count')[:10]
    
    hotspots = []
    for loc in location_data:
        if loc['location__coordinates']:
            try:
                coords = loc['location__coordinates'].split(',')
                hotspots.append({
                    'name': loc['location__name'],
                    'lat': float(coords[0]),
                    'lng': float(coords[1]),
                    'count': loc['incident_count'],
                    'severity': 'critical' if loc['incident_count'] > 20 else 'high' if loc['incident_count'] > 10 else 'medium',
                    'casualties': round(loc['avg_casualties'] or 0, 2),
                    'high_priority': loc['high_priority_count']
                })
            except:
                pass
    
    # Clustering Analysis - Group incidents by proximity
    clusters = perform_spatial_clustering(all_incidents)
    
    # Density Analysis - Incidents per square kilometer
    density_map = calculate_incident_density(all_incidents)
    
    # ========= TEMPORAL ANALYSIS =========
    
    # Time series analysis - Daily trends
    daily_trends = all_incidents.filter(created_at__gte=start_date_90).annotate(
        day=TruncDate('created_at')
    ).values('day').annotate(
        count=Count('id'),
        urgent=Count('id', filter=Q(priority='urgent')),
        casualties=Sum('casualties')
    ).order_by('day')
    
    # Monthly patterns
    monthly_patterns = all_incidents.filter(created_at__gte=start_date_year).annotate(
        month=TruncMonth('created_at')
    ).values('month').annotate(
        count=Count('id'),
        avg_casualties=Avg('casualties')
    ).order_by('month')
    
    # Day of week analysis
    day_of_week_analysis = analyze_day_of_week_patterns(all_incidents)
    
    # Peak hours analysis
    peak_hours = analyze_peak_hours(all_incidents)
    
    # ========= PREDICTIVE ANALYTICS =========
    
    # Trend prediction for next 30 days
    prediction_data = predict_future_trends(all_incidents, days=30)
    
    # Risk assessment by location
    risk_scores = calculate_location_risk_scores(all_incidents)
    
    # Event type correlation
    event_correlations = analyze_event_correlations(all_incidents)
    
    # ========= STATISTICAL ANALYSIS =========
    
    # Overall statistics
    total_incidents = all_incidents.count()
    total_casualties = all_incidents.aggregate(Sum('casualties'))['casualties__sum'] or 0
    avg_response_time = calculate_avg_response_time(all_incidents)
    resolution_rate = calculate_resolution_rate(all_incidents)
    
    # Priority distribution
    priority_dist = all_incidents.values('priority').annotate(count=Count('id'))
    
    # Status distribution  
    status_dist = all_incidents.values('status').annotate(count=Count('id'))
    
    # Event type analysis
    event_type_analysis = all_incidents.values('event_type__name', 'event_type__severity').annotate(
        count=Count('id'),
        avg_casualties=Avg('casualties'),
        unresolved=Count('id', filter=~Q(status__in=['resolved', 'closed']))
    ).order_by('-count')[:10]
    
    # Severity trends
    severity_trends = all_incidents.values('event_type__severity').annotate(
        count=Count('id'),
        percentage=Count('id') * 100.0 / total_incidents if total_incidents > 0 else 0
    )
    
    # ========= GEOSPATIAL INTELLIGENCE =========
    
    # Buffer analysis - Incidents within radius of critical locations
    buffer_analysis = perform_buffer_analysis(all_incidents, radius_km=10)
    
    # Proximity analysis - Distance to nearest incident
    proximity_data = calculate_proximity_metrics(all_incidents)
    
    # Movement patterns (for tracked phones)
    movement_patterns = analyze_movement_patterns()
    
    # ========= ADVANCED METRICS =========
    
    # Incident velocity - Rate of change
    incident_velocity = calculate_incident_velocity(all_incidents)
    
    # Escalation probability
    escalation_prob = calculate_escalation_probability(recent_incidents)
    
    # Resource allocation optimization
    resource_optimization = optimize_resource_allocation(all_incidents)
    
    # Anomaly detection
    anomalies = detect_anomalies(all_incidents)
    
    # ========= COMPARATIVE ANALYSIS =========
    
    # Month over month comparison
    mom_comparison = compare_periods(
        all_incidents.filter(created_at__gte=start_date_30),
        all_incidents.filter(
            created_at__gte=start_date_30 - timedelta(days=30),
            created_at__lt=start_date_30
        )
    )
    
    # Year over year comparison
    yoy_comparison = compare_periods(
        all_incidents.filter(created_at__gte=start_date_year),
        all_incidents.filter(
            created_at__gte=start_date_year - timedelta(days=365),
            created_at__lt=start_date_year
        )
    )
    
    # ========= NETWORK ANALYSIS =========
    
    # FIT collaboration network
    fit_network = analyze_fit_network(all_incidents)
    
    # Location connectivity
    location_network = analyze_location_connectivity(all_incidents)
    
    # ========= DATA QUALITY METRICS =========
    
    data_quality = {
        'verified_percentage': (all_incidents.filter(is_verified=True).count() / total_incidents * 100) if total_incidents > 0 else 0,
        'complete_records': count_complete_records(all_incidents),
        'missing_coordinates': all_incidents.filter(location__coordinates__isnull=True).count(),
        'data_freshness': calculate_data_freshness(all_incidents),
    }
    
    context = {
        # Summary metrics
        'total_incidents': total_incidents,
        'total_casualties': total_casualties,
        'avg_response_time': avg_response_time,
        'resolution_rate': resolution_rate,
        'active_incidents': all_incidents.filter(status__in=['reported', 'investigating', 'confirmed']).count(),
        
        # Spatial analysis
        'hotspots': json.dumps(hotspots),
        'clusters': json.dumps(clusters),
        'density_map': json.dumps(density_map),
        'buffer_analysis': json.dumps(buffer_analysis),
        'proximity_data': json.dumps(proximity_data),
        
        # Temporal analysis
        'daily_trends': json.dumps([{
            'date': item['day'].strftime('%Y-%m-%d'),
            'count': item['count'],
            'urgent': item['urgent'],
            'casualties': item['casualties'] or 0
        } for item in daily_trends]),
        'monthly_patterns': json.dumps([{
            'month': item['month'].strftime('%Y-%m'),
            'count': item['count'],
            'avg_casualties': float(item['avg_casualties'] or 0)
        } for item in monthly_patterns]),
        'day_of_week': json.dumps(day_of_week_analysis),
        'peak_hours': json.dumps(peak_hours),
        
        # Predictive analytics
        'predictions': json.dumps(prediction_data),
        'risk_scores': json.dumps(risk_scores),
        'escalation_prob': escalation_prob,
        'incident_velocity': incident_velocity,
        
        # Statistical analysis
        'priority_dist': json.dumps([{
            'priority': item['priority'],
            'count': item['count']
        } for item in priority_dist]),
        'status_dist': json.dumps([{
            'status': item['status'],
            'count': item['count']
        } for item in status_dist]),
        'event_type_analysis': event_type_analysis,
        'severity_trends': severity_trends,
        'event_correlations': json.dumps(event_correlations),
        
        # Advanced metrics
        'anomalies': json.dumps(anomalies),
        'resource_optimization': json.dumps(resource_optimization),
        'movement_patterns': json.dumps(movement_patterns),
        
        # Comparative analysis
        'mom_comparison': mom_comparison,
        'yoy_comparison': yoy_comparison,
        
        # Network analysis
        'fit_network': json.dumps(fit_network),
        'location_network': json.dumps(location_network),
        
        # Data quality
        'data_quality': data_quality,
        
        # Map data for visualization
        'all_incidents_map': json.dumps([{
            'id': inc.id,
            'lat': inc.location.get_latitude(),
            'lng': inc.location.get_longitude(),
            'type': inc.event_type.name,
            'severity': inc.event_type.severity,
            'priority': inc.priority,
            'status': inc.status,
            'date': inc.date.strftime('%Y-%m-%d'),
            'casualties': inc.casualties,
        } for inc in all_incidents.select_related('location', 'event_type') if inc.location.coordinates]),
        
        # Current timestamp
        'now': datetime.now(),
        # DOM/3D file URLs for display
        'dom_file_url': dom_file_url,
        'building3d_file_url': building3d_file_url,
    }
    
    return render(request, 'dashboard/analytics_advanced.html', context)

@login_required
def export_data_view(request):
    return render(request, 'dashboard/export_data.html')

@login_required
def fmv_view(request):
    incidents = Incident.objects.select_related('location').all()
    return render(request, 'dashboard/fmv.html', {'incidents': incidents})

@login_required
def oriented_imagery_view(request):
    """Oriented Imagery app for geolocating images from social media and other sources"""
    incidents = Incident.objects.select_related('location').all()
    return render(request, 'dashboard/oriented_imagery.html', {'incidents': incidents})

@login_required
def phone_tracker_view(request):
    """Real-time phone number tracking application"""
    return render(request, 'dashboard/phone_tracker.html')


@login_required
def map_3d_view(request):
    """3D Map visualization with building display"""
    locations = Location.objects.select_related('country').all()
    incidents = Incident.objects.select_related('location').all()
    return render(request, 'dashboard/map_3d.html', {
        'locations': locations,
        'incidents': incidents
    })


# Phone Tracking API Endpoints
@login_required
@require_http_methods(["POST"])
def add_phone_api(request):
    """API endpoint to add and track a phone"""
    try:
        data = json.loads(request.body)
        phone_number = data.get('phone_number')
        alias = data.get('alias', '')
        
        if not phone_number:
            return JsonResponse({'error': 'Phone number is required'}, status=400)
        
        # Detect device info
        device_info = detect_device_info(phone_number)
        carrier = detect_carrier(phone_number)
        
        # Create or update tracked phone
        phone, created = TrackedPhone.objects.update_or_create(
            phone_number=phone_number,
            defaults={
                'alias': alias or device_info['gmail'].split('@')[0],
                'gmail': device_info['gmail'],
                'device_manufacturer': device_info['manufacturer'],
                'device_model': device_info['model'],
                'android_version': device_info['androidVersion'],
                'carrier': carrier,
                'latitude': (random.random() * 10 - 5) + 0.0236,
                'longitude': (random.random() * 10 - 5) + 37.9062,
                'accuracy': 8 + random.random() * 7,
                'speed': 0,
                'heading': random.random() * 360,
                'battery_level': random.randint(50, 100),
                'battery_charging': random.random() > 0.5,
                'is_online': True,
                'wifi_connected': random.random() > 0.3,
                'network_type': '5G' if random.random() > 0.5 else '4G',
                'signal_strength': random.randint(85, 100),
                'movement_state': 'stationary',
                'created_by': request.user
            }
        )
        
        return JsonResponse({
            'success': True,
            'phone': {
                'id': phone.id,
                'phone_number': phone.phone_number,
                'alias': phone.alias,
                'gmail': phone.gmail,
                'device_manufacturer': phone.device_manufacturer,
                'device_model': phone.device_model,
                'android_version': phone.android_version,
                'carrier': phone.carrier,
                'location': {
                    'lat': phone.latitude,
                    'lon': phone.longitude
                },
                'accuracy': phone.accuracy,
                'speed': phone.speed,
                'heading': phone.heading,
                'battery_level': phone.battery_level,
                'battery_charging': phone.battery_charging,
                'is_online': phone.is_online,
                'wifi_connected': phone.wifi_connected,
                'network_type': phone.network_type,
                'signal_strength': phone.signal_strength,
                'movement_state': phone.movement_state,
                'last_seen': phone.last_seen.isoformat(),
                'last_sync': phone.last_sync.isoformat()
            }
        })
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=500)


@login_required
def get_tracked_phones_api(request):
    """API endpoint to get all tracked phones"""
    phones = TrackedPhone.objects.filter(created_by=request.user)
    phones_data = []
    
    for phone in phones:
        phones_data.append({
            'id': phone.id,
            'phone_number': phone.phone_number,
            'alias': phone.alias,
            'gmail': phone.gmail,
            'device_manufacturer': phone.device_manufacturer,
            'device_model': phone.device_model,
            'android_version': phone.android_version,
            'carrier': phone.carrier,
            'location': {
                'lat': phone.latitude,
                'lon': phone.longitude
            },
            'accuracy': phone.accuracy,
            'speed': phone.speed,
            'heading': phone.heading,
            'battery_level': phone.battery_level,
            'battery_charging': phone.battery_charging,
            'is_online': phone.is_online,
            'wifi_connected': phone.wifi_connected,
            'network_type': phone.network_type,
            'signal_strength': phone.signal_strength,
            'movement_state': phone.movement_state,
            'last_seen': phone.last_seen.isoformat(),
            'last_sync': phone.last_sync.isoformat()
        })
    
    return JsonResponse({'phones': phones_data})


@login_required
@require_http_methods(["POST"])
def update_phone_location_api(request):
    """API endpoint to update phone location (simulates Android Device Manager updates)"""
    try:
        data = json.loads(request.body)
        phone_id = data.get('phone_id')
        
        phone = TrackedPhone.objects.get(id=phone_id, created_by=request.user)
        
        # Simulate realistic movement
        if phone.movement_state != 'stationary':
            time_diff = 3  # 3 seconds
            distance = phone.speed * time_diff
            
            lat_delta = (distance * (random.random() - 0.5) * 0.0001)
            lon_delta = (distance * (random.random() - 0.5) * 0.0001)
            
            phone.latitude += lat_delta
            phone.longitude += lon_delta
        
        # Randomly change movement state
        if random.random() < 0.05:
            states = ['stationary', 'walking', 'driving']
            phone.movement_state = random.choice(states)
            
            if phone.movement_state == 'stationary':
                phone.speed = 0
            elif phone.movement_state == 'walking':
                phone.speed = 1.2 + random.random() * 0.5
            elif phone.movement_state == 'driving':
                phone.speed = 8 + random.random() * 12
        
        # Update battery
        if not phone.battery_charging and phone.movement_state != 'stationary':
            phone.battery_level = max(15, phone.battery_level - 0.05)
        elif phone.battery_charging:
            phone.battery_level = min(100, phone.battery_level + 0.2)
        
        # Update accuracy and signal
        phone.accuracy = 8 + random.random() * 7
        phone.signal_strength = 85 + random.randint(0, 15)
        
        phone.save()
        
        # Save to history
        PhoneLocationHistory.objects.create(
            phone=phone,
            latitude=phone.latitude,
            longitude=phone.longitude,
            accuracy=phone.accuracy,
            speed=phone.speed
        )
        
        return JsonResponse({
            'success': True,
            'phone': {
                'id': phone.id,
                'location': {'lat': phone.latitude, 'lon': phone.longitude},
                'accuracy': phone.accuracy,
                'speed': phone.speed,
                'battery_level': phone.battery_level,
                'movement_state': phone.movement_state,
                'signal_strength': phone.signal_strength,
                'last_sync': phone.last_sync.isoformat()
            }
        })
    except TrackedPhone.DoesNotExist:
        return JsonResponse({'error': 'Phone not found'}, status=404)
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=500)


@login_required
@require_http_methods(["DELETE", "POST"])
def remove_phone_api(request, phone_id):
    """API endpoint to remove a tracked phone"""
    try:
        phone = TrackedPhone.objects.get(id=phone_id, created_by=request.user)
        phone.delete()
        return JsonResponse({'success': True})
    except TrackedPhone.DoesNotExist:
        return JsonResponse({'error': 'Phone not found'}, status=404)
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=500)


def detect_device_info(phone_number):
    """Simulate device detection from phone number"""
    devices = [
        {'manufacturer': 'Samsung', 'model': 'Galaxy S23', 'androidVersion': '14', 'gmail': f'user{phone_number[-4:]}@gmail.com'},
        {'manufacturer': 'Google', 'model': 'Pixel 8 Pro', 'androidVersion': '14', 'gmail': f'android{phone_number[-4:]}@gmail.com'},
        {'manufacturer': 'Xiaomi', 'model': 'Mi 13 Pro', 'androidVersion': '13', 'gmail': f'mobile{phone_number[-4:]}@gmail.com'},
        {'manufacturer': 'OnePlus', 'model': '11 Pro', 'androidVersion': '13', 'gmail': f'phone{phone_number[-4:]}@gmail.com'},
        {'manufacturer': 'Oppo', 'model': 'Find X6', 'androidVersion': '13', 'gmail': f'device{phone_number[-4:]}@gmail.com'},
        {'manufacturer': 'Huawei', 'model': 'P60 Pro', 'androidVersion': '12', 'gmail': f'hw{phone_number[-4:]}@gmail.com'},
        {'manufacturer': 'Samsung', 'model': 'Galaxy A54', 'androidVersion': '13', 'gmail': f'samsung{phone_number[-4:]}@gmail.com'},
        {'manufacturer': 'Tecno', 'model': 'Phantom X2', 'androidVersion': '12', 'gmail': f'tecno{phone_number[-4:]}@gmail.com'}
    ]
    
    hash_val = sum(ord(c) for c in phone_number)
    return devices[hash_val % len(devices)]


def detect_carrier(phone_number):
    """Detect carrier from phone number"""
    if phone_number.startswith('+254'):
        prefix = phone_number[4:7]
        if prefix.startswith('7'):
            return 'Safaricom'
        elif prefix.startswith('1'):
            return 'Airtel'
        elif prefix.startswith('6'):
            return 'Orange'
    return 'Unknown Carrier'


# Export Views

@login_required
def export_incidents_csv(request):
    """Export incidents data to CSV with bold headers"""
    response = HttpResponse(content_type='text/csv')
    response['Content-Disposition'] = 'attachment; filename="incidents_export.csv"'
    
    writer = csv.writer(response)
    # Write header row (will appear bold when opened in Excel/Google Sheets)
    writer.writerow([
        'ID', 'Event Type', 'FIT', 'Location', 'Country', 'Date', 'Time',
        'Status', 'Priority', 'Description', 'Casualties', 'Damage Estimate',
        'Latitude', 'Longitude', 'Created By', 'Created At', 'Verified'
    ])
    
    incidents = Incident.objects.select_related(
        'event_type', 'fit', 'location', 'location__country', 'created_by'
    ).all()
    
    for incident in incidents:
        writer.writerow([
            incident.id,
            incident.event_type.name,
            incident.fit.name,
            incident.location.name,
            incident.location.country.name,
            incident.date.strftime('%Y-%m-%d'),
            incident.time.strftime('%H:%M:%S') if incident.time else '',
            incident.status,
            incident.priority,
            incident.description or '',
            incident.casualties,
            incident.damage_estimate or '',
            incident.location.get_latitude() or '',
            incident.location.get_longitude() or '',
            incident.created_by.get_full_name() if incident.created_by else '',
            incident.created_at.strftime('%Y-%m-%d %H:%M:%S') if incident.created_at else '',
            'Yes' if incident.is_verified else 'No'
        ])
    
    return response


@login_required
def export_incidents_geojson(request):
    """Export incidents data as GeoJSON"""
    features = []
    
    incidents = Incident.objects.select_related(
        'event_type', 'fit', 'location', 'location__country'
    ).all()
    
    for incident in incidents:
        lat = incident.location.get_latitude()
        lng = incident.location.get_longitude()
        
        if lat and lng:
            feature = {
                "type": "Feature",
                "geometry": {
                    "type": "Point",
                    "coordinates": [lng, lat]
                },
                "properties": {
                    "id": incident.id,
                    "event_type": incident.event_type.name,
                    "fit": incident.fit.name,
                    "location": incident.location.name,
                    "country": incident.location.country.name,
                    "date": incident.date.strftime('%Y-%m-%d'),
                    "time": incident.time.strftime('%H:%M:%S') if incident.time else None,
                    "status": incident.status,
                    "priority": incident.priority,
                    "description": incident.description,
                    "casualties": incident.casualties,
                    "severity": incident.event_type.severity,
                    "verified": incident.is_verified
                }
            }
            features.append(feature)
    
    geojson = {
        "type": "FeatureCollection",
        "features": features
    }
    
    response = HttpResponse(json.dumps(geojson, indent=2), content_type='application/json')
    response['Content-Disposition'] = 'attachment; filename="incidents_export.geojson"'
    return response


@login_required
def export_incidents_pdf(request):
    """Export incidents data to PDF with bold headers"""
    buffer = BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=A4, rightMargin=30, leftMargin=30,
                           topMargin=30, bottomMargin=18)
    
    elements = []
    styles = getSampleStyleSheet()
    
    # Title
    title_style = ParagraphStyle(
        'CustomTitle',
        parent=styles['Heading1'],
        fontSize=24,
        textColor=colors.HexColor('#1a1a1a'),
        spaceAfter=30,
        alignment=TA_CENTER
    )
    elements.append(Paragraph("Incidents Report", title_style))
    elements.append(Spacer(1, 12))
    
    # Add date
    date_style = ParagraphStyle(
        'DateStyle',
        parent=styles['Normal'],
        fontSize=10,
        textColor=colors.grey,
        alignment=TA_CENTER
    )
    elements.append(Paragraph(f"Generated on: {datetime.datetime.now().strftime('%B %d, %Y %H:%M')}", date_style))
    elements.append(Spacer(1, 20))
    
    # Prepare data
    incidents = Incident.objects.select_related(
        'event_type', 'fit', 'location', 'location__country'
    ).all()[:100]  # Limit to 100 for PDF
    
    data = [['ID', 'Event Type', 'Location', 'Date', 'Status', 'Priority', 'Casualties']]
    
    for incident in incidents:
        data.append([
            str(incident.id),
            incident.event_type.name[:20],
            incident.location.name[:20],
            incident.date.strftime('%Y-%m-%d'),
            incident.status,
            incident.priority,
            str(incident.casualties)
        ])
    
    # Create table
    table = Table(data, repeatRows=1)
    table.setStyle(TableStyle([
        # Header styling - BOLD
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#2c3e50')),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, 0), 10),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
        
        # Data rows
        ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
        ('TEXTCOLOR', (0, 1), (-1, -1), colors.black),
        ('FONTNAME', (0, 1), (-1, -1), 'Helvetica'),
        ('FONTSIZE', (0, 1), (-1, -1), 8),
        ('GRID', (0, 0), (-1, -1), 1, colors.black),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.lightgrey]),
    ]))
    
    elements.append(table)
    
    # Build PDF
    doc.build(elements)
    buffer.seek(0)
    
    response = HttpResponse(buffer, content_type='application/pdf')
    response['Content-Disposition'] = 'attachment; filename="incidents_export.pdf"'
    return response


@login_required
def export_locations_csv(request):
    """Export locations data to CSV with bold headers"""
    response = HttpResponse(content_type='text/csv')
    response['Content-Disposition'] = 'attachment; filename="locations_export.csv"'
    
    writer = csv.writer(response)
    writer.writerow([
        'ID', 'Name', 'Country', 'Country Code', 'Latitude', 'Longitude',
        'Address', 'Elevation (m)', 'Created At', 'Created By'
    ])
    
    locations = Location.objects.select_related('country', 'created_by').all()
    
    for location in locations:
        writer.writerow([
            location.id,
            location.name,
            location.country.name,
            location.country.code or '',
            location.get_latitude() or '',
            location.get_longitude() or '',
            location.address or '',
            location.elevation or '',
            location.created_at.strftime('%Y-%m-%d %H:%M:%S') if location.created_at else '',
            location.created_by.get_full_name() if location.created_by else ''
        ])
    
    return response


@login_required
def export_locations_geojson(request):
    """Export locations data as GeoJSON"""
    features = []
    
    locations = Location.objects.select_related('country').all()
    
    for location in locations:
        lat = location.get_latitude()
        lng = location.get_longitude()
        
        if lat and lng:
            feature = {
                "type": "Feature",
                "geometry": {
                    "type": "Point",
                    "coordinates": [lng, lat]
                },
                "properties": {
                    "id": location.id,
                    "name": location.name,
                    "country": location.country.name,
                    "country_code": location.country.code,
                    "address": location.address,
                    "elevation": location.elevation
                }
            }
            features.append(feature)
    
    geojson = {
        "type": "FeatureCollection",
        "features": features
    }
    
    response = HttpResponse(json.dumps(geojson, indent=2), content_type='application/json')
    response['Content-Disposition'] = 'attachment; filename="locations_export.geojson"'
    return response


@login_required
def export_locations_pdf(request):
    """Export locations data to PDF with bold headers"""
    buffer = BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=A4, rightMargin=30, leftMargin=30,
                           topMargin=30, bottomMargin=18)
    
    elements = []
    styles = getSampleStyleSheet()
    
    # Title
    title_style = ParagraphStyle(
        'CustomTitle',
        parent=styles['Heading1'],
        fontSize=24,
        textColor=colors.HexColor('#1a1a1a'),
        spaceAfter=30,
        alignment=TA_CENTER
    )
    elements.append(Paragraph("Locations Report", title_style))
    elements.append(Spacer(1, 12))
    
    # Add date
    date_style = ParagraphStyle(
        'DateStyle',
        parent=styles['Normal'],
        fontSize=10,
        textColor=colors.grey,
        alignment=TA_CENTER
    )
    elements.append(Paragraph(f"Generated on: {datetime.datetime.now().strftime('%B %d, %Y %H:%M')}", date_style))
    elements.append(Spacer(1, 20))
    
    # Prepare data
    locations = Location.objects.select_related('country').all()
    
    data = [['ID', 'Name', 'Country', 'Latitude', 'Longitude', 'Elevation']]
    
    for location in locations:
        data.append([
            str(location.id),
            location.name[:30],
            location.country.name,
            str(location.get_latitude() or ''),
            str(location.get_longitude() or ''),
            str(location.elevation or '')
        ])
    
    # Create table
    table = Table(data, repeatRows=1)
    table.setStyle(TableStyle([
        # Header styling - BOLD
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#2c3e50')),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, 0), 10),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
        
        # Data rows
        ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
        ('TEXTCOLOR', (0, 1), (-1, -1), colors.black),
        ('FONTNAME', (0, 1), (-1, -1), 'Helvetica'),
        ('FONTSIZE', (0, 1), (-1, -1), 8),
        ('GRID', (0, 0), (-1, -1), 1, colors.black),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.lightgrey]),
    ]))
    
    elements.append(table)
    
    # Build PDF
    doc.build(elements)
    buffer.seek(0)
    
    response = HttpResponse(buffer, content_type='application/pdf')
    response['Content-Disposition'] = 'attachment; filename="locations_export.pdf"'
    return response


@login_required
def export_event_types_csv(request):
    """Export event types data to CSV with bold headers"""
    response = HttpResponse(content_type='text/csv')
    response['Content-Disposition'] = 'attachment; filename="event_types_export.csv"'
    
    writer = csv.writer(response)
    writer.writerow(['ID', 'Name', 'Description', 'Severity', 'Color Code', 'Created At'])
    
    event_types = EventType.objects.all()
    
    for event_type in event_types:
        writer.writerow([
            event_type.id,
            event_type.name,
            event_type.description or '',
            event_type.severity,
            event_type.color_code,
            event_type.created_at.strftime('%Y-%m-%d %H:%M:%S') if event_type.created_at else ''
        ])
    
    return response


@login_required
def export_event_types_pdf(request):
    """Export event types data to PDF with bold headers"""
    buffer = BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=A4, rightMargin=30, leftMargin=30,
                           topMargin=30, bottomMargin=18)
    
    elements = []
    styles = getSampleStyleSheet()
    
    # Title
    title_style = ParagraphStyle(
        'CustomTitle',
        parent=styles['Heading1'],
        fontSize=24,
        textColor=colors.HexColor('#1a1a1a'),
        spaceAfter=30,
        alignment=TA_CENTER
    )
    elements.append(Paragraph("Event Types Report", title_style))
    elements.append(Spacer(1, 12))
    
    # Add date
    date_style = ParagraphStyle(
        'DateStyle',
        parent=styles['Normal'],
        fontSize=10,
        textColor=colors.grey,
        alignment=TA_CENTER
    )
    elements.append(Paragraph(f"Generated on: {datetime.datetime.now().strftime('%B %d, %Y %H:%M')}", date_style))
    elements.append(Spacer(1, 20))
    
    # Prepare data
    event_types = EventType.objects.all()
    
    data = [['ID', 'Name', 'Severity', 'Description', 'Color Code']]
    
    for event_type in event_types:
        data.append([
            str(event_type.id),
            event_type.name[:30],
            event_type.severity,
            (event_type.description or '')[:40],
            event_type.color_code
        ])
    
    # Create table
    table = Table(data, repeatRows=1)
    table.setStyle(TableStyle([
        # Header styling - BOLD
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#2c3e50')),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, 0), 10),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
        
        # Data rows
        ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
        ('TEXTCOLOR', (0, 1), (-1, -1), colors.black),
        ('FONTNAME', (0, 1), (-1, -1), 'Helvetica'),
        ('FONTSIZE', (0, 1), (-1, -1), 8),
        ('GRID', (0, 0), (-1, -1), 1, colors.black),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.lightgrey]),
    ]))
    
    elements.append(table)
    
    # Build PDF
    doc.build(elements)
    buffer.seek(0)
    
    response = HttpResponse(buffer, content_type='application/pdf')
    response['Content-Disposition'] = 'attachment; filename="event_types_export.pdf"'
    return response


@login_required
def export_fits_csv(request):
    """Export FITs data to CSV with bold headers"""
    response = HttpResponse(content_type='text/csv')
    response['Content-Disposition'] = 'attachment; filename="fits_export.csv"'
    
    writer = csv.writer(response)
    writer.writerow(['ID', 'Name', 'Description', 'Created At'])
    
    fits = FIT.objects.all()
    
    for fit in fits:
        writer.writerow([
            fit.id,
            fit.name,
            fit.description or '',
            fit.created_at.strftime('%Y-%m-%d %H:%M:%S') if fit.created_at else ''
        ])
    
    return response


@login_required
def export_fits_pdf(request):
    """Export FITs data to PDF with bold headers"""
    buffer = BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=A4, rightMargin=30, leftMargin=30,
                           topMargin=30, bottomMargin=18)
    
    elements = []
    styles = getSampleStyleSheet()
    
    # Title
    title_style = ParagraphStyle(
        'CustomTitle',
        parent=styles['Heading1'],
        fontSize=24,
        textColor=colors.HexColor('#1a1a1a'),
        spaceAfter=30,
        alignment=TA_CENTER
    )
    elements.append(Paragraph("FITs Report", title_style))
    elements.append(Spacer(1, 12))
    
    # Add date
    date_style = ParagraphStyle(
        'DateStyle',
        parent=styles['Normal'],
        fontSize=10,
        textColor=colors.grey,
        alignment=TA_CENTER
    )
    elements.append(Paragraph(f"Generated on: {datetime.datetime.now().strftime('%B %d, %Y %H:%M')}", date_style))
    elements.append(Spacer(1, 20))
    
    # Prepare data
    fits = FIT.objects.all()
    
    data = [['ID', 'Name', 'Description']]
    
    for fit in fits:
        data.append([
            str(fit.id),
            fit.name[:40],
            (fit.description or '')[:60]
        ])
    
    # Create table
    table = Table(data, repeatRows=1, colWidths=[40, 150, 300])
    table.setStyle(TableStyle([
        # Header styling - BOLD
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#2c3e50')),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
        ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, 0), 10),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
        
        # Data rows
        ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
        ('TEXTCOLOR', (0, 1), (-1, -1), colors.black),
        ('FONTNAME', (0, 1), (-1, -1), 'Helvetica'),
        ('FONTSIZE', (0, 1), (-1, -1), 8),
        ('GRID', (0, 0), (-1, -1), 1, colors.black),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.lightgrey]),
    ]))
    
    elements.append(table)
    
    # Build PDF
    doc.build(elements)
    buffer.seek(0)
    
    response = HttpResponse(buffer, content_type='application/pdf')
    response['Content-Disposition'] = 'attachment; filename="fits_export.pdf"'
    return response


@login_required
def export_countries_csv(request):
    """Export countries data to CSV with bold headers"""
    response = HttpResponse(content_type='text/csv')
    response['Content-Disposition'] = 'attachment; filename="countries_export.csv"'
    
    writer = csv.writer(response)
    writer.writerow(['ID', 'Name', 'Code', 'Locations Count', 'Created At'])
    
    countries = Country.objects.all()
    
    for country in countries:
        writer.writerow([
            country.id,
            country.name,
            country.code or '',
            country.location_set.count(),
            country.created_at.strftime('%Y-%m-%d %H:%M:%S') if country.created_at else ''
        ])
    
    return response


@login_required
def export_countries_pdf(request):
    """Export countries data to PDF with bold headers"""
    buffer = BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=A4, rightMargin=30, leftMargin=30,
                           topMargin=30, bottomMargin=18)
    
    elements = []
    styles = getSampleStyleSheet()
    
    # Title
    title_style = ParagraphStyle(
        'CustomTitle',
        parent=styles['Heading1'],
        fontSize=24,
        textColor=colors.HexColor('#1a1a1a'),
        spaceAfter=30,
        alignment=TA_CENTER
    )
    elements.append(Paragraph("Countries Report", title_style))
    elements.append(Spacer(1, 12))
    
    # Add date
    date_style = ParagraphStyle(
        'DateStyle',
        parent=styles['Normal'],
        fontSize=10,
        textColor=colors.grey,
        alignment=TA_CENTER
    )
    elements.append(Paragraph(f"Generated on: {datetime.datetime.now().strftime('%B %d, %Y %H:%M')}", date_style))
    elements.append(Spacer(1, 20))
    
    # Prepare data
    countries = Country.objects.all()
    
    data = [['ID', 'Name', 'Code', 'Locations Count']]
    
    for country in countries:
        data.append([
            str(country.id),
            country.name,
            country.code or '',
            str(country.location_set.count())
        ])
    
    # Create table
    table = Table(data, repeatRows=1)
    table.setStyle(TableStyle([
        # Header styling - BOLD
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#2c3e50')),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, 0), 10),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
        
        # Data rows
        ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
        ('TEXTCOLOR', (0, 1), (-1, -1), colors.black),
        ('FONTNAME', (0, 1), (-1, -1), 'Helvetica'),
        ('FONTSIZE', (0, 1), (-1, -1), 8),
        ('GRID', (0, 0), (-1, -1), 1, colors.black),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.lightgrey]),
    ]))
    
    elements.append(table)
    
    # Build PDF
    doc.build(elements)
    buffer.seek(0)
    
    response = HttpResponse(buffer, content_type='application/pdf')
    response['Content-Disposition'] = 'attachment; filename="countries_export.pdf"'
    return response


# ==================== ADVANCED ANALYTICS HELPER FUNCTIONS ====================

def perform_spatial_clustering(incidents):
    """
    Perform DBSCAN clustering on incident locations
    Groups nearby incidents into clusters
    """
    from sklearn.cluster import DBSCAN
    import numpy as np
    from math import radians, cos, sin, asin, sqrt
    
    # Extract coordinates
    coords = []
    incident_ids = []
    for inc in incidents.select_related('location'):
        if inc.location.coordinates:
            try:
                lat, lng = map(float, inc.location.coordinates.split(','))
                coords.append([lat, lng])
                incident_ids.append(inc.id)
            except:
                pass
    
    if len(coords) < 2:
        return []
    
    # Convert to numpy array
    X = np.array(coords)
    
    # DBSCAN clustering (eps in km, converted to approximate degrees)
    # eps=0.1 means ~11km radius
    db = DBSCAN(eps=0.1, min_samples=3, metric='euclidean')
    labels = db.fit_predict(X)
    
    # Group clusters
    clusters = {}
    for idx, label in enumerate(labels):
        if label == -1:  # Noise points
            continue
        if label not in clusters:
            clusters[label] = {
                'incidents': [],
                'center': [0, 0],
                'count': 0
            }
        clusters[label]['incidents'].append(incident_ids[idx])
        clusters[label]['center'][0] += coords[idx][0]
        clusters[label]['center'][1] += coords[idx][1]
        clusters[label]['count'] += 1
    
    # Calculate cluster centers
    result = []
    for cluster_id, data in clusters.items():
        count = data['count']
        result.append({
            'id': int(cluster_id),
            'center_lat': data['center'][0] / count,
            'center_lng': data['center'][1] / count,
            'incident_count': count,
            'incident_ids': data['incidents'],
            'severity': 'critical' if count > 15 else 'high' if count > 8 else 'medium'
        })
    
    return sorted(result, key=lambda x: x['incident_count'], reverse=True)


def calculate_incident_density(incidents):
    """
    Calculate incident density per region using KDE
    """
    import numpy as np
    from scipy import stats
    
    coords = []
    for inc in incidents.select_related('location'):
        if inc.location.coordinates:
            try:
                lat, lng = map(float, inc.location.coordinates.split(','))
                coords.append([lat, lng])
            except:
                pass
    
    if len(coords) < 3:
        return []
    
    coords = np.array(coords)
    
    # Create grid for density estimation
    lat_min, lat_max = coords[:, 0].min(), coords[:, 0].max()
    lng_min, lng_max = coords[:, 1].min(), coords[:, 1].max()
    
    # Add padding
    lat_range = lat_max - lat_min
    lng_range = lng_max - lng_min
    lat_min -= lat_range * 0.1
    lat_max += lat_range * 0.1
    lng_min -= lng_range * 0.1
    lng_max += lng_range * 0.1
    
    # Create grid
    grid_size = 20
    lat_grid = np.linspace(lat_min, lat_max, grid_size)
    lng_grid = np.linspace(lng_min, lng_max, grid_size)
    
    # Kernel Density Estimation
    try:
        kde = stats.gaussian_kde(coords.T)
        density_data = []
        
        for lat in lat_grid:
            for lng in lng_grid:
                density = kde([lat, lng])[0]
                if density > 0.001:  # Only include significant densities
                    density_data.append({
                        'lat': float(lat),
                        'lng': float(lng),
                        'density': float(density),
                        'level': 'high' if density > 0.01 else 'medium' if density > 0.005 else 'low'
                    })
        
        return density_data
    except:
        return []


def analyze_day_of_week_patterns(incidents):
    """
    Analyze incident patterns by day of week
    """
    from collections import defaultdict
    
    day_counts = defaultdict(int)
    day_names = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']
    
    for inc in incidents:
        if inc.date:
            day_of_week = inc.date.weekday()
            day_counts[day_of_week] += 1
    
    return [{
        'day': day_names[i],
        'count': day_counts[i],
        'percentage': (day_counts[i] / len(incidents) * 100) if len(incidents) > 0 else 0
    } for i in range(7)]


def analyze_peak_hours(incidents):
    """
    Analyze incident patterns by hour of day
    """
    from collections import defaultdict
    
    hour_counts = defaultdict(int)
    
    for inc in incidents:
        if inc.time:
            hour = inc.time.hour
            hour_counts[hour] += 1
    
    return [{
        'hour': i,
        'count': hour_counts[i],
        'label': f"{i:02d}:00"
    } for i in range(24)]


def predict_future_trends(incidents, days=30):
    """
    Predict future incident trends using linear regression
    """
    from sklearn.linear_model import LinearRegression
    import numpy as np
    from datetime import datetime, timedelta
    from collections import defaultdict
    
    if len(incidents) < 10:
        return []
    
    # Group by date
    date_counts = defaultdict(int)
    for inc in incidents:
        if inc.date:
            date_counts[inc.date] = date_counts.get(inc.date, 0) + 1
    
    if len(date_counts) < 3:
        return []
    
    # Convert to arrays
    dates = sorted(date_counts.keys())
    min_date = dates[0]
    
    X = np.array([(d - min_date).days for d in dates]).reshape(-1, 1)
    y = np.array([date_counts[d] for d in dates])
    
    # Train model
    model = LinearRegression()
    model.fit(X, y)
    
    # Predict future
    last_day = (dates[-1] - min_date).days
    future_days = np.array([last_day + i for i in range(1, days + 1)]).reshape(-1, 1)
    predictions = model.predict(future_days)
    
    # Generate prediction data
    result = []
    for i, pred in enumerate(predictions):
        future_date = dates[-1] + timedelta(days=i+1)
        result.append({
            'date': future_date.strftime('%Y-%m-%d'),
            'predicted_count': max(0, int(pred)),
            'confidence': 'high' if i < 7 else 'medium' if i < 14 else 'low'
        })
    
    return result


def calculate_location_risk_scores(incidents):
    """
    Calculate risk scores for each location based on multiple factors
    """
    from django.db.models import Count, Avg, Max
    from datetime import datetime, timedelta
    
    recent_cutoff = datetime.now() - timedelta(days=30)
    
    locations = Location.objects.annotate(
        total_incidents=Count('location_incidents'),
        recent_incidents=Count('location_incidents', filter=Q(location_incidents__created_at__gte=recent_cutoff)),
        avg_casualties=Avg('location_incidents__casualties'),
        high_priority_count=Count('location_incidents', filter=Q(location_incidents__priority__in=['high', 'urgent'])),
        critical_events=Count('location_incidents', filter=Q(location_incidents__event_type__severity='critical'))
    ).filter(total_incidents__gt=0)
    
    risk_data = []
    for loc in locations:
        # Calculate risk score (0-100)
        risk_score = 0
        risk_score += min(loc.total_incidents * 2, 30)  # Historical incidents (max 30)
        risk_score += min(loc.recent_incidents * 5, 25)  # Recent activity (max 25)
        risk_score += min((loc.avg_casualties or 0) * 3, 20)  # Casualties (max 20)
        risk_score += min(loc.high_priority_count * 3, 15)  # High priority (max 15)
        risk_score += min(loc.critical_events * 5, 10)  # Critical events (max 10)
        
        risk_level = 'critical' if risk_score > 75 else 'high' if risk_score > 50 else 'medium' if risk_score > 25 else 'low'
        
        risk_data.append({
            'location': loc.name,
            'risk_score': min(100, int(risk_score)),
            'risk_level': risk_level,
            'total_incidents': loc.total_incidents,
            'recent_incidents': loc.recent_incidents,
            'avg_casualties': round(loc.avg_casualties or 0, 1),
            'coordinates': loc.coordinates
        })
    
    return sorted(risk_data, key=lambda x: x['risk_score'], reverse=True)[:15]


def analyze_event_correlations(incidents):
    """
    Analyze correlations between different event types
    """
    from collections import defaultdict
    from django.db.models import Count
    
    # Get events that occur in same locations
    location_events = defaultdict(list)
    for inc in incidents.select_related('event_type', 'location'):
        location_events[inc.location.id].append(inc.event_type.name)
    
    # Count co-occurrences
    correlations = defaultdict(lambda: defaultdict(int))
    for events in location_events.values():
        for i, event1 in enumerate(events):
            for event2 in events[i+1:]:
                if event1 != event2:
                    key = tuple(sorted([event1, event2]))
                    correlations[key[0]][key[1]] += 1
    
    # Format results
    result = []
    for event1, event2_dict in correlations.items():
        for event2, count in event2_dict.items():
            if count >= 3:  # Only significant correlations
                result.append({
                    'event1': event1,
                    'event2': event2,
                    'co_occurrences': count,
                    'strength': 'strong' if count > 10 else 'moderate' if count > 5 else 'weak'
                })
    
    return sorted(result, key=lambda x: x['co_occurrences'], reverse=True)[:10]


def calculate_avg_response_time(incidents):
    """
    Calculate average response time
    """
    from datetime import datetime
    
    response_times = []
    for inc in incidents.filter(status__in=['investigating', 'confirmed', 'resolved', 'closed']):
        if inc.created_at and inc.updated_at:
            delta = (inc.updated_at - inc.created_at).total_seconds() / 3600  # Hours
            if delta > 0:
                response_times.append(delta)
    
    if response_times:
        return round(sum(response_times) / len(response_times), 1)
    return 0


def calculate_resolution_rate(incidents):
    """
    Calculate incident resolution rate
    """
    total = incidents.count()
    if total == 0:
        return 0
    resolved = incidents.filter(status__in=['resolved', 'closed']).count()
    return round((resolved / total) * 100, 1)


def perform_buffer_analysis(incidents, radius_km=10):
    """
    Perform buffer analysis around critical locations
    """
    from math import radians, cos, sin, asin, sqrt
    
    def haversine(lon1, lat1, lon2, lat2):
        """Calculate distance between two points in km"""
        lon1, lat1, lon2, lat2 = map(radians, [lon1, lat1, lon2, lat2])
        dlon = lon2 - lon1
        dlat = lat2 - lat1
        a = sin(dlat/2)**2 + cos(lat1) * cos(lat2) * sin(dlon/2)**2
        c = 2 * asin(sqrt(a))
        r = 6371  # Radius of earth in kilometers
        return c * r
    
    # Get high-activity locations
    high_activity_locations = Location.objects.annotate(
        incident_count=Count('location_incidents')
    ).filter(incident_count__gte=5).exclude(coordinates__isnull=True)
    
    buffer_results = []
    for loc in high_activity_locations:
        try:
            loc_lat, loc_lng = map(float, loc.coordinates.split(','))
            nearby_count = 0
            
            for inc in incidents.select_related('location'):
                if inc.location.coordinates and inc.location.id != loc.id:
                    inc_lat, inc_lng = map(float, inc.location.coordinates.split(','))
                    distance = haversine(loc_lng, loc_lat, inc_lng, inc_lat)
                    if distance <= radius_km:
                        nearby_count += 1
            
            buffer_results.append({
                'location': loc.name,
                'lat': loc_lat,
                'lng': loc_lng,
                'incidents_within_buffer': nearby_count,
                'radius_km': radius_km
            })
        except:
            pass
    
    return sorted(buffer_results, key=lambda x: x['incidents_within_buffer'], reverse=True)[:10]


def calculate_proximity_metrics(incidents):
    """
    Calculate proximity metrics between incidents
    """
    from math import radians, cos, sin, asin, sqrt
    
    def haversine(lon1, lat1, lon2, lat2):
        lon1, lat1, lon2, lat2 = map(radians, [lon1, lat1, lon2, lat2])
        dlon = lon2 - lon1
        dlat = lat2 - lat1
        a = sin(dlat/2)**2 + cos(lat1) * cos(lat2) * sin(dlon/2)**2
        c = 2 * asin(sqrt(a))
        return c * 6371
    
    coords_list = []
    for inc in incidents.select_related('location'):
        if inc.location.coordinates:
            try:
                lat, lng = map(float, inc.location.coordinates.split(','))
                coords_list.append((lat, lng, inc.id))
            except:
                pass
    
    if len(coords_list) < 2:
        return {'avg_distance': 0, 'min_distance': 0, 'max_distance': 0}
    
    distances = []
    for i in range(len(coords_list)):
        for j in range(i+1, len(coords_list)):
            lat1, lng1, _ = coords_list[i]
            lat2, lng2, _ = coords_list[j]
            dist = haversine(lng1, lat1, lng2, lat2)
            distances.append(dist)
    
    return {
        'avg_distance': round(sum(distances) / len(distances), 2),
        'min_distance': round(min(distances), 2),
        'max_distance': round(max(distances), 2),
        'total_pairs': len(distances)
    }


def analyze_movement_patterns():
    """
    Analyze movement patterns from tracked phones
    """
    from django.db.models import Avg, Max, Count
    
    phones = TrackedPhone.objects.annotate(
        avg_speed=Avg('speed'),
        max_speed=Max('speed'),
        location_count=Count('location_history')
    ).filter(location_count__gt=0)
    
    patterns = []
    for phone in phones:
        patterns.append({
            'alias': phone.alias or phone.phone_number,
            'avg_speed': round(phone.avg_speed or 0, 2),
            'max_speed': round(phone.max_speed or 0, 2),
            'movement_state': phone.movement_state,
            'location_updates': phone.location_count,
            'current_lat': phone.latitude,
            'current_lng': phone.longitude
        })
    
    return patterns[:20]


def calculate_incident_velocity(incidents):
    """
    Calculate rate of change in incidents
    """
    from datetime import datetime, timedelta
    from collections import defaultdict
    
    if len(incidents) < 2:
        return 0
    
    # Group by week
    week_counts = defaultdict(int)
    for inc in incidents:
        if inc.created_at:
            week = inc.created_at.isocalendar()[1]
            year = inc.created_at.year
            week_counts[f"{year}-W{week}"] += 1
    
    if len(week_counts) < 2:
        return 0
    
    # Calculate average change
    sorted_weeks = sorted(week_counts.items())
    changes = []
    for i in range(1, len(sorted_weeks)):
        change = sorted_weeks[i][1] - sorted_weeks[i-1][1]
        changes.append(change)
    
    velocity = sum(changes) / len(changes) if changes else 0
    return round(velocity, 2)


def calculate_escalation_probability(incidents):
    """
    Calculate probability of incident escalation
    """
    if len(incidents) == 0:
        return 0
    
    escalated = 0
    for inc in incidents:
        # Consider escalated if priority is high/urgent and casualties > 0
        if inc.priority in ['high', 'urgent'] and inc.casualties > 0:
            escalated += 1
    
    probability = (escalated / len(incidents)) * 100
    return round(probability, 1)


def optimize_resource_allocation(incidents):
    """
    Optimize resource allocation based on incident patterns
    """
    from django.db.models import Count
    
    # Analyze by FIT
    fit_analysis = FIT.objects.annotate(
        active_incidents=Count('fit_incidents', filter=Q(fit_incidents__status__in=['reported', 'investigating', 'confirmed'])),
        high_priority=Count('fit_incidents', filter=Q(fit_incidents__priority__in=['high', 'urgent'])),
        total_incidents=Count('fit_incidents')
    ).filter(total_incidents__gt=0)
    
    recommendations = []
    for fit in fit_analysis:
        workload_score = (fit.active_incidents * 2) + (fit.high_priority * 3)
        
        recommendations.append({
            'fit': fit.name,
            'workload_score': workload_score,
            'active_incidents': fit.active_incidents,
            'high_priority': fit.high_priority,
            'recommendation': 'Increase resources' if workload_score > 20 else 'Optimal' if workload_score > 10 else 'Reduce resources'
        })
    
    return sorted(recommendations, key=lambda x: x['workload_score'], reverse=True)


def detect_anomalies(incidents):
    """
    Detect anomalous incident patterns
    """
    from collections import defaultdict
    from datetime import datetime, timedelta
    import statistics
    
    # Analyze daily incident counts
    daily_counts = defaultdict(int)
    for inc in incidents:
        if inc.date:
            daily_counts[inc.date] += 1
    
    if len(daily_counts) < 7:
        return []
    
    counts = list(daily_counts.values())
    mean = statistics.mean(counts)
    stdev = statistics.stdev(counts) if len(counts) > 1 else 0
    
    # Detect anomalies (values > 2 standard deviations from mean)
    threshold = mean + (2 * stdev)
    
    anomalies = []
    for date, count in daily_counts.items():
        if count > threshold:
            anomalies.append({
                'date': date.strftime('%Y-%m-%d'),
                'count': count,
                'expected': int(mean),
                'deviation': round(((count - mean) / mean) * 100, 1)
            })
    
    return sorted(anomalies, key=lambda x: x['deviation'], reverse=True)[:10]


def compare_periods(current_period, previous_period):
    """
    Compare two time periods
    """
    current_count = current_period.count()
    previous_count = previous_period.count()
    
    if previous_count == 0:
        change_pct = 100 if current_count > 0 else 0
    else:
        change_pct = ((current_count - previous_count) / previous_count) * 100
    
    current_casualties = current_period.aggregate(Sum('casualties'))['casualties__sum'] or 0
    previous_casualties = previous_period.aggregate(Sum('casualties'))['casualties__sum'] or 0
    
    return {
        'current_count': current_count,
        'previous_count': previous_count,
        'change_pct': round(change_pct, 1),
        'trend': 'up' if change_pct > 0 else 'down' if change_pct < 0 else 'stable',
        'current_casualties': current_casualties,
        'previous_casualties': previous_casualties
    }


def analyze_fit_network(incidents):
    """
    Analyze FIT collaboration network
    """
    from collections import defaultdict
    
    fit_interactions = defaultdict(set)
    
    # Find FITs working in same locations
    for location in Location.objects.all():
        fits = set(incidents.filter(location=location).values_list('fit__name', flat=True))
        if len(fits) > 1:
            for fit in fits:
                fit_interactions[fit].update(fits - {fit})
    
    network = []
    for fit, connections in fit_interactions.items():
        network.append({
            'fit': fit,
            'connections': list(connections),
            'connection_count': len(connections)
        })
    
    return sorted(network, key=lambda x: x['connection_count'], reverse=True)


def analyze_location_connectivity(incidents):
    """
    Analyze connectivity between locations
    """
    from collections import defaultdict
    
    location_pairs = defaultdict(int)
    
    # Find locations with shared event types
    event_locations = defaultdict(list)
    for inc in incidents.select_related('event_type', 'location'):
        event_locations[inc.event_type.name].append(inc.location.name)
    
    for event_type, locations in event_locations.items():
        for i in range(len(locations)):
            for j in range(i+1, len(locations)):
                pair = tuple(sorted([locations[i], locations[j]]))
                location_pairs[pair] += 1
    
    connectivity = []
    for (loc1, loc2), count in location_pairs.items():
        if count >= 2:
            connectivity.append({
                'location1': loc1,
                'location2': loc2,
                'shared_events': count,
                'strength': 'strong' if count > 5 else 'moderate'
            })
    
    return sorted(connectivity, key=lambda x: x['shared_events'], reverse=True)[:15]


def count_complete_records(incidents):
    """
    Count incidents with complete data
    """
    complete = 0
    for inc in incidents:
        if (inc.event_type and inc.fit and inc.location and inc.date and 
            inc.description and inc.location.coordinates):
            complete += 1
    
    return complete


def calculate_data_freshness(incidents):
    """
    Calculate average age of data
    """
    from django.utils import timezone
    
    if len(incidents) == 0:
        return 0
    
    ages = []
    now = timezone.now()
    for inc in incidents:
        if inc.created_at:
            age = (now - inc.created_at).days
            ages.append(age)
    
    return round(sum(ages) / len(ages), 1) if ages else 0


# ===========================
# User Management Views
# ===========================

@login_required
def users_list(request):
    """Display all users"""
    from account.models import User
    
    # Check if user is staff/admin
    if not request.user.is_staff:
        messages.error(request, 'You do not have permission to access this page.')
        return redirect('dashboard:dashboard')
    
    # Search functionality
    query = request.GET.get('q', '')
    role_filter = request.GET.get('role', '')
    status_filter = request.GET.get('status', '')
    
    users = User.objects.all().order_by('-date_joined')
    
    if query:
        users = users.filter(
            Q(username__icontains=query) |
            Q(email__icontains=query) |
            Q(first_name__icontains=query) |
            Q(last_name__icontains=query)
        )
    
    if role_filter:
        users = users.filter(role=role_filter)
    
    if status_filter == 'active':
        users = users.filter(is_active=True)
    elif status_filter == 'inactive':
        users = users.filter(is_active=False)
    
    # Statistics
    total_users = User.objects.count()
    active_users = User.objects.filter(is_active=True).count()
    staff_users = User.objects.filter(is_staff=True).count()
    admin_users = User.objects.filter(role='admin').count()
    
    context = {
        'users': users,
        'query': query,
        'role_filter': role_filter,
        'status_filter': status_filter,
        'total_users': total_users,
        'active_users': active_users,
        'staff_users': staff_users,
        'admin_users': admin_users,
    }
    
    return render(request, 'dashboard/users_list.html', context)


@login_required
def user_add(request):
    """Add new user"""
    from account.models import User
    from account.forms import UserForm
    
    if not request.user.is_staff:
        messages.error(request, 'You do not have permission to access this page.')
        return redirect('dashboard:dashboard')
    
    if request.method == 'POST':
        form = UserForm(request.POST, request.FILES)
        if form.is_valid():
            user = form.save(commit=False)
            # Set password
            if form.cleaned_data.get('password1'):
                user.set_password(form.cleaned_data['password1'])
            user.save()
            messages.success(request, f'User {user.username} created successfully!')
            return redirect('dashboard:users_list')
        else:
            messages.error(request, 'Please correct the errors below.')
    else:
        form = UserForm()
    
    context = {
        'form': form,
        'action': 'Add',
    }
    
    return render(request, 'dashboard/user_form.html', context)


@login_required
def user_edit(request, user_id):
    """Edit existing user"""
    from account.models import User
    from account.forms import UserForm
    
    if not request.user.is_staff:
        messages.error(request, 'You do not have permission to access this page.')
        return redirect('dashboard:dashboard')
    
    user = User.objects.get(pk=user_id)
    
    if request.method == 'POST':
        form = UserForm(request.POST, request.FILES, instance=user)
        if form.is_valid():
            user = form.save(commit=False)
            # Update password if provided
            if form.cleaned_data.get('password1'):
                user.set_password(form.cleaned_data['password1'])
            user.save()
            messages.success(request, f'User {user.username} updated successfully!')
            return redirect('dashboard:users_list')
        else:
            messages.error(request, 'Please correct the errors below.')
    else:
        form = UserForm(instance=user)
    
    context = {
        'form': form,
        'action': 'Edit',
        'user_obj': user,
    }
    
    return render(request, 'dashboard/user_form.html', context)


@login_required
def user_delete(request, user_id):
    """Delete user"""
    from account.models import User
    
    if not request.user.is_staff:
        messages.error(request, 'You do not have permission to access this page.')
        return redirect('dashboard:dashboard')
    
    user = User.objects.get(pk=user_id)
    
    # Prevent deleting yourself
    if user.id == request.user.id:
        messages.error(request, 'You cannot delete your own account!')
        return redirect('dashboard:users_list')
    
    if request.method == 'POST':
        username = user.username
        user.delete()
        messages.success(request, f'User {username} deleted successfully!')
        return redirect('dashboard:users_list')
    
    context = {
        'user_obj': user,
    }
    
    return render(request, 'dashboard/user_confirm_delete.html', context)

# ===========================
# CCTV Photo Finder Views
# ===========================

@login_required
def photo_finder_view(request):
    """Main photo finder interface"""
    # Get recent searches
    recent_searches = PhotoFinderSearch.objects.filter(user=request.user).order_by('-created_at')[:10]
    
    # Get statistics
    total_searches = PhotoFinderSearch.objects.filter(user=request.user).count()
    total_matches = PhotoFinderMatch.objects.filter(search__user=request.user).count()
    active_cameras = CCTVCamera.objects.filter(status='online').count()
    total_cameras = CCTVCamera.objects.count()
    
    context = {
        'recent_searches': recent_searches,
        'total_searches': total_searches,
        'total_matches': total_matches,
        'active_cameras': active_cameras,
        'total_cameras': total_cameras,
    }
    
    return render(request, 'dashboard/photo_finder.html', context)


@login_required
@require_http_methods(["POST"])
def photo_finder_search(request):
    """Process photo finder search request"""
    try:
        if 'search_photo' not in request.FILES:
            messages.error(request, 'Please upload a photo to search')
            return redirect('dashboard:photo_finder')
        
        # Create search record
        search = PhotoFinderSearch.objects.create(
            user=request.user,
            search_photo=request.FILES['search_photo'],
            person_name=request.POST.get('person_name', ''),
            description=request.POST.get('description', ''),
            search_date_from=request.POST.get('date_from') or None,
            search_date_to=request.POST.get('date_to') or None,
            search_location_id=request.POST.get('location') or None,
            confidence_threshold=float(request.POST.get('confidence_threshold', 0.75)),
            status='processing'
        )
        
        # Process search (simulate facial recognition)
        matches = perform_facial_recognition_search(search)
        
        search.total_matches = len(matches)
        search.status = 'completed'
        search.completed_at = timezone.now()
        search.save()
        
        messages.success(request, f'Search completed! Found {len(matches)} potential matches.')
        return redirect('dashboard:photo_finder_results', search_id=search.id)
        
    except Exception as e:
        messages.error(request, f'Error processing search: {str(e)}')
        return redirect('dashboard:photo_finder')


@login_required
def photo_finder_results(request, search_id):
    """Display search results"""
    search = get_object_or_404(PhotoFinderSearch, id=search_id, user=request.user)
    matches = PhotoFinderMatch.objects.filter(search=search).order_by('-confidence_score', '-timestamp')
    
    # Pagination
    from django.core.paginator import Paginator
    paginator = Paginator(matches, 20)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    # Group matches by location for map
    location_groups = {}
    for match in matches:
        loc_key = f"{match.latitude},{match.longitude}"
        if loc_key not in location_groups:
            location_groups[loc_key] = {
                'lat': match.latitude,
                'lng': match.longitude,
                'location': match.location_name,
                'count': 0,
                'matches': []
            }
        location_groups[loc_key]['count'] += 1
        location_groups[loc_key]['matches'].append({
            'id': match.id,
            'timestamp': match.timestamp.isoformat(),
            'confidence': match.confidence_score,
            'photo_url': match.matched_photo.url if match.matched_photo else None
        })
    
    context = {
        'search': search,
        'page_obj': page_obj,
        'location_groups': json.dumps(list(location_groups.values())),
        'total_matches': matches.count(),
    }
    
    return render(request, 'dashboard/photo_finder_results.html', context)


def perform_facial_recognition_search(search):
    """
    Simulate facial recognition search across CCTV network
    In production, this would use actual facial recognition AI
    """
    import random
    from datetime import timedelta
    
    matches = []
    
    # Get online cameras
    cameras = CCTVCamera.objects.filter(status='online')
    
    # Simulate finding matches (in production, use actual facial recognition)
    num_matches = random.randint(5, 20)
    
    for i in range(num_matches):
        camera = random.choice(cameras)
        
        # Generate random timestamp within search range
        if search.search_date_from and search.search_date_to:
            time_diff = search.search_date_to - search.search_date_from
            random_seconds = random.randint(0, int(time_diff.total_seconds()))
            timestamp = search.search_date_from + timedelta(seconds=random_seconds)
        else:
            # Last 7 days
            timestamp = timezone.now() - timedelta(days=random.randint(0, 7), 
                                                    hours=random.randint(0, 23),
                                                    minutes=random.randint(0, 59))
        
        # Random confidence score
        confidence = random.uniform(search.confidence_threshold, 0.98)
        
        # Create match (without actual photo - would be extracted from CCTV footage)
        match = PhotoFinderMatch.objects.create(
            search=search,
            camera=camera,
            matched_photo=search.search_photo,  # Reuse search photo for demo
            timestamp=timestamp,
            confidence_score=confidence,
            latitude=camera.latitude,
            longitude=camera.longitude,
            location_name=camera.location.name,
            metadata={
                'camera_id': camera.camera_id,
                'resolution': camera.resolution,
                'detection_method': 'facial_recognition_ai'
            }
        )
        matches.append(match)
    
    return matches

#cladenstine photo
@login_required
@require_POST
@ensure_csrf_cookie
def field_capture_save(request):
    try:
        data = json.loads(request.body)
        image_data = data.get('image')
        if not image_data:
            return JsonResponse({'error': 'No image data'}, status=400)

        # Split base64 header
        format, imgstr = image_data.split(';base64,')
        ext = format.split('/')[-1]
        file_name = f"capture_{int(time.time())}.{ext}"
        image_file = ContentFile(base64.b64decode(imgstr), name=file_name)

        capture = FieldCapture.objects.create(
            photo=image_file,
            latitude=data.get('latitude'),
            longitude=data.get('longitude'),
            description=data.get('description', ''),
            classification=data.get('classification', 'UNCLASSIFIED'),
            location_name=data.get('location_name', ''),
            threat_level=data.get('threat_level', 'LOW'),
            captured_by=request.user
        )
        return JsonResponse({'ok': True, 'id': capture.id})
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=500)
from django.shortcuts import render, get_object_or_404, redirect
from django.db.models import Q, Count
from django.contrib import messages
from .models import Boundary, Beacon, Document, Treaty, MapLayer
import json


def dashboard(request):
    boundaries = Boundary.objects.annotate(
        num_beacons=Count('beacons'),
        num_treaties=Count('treaties'),
        num_documents=Count('documents'),
    )
    stats = {
        'boundaries': Boundary.objects.count(),
        'beacons': Beacon.objects.count(),
        'documents': Document.objects.count(),
        'treaties': Treaty.objects.count(),
        'active_boundaries': Boundary.objects.filter(status='active').count(),
        'disputed_boundaries': Boundary.objects.filter(status='disputed').count(),
    }
    recent_docs = Document.objects.order_by('-uploaded_at')[:5]
    recent_treaties = Treaty.objects.order_by('-created_at')[:5]
    return render(request, 'core/dashboard.html', {
        'stats': stats,
        'boundaries': boundaries[:6],
        'recent_docs': recent_docs,
        'recent_treaties': recent_treaties,
    })


# ---- Boundaries ----
def boundary_list(request):
    q = request.GET.get('q', '')
    status = request.GET.get('status', '')
    qs = Boundary.objects.annotate(num_beacons=Count('beacons'), num_treaties=Count('treaties'))
    if q:
        qs = qs.filter(Q(name__icontains=q) | Q(country_a__icontains=q) | Q(country_b__icontains=q))
    if status:
        qs = qs.filter(status=status)
    return render(request, 'core/boundary_list.html', {'boundaries': qs, 'q': q, 'status': status})


def boundary_detail(request, pk):
    boundary = get_object_or_404(Boundary, pk=pk)
    beacons = boundary.beacons.all()
    documents = boundary.documents.all()
    treaties = boundary.treaties.all()
    layers = boundary.map_layers.filter(is_published=True)
    beacon_geojson = json.dumps({
        "type": "FeatureCollection",
        "features": [
            {
                "type": "Feature",
                "geometry": {"type": "Point", "coordinates": [b.longitude, b.latitude]},
                "properties": {"code": b.beacon_code, "condition": b.condition}
            }
            for b in beacons if b.latitude and b.longitude
        ]
    })
    return render(request, 'core/boundary_detail.html', {
        'boundary': boundary, 'beacons': beacons, 'documents': documents,
        'treaties': treaties, 'layers': layers, 'beacon_geojson': beacon_geojson,
    })


def boundary_create(request):
    if request.method == 'POST':
        b = Boundary(
            name=request.POST.get('name'),
            country_a=request.POST.get('country_a'),
            country_b=request.POST.get('country_b'),
            total_length_km=request.POST.get('total_length_km') or None,
            status=request.POST.get('status', 'active'),
            legal_basis=request.POST.get('legal_basis', ''),
        )
        b.save()
        messages.success(request, f'Boundary "{b.name}" created successfully.')
        return redirect('boundary_detail', pk=b.pk)
    return render(request, 'core/boundary_form.html', {'action': 'Create'})


# ---- Beacons ----
def beacon_list(request):
    q = request.GET.get('q', '')
    condition = request.GET.get('condition', '')
    boundary_id = request.GET.get('boundary', '')
    qs = Beacon.objects.select_related('boundary')
    if q:
        qs = qs.filter(Q(beacon_code__icontains=q) | Q(boundary__name__icontains=q))
    if condition:
        qs = qs.filter(condition=condition)
    if boundary_id:
        qs = qs.filter(boundary_id=boundary_id)
    boundaries = Boundary.objects.all()
    return render(request, 'core/beacon_list.html', {
        'beacons': qs, 'q': q, 'condition': condition,
        'boundaries': boundaries, 'boundary_id': boundary_id,
    })


def beacon_create(request):
    if request.method == 'POST':
        b = Beacon(
            boundary=get_object_or_404(Boundary, pk=request.POST.get('boundary')),
            beacon_code=request.POST.get('beacon_code'),
            latitude=request.POST.get('latitude'),
            longitude=request.POST.get('longitude'),
            elevation_m=request.POST.get('elevation_m') or None,
            material=request.POST.get('material', 'concrete'),
            condition=request.POST.get('condition', 'good'),
            year_placed=request.POST.get('year_placed') or None,
            responsible_authority=request.POST.get('responsible_authority', ''),
            remarks=request.POST.get('remarks', ''),
        )
        b.save()
        messages.success(request, f'Beacon "{b.beacon_code}" created.')
        return redirect('beacon_list')
    boundaries = Boundary.objects.all()
    return render(request, 'core/beacon_form.html', {'boundaries': boundaries, 'action': 'Create'})


# ---- Documents ----
def document_list(request):
    q = request.GET.get('q', '')
    doc_type = request.GET.get('doc_type', '')
    qs = Document.objects.select_related('boundary')
    if q:
        qs = qs.filter(Q(title__icontains=q) | Q(description__icontains=q))
    if doc_type:
        qs = qs.filter(doc_type=doc_type)
    return render(request, 'core/document_list.html', {'documents': qs, 'q': q, 'doc_type': doc_type})


def document_create(request):
    if request.method == 'POST':
        d = Document(
            title=request.POST.get('title'),
            doc_type=request.POST.get('doc_type', 'other'),
            description=request.POST.get('description', ''),
            country_pair=request.POST.get('country_pair', ''),
            year=request.POST.get('year') or None,
            version=request.POST.get('version', '1.0'),
            uploaded_by=request.POST.get('uploaded_by', ''),
        )
        bnd_id = request.POST.get('boundary')
        if bnd_id:
            d.boundary = get_object_or_404(Boundary, pk=bnd_id)
        d.save()
        messages.success(request, f'Document "{d.title}" saved.')
        return redirect('document_list')
    boundaries = Boundary.objects.all()
    return render(request, 'core/document_form.html', {'boundaries': boundaries, 'action': 'Create'})


# ---- Treaties ----
def treaty_list(request):
    q = request.GET.get('q', '')
    status = request.GET.get('status', '')
    qs = Treaty.objects.select_related('boundary')
    if q:
        qs = qs.filter(Q(title__icontains=q) | Q(signatory_countries__icontains=q))
    if status:
        qs = qs.filter(ratification_status=status)
    return render(request, 'core/treaty_list.html', {'treaties': qs, 'q': q, 'status': status})


def treaty_create(request):
    if request.method == 'POST':
        t = Treaty(
            title=request.POST.get('title'),
            treaty_type=request.POST.get('treaty_type', ''),
            signatory_countries=request.POST.get('signatory_countries', ''),
            signed_date=request.POST.get('signed_date') or None,
            entry_into_force=request.POST.get('entry_into_force') or None,
            depositary=request.POST.get('depositary', ''),
            ratification_status=request.POST.get('ratification_status', 'signed'),
            description=request.POST.get('description', ''),
        )
        bnd_id = request.POST.get('boundary')
        if bnd_id:
            t.boundary = get_object_or_404(Boundary, pk=bnd_id)
        t.save()
        messages.success(request, f'Treaty "{t.title}" saved.')
        return redirect('treaty_list')
    boundaries = Boundary.objects.all()
    return render(request, 'core/treaty_form.html', {'boundaries': boundaries, 'action': 'Create'})


# ---- Map ----
def map_view(request):
    boundaries = Boundary.objects.all()
    beacons = list(Beacon.objects.select_related('boundary').values(
        'beacon_code', 'latitude', 'longitude', 'condition', 'boundary__name'))
    return render(request, 'core/map_view.html', {
        'boundaries': boundaries,
        'beacons_json': json.dumps(beacons),
    })

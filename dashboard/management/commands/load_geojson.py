import json
from django.core.management.base import BaseCommand
from dashboard.models import Incident, EventType, FIT, Location, Country
from datetime import datetime


class Command(BaseCommand):
    help = 'Load incidents from GeoJSON data'

    def add_arguments(self, parser):
        parser.add_argument('geojson_file', type=str, help='Path to GeoJSON file')

    def handle(self, *args, **options):
        geojson_file = options.get('geojson_file')
        
        if geojson_file:
            with open(geojson_file, 'r') as f:
                data = json.load(f)
        else:
            # Default data if no file provided
            data = {
                "type": "FeatureCollection",
                "features": [
                    {
                        "type": "Feature",
                        "geometry": {"type": "Point", "coordinates": [39.6663, -4.0564]},
                        "properties": {
                            "event_type": "Ambush",
                            "fit": "Bura",
                            "description": "sfzdxch vnl",
                            "date": "2026-02-08",
                            "location": "Mombasa CBD"
                        }
                    },
                    {
                        "type": "Feature",
                        "geometry": {"type": "Point", "coordinates": [40.873947, 0.34523]},
                        "properties": {
                            "event_type": "Ambush",
                            "fit": "Liboi",
                            "description": "mndwbjkdglkbjdgh vkdskjv",
                            "date": "2026-02-07",
                            "location": "Liboi"
                        }
                    },
                    {
                        "type": "Feature",
                        "geometry": {"type": "Point", "coordinates": [39.122314, -0.60664]},
                        "properties": {
                            "event_type": "Technician",
                            "fit": "Bura",
                            "description": "ygcbdn xm,  dSACYVCB NK",
                            "date": "2026-02-07",
                            "location": "Bura"
                        }
                    }
                ]
            }

        # Get or create Kenya country
        country, _ = Country.objects.get_or_create(
            name='Kenya',
            defaults={'code': 'KE'}
        )

        created_count = 0
        skipped_count = 0

        for feature in data['features']:
            try:
                props = feature['properties']
                coords = feature['geometry']['coordinates']
                
                # GeoJSON format is [longitude, latitude]
                longitude = coords[0]
                latitude = coords[1]
                coordinates_str = f"{latitude},{longitude}"

                # Get or create EventType
                event_type, _ = EventType.objects.get_or_create(
                    name=props['event_type'],
                    defaults={
                        'description': f'{props["event_type"]} incident',
                        'severity': 'high' if props['event_type'] == 'Ambush' else 'medium'
                    }
                )

                # Get or create FIT
                fit, _ = FIT.objects.get_or_create(
                    name=props['fit'],
                    defaults={'description': f'FIT {props["fit"]}'}
                )

                # Get or create Location
                location, _ = Location.objects.get_or_create(
                    name=props['location'],
                    defaults={
                        'country': country,
                        'coordinates': coordinates_str
                    }
                )

                # Update coordinates if location already exists but coordinates were empty
                if not location.coordinates:
                    location.coordinates = coordinates_str
                    location.save()

                # Parse date
                incident_date = datetime.strptime(props['date'], '%Y-%m-%d').date()

                # Create Incident
                incident, created = Incident.objects.get_or_create(
                    event_type=event_type,
                    fit=fit,
                    location=location,
                    date=incident_date,
                    description=props['description'],
                    defaults={
                        'status': 'reported',
                        'priority': 'high' if props['event_type'] == 'Ambush' else 'medium'
                    }
                )

                if created:
                    created_count += 1
                    self.stdout.write(
                        self.style.SUCCESS(
                            f'Created incident: {event_type.name} at {location.name} on {incident_date}'
                        )
                    )
                else:
                    skipped_count += 1
                    self.stdout.write(
                        self.style.WARNING(
                            f'Skipped duplicate: {event_type.name} at {location.name} on {incident_date}'
                        )
                    )

            except Exception as e:
                self.stdout.write(
                    self.style.ERROR(f'Error processing feature: {str(e)}')
                )

        self.stdout.write(
            self.style.SUCCESS(
                f'\nSummary: {created_count} incidents created, {skipped_count} duplicates skipped'
            )
        )

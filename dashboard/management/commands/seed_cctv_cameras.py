from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model
from dashboard.models import CCTVCamera, Location, Country
from decimal import Decimal
import random

User = get_user_model()

class Command(BaseCommand):
    help = 'Seeds the database with sample CCTV camera data for Kenya'

    def handle(self, *args, **options):
        self.stdout.write(self.style.WARNING('Seeding CCTV camera data...'))

        # Get or create Kenya
        kenya, _ = Country.objects.get_or_create(
            name='Kenya',
            defaults={'code': 'KE'}
        )

        # Get a user for created_by field
        user = User.objects.filter(is_staff=True).first()
        if not user:
            user = User.objects.first()

        # Major cities with coordinates
        cities = [
            {'name': 'Nairobi CBD', 'lat': -1.2864, 'lng': 36.8172},
            {'name': 'Westlands, Nairobi', 'lat': -1.2635, 'lng': 36.8081},
            {'name': 'Kilimani, Nairobi', 'lat': -1.2975, 'lng': 36.7828},
            {'name': 'Parklands, Nairobi', 'lat': -1.2621, 'lng': 36.8253},
            {'name': 'Industrial Area, Nairobi', 'lat': -1.3168, 'lng': 36.8518},
            {'name': 'Mombasa CBD', 'lat': -4.0564, 'lng': 39.6663},
            {'name': 'Nyali, Mombasa', 'lat': -4.0374, 'lng': 39.7164},
            {'name': 'Kisumu CBD', 'lat': -0.0917, 'lng': 34.7680},
            {'name': 'Nakuru Town', 'lat': -0.3031, 'lng': 36.0800},
            {'name': 'Eldoret Town', 'lat': 0.5143, 'lng': 35.2698},
            {'name': 'Thika Town', 'lat': -1.0332, 'lng': 37.0690},
            {'name': 'Ruiru Town', 'lat': -1.1457, 'lng': 36.9609},
            {'name': 'Kikuyu Town', 'lat': -1.2464, 'lng': 36.6655},
            {'name': 'Ngong Town', 'lat': -1.3524, 'lng': 36.6507},
            {'name': 'Machakos Town', 'lat': -1.5177, 'lng': 37.2634},
        ]

        # Location types
        location_types = [
            'Main Street', 'Bus Station', 'Market Area', 'Highway Junction',
            'Shopping Mall', 'Government Building', 'Police Station', 'Hospital',
            'University Campus', 'Airport', 'Railway Station', 'Border Crossing'
        ]

        resolutions = ['1080p', '4K', '720p', '1440p']
        statuses = ['online', 'online', 'online', 'offline', 'maintenance']  # More online cameras

        camera_count = 0

        for city in cities:
            # Create location for the city
            location, _ = Location.objects.get_or_create(
                name=city['name'],
                country=kenya,
                defaults={
                    'coordinates': f"{city['lat']},{city['lng']}",
                    'created_by': user
                }
            )

            # Create 5-8 cameras per city
            num_cameras = random.randint(5, 8)
            for i in range(num_cameras):
                location_type = random.choice(location_types)
                camera_name = f"{city['name']} - {location_type}"
                
                # Generate camera ID
                camera_id = f"CAM-{city['name'][:3].upper()}-{str(camera_count + 1).zfill(4)}"
                
                # Small random offset for camera coordinates
                lat_offset = random.uniform(-0.01, 0.01)
                lng_offset = random.uniform(-0.01, 0.01)
                
                CCTVCamera.objects.create(
                    camera_id=camera_id,
                    name=camera_name,
                    location=location,
                    latitude=Decimal(str(city['lat'] + lat_offset)),
                    longitude=Decimal(str(city['lng'] + lng_offset)),
                    status=random.choice(statuses),
                    resolution=random.choice(resolutions),
                    field_of_view=random.randint(60, 120),
                    recording_enabled=random.choice([True, True, True, False]),  # Most enabled
                    stream_url=f"rtsp://camera.server.ke:554/stream/{camera_id}",
                    installation_date='2020-01-01'
                )
                
                camera_count += 1
                
                if camera_count % 10 == 0:
                    self.stdout.write(self.style.SUCCESS(f'Created {camera_count} cameras...'))

        self.stdout.write(self.style.SUCCESS(f'Successfully created {camera_count} CCTV cameras across {len(cities)} locations!'))

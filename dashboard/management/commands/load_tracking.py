import json
from django.core.management.base import BaseCommand
from dashboard.models import TrackedPhone, PhoneLocationHistory
from django.utils import timezone


class Command(BaseCommand):
    help = 'Load tracked phone data from JSON'

    def add_arguments(self, parser):
        parser.add_argument('json_file', type=str, nargs='?', help='Path to JSON file')

    def handle(self, *args, **options):
        json_file = options.get('json_file')
        
        if json_file:
            with open(json_file, 'r') as f:
                data = json.load(f)
        else:
            # Default data if no file provided
            data = [
                {
                    "alias": "Omar",
                    "avg_speed": 18.84,
                    "max_speed": 18.84,
                    "movement_state": "driving",
                    "location_updates": 738,
                    "current_lat": 4.463502962950447,
                    "current_lng": 41.34550987198904
                },
                {
                    "alias": "Langat",
                    "avg_speed": 1.7,
                    "max_speed": 1.7,
                    "movement_state": "walking",
                    "location_updates": 392,
                    "current_lat": 4.053664316494549,
                    "current_lng": 40.35624260110992
                }
            ]

        created_count = 0
        updated_count = 0

        for item in data:
            try:
                alias = item.get('alias', 'Unknown')
                phone_number = f"+254{alias.lower()}"  # Generate phone number based on alias
                
                # Check if tracked phone exists
                tracked_phone, created = TrackedPhone.objects.get_or_create(
                    alias=alias,
                    defaults={
                        'phone_number': phone_number,
                        'gmail': f'{alias.lower()}@gmail.com',
                        'device_manufacturer': 'Unknown',
                        'device_model': 'Unknown',
                        'android_version': '12',
                        'carrier': 'Safaricom',
                        'latitude': item['current_lat'],
                        'longitude': item['current_lng'],
                        'accuracy': 10.0,
                        'speed': item['avg_speed'],
                        'heading': 0.0,
                        'movement_state': item['movement_state'],
                        'is_online': True,
                    }
                )

                if created:
                    created_count += 1
                    self.stdout.write(
                        self.style.SUCCESS(
                            f'Created tracked phone: {alias} at ({item["current_lat"]}, {item["current_lng"]})'
                        )
                    )
                else:
                    # Update existing record
                    tracked_phone.latitude = item['current_lat']
                    tracked_phone.longitude = item['current_lng']
                    tracked_phone.speed = item['avg_speed']
                    tracked_phone.movement_state = item['movement_state']
                    tracked_phone.last_seen = timezone.now()
                    tracked_phone.save()
                    updated_count += 1
                    
                    self.stdout.write(
                        self.style.WARNING(
                            f'Updated tracked phone: {alias} at ({item["current_lat"]}, {item["current_lng"]})'
                        )
                    )

                # Add location history entry
                PhoneLocationHistory.objects.create(
                    phone=tracked_phone,
                    latitude=item['current_lat'],
                    longitude=item['current_lng'],
                    accuracy=10.0,
                    speed=item['avg_speed']
                )

                self.stdout.write(
                    self.style.SUCCESS(
                        f'  - Movement: {item["movement_state"]} | Avg Speed: {item["avg_speed"]} km/h | Updates: {item["location_updates"]}'
                    )
                )

            except Exception as e:
                self.stdout.write(
                    self.style.ERROR(f'Error processing {item.get("alias", "unknown")}: {str(e)}')
                )

        self.stdout.write(
            self.style.SUCCESS(
                f'\nSummary: {created_count} phones created, {updated_count} phones updated'
            )
        )

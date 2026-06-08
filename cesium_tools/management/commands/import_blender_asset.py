from django.core.management.base import BaseCommand
from cesium_tools.asset_pipeline import import_blender_asset

class Command(BaseCommand):
    help = 'Import a Blender exported GLB file as an asset'

    def add_arguments(self, parser):
        parser.add_argument('glb_file')
        parser.add_argument('--name', required=True)
        parser.add_argument('--lon', type=float, required=True)
        parser.add_argument('--lat', type=float, required=True)
        parser.add_argument('--altitude', type=float, default=0)

    def handle(self, *args, **options):
        asset = import_blender_asset(
            options['glb_file'], options['name'],
            options['lon'], options['lat'], options['altitude']
        )
        self.stdout.write(self.style.SUCCESS(f'Imported asset ID {asset.id}'))
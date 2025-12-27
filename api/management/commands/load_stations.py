"""
Management command to load fuel station data from CSV and geocode locations.
"""
import csv
from decimal import Decimal
from django.core.management.base import BaseCommand
from django.conf import settings

from api.models import FuelStation
from api.us_coordinates import get_coordinates


class Command(BaseCommand):
    help = 'Load fuel station data from CSV file and geocode locations'
    
    def add_arguments(self, parser):
        parser.add_argument(
            '--geocode',
            action='store_true',
            help='Geocode station locations using pre-computed data (fast)',
        )
        parser.add_argument(
            '--limit',
            type=int,
            default=None,
            help='Limit number of stations to load (for testing)',
        )
        parser.add_argument(
            '--batch-size',
            type=int,
            default=500,
            help='Batch size for database inserts',
        )
    
    def handle(self, *args, **options):
        csv_path = settings.BASE_DIR / 'data' / 'fuel_stations.csv'
        
        if not csv_path.exists():
            self.stderr.write(self.style.ERROR(f'CSV file not found: {csv_path}'))
            return
        
        self.stdout.write(f'Loading fuel stations from {csv_path}...')
        
        # Clear existing data
        FuelStation.objects.all().delete()
        self.stdout.write('Cleared existing fuel station data.')
        
        stations_to_create = []
        geocode_enabled = options['geocode']
        limit = options['limit']
        batch_size = options['batch_size']
        
        with open(csv_path, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            
            for i, row in enumerate(reader):
                if limit and i >= limit:
                    break
                
                try:
                    station = self._create_station_from_row(row, geocode_enabled)
                    if station:
                        stations_to_create.append(station)
                    
                    # Batch insert
                    if len(stations_to_create) >= batch_size:
                        FuelStation.objects.bulk_create(stations_to_create)
                        self.stdout.write(f'  Loaded {i + 1} stations...')
                        stations_to_create = []
                        
                except Exception as e:
                    self.stderr.write(f'Error processing row {i}: {e}')
                    continue
        
        # Insert remaining stations
        if stations_to_create:
            FuelStation.objects.bulk_create(stations_to_create)
        
        total_count = FuelStation.objects.count()
        geocoded_count = FuelStation.objects.exclude(latitude__isnull=True).count()
        
        self.stdout.write(self.style.SUCCESS(
            f'Successfully loaded {total_count} fuel stations '
            f'({geocoded_count} geocoded)'
        ))
    
    def _create_station_from_row(self, row, geocode_enabled):
        """Create a FuelStation instance from a CSV row."""
        try:
            # Parse retail price
            price_str = row.get('Retail Price', '0')
            retail_price = Decimal(price_str) if price_str else Decimal('0')
            
            # Get location for geocoding
            city = row.get('City', '').strip()
            state = row.get('State', '').strip()
            address = row.get('Address', '').strip()
            
            latitude = None
            longitude = None
            
            if geocode_enabled and city and state:
                coords = get_coordinates(city, state)
                if coords:
                    latitude, longitude = coords
            
            return FuelStation(
                opis_id=int(row.get('OPIS Truckstop ID', 0)),
                name=row.get('Truckstop Name', '')[:255],
                address=address[:500] if address else '',
                city=city[:100] if city else '',
                state=state[:2] if state else '',
                rack_id=int(row.get('Rack ID', 0)) if row.get('Rack ID') else None,
                retail_price=retail_price,
                latitude=latitude,
                longitude=longitude,
            )
        except Exception as e:
            self.stderr.write(f'Error creating station: {e}')
            return None

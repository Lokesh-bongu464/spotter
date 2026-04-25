import csv
import os
import time
from concurrent.futures import ThreadPoolExecutor, as_completed

from django.core.management.base import BaseCommand
from django.conf import settings
from geopy.geocoders import Photon

from api.models import FuelStation
from api.utils.constants import CANADIAN_PROVINCES


class Command(BaseCommand):
    help = 'Import fuel stations from CSV and geocode them via Nominatim'

    def add_arguments(self, parser):
        parser.add_argument(
            '--csv',
            type=str,
            default=os.path.join(settings.BASE_DIR, 'data', 'fuel-prices-for-be-assessment.csv'),
            help='Path to CSV file',
        )
        parser.add_argument(
            '--skip-geocoding',
            action='store_true',
            help='Import without geocoding (coordinates will be NULL)',
        )

    def handle(self, *args, **options):
        csv_path = options['csv']
        skip_geocoding = options['skip_geocoding']

        self.stdout.write(f"Reading CSV from: {csv_path}")

        # Read and process CSV
        stations_by_id = {}
        with open(csv_path, 'r', encoding='utf-8-sig') as f:
            reader = csv.DictReader(f)
            for row in reader:
                state = row['State'].strip().upper()
                if state in CANADIAN_PROVINCES:
                    continue

                opis_id = int(row['OPIS Truckstop ID'])
                price = float(row['Retail Price'])

                # Keep lowest price per station
                if opis_id not in stations_by_id or price < stations_by_id[opis_id]['price']:
                    stations_by_id[opis_id] = {
                        'opis_id': opis_id,
                        'name': row['Truckstop Name'].strip(),
                        'address': row['Address'].strip(),
                        'city': row['City'].strip(),
                        'state': state,
                        'rack_id': int(row['Rack ID']),
                        'price': price,
                    }

        self.stdout.write(f"Found {len(stations_by_id)} unique US stations after filtering")

        # Geocode unique city/state pairs
        geocode_cache = {}
        if not skip_geocoding:
            city_state_pairs = set()
            for s in stations_by_id.values():
                city_state_pairs.add((s['city'], s['state']))

            self.stdout.write(f"Geocoding {len(city_state_pairs)} unique city/state pairs (10 parallel workers)...")

            def geocode_one(city_state):
                city, state = city_state
                query = f"{city}, {state}, United States"
                geolocator = Photon(user_agent="spotter-fuel-app", timeout=10)
                for attempt in range(3):
                    try:
                        location = geolocator.geocode(query)
                        if location:
                            return (city, state, location.latitude, location.longitude)
                        return (city, state, None, None)
                    except Exception:
                        if attempt < 2:
                            time.sleep(2)
                return (city, state, None, None)

            pairs_list = sorted(city_state_pairs)
            failures = 0
            done = 0
            with ThreadPoolExecutor(max_workers=10) as executor:
                futures = {executor.submit(geocode_one, p): p for p in pairs_list}
                for future in as_completed(futures):
                    city, state, lat, lng = future.result()
                    if lat is not None:
                        geocode_cache[(city, state)] = (lat, lng)
                    else:
                        failures += 1
                    done += 1
                    if done % 100 == 0:
                        self.stdout.write(f"  Geocoded {done}/{len(pairs_list)} ({failures} failures)")

            self.stdout.write(
                f"Geocoding complete: {len(geocode_cache)} success, {failures} failures"
            )

        # Clear existing and bulk create
        FuelStation.objects.all().delete()

        batch = []
        for s in stations_by_id.values():
            coords = geocode_cache.get((s['city'], s['state']))
            batch.append(FuelStation(
                opis_id=s['opis_id'],
                name=s['name'],
                address=s['address'],
                city=s['city'],
                state=s['state'],
                rack_id=s['rack_id'],
                retail_price=s['price'],
                latitude=coords[0] if coords else None,
                longitude=coords[1] if coords else None,
            ))

        FuelStation.objects.bulk_create(batch, batch_size=500)
        self.stdout.write(self.style.SUCCESS(
            f"Imported {len(batch)} stations into database"
        ))

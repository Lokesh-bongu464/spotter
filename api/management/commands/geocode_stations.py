from django.core.management.base import BaseCommand
from geopy.geocoders import Nominatim
from geopy.extra.rate_limiter import RateLimiter

from api.models import FuelStation


class Command(BaseCommand):
    help = 'Re-geocode stations that have NULL coordinates'

    def handle(self, *args, **options):
        null_stations = FuelStation.objects.filter(latitude__isnull=True)
        if not null_stations.exists():
            self.stdout.write("All stations already have coordinates.")
            return

        city_state_pairs = set(null_stations.values_list('city', 'state'))
        self.stdout.write(f"Geocoding {len(city_state_pairs)} city/state pairs...")

        geolocator = Nominatim(user_agent="spotter-fuel-app")
        geocode_fn = RateLimiter(geolocator.geocode, min_delay_seconds=1.1)

        updated = 0
        for city, state in sorted(city_state_pairs):
            query = f"{city}, {state}, United States"
            try:
                location = geocode_fn(query)
                if location:
                    count = FuelStation.objects.filter(
                        city=city, state=state, latitude__isnull=True
                    ).update(latitude=location.latitude, longitude=location.longitude)
                    updated += count
            except Exception:
                pass

        self.stdout.write(self.style.SUCCESS(f"Updated {updated} stations with coordinates"))

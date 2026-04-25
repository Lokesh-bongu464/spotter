from api.models import FuelStation
from api.utils.geo import (
    bounding_box,
    haversine,
    distance_along_route,
    sample_route_points,
)
from api.utils.constants import DEFAULT_CORRIDOR_MILES, MAX_CORRIDOR_MILES


class StationFinder:
    def find_stations_along_route(self, route_geometry, corridor_miles=DEFAULT_CORRIDOR_MILES):
        """Find fuel stations near the route corridor.
        route_geometry: list of [lng, lat] from ORS.
        Returns list of dicts sorted by distance_along_route."""
        if not route_geometry:
            return []

        stations = self._find_with_corridor(route_geometry, corridor_miles)

        # Widen corridor if no stations found
        if not stations and corridor_miles < MAX_CORRIDOR_MILES:
            for wider in [25, MAX_CORRIDOR_MILES]:
                stations = self._find_with_corridor(route_geometry, wider)
                if stations:
                    break

        return stations

    def _find_with_corridor(self, route_geometry, corridor_miles):
        min_lat, max_lat, min_lng, max_lng = bounding_box(route_geometry, corridor_miles)

        candidates = FuelStation.objects.filter(
            latitude__isnull=False,
            longitude__isnull=False,
            latitude__gte=min_lat,
            latitude__lte=max_lat,
            longitude__gte=min_lng,
            longitude__lte=max_lng,
        )

        # Sample route for faster distance checks
        sampled = sample_route_points(route_geometry, interval_miles=10)

        results = []
        seen_ids = set()

        for station in candidates:
            if station.opis_id in seen_ids:
                continue

            # Check distance to sampled route points
            min_dist = float('inf')
            for coord in sampled:
                d = haversine(station.latitude, station.longitude, coord[1], coord[0])
                if d < min_dist:
                    min_dist = d

            if min_dist <= corridor_miles:
                dist_along = distance_along_route(
                    station.latitude, station.longitude, route_geometry
                )
                results.append({
                    'station': station,
                    'distance_along_route': dist_along,
                    'distance_from_route': min_dist,
                    'price': station.retail_price,
                })
                seen_ids.add(station.opis_id)

        results.sort(key=lambda x: x['distance_along_route'])
        return results

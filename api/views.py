from concurrent.futures import ThreadPoolExecutor
from functools import lru_cache

from django.views.generic import TemplateView
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status

from api.models import FuelStation
from api.services.geocoding import GeocodingService
from api.services.routing import RoutingService
from api.services.station_finder import StationFinder
from api.services.fuel_optimizer import FuelOptimizer
from api.utils.constants import MPG, TANK_CAPACITY_GALLONS


# Cache geocoding results — same city won't hit the API twice
@lru_cache(maxsize=256)
def _cached_geocode(location_text):
    return GeocodingService().geocode(location_text)


# Cache routing results — same start+end won't hit the API twice
@lru_cache(maxsize=64)
def _cached_route(start_lat, start_lng, end_lat, end_lng):
    return RoutingService().get_route((start_lat, start_lng), (end_lat, end_lng))


class IndexView(TemplateView):
    template_name = 'api/index.html'


class CitySuggestView(APIView):
    """Return city, state suggestions matching a query prefix."""

    def get(self, request):
        q = request.query_params.get('q', '').strip()
        if len(q) < 2:
            return Response([])

        cities = (
            FuelStation.objects
            .filter(city__istartswith=q)
            .values_list('city', 'state')
            .distinct()
            .order_by('city', 'state')[:15]
        )
        results = [f"{city}, {state}" for city, state in cities]
        return Response(results)


class RouteView(APIView):
    def get(self, request):
        start = request.query_params.get('start')
        end = request.query_params.get('end')

        if not start or not end:
            return Response(
                {"error": "Both 'start' and 'end' parameters are required"},
                status=status.HTTP_400_BAD_REQUEST,
            )

        # Parse optional vehicle parameters
        try:
            mpg = float(request.query_params.get('mpg', MPG))
            tank_capacity = float(request.query_params.get('tank_capacity', TANK_CAPACITY_GALLONS))
        except (ValueError, TypeError):
            return Response(
                {"error": "mpg and tank_capacity must be valid numbers"},
                status=status.HTTP_400_BAD_REQUEST,
            )

        if mpg < 1 or mpg > 100:
            return Response(
                {"error": "mpg must be between 1 and 100"},
                status=status.HTTP_400_BAD_REQUEST,
            )
        if tank_capacity < 5 or tank_capacity > 500:
            return Response(
                {"error": "tank_capacity must be between 5 and 500 gallons"},
                status=status.HTTP_400_BAD_REQUEST,
            )

        # Geocode start and end locations in parallel
        try:
            with ThreadPoolExecutor(max_workers=2) as pool:
                future_start = pool.submit(_cached_geocode, start)
                future_end = pool.submit(_cached_geocode, end)
                start_coords = future_start.result(timeout=15)
                end_coords = future_end.result(timeout=15)
        except ValueError as e:
            return Response({"error": str(e)}, status=status.HTTP_400_BAD_REQUEST)
        except Exception:
            return Response(
                {"error": "Geocoding service temporarily unavailable"},
                status=status.HTTP_503_SERVICE_UNAVAILABLE,
            )

        # Get driving route (cached for repeated queries)
        try:
            route = _cached_route(
                start_coords[0], start_coords[1],
                end_coords[0], end_coords[1],
            )
        except Exception:
            return Response(
                {"error": "Routing service temporarily unavailable"},
                status=status.HTTP_503_SERVICE_UNAVAILABLE,
            )

        # Find stations along route
        finder = StationFinder()
        stations = finder.find_stations_along_route(route["geometry"])

        if not stations:
            return Response(
                {"error": "No fuel stations found along this route"},
                status=status.HTTP_404_NOT_FOUND,
            )

        # Optimize fuel stops
        try:
            optimizer = FuelOptimizer()
            fuel_plan = optimizer.optimize(
                stations, route["distance_miles"],
                mpg=mpg, tank_capacity=tank_capacity,
            )
        except ValueError as e:
            return Response({"error": str(e)}, status=status.HTTP_404_NOT_FOUND)

        return Response({
            "start": start,
            "end": end,
            "route": route,
            "fuel_stops": fuel_plan["stops"],
            "vehicle": {
                "mpg": mpg,
                "tank_capacity_gallons": tank_capacity,
                "max_range_miles": round(mpg * tank_capacity, 1),
            },
            "summary": {
                "total_fuel_stops": len(fuel_plan["stops"]),
                "total_fuel_cost": fuel_plan["total_cost"],
                "total_gallons": fuel_plan["total_gallons"],
                "average_price_per_gallon": fuel_plan["avg_price"],
            },
        })

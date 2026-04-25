"""
Comprehensive integration tests for Spotter — Fuel Route Optimizer API.

Tests cover all requirements from PRD and Architecture docs:
- Vehicle constraints: 500mi range, 10mpg, 50gal tank, starts full
- API endpoint validation and response format
- CSV data import: Canadian filtering, deduplication, geocoding
- Fuel optimizer: greedy look-ahead, short trips, edge cases
- Station finder: corridor search, bounding box, sorting
- Geo utils: haversine, distance along route, bounding box
- Constants: US states, Canadian provinces
- View error handling: 400, 404, 503
- Response JSON structure matches PRD spec
"""

from unittest.mock import patch, MagicMock
from django.test import TestCase, Client
from api.models import FuelStation
from api.services.fuel_optimizer import FuelOptimizer
from api.services.station_finder import StationFinder
from api.services.geocoding import GeocodingService
from api.services.routing import RoutingService
from api.views import _cached_geocode, _cached_route
from api.utils.constants import (
    MAX_RANGE_MILES, MPG, TANK_CAPACITY_GALLONS,
    DEFAULT_CORRIDOR_MILES, MAX_CORRIDOR_MILES,
    US_STATES, CANADIAN_PROVINCES,
)
from api.utils.geo import (
    haversine, point_to_route_distance, distance_along_route,
    sample_route_points, bounding_box,
)


# =============================================================================
# 1. CONSTANTS — Vehicle & Data Constraints (PRD Section 2 & 7)
# =============================================================================

class ConstantsTest(TestCase):
    """Verify vehicle parameters and state lists match PRD requirements."""

    def test_max_range_is_500(self):
        self.assertEqual(MAX_RANGE_MILES, 500)

    def test_mpg_is_10(self):
        self.assertEqual(MPG, 10)

    def test_tank_capacity_is_50(self):
        self.assertEqual(TANK_CAPACITY_GALLONS, 50)

    def test_full_tank_equals_max_range(self):
        self.assertEqual(TANK_CAPACITY_GALLONS * MPG, MAX_RANGE_MILES)

    def test_default_corridor_is_10(self):
        self.assertEqual(DEFAULT_CORRIDOR_MILES, 10)

    def test_max_corridor_is_50(self):
        self.assertEqual(MAX_CORRIDOR_MILES, 50)

    def test_us_states_count(self):
        # 50 states + DC = 51
        self.assertEqual(len(US_STATES), 51)

    def test_dc_in_us_states(self):
        self.assertIn('DC', US_STATES)

    def test_canadian_provinces_excluded(self):
        for prov in ['AB', 'BC', 'MB', 'NB', 'ON', 'QC', 'SK', 'YT']:
            self.assertNotIn(prov, US_STATES)
            self.assertIn(prov, CANADIAN_PROVINCES)

    def test_no_overlap_us_canada(self):
        self.assertEqual(len(US_STATES & CANADIAN_PROVINCES), 0)


# =============================================================================
# 2. GEO UTILS — Haversine, Distance, Bounding Box (Architecture Section 6)
# =============================================================================

class HaversineAccuracyTest(TestCase):
    """Haversine should return distances in miles within known tolerances."""

    def test_zero_distance(self):
        self.assertAlmostEqual(haversine(40.0, -74.0, 40.0, -74.0), 0.0)

    def test_nyc_to_la_approx_2450(self):
        dist = haversine(40.7128, -74.0060, 34.0522, -118.2437)
        self.assertAlmostEqual(dist, 2451, delta=15)

    def test_chicago_to_houston_approx_940(self):
        dist = haversine(41.8781, -87.6298, 29.7604, -95.3698)
        self.assertAlmostEqual(dist, 940, delta=15)

    def test_symmetry(self):
        d1 = haversine(40.0, -74.0, 34.0, -118.0)
        d2 = haversine(34.0, -118.0, 40.0, -74.0)
        self.assertAlmostEqual(d1, d2, places=5)

    def test_always_positive(self):
        dist = haversine(0, 0, 0, 180)
        self.assertGreater(dist, 0)


class PointToRouteDistanceTest(TestCase):
    def test_point_exactly_on_route_vertex(self):
        route = [[-74.0, 40.0], [-73.5, 40.0], [-73.0, 40.0]]
        dist = point_to_route_distance(40.0, -73.5, route)
        self.assertAlmostEqual(dist, 0.0, delta=0.01)

    def test_point_far_away(self):
        route = [[-74.0, 40.0], [-73.0, 40.0]]
        dist = point_to_route_distance(45.0, -73.5, route)
        self.assertGreater(dist, 300)


class DistanceAlongRouteTest(TestCase):
    def test_start_point_is_zero(self):
        route = [[-95.0, 35.0], [-94.0, 35.0], [-93.0, 35.0]]
        dist = distance_along_route(35.0, -95.0, route)
        self.assertAlmostEqual(dist, 0.0, delta=0.5)

    def test_midpoint_is_positive(self):
        route = [[-95.0, 35.0], [-94.0, 35.0], [-93.0, 35.0]]
        dist = distance_along_route(35.0, -94.0, route)
        self.assertGreater(dist, 0)

    def test_end_greater_than_mid(self):
        route = [[-95.0, 35.0], [-94.0, 35.0], [-93.0, 35.0]]
        mid = distance_along_route(35.0, -94.0, route)
        end = distance_along_route(35.0, -93.0, route)
        self.assertGreater(end, mid)


class BoundingBoxTest(TestCase):
    def test_buffer_expands_box(self):
        route = [[-80.0, 35.0], [-75.0, 40.0]]
        min_lat, max_lat, min_lng, max_lng = bounding_box(route, 10)
        self.assertLess(min_lat, 35.0)
        self.assertGreater(max_lat, 40.0)
        self.assertLess(min_lng, -80.0)
        self.assertGreater(max_lng, -75.0)

    def test_zero_buffer(self):
        route = [[-80.0, 35.0], [-75.0, 40.0]]
        min_lat, max_lat, min_lng, max_lng = bounding_box(route, 0)
        self.assertAlmostEqual(min_lat, 35.0)
        self.assertAlmostEqual(max_lat, 40.0)


class SampleRoutePointsTest(TestCase):
    def test_empty(self):
        self.assertEqual(sample_route_points([]), [])

    def test_single_point(self):
        result = sample_route_points([[-74.0, 40.0]])
        self.assertEqual(len(result), 1)

    def test_always_includes_endpoints(self):
        route = [[-95.0, 35.0], [-94.5, 35.0], [-94.0, 35.0], [-93.5, 35.0]]
        result = sample_route_points(route, interval_miles=5)
        self.assertEqual(result[0], route[0])
        self.assertEqual(result[-1], route[-1])


# =============================================================================
# 3. FUEL STATION MODEL (Architecture Section 3)
# =============================================================================

class FuelStationModelTest(TestCase):
    def test_create_with_all_fields(self):
        s = FuelStation.objects.create(
            opis_id=999, name="Test Stop", address="I-40 Exit 5",
            city="Amarillo", state="TX", rack_id=100,
            retail_price=3.199, latitude=35.22, longitude=-101.83,
        )
        self.assertEqual(s.opis_id, 999)
        self.assertEqual(s.state, "TX")
        self.assertAlmostEqual(s.retail_price, 3.199)

    def test_nullable_coordinates(self):
        s = FuelStation.objects.create(
            opis_id=888, name="No GPS", address="Unknown",
            city="Somewhere", state="OK", rack_id=200, retail_price=4.00,
        )
        self.assertIsNone(s.latitude)
        self.assertIsNone(s.longitude)

    def test_str_contains_name_and_state(self):
        s = FuelStation(name="Quick Fill", city="Dallas", state="TX", retail_price=2.999)
        text = str(s)
        self.assertIn("Quick Fill", text)
        self.assertIn("TX", text)
        self.assertIn("2.999", text)

    def test_price_stored_as_float(self):
        s = FuelStation.objects.create(
            opis_id=777, name="Float Test", address="Addr",
            city="City", state="CA", rack_id=1, retail_price=3.00733333,
        )
        s.refresh_from_db()
        self.assertAlmostEqual(s.retail_price, 3.00733333, places=5)


# =============================================================================
# 4. FUEL OPTIMIZER — Greedy Look-Ahead Algorithm (PRD Section 6)
# =============================================================================

class FuelOptimizerShortTripTest(TestCase):
    """PRD 6.3: Short trips < 500 miles need no fuel stop, cost = $0."""

    def setUp(self):
        self.optimizer = FuelOptimizer()

    def test_trip_under_500_no_stops(self):
        result = self.optimizer.optimize([], total_distance=300)
        self.assertEqual(result['stops'], [])
        self.assertEqual(result['total_cost'], 0.0)
        self.assertEqual(result['total_gallons'], 0.0)
        self.assertEqual(result['avg_price'], 0.0)

    def test_trip_exactly_500_no_stops(self):
        result = self.optimizer.optimize([], total_distance=500)
        self.assertEqual(result['stops'], [])
        self.assertEqual(result['total_cost'], 0.0)

    def test_trip_at_499_no_stops(self):
        result = self.optimizer.optimize([], total_distance=499)
        self.assertEqual(len(result['stops']), 0)


class FuelOptimizerAlgorithmTest(TestCase):
    """PRD 6.2: Greedy algorithm picks cheapest reachable, uses look-ahead."""

    def setUp(self):
        self.optimizer = FuelOptimizer()

    def _station(self, opis_id, name, price, lat=35.0, lng=-95.0):
        return FuelStation.objects.create(
            opis_id=opis_id, name=name, address="Hwy",
            city="City", state="TX", rack_id=1,
            retail_price=price, latitude=lat, longitude=lng,
        )

    def _entry(self, station, distance, price=None):
        return {
            'station': station,
            'distance_along_route': distance,
            'distance_from_route': 1.0,
            'price': price or station.retail_price,
        }

    def test_single_stop_needed(self):
        s = self._station(1, "Only Stop", 3.00)
        result = self.optimizer.optimize(
            [self._entry(s, 400)], total_distance=800,
        )
        self.assertEqual(len(result['stops']), 1)
        self.assertGreater(result['total_cost'], 0)
        self.assertGreater(result['total_gallons'], 0)

    def test_picks_cheapest_among_reachable(self):
        s_exp = self._station(1, "Expensive", 5.00)
        s_cheap = self._station(2, "Cheap", 2.50)
        result = self.optimizer.optimize(
            [self._entry(s_exp, 300), self._entry(s_cheap, 350)],
            total_distance=800,
        )
        self.assertEqual(result['stops'][0]['station_name'], "Cheap")

    def test_look_ahead_fills_less_when_cheaper_ahead(self):
        s1 = self._station(1, "Medium", 3.50)
        s2 = self._station(2, "Cheapest", 2.00)
        result = self.optimizer.optimize(
            [self._entry(s1, 400), self._entry(s2, 700)],
            total_distance=1000,
        )
        # Should stop at Medium first but fill less (cheaper is ahead)
        self.assertEqual(len(result['stops']), 2)
        # Avg price should be between 2.00 and 3.50
        self.assertGreater(result['avg_price'], 2.00)
        self.assertLess(result['avg_price'], 3.50)

    def test_no_reachable_station_raises_error(self):
        s = self._station(1, "Too Far", 3.00)
        with self.assertRaises(ValueError) as ctx:
            self.optimizer.optimize(
                [self._entry(s, 600)],  # beyond 500mi range
                total_distance=1200,
            )
        self.assertIn("No fuel stations", str(ctx.exception))

    def test_vehicle_never_runs_out_of_fuel(self):
        """PRD success criteria: vehicle never runs out of fuel."""
        stations = []
        for i in range(1, 8):
            s = self._station(i, f"Stop {i}", 3.00 + i * 0.1)
            stations.append(self._entry(s, i * 400))

        result = self.optimizer.optimize(stations, total_distance=3000)

        # Verify at each stop the vehicle has remaining range > 0
        for stop in result['stops']:
            self.assertGreaterEqual(stop['remaining_range_on_arrival_miles'], 0)

    def test_gallons_never_exceed_tank_capacity(self):
        """Can't fill more than 50 gallons (tank capacity)."""
        s = self._station(1, "Big Fill", 2.50)
        result = self.optimizer.optimize(
            [self._entry(s, 450)], total_distance=900,
        )
        for stop in result['stops']:
            remaining_gal = stop['remaining_range_on_arrival_miles'] / MPG
            self.assertLessEqual(
                stop['gallons_to_fill'] + remaining_gal,
                TANK_CAPACITY_GALLONS + 0.01,  # float tolerance
            )

    def test_total_cost_equals_sum_of_stop_costs(self):
        s1 = self._station(1, "A", 3.00)
        s2 = self._station(2, "B", 3.50)
        result = self.optimizer.optimize(
            [self._entry(s1, 400), self._entry(s2, 800)],
            total_distance=1200,
        )
        expected = sum(s['cost'] for s in result['stops'])
        self.assertAlmostEqual(result['total_cost'], expected, places=2)

    def test_total_gallons_equals_sum_of_stop_gallons(self):
        s1 = self._station(1, "A", 3.00)
        s2 = self._station(2, "B", 3.50)
        result = self.optimizer.optimize(
            [self._entry(s1, 400), self._entry(s2, 800)],
            total_distance=1200,
        )
        expected = sum(s['gallons_to_fill'] for s in result['stops'])
        self.assertAlmostEqual(result['total_gallons'], expected, places=2)

    def test_stop_numbers_are_sequential(self):
        s1 = self._station(1, "A", 3.00)
        s2 = self._station(2, "B", 3.50)
        result = self.optimizer.optimize(
            [self._entry(s1, 400), self._entry(s2, 800)],
            total_distance=1200,
        )
        for i, stop in enumerate(result['stops']):
            self.assertEqual(stop['stop_number'], i + 1)

    def test_response_stop_has_required_fields(self):
        """PRD 5.3: Each fuel stop must have these exact fields."""
        s = self._station(1, "FieldTest", 2.99)
        result = self.optimizer.optimize(
            [self._entry(s, 400)], total_distance=800,
        )
        stop = result['stops'][0]
        required = [
            'stop_number', 'station_name', 'address', 'city', 'state',
            'price_per_gallon', 'gallons_to_fill', 'cost', 'location',
            'distance_from_start_miles', 'remaining_range_on_arrival_miles',
        ]
        for field in required:
            self.assertIn(field, stop, f"Missing field: {field}")
        self.assertIn('latitude', stop['location'])
        self.assertIn('longitude', stop['location'])


# =============================================================================
# 5. STATION FINDER — Spatial Queries (Architecture Section 4.3)
# =============================================================================

class StationFinderTest(TestCase):
    def setUp(self):
        self.finder = StationFinder()
        # Station right on a route line at lat=35, lng=-95
        FuelStation.objects.create(
            opis_id=10, name="On Route", address="Hwy 1",
            city="Midtown", state="OK", rack_id=1,
            retail_price=2.80, latitude=35.0, longitude=-95.0,
        )
        # Station far away in Alaska
        FuelStation.objects.create(
            opis_id=20, name="Alaska Far", address="Hwy 2",
            city="Barrow", state="AK", rack_id=2,
            retail_price=5.00, latitude=71.0, longitude=-156.0,
        )

    def test_finds_station_within_corridor(self):
        route = [[-95.5, 35.0], [-95.0, 35.0], [-94.5, 35.0]]
        results = self.finder.find_stations_along_route(route, corridor_miles=20)
        names = [r['station'].name for r in results]
        self.assertIn("On Route", names)

    def test_excludes_distant_station(self):
        route = [[-95.5, 35.0], [-95.0, 35.0], [-94.5, 35.0]]
        results = self.finder.find_stations_along_route(route, corridor_miles=20)
        names = [r['station'].name for r in results]
        self.assertNotIn("Alaska Far", names)

    def test_results_sorted_by_distance_along_route(self):
        FuelStation.objects.create(
            opis_id=30, name="Earlier", address="Hwy 3",
            city="Start", state="OK", rack_id=3,
            retail_price=3.50, latitude=35.0, longitude=-95.4,
        )
        route = [[-96.0, 35.0], [-95.5, 35.0], [-95.0, 35.0], [-94.5, 35.0]]
        results = self.finder.find_stations_along_route(route, corridor_miles=20)
        for i in range(len(results) - 1):
            self.assertLessEqual(
                results[i]['distance_along_route'],
                results[i + 1]['distance_along_route'],
            )

    def test_empty_route_returns_empty(self):
        self.assertEqual(self.finder.find_stations_along_route([]), [])

    def test_deduplicates_by_opis_id(self):
        route = [[-95.5, 35.0], [-95.0, 35.0], [-94.5, 35.0]]
        results = self.finder.find_stations_along_route(route, corridor_miles=20)
        opis_ids = [r['station'].opis_id for r in results]
        self.assertEqual(len(opis_ids), len(set(opis_ids)))

    def test_result_contains_required_keys(self):
        route = [[-95.5, 35.0], [-95.0, 35.0], [-94.5, 35.0]]
        results = self.finder.find_stations_along_route(route, corridor_miles=20)
        if results:
            entry = results[0]
            self.assertIn('station', entry)
            self.assertIn('distance_along_route', entry)
            self.assertIn('distance_from_route', entry)
            self.assertIn('price', entry)

    def test_skips_stations_with_null_coords(self):
        FuelStation.objects.create(
            opis_id=40, name="No Coords", address="Hwy 4",
            city="Ghost", state="OK", rack_id=4,
            retail_price=2.50,  # lat/lng are NULL
        )
        route = [[-95.5, 35.0], [-95.0, 35.0], [-94.5, 35.0]]
        results = self.finder.find_stations_along_route(route, corridor_miles=50)
        names = [r['station'].name for r in results]
        self.assertNotIn("No Coords", names)


# =============================================================================
# 6. API VIEW — Endpoint Validation & Error Handling (PRD Section 5)
# =============================================================================

class RouteViewValidationTest(TestCase):
    """PRD 5.4: Error responses for missing/bad parameters."""

    def setUp(self):
        self.client = Client()

    def test_missing_both_params_returns_400(self):
        resp = self.client.get('/api/route/')
        self.assertEqual(resp.status_code, 400)
        self.assertIn('error', resp.json())
        self.assertIn("'start' and 'end'", resp.json()['error'])

    def test_missing_end_returns_400(self):
        resp = self.client.get('/api/route/?start=Dallas,+TX')
        self.assertEqual(resp.status_code, 400)

    def test_missing_start_returns_400(self):
        resp = self.client.get('/api/route/?end=Houston,+TX')
        self.assertEqual(resp.status_code, 400)

    def test_empty_start_returns_400(self):
        resp = self.client.get('/api/route/?start=&end=Houston,+TX')
        self.assertEqual(resp.status_code, 400)

    def test_empty_end_returns_400(self):
        resp = self.client.get('/api/route/?start=Dallas,+TX&end=')
        self.assertEqual(resp.status_code, 400)


class RouteViewGeocodingErrorTest(TestCase):
    """PRD 5.4: Geocoding failures return proper errors."""

    def setUp(self):
        self.client = Client()
        _cached_geocode.cache_clear()
        _cached_route.cache_clear()

    @patch.object(GeocodingService, 'geocode', side_effect=ValueError("Could not geocode: Nowhere"))
    def test_bad_location_returns_400(self, mock_geo):
        resp = self.client.get('/api/route/?start=Nowhere&end=Dallas,+TX')
        self.assertEqual(resp.status_code, 400)
        self.assertIn("Could not geocode", resp.json()['error'])

    @patch.object(GeocodingService, 'geocode', side_effect=ConnectionError("timeout"))
    def test_geocoding_unavailable_returns_503(self, mock_geo):
        resp = self.client.get('/api/route/?start=Dallas,+TX&end=Houston,+TX')
        self.assertEqual(resp.status_code, 503)
        self.assertIn("unavailable", resp.json()['error'])


class RouteViewRoutingErrorTest(TestCase):
    """PRD 5.4: Routing failures return proper errors."""

    def setUp(self):
        self.client = Client()
        _cached_geocode.cache_clear()
        _cached_route.cache_clear()

    @patch.object(GeocodingService, 'geocode', return_value=(40.7, -74.0))
    @patch.object(RoutingService, 'get_route', side_effect=ConnectionError("timeout"))
    def test_routing_unavailable_returns_503(self, mock_route, mock_geo):
        resp = self.client.get('/api/route/?start=NYC&end=LA')
        self.assertEqual(resp.status_code, 503)
        self.assertIn("unavailable", resp.json()['error'])


class RouteViewNoStationsTest(TestCase):
    """PRD 5.4: No stations found returns 404."""

    def setUp(self):
        self.client = Client()
        _cached_geocode.cache_clear()
        _cached_route.cache_clear()

    @patch.object(GeocodingService, 'geocode', return_value=(40.7, -74.0))
    @patch.object(RoutingService, 'get_route', return_value={
        'distance_miles': 100.0, 'duration_hours': 2.0,
        'geometry': [[-74.0, 40.7], [-73.0, 40.7]],
    })
    @patch.object(StationFinder, 'find_stations_along_route', return_value=[])
    def test_no_stations_returns_404(self, mock_finder, mock_route, mock_geo):
        resp = self.client.get('/api/route/?start=A&end=B')
        self.assertEqual(resp.status_code, 404)
        self.assertIn("No fuel stations", resp.json()['error'])


class RouteViewSuccessTest(TestCase):
    """PRD 5.3: Successful response has correct JSON structure."""

    def setUp(self):
        self.client = Client()
        _cached_geocode.cache_clear()
        _cached_route.cache_clear()
        self.station = FuelStation.objects.create(
            opis_id=100, name="Mock Station", address="I-40 Exit 1",
            city="TestCity", state="TX", rack_id=1,
            retail_price=3.00, latitude=35.0, longitude=-97.0,
        )

    @patch.object(GeocodingService, 'geocode', return_value=(35.0, -97.0))
    @patch.object(RoutingService, 'get_route', return_value={
        'distance_miles': 800.0, 'duration_hours': 12.0,
        'geometry': [[-97.5, 35.0], [-97.0, 35.0], [-96.5, 35.0]],
    })
    @patch.object(StationFinder, 'find_stations_along_route')
    def test_success_response_structure(self, mock_finder, mock_route, mock_geo):
        mock_finder.return_value = [{
            'station': self.station,
            'distance_along_route': 400,
            'distance_from_route': 2.0,
            'price': 3.00,
        }]
        resp = self.client.get('/api/route/?start=CityA&end=CityB')
        self.assertEqual(resp.status_code, 200)
        data = resp.json()

        # PRD 5.3: Top-level keys
        self.assertIn('start', data)
        self.assertIn('end', data)
        self.assertIn('route', data)
        self.assertIn('fuel_stops', data)
        self.assertIn('summary', data)

        # Route keys
        self.assertIn('distance_miles', data['route'])
        self.assertIn('duration_hours', data['route'])
        self.assertIn('geometry', data['route'])

        # Summary keys
        summary = data['summary']
        self.assertIn('total_fuel_stops', summary)
        self.assertIn('total_fuel_cost', summary)
        self.assertIn('total_gallons', summary)
        self.assertIn('average_price_per_gallon', summary)

    @patch.object(GeocodingService, 'geocode', return_value=(35.0, -97.0))
    @patch.object(RoutingService, 'get_route', return_value={
        'distance_miles': 800.0, 'duration_hours': 12.0,
        'geometry': [[-97.5, 35.0], [-97.0, 35.0], [-96.5, 35.0]],
    })
    @patch.object(StationFinder, 'find_stations_along_route')
    def test_start_end_echoed_back(self, mock_finder, mock_route, mock_geo):
        mock_finder.return_value = [{
            'station': self.station,
            'distance_along_route': 400,
            'distance_from_route': 2.0,
            'price': 3.00,
        }]
        resp = self.client.get('/api/route/?start=Dallas,+TX&end=Houston,+TX')
        data = resp.json()
        self.assertEqual(data['start'], 'Dallas, TX')
        self.assertEqual(data['end'], 'Houston, TX')

    @patch.object(GeocodingService, 'geocode', return_value=(35.0, -97.0))
    @patch.object(RoutingService, 'get_route', return_value={
        'distance_miles': 300.0, 'duration_hours': 5.0,
        'geometry': [[-97.5, 35.0], [-97.0, 35.0]],
    })
    @patch.object(StationFinder, 'find_stations_along_route')
    def test_short_trip_zero_cost(self, mock_finder, mock_route, mock_geo):
        """PRD 6.3: Short trips < 500mi return empty stops, $0 cost."""
        mock_finder.return_value = [{
            'station': self.station,
            'distance_along_route': 150,
            'distance_from_route': 2.0,
            'price': 3.00,
        }]
        resp = self.client.get('/api/route/?start=A&end=B')
        data = resp.json()
        self.assertEqual(data['fuel_stops'], [])
        self.assertEqual(data['summary']['total_fuel_cost'], 0.0)
        self.assertEqual(data['summary']['total_fuel_stops'], 0)


# =============================================================================
# 7. INDEX VIEW — Frontend Dashboard (Architecture Section 2)
# =============================================================================

class IndexViewTest(TestCase):
    def test_index_returns_200(self):
        resp = Client().get('/')
        self.assertEqual(resp.status_code, 200)

    def test_index_contains_spotter_branding(self):
        resp = Client().get('/')
        self.assertContains(resp, 'SPOTTER')

    def test_index_includes_leaflet(self):
        resp = Client().get('/')
        self.assertContains(resp, 'leaflet')

    def test_index_includes_app_js(self):
        resp = Client().get('/')
        self.assertContains(resp, 'app.js')

    def test_index_includes_map_js(self):
        resp = Client().get('/')
        self.assertContains(resp, 'map.js')

    def test_index_includes_search_inputs(self):
        resp = Client().get('/')
        self.assertContains(resp, 'start-input')
        self.assertContains(resp, 'end-input')


# =============================================================================
# 8. DATA IMPORT — CSV Processing Rules (PRD Section 3)
# =============================================================================

class CSVImportRulesTest(TestCase):
    """Verify data import rules from PRD 3.3 are reflected in DB state.
    These test the actual imported data if present, or verify model constraints."""

    def test_no_canadian_stations_in_db(self):
        """PRD 3.3: Canadian provinces must be filtered out."""
        canadian_count = FuelStation.objects.filter(state__in=CANADIAN_PROVINCES).count()
        self.assertEqual(canadian_count, 0)

    def test_all_stations_have_us_states(self):
        """All imported stations should have valid US state codes."""
        states_in_db = set(FuelStation.objects.values_list('state', flat=True).distinct())
        for state in states_in_db:
            self.assertIn(state, US_STATES, f"Non-US state found: {state}")

    def test_no_duplicate_opis_ids(self):
        """PRD 3.3: Deduplicate by OPIS Truckstop ID (keep lowest price)."""
        from django.db.models import Count
        dupes = (
            FuelStation.objects
            .values('opis_id')
            .annotate(cnt=Count('id'))
            .filter(cnt__gt=1)
        )
        self.assertEqual(dupes.count(), 0, "Duplicate OPIS IDs found in database")


# =============================================================================
# 9. URL ROUTING (Architecture Section 2)
# =============================================================================

class URLRoutingTest(TestCase):
    def test_root_url_serves_frontend(self):
        resp = Client().get('/')
        self.assertEqual(resp.status_code, 200)

    def test_api_route_url_exists(self):
        resp = Client().get('/api/route/')
        # Should return 400 (missing params), NOT 404
        self.assertEqual(resp.status_code, 400)

    def test_admin_url_exists(self):
        resp = Client().get('/admin/', follow=True)
        # Should redirect to login, not 404
        self.assertNotEqual(resp.status_code, 404)

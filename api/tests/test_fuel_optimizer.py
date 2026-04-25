from django.test import TestCase
from api.models import FuelStation
from api.services.fuel_optimizer import FuelOptimizer


class FuelOptimizerTest(TestCase):
    def setUp(self):
        self.optimizer = FuelOptimizer()

    def _make_station(self, opis_id, name, price, lat=35.0, lng=-95.0):
        return FuelStation.objects.create(
            opis_id=opis_id, name=name, address="Addr",
            city="City", state="TX", rack_id=1,
            retail_price=price, latitude=lat, longitude=lng,
        )

    def test_short_trip_no_stops(self):
        result = self.optimizer.optimize([], total_distance=300)
        self.assertEqual(result['stops'], [])
        self.assertEqual(result['total_cost'], 0.0)

    def test_single_stop_needed(self):
        s1 = self._make_station(1, "Cheap Stop", 2.50)
        stations = [{
            'station': s1,
            'distance_along_route': 400,
            'distance_from_route': 2.0,
            'price': 2.50,
        }]
        result = self.optimizer.optimize(stations, total_distance=800)
        self.assertEqual(len(result['stops']), 1)
        self.assertEqual(result['stops'][0]['station_name'], "Cheap Stop")
        self.assertGreater(result['total_cost'], 0)

    def test_picks_cheapest(self):
        s1 = self._make_station(1, "Expensive", 5.00)
        s2 = self._make_station(2, "Cheap", 2.50)
        stations = [
            {'station': s1, 'distance_along_route': 300, 'distance_from_route': 1, 'price': 5.00},
            {'station': s2, 'distance_along_route': 350, 'distance_from_route': 1, 'price': 2.50},
        ]
        result = self.optimizer.optimize(stations, total_distance=800)
        self.assertEqual(result['stops'][0]['station_name'], "Cheap")

    def test_no_reachable_station_raises(self):
        s1 = self._make_station(1, "Far", 3.00)
        stations = [{
            'station': s1,
            'distance_along_route': 600,
            'distance_from_route': 1,
            'price': 3.00,
        }]
        with self.assertRaises(ValueError):
            self.optimizer.optimize(stations, total_distance=1200)

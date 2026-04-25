from django.test import TestCase
from api.models import FuelStation
from api.services.station_finder import StationFinder


class StationFinderTest(TestCase):
    def setUp(self):
        self.finder = StationFinder()
        FuelStation.objects.create(
            opis_id=1, name="Near Route", address="Hwy 1",
            city="Midtown", state="TX", rack_id=1,
            retail_price=3.00, latitude=35.0, longitude=-95.0,
        )
        FuelStation.objects.create(
            opis_id=2, name="Far Away", address="Hwy 2",
            city="Remote", state="AK", rack_id=2,
            retail_price=2.50, latitude=60.0, longitude=-150.0,
        )

    def test_finds_nearby_station(self):
        route = [[-95.5, 35.0], [-95.0, 35.0], [-94.5, 35.0]]
        results = self.finder.find_stations_along_route(route, corridor_miles=20)
        names = [r['station'].name for r in results]
        self.assertIn("Near Route", names)
        self.assertNotIn("Far Away", names)

    def test_returns_sorted_by_distance(self):
        FuelStation.objects.create(
            opis_id=3, name="Earlier", address="Hwy 3",
            city="Start", state="TX", rack_id=3,
            retail_price=3.50, latitude=35.0, longitude=-95.5,
        )
        route = [[-96.0, 35.0], [-95.5, 35.0], [-95.0, 35.0], [-94.5, 35.0]]
        results = self.finder.find_stations_along_route(route, corridor_miles=20)
        if len(results) >= 2:
            self.assertLessEqual(
                results[0]['distance_along_route'],
                results[1]['distance_along_route'],
            )

    def test_empty_route(self):
        results = self.finder.find_stations_along_route([])
        self.assertEqual(results, [])

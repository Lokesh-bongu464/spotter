from django.test import TestCase
from api.models import FuelStation


class FuelStationModelTest(TestCase):
    def test_create_station(self):
        station = FuelStation.objects.create(
            opis_id=1,
            name="Test Station",
            address="123 Main St",
            city="TestCity",
            state="TX",
            rack_id=100,
            retail_price=3.50,
            latitude=30.0,
            longitude=-95.0,
        )
        self.assertEqual(station.name, "Test Station")
        self.assertEqual(station.retail_price, 3.50)

    def test_str_representation(self):
        station = FuelStation(
            name="Big Stop", city="Dallas", state="TX", retail_price=2.999
        )
        self.assertIn("Big Stop", str(station))
        self.assertIn("TX", str(station))

    def test_nullable_coords(self):
        station = FuelStation.objects.create(
            opis_id=2,
            name="No Coords",
            address="456 Elm St",
            city="Nowhere",
            state="OK",
            rack_id=200,
            retail_price=4.00,
        )
        self.assertIsNone(station.latitude)
        self.assertIsNone(station.longitude)

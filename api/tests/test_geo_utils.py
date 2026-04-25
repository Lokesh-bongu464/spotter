from django.test import TestCase
from api.utils.geo import haversine, point_to_route_distance, distance_along_route, bounding_box, sample_route_points


class HaversineTest(TestCase):
    def test_same_point(self):
        self.assertAlmostEqual(haversine(40.0, -74.0, 40.0, -74.0), 0.0, places=5)

    def test_nyc_to_la(self):
        dist = haversine(40.7128, -74.0060, 34.0522, -118.2437)
        self.assertAlmostEqual(dist, 2451, delta=10)

    def test_short_distance(self):
        dist = haversine(40.0, -74.0, 40.01, -74.0)
        self.assertAlmostEqual(dist, 0.69, delta=0.1)


class PointToRouteDistanceTest(TestCase):
    def test_point_near_route(self):
        route = [[-74.0, 40.0], [-73.5, 40.0], [-73.0, 40.0]]
        dist = point_to_route_distance(40.0, -73.5, route)
        self.assertAlmostEqual(dist, 0.0, delta=0.5)

    def test_point_far_from_route(self):
        route = [[-74.0, 40.0], [-73.0, 40.0]]
        dist = point_to_route_distance(41.0, -73.5, route)
        self.assertGreater(dist, 60)


class BoundingBoxTest(TestCase):
    def test_basic_bbox(self):
        route = [[-80.0, 35.0], [-75.0, 40.0]]
        min_lat, max_lat, min_lng, max_lng = bounding_box(route, 10)
        self.assertLess(min_lat, 35.0)
        self.assertGreater(max_lat, 40.0)
        self.assertLess(min_lng, -80.0)
        self.assertGreater(max_lng, -75.0)


class SampleRoutePointsTest(TestCase):
    def test_empty_route(self):
        self.assertEqual(sample_route_points([]), [])

    def test_includes_first_and_last(self):
        route = [[-74.0, 40.0], [-73.5, 40.0], [-73.0, 40.0]]
        result = sample_route_points(route, interval_miles=1)
        self.assertEqual(result[0], route[0])
        self.assertEqual(result[-1], route[-1])

import math


def haversine(lat1, lon1, lat2, lon2):
    """Distance in miles between two coordinates."""
    R = 3958.8  # Earth radius in miles
    phi1, phi2 = math.radians(lat1), math.radians(lat2)
    dphi = math.radians(lat2 - lat1)
    dlambda = math.radians(lon2 - lon1)
    a = math.sin(dphi / 2) ** 2 + math.cos(phi1) * math.cos(phi2) * math.sin(dlambda / 2) ** 2
    return R * 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))


def point_to_route_distance(point_lat, point_lng, route_coords):
    """Minimum distance in miles from a point to any point on the route.
    route_coords: list of [lng, lat] (ORS format)."""
    min_dist = float('inf')
    for coord in route_coords:
        d = haversine(point_lat, point_lng, coord[1], coord[0])
        if d < min_dist:
            min_dist = d
    return min_dist


def distance_along_route(point_lat, point_lng, route_coords):
    """Cumulative distance in miles from route start to the nearest route point to the given point.
    route_coords: list of [lng, lat] (ORS format)."""
    min_dist = float('inf')
    nearest_idx = 0
    for i, coord in enumerate(route_coords):
        d = haversine(point_lat, point_lng, coord[1], coord[0])
        if d < min_dist:
            min_dist = d
            nearest_idx = i

    cumulative = 0.0
    for i in range(1, nearest_idx + 1):
        cumulative += haversine(
            route_coords[i - 1][1], route_coords[i - 1][0],
            route_coords[i][1], route_coords[i][0],
        )
    return cumulative


def sample_route_points(route_coords, interval_miles=10):
    """Sample route geometry at regular intervals. Returns list of [lng, lat]."""
    if not route_coords:
        return []
    sampled = [route_coords[0]]
    accumulated = 0.0
    for i in range(1, len(route_coords)):
        seg = haversine(
            route_coords[i - 1][1], route_coords[i - 1][0],
            route_coords[i][1], route_coords[i][0],
        )
        accumulated += seg
        if accumulated >= interval_miles:
            sampled.append(route_coords[i])
            accumulated = 0.0
    if sampled[-1] != route_coords[-1]:
        sampled.append(route_coords[-1])
    return sampled


def bounding_box(route_coords, buffer_miles=10):
    """Compute bounding box around route with buffer. Returns (min_lat, max_lat, min_lng, max_lng)."""
    lats = [c[1] for c in route_coords]
    lngs = [c[0] for c in route_coords]
    lat_buffer = buffer_miles / 69.0  # ~69 miles per degree latitude
    lng_buffer = buffer_miles / 54.6  # ~54.6 miles per degree longitude (approx at 38N)
    return (
        min(lats) - lat_buffer,
        max(lats) + lat_buffer,
        min(lngs) - lng_buffer,
        max(lngs) + lng_buffer,
    )

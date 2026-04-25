import requests
from decouple import config


class RoutingService:
    """Calls ORS Directions API. Does NOT handle geocoding."""

    def __init__(self):
        self.api_key = config('ORS_API_KEY')
        self.base_url = "https://api.openrouteservice.org"

    def get_route(self, start_coords, end_coords):
        """Get driving route between two coordinate pairs.
        start_coords/end_coords: (lat, lng) tuples.
        Returns dict with distance_miles, duration_hours, geometry."""
        url = f"{self.base_url}/v2/directions/driving-car/geojson"
        headers = {
            "Authorization": self.api_key,
            "Content-Type": "application/json",
        }
        body = {
            "coordinates": [
                [start_coords[1], start_coords[0]],  # ORS wants [lng, lat]
                [end_coords[1], end_coords[0]],
            ]
        }
        response = requests.post(url, json=body, headers=headers, timeout=30)
        response.raise_for_status()
        data = response.json()
        feature = data["features"][0]
        distance_meters = feature["properties"]["summary"]["distance"]
        duration_seconds = feature["properties"]["summary"]["duration"]
        geometry = feature["geometry"]["coordinates"]  # [[lng, lat], ...]

        return {
            "distance_miles": round(distance_meters * 0.000621371, 1),
            "duration_hours": round(duration_seconds / 3600, 1),
            "geometry": geometry,
        }

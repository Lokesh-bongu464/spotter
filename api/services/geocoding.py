import requests
from decouple import config


class GeocodingService:
    def __init__(self):
        self.api_key = config('ORS_API_KEY')

    def geocode(self, location_text):
        """Per-request geocoding via ORS. Returns (lat, lng)."""
        url = "https://api.openrouteservice.org/geocode/search"
        params = {
            "api_key": self.api_key,
            "text": location_text,
            "boundary.country": "US",
            "size": 1,
        }
        response = requests.get(url, params=params, timeout=10)
        response.raise_for_status()
        features = response.json().get("features", [])
        if not features:
            raise ValueError(f"Could not geocode: {location_text}")
        coords = features[0]["geometry"]["coordinates"]  # [lng, lat]
        return (coords[1], coords[0])  # (lat, lng)

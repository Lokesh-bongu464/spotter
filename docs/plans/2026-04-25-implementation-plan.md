# Fuel Route Optimizer — Implementation Plan

> **For Claude:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task.

**Goal:** Build a Django REST API that returns optimal fuel stops along a driving route between two US locations.

**Architecture:** Single Django app ("api") with a service layer. One external API call per request (OpenRouteService Directions). Fuel stations stored in SQLite with lat/lng coordinates. Greedy algorithm selects cheapest reachable stations.

**Tech Stack:** Django 5.2, Django REST Framework, SQLite, OpenRouteService API, geopy, requests

---

## Task 1: Project Setup and Django Scaffolding

**Files:**
- Create: `requirements.txt`
- Create: `.env.example`
- Create: `.gitignore`
- Create: `spotter/settings.py` (via django-admin)
- Create: `spotter/urls.py`
- Create: `api/` app (via manage.py startapp)
- Copy: CSV file to `data/` directory

**Steps:**

1. Create virtual environment and install dependencies:
```bash
cd C:/Users/lokes/OneDrive/Desktop/spotter
python -m venv venv
source venv/Scripts/activate
pip install django djangorestframework requests python-decouple geopy
pip freeze > requirements.txt
```

2. Create Django project:
```bash
django-admin startproject spotter .
python manage.py startapp api
```

3. Get ORS API key:
   - Go to https://openrouteservice.org/dev/#/signup
   - Create free account → generate API token
   - This gives 2,000 directions + 1,000 geocoding requests/day

4. Create `.env` file (actual, for development):
```
ORS_API_KEY=<paste your real API key here>
DEBUG=True
SECRET_KEY=django-insecure-change-me-in-production
```

5. Create `.env.example` (template, committed to git):
```
ORS_API_KEY=your_openrouteservice_api_key_here
DEBUG=True
SECRET_KEY=change-me-to-a-random-string
```

6. Create `.gitignore`:
```
venv/
__pycache__/
*.pyc
db.sqlite3
.env
*.egg-info/
```

7. Copy CSV to `data/` directory

8. Configure `settings.py`:
   - Add `rest_framework` and `api` to INSTALLED_APPS
   - Configure decouple for SECRET_KEY and DEBUG

9. Create directory structure for services, utils, management commands, tests

10. Verify: `python manage.py check` → no errors

11. Commit: "feat: initial Django project setup with dependencies"

---

## Task 2: Constants and Utility Functions

**Files:**
- Create: `api/utils/__init__.py`
- Create: `api/utils/constants.py`
- Create: `api/utils/geo.py`
- Create: `api/tests/__init__.py`
- Create: `api/tests/test_geo_utils.py`

**Steps:**

1. Write `constants.py` with vehicle params, US states set, corridor widths

2. Write tests for geo utilities:
```python
# test_geo_utils.py
def test_haversine_nyc_to_la():
    """NYC to LA should be roughly 2,451 miles."""
    dist = haversine(40.7128, -74.0060, 34.0522, -118.2437)
    assert 2400 < dist < 2500

def test_haversine_same_point():
    dist = haversine(40.0, -74.0, 40.0, -74.0)
    assert dist == 0.0

def test_haversine_short_distance():
    """Two points ~69 miles apart (1 degree lat)."""
    dist = haversine(40.0, -74.0, 41.0, -74.0)
    assert 68 < dist < 70

def test_point_to_route_distance():
    route = [(0.0, 0.0), (0.0, 1.0), (0.0, 2.0)]  # straight line
    point = (0.5, 1.0)  # 0.5 degrees east of midpoint
    dist = point_to_route_distance(point, route)
    assert dist > 0

def test_distance_along_route():
    route = [(-74.0, 40.0), (-75.0, 40.0), (-76.0, 40.0)]
    point = (-75.0, 40.0)  # exactly at second point
    dist = distance_along_route(point, route)
    assert dist > 0
```

3. Run tests → FAIL

4. Implement `geo.py`:
   - `haversine(lat1, lon1, lat2, lon2) -> float` (returns miles)
   - `point_to_route_distance(point, route_coords) -> float` (returns miles)
   - `distance_along_route(point, route_coords) -> float` (returns cumulative miles from start)

5. Run tests → PASS

6. Commit: "feat: add geo utility functions with haversine and route distance calculations"

---

## Task 3: FuelStation Model and Migration

**Files:**
- Modify: `api/models.py`
- Modify: `api/admin.py`
- Create: `api/tests/test_models.py`

**Steps:**

1. Write test:
```python
def test_fuel_station_creation():
    station = FuelStation.objects.create(
        opis_id=7, name="Test Stop", address="I-44 EXIT 283",
        city="Big Cabin", state="OK", rack_id=307,
        retail_price=3.007, latitude=36.5, longitude=-95.2
    )
    assert station.pk is not None
    assert str(station) == "Test Stop - Big Cabin, OK ($3.01/gal)"

def test_duplicate_opis_id_allowed():
    """Model allows duplicates; deduplication happens at import."""
    FuelStation.objects.create(opis_id=7, name="A", address="A", city="A", state="OK", rack_id=1, retail_price=3.0, latitude=36.0, longitude=-95.0)
    FuelStation.objects.create(opis_id=7, name="B", address="B", city="B", state="OK", rack_id=1, retail_price=2.5, latitude=36.0, longitude=-95.0)
    assert FuelStation.objects.filter(opis_id=7).count() == 2
```

2. Run tests → FAIL

3. Implement `models.py`:
```python
class FuelStation(models.Model):
    opis_id = models.IntegerField(db_index=True)
    name = models.CharField(max_length=255)
    address = models.CharField(max_length=500)
    city = models.CharField(max_length=100, db_index=True)
    state = models.CharField(max_length=2, db_index=True)
    rack_id = models.IntegerField()
    retail_price = models.FloatField()
    latitude = models.FloatField(null=True, db_index=True)
    longitude = models.FloatField(null=True, db_index=True)

    class Meta:
        indexes = [
            models.Index(fields=['latitude', 'longitude']),
        ]

    def __str__(self):
        return f"{self.name} - {self.city}, {self.state} (${self.retail_price:.2f}/gal)"
```

4. Run migration: `python manage.py makemigrations api && python manage.py migrate`

5. Register in `admin.py`

6. Run tests → PASS

7. Commit: "feat: add FuelStation model with indexes"

---

## Task 4: CSV Import Management Command

**Files:**
- Create: `api/management/__init__.py`
- Create: `api/management/commands/__init__.py`
- Create: `api/management/commands/import_stations.py`
- Create: `api/services/__init__.py`
- Create: `api/services/geocoding.py`

**Steps:**

1. Implement `geocoding.py` with TWO modes:
```python
import requests
from decouple import config
from geopy.geocoders import Nominatim
from geopy.extra.rate_limiter import RateLimiter

class GeocodingService:
    """Handles all geocoding. Two modes:
    - geocode(): For per-request start/end geocoding via ORS (fast)
    - geocode_city_state(): For batch station import via Nominatim (free, slow)
    """
    def __init__(self):
        self.api_key = config('ORS_API_KEY')
        self.geolocator = Nominatim(user_agent="spotter-fuel-app")
        self._nominatim_geocode = RateLimiter(self.geolocator.geocode, min_delay_seconds=1.1)

    def geocode(self, location_text: str) -> tuple[float, float]:
        """Per-request geocoding via ORS. Returns (lat, lng). Raises on failure."""
        url = "https://api.openrouteservice.org/geocode/search"
        params = {
            "api_key": self.api_key,
            "text": location_text,
            "boundary.country": "US",
            "size": 1
        }
        response = requests.get(url, params=params)
        response.raise_for_status()
        features = response.json().get("features", [])
        if not features:
            raise ValueError(f"Could not geocode: {location_text}")
        coords = features[0]["geometry"]["coordinates"]  # [lng, lat]
        return (coords[1], coords[0])  # return as (lat, lng)

    def geocode_city_state(self, city: str, state: str) -> tuple[float, float] | None:
        """Batch geocoding via Nominatim. Returns (lat, lng) or None."""
        query = f"{city}, {state}, United States"
        try:
            location = self._nominatim_geocode(query)
            if location:
                return (location.latitude, location.longitude)
        except Exception:
            pass
        return None
```

2. Implement `import_stations.py`:
   - Read CSV with csv.DictReader
   - Filter out Canadian provinces
   - Group by OPIS Truckstop ID, keep lowest price per station
   - Collect unique (city, state) pairs
   - Geocode each pair with progress bar
   - Bulk create FuelStation records
   - Print summary

3. Test manually: `python manage.py import_stations --csv data/fuel-prices-for-be-assessment.csv`

4. Verify: `python manage.py shell -c "from api.models import FuelStation; print(FuelStation.objects.count())"`

5. Commit: "feat: add import_stations management command with geocoding"

**Note:** Geocoding ~3,898 unique city/state pairs at 1/sec takes ~65 minutes. The command shows progress. It can be interrupted and re-run (it skips already-geocoded pairs on re-run).

---

## Task 5: Routing Service (ORS API Integration)

**Files:**
- Create: `api/services/routing.py`
- Create: `api/tests/test_routing.py`

**Steps:**

1. Write test (mocked ORS response):
```python
@patch('api.services.routing.requests.post')
def test_get_route_returns_geometry(mock_post):
    mock_post.return_value.status_code = 200
    mock_post.return_value.json.return_value = {
        "features": [{
            "geometry": {"coordinates": [[-74.0, 40.7], [-80.0, 39.0], [-118.2, 34.0]]},
            "properties": {"summary": {"distance": 4500000, "duration": 144000}}
        }]
    }
    result = RoutingService().get_route((40.7, -74.0), (34.0, -118.2))
    assert result["distance_miles"] > 0
    assert len(result["geometry"]) == 3
```

2. Run test → FAIL

3. Implement `routing.py` (routing ONLY — no geocoding):
```python
import requests
from decouple import config

class RoutingService:
    """Calls ORS Directions API. Does NOT handle geocoding."""
    def __init__(self):
        self.api_key = config('ORS_API_KEY')
        self.base_url = "https://api.openrouteservice.org"

    def get_route(self, start_coords, end_coords) -> dict:
        """Get driving route between two coordinate pairs.
        Args:
            start_coords: (lat, lng) tuple
            end_coords: (lat, lng) tuple
        Returns: {distance_miles, duration_hours, geometry: [[lng, lat], ...]}
        """
        url = f"{self.base_url}/v2/directions/driving-car/geojson"
        headers = {
            "Authorization": self.api_key,
            "Content-Type": "application/json"
        }
        body = {"coordinates": [
            [start_coords[1], start_coords[0]],  # ORS uses [lng, lat]
            [end_coords[1], end_coords[0]]
        ]}
        response = requests.post(url, json=body, headers=headers)
        response.raise_for_status()
        data = response.json()
        feature = data["features"][0]
        distance_meters = feature["properties"]["summary"]["distance"]
        duration_seconds = feature["properties"]["summary"]["duration"]
        geometry = feature["geometry"]["coordinates"]  # [[lng, lat], ...]
        return {
            "distance_miles": distance_meters * 0.000621371,
            "duration_hours": duration_seconds / 3600,
            "geometry": geometry
        }
```

4. Run test → PASS

5. Commit: "feat: add RoutingService with ORS Directions API integration"

---

## Task 6: Station Finder Service

**Files:**
- Create: `api/services/station_finder.py`
- Create: `api/tests/test_station_finder.py`

**Steps:**

1. Write tests:
```python
def test_find_stations_returns_stations_near_route():
    # Create test stations — one near route, one far away
    # Route goes roughly west through lat=40
    near = FuelStation.objects.create(opis_id=1, name="Near", ..., latitude=40.0, longitude=-76.0)
    far = FuelStation.objects.create(opis_id=2, name="Far", ..., latitude=25.0, longitude=-76.0)

    route = [(-74.0, 40.0), (-76.0, 40.0), (-78.0, 40.0)]
    result = StationFinder().find_stations_along_route(route, corridor_miles=10)
    assert near.opis_id in [s["station"].opis_id for s in result]
    assert far.opis_id not in [s["station"].opis_id for s in result]

def test_stations_sorted_by_distance_along_route():
    ...

def test_empty_route_returns_empty():
    result = StationFinder().find_stations_along_route([], corridor_miles=10)
    assert result == []
```

2. Run tests → FAIL

3. Implement `station_finder.py`:
```python
class StationFinder:
    def find_stations_along_route(self, route_geometry, corridor_miles=10):
        """
        Find fuel stations within corridor_miles of the route.
        Returns list of dicts: [{station, distance_along_route}, ...] sorted by distance.
        """
        if not route_geometry:
            return []

        # 1. Compute bounding box of route + buffer
        # 2. Query DB for stations in bounding box
        # 3. For each station, compute distance to nearest route point
        # 4. Filter stations within corridor
        # 5. Compute distance_along_route for each
        # 6. Sort and return
```

4. Run tests → PASS

5. Commit: "feat: add StationFinder service for spatial station queries"

---

## Task 7: Fuel Optimizer Service

**Files:**
- Create: `api/services/fuel_optimizer.py`
- Create: `api/tests/test_fuel_optimizer.py`

**Steps:**

1. Write tests:
```python
def test_short_trip_no_stops_needed():
    """Trip under 500 miles with full tank needs no fuel stops."""
    result = FuelOptimizer().optimize(stations=[], total_distance=300)
    assert result["stops"] == []
    assert result["total_cost"] == 0

def test_single_stop_needed():
    """Trip of 800 miles needs exactly 1 stop."""
    stations = [
        {"station": mock_station(price=3.0), "distance_along_route": 400},
    ]
    result = FuelOptimizer().optimize(stations=stations, total_distance=800)
    assert len(result["stops"]) == 1

def test_picks_cheaper_station():
    """When two stations are reachable, picks the cheaper one."""
    stations = [
        {"station": mock_station(price=4.0), "distance_along_route": 200},
        {"station": mock_station(price=2.5), "distance_along_route": 400},
    ]
    result = FuelOptimizer().optimize(stations=stations, total_distance=800)
    assert result["stops"][0]["price_per_gallon"] == 2.5

def test_must_stop_at_expensive_if_only_option():
    """If only one station exists before running out, must stop there."""
    stations = [
        {"station": mock_station(price=5.0), "distance_along_route": 450},
    ]
    result = FuelOptimizer().optimize(stations=stations, total_distance=900)
    assert len(result["stops"]) == 1
    assert result["stops"][0]["price_per_gallon"] == 5.0

def test_fills_more_at_cheap_stations():
    """At cheap stations, fill full tank. At expensive, fill just enough."""
    ...

def test_total_cost_calculation():
    """Total cost = sum of (gallons * price) at each stop."""
    ...

def test_never_exceeds_tank_capacity():
    """Gallons filled never exceeds 50 (tank capacity)."""
    ...

def test_long_trip_multiple_stops():
    """Cross-country trip requires multiple strategically placed stops."""
    ...
```

2. Run tests → FAIL

3. Implement `fuel_optimizer.py` with the greedy look-ahead algorithm from ARCHITECTURE.md

4. Run tests → PASS

5. Commit: "feat: add FuelOptimizer service with greedy look-ahead algorithm"

---

## Task 8: API View and URL Routing

**Files:**
- Modify: `api/views.py`
- Create: `api/urls.py`
- Modify: `spotter/urls.py`
- Create: `api/tests/test_views.py`

**Steps:**

1. Write tests:
```python
class RouteViewTest(TestCase):
    def test_missing_params_returns_400(self):
        response = self.client.get('/api/route/')
        self.assertEqual(response.status_code, 400)

    def test_missing_end_returns_400(self):
        response = self.client.get('/api/route/?start=New+York,NY')
        self.assertEqual(response.status_code, 400)

    @patch('api.views.GeocodingService')
    @patch('api.views.RoutingService')
    @patch('api.views.StationFinder')
    @patch('api.views.FuelOptimizer')
    def test_valid_request_returns_200(self, mock_opt, mock_finder, mock_routing, mock_geocoder):
        # Setup mocks for full pipeline
        mock_geocoder.return_value.geocode.return_value = (40.7, -74.0)
        mock_routing.return_value.get_route.return_value = {
            "distance_miles": 2790, "duration_hours": 40, "geometry": [[-74, 40.7], [-118, 34]]
        }
        mock_finder.return_value.find_stations_along_route.return_value = []
        mock_opt.return_value.optimize.return_value = {
            "stops": [], "total_cost": 0, "total_gallons": 0, "avg_price": 0
        }
        response = self.client.get('/api/route/?start=New+York,NY&end=Los+Angeles,CA')
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertIn('route', data)
        self.assertIn('fuel_stops', data)
        self.assertIn('summary', data)
```

2. Run tests → FAIL

3. Implement `api/views.py`:
```python
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from django.views.generic import TemplateView
from api.services.geocoding import GeocodingService
from api.services.routing import RoutingService
from api.services.station_finder import StationFinder
from api.services.fuel_optimizer import FuelOptimizer

class IndexView(TemplateView):
    """Serves the frontend SPA."""
    template_name = 'api/index.html'

class RouteView(APIView):
    def get(self, request):
        start = request.query_params.get('start')
        end = request.query_params.get('end')
        if not start or not end:
            return Response(
                {"error": "Both 'start' and 'end' parameters are required"},
                status=status.HTTP_400_BAD_REQUEST
            )

        try:
            # Geocode start/end via ORS Geocoding (2 calls)
            geocoder = GeocodingService()
            start_coords = geocoder.geocode(start)
            end_coords = geocoder.geocode(end)
        except ValueError as e:
            return Response({"error": str(e)}, status=status.HTTP_400_BAD_REQUEST)
        except Exception:
            return Response(
                {"error": "Geocoding service temporarily unavailable"},
                status=status.HTTP_503_SERVICE_UNAVAILABLE
            )

        try:
            # Get route via ORS Directions (1 call — THE routing call)
            routing = RoutingService()
            route = routing.get_route(start_coords, end_coords)
        except Exception:
            return Response(
                {"error": "Routing service temporarily unavailable"},
                status=status.HTTP_503_SERVICE_UNAVAILABLE
            )

        # Find stations near route (local DB query, no API calls)
        finder = StationFinder()
        stations = finder.find_stations_along_route(route["geometry"])

        # Optimize fuel stops (pure computation, no API calls)
        optimizer = FuelOptimizer()
        fuel_plan = optimizer.optimize(stations, route["distance_miles"])

        return Response({
            "start": start,
            "end": end,
            "route": route,
            "fuel_stops": fuel_plan["stops"],
            "summary": {
                "total_fuel_stops": len(fuel_plan["stops"]),
                "total_fuel_cost": fuel_plan["total_cost"],
                "total_gallons": fuel_plan["total_gallons"],
                "average_price_per_gallon": fuel_plan["avg_price"]
            }
        })
```

4. Wire up URLs:
   - `api/urls.py`:
     ```python
     from django.urls import path
     from api.views import RouteView, IndexView

     urlpatterns = [
         path('', IndexView.as_view(), name='index'),        # Frontend at /
         path('api/route/', RouteView.as_view(), name='route'),  # API at /api/route/
     ]
     ```
   - `spotter/urls.py`:
     ```python
     from django.contrib import admin
     from django.urls import path, include

     urlpatterns = [
         path('admin/', admin.site.urls),
         path('', include('api.urls')),
     ]
     ```

5. Run tests → PASS

6. Commit: "feat: add RouteView API endpoint with full pipeline"

---

## Task 9: Manual API Verification

**Steps:**

1. Ensure stations are imported: `python manage.py shell -c "from api.models import FuelStation; print(FuelStation.objects.count())"`

2. Run all unit tests: `python manage.py test api -v 2`

3. Start server and test manually:
```bash
python manage.py runserver
curl "http://localhost:8000/api/route/?start=New+York,NY&end=Chicago,IL"
```

4. Verify response matches PRD format (has `route`, `fuel_stops`, `summary` keys)

5. Test error cases:
```bash
curl "http://localhost:8000/api/route/"                    # 400: missing params
curl "http://localhost:8000/api/route/?start=New+York,NY"  # 400: missing end
```

6. Commit: "test: verify API endpoint with manual testing"

---

## Task 10: Frontend — Base Template and Dark Theme Styling

**Files:**
- Create: `api/templates/api/base.html`
- Create: `api/templates/api/index.html`
- Create: `api/static/api/css/style.css`

**Steps:**

1. Create `base.html`:
   - HTML5 boilerplate with Inter + JetBrains Mono fonts from Google Fonts CDN
   - Leaflet.js CSS/JS from CDN
   - Dark theme meta tags
   - Link to `style.css`

2. Create `style.css`:
   - CSS custom properties for dark color palette (#0F1117 bg, #4ADE80 green accent, #3B82F6 blue)
   - Typography: Inter for UI, JetBrains Mono for prices/numbers
   - Card component styles (dark bg, subtle border, rounded corners)
   - Input field styles (dark, glow-on-focus)
   - Button styles (green CTA, loading state)
   - Responsive grid (60/40 split desktop, stacked mobile)
   - Table styles (dark rows, hover highlight)
   - Animation: fade-in for results, count-up placeholder

3. Create `index.html` extending `base.html`:
   - Header bar with logo and app name
   - Search bar section (FROM / TO inputs + button)
   - Empty state (landing message with vehicle stats)

4. Verify: `python manage.py runserver` → visit http://localhost:8000 → dark themed page with input form

5. Commit: "feat: add base template with dark theme and search bar UI"

---

## Task 11: Frontend — Map Panel with Leaflet.js

**Files:**
- Create: `api/static/api/js/map.js`
- Modify: `api/templates/api/index.html`

**Steps:**

1. Create `map.js`:
```javascript
// Initialize Leaflet map with CartoDB Dark Matter tiles
// Functions:
//   initMap() — create map centered on USA
//   drawRoute(geometry) — draw blue polyline from API geometry
//   addStartMarker(lat, lng, label)
//   addEndMarker(lat, lng, label)
//   addFuelStopMarker(stop) — green/yellow/red icon based on price
//   clearMap() — remove all layers for new search
//   fitRouteBounds() — auto-zoom to show full route
```

2. Add map container div to `index.html` (left panel, 60% width)

3. Style map container: rounded corners, border, min-height 500px

4. Create custom SVG marker icons:
   - Start: green circle with "A"
   - End: red circle with "B"
   - Fuel stop: fuel pump icon, color-coded by price tier

5. Add marker popup template:
   - Station name, address, city/state
   - Price, gallons, cost, mile marker

6. Verify: map renders with dark tiles on page load

7. Commit: "feat: add interactive Leaflet map with dark tiles and custom markers"

---

## Task 12: Frontend — Trip Summary and Results Panel

**Files:**
- Modify: `api/templates/api/index.html`
- Modify: `api/static/api/css/style.css`

**Steps:**

1. Add Trip Summary panel (right side, 40% width):
   - Distance, duration, fuel stops count
   - Total fuel cost (large green number)
   - Total gallons, average price
   - Estimated savings card

2. Add Journey Timeline strip (horizontal, below map):
   - Start dot → fuel stop icons → End dot
   - Connected by line with proportional spacing
   - Each stop shows: city, mile, price, cost

3. Add Breakdown Table:
   - Columns: #, Station, Location, $/gal, Gallons, Cost, Fuel Left
   - Price color coding (green < avg, yellow = avg, red > avg)
   - Fuel level mini-bar in last column
   - Bold total row at bottom

4. Style all components with dark theme, card borders, proper spacing

5. Commit: "feat: add trip summary, journey timeline, and breakdown table UI"

---

## Task 13: Frontend — JavaScript App Logic and Interactivity

**Files:**
- Create: `api/static/api/js/app.js`
- Create: `api/static/api/js/chart.js`
- Modify: `api/templates/api/index.html`

**Steps:**

1. Create `app.js`:
```javascript
// Main application logic
// handleSearch() — called on form submit
//   1. Validate inputs
//   2. Show loading state (spinner, progress messages)
//   3. fetch('/api/route/?start=...&end=...')
//   4. On success: call renderResults(data)
//   5. On error: show error banner
//
// renderResults(data) —
//   1. Call map.drawRoute(data.route.geometry)
//   2. Call map.addFuelStopMarkers(data.fuel_stops)
//   3. Populate summary panel with data.summary
//   4. Build journey timeline from data.fuel_stops
//   5. Build breakdown table from data.fuel_stops
//   6. Call chart.drawFuelGauge(data)
//
// Interactive behaviors:
//   - Click table row → map.panToStop(stop)
//   - Click timeline stop → map.panToStop(stop) + highlight table row
//   - Hover table row → map marker pulse
```

2. Create `chart.js`:
```javascript
// Fuel gauge SVG chart
// drawFuelGauge(data) —
//   - SVG line chart: x-axis = distance, y-axis = fuel level
//   - Line decreases linearly between stops (1 gal per 10 miles)
//   - Spikes up at each fuel stop (refuel amount)
//   - Red zone below 5 gallons
//   - Green zone above 25 gallons
//   - Tooltip on hover with exact values
```

3. Add loading state UI:
   - Button changes to "Calculating..." with spinner
   - Progress steps: "Route found" → "Analyzing stations" → "Optimizing stops"

4. Add error state UI:
   - Red/amber banner with error message
   - Example inputs shown below error

5. Wire up all interactive behaviors (click, hover between map/table/timeline)

6. Commit: "feat: add app logic, fuel gauge chart, and interactive behaviors"

---

## Task 14: Frontend — Static Files Config and Verification

**Note:** IndexView and URL routing were already set up in Task 8.

**Files:**
- Modify: `spotter/settings.py`

**Steps:**

1. Ensure `settings.py` has static files config:
```python
STATIC_URL = 'static/'
STATICFILES_DIRS = []  # Django finds static/ dirs in each app automatically
```

2. Ensure `TEMPLATES` config has `APP_DIRS: True` (default from django-admin)

3. Run `python manage.py collectstatic --noinput` (optional for dev)

4. Verify: `python manage.py runserver` → http://localhost:8000 shows full UI with:
   - Dark themed page
   - Map renders with dark tiles
   - Search form is functional
   - Static CSS/JS files load (check browser devtools network tab)

5. Commit: "feat: configure static files and verify frontend rendering"

---

## Task 15: Frontend — Responsive Design and Polish

**Files:**
- Modify: `api/static/api/css/style.css`
- Modify: `api/templates/api/index.html`

**Steps:**

1. Add responsive breakpoints:
   - Desktop (>1024px): 60/40 map/summary side by side
   - Tablet (768-1024px): map full width, summary below
   - Mobile (<768px): everything stacked, table becomes card layout

2. Add mobile card layout for breakdown table:
   - Each stop becomes a bordered card
   - Station name, location, price, gallons, cost in stacked layout

3. Polish animations:
   - Fade-in for results sections
   - Smooth scroll to results after search
   - Number count-up animation for total cost

4. Final visual QA:
   - Check all colors match dark theme palette
   - Verify text contrast meets accessibility standards
   - Test map zoom/pan on all screen sizes

5. Commit: "feat: add responsive design and UI polish"

---

## Task 16: Integration Testing and End-to-End Verification

**Files:**
- Create: `api/tests/test_integration.py`

**Steps:**

1. Write integration test (requires ORS API key and imported stations):
```python
@skipUnless(os.environ.get('RUN_INTEGRATION'), "Set RUN_INTEGRATION=1")
class IntegrationTest(TestCase):
    def test_nyc_to_chicago(self):
        """Shorter route for faster testing."""
        response = self.client.get('/api/route/?start=New+York,NY&end=Chicago,IL')
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertGreater(data['route']['distance_miles'], 700)
        self.assertGreater(data['summary']['total_fuel_stops'], 0)
        self.assertGreater(data['summary']['total_fuel_cost'], 0)
```

2. Run full test suite: `python manage.py test api`

3. Manual end-to-end test:
```bash
python manage.py runserver
# Open http://localhost:8000
# Type "New York, NY" and "Chicago, IL"
# Click "Find Optimal Route"
# Verify: map shows route, markers appear, summary populates, table fills
```

4. Verify API response matches PRD format via curl

5. Commit: "test: add integration tests for route API"

---

## Task 17: Final Documentation (README)

**Files:**
- Create: `README.md`

**Steps:**

1. Write README with:
   - Project description and screenshots
   - Setup instructions (venv, pip install, .env, import_stations, runserver)
   - API usage examples with curl
   - Frontend usage guide
   - Sample response
   - Tech stack summary

2. Run full test suite one final time

3. Verify .gitignore covers everything sensitive

4. Commit: "docs: add README with setup and usage instructions"

---

## Execution Order & Dependencies

```
BACKEND:
Task 1 (Setup) → Task 2 (Utils) → Task 3 (Model) → Task 4 (Import)
                                                          ↓
Task 5 (Routing) → Task 6 (StationFinder) → Task 7 (Optimizer) → Task 8 (API View)
                                                                        ↓
FRONTEND:                                                               ↓
Task 10 (Base Template) → Task 11 (Map) → Task 12 (Summary/Table) → Task 13 (App Logic)
                                                                        ↓
Task 14 (Django View) → Task 15 (Responsive) → Task 16 (Integration Tests) → Task 17 (README)
```

Tasks 2, 3 can run in parallel after Task 1.
Tasks 5, 6, 7 are sequential (each depends on the previous).
Task 8 depends on 5, 6, 7 all being complete.
Tasks 10-15 (frontend) can start after Task 8 is done.
Task 4 (import) can run in parallel with 5-7 but must complete before Task 16.

---

## Estimated Commit History

```
1.  feat: initial Django project setup with dependencies
2.  feat: add geo utility functions with haversine and route distance calculations
3.  feat: add FuelStation model with indexes
4.  feat: add import_stations management command with geocoding
5.  feat: add RoutingService with ORS Directions API integration
6.  feat: add StationFinder service for spatial station queries
7.  feat: add FuelOptimizer service with greedy look-ahead algorithm
8.  feat: add RouteView API endpoint with full pipeline
9.  feat: add base template with dark theme and search bar UI
10. feat: add interactive Leaflet map with dark tiles and custom markers
11. feat: add trip summary, journey timeline, and breakdown table UI
12. feat: add app logic, fuel gauge chart, and interactive behaviors
13. feat: wire up frontend homepage view and URL routing
14. feat: add responsive design and UI polish
15. test: add integration tests for route API
16. docs: add README with setup and usage instructions
```

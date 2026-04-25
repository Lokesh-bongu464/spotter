# Architecture Document
# Fuel Route Optimizer API — "Spotter"

**Version:** 1.0
**Date:** 2026-04-25

---

## 1. High-Level Architecture

```
Client (Postman/curl/browser/frontend)
    |
    | GET /api/route/?start=...&end=...
    v
+---------------------------+
|     Django Application     |
|                           |
|  +---------------------+  |
|  |   RouteView (API)   |  |  <-- Entry point: validates input
|  +---------------------+  |
|           |                |
|  +---------------------+  |
|  | GeocodingService    |  |  <-- Converts "City, ST" → (lat, lng) via ORS Geocoding
|  +---------------------+  |
|           |                |
|  +---------------------+  |
|  |  RoutingService     |  |  <-- Calls ORS Directions API (1 routing call)
|  +---------------------+  |
|           |                |
|  +---------------------+  |
|  |  StationFinder      |  |  <-- Queries DB, finds stations near route corridor
|  +---------------------+  |
|           |                |
|  +---------------------+  |
|  |  FuelOptimizer      |  |  <-- Greedy algorithm: picks cheapest stops
|  +---------------------+  |
|                           |
|  +---------------------+  |
|  |   SQLite Database   |  |  <-- FuelStation model with lat/lng
|  +---------------------+  |
+---------------------------+
           |
           | 3 ORS calls per request:
           |   2x Geocoding (start/end)
           |   1x Directions (THE routing call)
           v
  +-------------------+
  | OpenRouteService   |
  | (Geocoding +       |
  |  Directions APIs)  |
  +-------------------+
```

---

## 2. Project Structure

```
spotter/
|-- manage.py
|-- requirements.txt
|-- .env                          # ORS API key (not committed)
|-- .env.example                  # Template for .env
|-- .gitignore
|-- docs/
|   |-- PRD.md
|   |-- ARCHITECTURE.md
|   |-- plans/
|       |-- 2026-04-25-implementation-plan.md
|-- data/
|   |-- fuel-prices-for-be-assessment.csv   # Source CSV (copied here)
|-- spotter/                      # Django project config
|   |-- __init__.py
|   |-- settings.py
|   |-- urls.py
|   |-- wsgi.py
|   |-- asgi.py
|-- api/                          # Main Django app
|   |-- __init__.py
|   |-- models.py                 # FuelStation model
|   |-- views.py                  # RouteView API + IndexView frontend
|   |-- urls.py                   # App URL routing
|   |-- admin.py                  # Admin registration
|   |-- apps.py                   # App config
|   |-- management/
|   |   |-- __init__.py
|   |   |-- commands/
|   |       |-- __init__.py
|   |       |-- import_stations.py    # CSV import + geocoding command
|   |-- services/
|   |   |-- __init__.py
|   |   |-- routing.py            # RoutingService — ORS Directions API only
|   |   |-- station_finder.py     # StationFinder — spatial queries on DB
|   |   |-- fuel_optimizer.py     # FuelOptimizer — greedy algorithm
|   |   |-- geocoding.py          # GeocodingService — ORS geocoding (per-request) + Nominatim (import)
|   |-- utils/
|   |   |-- __init__.py
|   |   |-- geo.py                # Haversine distance, route distance, etc.
|   |   |-- constants.py          # Vehicle constants, US states list
|   |-- templates/
|   |   |-- api/
|   |       |-- base.html         # Base template (head, nav, footer, CDN imports)
|   |       |-- index.html        # Main SPA page (extends base)
|   |-- static/
|   |   |-- api/
|   |       |-- css/
|   |       |   |-- style.css     # All styles (dark theme, responsive)
|   |       |-- js/
|   |       |   |-- app.js        # Main app logic (fetch, render, interactions)
|   |       |   |-- map.js        # Leaflet map init, markers, popups, route drawing
|   |       |   |-- chart.js      # Fuel gauge SVG chart
|   |       |-- img/
|   |           |-- marker-*.svg  # Custom map marker icons
|   |-- tests/
|       |-- __init__.py
|       |-- test_models.py
|       |-- test_views.py
|       |-- test_fuel_optimizer.py
|       |-- test_station_finder.py
|       |-- test_geo_utils.py
|       |-- test_integration.py
```

---

## 3. Data Model

### 3.1 FuelStation

```python
class FuelStation(models.Model):
    opis_id       = models.IntegerField(db_index=True)           # OPIS Truckstop ID
    name          = models.CharField(max_length=255)              # Truckstop Name
    address       = models.CharField(max_length=500)              # Address
    city          = models.CharField(max_length=100, db_index=True)
    state         = models.CharField(max_length=2, db_index=True)
    rack_id       = models.IntegerField()                         # Rack ID
    retail_price  = models.FloatField()                           # $/gallon
    latitude      = models.FloatField(null=True, db_index=True)
    longitude     = models.FloatField(null=True, db_index=True)

    class Meta:
        indexes = [
            models.Index(fields=['latitude', 'longitude']),
            models.Index(fields=['state']),
        ]
```

### 3.2 Data Import Pipeline

```
CSV File
   |
   v
[Read CSV with csv.DictReader]
   |
   v
[Filter: Remove Canadian provinces (AB, BC, MB, NB, NS, ON, QC, SK, YT)]
   |
   v
[Deduplicate: Group by OPIS Truckstop ID, keep row with LOWEST retail_price]
   |
   v
[Geocode: For each unique (city, state) pair, call Nominatim → get (lat, lng)]
   |
   v
[Cache geocode results in a dict: {(city, state): (lat, lng)}]
   |
   v
[Bulk create FuelStation records with coordinates]
   |
   v
[Print summary: X stations imported, Y geocoding failures]
```

---

## 4. Service Layer — Detailed Design

### 4.1 RoutingService (`services/routing.py`)

**Responsibility:** Call OpenRouteService Directions API, return route data. Does NOT handle geocoding — that is GeocodingService's job.

```
Input:  start_coords (lat, lng), end_coords (lat, lng)
Output: {
    "distance_miles": float,
    "duration_hours": float,
    "geometry": [(lng, lat), ...]   # GeoJSON coordinate array from ORS
}
```

**How it works:**
1. Call ORS Directions API: `POST /v2/directions/driving-car`
   - Send start/end as coordinates
   - Request geometry in GeoJSON format
2. Parse response: extract distance (meters → miles), duration (seconds → hours), geometry
3. Return structured dict

**ORS API call format:**
```
POST https://api.openrouteservice.org/v2/directions/driving-car/geojson
Headers: Authorization: <API_KEY>
Body: {
    "coordinates": [[start_lng, start_lat], [end_lng, end_lat]]
}
```

### 4.2 GeocodingService (`services/geocoding.py`)

**Responsibility:** Convert location names to coordinates. Supports two modes.

**Mode 1 — Per-request geocoding (start/end locations):** Uses ORS Geocoding API (fast, requires API key)
```
GET https://api.openrouteservice.org/geocode/search?api_key=YOUR_KEY&text=New+York,+NY&boundary.country=US
```
Returns `features[0].geometry.coordinates` → `[lng, lat]`

**Mode 2 — Batch geocoding during import (fuel stations):** Uses Nominatim via geopy (free, no key, 1 req/sec rate limit)
```python
geolocator = Nominatim(user_agent="spotter-fuel-app")
location = geolocator.geocode("Big Cabin, Oklahoma, United States")
# → location.latitude, location.longitude
```

**Why two modes:** ORS geocoding is fast but rate-limited (1,000/day). Nominatim is free/unlimited but slow (1 req/sec). Per-request uses ORS for speed. Batch import uses Nominatim to avoid burning ORS quota.

### 4.3 StationFinder (`services/station_finder.py`)

**Responsibility:** Find fuel stations near the route corridor.

```
Input:  route_geometry [(lng, lat), ...], corridor_width_miles (default: 10)
Output: [FuelStation, ...] sorted by distance_along_route
```

**How it works:**
1. Sample the route geometry at regular intervals (every ~10 miles)
2. For each sample point, calculate a bounding box (corridor_width_miles)
3. Query DB for stations within the bounding box using lat/lng range filters
4. For each candidate station, calculate exact Haversine distance to nearest route point
5. Filter stations within corridor_width_miles of the route
6. Calculate each station's "distance along route" (cumulative distance from start to its nearest route point)
7. Sort by distance_along_route
8. Deduplicate (if same station matched from multiple sample points)

**Optimization — Bounding Box Pre-filter:**
Instead of checking all 6,738 stations against every route point, we:
1. Compute the overall bounding box of the route (min/max lat/lng + corridor buffer)
2. Query ONLY stations within this bounding box (one DB query)
3. Then do fine-grained Haversine filtering in Python

This keeps DB queries to ONE and avoids N*M distance calculations.

### 4.4 FuelOptimizer (`services/fuel_optimizer.py`)

**Responsibility:** Given sorted stations along route, determine optimal stops and gallons.

```
Input:
  - stations: [{name, price, distance_along_route, ...}, ...]
  - total_distance: float (miles)
  - max_range: 500 miles
  - mpg: 10 miles/gallon
  - tank_capacity: 50 gallons

Output: [
    {station, gallons_to_fill, cost, remaining_range_on_arrival},
    ...
]
```

**Algorithm — Greedy Look-Ahead:**

```
current_fuel = 500 miles (full tank)
current_position = 0 miles
stops = []

while current_position + current_fuel < total_distance:
    # Find all stations we can reach
    reachable = [s for s in stations
                 if current_position < s.distance <= current_position + current_fuel]

    if not reachable:
        # Widen corridor and retry, or error
        raise NoStationsError

    # Strategy: Find the cheapest station among reachable
    # But also consider: can we reach an even cheaper station if we stop
    # at an intermediate station just to get enough fuel?

    # Simple greedy: go to the cheapest reachable station
    best = min(reachable, key=lambda s: s.price)

    # Calculate fuel used to get there
    distance_to_stop = best.distance - current_position
    fuel_used = distance_to_stop  # miles (1 mile = 1 mile of fuel range)
    remaining_fuel = current_fuel - fuel_used

    # Decide how much to fill:
    # Look ahead from this station — is there a cheaper station within 500 miles?
    future_stations = [s for s in stations
                       if best.distance < s.distance <= best.distance + 500]
    cheaper_ahead = [s for s in future_stations if s.price < best.price]

    if cheaper_ahead:
        # Fill just enough to reach the cheapest future station
        next_cheap = min(cheaper_ahead, key=lambda s: s.price)
        distance_to_next = next_cheap.distance - best.distance
        fuel_needed_miles = distance_to_next - remaining_fuel  # additional miles of range needed
        gallons = max(0, fuel_needed_miles / 10)  # convert miles to gallons (10 mpg)
        # Don't overfill past tank capacity
        current_gallons_in_tank = remaining_fuel / 10
        gallons = min(gallons, 50 - current_gallons_in_tank)
    else:
        # No cheaper station ahead — fill up full tank
        current_gallons_in_tank = remaining_fuel / 10
        gallons = 50 - current_gallons_in_tank  # fill to max capacity

    # Also ensure we have enough fuel to reach destination if it's within range
    distance_to_end = total_distance - best.distance
    if distance_to_end <= 500:
        fuel_to_end = distance_to_end
        gallons_needed = max(0, (fuel_to_end - remaining_fuel) / 10)
        gallons = max(gallons_needed, gallons) if gallons > 0 else gallons_needed

    cost = gallons * best.price

    stops.append({
        station: best,
        gallons: round(gallons, 2),
        cost: round(cost, 2),
        remaining_range_on_arrival: remaining_fuel
    })

    # Update state
    current_position = best.distance
    current_fuel = remaining_fuel + (gallons * 10)  # gallons * mpg = miles

return stops
```

---

## 5. Request Flow — End to End

```
1. Client sends: GET /api/route/?start=New York, NY&end=Los Angeles, CA

2. RouteView (views.py):
   a. Validate: both params present
   b. Call GeocodingService.geocode(start) → (40.71, -74.01)   [ORS Geocoding — call 1]
   c. Call GeocodingService.geocode(end) → (34.05, -118.24)    [ORS Geocoding — call 2]

3. RoutingService.get_route(start_coords, end_coords):
   a. POST to ORS Directions API                                [ORS Directions — call 3, the ROUTING call]
   b. Parse GeoJSON response → route geometry (coordinate array), distance, duration
   c. Return route dict

4. StationFinder.find_stations_along_route(route_geometry):
   a. Compute route bounding box + buffer
   b. Query DB: SELECT * FROM stations WHERE lat BETWEEN ... AND lng BETWEEN ...
   c. Filter by Haversine distance to route (within 10 miles)
   d. Calculate distance_along_route for each station
   e. Sort by distance_along_route
   f. Return station list

5. FuelOptimizer.optimize(stations, total_distance):
   a. Run greedy look-ahead algorithm
   b. Return list of stops with gallons and cost

6. ResponseBuilder:
   a. Assemble route + stops + summary
   b. Return JSON response
```

---

## 6. Utility Functions (`utils/geo.py`)

### 6.1 Haversine Distance
```python
def haversine(lat1, lon1, lat2, lon2) -> float:
    """Returns distance in miles between two coordinates."""
```

### 6.2 Point-to-Line Distance
```python
def point_to_route_distance(point, route_coords) -> float:
    """Returns minimum distance in miles from a point to any segment of the route."""
```

### 6.3 Distance Along Route
```python
def distance_along_route(point, route_coords) -> float:
    """Returns cumulative distance in miles from route start to the nearest point on route."""
```

### 6.4 Note on Route Geometry
ORS Directions API with the `/geojson` endpoint returns coordinates as a plain GeoJSON array `[[lng, lat], ...]`, NOT as an encoded polyline. No polyline decoder is needed.

---

## 7. Constants (`utils/constants.py`)

```python
# Vehicle
MAX_RANGE_MILES = 500
MPG = 10
TANK_CAPACITY_GALLONS = 50

# Route search
DEFAULT_CORRIDOR_MILES = 10
MAX_CORRIDOR_MILES = 50

# US States (2-letter codes)
US_STATES = {
    'AL', 'AK', 'AZ', 'AR', 'CA', 'CO', 'CT', 'DE', 'DC', 'FL',
    'GA', 'HI', 'ID', 'IL', 'IN', 'IA', 'KS', 'KY', 'LA', 'ME',
    'MD', 'MA', 'MI', 'MN', 'MS', 'MO', 'MT', 'NE', 'NV', 'NH',
    'NJ', 'NM', 'NY', 'NC', 'ND', 'OH', 'OK', 'OR', 'PA', 'RI',
    'SC', 'SD', 'TN', 'TX', 'UT', 'VT', 'VA', 'WA', 'WV', 'WI', 'WY'
}

# Canadian provinces to filter out
CANADIAN_PROVINCES = {'AB', 'BC', 'MB', 'NB', 'NL', 'NS', 'NT', 'NU', 'ON', 'PE', 'QC', 'SK', 'YT'}
```

---

## 8. Dependencies

```
django>=5.2
djangorestframework>=3.15
requests>=2.32
python-decouple>=3.8
geopy>=2.4
```

| Package | Purpose |
|---------|---------|
| django | Web framework |
| djangorestframework | REST API serialization and views |
| requests | HTTP client for ORS API calls |
| python-decouple | Read .env file for API keys |
| geopy | Nominatim geocoding during station import |

---

## 9. Environment Variables

```
# .env
ORS_API_KEY=your_openrouteservice_api_key_here
DEBUG=True
SECRET_KEY=your-django-secret-key
```

---

## 10. Performance Considerations

| Concern | Solution |
|---------|----------|
| 6,738 stations in DB | Bounding box pre-filter reduces to ~50-200 stations per query |
| Haversine on every station | Only computed for bounding-box filtered stations |
| Route geometry can have 1000s of points | Sample every Nth point for corridor matching |
| ORS API latency | 3 calls total (~1-2s): 2 geocoding + 1 directions, rest is local computation |
| Geocoding 3,898 city/state pairs | One-time import, cached in DB, not per-request |

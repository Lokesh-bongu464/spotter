# Spotter - Fuel Route Optimizer API

A Django REST API that calculates the most cost-effective fueling strategy for trucks traveling between two US locations. Returns optimized fuel stops with real prices from 6,700+ truck stops, displayed on an interactive map.

## Features

- **Optimal fuel stops** - Greedy look-ahead algorithm finds the cheapest stations along your route
- **Real fuel prices** - 6,626 US truck stops across 48 states with actual retail prices (OPIS data)
- **Custom vehicle config** - Driver inputs their truck's MPG and tank capacity for accurate results
- **City autocomplete** - Type-ahead search from 3,800+ cities with fuel stations
- **Interactive map** - Dark/Light/Satellite map views with Leaflet.js showing route and stops
- **Minimal API calls** - Only 3 external API calls per request (2 geocoding + 1 routing)
- **Fast** - Sub-5-second response times with spatial bounding box queries

## Quick Start

### 1. Clone and install

```bash
cd spotter
python -m venv venv
source venv/bin/activate  # or venv\Scripts\activate on Windows
pip install -r requirements.txt
```

### 2. Configure environment

```bash
cp .env.example .env
# Edit .env and add your ORS API key
```

Get a free API key at https://openrouteservice.org/dev/#/signup

### 3. Setup database and import stations

```bash
python manage.py migrate
python manage.py import_stations
```

### 4. Run the server

```bash
python manage.py runserver
```

- **Dashboard:** http://localhost:8000/
- **API:** http://localhost:8000/api/route/?start=New+York,+NY&end=Los+Angeles,+CA

## API Endpoints

### Route Optimization

```
GET /api/route/?start={location}&end={location}&mpg={mpg}&tank_capacity={gallons}
```

| Parameter     | Type   | Required | Default | Example         |
|---------------|--------|----------|---------|-----------------|
| start         | string | Yes      | -       | New York, NY    |
| end           | string | Yes      | -       | Los Angeles, CA |
| mpg           | float  | No       | 10      | 8               |
| tank_capacity | float  | No       | 50      | 100             |

### City Autocomplete

```
GET /api/cities/?q={query}
```

Returns matching city names for type-ahead search.

### Example Response

```json
{
  "start": "New York, NY",
  "end": "Los Angeles, CA",
  "route": {
    "distance_miles": 2797.2,
    "duration_hours": 40.2,
    "geometry": [[lng, lat], ...]
  },
  "vehicle": {
    "mpg": 10,
    "tank_capacity_gallons": 50,
    "max_range_miles": 500
  },
  "fuel_stops": [
    {
      "stop_number": 1,
      "station_name": "SHEETZ #639",
      "address": "123 Main St",
      "city": "Youngstown",
      "state": "OH",
      "price_per_gallon": 3.059,
      "gallons_to_fill": 35.5,
      "cost": 108.59,
      "location": {"latitude": 41.1, "longitude": -80.6},
      "distance_from_start_miles": 396.9,
      "remaining_range_on_arrival_miles": 106.6
    }
  ],
  "summary": {
    "total_fuel_stops": 14,
    "total_fuel_cost": 699.70,
    "total_gallons": 229.72,
    "average_price_per_gallon": 3.046
  }
}
```

## Default Vehicle Constraints

| Parameter       | Default   | Configurable |
|----------------|-----------|--------------|
| Max range       | 500 miles | Yes (mpg x tank) |
| Fuel efficiency | 10 mpg    | Yes (1-100)  |
| Tank capacity   | 50 gal    | Yes (5-500)  |
| Starting fuel   | Full tank | -            |

## Tech Stack

- **Backend:** Django 6.0 / Django REST Framework
- **Database:** SQLite
- **Routing API:** OpenRouteService (free tier, 3 calls per request)
- **Frontend:** Vanilla JS + Leaflet.js (Dark/Light/Satellite map tiles)
- **Geocoding:** ORS (per-request) + Photon (batch station import)

## Running Tests

```bash
# Unit tests (73 tests)
python manage.py test api.tests -v 2

# End-to-end test (hits live server + real APIs)
python test_e2e.py
```

## Project Structure

```
spotter/
├── api/
│   ├── models.py              # FuelStation model
│   ├── views.py               # RouteView, CitySuggestView, IndexView
│   ├── urls.py                # URL routing
│   ├── services/
│   │   ├── geocoding.py       # ORS geocoding
│   │   ├── routing.py         # ORS directions
│   │   ├── station_finder.py  # Spatial station search
│   │   └── fuel_optimizer.py  # Greedy fuel optimization
│   ├── utils/
│   │   ├── constants.py       # Vehicle/route constants
│   │   └── geo.py             # Haversine, bounding box math
│   ├── management/commands/
│   │   └── import_stations.py # CSV import + geocoding
│   ├── templates/api/         # Django templates
│   ├── static/api/            # CSS, JS
│   └── tests/                 # 73 unit/integration tests
├── data/                      # Fuel prices CSV
├── spotter/                   # Django project config
├── test_e2e.py                # End-to-end smoke test
├── requirements.txt
└── .env.example
```

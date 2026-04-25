# Product Requirements Document (PRD)
# Fuel Route Optimizer API — "Spotter"

**Version:** 1.0
**Date:** 2026-04-25
**Author:** Lokesh
**Status:** Approved for Implementation

---

## 1. Overview

### 1.1 What We Are Building
A Django REST API that calculates the most cost-effective fueling strategy for a truck traveling between two locations in the USA. Given a start and end point, the API returns:
- The driving route
- Optimal fuel stops along the route (cheapest stations)
- Total fuel cost for the trip

### 1.2 Why We Are Building It
Fuel prices vary significantly across US truck stops ($2.69 to $6.40 per gallon in our dataset). A driver making a 2,800-mile trip could save $200+ by strategically choosing where to refuel. This API automates that decision.

### 1.3 Success Criteria
- API accepts start/end locations and returns optimized fuel plan
- Response time < 5 seconds per request
- Makes exactly ONE routing API call per request (ORS Directions); 2 additional geocoding calls are separate
- Correctly ensures the vehicle never runs out of fuel (500-mile max range)
- Total fuel cost calculation is accurate (distance / 10 mpg * price)

---

## 2. Vehicle Constraints (Fixed)

| Parameter | Value |
|-----------|-------|
| Maximum range (full tank) | 500 miles |
| Fuel efficiency | 10 miles per gallon |
| Tank capacity | 50 gallons |
| Starting fuel | Full tank (50 gallons / 500 miles) |

---

## 3. Data Source

### 3.1 Fuel Prices CSV
- **File:** `fuel-prices-for-be-assessment.csv`
- **Records:** 8,151 rows
- **Unique stations:** 6,738 (by OPIS Truckstop ID)
- **Unique city/state pairs:** 3,898

### 3.2 CSV Schema

| Column | Type | Example |
|--------|------|---------|
| OPIS Truckstop ID | Integer | 7 |
| Truckstop Name | String | WOODSHED OF BIG CABIN |
| Address | String | I-44, EXIT 283 & US-69 |
| City | String | Big Cabin |
| State | String (2-letter) | OK |
| Rack ID | Integer | 307 |
| Retail Price | Float ($/gallon) | 3.00733333 |

### 3.3 Data Rules
- **Duplicates:** Some stations appear multiple times with different prices. Use the **lowest price** per station (OPIS Truckstop ID).
- **Canadian stations:** States like AB, BC, MB, NB, NS, ON, QC, SK, YT are Canadian provinces. **Filter these out** — only US states allowed.
- **US states expected (50 + DC):** AL, AK, AZ, AR, CA, CO, CT, DE, DC, FL, GA, HI, ID, IL, IN, IA, KS, KY, LA, ME, MD, MA, MI, MN, MS, MO, MT, NE, NV, NH, NJ, NM, NY, NC, ND, OH, OK, OR, PA, RI, SC, SD, TN, TX, UT, VT, VA, WA, WV, WI, WY

---

## 4. External API

### 4.1 Chosen API: OpenRouteService (ORS)
- **Website:** https://openrouteservice.org
- **Cost:** Free tier — 2,000 requests/day
- **API Key:** Required (free signup)
- **Why ORS:** Free, reliable, returns route geometry in one call, supports geocoding

### 4.2 API Calls Per Request

| Purpose | API Endpoint | Calls | Is "routing API"? |
|---------|-------------|-------|--------------------|
| Geocode start location | ORS Geocoding (`/geocode/search`) | 1 | No (geocoding) |
| Geocode end location | ORS Geocoding (`/geocode/search`) | 1 | No (geocoding) |
| Get driving route | ORS Directions (`/v2/directions/driving-car/geojson`) | **1** | **Yes** |
| **Total per request** | | **3** | **1 routing call** |

**Important:** The ORS Directions API requires coordinates `[lng, lat]`, NOT location names. Geocoding (converting "New York, NY" → coordinates) is a separate step using ORS Geocoding endpoint. The task requirement says "one call to the map/route API is ideal" — the Directions call IS the routing call, and it's exactly 1. Geocoding calls are separate from routing.

**ORS Free Tier Limits:**
- Directions: 2,000 requests/day
- Geocoding: 1,000 requests/day
- At 3 ORS calls per user request, supports ~333 requests/day

### 4.3 Station Geocoding During Import (One-Time Setup)
- **Nominatim (OpenStreetMap):** Free, 1 request/second, no API key needed
- Used to geocode unique city/state pairs (~3,898) during the one-time data import via `import_stations` management command
- This is a setup step, not a per-request cost
- Takes ~65 minutes for full import (can be interrupted and resumed)

### 4.4 ORS API Key Setup
1. Go to https://openrouteservice.org/dev/#/signup
2. Create a free account
3. Generate an API token (free plan)
4. Add to `.env` file as `ORS_API_KEY=your_token_here`

---

## 5. API Specification

### 5.1 Endpoint

```
GET /api/route/
```

### 5.2 Request Parameters

| Parameter | Type | Required | Example | Description |
|-----------|------|----------|---------|-------------|
| start | string | Yes | "New York, NY" | Starting location (city, state or address) |
| end | string | Yes | "Los Angeles, CA" | Ending location (city, state or address) |

### 5.3 Response (200 OK)

```json
{
  "start": "New York, NY",
  "end": "Los Angeles, CA",
  "route": {
    "distance_miles": 2790.5,
    "duration_hours": 40.2,
    "geometry": [[lng, lat], [lng, lat], ...]
  },
  "fuel_stops": [
    {
      "stop_number": 1,
      "station_name": "Shenandoah Truck Center",
      "address": "I-81, EXIT 273 & SR-703/SR-292",
      "city": "Mount Jackson",
      "state": "VA",
      "price_per_gallon": 2.899,
      "gallons_to_fill": 45.0,
      "cost": 130.46,
      "location": {
        "latitude": 38.746,
        "longitude": -78.636
      },
      "distance_from_start_miles": 290.5,
      "remaining_range_on_arrival_miles": 209.5
    }
  ],
  "summary": {
    "total_fuel_stops": 5,
    "total_fuel_cost": 858.50,
    "total_gallons": 280.0,
    "average_price_per_gallon": 3.07
  }
}
```

### 5.4 Error Responses

| Status | Condition | Response |
|--------|-----------|----------|
| 400 | Missing start or end parameter | `{"error": "Both 'start' and 'end' parameters are required"}` |
| 400 | Locations not in USA | `{"error": "Locations must be within the United States"}` |
| 404 | No route found | `{"error": "No route found between the given locations"}` |
| 404 | No fuel stations along route | `{"error": "No fuel stations found along this route"}` |
| 500 | ORS API failure | `{"error": "Routing service temporarily unavailable"}` |
| 503 | ORS rate limit exceeded | `{"error": "Routing service rate limit exceeded, try again later"}` |

---

## 6. Algorithm: Optimal Fuel Stop Selection

### 6.1 Strategy: Greedy Look-Ahead

The algorithm finds the cheapest fueling plan that ensures the vehicle never runs out of fuel.

### 6.2 Steps

```
1. Start at mile 0 with full tank (500 miles range)
2. Find all fuel stations within 10-mile corridor of the route
3. Calculate each station's position along the route (distance from start)
4. Sort stations by distance from start

5. At current position with current range:
   a. Find all reachable stations (within current fuel range)
   b. If no reachable station exists before range runs out → ERROR (route impossible)
   c. Among reachable stations, find the cheapest one
   d. But also check: can we SKIP this station and reach an even cheaper one?
      - Look ahead up to 500 miles from each candidate
      - If a cheaper station exists within reach, skip the expensive ones
   e. Stop at the optimal station
   f. Calculate gallons needed: enough to reach the next planned stop (or destination)
      - At cheap stations (below average price of nearby stations): fill up FULL
      - At expensive stations: fill just enough to reach the next cheaper station
   g. Update position and fuel level
   h. Repeat until destination is reached

6. Return the list of stops with gallons and cost at each
```

### 6.3 Edge Cases
- **Short trips (< 500 miles):** No fuel stop needed. Return empty fuel_stops array, total cost = $0.00 (vehicle starts with a full tank, no refueling required).
- **No stations in corridor:** Widen search corridor to 25 miles, then 50 miles.
- **Route impossible:** If gap between any two consecutive reachable stations > 500 miles, return error.
- **Multiple stations at same location:** Pick the cheapest one.

---

## 7. Management Commands

### 7.1 `import_stations`
```
python manage.py import_stations
```
- Reads CSV file
- Filters out Canadian stations
- Deduplicates by OPIS Truckstop ID (keeps lowest price)
- Geocodes unique city/state pairs using Nominatim
- Saves stations with coordinates to database
- Prints progress and summary

### 7.2 `geocode_stations`
```
python manage.py geocode_stations
```
- Re-geocodes stations that have NULL coordinates
- Useful for retrying failed geocoding attempts
- Respects Nominatim rate limits (1 req/sec)

---

## 8. Non-Functional Requirements

| Requirement | Target |
|-------------|--------|
| Response time | < 5 seconds |
| External API calls per request | 3 total (2 geocoding + 1 routing), only 1 routing call |
| Database | SQLite (no extra setup) |
| Python version | 3.12+ |
| Django version | 5.x (latest stable) |
| Deployment | Local development server |
| Authentication | None (open API) |
| Rate limiting | None (assessment scope) |

---

## 9. Out of Scope
- User authentication/authorization
- Real-time fuel price updates
- Multiple vehicle types
- Traffic-aware routing
- Toll cost calculation
- Rest stop recommendations
- Database other than SQLite

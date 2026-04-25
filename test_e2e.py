"""
End-to-End Smoke Test for Spotter Application.

Hits the LIVE running server, makes REAL API calls (ORS geocoding + routing),
and verifies the entire pipeline works: geocoding -> routing -> station finding
-> fuel optimization -> JSON response.

Usage:
    python test_e2e.py

Requires: Server running at http://localhost:8000 with stations imported.
"""

import sys
import requests

BASE_URL = "http://localhost:8000"
PASS = 0
FAIL = 0


def check(name, condition, detail=""):
    global PASS, FAIL
    if condition:
        PASS += 1
        print(f"  PASS  {name}")
    else:
        FAIL += 1
        print(f"  FAIL  {name}  {detail}")


def test_frontend():
    print("\n[1] FRONTEND — Dashboard loads")
    resp = requests.get(f"{BASE_URL}/")
    check("GET / returns 200", resp.status_code == 200)
    check("Page contains SPOTTER branding", "SPOTTER" in resp.text)
    check("Page includes Leaflet map library", "leaflet" in resp.text.lower())
    check("Page includes app.js", "app.js" in resp.text)
    check("Page includes map.js", "map.js" in resp.text)
    check("Page has start input", 'id="start-input"' in resp.text)
    check("Page has end input", 'id="end-input"' in resp.text)
    check("Page has search button", 'id="search-btn"' in resp.text)
    check("CSS loads", requests.get(f"{BASE_URL}/static/api/css/style.css").status_code == 200)
    check("JS loads", requests.get(f"{BASE_URL}/static/api/js/app.js").status_code == 200)


def test_api_validation():
    print("\n[2] API VALIDATION — Error handling")
    # Missing both params
    resp = requests.get(f"{BASE_URL}/api/route/")
    check("Missing params returns 400", resp.status_code == 400)
    check("Error message present", "error" in resp.json())

    # Missing end
    resp = requests.get(f"{BASE_URL}/api/route/?start=Dallas,+TX")
    check("Missing end returns 400", resp.status_code == 400)

    # Missing start
    resp = requests.get(f"{BASE_URL}/api/route/?end=Houston,+TX")
    check("Missing start returns 400", resp.status_code == 400)

    # Empty params
    resp = requests.get(f"{BASE_URL}/api/route/?start=&end=")
    check("Empty params returns 400", resp.status_code == 400)


def test_short_route():
    print("\n[3] SHORT ROUTE — Dallas to Houston (~240 mi, no fuel stops needed)")
    resp = requests.get(f"{BASE_URL}/api/route/?start=Dallas,+TX&end=Houston,+TX", timeout=30)
    check("Returns 200", resp.status_code == 200)

    data = resp.json()
    check("Has 'start' field", "start" in data)
    check("Has 'end' field", "end" in data)
    check("Has 'route' field", "route" in data)
    check("Has 'fuel_stops' field", "fuel_stops" in data)
    check("Has 'summary' field", "summary" in data)

    route = data["route"]
    check("Route has distance_miles", "distance_miles" in route)
    check("Route has duration_hours", "duration_hours" in route)
    check("Route has geometry", "geometry" in route)
    check("Distance is reasonable (100-400 mi)", 100 < route["distance_miles"] < 400,
          f"got {route['distance_miles']}")

    # Short trip = no fuel stops needed (starts with full 500mi tank)
    if route["distance_miles"] < 500:
        check("Short trip: 0 fuel stops", len(data["fuel_stops"]) == 0)
        check("Short trip: $0 total cost", data["summary"]["total_fuel_cost"] == 0.0)
        check("Short trip: 0 gallons", data["summary"]["total_gallons"] == 0.0)

    check("Geometry is non-empty array", len(route["geometry"]) > 10)
    check("Geometry coords are [lng, lat]",
          -130 < route["geometry"][0][0] < -60 and 24 < route["geometry"][0][1] < 50,
          f"first coord: {route['geometry'][0]}")


def test_long_route():
    print("\n[4] LONG ROUTE — New York to Los Angeles (~2800 mi, needs fuel stops)")
    resp = requests.get(f"{BASE_URL}/api/route/?start=New+York,+NY&end=Los+Angeles,+CA", timeout=30)
    check("Returns 200", resp.status_code == 200)

    data = resp.json()
    route = data["route"]
    stops = data["fuel_stops"]
    summary = data["summary"]

    # Route checks
    check("Distance > 2000 miles", route["distance_miles"] > 2000,
          f"got {route['distance_miles']}")
    check("Duration > 30 hours", route["duration_hours"] > 30,
          f"got {route['duration_hours']}")

    # Must have fuel stops for a 2800mi trip
    check("Has fuel stops", len(stops) > 0, f"got {len(stops)}")
    check("Multiple stops needed", len(stops) >= 4, f"got {len(stops)} stops")
    check("Summary matches stop count", summary["total_fuel_stops"] == len(stops))

    # Verify cost is reasonable: ~2800mi / 10mpg = 280gal, at $2.50-$4/gal = $700-$1120
    check("Total cost > $500", summary["total_fuel_cost"] > 500,
          f"got ${summary['total_fuel_cost']}")
    check("Total cost < $2000", summary["total_fuel_cost"] < 2000,
          f"got ${summary['total_fuel_cost']}")
    check("Total gallons > 200", summary["total_gallons"] > 200,
          f"got {summary['total_gallons']}")
    check("Avg price between $2 and $6", 2.0 < summary["average_price_per_gallon"] < 6.0,
          f"got ${summary['average_price_per_gallon']}")

    # Verify each stop structure and data integrity
    print("\n[5] FUEL STOP DATA INTEGRITY")
    prev_distance = 0
    for i, stop in enumerate(stops):
        prefix = f"Stop {stop['stop_number']}"

        # Required fields exist
        for field in ['stop_number', 'station_name', 'address', 'city', 'state',
                      'price_per_gallon', 'gallons_to_fill', 'cost', 'location',
                      'distance_from_start_miles', 'remaining_range_on_arrival_miles']:
            check(f"{prefix}: has '{field}'", field in stop)

        # Sequential stop numbers
        check(f"{prefix}: number is {i+1}", stop['stop_number'] == i + 1)

        # Station data makes sense
        check(f"{prefix}: name is non-empty", len(stop['station_name']) > 0)
        check(f"{prefix}: state is 2 chars", len(stop['state']) == 2)
        check(f"{prefix}: price > $0", stop['price_per_gallon'] > 0)
        check(f"{prefix}: price < $7", stop['price_per_gallon'] < 7.0,
              f"got ${stop['price_per_gallon']}")
        check(f"{prefix}: gallons > 0", stop['gallons_to_fill'] > 0)
        check(f"{prefix}: gallons <= 50 (tank max)", stop['gallons_to_fill'] <= 50.01)
        check(f"{prefix}: cost > $0", stop['cost'] > 0)

        # Cost = gallons * price
        expected_cost = round(stop['gallons_to_fill'] * stop['price_per_gallon'], 2)
        check(f"{prefix}: cost = gallons * price",
              abs(stop['cost'] - expected_cost) < 0.02,
              f"got ${stop['cost']}, expected ${expected_cost}")

        # Location has valid coordinates
        loc = stop['location']
        check(f"{prefix}: lat in US range (24-50)",
              24 < loc['latitude'] < 50, f"got {loc['latitude']}")
        check(f"{prefix}: lng in US range (-130 to -60)",
              -130 < loc['longitude'] < -60, f"got {loc['longitude']}")

        # Stops are ordered by distance from start
        check(f"{prefix}: distance increases", stop['distance_from_start_miles'] >= prev_distance,
              f"got {stop['distance_from_start_miles']} after {prev_distance}")
        prev_distance = stop['distance_from_start_miles']

        # Vehicle never runs empty (remaining range >= 0)
        check(f"{prefix}: remaining range >= 0",
              stop['remaining_range_on_arrival_miles'] >= 0,
              f"got {stop['remaining_range_on_arrival_miles']}")

    # Verify total cost matches sum
    cost_sum = round(sum(s['cost'] for s in stops), 2)
    check("Total cost = sum of stop costs",
          abs(summary['total_fuel_cost'] - cost_sum) < 0.05,
          f"summary={summary['total_fuel_cost']}, sum={cost_sum}")

    gallons_sum = round(sum(s['gallons_to_fill'] for s in stops), 2)
    check("Total gallons = sum of stop gallons",
          abs(summary['total_gallons'] - gallons_sum) < 0.05,
          f"summary={summary['total_gallons']}, sum={gallons_sum}")


def test_database():
    print("\n[6] DATABASE — Station data via admin")
    # Quick check: try fetching a short route that will use real DB stations
    resp = requests.get(f"{BASE_URL}/api/route/?start=Oklahoma+City,+OK&end=Tulsa,+OK", timeout=30)
    check("OK City to Tulsa returns 200", resp.status_code == 200,
          f"got {resp.status_code}: {resp.text[:100]}")
    if resp.status_code == 200:
        data = resp.json()
        check("Short OK route has geometry", len(data["route"]["geometry"]) > 5)


if __name__ == "__main__":
    print("=" * 60)
    print("  SPOTTER — End-to-End Application Test")
    print("=" * 60)

    # Check server is running
    try:
        requests.get(BASE_URL, timeout=5)
    except requests.ConnectionError:
        print(f"\nERROR: Server not running at {BASE_URL}")
        print("Start it with: python manage.py runserver")
        sys.exit(1)

    test_frontend()
    test_api_validation()
    test_short_route()
    test_long_route()
    test_database()

    print("\n" + "=" * 60)
    total = PASS + FAIL
    print(f"  RESULTS: {PASS}/{total} passed, {FAIL} failed")
    print("=" * 60)

    sys.exit(1 if FAIL > 0 else 0)

import math

from api.utils.constants import (
    MAX_RANGE_MILES as DEFAULT_MAX_RANGE,
    MPG as DEFAULT_MPG,
    TANK_CAPACITY_GALLONS as DEFAULT_TANK,
)


class FuelOptimizer:
    def optimize(self, stations, total_distance, mpg=None, tank_capacity=None):
        """Greedy look-ahead fuel optimization.
        stations: list of dicts with 'station', 'distance_along_route', 'price'.
        total_distance: total route distance in miles.
        mpg: miles per gallon (driver's truck). Defaults to 10.
        tank_capacity: tank size in gallons. Defaults to 50.
        Returns dict with stops, total_cost, total_gallons, avg_price."""

        mpg = mpg if mpg is not None else DEFAULT_MPG
        tank_capacity = tank_capacity if tank_capacity is not None else DEFAULT_TANK
        max_range = mpg * tank_capacity

        # Short trips — no fuel stop needed
        if total_distance <= max_range:
            return {
                'stops': [],
                'total_cost': 0.0,
                'total_gallons': 0.0,
                'avg_price': 0.0,
            }

        current_fuel = max_range  # miles of range (full tank)
        current_position = 0.0
        stops = []

        while current_position + current_fuel < total_distance:
            # Find all reachable stations
            reachable = [
                s for s in stations
                if current_position < s['distance_along_route'] <= current_position + current_fuel
            ]

            if not reachable:
                raise ValueError(
                    f"No fuel stations found within range. "
                    f"Your truck's max range is {max_range:.0f} miles "
                    f"({mpg} mpg × {tank_capacity} gal tank). "
                    f"The route may have a gap exceeding this range."
                )

            # Pick cheapest reachable station
            best = min(reachable, key=lambda s: s['price'])

            distance_to_stop = best['distance_along_route'] - current_position
            remaining_fuel = current_fuel - distance_to_stop

            # Look ahead: is there a cheaper station within range from this one?
            future_stations = [
                s for s in stations
                if best['distance_along_route'] < s['distance_along_route'] <= best['distance_along_route'] + max_range
            ]
            cheaper_ahead = [s for s in future_stations if s['price'] < best['price']]

            if cheaper_ahead:
                # Fill just enough to reach the cheaper station
                next_cheap = min(cheaper_ahead, key=lambda s: s['price'])
                distance_to_next = next_cheap['distance_along_route'] - best['distance_along_route']
                fuel_needed_miles = distance_to_next - remaining_fuel
                if fuel_needed_miles <= 0:
                    # Can already reach the cheaper station — skip this one
                    stations = [s for s in stations if s != best]
                    continue
                # Round up to ensure we can actually reach the cheaper station
                gallons = math.ceil(fuel_needed_miles / mpg * 100) / 100
                current_gallons_in_tank = remaining_fuel / mpg
                gallons = min(gallons, tank_capacity - current_gallons_in_tank)
            else:
                # No cheaper ahead — fill to full
                current_gallons_in_tank = remaining_fuel / mpg
                gallons = tank_capacity - current_gallons_in_tank

            # Ensure enough fuel to reach destination if within range
            distance_to_end = total_distance - best['distance_along_route']
            if distance_to_end <= max_range:
                gallons_to_end = max(0, (distance_to_end - remaining_fuel) / mpg)
                gallons = max(gallons, gallons_to_end)
                # Don't overfill
                current_gallons_in_tank = remaining_fuel / mpg
                gallons = min(gallons, tank_capacity - current_gallons_in_tank)

            gallons = round(gallons, 2)

            cost = round(gallons * best['price'], 2)

            station = best['station']
            stops.append({
                'stop_number': len(stops) + 1,
                'station_name': station.name,
                'address': station.address,
                'city': station.city,
                'state': station.state,
                'price_per_gallon': round(station.retail_price, 3),
                'gallons_to_fill': gallons,
                'cost': cost,
                'location': {
                    'latitude': station.latitude,
                    'longitude': station.longitude,
                },
                'distance_from_start_miles': round(best['distance_along_route'], 1),
                'remaining_range_on_arrival_miles': round(remaining_fuel, 1),
            })

            current_position = best['distance_along_route']
            current_fuel = remaining_fuel + (gallons * mpg)

        total_cost = round(sum(s['cost'] for s in stops), 2)
        total_gallons = round(sum(s['gallons_to_fill'] for s in stops), 2)
        avg_price = round(total_cost / total_gallons, 3) if total_gallons > 0 else 0.0

        return {
            'stops': stops,
            'total_cost': total_cost,
            'total_gallons': total_gallons,
            'avg_price': avg_price,
        }

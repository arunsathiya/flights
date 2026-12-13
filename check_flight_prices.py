#!/usr/bin/env python3
"""
Flight Price Checker with Flexible Date Search
Uses fast-flights v3.0rc0 for better performance with rjsonc
"""

import argparse
from datetime import datetime, timedelta
from typing import List, Tuple
import sys

from fast_flights import FlightData, Passengers, create_filter, get_flights_from_filter


def generate_date_ranges(
    start_date: str,
    end_date: str,
    flex_days: int = 7
) -> List[Tuple[str, str]]:
    """
    Generate all date combinations within flex_days of start and end dates.

    Args:
        start_date: Departure date in YYYY-MM-DD format
        end_date: Return date in YYYY-MM-DD format
        flex_days: Number of days flexibility on each side (default: 7)

    Returns:
        List of (departure, return) date tuples
    """
    start = datetime.strptime(start_date, "%Y-%m-%d")
    end = datetime.strptime(end_date, "%Y-%m-%d")

    date_combinations = []

    # Generate departure dates: start_date ± flex_days
    for dep_offset in range(-flex_days, flex_days + 1):
        dep_date = start + timedelta(days=dep_offset)

        # Generate return dates: end_date ± flex_days
        for ret_offset in range(-flex_days, flex_days + 1):
            ret_date = end + timedelta(days=ret_offset)

            # Ensure return is after departure
            if ret_date > dep_date:
                date_combinations.append((
                    dep_date.strftime("%Y-%m-%d"),
                    ret_date.strftime("%Y-%m-%d")
                ))

    return date_combinations


def check_flight_price(
    origin: str,
    destination: str,
    depart_date: str,
    return_date: str,
    adults: int = 1,
    seat_class: str = "economy",
    max_stops: int = None,
    fetch_mode: str = "common",
    verbose: bool = False
):
    """
    Check flight prices for a specific date combination.
    """
    try:
        # Create filter
        filter_obj = create_filter(
            flight_data=[
                FlightData(
                    date=depart_date,
                    from_airport=origin,
                    to_airport=destination
                ),
                FlightData(
                    date=return_date,
                    from_airport=destination,
                    to_airport=origin
                ),
            ],
            trip="round-trip",
            seat=seat_class,
            passengers=Passengers(
                adults=adults,
                children=0,
                infants_in_seat=0,
                infants_on_lap=0
            ),
            max_stops=max_stops
        )

        if verbose:
            b64 = filter_obj.as_b64().decode('utf-8')
            url = f"https://www.google.com/travel/flights?tfs={b64}"
            print(f"\n🔗 Google Flights URL: {url}")

        # Get flights using v3 (with rjsonc for better performance)
        result = get_flights_from_filter(filter_obj, mode=fetch_mode)

        if not result.flights:
            return None

        # Find best flight
        best_flight = None
        min_price = float('inf')

        for flight in result.flights:
            if hasattr(flight, 'price') and flight.price:
                # Extract numeric price (remove currency symbols)
                price_str = str(flight.price).replace('$', '').replace(',', '').strip()
                try:
                    price = float(price_str)
                    if price < min_price:
                        min_price = price
                        best_flight = flight
                except ValueError:
                    continue

        return {
            'depart_date': depart_date,
            'return_date': return_date,
            'price': min_price if min_price != float('inf') else None,
            'best_flight': best_flight,
            'current_price_indicator': getattr(result, 'current_price', None),
            'total_flights': len(result.flights)
        }

    except Exception as e:
        if verbose:
            print(f"❌ Error for {depart_date} → {return_date}: {str(e)}")
        return None


def main():
    parser = argparse.ArgumentParser(
        description="Flight Price Checker with Flexible Dates (using fast-flights v3.0rc0)",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Check exact dates
  python check_flight_prices.py SFO NYC 2024-12-26 2025-01-09

  # With ±7 days flexibility
  python check_flight_prices.py SFO NYC 2024-12-26 2025-01-09 --flex-days 7

  # Premium economy with max 1 stop
  python check_flight_prices.py SFO NYC 2024-12-26 2025-01-09 --seat premium-economy --max-stops 1
        """
    )

    # Positional arguments
    parser.add_argument('origin', help="Origin airport code (e.g., SFO, LAX)")
    parser.add_argument('destination', help="Destination airport code (e.g., NYC, JFK)")
    parser.add_argument('depart_date', help="Departure date (YYYY-MM-DD)")
    parser.add_argument('return_date', help="Return date (YYYY-MM-DD)")

    # Optional arguments
    parser.add_argument('--flex-days', type=int, default=0,
                       help="Days of flexibility on both sides (default: 0, recommended: 7)")
    parser.add_argument('--adults', type=int, default=1,
                       help="Number of adult passengers (default: 1)")
    parser.add_argument('--seat', type=str, default="economy",
                       choices=['economy', 'premium-economy', 'business', 'first'],
                       help="Seat class (default: economy)")
    parser.add_argument('--max-stops', type=int, choices=[0, 1, 2],
                       help="Maximum number of stops")
    parser.add_argument('--fetch-mode', type=str, default="common",
                       choices=['common', 'fallback', 'force-fallback', 'local', 'bright-data'],
                       help="Fetch mode (default: common)")
    parser.add_argument('--top', type=int, default=5,
                       help="Show top N cheapest options (default: 5)")
    parser.add_argument('--verbose', '-v', action='store_true',
                       help="Show detailed output")

    args = parser.parse_args()

    print("✈️  Flight Price Checker (v3.0rc0 with rjsonc)")
    print("=" * 60)
    print(f"Route: {args.origin} ↔ {args.destination}")
    print(f"Dates: {args.depart_date} → {args.return_date}")
    print(f"Flexibility: ±{args.flex_days} days")
    print(f"Passengers: {args.adults} adult(s)")
    print(f"Class: {args.seat}")
    print("=" * 60)

    # Generate date combinations
    if args.flex_days == 0:
        date_combos = [(args.depart_date, args.return_date)]
    else:
        date_combos = generate_date_ranges(
            args.depart_date,
            args.return_date,
            args.flex_days
        )

    print(f"\n🔍 Searching {len(date_combos)} date combinations...\n")

    # Check prices for all combinations
    results = []
    for i, (dep, ret) in enumerate(date_combos, 1):
        if args.verbose:
            print(f"[{i}/{len(date_combos)}] Checking {dep} → {ret}...")
        else:
            # Progress indicator
            if i % 10 == 0:
                print(f"  Checked {i}/{len(date_combos)}...")

        result = check_flight_price(
            origin=args.origin,
            destination=args.destination,
            depart_date=dep,
            return_date=ret,
            adults=args.adults,
            seat_class=args.seat,
            max_stops=args.max_stops,
            fetch_mode=args.fetch_mode,
            verbose=args.verbose
        )

        if result and result['price']:
            results.append(result)

    # Sort by price
    results.sort(key=lambda x: x['price'])

    # Display results
    print("\n" + "=" * 60)
    print(f"📊 Found {len(results)} valid options")
    print("=" * 60)

    if not results:
        print("\n❌ No flights found. Try:")
        print("  - Different date ranges")
        print("  - Different fetch mode (--fetch-mode fallback)")
        print("  - Verbose mode (--verbose) to see errors")
        return

    # Show top results
    top_n = min(args.top, len(results))
    print(f"\n🏆 Top {top_n} Cheapest Options:\n")

    for i, result in enumerate(results[:top_n], 1):
        duration = getattr(result['best_flight'], 'duration', 'N/A')
        stops = getattr(result['best_flight'], 'stops', 'N/A')
        airline = getattr(result['best_flight'], 'name', 'N/A')

        print(f"{i}. ${result['price']:.2f}")
        print(f"   📅 {result['depart_date']} → {result['return_date']}")
        print(f"   ✈️  {airline}")
        print(f"   ⏱️  Duration: {duration} | Stops: {stops}")

        if result['current_price_indicator']:
            print(f"   💰 Price indicator: {result['current_price_indicator']}")

        print()

    # Summary statistics
    avg_price = sum(r['price'] for r in results) / len(results)
    print("=" * 60)
    print(f"💵 Price Range: ${results[0]['price']:.2f} - ${results[-1]['price']:.2f}")
    print(f"📈 Average: ${avg_price:.2f}")
    print(f"🎯 Best Deal: {results[0]['depart_date']} → {results[0]['return_date']}")
    print("=" * 60)


if __name__ == "__main__":
    main()

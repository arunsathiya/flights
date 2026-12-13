---
description: Check flight prices between two cities with flexible dates
argument-hint: [origin] [destination] [depart-date] [return-date] [flex-days]
---

Check flight prices using the fast-flights v3.0rc0 price checker.

**Arguments:**
- `$1`: Origin airport code (e.g., SFO, LAX, ORD)
- `$2`: Destination airport code (e.g., NYC, JFK, BOS)
- `$3`: Departure date (YYYY-MM-DD format, default: 2024-12-26)
- `$4`: Return date (YYYY-MM-DD format, default: 2025-01-09)
- `$5`: Flexibility in days (±days on both sides, default: 7)

**Instructions:**
Run the flight price checker script with the provided parameters. If no arguments are given, use the defaults (SFO to NYC, Dec 26 - Jan 9, ±7 days flexibility).

Execute the following command:

```bash
!uv run python /Users/arun/flights/.conductor/saskatoon/check_flight_prices.py ${1:-SFO} ${2:-NYC} ${3:-2024-12-26} ${4:-2025-01-09} --flex-days ${5:-7} --top 10
```

After showing the results, offer to:
1. Run the search again with different parameters
2. Check specific dates with `--flex-days 0`
3. Try different seat classes (premium-economy, business, first)
4. Adjust max stops (--max-stops 0 for direct flights only)
5. Use different fetch mode if results are limited (--fetch-mode fallback)

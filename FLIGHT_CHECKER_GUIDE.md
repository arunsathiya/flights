# Flight Price Checker Guide

## What's New

This setup uses **fast-flights v3.0rc0** which includes `rjsonc` (Rust-based JSON parser) for significantly better performance compared to v2.2.

## Quick Start

### Using the Slash Command (Easiest)

Just use the slash command in Claude Code:

```
/check-flights
```

This will check flights from **SFO to NYC** for **Dec 26, 2024 - Jan 9, 2025** with **±7 days flexibility**.

### Custom Search

```
/check-flights LAX JFK 2024-12-20 2025-01-10 3
```

This checks LAX to JFK with ±3 days flexibility.

## Direct Script Usage

### Basic Usage

```bash
uv run python check_flight_prices.py SFO NYC 2024-12-26 2025-01-09
```

### With Date Flexibility (±7 days)

```bash
uv run python check_flight_prices.py SFO NYC 2024-12-26 2025-01-09 --flex-days 7
```

### Advanced Options

```bash
# Premium economy, direct flights only
uv run python check_flight_prices.py SFO NYC 2024-12-26 2025-01-09 \
  --flex-days 7 \
  --seat premium-economy \
  --max-stops 0 \
  --top 10

# Multiple passengers
uv run python check_flight_prices.py SFO NYC 2024-12-26 2025-01-09 \
  --adults 2 \
  --flex-days 7

# Verbose mode to see what's happening
uv run python check_flight_prices.py SFO NYC 2024-12-26 2025-01-09 \
  --flex-days 7 \
  --verbose
```

## Parameters

### Required
- `origin`: Origin airport code (e.g., SFO, LAX, ORD)
- `destination`: Destination airport code (e.g., NYC, JFK, BOS)
- `depart_date`: Departure date (YYYY-MM-DD)
- `return_date`: Return date (YYYY-MM-DD)

### Optional
- `--flex-days N`: Check ±N days around your dates (default: 0)
- `--adults N`: Number of adult passengers (default: 1)
- `--seat CLASS`: economy, premium-economy, business, or first (default: economy)
- `--max-stops N`: 0, 1, or 2 (no default = any stops)
- `--fetch-mode MODE`: common, fallback, force-fallback, local, bright-data (default: common)
- `--top N`: Show top N results (default: 5)
- `--verbose`: Show detailed progress and errors

## Common Airport Codes

**US Cities:**
- SFO, OAK, SJC - San Francisco Bay Area
- LAX, BUR, SNA - Los Angeles Area
- JFK, LGA, EWR - New York Area
- ORD, MDW - Chicago
- SEA - Seattle
- BOS - Boston
- MIA - Miami
- DFW - Dallas
- ATL - Atlanta

## Tips

1. **Use flex-days for better deals**: `--flex-days 7` searches 225 date combinations
2. **Start with fewer flex-days**: Use 3-5 days if 7 is taking too long
3. **Try fallback mode if no results**: `--fetch-mode fallback`
4. **Use verbose mode for debugging**: `--verbose` shows what's happening
5. **Direct flights cost more**: Remove `--max-stops` to see all options

## How It Works

1. Generates all date combinations within your flexibility range
2. Queries Google Flights for each combination using v3.0rc0 (with rjsonc for speed)
3. Finds the cheapest flight for each date pair
4. Shows you the top results sorted by price

## Example Output

```
✈️  Flight Price Checker (v3.0rc0 with rjsonc)
============================================================
Route: SFO ↔ NYC
Dates: 2024-12-26 → 2025-01-09
Flexibility: ±7 days
============================================================

🔍 Searching 225 date combinations...

============================================================
📊 Found 198 valid options
============================================================

🏆 Top 5 Cheapest Options:

1. $287.00
   📅 2024-12-24 → 2025-01-07
   ✈️  United, Delta
   ⏱️  Duration: 10h 15m | Stops: 1

2. $301.00
   📅 2024-12-25 → 2025-01-08
   ✈️  JetBlue
   ⏱️  Duration: 5h 30m | Stops: 0

...
```

## Troubleshooting

**No results found?**
- Try `--fetch-mode fallback`
- Check your airport codes
- Verify dates are in YYYY-MM-DD format
- Use `--verbose` to see errors

**Taking too long?**
- Reduce `--flex-days` (try 3 instead of 7)
- Use fewer date combinations
- Check your internet connection

**Errors about packages?**
- Make sure you're using: `uv run python check_flight_prices.py ...`
- Verify v3 is installed: `uv pip list | grep fast-flights`

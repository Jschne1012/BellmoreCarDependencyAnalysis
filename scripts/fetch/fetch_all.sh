#!/usr/bin/env bash
# Download every raw input into data/raw (and the basemap into web/). Run from anywhere:
#   bash scripts/fetch/fetch_all.sh
# Sources change over time (GTFS schedules, OSM edits), so a fresh download will not match the
# published December 2026 results exactly. Overpass mirrors are sometimes down; set OVERPASS_URL to switch.
set -euo pipefail; cd "$(dirname "$0")/../.."
python3 scripts/fetch/fetch_parcels.py
python3 scripts/fetch/fetch_parks.py
bash scripts/fetch/fetch_census.sh
bash scripts/fetch/fetch_transit_and_safety.sh
python3 scripts/fetch/fetch_osm.py all
python3 scripts/fetch/fetch_supplementary_destinations.py   # NYS food stores, CMS NPPES primary care, Census geocoder
python3 scripts/fetch/fetch_basemap.py
echo "All raw inputs downloaded. Next: bash scripts/run_pipeline.sh"

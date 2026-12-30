#!/usr/bin/env bash
# Rebuild every processed dataset from data/raw. Run from the repository root:
#   bash scripts/run_pipeline.sh
# Expects the raw inputs in data/raw (see scripts/fetch/ to download them).
set -euo pipefail
cd "$(dirname "$0")/.."
mkdir -p data/interim data/processed outputs/gis
steps=(
  10_zcta_boundary 11_parcels 12_blocks 13_population_to_parcels
  20_gtfs_routes_stops 21_route_overlaps 22_nearby_stops 23_stop_frequency 24_station_direction
  30_osm_networks 31_walksheds 32_straight_line_catchment 33_fifteen_minute_access 34_street_design_parking
  40_acs_block_groups 41_acs_income_and_commute 42_epa_walkability 43_fatal_crashes 44_traffic_volumes 45_reference_layers 46_parks 47_water
  60_change_scenario 50_export_geopackage
)
for s in "${steps[@]}"; do
  echo "== $s"
  python3 -W ignore "scripts/pipeline/$s.py"
done
echo "Pipeline complete."

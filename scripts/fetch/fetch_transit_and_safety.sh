#!/usr/bin/env bash
# MTA LIRR and NICE Bus GTFS, Nassau County DOH fatal crashes, NYSDOT 2019 AADT (NYS DEC copy),
# parcel layer metadata, EPA Smart Location Database.
set -euo pipefail; cd "$(dirname "$0")/../.."
mkdir -p data/raw/gtfs data/raw/crash data/raw/aadt data/raw/parcels data/raw/epa
curl -sf https://rrgtfsfeeds.s3.amazonaws.com/gtfslirr.zip -o data/raw/gtfs/lirr.zip
# NICE moved its feed in December 2026; gtfs_sources.py finds the current link on nicebus.com/opendata
curl -sfL "$(python3 scripts/fetch/gtfs_sources.py | awk '/^NICE/{print $2}')" -o data/raw/gtfs/nice.zip
(cd data/raw/gtfs && rm -rf lirr nice && mkdir lirr nice && unzip -q lirr.zip -d lirr && unzip -q nice.zip -d nice)
curl -sf -G https://services1.arcgis.com/rsOafHhKLHpnpr4t/arcgis/rest/services/Crashes/FeatureServer/0/query \
  --data-urlencode "where=1=1" --data-urlencode "outFields=*" --data-urlencode "outSR=4326" --data-urlencode "resultRecordCount=2000" \
  --data-urlencode "f=geojson" -o data/raw/crash/all.geojson
curl -sf -G https://services6.arcgis.com/DZHaqZm9cxOD4CWM/arcgis/rest/services/NYSDOT_TDV_AADT_2019_HEMPSTEAD/FeatureServer/41/query \
  --data-urlencode "where=1=1" --data-urlencode 'geometry={"xmin":-73.57,"ymin":40.635,"xmax":-73.49,"ymax":40.72,"spatialReference":{"wkid":4326}}' \
  --data-urlencode "geometryType=esriGeometryEnvelope" --data-urlencode "inSR=4326" --data-urlencode "spatialRel=esriSpatialRelIntersects" \
  --data-urlencode "outFields=*" --data-urlencode "outSR=4326" --data-urlencode "f=json" -o data/raw/aadt/hemp.json
curl -sf "https://gis.nassaucountyny.gov/server/rest/services/Hosted/Parcels_2026_Clean/FeatureServer/0?f=json" -o data/raw/parcels/layer_metadata.json
python3 scripts/fetch/fetch_epa.py
echo "transit, safety and EPA inputs downloaded"

#!/usr/bin/env bash
# US Census Bureau inputs: ZCTA 11710, 2020 blocks, 2024 boundary/road/water files,
# ACS 2020-2024 tables (via Census Reporter) and block-group / tract shapes (TIGERweb).
set -euo pipefail; cd "$(dirname "$0")/../.."
mkdir -p data/raw/census data/raw/acs
TW=https://tigerweb.geo.census.gov/arcgis/rest/services/TIGERweb
curl -sf -G "$TW/PUMA_TAD_TAZ_UGA_ZCTA/MapServer/7/query" --data-urlencode "where=ZCTA5='11710'" \
  --data-urlencode "outFields=*" --data-urlencode "outSR=4326" --data-urlencode "f=geojson" -o data/raw/census/zcta_11710.geojson
python3 scripts/fetch/fetch_blocks.py
for f in GENZ2024/shp/cb_2024_us_state_500k.zip GENZ2024/shp/cb_2024_us_county_500k.zip GENZ2024/shp/cb_2024_36_cousub_500k.zip \
         GENZ2024/shp/cb_2024_36_place_500k.zip TIGER2024/PRISECROADS/tl_2024_36_prisecroads.zip TIGER2024/PLACE/tl_2024_36_place.zip \
         TIGER2024/COUSUB/tl_2024_36_cousub.zip TIGER2024/AREAWATER/tl_2024_36059_areawater.zip; do
  curl -sf "https://www2.census.gov/geo/tiger/$f" -o "data/raw/census/$(basename $f)"
done
CR="https://api.censusreporter.org/1.0/data/show/latest"
CMP="86000US11710,05000US36059,04000US36"
curl -sf "$CR?table_ids=B19013,B25044,B08301,B08303,B01003,B11001&geo_ids=150|86000US11710" -o data/raw/acs/cr.json
curl -sf "$CR?table_ids=B19013,B25044,B08301,B08303,B01003,B11001&geo_ids=$CMP" -o data/raw/acs/zcta.json
curl -sf "$CR?table_ids=B19001&geo_ids=150|86000US11710" -o data/raw/acs/b19001_bg.json
curl -sf "$CR?table_ids=B19001&geo_ids=$CMP" -o data/raw/acs/b19001_cmp.json
curl -sf "$CR?table_ids=B08119&geo_ids=140|86000US11710" -o data/raw/acs/b08119_tr.json
curl -sf "$CR?table_ids=B08119&geo_ids=$CMP" -o data/raw/acs/b08119_cmp.json
python3 - <<'PY'
import json, subprocess
TW='https://tigerweb.geo.census.gov/arcgis/rest/services/TIGERweb/Tracts_Blocks/MapServer'
for src,layer,pre,out in (('data/raw/acs/cr.json',11,'15000US','data/raw/acs/bg.geojson'),('data/raw/acs/b08119_tr.json',10,'14000US','data/raw/acs/tracts.geojson')):
    ids=[g.split('US')[1] for g in json.load(open(src))['data']]
    w="GEOID IN ("+",".join(f"'{g}'" for g in ids)+")"
    subprocess.run(['curl','-sf','-o',out,f'{TW}/{layer}/query','--data-urlencode',f'where={w}','--data-urlencode','outFields=GEOID,AREALAND,POP100,BASENAME',
                    '--data-urlencode','outSR=4326','--data-urlencode','f=geojson'],check=True)
PY
echo "census inputs downloaded"

# Data

| Folder | Contents | In Git? |
|---|---|---|
| `raw/` | Downloaded inputs, exactly as received. Rebuild with `bash scripts/fetch/fetch_all.sh`. | No |
| `manual/` | Hand-made inputs. `cut_argyle.json` opens an enclosed gap in the bus walkshed south of the Merrick Rd + Argyle Pl stop. | Yes |
| `interim/` | Intermediate files (networks, stop candidates, raw GTFS clips). Rebuilt by the pipeline. | No |
| `processed/` | Final GeoJSON layers in WGS84 (EPSG:4326, as GeoJSON requires), read by the web map. The GeoPackage in `outputs/gis/` holds the same layers in EPSG:2263. | Yes |

## Raw inputs (`raw/`)

| Path | Source | Retrieved |
|---|---|---|
| `parcels/parcels_11710_raw.geojson` | Nassau County GIS, Parcels_2026_Clean FeatureServer, addresses ending in 11710 | 8 Dec 2026 |
| `parks/nassau_parks.geojson` | Nassau County GIS, Nassau_Parks FeatureServer (county, town and village parks and preserves; 170 features) | 10 Dec 2026 |
| `census/zcta_11710.geojson` | Census TIGERweb, 2020 ZCTA 11710 | 8 Dec 2026 |
| `census/blocks_2020_raw.geojson` | Census TIGERweb, 2020 blocks (POP100, HU100) | 9 Dec 2026 |
| `census/cb_2024_*.zip`, `census/tl_2024_*.zip` | Census 2024 cartographic boundary and TIGER/Line files | 10 Dec 2026 |
| `acs/*.json`, `acs/bg.geojson`, `acs/tracts.geojson` | ACS 2020–2024 5-year via Census Reporter; block groups and tracts from TIGERweb | 9 Dec 2026 |
| `gtfs/lirr*`, `gtfs/nice*` | MTA LIRR GTFS (GO203_26); NICE Bus GTFS (16 Nov 2026 – 9 Jan 2027). Analysis inputs | 8 Dec 2026 |
| `gtfs_snapshots/<date>/` | Full LIRR and NICE feeds downloaded by `scripts/fetch/fetch_gtfs_study_area.py`; the study-area cuts are committed in `data/gtfs_11710/` | 28 Dec 2026 |
| `osm/highways.json`, `osm/pois.json`, `osm/landuse.json` | OpenStreetMap via the VK (maps.mail.ru) Overpass instance | 9 Dec 2026 |
| `epa/zip.json`, `epa/nassau.json` | EPA Smart Location Database v3 | 9 Dec 2026 |
| `crash/all.geojson` | Nassau County Department of Health, motor vehicle fatalities 2018–2023 | 9 Dec 2026 |
| `aadt/hemp.json` | NYSDOT 2019 AADT, NYS DEC copy (Hempstead area) | 9 Dec 2026 |
| `basemap/liberty.json`, `basemap/planet.json` | OpenFreeMap Liberty style and tile index (tiles from 22 Nov 2026) | 8 Dec 2026 |

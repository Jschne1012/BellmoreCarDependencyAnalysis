# Bellmore 11710 Car Dependency Study

How car-dependent are Bellmore and North Bellmore, New York (ZIP 11710), and who can actually walk to transit and to daily needs?

This repository holds a complete spatial analysis of the two Long Island hamlets: data download scripts, a reproducible processing pipeline, an interactive web map, print-ready static map layouts and a GeoPackage of every layer. All measurement is done in **NAD83 / New York Long Island (ftUS), EPSG:2263**.

Map by Jadon Schneider, December 2026.

![Map 2: Locating Bellmore](outputs/maps/Map02_Locating_Bellmore.png)

![Map 5: Cars per Household](outputs/maps/Map05_Vehicles_and_Commute.png)

## Key findings

| Finding | Value |
|---|---|
| Households with 2 or more vehicles | **78.6%** (Nassau County 64.7%) |
| Average vehicles available per household | **2.14** (Nassau County 1.91, New York State 1.24) |
| Workers who commute by car / by transit / on foot or bike | **72.2%** / 8.1% / 0.3% |
| Workers earning under $75,000 who commute by car, vs those earning $75,000+ | **79–85%** vs 65% |
| Residents within a ¼-mile walk of a bus stop or ½-mile walk of an LIRR station, measured along streets | **28.8%** (10,120 of 35,152). Straight-line circles would claim 37.2% |
| Bus stops in 11710 with a bus every 15 minutes or better at midday | **0 of 37** (best: every 30 min; 21 stops have no weekend service) |
| Residents who can walk to all 8 daily-needs categories within 15 minutes | **11.2%** (groceries alone: 37.1%) |
| Residents reaching all 8 within 15 minutes by bike: any road vs low-stress streets only | 93.0% vs **62.1%**; about 2,570 residents live in low-stress "islands" that reach none |
| Fatal crashes inside 11710, 2018–2023 | **7**, 3 of them killing a pedestrian or cyclist |
| Surface parking within ½ mile of Bellmore station vs commercial building footprint | **33.0 acres** vs 18.8 acres |
| Traffic on Sunrise Hwy beside the station (NYSDOT, 2019) | **56,086** vehicles per day |
| EPA National Walkability Index (population-weighted) | 14.1 / 20, about the Nassau average (14.0) |

Two results cut against the car-dependency story and are worth noting. The street grid is well connected (about 134 intersections per square mile), so the dependency comes from where destinations sit, how rarely buses run and the arterial and rail barriers (only 4 ways across the LIRR / Sunrise Hwy corridor in 1.36 miles), not from street layout. And the national EPA index rates the area above average because it rewards that grid and the LIRR station.

## Repository structure

```
bellmore-11710-car-dependency/
├── README.md
├── LICENSE                     MIT, for the code (data keep their own terms; see below)
├── requirements.txt
├── data/
│   ├── README.md               what each folder holds and where every input comes from
│   ├── raw/                    downloaded inputs (not committed; rebuild with scripts/fetch)
│   ├── manual/                 hand-made inputs (one walkshed edit)
│   ├── interim/                intermediate files (not committed)
│   ├── gtfs_11710/             dated LIRR and NICE GTFS snapshots cut to the routes through 11710
│   └── processed/              analysis outputs and reference layers as GeoJSON, used by the web map and layouts
├── scripts/
│   ├── fetch/                  download scripts for every source
│   ├── pipeline/               numbered processing steps 10–50, plus projlib.py (EPSG:2263 helpers)
│   └── run_pipeline.sh         runs every step in order
├── web/                        interactive MapLibre map, with its basemap bundled for offline use
├── layouts/                    17×11 in map-story pages (template, story.py, one script per page, build_story.py, fonts, HANDOFF.md)
├── outputs/
│   ├── maps/                   PDF and 300 dpi PNG layouts
│   └── gis/                    GeoPackage of every layer in EPSG:2263
└── tools/build_artifact.py     builds a flattened copy of the web map for hosts that cannot serve .pbf files
```

## Getting started

Python 3.11 or newer.

```bash
pip install -r requirements.txt
```

**View the web map locally.** Serve the repository root (the map loads its data from `data/processed/`):

```bash
python3 -m http.server 8000
# open http://localhost:8000/web/
```

**Publish it on GitHub Pages.** In the repository's Settings → Pages, deploy from the `main` branch, root folder. The map is then at `https://<your-user>.github.io/bellmore-11710-car-dependency/web/`.

**Open the GIS layers.** Load `outputs/gis/Bellmore_11710_NAD83_NY_Long_Island_ftUS.gpkg` in ArcGIS Pro or QGIS. All 16 layers are in EPSG:2263.

## Reproducing the analysis

```bash
bash scripts/fetch/fetch_all.sh      # download every raw input into data/raw (and the basemap into web/)
bash scripts/run_pipeline.sh         # rebuild data/processed and the GeoPackage (about a minute)
python3 layouts/build_story.py         # all 15 map-story pages, joined into outputs/maps/Bellmore_11710_Map_Story.pdf (+ _small.pdf for email)
```

The pipeline is deterministic: run on the December 2026 raw inputs it reproduces the published results feature for feature. A fresh download will differ slightly, because transit schedules, OpenStreetMap and some agency layers change over time. Public Overpass (OpenStreetMap) mirrors are sometimes down; set `OVERPASS_URL` to switch.

| Step | Script | Output in `data/processed/` |
|---|---|---|
| 10 | `10_zcta_boundary.py` | `zcta11710.geojson` (boundary + outside mask) |
| 11 | `11_parcels.py` | `parcels.geojson` (11,747 parcels) |
| 12 | `12_blocks.py` | `blocks11710.geojson` (445 Census 2020 blocks) |
| 13 | `13_population_to_parcels.py` | residents per residential parcel (`pp`) |
| 20–21 | `20_gtfs_routes_stops.py`, `21_route_overlaps.py` | `transit_routes.geojson` (shared corridors drawn side by side) |
| 22–23 | `22_nearby_stops.py`, `23_stop_frequency.py` | `transit_stops.geojson` (with weekday / weekend frequency) |
| 30 | `30_osm_networks.py` | walking, cycling and low-stress cycling networks (interim) |
| 31–32 | `31_walksheds.py`, `32_straight_line_catchment.py` | `catchment.geojson` |
| 33 | `33_fifteen_minute_access.py` | `destinations.geojson`, `fifteen_summary.json`, travel times on parcels |
| 34 | `34_street_design_parking.py` | `design.geojson`, `parking.geojson` |
| 40–41 | `40_acs_block_groups.py`, `41_acs_income_and_commute.py` | `acs11710.geojson`, `acs_tracts.geojson` |
| 42 | `42_epa_walkability.py` | `epa_walk.geojson` |
| 43 | `43_fatal_crashes.py` | `crashes.geojson` |
| 44 | `44_traffic_volumes.py` | `aadt.geojson` |
| 45 | `45_reference_layers.py` | `ref_*.geojson` context layers, `parks_nassau.geojson`, `acs_zcta_comparison.json` for the layouts |
| 46 | `46_parks.py` | `parks.geojson`: county parks layer plus pocket parks from park-class parcels inside 11710 |
| 60 | `60_change_scenario.py` | `change_scenario.json`, `change_sites.geojson`: homes and access scenarios for Map 14 |
| 50 | `50_export_geopackage.py` | `outputs/gis/…gpkg` |

## Methods in brief

- **Coordinate system.** Every distance, buffer and area is computed in EPSG:2263 (US survey feet). The web map displays in Web Mercator because browser map libraries draw only in that projection.
- **Study area.** Census 2020 ZIP Code Tabulation Area 11710. Parcels are kept when their interior point is inside it.
- **Population on parcels (dasymetric mapping).** Each 2020 Census block's residents are placed on its residential parcels by estimated housing units (one-family 1, two-family 2, three-family 3, mixed-use with apartment 1; apartment buildings share the block's remaining units by lot area).
- **Street networks.** Built from raw OpenStreetMap ways. Walking excludes expressways, parkways and private ways. Low-stress cycling also excludes riding along trunk, primary and secondary roads without bike lanes and tertiary roads above 30 mph, but allows crossing them.
- **Walksheds.** A ¼-mile (1,320 ft) walk from bus stops and a ½-mile (2,640 ft) walk from LIRR stations along the network, including 14 stops just outside 11710. The walkshed is the land within 164 ft (50 m) of each reached street, smoothed. One manual edit (`data/manual/cut_argyle.json`) opens an enclosed gap south of the Merrick Rd + Argyle Pl stop.
- **15-minute access.** Network travel time from every residential parcel to the nearest destination in 8 categories (groceries, pharmacy, school, park or playground, library, healthcare, café or restaurant, post office or bank), walking at 3 mph and cycling at 9.3 mph.
- **Transit frequency.** Departures per stop on Wed 9 Dec, Sat 12 Dec and Sun 13 Dec 2026 from the GTFS feeds; midday is 9 am to 3 pm.

## Data sources and terms

| Source | Used for | Terms |
|---|---|---|
| US Census Bureau (TIGERweb, TIGER/Line 2024, cartographic boundaries, 2020 Census) | boundary, blocks, population, context maps | Public domain |
| US Census Bureau ACS 2020–2024 5-year, via the Census Reporter API | income, vehicles, commuting | Public domain |
| Nassau County GIS, Parcels_2026_Clean | parcels and property classes | Check Nassau County's terms before redistributing |
| Nassau County GIS, Nassau_Parks | parkland on the maps | Check Nassau County's terms before redistributing |
| OpenStreetMap, via public Overpass instances | streets, paths, destinations, parking, buildings | © OpenStreetMap contributors, ODbL. Layers derived from it (networks, walksheds, destinations, parking, 15-minute times) are shared under the ODbL |
| OpenFreeMap Liberty (OpenMapTiles schema) | basemap in `web/` | OpenMapTiles and OpenStreetMap attribution required |
| MTA LIRR GTFS (GO203_26) | rail routes, stations, frequency | MTA developer terms (free to use) |
| NICE Bus GTFS | bus routes, stops, frequency | NICE states no license; only the study-area subset is in `data/gtfs_11710/`, so keep the repo private or check with NICE before publishing |
| US EPA Smart Location Database v3 | National Walkability Index | Public domain |
| Nassau County Department of Health | fatal crashes 2018–2023 | Public dashboard data |
| NYSDOT 2019 AADT, as republished by NYS DEC | traffic volumes | Public data |

Raw downloads are not committed (`data/raw/` is in `.gitignore`); the fetch scripts rebuild them.

## Limitations

- Census block and block-group estimates carry margins of error, and household income is not published below block-group level.
- OpenStreetMap destinations may be incomplete, which would make 15-minute scores slightly pessimistic. Sidewalk data covers too few Bellmore streets to measure.
- The low-stress cycling model is deliberately strict: any distance along an arterial without a bike lane counts as off-limits.
- Every transit stop counts equally in the walksheds regardless of service level; frequency is shown separately.
- Traffic volumes are 2019 counts; NYSDOT's live service refuses connections from cloud workspaces.

## License

Code: MIT (see `LICENSE`). Data keep the terms of their sources listed above.

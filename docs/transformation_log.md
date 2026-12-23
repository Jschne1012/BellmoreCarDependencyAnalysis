# Transformation log: Bellmore 11710 pipeline

Every transformation the December 2026 Bellmore run performs, from raw download to map layout, in run order.
Entries follow the template in [`docs/README.md`](README.md). Parameters are given in the units the analysis uses
(US survey feet in EPSG:2263); where a script states a value in metres and converts it with `projlib.ft()`, both are shown.
"Checks" are the results of the December 2026 run, so a rerun on the same raw inputs should reproduce them exactly.

Run order: `bash scripts/fetch/fetch_all.sh`, then `bash scripts/run_pipeline.sh`, then the layout scripts.

---

## F. Downloads (`scripts/fetch/`)

Downloads are kept exactly as received in `data/raw/` (not committed). Retrieval dates are listed in `data/README.md`.

| Step | Script | Source and query | Output | Notes |
| --- | --- | --- | --- | --- |
| F1 | `fetch_parcels.py` | Nassau County GIS `Parcels_2026_Clean` FeatureServer; `parcel_address like '%11710'`; 11 fields; EPSG:4326, 6 decimals; 2,000 records per page | `parcels/parcels_11710_raw.geojson` | Address filter, not a spatial query; step 11 applies the spatial rule |
| F2 | `fetch_parks.py` | Nassau County GIS `Nassau_Parks` FeatureServer; all features | `parks/nassau_parks.geojson` | 170 features |
| F3 | `fetch_census.sh` | TIGERweb ZCTA layer, `ZCTA5='11710'` | `census/zcta_11710.geojson` | |
| F4 | `fetch_blocks.py` | TIGERweb 2020 blocks intersecting the ZCTA buffered 0.0005° and simplified 0.0003°; fields GEOID, TRACT, BLOCK, POP100, HU100, AREALAND, AREAWATER | `census/blocks_2020_raw.geojson` | Buffer and simplify affect the query only |
| F5 | `fetch_census.sh` | Census 2024 cartographic states, counties (1:500k), NY county subdivisions and places; TIGER 2024 NY places, county subdivisions, primary and secondary roads, Nassau area water | `census/cb_2024_*.zip`, `census/tl_2024_*.zip` | |
| F6 | `fetch_census.sh` | Census Reporter `latest` ACS (2020–2024 5-year): B19013, B25044, B08301, B08303, B01003, B11001 for block groups in 11710 and for 11710, Nassau County, NY State; B19001 likewise; B08119 for tracts and comparisons; block-group and tract shapes from TIGERweb | `acs/*.json`, `acs/bg.geojson`, `acs/tracts.geojson` | `latest` means a rerun after the next ACS release gets newer data |
| F7 | `fetch_transit_and_safety.sh` | MTA LIRR GTFS, NICE Bus GTFS; Nassau DOH crash FeatureServer (all records); NYSDOT 2019 AADT (NYS DEC copy) in the box −73.57, 40.635, −73.49, 40.72; parcel layer metadata | `gtfs/`, `crash/all.geojson`, `aadt/hemp.json` | |
| F8 | `fetch_epa.py` | EPA Smart Location Database v3, block groups intersecting the ZCTA (simplified 0.0003°), plus all Nassau block groups (attributes only) | `epa/zip.json`, `epa/nassau.json` | |
| F9 | `fetch_osm.py` | Overpass: all `highway` ways in box 40.605, −73.615, 40.750, −73.445; points of interest by tag in the same box; parking, buildings, crossings and signals in box 40.640, −73.565, 40.715, −73.495 | `osm/highways.json`, `osm/pois.json`, `osm/landuse.json` | Up to 5 attempts, 45 s apart |
| F10 | `fetch_basemap.py` | OpenFreeMap Liberty style, tiles z8–11 over western Long Island (−74.1, 40.45, −73.2, 40.95) and z12–14 around Bellmore (−73.62, 40.60, −73.45, 40.74), sprites, Noto Sans glyphs | `web/tiles/`, `web/sprites/`, `web/fonts/`, `web/style.json` | Style rewritten to load bundled files; shaded-relief layer removed |

---

## 10. ZCTA boundary — `10_zcta_boundary.py`

- **Purpose:** study boundary for every step and map; mask for dimming outside it on the web map.
- **Inputs:** `data/raw/census/zcta_11710.geojson` (EPSG:4326).
- **Operations:** read polygon; round coordinates to 6 decimals; build mask = box (−75, 39.5, −72, 42) with the ZCTA as a hole.
- **Output:** `data/processed/zcta11710.geojson`, two features: `kind='zcta'` (with `aland`, `awater` in m²) and `kind='mask'`.
- **Checks:** 5.50 sq mi in EPSG:2263 (step 34).
- **Pages fed:** all.

## 11. Parcels — `11_parcels.py`

- **Purpose:** parcels inside 11710 with the fields the maps use.
- **Inputs:** F1 parcels; step 10 boundary.
- **Operations:** drop features with no geometry; keep a parcel when its representative (interior) point is inside the ZCTA; parse NYS property class code from `category_description`; class group = first digit; acres from `land_acres`; section-block-lot string.
- **Output:** `parcels.geojson` with `a` address, `s` parcel id, `c` class code, `g` class group, `ac` acres, `sbl`.
- **Checks:** 11,747 parcels kept.
- **Pages fed:** Who lives here, Land use, every page that counts residents.

## 12. Census blocks — `12_blocks.py`

- **Purpose:** 2020 population and housing units by block, clipped to 11710.
- **Inputs:** F4 blocks; step 10 boundary.
- **Operations:** repair geometry (`buffer(0)`); intersect with the ZCTA; area in m² by a flat-earth approximation at latitude 40.67° (x scale cos(40.67°) × 111,320 m, y scale 110,540 m); drop pieces under 100 m² or under 2% of the block; density = POP100 ÷ land area in sq mi (AREALAND ÷ 2,589,988.11); population inside `pin` = POP100 × area share; simplify 0.000005°; round to 6 decimals.
- **Output:** `blocks11710.geojson`: `geoid`, `pop`, `hu`, `d`, `share`, `pin`, `aland`.
- **Checks:** 445 blocks.
- **Pages fed:** Who lives here; input to steps 13, 40, 41.

## 13. Population on parcels (dasymetric) — `13_population_to_parcels.py`

- **Purpose:** place each block's residents on its residential parcels.
- **Inputs:** steps 11 and 12.
- **Operations:** assign each parcel to the block containing its representative point (STRtree). Housing-unit weights by class: 210 → 1, 215 → 2, 220 → 2, 230 → 3, 280 → 2, 481 → 1, 482 → 1, 483 → 1.5. Apartment classes 411 and 413 share the block's remaining units, R = max(HU100 − known units, number of apartment parcels), in proportion to lot area. Parcel residents `pp` = block population × parcel weight ÷ block total weight. Blocks with population but no weighted parcel go to a fallback point at the block's representative point.
- **Output:** `pp` on `parcels.geojson`; fallback points in `data/interim/pop_fallback.json`.
- **Checks:** residents on parcels plus fallback = 35,152 (the total used in step 31).
- **Pages fed:** every page that counts residents (sections 3–5).

## 20. Transit routes and stops — `20_gtfs_routes_stops.py`

- **Purpose:** LIRR and NICE Bus lines and stops in 11710.
- **Inputs:** F7 GTFS (`routes`, `trips`, `shapes`, `stops`, `stop_times`); step 10 boundary.
- **Operations:** build each shape as a line from points ordered by `shape_pt_sequence`; keep shapes that cross the ZCTA and clip them to it; union per route at 1e-6° precision, merge lines, simplify 0.00001°; stops of location type 0 inside the ZCTA served by at least one trip, with the routes serving them; `rail` = first route has route type 2.
- **Output:** `data/interim/transit_routes_raw.geojson`, `transit_stops_raw.geojson`, `shapes_raw.geojson`.
- **Pages fed:** Transit supply (via step 21).

## 21. Route overlaps — `21_route_overlaps.py`

- **Purpose:** one line per route and shared corridors drawn side by side.
- **Inputs:** step 20 interim files.
- **Operations (EPSG:2263):** LIRR Babylon and Montauk shapes relabelled as one route "Babylon Branch", colour `#00985F`. Per route, start from the longest shape and add only the parts of other shapes more than 39 ft (12 m) from what is kept, if longer than 197 ft (60 m). Cut each route into ~33 ft (10 m) segments; a segment's set = every route of the same type whose 39 ft buffer contains its midpoint; shared runs shorter than 3 segments revert to the route alone; each set stored once, merged and simplified 1.6 ft (0.5 m). Each route on a shared corridor gets an offset index `off` for drawing.
- **Output:** `transit_routes.geojson` (`kind='group'` and `kind='route'`); `transit_stops.geojson` with Montauk renamed Babylon.
- **Checks:** 6 groups, 9 route features.
- **Pages fed:** Transit supply.

## 22. Stops near 11710 — `22_nearby_stops.py`

- **Purpose:** every stop whose walking distance can reach into 11710.
- **Inputs:** F7 GTFS; step 10 boundary; step 21 stops.
- **Operations (EPSG:2263):** stops served by at least one trip whose straight-line distance to the ZCTA is within 1,320 ft (bus) or 2,640 ft (LIRR); stops outside the ZCTA appended to the stops layer with `outside=True`.
- **Output:** `data/interim/catch_stops.json`; `transit_stops.geojson`.
- **Checks:** 52 stops in the layer, 14 of them outside.
- **Pages fed:** Transit catchment.

## 23. Stop frequency — `23_stop_frequency.py`

- **Purpose:** how often each stop is served.
- **Inputs:** F7 GTFS calendars and stop times; step 22 stops.
- **Operations:** active services on Wed 9, Sat 12 and Sun 13 Dec 2026 from `calendar` and `calendar_dates`; departure (or arrival) times per stop, skipping trips with no pickup; counts per day; trips per hour in 6–9 am, 9 am–3 pm (midday), 3–7 pm, 7 pm–midnight; midday headway = 60 ÷ midday trips per hour; first and last departure.
- **Output:** `f_wk`, `f_sat`, `f_sun`, `f_am`, `f_mid`, `f_pm`, `f_eve`, `f_hw`, `f_first`, `f_last` on stops.
- **Checks:** 0 of 37 bus stops in 11710 every 15 min or better at midday; best every 30 min; 21 with no weekend service.
- **Pages fed:** Transit supply.

## 30. Street networks — `30_osm_networks.py`

- **Purpose:** walking, any-road cycling and low-stress cycling graphs.
- **Inputs:** F9 `highways.json`.
- **Operations (EPSG:2263):** nodes projected; an edge per consecutive node pair of each qualifying way, weight = length in feet.
  - Walk: excludes motorways and links, construction, proposed, raceway, bus guideway, abandoned, platform, elevator, corridor, rest area, services; `foot=no|private`; private access unless foot allowed (driveways kept); trunk roads tagged `expressway=yes` without `foot=yes`. Largest connected piece kept.
  - Bike (any road): as walk, plus steps, `bicycle=no|dismount`, private access unless bikes allowed, footways and pedestrian streets not signed for bikes, expressway trunks. Largest connected piece kept.
  - Low stress: bike network minus trunk, primary and secondary roads (and links) without a bike facility (`cycleway*` starting `lane`, `track`, `separate` or `buffered`), and tertiary roads with `maxspeed` above 30 mph without one (untagged = 30 mph). All pieces kept.
- **Output:** `data/interim/osmnets.pkl`.
- **Pages fed:** sections 3–5.

## 31. Walksheds — `31_walksheds.py`

- **Purpose:** land within a ¼-mile walk of a bus stop or ½-mile walk of an LIRR station, measured along streets.
- **Inputs:** step 30 walk graph; step 22 stops; steps 11 and 13 population; manual `data/manual/cut_argyle.json`.
- **Operations (EPSG:2263):** snap each stop to the nearest walk edge, splitting it; the stop-to-edge distance counts toward the walk. Multi-source shortest paths with cut-off 1,320 ft (bus) or 2,640 ft (rail); partly reached edges cut at the remaining distance. Walkshed = reached lines buffered 164 ft (50 m), closed by 115 ft (35 m) and opened by 66 ft (20 m), 8 segments per quarter circle. Bus walkshed minus the Argyle Pl cut (cut polygon buffered 3.3 ft, plus its channel line buffered 49 ft (15 m) on each side, closed by 26 ft (8 m)), then opened by 13 ft (4 m). Clipped to the ZCTA. Residents = sum of population points (parcel representative points and fallback points) inside. Per-stop and per-route walksheds counted the same way.
- **Output:** `catchment.geojson` (`bus`, `rail` polygons with `pop`; `bus-street`, `rail-street` lines; `stats`); `cpop` on stops.
- **Checks:** total 35,152; bus 8,593; rail 2,927; either 10,120 (28.8%); neither 25,032.
- **Pages fed:** Transit catchment.

## 32. Straight-line comparison — `32_straight_line_catchment.py`

- **Purpose:** what simple circles would claim, for comparison.
- **Operations (EPSG:2263):** union of 1,320 ft circles around bus stops and 2,640 ft circles around LIRR stations (64 segments per quarter), clipped to the ZCTA; residents counted as in step 31.
- **Output:** `stats.straight` in `catchment.geojson`.
- **Checks:** either 13,071 (37.2%).
- **Pages fed:** Transit catchment.

## 33. 15-minute access — `33_fifteen_minute_access.py`

- **Purpose:** minutes from every home to the nearest destination in 8 categories, walking and cycling.
- **Inputs:** F9 `pois.json`; step 30 graphs; steps 11 and 13 population.
- **Operations (EPSG:2263):** categorize points of interest by tag (groceries, pharmacy, school, park or playground, library, healthcare, café or restaurant, post office or bank; tag lists in `docs/any_zip_spec.md`); drop private parks. Destinations snap to the nearest network node if within 984 ft (300 m); homes snap to the nearest node on a street or path. Multi-source shortest paths per category: walk 3 mph (80 m per minute), cut-off 7,874 ft; bike and low-stress bike 9.3 mph (250 m per minute), cut-off 24,606 ft. Categories within 15 min counted per home; minutes stored, 99 = none reachable. Summaries population-weighted.
- **Output:** `destinations.geojson` (inside ZCTA + 1,500 ft); `fifteen_summary.json`; `w15`, `b15`, `l15`, `wt`, `bt`, `lt` on parcels.
- **Checks:** 148 destinations mapped; all 8 within 15 min: walk 11.2%, bike any road 93.0%, low-stress 62.1%; 2,568 residents reach no category on low-stress streets.
- **Pages fed:** 15-minute destinations, 15-minute walkshed score, Walk vs. bike.

## 34. Street design and parking — `34_street_design_parking.py`

- **Purpose:** street-pattern and parking figures for the land-use page.
- **Inputs:** F9 `highways.json` and `landuse.json`; step 21 rail line; step 11 parcels.
- **Operations (EPSG:2263):** road graph of residential to trunk classes; intersections = nodes inside the ZCTA with 3+ segments, clustered within 49 ft (15 m); dead ends = degree-1 nodes on a single way. Rail crossings = walkable ways meeting the LIRR line inside the ZCTA + 33 ft, grouped within 131 ft (40 m), ordered along the line. Surface parking = `amenity=parking` not underground, multi-storey or rooftop; buildings; commercial land = parcel class group 4; station area = 2,640 ft around (−73.52886, 40.6688).
- **Output:** `design.geojson` (crossings, dead ends, `summary`); `parking.geojson` (lots ≥ 538 sq ft / 50 m² inside the ZCTA).
- **Checks:** 737 intersections (134 per sq mi); 195 dead ends; 4 crossings in 1.36 mi of rail; station-area parking 33.0 ac vs commercial building 18.8 ac; 106 lots.
- **Pages fed:** Land use and zoning.

## 40. ACS block groups — `40_acs_block_groups.py`

- **Purpose:** income, vehicles and commuting by block group, with 11710 / Nassau / NY State figures.
- **Inputs:** F6 ACS and block-group shapes; step 12 blocks.
- **Operations:** keep block groups with residents in 11710 blocks; `w` = population inside ÷ total; median income (B19013) with MOE; vehicles per household from B25044 (owner + renter, 5+ counted as 5); % zero-vehicle and 2+; commute shares from B08301 (lines 2, 3, 10, 13, 18 + 19, 21); mean travel time from B08303 band midpoints (2.5, 7, 12, 17, 22, 27, 32, 37, 42, 52, 74.5, 100 min); % 45+ min. Geometry clipped to the ZCTA, simplified 0.00001°.
- **Output:** `acs11710.geojson` (38 block groups, `summary` for the three geographies).
- **Checks:** 11710 vehicles per household 2.14 (Nassau 1.91, NY State 1.24); 72.2% commute by car.
- **Pages fed:** Who lives here, How residents commute.

## 41. Income bands and commute by earnings — `41_acs_income_and_commute.py`

- **Operations:** B19001 household income in 16 brackets and 5 bands per block group and comparison geography; B08119 commute mode by workers' earnings (under $25k, $25–50k, $50–75k, $75k+) per tract, car = drove alone + carpooled.
- **Output:** fields added to `acs11710.geojson`; `acs_tracts.geojson` (10 tracts).
- **Checks:** car commuting 79–85% for workers under $75,000 vs 65% at $75,000+.
- **Pages fed:** How residents commute.

## 42. EPA walkability — `42_epa_walkability.py`

- **Operations:** EPA block groups intersected with the ZCTA; kept if at least 2% of area inside; index weighted by population × area share; Nassau average weighted by population; four EPA classes (≤ 5.75, ≤ 10.5, ≤ 15.25, above).
- **Output:** `epa_walk.geojson` (37 block groups; `summary`).
- **Checks:** 11710 14.11; Nassau 13.99.
- **Pages fed:** Walkability context (land-use page).

## 43. Fatal crashes — `43_fatal_crashes.py`

- **Operations:** keep crashes with geometry inside the ZCTA buffered 0.004° (about 1,300 ft); classify by first harmful event (pedestrian, pedalcyclist, otherwise vehicle occupant); `inside` flag.
- **Output:** `crashes.geojson`.
- **Checks:** 11 crashes, 7 inside 11710; 3 pedestrian, 2 cyclist.
- **Pages fed:** Traffic and safety.

## 44. Traffic volumes — `44_traffic_volumes.py`

- **Operations:** NYSDOT segments clipped to the ZCTA buffered 0.0004° (about 130 ft); drop pieces under 0.0002° (about 66 ft) and segments with no AADT (falls back to last actual count); names from route numbers (NY 27 → Sunrise Hwy, NY 106 → Newbridge Rd, NY 105, 908M → Southern State Pkwy, parkway ramps relabelled); functional class names; speed and truck fields kept.
- **Output:** `aadt.geojson` (79 segments).
- **Checks:** Sunrise Hwy beside the station 56,086 vehicles per day.
- **Pages fed:** Traffic and safety.

## 45. Reference layers — `45_reference_layers.py`

- **Operations:** keep whole features intersecting the box −73.70, 40.55, −73.36, 40.79 (places, water, roads) or −85, 37, −66, 48 (states, counties for insets); Nassau county subdivisions; LIRR network = union of all GTFS shapes; all LIRR stops; OSM drivable streets (motorway to residential, links, living streets); Nassau parks copied; ACS comparison tables copied.
- **Output:** `ref_*.geojson`, `parks_nassau.geojson`, `acs_zcta_comparison.json`.
- **Pages fed:** Cover, Locator, all map backgrounds.

## 46. Parks — `46_parks.py`

- **Operations (EPSG:2263):** county parks layer, repaired; plus parcels with park classes 590, 962, 963, skipped when the county layer already covers half or more, otherwise only their uncovered part; pieces under 0.01 ac dropped; acres computed.
- **Output:** `parks.geojson` (170 county features + 7 pocket parks).
- **Pages fed:** every map with parkland.

## 50. GeoPackage — `50_export_geopackage.py`

- **Operations:** 17 layers reprojected to EPSG:2263; list fields flattened (income brackets, minutes per category); parcel fields renamed to full names; single parts promoted to multipart where a layer mixes types.
- **Output:** `outputs/gis/Bellmore_11710_NAD83_NY_Long_Island_ftUS.gpkg`.

---

## L. Layout transformations (`layouts/`)

| Step | Script | Transformation |
| --- | --- | --- |
| L1 | all layouts | Every layer read from `data/processed/` and reprojected to EPSG:2263 on read |
| L2 | `map01_locating_bellmore.py` | Land = frame extent minus TIGER area water; place and town boundaries clipped to the frame; town lines kept off water (200 ft margin); main frame 11 × 10 in centred on (−73.531, 40.6655), half-width 4.6 mi |
| L3 | `map02_vehicles_and_commute.py` | Vehicles per household classed at 1.90 / 2.10 / 2.30 / 2.50; block groups with `w` < 0.5 hatched; parks and choropleth have water removed; frame at 1:38,000 |
| L4 | `map02_vehicles_and_commute.py` | Commute chart from B08301 for 11710, Nassau and NY State; MOE of each share by the ACS proportion formula (ratio formula when the term under the root is negative) |
| L5 | `map02_vehicles_and_commute.py` | Value labels at each block group's population-weighted centre (moved to the nearest interior point if outside); manual overrides from `data/manual/map02_label_positions.json` (3 moved by hand) |

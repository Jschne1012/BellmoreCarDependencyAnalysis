# Map story, draft 1: step log (22 December 2026)

Every step taken to produce `outputs/maps/Bellmore_11710_Map_Story_Draft1.pdf`, in order, with the decisions Ryann made
along the way. Rebuild the whole set with `python3 layouts/build_story.py` (after `bash scripts/run_pipeline.sh`).

## Decisions

| # | Question | Decision |
| --- | --- | --- |
| D1 | Storyline | "Follow everyday trips", 15 pages in 6 parts; land use, mode share and traffic come early; the story ends on land-use change |
| D2 | Zoning pages (13, 14) | Use existing land use (NYS property classes) instead of zoning; zoning districts are not in the repo |
| D3 | "Where need is greatest" method | Overlay of gaps, no weights |
| D4 | Bike gap in the overlay | Fewer than 4 of 8 daily-needs types within 15 minutes by low-stress bike (same cut-off as walking) |
| D5 | Existing layouts | Kept unchanged except renumbered to story order: Map 1 → Map 2, Map 2 → Map 5 |
| D6 | Candidate sites for change | Commercial parcels (class 4xx except apartments 411, 413) with their own parking, inside a transit walkshed |
| D7 | "What change could add" | Both scenarios: new homes, and better daily-needs access |
| D8 | Housing density | Three scenarios: 15, 30 and 45 homes per acre |

## Steps

| Step | What was done | Files |
| --- | --- | --- |
| S1 | Renamed `map01_locating_bellmore.py` → `map02_locating_bellmore.py` and `map02_vehicles_and_commute.py` → `map05_vehicles_and_commute.py`; series line, docstrings, output names, label-override file (`map05_label_positions.json`) and label-editor defaults changed to match; old outputs removed; both re-rendered | `layouts/`, `data/manual/`, `tools/label_editor/build_editor.py` |
| S2 | Shared page module: same frame as Map 5 (7 × 10 in, 1:38,000, centred on 11710 + 300 ft east), base layers, overlay of roads, LIRR, ZIP outline, stations and place labels, right-column parts (header, tiles, legends, notes, credit). Dollar signs set literal (`text.parse_math` off) | `layouts/story.py` |
| S3 | Page 3 Who Lives Here | `layouts/map03_who_lives_here.py` |
| S4 | Page 4 Land Use | `layouts/map04_land_use.py` |
| S5 | Page 6 Traffic and Safety | `layouts/map06_traffic_and_safety.py` |
| S6 | Page 1 Cover (wider 9.3 × 10 in frame; contents list) | `layouts/map01_cover.py` |
| S7 | Page 7 Transit Service | `layouts/map07_transit_service.py` |
| S8 | Page 8 Walking to Transit | `layouts/map08_walking_to_transit.py` |
| S9 | Page 9 Daily Destinations | `layouts/map09_daily_destinations.py` |
| S10 | Page 10 The 15-Minute Walk | `layouts/map10_fifteen_minute_walk.py` |
| S11 | Page 11 Walk or Bike | `layouts/map11_walk_or_bike.py` |
| S12 | Page 12 Where Need Is Greatest | `layouts/map12_where_need_is_greatest.py`, `need_overlay()` in `story.py` |
| S13 | Page 13 Where Change Fits | `layouts/map13_where_change_fits.py` |
| S14 | Re-downloaded OpenStreetMap streets and points of interest (22 Dec 2026; the mail.ru Overpass mirror answered after 3 timeouts) and rebuilt the networks (step 30) so step 60 could measure walks from candidate sites. `data/processed/` was not overwritten | `data/raw/osm/`, `data/interim/osmnets.pkl` (not committed) |
| S15 | Pipeline step 60: change scenarios (added to `run_pipeline.sh` after step 46) | `scripts/pipeline/60_change_scenario.py` → `data/processed/change_scenario.json`, `change_sites.geojson` |
| S16 | Page 14 What Change Could Add | `layouts/map14_what_change_could_add.py` |
| S17 | Page 15 Methods and Data (text page) | `layouts/map15_methods_and_data.py` |
| S18 | Build script: renders every page and joins the 15 PDFs | `layouts/build_story.py` → `outputs/maps/Bellmore_11710_Map_Story_Draft1.pdf` |
| S19 | Visual check of every page at reduced size; fixes: legend spacing (p3), label collisions (North Merrick removed; hamlet labels raised above data), traffic lines under labels and grey symbols for crashes outside the ZIP (p6), chart legends moved off bars (p8, p11), overlapping chart labels (p14), statements checked against data (commercial streets on p4; five NICE routes on the cover) | layouts |

## Layout transformations added (continuing L1–L5 of the transformation log)

| Id | Page | Transformation | Parameters |
| --- | --- | --- | --- |
| L6 | 3 | Blocks clipped to land (water removed); density classes by 2020 people per sq mi of land; class shares weighted by population inside 11710 | Breaks 6,000 / 8,000 / 10,000 / 12,000; zero-population blocks grey |
| L7 | 4 | Parcel land-use classes from NYS property class | 210 single-family; other 2xx two/three-family; 411, 413 apartments; other 4xx commercial; 6xx community; 7xx–8xx utilities, rail, industry; 5xx, 9xx recreation and parks; 3xx vacant. Acres from parcel area in EPSG:2263 |
| L8 | 6 | Traffic volume classes; crash symbols by victim; crashes outside the ZIP greyed | AADT breaks 5,000 / 15,000 / 30,000 / 60,000; line widths 1.4–6.4 pt |
| L8b | 7 | Bus routes on shared corridors offset side by side; stops classed by midday wait (all routes combined) | Offset 75 ft per route position (`off`); classes ≤ 33, ≤ 90, ≤ 180 min, once at midday |
| L9 | 8 | Homes (parcel interior points) tested against the walkshed union; walksheds split into bus only, rail only, both; straight-line circles from every stop in `transit_stops.geojson` | Circles 1,320 / 2,640 ft, 64 segments per quarter, clipped to the ZIP |
| L9b | 9–11 | Destinations and per-home counts drawn from step 33 outputs, no recalculation | Walk counts `w15`; low-stress bike `l15`; islands = `l15` of 0 |
| L10 | 12 | Gap overlay per home: outside walksheds; `w15` < 4; `l15` < 4; gaps summed 0–3 | Residents on parcels 35,113 (about 40 fallback residents not on parcels excluded) |
| L11 | 13 | Candidate sites: commercial parcels inside a walkshed; tier = station walkshed or bus only; parking on those parcels = OSM lots intersected with the parcels; grouped by street parsed from the parcel address | 340 parcels, 107.1 ac (39.6 station, 67.5 bus); 15.7 ac parking |
| L12 | 14 | Reads step 60 outputs; greedy store locations drawn as numbered markers | See step 60 |

## Step 60 in brief

- **Homes:** candidate acres × 15, 30, 45 homes per acre → 1,606 / 3,212 / 4,818 homes (11,381 households today, ACS B11001).
- **Access:** groceries and healthcare only. Baseline recomputed on the 22 Dec network and points of interest (groceries 37.2%, healthcare 26.1%; Map 9 shows 37.1% and 27.3% from the 9 Dec run). Up to 3 new locations each, placed one at a time on the candidate parcel (interior point) that adds the most residents within a 15-minute walk, using step 33's rules (3 mph, home snap to street nodes, destination snap within 984 ft, cut-off 7,874 ft). Result: groceries 37% → 54% → 61% → 66%; healthcare 26% → 45% → 53% → 61%.

## Open items for draft 2

- OpenStreetMap lists only 3 grocery stores and 3 clinics or doctors inside 11710; if that is an undercount, Maps 9–14 understate access. Check against another source in the analysis chat.
- Commuter parking lots by the station (about 31 acres on rail and public land) are outside the candidate sites; decide whether to add them.
- Zoning districts (Town of Hempstead) would let Maps 13–14 use real zoning.
- Hand label placement has not been done on the new pages.

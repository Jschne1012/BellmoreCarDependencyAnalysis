# Layout handoff: Bellmore 11710 Car Dependency Study

This note starts a new chat whose only job is the static map layouts (the "map story"). Read it in full before
making changes. The analysis chat owns the data; this chat owns cartography.

## Division of labor

| Analysis chat (data) | Layout chat (cartography, this one) |
|---|---|
| Finds and pulls datasets; Ryann confirms each new dataset before it is added | Never downloads new data. If a layout needs something not in `data/processed/`, stop and say what is needed, so Ryann can request it in the analysis chat |
| `scripts/fetch/`, `scripts/pipeline/`, `data/raw/`, `data/processed/` | `layouts/`, `data/manual/mapNN_label_positions.json`, `outputs/maps/` |
| Interactive MapLibre map (`web/`) and the GeoPackage (`outputs/gis/`) | 17 × 11 in PDFs and PNGs, the label editor (`tools/label_editor/`) |

The handoff between the two is `data/processed/`. When the analysis chat changes data, Ryann brings a fresh copy of
the repo (zip or GitHub); re-render every layout and check it still reads well. Treat `data/processed/` as read-only.

## Getting started

```bash
unzip bellmore-11710-car-dependency.zip && cd bellmore-11710-car-dependency   # or git clone
pip install -r requirements.txt            # add --break-system-packages in a managed Python
python3 layouts/build_story.py     # every page in story order, run from the repository root
```

Layouts read only `data/processed/` (plus `data/manual/` for label overrides), so `data/raw/` is not needed.
Fira Sans ships in `layouts/fonts/` (SIL Open Font License) and is registered by `template.py`, so output matches on any
machine. Re-rendering Map 2 and Map 5 unchanged should reproduce `outputs/maps/` exactly; use that as a first check.

## House style and conventions

- **Page:** Tabloid 17 × 11 in, landscape. PDF (vector, fonts embedded) plus a 300 dpi PNG, saved to
  `outputs/maps/MapNN_Short_Title.{pdf,png}`. One script per map: `layouts/mapNN_short_title.py`.
- **Projection:** every frame in NAD83 / New York Long Island (ftUS), EPSG:2263. Data in `data/processed/` is EPSG:4326
  GeoJSON; reproject on read (`gpd.read_file(p).to_crs(2263)`).
- **Credit:** exactly `Map by Jadon Schneider, December 2026` (`template.CREDIT`), bold, bottom left of the right column.
- **Series line:** `BELLMORE 11710 CAR DEPENDENCY STUDY · MAP N` in accent colour above the title (`template.SERIES`).
- **Industry-standard furniture on every map:** neatline, title and subtitle, legend, north arrow (true north, with
  grid convergence noted), scale bar in miles with feet equivalents plus the representative fraction, state-plane grid
  ticks every 5,000 or 10,000 ft, data sources, projection note (`template.CRS_NOTE`), credit, date.
- **Palette:** `template.C`. Accent `#c2410c` marks 11710 and the study's own findings; inks are near-black and greys;
  water `#cde0e8`. Map 5 uses a five-class orange ramp for vehicles per household and flat green `#a6d49a` for parks,
  with no outline. Keep new ramps consistent with this warm-accent, grey-context look.
- **Type:** Fira Sans. Titles 26 pt bold; subtitle 10.5 pt; body 8–8.3 pt; legend 7 pt; notes about 6 pt.
- **Layout pattern so far:** map frame on the left, a right column (x from about 8.05 in) with series line, title,
  subtitle, short interpretive paragraph, then stat tiles, legend, chart and notes.
- **Labels:** white halos (`template.HALO`); water labels italic, blue, with a water-coloured halo (`HALO_W`).
  Station labels italic. Keep label text out of the way of data values.

### Template API (`layouts/template.py`)

`page()` new 17 × 11 figure with neatline · `frame(fig, x, y, w, h, extent)` map frame at page inches showing an
EPSG:2263 extent, equal aspect · `scale_denominator(ax)` · `grid_ticks(ax, step)` · `north_arrow(ax, fx, fy)` returns
convergence · `scale_bar(ax, fx, fy, miles=(…))` · `inset_scale(...)` · `extent_box(ax, ext)` locator box ·
`text_block(...)` · `rule(fig, x, y, w)` horizontal rule · `line_label(ax, geom, anchor, text, …)` text along a line ·
`ll2sp(lon, lat)` / `sp2ll(x, y)` coordinate helpers · constants `C`, `HALO`, `HALO_W`, `CREDIT`, `SERIES`, `CRS_NOTE`,
`FT_PER_MI`, `PAGE_W`, `PAGE_H`.

## Map story, draft 1 (22 Dec 2026)

All 15 pages exist; see `docs/map_story_draft1_log.md` for every step and decision. New pages use `layouts/story.py`
(same frame as Map 5). The two pages below kept their layouts and were renumbered to story order.

## Maps finished before draft 1

**Map 2: Locating Bellmore** (`map02_locating_bellmore.py`, formerly Map 1). Main frame 11 × 10 in at about 1:53,000, centred on
11710, with hamlet, town and road labels; two insets on the right (New York State; New York City and Long Island,
with the 24.5 mi line to Midtown Manhattan). Finished.

**Map 5: Cars per Household** (`map05_vehicles_and_commute.py`, formerly Map 2). Finished, with these decisions from Ryann:
- Left: choropleth of average vehicles available per household by block group (ACS 2020–2024 B25044), 1:38,000.
  Classes under 1.90 / 1.90–2.09 / 2.10–2.29 / 2.30–2.49 / 2.50+. Block groups with under half their population inside
  11710 are hatched and unlabeled.
- Each value label sits at its block group's population-weighted centre (2020 blocks weighted by population inside
  11710), moved to the nearest interior point when the centre falls outside. Three were then moved by hand with the
  label editor; the legend note states this and counts them automatically.
- No label on Bellmore station (marker kept). Hamlet names auto-place to the nearest clear spot.
- Parkland flat green, no outline. As rendered it reads `parks_nassau.geojson`; switch it to `parks.geojson` to include
  the 11710 pocket parks Ryann asked for (10 Dec 2026).
- Right column: stat tiles (2.14 / 1.91 / 1.24 vehicles per household for 11710 / Nassau / NYS), legend, and a
  grouped bar chart of means of transportation to work (B08301) for 11710, Nassau and NYS, with 90% MOE whiskers on
  11710 and "Worked from home" set apart as not a trip.

## Moving labels by hand (label editor)

Map 5 sends every map label through `put(id, group, x, y, text, …)`, which applies overrides from
`data/manual/map05_label_positions.json` (`{label id: [x_ft, y_ft]}`). To let Ryann drag labels:

```bash
python3 layouts/map05_vehicles_and_commute.py --workspace   # unlabeled frame + label list to build/label_editor/
python3 tools/label_editor/build_editor.py map05             # build/label_editor/map05_editor.html
```

Publish that HTML as an artifact; Ryann drags labels, presses "Copy positions" and pastes the JSON back. Merge it into
the override file (keep existing entries unless she resets them) and re-render. New maps should copy the same `put()`
pattern and `--workspace` export so the editor works for them too. Map 2 and the draft-1 pages do not use the registry yet.

## Data in `data/processed/` (all EPSG:4326 GeoJSON unless noted)

| File | Contents and key fields |
|---|---|
| `zcta11710.geojson` | 11710 boundary (`kind='zcta'`; land `aland`, water `awater` in m²) and a web-map mask (`kind='mask'`) |
| `blocks11710.geojson` | 445 2020 blocks clipped to 11710: `geoid`, `pop`, `hu`, `d` (people/sq mi), `pin` (pop inside) |
| `parcels.geojson` | 11,747 parcels: `a` address, `c` class code, `g` class group, `ac` acres, `pp` residents (dasymetric), `w15`/`b15`/`l15` daily-needs categories within 15 min walking / any-road bike / low-stress bike, `wt`/`bt`/`lt` minutes to each of 8 categories (99 = none) |
| `acs11710.geojson` | 38 block groups, ACS 2020–2024: `inc` median household income (250001 = $250k+), `hh`, `vph` vehicles per household, `zeroveh` and `veh2p` (% households), `workers`, `drove`, `alone`, `transit`, `rail`, `walkbike`, `wfh` (% workers), `tt_mean` minutes, `tt45` (% 45+ min), `ib_*` income bands (%), `brk` 16 B19001 counts, `w` share of population inside 11710 |
| `acs_tracts.geojson` | 10 tracts, commute mode by earnings (B08119): `car_lt25`, `car_25_50`, `car_50_75`, `car_75p`, … |
| `acs_zcta_comparison.json` | Census Reporter tables B01003, B08301, B08303, B11001, B19013, B25044 for 11710, Nassau, NYS (`keys` maps names to geo ids) |
| `epa_walk.geojson` | EPA National Walkability Index by block group: `nwi`, `int`, `mix`, `vmt` |
| `transit_routes.geojson` | LIRR Babylon Branch and NICE bus routes; `kind='route'` lines (with colour, offset `off` for shared corridors) and `kind='group'` |
| `../gtfs_11710/*.zip` | Dated GTFS feeds cut to the routes through 11710 (LIRR Babylon and Montauk; NICE n19, n19X, n54, n55, Mini Mile), with a manifest per date. The `2026-12-10` set matches the analysis |
| `transit_stops.geojson` | 52 stops: `rail`, weekday/Sat/Sun departures `f_wk`/`f_sat`/`f_sun`, midday headway `f_hw` (min), first/last (`f_first`, `f_last`, minutes after midnight), `cpop` residents in walkshed |
| `catchment.geojson` | Street-network walksheds: `kind` `bus` / `rail` polygons (with `pop`) and `bus-street` / `rail-street` lines |
| `destinations.geojson` | 148 daily-needs destinations: `cat` (8 categories), `name`, `in` |
| `fifteen_summary.json` | 15-minute access summary: % residents reaching each category, all 8, by mode |
| `design.geojson` | Rail-corridor crossings (`names`) and dead ends (`kind='deadend'`) |
| `parking.geojson` | Surface parking lots near the station: `ac`, `access` |
| `crashes.geojson` | Fatal crashes 2018–2023: `year`, `kind`, `killed`, `inside` |
| `aadt.geojson` | NYSDOT 2019 traffic volumes: `name`, `aadt`, `fc` class |
| `parks.geojson` | **All parkland; use this one for parks.** Nassau County's parks layer plus 7 pocket parks inside 11710 that it misses, taken from park-class parcels (590, 962, 963): East Bay Park (Karen St), Randy Lane Park, a Shore Rd park, a Sunrise Hwy county strip and small Merrick Rd pieces. Fields: `source`, `name`, `owner`, `type`, `class_code`, `address`, `acres` |
| `parks_nassau.geojson` | Nassau County parks layer alone (input to `parks.geojson`): `pkname`, `owner` (NC county, TOH Town of Hempstead, …), `facilitytype` (PK park, PS preserve), `acreage` |
| `ref_places.geojson` | Census places (CDPs, villages) near 11710: `NAME` |
| `ref_county_subdivisions.geojson` | Nassau towns and cities: `NAME` (Hempstead, Oyster Bay, …) |
| `ref_water.geojson` | Census TIGER area water near 11710: `FULLNAME` (input to step 47) |
| `water.geojson` | Water the maps draw: TIGER plus USGS NHD canals and creeks TIGER lacks (step 47): `FULLNAME`, `MTFCC`, `source` |
| `ref_roads.geojson` | Primary `S1100` and secondary `S1200` roads near 11710: `FULLNAME`, `MTFCC` |
| `ref_states.geojson`, `ref_counties.geojson` | Cartographic boundaries for insets |
| `ref_lirr_network.geojson`, `ref_lirr_stations.geojson` | Whole LIRR network and every station (`name`) |
| `ref_streets_osm.geojson` | OpenStreetMap drivable streets near 11710: `highway`, `name` (texture layer) |

Headline numbers for map text are in the root `README.md` ("Key findings"); quote them from there or recompute from
these files, never from memory.

## Sources to credit (as used)

ACS 2020–2024 5-year via Census Reporter · Census 2020 blocks and ZCTA · Census 2024 TIGER/Line (places, county
subdivisions, roads, water) and 2024 cartographic boundaries · MTA LIRR GTFS and NICE Bus GTFS · OpenStreetMap
contributors (ODbL) · Nassau County GIS (parcels, parks) · EPA Smart Location Database · Nassau County DOH crash data ·
NYSDOT 2019 AADT (NYS DEC copy).

## Possible next layouts (suggestions, not decisions)

Walking reach of transit (street walksheds vs straight-line circles) · how often the buses come (stop frequency) ·
15-minute neighbourhood, walk vs low-stress bike · income and commute mode by earnings · the station area: parking
vs buildings and the rail-corridor barrier · traffic volumes and fatal crashes. Ryann decides the order and content.

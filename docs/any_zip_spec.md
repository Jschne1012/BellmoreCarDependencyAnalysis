# Any-ZIP specification: map-story sections 1–5

How each page in sections 1–5 is rebuilt for any US ZIP code from one input, its 5-digit ZIP. Each step names the
Bellmore script it comes from, or says **new** where the any-ZIP version needs new code. Section 6 (synthesis and the
zoning proposal) is documented in [`transformation_log.md`](transformation_log.md) as it is built and stays
Bellmore-only.

## Study area setup

1. **ZIP to ZCTA.** Look up the Census 2020 ZCTA with the same code (TIGERweb). PO-box-only and single-building ZIPs have no ZCTA; the run stops with that message. Generalize `10_zcta_boundary.py`.
2. **Geography lookup (new).** State, every county the ZCTA touches, and comparison geographies: the county holding the largest share of the ZCTA's 2020 population, and the state.
3. **State Plane CRS (new).** Query the EPSG database through pyproj (`pyproj.database.query_crs_info` with the ZCTA bounding box as area of interest, `contains=True`). Keep plain NAD83 State Plane zones (not HARN or 2011), take the smallest area of use, prefer the feet version where EPSG publishes one. If the ZCTA crosses a zone line, use the zone holding more of its land area. Fallback: NAD83 / UTM. Replaces the fixed EPSG:2263 in `projlib.py` and `layouts/template.py`.
4. **Search windows**, computed, never typed:
   - network and destinations: ZCTA + 3 mi (a 15-minute bike ride is about 2.3 mi);
   - transit stops: ZCTA + 0.5 mi;
   - context layers: ZCTA + 25% of its width on every side;
   - basemap: z8–11 over the county, z12–14 over the network window.
5. **Service days.** A Wednesday, Saturday and Sunday inside every GTFS feed's service window, skipping federal holidays. Generalize `23_stop_frequency.py`.
6. **Config.** `config/<zip>.json`: ZIP, ZCTA GEOID, state and county FIPS, comparison geographies, EPSG and unit, windows, service days, ACS release (pinned), FARS years, title, series line, credit line. Committed, so every run repeats exactly.

| Feature type | Clipping rule | Bellmore script |
| --- | --- | --- |
| Parcels or buildings | Kept when an interior point is inside the ZCTA | `11_parcels.py` |
| Census blocks | Clipped; kept with ≥ 2% of area inside; population inside = population × area share | `12_blocks.py` |
| Block groups, tracts | Clipped; kept when any block inside has residents; share of population inside stored as `w` | `40_acs_block_groups.py` |
| Transit lines | Clipped to the ZCTA | `20_gtfs_routes_stops.py` |
| Transit stops | Inside, plus outside stops whose walking distance reaches in | `22_nearby_stops.py` |
| Crashes | Inside the ZCTA + 1,300 ft | `43_fatal_crashes.py` |

## Section 1: Setting

| Step | Transformation | Parameters | Output | Bellmore script |
| --- | --- | --- | --- | --- |
| 1.1 | ZCTA boundary and outside mask | Mask = box around the state minus the ZCTA | `zcta<zip>.geojson` | `10_zcta_boundary.py` |
| 1.2 | Bundle OpenFreeMap Liberty basemap | Tile windows from config | `web/` | `fetch_basemap.py` |
| 1.3 | Cover text from config | Title, series line, credit | cover | new |
| 1.4 | Census 2024 cartographic and TIGER context layers for the run's state and counties | FIPS from config | `data/raw/census/` | `fetch_census.sh` |
| 1.5 | Keep features intersecting the context window | Whole features kept | `ref_*.geojson` | `45_reference_layers.py` |
| 1.6 | Rail lines and stations from all GTFS feeds (route type 0, 1, 2) | | `ref_rail_*.geojson` | `45_reference_layers.py` (generalize) |
| 1.7 | Line to the nearest principal city of the metro area (Census CBSA principal cities), replacing the fixed Midtown Manhattan line | Measured in State Plane feet, shown in miles | locator inset | new |
| 1.8 | 2020 blocks (POP100, HU100) intersecting the ZCTA | Query buffer 0.0005°, simplify 0.0003° | `blocks_2020_raw.geojson` | `fetch_blocks.py` |
| 1.9 | Clip blocks; density; population inside | Drop < 2% or < 100 m² inside | `blocks<zip>.geojson` | `12_blocks.py` |
| 1.10 | Residential building footprints (Overture Maps buildings) | ≥ 40 m²; class residential where tagged, otherwise untagged buildings outside commercial or industrial land use | `data/raw/buildings/` | new |
| 1.11 | Dasymetric population on buildings: block residents weighted by footprint area × floors (1 if unknown); blocks without buildings fall back to the block's interior point | Totals equal block population | population points | new; replaces `13_population_to_parcels.py` nationally |
| 1.12 | Median household income (B19013) by block group | ACS release from config | `acs<zip>.geojson` | `40_acs_block_groups.py` |

Check for 1.11: run on Bellmore and compare with the parcel method. The share of residents within walking distance of transit (28.8% with parcels) should move by no more than 1 percentage point.

## Section 2: Built for driving

### Land use and zoning

| Step | Transformation | Parameters | Output | Bellmore script |
| --- | --- | --- | --- | --- |
| 2.1 | Annual NLCD land cover, 30 m GeoTIFF, for the network window | Latest year | `data/raw/nlcd/` | new |
| 2.2 | **Raster:** reproject to State Plane, clip to the ZCTA | Nearest neighbour; cell 98.4 ft; fixed origin; cell counts by centre | `nlcd_<zip>.tif` | new |
| 2.3 | **Raster:** reclass and tabulate area share | 21 open space, 22 low, 23 medium, 24 high intensity; the rest grouped as undeveloped or water | class table | new |
| 2.4 | OSM land-use polygons (residential, commercial, retail, industrial) with building footprints | Intersected with the ZCTA | `landuse.geojson` | new (Bellmore: parcel classes) |
| 2.5 | Intersections, dead ends, crossings of major barriers (rail lines, limited-access roads) | Intersections clustered within 49 ft; crossings grouped within 131 ft | `design.geojson` | `34_street_design_parking.py` (generalize barrier) |
| 2.6 | Surface parking vs building footprint within ½ mile of each rail station | Acres | `parking.geojson` | `34_street_design_parking.py` |
| 2.7 | Zoning districts from the National Zoning Atlas where covered; otherwise the panel reads "Zoning not mapped for this area" | Coverage checked per run | `zoning.geojson` or flag | new |

### How residents commute

| Step | Transformation | Parameters | Output | Bellmore script |
| --- | --- | --- | --- | --- |
| 2.8 | ACS B19013, B25044, B08301, B08303, B01003, B11001, B19001 for block groups, ZCTA, county, state; B08119 for tracts | Release pinned in config | `data/raw/acs/` | `fetch_census.sh` |
| 2.9 | Vehicles per household; % zero and 2+ vehicles | 5+ counted as 5 | `vph`, `zeroveh`, `veh2p` | `40_acs_block_groups.py` |
| 2.10 | Commute shares (B08301); mean travel time (B08303 midpoints) | Midpoints 2.5 … 100 min | `drove` … `tt45` | `40_acs_block_groups.py` |
| 2.11 | Commute by earnings (B08119) by tract | Under $25k, $25–50k, $50–75k, $75k+ | `acs_tracts.geojson` | `41_acs_income_and_commute.py` |
| 2.12 | Hatch block groups with < 50% of population inside; labels at population-weighted centres | 50% | layout | `map02_vehicles_and_commute.py` |

### Traffic and safety

| Step | Transformation | Parameters | Output | Bellmore script |
| --- | --- | --- | --- | --- |
| 2.13 | FHWA HPMS sections with AADT for the state, intersecting the ZCTA | Latest HPMS year; year kept per segment | `data/raw/hpms/` | new (replaces NYSDOT 2019) |
| 2.14 | Clip to ZCTA + 130 ft; names from HPMS route fields; fixes from `data/manual/<zip>/road_names.json` | Drop pieces < 66 ft | `aadt.geojson` | `44_traffic_volumes.py` (generalize) |
| 2.15 | NHTSA FARS accident and person files for configured years and the state | Years from config | `data/raw/fars/` | new (replaces Nassau DOH) |
| 2.16 | Crashes with valid coordinates inside ZCTA + 1,300 ft; pedestrian / cyclist / occupant from person type; count those without coordinates | | `crashes.geojson` | `43_fatal_crashes.py` (generalize) |

## Section 3: Getting to work

| Step | Transformation | Parameters | Output | Bellmore script |
| --- | --- | --- | --- | --- |
| 3.1 | Every GTFS Schedule feed whose bounding box meets the transit window, via the Mobility Database API; record feed id, dataset id, SHA-256, service window | ZCTA + 0.5 mi | `data/raw/gtfs/<feed>/` | new (replaces fixed URLs) |
| 3.2 | Shapes clipped and merged per route; stops inside with at least one trip | 6 decimals | interim | `20_gtfs_routes_stops.py` |
| 3.3 | One centreline per route; shared corridors stored once | Tolerance 39 ft; segments 33 ft; shared run ≥ 3 segments; leftovers < 197 ft dropped | `transit_routes.geojson` | `21_route_overlaps.py` |
| 3.4 | Optional route merges from `data/manual/<zip>/route_merges.json` | Bellmore: Babylon + Montauk | same | `21_route_overlaps.py` (move hard-coded merge) |
| 3.5 | Departures, headways, first/last per stop on config service days | Midday 9–3; frequent ≤ 15 min | `f_*` | `23_stop_frequency.py` |
| 3.6 | No feed in window: no-transit page variant; walkshed steps skipped | | layout variant | new |
| 3.7 | Stops inside plus outside stops reaching in | Bus 1,320 ft; rail, subway, light rail 2,640 ft (pending decision) | `catch_stops.json` | `22_nearby_stops.py` |
| 3.8 | Walking network from OSM | Feet in State Plane | `osmnets.pkl` | `30_osm_networks.py` |
| 3.9 | Snap stops to edges; network distance from all stops | Access walk counts | reached lines | `31_walksheds.py` |
| 3.10 | Walkshed = land within 164 ft of reached streets, smoothed; optional cuts from `data/manual/<zip>/walkshed_edits.json` | Close 115 ft, open 66 ft | `catchment.geojson` | `31_walksheds.py` |
| 3.11 | Residents inside, per stop and per route | Population points from 1.11 | `pop`, `cpop` | `31_walksheds.py` |
| 3.12 | Straight-line circles for comparison | 1,320 / 2,640 ft | `stats.straight` | `32_straight_line_catchment.py` |

## Section 4: Daily needs

| Step | Transformation | Parameters | Output | Bellmore script |
| --- | --- | --- | --- | --- |
| 4.1 | OSM points of interest for the network window | `OVERPASS_URL` mirror | `pois.json` | `fetch_osm.py` |
| 4.2 | Sort into 8 categories (table below); drop private parks | Centre of ways and relations | destinations | `33_fifteen_minute_access.py` |
| 4.3 | Destinations within ZCTA + 1,500 ft for the map | | `destinations.geojson` | `33_fifteen_minute_access.py` |
| 4.4 | Snap homes and destinations to the network | Destinations > 984 ft away dropped | | `33_fifteen_minute_access.py` |
| 4.5 | Network time to nearest destination per category | Walk 3 mph; cut-off 7,874 ft | minutes | `33_fifteen_minute_access.py` |
| 4.6 | Categories within 15 min; minutes per category (99 = none) | 15 min | `w15`, `wt` | `33_fifteen_minute_access.py` |
| 4.7 | Population-weighted summary | | `fifteen_summary.json` | `33_fifteen_minute_access.py` |
| 4.8 | Values carried to buildings (national) or parcels (Bellmore) | | layout input | new |
| QA | Compare category counts with Overture Maps places; flag categories where OSM has under half of Overture's count | | page note | new |

| Category | OpenStreetMap tags |
| --- | --- |
| Groceries | `shop` = supermarket, greengrocer, grocery |
| Pharmacy | `amenity=pharmacy`, `shop=chemist` |
| School | `amenity=school` |
| Park or playground | `leisure` = park, playground |
| Library | `amenity=library` |
| Healthcare | `amenity` = clinic, doctors, hospital; `healthcare` = clinic, doctor, hospital, centre |
| Café or restaurant | `amenity` = cafe, restaurant, fast_food; `shop` = bakery, deli |
| Post office or bank | `amenity` = post_office, bank |

## Section 5: By bike

| Step | Transformation | Parameters | Output | Bellmore script |
| --- | --- | --- | --- | --- |
| 5.1 | Any-road cycling network | Largest connected piece | `bike` graph | `30_osm_networks.py` |
| 5.2 | Low-stress network: no trunk, primary, secondary without bike facility; no tertiary > 30 mph without one; crossing allowed | Untagged tertiary = 30 mph | `low` graph | `30_osm_networks.py` |
| 5.3 | Network time per category on both networks | 9.3 mph; cut-off 24,606 ft | `b15`, `bt`, `l15`, `lt` | `33_fifteen_minute_access.py` |
| 5.4 | % reaching all 8 within 15 min, any road vs low-stress | | `fifteen_summary.json` | `33_fifteen_minute_access.py` |
| 5.5 | Low-stress islands: residents reaching no category | First value of low-stress `dist` | summary | `33_fifteen_minute_access.py` |
| 5.6 | Walk vs bike panels, same classes | 0–8 categories | layout | new |

## Layout rules for any ZIP

House style from `layouts/HANDOFF.md` (tabloid 17 × 11 in, Fira Sans, palette, standard map furniture, parks flat
green with no outline labelled "Parkland") is unchanged. Computed per run: frame extent (ZCTA bounding box + 5%,
widened to the frame, scale rounded to a round denominator), grid tick step (4–8 ticks a side), projection note,
series line and credit (from config), output path `outputs/<zip>/maps/`. Label overrides live in `data/manual/<zip>/`.

## National data sources

| Input | Bellmore | Any ZIP |
| --- | --- | --- |
| Boundary, blocks, context | Census TIGERweb, TIGER/Line, cartographic files | Same |
| ACS | Census Reporter, `latest` | Same tables, release pinned |
| Walkability | EPA Smart Location Database v3 | Same |
| Streets, destinations, parking | OpenStreetMap | Same, computed window |
| Projection | EPSG:2263 | State Plane zone from the EPSG database |
| Parcels | Nassau County GIS | Overture Maps buildings (population); OSM land use and Annual NLCD (land use) |
| Parks | Nassau County parks + park-class parcels | OSM parks and protected land |
| Zoning | Not yet sourced (Town of Hempstead) | National Zoning Atlas where covered |
| Transit | MTA LIRR, NICE Bus GTFS | Mobility Database |
| Traffic | NYSDOT 2019 AADT | FHWA HPMS |
| Crashes | Nassau County DOH | NHTSA FARS |

A national run on 11710 will not match the published Bellmore results exactly, because six inputs change. The
published study keeps its local sources; the national run on 11710 is the test case, with every difference logged.

## Known gaps

- Zoning: no national dataset; National Zoning Atlas coverage is partial.
- Parcels: no free national layer; building footprints cannot separate unit counts unless floors or units are tagged.
- NLCD 30 m cells are coarser than a lot; ZIP-wide summary only. Lower 48 states and Hawaii only.
- HPMS years and coverage vary by state; local-street AADT is often estimated.
- FARS is fatal crashes only; some records lack coordinates.
- Agencies without public GTFS are missed; demand-response service is left out.
- OpenStreetMap completeness varies, so 15-minute and low-stress scores can be pessimistic.
- ACS margins of error grow in small ZCTAs; print the margin when it exceeds 20% of the estimate.
- Hand edits do not carry over; each ZIP needs its own review.

## Open decisions

- Class breaks: fixed national breaks, or breaks from the comparison county's block groups?
- Walking distance for light rail and bus rapid transit: ½ mile or ¼ mile? Step 3.7 assumes ½ mile until decided.
- Composite method for "Where need is greatest" (section 6).

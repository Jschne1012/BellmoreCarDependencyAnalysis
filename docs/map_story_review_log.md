# Map story, review round: step log (28 December 2026)

Every step taken after the draft-1 review (an independent agent read all 15 pages and listed must-fix items and
improvements). Ryann asked for every must-fix item and every improvement, a rebuilt PDF, and noted that **the LIRR runs on
an elevated viaduct through 11710, so no crossing points are needed**. Output: `outputs/maps/Bellmore_11710_Map_Story.pdf`
(vector, 18 MB) and `outputs/maps/Bellmore_11710_Map_Story_small.pdf` (150 dpi images, 7 MB, for email). Draft 1's
step log is `docs/map_story_draft1_log.md`.

Rebuild everything: `bash scripts/fetch/fetch_all.sh`, `bash scripts/run_pipeline.sh`, `python3 layouts/build_story.py`.

## Decisions

| # | Question | Decision |
| --- | --- | --- |
| R1 | LIRR crossings | None mapped: the line is on a viaduct and streets pass under it (Ryann). Map 4 crossing symbols and tile removed; Maps 8 and 15 say so |
| R2 | Grocery undercount | Add NYS Retail Food Stores with 5,000 sq ft or more not already in OpenStreetMap (Ryann, recommended option) |
| R3 | Healthcare undercount | Add primary-care physicians from CMS NPPES, geocoded with the Census geocoder; drop the vet hospital OpenStreetMap tagged as healthcare (Ryann, recommended option) |
| R4 | LIRR frequency | Count trains toward the city only (GTFS direction 1). Draft 1's "every 14 minutes" counted both directions |
| R5 | Scenario B store types | Groceries and pharmacies. Healthcare dropped: with NPPES it is already within a 15-minute walk of 93% |
| R6 | People per new apartment (Map 14) | 2.0, stated on the page as an assumption |
| R7 | Colour rule | Warm orange = need or car dependence; cool blue-green = access; purple-grey = density |
| R8 | Output names | `Draft1` dropped from the PDF name; Map 11 renamed "By Bike on Quiet Streets" |

## Data and pipeline steps

| Step | What was done | Files |
| --- | --- | --- |
| P1 | Ryann pushed GTFS snapshots (`data/gtfs_11710/`, 10 and 28 Dec 2026). The 10 Dec snapshot is the feed the analysis uses; it was unpacked to `data/raw/gtfs/lirr` and `nice` (not committed) because this workspace had no raw copy | `data/gtfs_11710/*_2026-12-10.zip` → `data/raw/gtfs/` |
| P2 | New step 24: Bellmore departures by direction (weekday, Saturday, Sunday; per hour by period; midday wait). Westbound: 60 weekday trains, midday every 28 min; per hour 4.0 am peak, 2.2 midday, 2.8 pm peak, 2.6 night. Added to `run_pipeline.sh` | `scripts/pipeline/24_station_direction.py` → `data/processed/lirr_bellmore_direction.json` |
| P3 | Checked n19 weekend service in the NICE calendar: Saturday runs n54/n55 only, Sunday n55 only. The "no Sunday bus" figure (21 of 37 stops) stands | — |
| P4 | New fetch: NYS Retail Food Stores (data.ny.gov 9a8c-vfzj; licence types A+B+C, 5,000 sq ft or more) and CMS NPPES API v2.1 (NPI-1; Family Medicine, Internal Medicine, Pediatrics, General Practice; one per practice address) for ZIPs 11710, 11566, 11793, 11554, 11756; Census batch geocoder matched 142 of 154 addresses. Added to `fetch_all.sh` | `scripts/fetch/fetch_supplementary_destinations.py` → `data/raw/supplement/`, `data/processed/supplementary_destinations.geojson` |
| P5 | Shared destination loader: drops veterinary places; adds a supplementary grocery unless an OpenStreetMap grocery is within 300 ft; adds a practice only on a non-residential 11710 parcel, or outside 11710 within 150 ft of a trunk-to-tertiary road, and not within 150 ft of an OpenStreetMap health place (home offices left out) | `scripts/pipeline/destlib.py` |
| P6 | Re-downloaded OpenStreetMap land use and parking (28 Dec; two Overpass 504s, then success) | `data/raw/osm/landuse.json` (not committed) |
| P7 | Reran step 13 (residents on parcels; 4 fallback blocks, 39 residents, at block centres) | `data/processed/parcels.geojson`, `data/interim/pop_fallback.json` |
| P8 | Reran step 33 with destlib: 4 groceries and 88 practices added (6 and 16 duplicates skipped, 36 home offices left out). Walk: all 8 types 11.2% → 17.2%, average 4.38 → 5.25 types, groceries 37.1% → 51.4%, healthcare 27.3% → 93.1%. Low-stress bike all 8: 62.1% → 65.4%; islands 2,251 | `scripts/pipeline/33_fifteen_minute_access.py` → `fifteen_summary.json`, `destinations.geojson`, `parcels.geojson` |
| P9 | Step 34 now divides by land area (ZCTA ALAND, 4.86 sq mi), not total area: 152 intersections per sq mi (737; 195 dead ends); station-area parking 33.0 ac vs 18.8 ac of commercial buildings | `scripts/pipeline/34_street_design_parking.py` → `design.geojson`, `parking.geojson` |
| P10 | Reran steps 22, 31, 32 so the walksheds use the same 22 Dec street network as steps 33 and 60: within a walk of transit 10,120 → 10,184 (29.0%); bus 8,676; station 2,928; straight-line 13,071 unchanged. `transit_stops.geojson` unchanged | `catchment.geojson`, `data/interim/catch_stops.json` |
| P11 | Reran step 60 with destlib, groceries and pharmacies: groceries 51.4% → 59.4% → 65.7% → 71.0% (G1 2036 Bellmore Ave, station tier; G2 2650 Merrick Rd; G3 1069 Bellmore Ave); pharmacy 37.2% → 53.9% → 64.2% → 68.5% (P1 1762 Newbridge Rd; P2 1173 Bellmore Rd; P3 1149 Newbridge Rd, all bus tier). Homes unchanged (1,606 / 3,212 / 4,818) | `change_scenario.json`, `change_sites.geojson` |

## Layout steps

| Step | Page | Changes |
| --- | --- | --- |
| Y1 | all | `story.py`: Merrick Rd and Bellmore Ave come from OpenStreetMap main roads (Census lacks them here); road labels fail loudly if they match no road; station labels on by default; series line shows the part name; shared colours `ACCESS5`, `GAPC`, `NEED_RED`, `NORES`; `CENSUS_POP` 35,155; `chart_top()` sets each chart's top from the legend bottoms; `overlay(skip_labels=…)` |
| Y2 | 1 | Hero map is the access-gap overlay (cool = no gap, warm = gaps); Census population in the text; contents updated |
| Y3 | 2 | Merrick Rd and Bellmore Ave added from OpenStreetMap; land area 4.9 sq mi; Merrick Rd label moved west of the ZIP, clear of WANTAGH and the Merrick station label |
| Y4 | 3 | Purple-grey density ramp; Census population; chart top follows the legend |
| Y5 | 4 | No rail crossings (viaduct); new colours for apartments and two-family homes; vacant land hatched; dead ends as open circles; connectivity per sq mi of land; Sunrise Hwy and the parkways named as the hard edges |
| Y6 | 5 | OSM Merrick Rd and Bellmore Ave; all park polygons; part name in series line |
| Y7 | 6 | One bar per street (NY 105 = Jerusalem Ave, NY 106 = Newbridge Rd); Southern State Pkwy moved to a note; breaks 5,000 / 15,000 / 25,000 / 60,000 with the lowest class as a thin grey line; fatal crashes inside the ZIP in the accent colour, 1.3× larger; Newbridge Rd given as 14,000–20,000 for most of its length (segments of 2,000 ft or more), up to 29,000 near the parkway |
| Y8 | 7 | Westbound LIRR figures in text, tile and chart; n54 and n55 drawn as one line; route tags along each line; colour-blind-safe route colours; stops with a dark outline |
| Y9 | 8 | Viaduct wording (dead ends, canals and parkways stretch walks, not the rail line); "homes outside both" in mid-grey; circle edges 1 pt dark-grey dashes; station tile in residents; population wording "placed on homes" |
| Y10 | 9 | New sources in legend and notes; groceries as large accent discs with a white ring; symbols 25% larger; tiles for groceries, pharmacy and doctors |
| Y11 | 10 | Five classes (0–2, 3–4, 5–6, 7, all 8) in cool greens; the 0–8 chart keeps all bars, coloured by class; wording "most errands are too far to walk"; geography checked against the map (two or fewer: north of the parkway and the far-south waterfront) |
| Y12 | 11 | Retitled "By Bike on Quiet Streets" (script and outputs renamed); four classes with islands in warm orange; dumbbell chart walk → quiet-street bike with values; any-road figure moved to a note; note on parks and healthcare scoring slightly lower by bike |
| Y13 | 12 | Gap colours (`GAPC`); chart of gap combinations (transit only 14,578; none 9,110; transit + walking 8,550; transit + bike 1,659; bike only 1,030; all three 185); wording "few everyday trips are practical without a car"; parcel total explained |
| Y14 | 13 | 1:12,000 inset of the station area and Merrick Rd with street labels and a locator box; dark hatching for parking on map and legend; solid walkshed edges; "Other streets (42), 13.8 ac" bar |
| Y15 | 14 | Pharmacies replace clinics (P1–P3, leader lines off labels); "small-format grocer" wording; corridor note (all pharmacy sites and two grocery sites on bus corridors); transit effect at 2 people per apartment (29% → 40% near transit); visible "Homes today" swatch; "What would help" box with five actions tied to pages |
| Y16 | 15 | Series line "Page 15 · Methods"; EPA and OpenFreeMap removed; NYS Retail Food Stores, CMS NPPES and the Census geocoder added; repository address; definitions band (gap rule, low-stress rule, residents on homes, candidate site, train frequency, supplementary destinations, viaduct, scenario densities); shorter page list; limitations updated |
| Y17 | build | Output renamed `Bellmore_11710_Map_Story.pdf`; email copy `_small.pdf` from the 300 dpi PNGs at 150 dpi, JPEG quality 80 |
| Y18 | check | Every page rendered and viewed; two contact sheets checked; fixes made during the check: Map 6 note line break, Map 7 and 10 notes shortened to clear the credit, Map 8 and 12 paragraphs re-broken, Map 13 inset moved off the ZIP edge, Map 14 note moved off the action box |

## Layout transformations added

| Id | Page | Transformation | Parameters |
| --- | --- | --- | --- |
| L7b | 6 | Street names merged before taking each street's highest AADT | NY 105 → Jerusalem Ave; Newbridge Rd (NY 106) → Newbridge Rd |
| L11b | 13 | Inset of the station area and Merrick Rd | 1:12,000; centre (1,115,930, 182,520) ft; 2.62 × 2.75 in |

## Follow-up, 30 December 2026: Bellmore Creek and Map 9 water

Ryann noticed that the canal on the eastern edge of 11710 was missing from every map, and that Map 9 coloured the water
inside the ZIP grey.

| Step | What was done | Files |
| --- | --- | --- |
| F1 | Diagnosis: south of Merrick Rd the ZIP's eastern edge follows Bellmore Creek, a tidal canal. Census TIGER area water (the only water layer) has none of it, nor the residential canals beside it (Kopf, Clubhouse, Alder, Beach, Boundary). OpenStreetMap has only centrelines there (checked with a new `water` download in `fetch_osm.py`). The USGS NHD estuary polygon covers the creek's whole length | `scripts/fetch/fetch_osm.py` (`water` option) → `data/raw/osm/water.json` (diagnostic, not committed) |
| F2 | New fetch: NHD large-scale Waterbody (layer 12) and Area (layer 9) polygons from The National Map, same area as step 45. Added to `fetch_all.sh` | `scripts/fetch/fetch_nhd.py` → `data/raw/nhd/` (not committed) |
| F3 | New step 47 (transformation W1): TIGER area water plus the NHD estuary, ponds, reservoirs, stream/river, canal and bay polygons TIGER lacks; pieces opened by 8 ft to drop shoreline slivers, under 0.25 ac dropped, simplified to 3 ft. Adds 59 acres of water inside 11710. Added to `run_pipeline.sh` | `scripts/pipeline/47_water.py` → `data/processed/water.geojson` |
| F4 | Maps read `water.geojson`. Nassau parcels run out into the canals (447 waterfront parcels overlap the new water, median 8% of each), so water is now drawn over the data fills at zorder 5.3, under roads, outlines, symbols and labels; `overlay()` draws it, so every story page gets it. Shorelines drawn from the dissolved water, so TIGER and NHD pieces show no seams | `layouts/story.py` (`draw_water_edges`, `overlay`) |
| F5 | Map 9: the light ZIP fill is now cut to land, so water inside 11710 stays blue | `layouts/map09_daily_destinations.py` |
| F6 | Maps 2 and 5 (own base code): same water layer and dissolved shoreline; Map 2's ZIP highlight cut to land. Map 13 inset: water drawn over its data too | `map02_locating_bellmore.py`, `map05_vehicles_and_commute.py`, `map13_where_change_fits.py` |
| F7 | Source notes credit USGS NHD for water (Maps 2–7; Map 15 sources list). No analysis numbers change: walksheds, access and land-use acres are parcel and street based | layouts |

## Open items

- NICE data has no stated licence: keep the repository private, or ask NICE (see `data/gtfs_11710/README.md`) before publishing NICE files.
- Deferred improvements: a "who can't drive" block (ACS age and disability tables), LODES commute flows, and a QR code to the repository.
- Zoning districts (Town of Hempstead) would let Maps 13–14 use real zoning.
- Hand label placement on pages 3–15 has not been done; labels are placed by rule.

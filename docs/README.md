# Documentation

Every data and raster transformation in this project is documented. Pages in map-story sections 1–5 are specified
so the same set of pages can be rebuilt, in the same format, for any US ZIP code.

| File | What it holds |
| --- | --- |
| [`transformation_log.md`](transformation_log.md) | Every transformation the December 2026 Bellmore run performs, from download to layout, in run order, with parameters and expected results |
| [`any_zip_spec.md`](any_zip_spec.md) | How sections 1–5 run for any ZIP: study-area setup, national data sources, step-by-step transformations per page, layout rules, gaps |

## Map story (working storyline: follow everyday trips)

| Part | Pages | Reproducible for any ZIP |
| --- | --- | --- |
| 1 · Setting | Cover, Where is it?, Who lives here | Yes |
| 2 · Built for driving | Land use and zoning, How residents commute, Traffic and safety | Yes; zoning only where the National Zoning Atlas covers the ZIP |
| 3 · Getting to work | Transit supply, Transit catchment | Yes, where GTFS feeds exist |
| 4 · Daily needs | 15-minute destinations, 15-minute walkshed score | Yes |
| 5 · By bike | Walk vs. bike | Yes |
| 6 · What would help | Where need is greatest, Where upzoning fits, What zoning changes add, Methods and data | No: documented, Bellmore only |

## Documentation rules

1. One script per step, numbered in run order, with a header stating its inputs, outputs and purpose.
2. Every step gets a transformation log entry (template below) before its output feeds a map.
3. No hard-coded place: ZIP, coordinates, bounding boxes, dates, agency names and file names come from the run's config.
4. Every distance, buffer and area is computed in the run's State Plane CRS. `data/processed/` stays EPSG:4326 GeoJSON.
5. Hand edits (label positions, walkshed cuts, road-name fixes) live in `data/manual/` and are logged with a reason.
6. Each run writes `run_log.json`: input file hashes, retrieval dates, feature counts and totals after every step (to build).

### Transformation log entry

| Field | What to record |
| --- | --- |
| Step | Number and script name |
| Purpose | What the step produces and which page uses it |
| Inputs | Path, source, vintage or release, retrieval date, CRS |
| Operations | Each operation in order, with the tool or function used |
| Parameters | Every number, with units |
| Output | Path, CRS, geometry type, fields added or changed |
| Checks | Feature counts, population totals, value ranges, the expected Bellmore result |
| Pages fed | Which pages use the output |

### Extra fields for raster steps

| Field | What to record |
| --- | --- |
| Source grid | CRS, cell size, extent, NoData value, data type |
| Reprojection | Target CRS, resampling method (nearest neighbour for classes, bilinear for continuous values), output cell size in feet |
| Alignment | Snap raster or origin, so repeat runs produce identical cells |
| Clip | Clip geometry and whether a cell counts by centre or by any overlap |
| Reclass | Full lookup table from source classes to map classes |

# GTFS for the study area

Dated snapshots of the LIRR and NICE Bus GTFS feeds, cut down to the routes that run through ZIP 11710.
Each zip is a complete, valid GTFS feed you can load in QGIS, R (tidytransit), Python (gtfs-kit, partridge) or any
trip planner.

- **Rule:** a route is kept when any of its trips' shapes crosses the Census 2020 ZCTA 11710 polygon; every trip of
  a kept route is kept, with the stops, shapes and calendar entries those trips use.
- **Routes:** LIRR Babylon Branch and Montauk Branch (Bellmore is the only station inside 11710); NICE n19, n19X,
  n54, n55 and the Mini Mile (37 stops inside 11710).
- **`manifest_<date>.json`:** source address, feed version, service dates, routes, trip and stop counts, and every
  stop inside 11710.

| Snapshot | What it is |
|---|---|
| `*_2026-12-10` | The feeds the analysis is built on (`data/raw/gtfs/`, downloaded 8 Dec 2026; frequencies sample 9, 12 and 13 Dec 2026) |
| `*_2026-12-28` | Fresh pull. LIRR reissued GO203_26 with service from 22 Dec 2026 (re-keyed service ids, 73 more stop times). NICE unchanged: same feed, now hosted at nicebus.com/opendata |

Make a new snapshot (downloads both feeds; full copies go to `data/raw/gtfs_snapshots/`, not tracked):

```bash
python3 scripts/fetch/fetch_gtfs_study_area.py
```

The analysis pipeline still reads `data/raw/gtfs/` and is not changed by new snapshots. Moving it to a newer feed
means updating the sample days in `scripts/pipeline/23_stop_frequency.py` and re-running the pipeline.

**Terms.** MTA developer data is free to use with attribution. NICE states no license ("Downloading NICE data
signifies acceptance of our terms of service"); keep this repository private, or check with NICE
(nicetechnology@transdev.com), before publishing the NICE files.

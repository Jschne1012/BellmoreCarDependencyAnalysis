"""Snapshot the LIRR and NICE Bus GTFS feeds, cut down to the routes that run through ZIP 11710.

A route is kept when any of its trips' shapes crosses the ZCTA 11710 boundary polygon (or, for a trip with
no shape, when it stops inside it). Every trip of a kept route is kept, so each output is a complete,
valid GTFS feed: routes, trips, stop_times, the stops they use (plus parent stations), shapes, the calendar
entries their service_ids need, agency, feed_info and transfers between kept stops.

Usage (from the repository root):
  python3 scripts/fetch/fetch_gtfs_study_area.py                  # download today's feeds and subset them
  python3 scripts/fetch/fetch_gtfs_study_area.py --from data/raw/gtfs --date 2026-12-10
                                                                   # subset feeds already on disk
Writes data/gtfs_11710/<feed>_11710_<date>.zip and data/gtfs_11710/manifest_<date>.json.
Full downloads are kept in data/raw/gtfs_snapshots/<date>/ (not tracked by Git).
The analysis pipeline still reads data/raw/gtfs/ (the 10 Dec 2026 feeds); these snapshots do not change it."""
import argparse, csv, datetime, io, json, os, sys, urllib.request, zipfile
from collections import defaultdict
import geopandas as gpd
from shapely.geometry import LineString, Point
from shapely.prepared import prep

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gtfs_sources import LIRR_URL, nice_url

OUT = 'data/gtfs_11710'


def read_zip(path):
    z = zipfile.ZipFile(path)
    tables = {}
    for n in z.namelist():
        if not n.endswith('.txt') or '/' in n.strip('/'):
            continue
        text = z.read(n).decode('utf-8-sig')
        r = csv.DictReader(io.StringIO(text))
        tables[n] = (r.fieldnames or [], list(r))
    return tables


def read_dir(path):
    tables = {}
    for n in sorted(os.listdir(path)):
        if n.endswith('.txt'):
            with open(os.path.join(path, n), newline='', encoding='utf-8-sig') as fh:
                r = csv.DictReader(fh)
                tables[n] = (r.fieldnames or [], list(r))
    return tables


def subset(tables, area):
    A = prep(area)
    T = lambda n: tables.get(n, ([], []))[1]
    stops = {s['stop_id']: s for s in T('stops.txt')}
    inside = {i for i, s in stops.items() if s.get('stop_lat') and A.contains(Point(float(s['stop_lon']), float(s['stop_lat'])))}
    pts = defaultdict(list)
    for r in T('shapes.txt'):
        pts[r['shape_id']].append((int(r['shape_pt_sequence']), float(r['shape_pt_lon']), float(r['shape_pt_lat'])))
    shape_hits = {k for k, v in pts.items() if len(v) > 1 and A.intersects(LineString([(x, y) for _, x, y in sorted(v)]))}
    stops_by_trip = defaultdict(set)
    for st in T('stop_times.txt'):
        stops_by_trip[st['trip_id']].add(st['stop_id'])
    routes = set()
    for t in T('trips.txt'):
        if (t.get('shape_id') and t['shape_id'] in shape_hits) or (not t.get('shape_id') and stops_by_trip[t['trip_id']] & inside):
            routes.add(t['route_id'])
    trips = {t['trip_id'] for t in T('trips.txt') if t['route_id'] in routes}
    services = {t['service_id'] for t in T('trips.txt') if t['trip_id'] in trips}
    shapes = {t['shape_id'] for t in T('trips.txt') if t['trip_id'] in trips and t.get('shape_id')}
    used = set().union(*[stops_by_trip[t] for t in trips]) if trips else set()
    used |= {stops[s]['parent_station'] for s in used if stops.get(s, {}).get('parent_station')}
    agencies = {r.get('agency_id', '') for r in T('routes.txt') if r['route_id'] in routes}
    keep = {
        'agency.txt': lambda r: not r.get('agency_id') or r['agency_id'] in agencies or '' in agencies,
        'routes.txt': lambda r: r['route_id'] in routes,
        'trips.txt': lambda r: r['trip_id'] in trips,
        'stop_times.txt': lambda r: r['trip_id'] in trips,
        'stops.txt': lambda r: r['stop_id'] in used,
        'shapes.txt': lambda r: r['shape_id'] in shapes,
        'calendar.txt': lambda r: r['service_id'] in services,
        'calendar_dates.txt': lambda r: r['service_id'] in services,
        'frequencies.txt': lambda r: r['trip_id'] in trips,
        'transfers.txt': lambda r: r.get('from_stop_id') in used and r.get('to_stop_id') in used,
        'feed_info.txt': lambda r: True,
    }
    out = {n: (cols, [r for r in rows if keep[n](r)]) for n, (cols, rows) in tables.items() if n in keep}
    info = dict(routes=sorted(routes), trips=len(trips), stops=len(used), stops_inside_11710=sorted(inside & used),
                shapes=len(shapes), service_ids=len(services))
    return out, info


def write_zip(path, tables):
    with zipfile.ZipFile(path, 'w', zipfile.ZIP_DEFLATED) as z:
        for n in sorted(tables):
            cols, rows = tables[n]
            buf = io.StringIO()
            w = csv.DictWriter(buf, fieldnames=cols, lineterminator='\n', extrasaction='ignore')
            w.writeheader(); w.writerows(rows)
            zi = zipfile.ZipInfo(n, date_time=(1980, 1, 1, 0, 0, 0)); zi.compress_type = zipfile.ZIP_DEFLATED
            z.writestr(zi, buf.getvalue())          # fixed timestamps: identical content gives an identical zip


def service_range(tables):
    d = [r['start_date'] for r in tables.get('calendar.txt', ([], []))[1]] + [r['end_date'] for r in tables.get('calendar.txt', ([], []))[1]]
    d += [r['date'] for r in tables.get('calendar_dates.txt', ([], []))[1]]
    return [min(d), max(d)] if d else None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--from', dest='src', help='folder holding lirr/ and nice/ GTFS folders (skip downloading)')
    ap.add_argument('--date', default=datetime.date.today().isoformat(), help='snapshot date for file names (YYYY-MM-DD)')
    a = ap.parse_args()
    z = gpd.read_file('data/processed/zcta11710.geojson')
    area = z[z.kind == 'zcta'].to_crs(4326).geometry.iloc[0]
    os.makedirs(OUT, exist_ok=True)
    manifest = dict(snapshot=a.date, study_area='Census 2020 ZCTA 11710 (data/processed/zcta11710.geojson)',
                    rule='routes with any trip shape crossing the ZCTA; all trips of those routes kept', feeds={})
    for feed in ('lirr', 'nice'):
        if a.src:
            tables = read_dir(os.path.join(a.src, feed)); src = os.path.join(a.src, feed)
        else:
            url = LIRR_URL if feed == 'lirr' else nice_url()
            raw = f'data/raw/gtfs_snapshots/{a.date}'; os.makedirs(raw, exist_ok=True)
            urllib.request.urlretrieve(url, f'{raw}/{feed}.zip')
            tables = read_zip(f'{raw}/{feed}.zip'); src = url
        out, info = subset(tables, area)
        R = {r['route_id']: r for r in out['routes.txt'][1]}
        fi = (out.get('feed_info.txt', ([], [{}]))[1] or [{}])[0]
        path = f'{OUT}/{feed}_11710_{a.date}.zip'
        write_zip(path, out)
        names = {s['stop_id']: s['stop_name'] for s in out['stops.txt'][1]}
        manifest['feeds'][feed] = dict(
            source=src, feed_version=fi.get('feed_version') or None, service_dates=service_range(out), file=path,
            routes=[dict(route_id=k, short_name=R[k].get('route_short_name') or None, long_name=R[k].get('route_long_name') or None) for k in info['routes']],
            trips=info['trips'], stops=info['stops'], shapes=info['shapes'],
            stops_inside_11710=[dict(stop_id=s, name=names.get(s)) for s in info['stops_inside_11710']])
        print(f"{path}: {len(info['routes'])} routes, {info['trips']} trips, {info['stops']} stops "
              f"({len(info['stops_inside_11710'])} inside 11710), service {service_range(out)}")
    json.dump(manifest, open(f'{OUT}/manifest_{a.date}.json', 'w'), indent=1)
    print(f'{OUT}/manifest_{a.date}.json')


if __name__ == '__main__':
    main()

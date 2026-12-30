"""Step 24: LIRR departures at Bellmore by direction (westbound = toward Penn Station / Grand Central / Atlantic Terminal).

Bus stops serve one direction each, so comparing them with a station count that adds both directions flatters rail
about 2x. This step counts Bellmore departures per GTFS direction_id on the same sample days as step 23
(Wed 9, Sat 12, Sun 13 Dec 2026), skipping trips that do not pick up there.

In:  data/gtfs_11710/lirr_11710_2026-12-10.zip (the feed the analysis is built on)
Out: data/processed/lirr_bellmore_direction.json
Run from the repository root."""
import zipfile, csv, io, json, datetime, collections

FEED = 'data/gtfs_11710/lirr_11710_2026-12-10.zip'
DAYS = {'wk': datetime.date(2026, 12, 9), 'sat': datetime.date(2026, 12, 12), 'sun': datetime.date(2026, 12, 13)}
PER = {'am': (6, 9), 'mid': (9, 15), 'pm': (15, 19), 'eve': (19, 24)}
z = zipfile.ZipFile(FEED)
def rd(n):
    try: return list(csv.DictReader(io.TextIOWrapper(z.open(n), 'utf-8-sig')))
    except KeyError: return []
def active(day):
    ds = day.strftime('%Y%m%d'); wd = day.strftime('%A').lower(); s = set()
    for r in rd('calendar.txt'):
        if r['start_date'] <= ds <= r['end_date'] and r[wd] == '1': s.add(r['service_id'])
    for r in rd('calendar_dates.txt'):
        if r['date'] == ds: (s.add if r['exception_type'] == '1' else s.discard)(r['service_id'])
    return s
ids = {r['stop_id'] for r in rd('stops.txt') if r['stop_name'] == 'Bellmore'}
trips = {r['trip_id']: r for r in rd('trips.txt')}
st = [r for r in rd('stop_times.txt') if r['stop_id'] in ids and r.get('pickup_type', '0') in ('', '0')]
out = {}
for d, name in (('1', 'westbound'), ('0', 'eastbound')):
    o = {}
    for k, day in DAYS.items():
        act = active(day)
        times = sorted(int(r['departure_time'][:2]) * 60 + int(r['departure_time'][3:5]) for r in st
                       if trips[r['trip_id']]['service_id'] in act and trips[r['trip_id']]['direction_id'] == d)
        o[k] = len(times)
        if k == 'wk':
            for p, (a, b) in PER.items():
                o['per_hour_' + p] = round(sum(1 for t in times if a * 60 <= t < b * 60) / (b - a), 2)
            mid = sum(1 for t in times if 540 <= t < 900)
            o['midday_trips'] = mid; o['midday_wait_min'] = round(360 / mid) if mid else None
    o['headsigns'] = sorted({trips[r['trip_id']]['trip_headsign'] for r in st if trips[r['trip_id']]['direction_id'] == d})
    out[name] = o
json.dump(out, open('data/processed/lirr_bellmore_direction.json', 'w'), indent=1)
print(json.dumps(out, indent=1))

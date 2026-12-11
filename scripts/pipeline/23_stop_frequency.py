"""Step 23: departures per stop on a weekday (Wed 9 Dec 2026), Saturday and Sunday from the GTFS calendars;
midday headway (9 am-3 pm), first and last departure. Adds f_* fields to data/processed/transit_stops.geojson
Run from the repository root (or via scripts/run_pipeline.sh)."""
import csv, json, os, datetime
from collections import defaultdict
G='data/raw/gtfs'
def rd(feed,f):
    p=os.path.join(G,feed,f)
    if not os.path.exists(p): return []
    with open(p,newline='',encoding='utf-8-sig') as fh: return list(csv.DictReader(fh))
DAYS={'wkdy':datetime.date(2026,12,9),'sat':datetime.date(2026,12,12),'sun':datetime.date(2026,12,13)}
def active(feed,day):
    s=set(); wd=day.strftime('%A').lower(); ds=day.strftime('%Y%m%d')
    for c in rd(feed,'calendar.txt'):
        if c['start_date']<=ds<=c['end_date'] and c[wd]=='1': s.add(c['service_id'])
    for c in rd(feed,'calendar_dates.txt'):
        if c['date']==ds: (s.add if c['exception_type']=='1' else s.discard)(c['service_id'])
    return s
ts=json.load(open('data/processed/transit_stops.geojson'))
want={(f['properties']['agency'],f['properties']['id']) for f in ts['features']}
res=defaultdict(lambda: defaultdict(list))
for feed,ag in [('lirr','LIRR'),('nice','NICE Bus')]:
    R={r['route_id']:(r.get('route_short_name') or r['route_long_name']) for r in rd(feed,'routes.txt')}
    trips={t['trip_id']:t for t in rd(feed,'trips.txt')}
    act={k:active(feed,d) for k,d in DAYS.items()}
    print(ag,{k:len(v) for k,v in act.items()})
    with open(os.path.join(G,feed,'stop_times.txt'),newline='',encoding='utf-8-sig') as fh:
        for st in csv.DictReader(fh):
            key=(ag,st['stop_id'])
            if key not in want: continue
            t=trips[st['trip_id']]; tm=st['departure_time'] or st['arrival_time']
            h,m,_=map(int,tm.split(':')); mins=h*60+m
            if st.get('pickup_type')=='1': continue
            for k,s in act.items():
                if t['service_id'] in s: res[key][k].append((mins,R[t['route_id']]))
out={}
for key,v in res.items():
    w=sorted(v.get('wkdy',[]))
    def cnt(a,b,lst): return sum(1 for m,_ in lst if a*60<=m<b*60)
    mid=cnt(9,15,w)/6; am=cnt(6,9,w)/3; pm=cnt(15,19,w)/4; eve=cnt(19,24,w)/5
    out[f'{key[0]}|{key[1]}']={'wk':len(w),'sat':len(v.get('sat',[])),'sun':len(v.get('sun',[])),
      'am':round(am,1),'mid':round(mid,1),'pm':round(pm,1),'eve':round(eve,1),
      'hw':round(60/mid) if mid else None,'first':w[0][0] if w else None,'last':w[-1][0] if w else None}
# attach to stops
for f in ts['features']:
    p=f['properties']; o=out.get(f"{p['agency']}|{p['id']}")
    if o: p.update({'f_'+k:v for k,v in o.items()})
json.dump(ts,open('data/processed/transit_stops.geojson','w'),separators=(',',':'))
fmt=lambda m: f"{m//60%24}:{m%60:02d}" if m is not None else '-'
for f in ts['features']:
    p=f['properties']
    if p.get('outside'): continue
    if p['agency']=='LIRR' or p['name'] in ('Merrick Rd + Argyle Pl','Jerusalem Ave + Newbridge Rd'):
        print(p['name'],p['routes'],{k:p.get('f_'+k) for k in ('wk','sat','sun','am','mid','pm','hw')},fmt(p.get('f_first')),fmt(p.get('f_last')))
import statistics
bus=[f['properties'] for f in ts['features'] if f['properties']['agency']!='LIRR' and not f['properties'].get('outside')]
print('bus stops inside',len(bus),'midday headway distribution',sorted(p.get('f_hw') or 999 for p in bus))
print('no sunday service',sum(1 for p in bus if not p.get('f_sun')),'no saturday',sum(1 for p in bus if not p.get('f_sat')))
print('frequent (<=15)',sum(1 for p in bus if p.get('f_hw') and p['f_hw']<=15))

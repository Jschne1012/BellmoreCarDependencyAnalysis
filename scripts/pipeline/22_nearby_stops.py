"""Step 22: stops inside 11710 plus stops just outside whose 1/4 mile (bus) or 1/2 mile (rail) reaches in.
Out: data/interim/catch_stops.json; outside stops appended to data/processed/transit_stops.geojson (outside=True)
Run from the repository root (or via scripts/run_pipeline.sh)."""
import csv, json, math, os, sys
from collections import defaultdict
from shapely.geometry import shape, Point, mapping
from shapely.ops import unary_union, transform
G='data/raw/gtfs'
import sys as _s, os as _o; _s.path.insert(0,_o.path.dirname(_o.path.abspath(__file__))); from projlib import P, Pi, fw, bw, ft, FT_PER_M, SQFT_PER_ACRE, SQFT_PER_SQMI, FT_PER_MI
Z=fw(shape(json.load(open('data/processed/zcta11710.geojson'))['features'][0]['geometry']))
BUS=1320.0; RAIL=2640.0
def rd(feed,f):
    with open(os.path.join(G,feed,f),newline='',encoding='utf-8-sig') as fh: yield from csv.DictReader(fh)
cand=[]
for feed,ag,R in [('lirr','LIRR',RAIL),('nice','NICE Bus',BUS)]:
    routes={r['route_id']:r for r in rd(feed,'routes.txt')}
    tr={t['trip_id']:t['route_id'] for t in rd(feed,'trips.txt')}
    stops={s['stop_id']:s for s in rd(feed,'stops.txt') if s.get('location_type','0') in ('','0')}
    near={}
    for sid,s in stops.items():
        p=fw(Point(float(s['stop_lon']),float(s['stop_lat'])))
        if p.distance(Z)<=R: near[sid]=p
    served=defaultdict(set)
    for st in rd(feed,'stop_times.txt'):
        if st['stop_id'] in near: served[st['stop_id']].add(tr[st['trip_id']])
    for sid,p in near.items():
        if not served[sid]: continue
        rn=sorted({('Babylon Branch' if ag=='LIRR' and routes[r]['route_long_name'] in ('Babylon Branch','Montauk Branch') else (routes[r].get('route_short_name') or routes[r]['route_long_name'])) for r in served[sid]})
        cand.append(dict(agency=ag,id=sid,name=stops[sid]['stop_name'],routes=rn,p=p,r=R,inside=Z.contains(p)))
for c in cand:
    if not c['inside'] : print('outside:',c['agency'],c['name'],c['routes'],round(c['p'].distance(Z)),'m')
print('stops inside',sum(c['inside'] for c in cand),'outside reaching in',sum(not c['inside'] for c in cand))
json.dump([{k:(v if k!='p' else list(Pi(v.x,v.y))) for k,v in c.items()} for c in cand],open('data/interim/catch_stops.json','w'))

# add the stops just outside 11710 whose walking circle reaches in, flagged outside=True
ts=json.load(open('data/processed/transit_stops.geojson'))
have={(f['properties']['agency'],f['properties']['id']) for f in ts['features']}
for c in cand:
    if c['inside'] or (c['agency'],c['id']) in have: continue
    lon,lat=Pi(c['p'].x,c['p'].y)
    ts['features'].append({'type':'Feature','properties':{'agency':c['agency'],'id':c['id'],'name':c['name'],'routes':c['routes'],
        'rail':c['agency']=='LIRR','outside':True},'geometry':{'type':'Point','coordinates':[round(lon,6),round(lat,6)]}})
json.dump(ts,open('data/processed/transit_stops.geojson','w'),separators=(',',':'))
print('stops in file',len(ts['features']))

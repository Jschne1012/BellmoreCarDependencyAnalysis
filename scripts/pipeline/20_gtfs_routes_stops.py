"""Step 20: LIRR and NICE Bus GTFS routes and stops clipped to 11710.
Out: data/interim/transit_routes_raw.geojson, transit_stops_raw.geojson, shapes_raw.geojson
Run from the repository root (or via scripts/run_pipeline.sh)."""
import csv, json, sys, os
from collections import defaultdict
from shapely.geometry import shape, LineString, Point, mapping
from shapely.ops import linemerge, unary_union
from shapely import set_precision
ROOT='data/raw/gtfs'; ZC='data/processed/zcta11710.geojson'; OUT='data/interim'
Z=shape(json.load(open(ZC))['features'][0]['geometry'])
def rd(feed,f):
    p=os.path.join(ROOT,feed,f)
    with open(p,newline='',encoding='utf-8-sig') as fh: yield from csv.DictReader(fh)
RAWSH=[]; routes_out=[]; stops_out=[]; summary={}
for feed,agency in [('lirr','LIRR'),('nice','NICE Bus')]:
    R={r['route_id']:r for r in rd(feed,'routes.txt')}
    trip_route={}; shp_route=defaultdict(set)
    for t in rd(feed,'trips.txt'):
        trip_route[t['trip_id']]=t['route_id']
        if t.get('shape_id'): shp_route[t['shape_id']].add(t['route_id'])
    pts=defaultdict(list)
    for s in rd(feed,'shapes.txt'):
        pts[s['shape_id']].append((int(s['shape_pt_sequence']),float(s['shape_pt_lon']),float(s['shape_pt_lat'])))
    byroute=defaultdict(list)
    for sid,p in pts.items():
        if sid not in shp_route or len(p)<2: continue
        line=LineString([(x,y) for _,x,y in sorted(p)])
        if not line.intersects(Z): continue
        c=line.intersection(Z)
        if c.is_empty or c.length==0: continue
        for rid in shp_route[sid]:
            byroute[rid].append(c); RAWSH.append({'type':'Feature','properties':{'agency':agency,'route':rid,'shape':sid},'geometry':mapping(c)})
    kept=set()
    for rid,geoms in byroute.items():
        g=unary_union([set_precision(x,1e-6) for x in geoms])
        g=linemerge(g) if g.geom_type=='MultiLineString' else g
        g=g.simplify(0.00001)
        r=R[rid]; kept.add(rid)
        routes_out.append({'type':'Feature','properties':{'agency':agency,'id':rid,
          'short':r.get('route_short_name') or '', 'long':r.get('route_long_name') or '',
          'color':'#'+(r.get('route_color') or '666666'),'type':int(r['route_type'])},
          'geometry':json.loads(json.dumps(mapping(g)))})
    stops={s['stop_id']:s for s in rd(feed,'stops.txt')}
    inside={sid for sid,s in stops.items() if s.get('location_type','0') in ('','0') and Z.contains(Point(float(s['stop_lon']),float(s['stop_lat'])))}
    served=defaultdict(set)
    for st in rd(feed,'stop_times.txt'):
        if st['stop_id'] in inside: served[st['stop_id']].add(trip_route[st['trip_id']])
    for sid in inside:
        if not served[sid]: continue
        s=stops[sid]
        rl=sorted(served[sid],key=lambda r:(len(R[r].get('route_short_name') or R[r]['route_long_name']),R[r].get('route_short_name') or R[r]['route_long_name']))
        stops_out.append({'type':'Feature','properties':{'agency':agency,'id':sid,'name':s['stop_name'],
          'routes':[R[r].get('route_short_name') or R[r]['route_long_name'] for r in rl],
          'rail':int(R[rl[0]]['route_type'])==2},
          'geometry':{'type':'Point','coordinates':[round(float(s['stop_lon']),6),round(float(s['stop_lat']),6)]}})
    summary[agency]={'routes':sorted((R[r].get('route_short_name') or R[r]['route_long_name']) for r in kept),
      'stops':sum(1 for s in stops_out if s['properties']['agency']==agency)}
def rnd(o):
    if isinstance(o,list): return [rnd(x) for x in o]
    if isinstance(o,float): return round(o,6)
    return o
for f in routes_out: f['geometry']['coordinates']=rnd(list(map(list,f['geometry']['coordinates'])) if False else json.loads(json.dumps(f['geometry']['coordinates'])))
for f in routes_out: f['geometry']['coordinates']=rnd(f['geometry']['coordinates'])
json.dump({'type':'FeatureCollection','features':routes_out},open(os.path.join(OUT,'transit_routes_raw.geojson'),'w'),separators=(',',':'))
json.dump({'type':'FeatureCollection','features':stops_out},open(os.path.join(OUT,'transit_stops_raw.geojson'),'w'),separators=(',',':'))
print(json.dumps(summary,indent=1))

json.dump({'type':'FeatureCollection','features':RAWSH},open(os.path.join(OUT,'shapes_raw.geojson'),'w'))

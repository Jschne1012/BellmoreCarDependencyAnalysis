"""Step 32: straight-line 1/4 and 1/2 mile circles for comparison; stored in catchment.geojson stats.straight
Run from the repository root (or via scripts/run_pipeline.sh)."""
import json, sys
sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__))); from projlib import P, fw, ft
from shapely.geometry import shape, Point
from shapely.ops import unary_union
from shapely.strtree import STRtree
Z=fw(shape(json.load(open('data/processed/zcta11710.geojson'))['features'][0]['geometry']))
pts=[];pops=[]
for f in json.load(open('data/processed/parcels.geojson'))['features']:
    pp=f['properties'].get('pp')
    if pp: pts.append(fw(shape(f['geometry']).representative_point())); pops.append(pp)
for x in json.load(open('data/interim/pop_fallback.json')): pts.append(Point(P(x['lon'],x['lat']))); pops.append(x['pop'])
T=STRtree(pts); popin=lambda C: sum(pops[i] for i in T.query(C,predicate='contains'))
S=json.load(open('data/interim/catch_stops.json'))
b=unary_union([Point(P(*s['p'])).buffer(1320.0,64) for s in S if s['agency']!='LIRR']).intersection(Z)
r=unary_union([Point(P(*s['p'])).buffer(2640.0,64) for s in S if s['agency']=='LIRR']).intersection(Z)
st={'bus':round(popin(b)),'rail':round(popin(r)),'any':round(popin(b.union(r))),'both':round(popin(b.intersection(r)))}
st['none']=round(sum(pops))-st['any']; print('straight',st)
c=json.load(open('data/processed/catchment.geojson')); c['stats']['straight']=st
json.dump(c,open('data/processed/catchment.geojson','w'),separators=(',',':'))

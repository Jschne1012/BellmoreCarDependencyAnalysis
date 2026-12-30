"""Step 34: intersection density, dead ends, crossings of the LIRR / Sunrise Hwy corridor, surface parking
versus building footprint. Out: data/processed/design.geojson, data/processed/parking.geojson
Run from the repository root (or via scripts/run_pipeline.sh)."""
import json, math, pickle
import networkx as nx
from collections import Counter, defaultdict
from shapely.geometry import shape, Point, LineString, Polygon, mapping, MultiPoint
from shapely.ops import unary_union, transform
from shapely.strtree import STRtree
import sys as _s, os as _o; _s.path.insert(0,_o.path.dirname(_o.path.abspath(__file__))); from projlib import P, Pi, fw, bw, ft, FT_PER_M, SQFT_PER_ACRE, SQFT_PER_SQMI, FT_PER_MI
Z=fw(shape(json.load(open('data/processed/zcta11710.geojson'))['features'][0]['geometry']))
# densities use LAND area (Census ALAND), not the whole ZCTA polygon, which includes water (28 Dec 2026)
_zf=[f for f in json.load(open('data/processed/zcta11710.geojson'))['features'] if f['properties'].get('kind')=='zcta'][0]
AREA_SQMI=_zf['properties']['aland']/2589988.11
TOTAL_SQMI=Z.area/SQFT_PER_SQMI
H=json.load(open('data/raw/osm/highways.json'))['elements']
N={e['id']:P(e['lon'],e['lat']) for e in H if e['type']=='node'}
W=[e for e in H if e['type']=='way']
ROAD={'residential','tertiary','secondary','primary','trunk','unclassified','living_street','tertiary_link','secondary_link','primary_link','trunk_link'}
R=nx.MultiGraph()
for w in W:
    if w['tags'].get('highway') in ROAD:
        ns=[n for n in w['nodes'] if n in N]
        for a,b in zip(ns,ns[1:]): R.add_edge(a,b,way=w['id'])
inside=[n for n in R if Z.contains(Point(N[n]))]
def ways_at(n): return {d['way'] for _,_,d in R.edges(n,data=True)}
deg={n:R.degree(n) for n in inside}
# intersections: nodes with >=3 street segments (approx: degree>=3), collapse clusters within 15 m (dual carriageways)
ints=[N[n] for n in inside if deg[n]>=3]
cl=unary_union([Point(p).buffer(ft(15)) for p in ints]); nint=len(cl.geoms) if hasattr(cl,'geoms') else 1
dead=[N[n] for n in inside if deg[n]==1 and len(ways_at(n))==1]
print('intersections',nint,'per sq mi',round(nint/AREA_SQMI),'dead ends',len(dead),'area sq mi',round(AREA_SQMI,2))
# corridor crossings: LIRR line from GTFS route geometry
rt=json.load(open('data/processed/transit_routes.geojson'))['features']
rail=unary_union([fw(shape(f['geometry'])) for f in rt if f['properties'].get('kind')=='group' and f['properties'].get('rail')])
WALKX={'motorway','motorway_link','construction','proposed','platform'}
cross=[]
for w in W:
    t=w['tags']; h=t.get('highway')
    if h in WALKX or t.get('foot')=='no' or t.get('access') in ('private','no'): continue
    ns=[N[n] for n in w['nodes'] if n in N]
    if len(ns)<2: continue
    L=LineString(ns)
    if L.intersects(rail):
        x=L.intersection(rail)
        for p in (x.geoms if hasattr(x,'geoms') else [x]):
            if p.geom_type=='Point' and Z.buffer(ft(10)).contains(p): cross.append((p,h,t.get('name','')))
cpts=unary_union([p.buffer(ft(40)) for p,_,_ in cross])
groups=list(cpts.geoms) if hasattr(cpts,'geoms') else [cpts]
railin=rail.intersection(Z)
xs=[]
for g in groups:
    mem=[(p,h,n) for p,h,n in cross if g.contains(p)]
    names=sorted({n for _,_,n in mem if n}); kinds=sorted({h for _,h,_ in mem})
    c=g.centroid; xs.append({'type':'Feature','properties':{'names':', '.join(names) or 'Unnamed path','kinds':kinds,'pos':railin.project(c)},'geometry':json.loads(json.dumps(mapping(bw(c))))})
xs.sort(key=lambda f:f['properties']['pos']); pos=[f['properties']['pos'] for f in xs]
gaps=[b-a for a,b in zip(pos,pos[1:])]
print('rail length in 11710 ft',round(railin.length),'crossings',len(xs),'avg spacing',round(railin.length/max(1,len(xs))),'max gap',round(max(gaps)) if gaps else None)
for f in xs: print('  ',f['properties']['names'],f['properties']['kinds'],round(f['properties']['pos']))
for f in xs:
    for k in ('kinds','pos'): f['properties'].pop(k)
# parking and buildings
L=json.load(open('data/raw/osm/landuse.json'))['elements']
def poly(e):
    if e['type']=='way' and 'geometry' in e:
        c=[P(p['lon'],p['lat']) for p in e['geometry']]
        if len(c)>=4 and c[0]==c[-1]: return Polygon(c).buffer(0)
    if e['type']=='relation':
        outer=[Polygon([P(p['lon'],p['lat']) for p in m['geometry']]).buffer(0) for m in e.get('members',[]) if m.get('role')=='outer' and m.get('geometry') and len(m['geometry'])>=4]
        inner=[Polygon([P(p['lon'],p['lat']) for p in m['geometry']]).buffer(0) for m in e.get('members',[]) if m.get('role')=='inner' and m.get('geometry') and len(m['geometry'])>=4]
        if outer: return unary_union(outer).difference(unary_union(inner)) if inner else unary_union(outer)
    return None
park=[];bld=[];sig=[]
for e in L:
    t=e.get('tags',{})
    if t.get('amenity')=='parking' and t.get('parking') not in ('underground','multi-storey','rooftop'):
        p=poly(e)
        if p is not None and not p.is_empty: park.append((p,t))
    elif 'building' in t:
        p=poly(e)
        if p is not None and not p.is_empty: bld.append(p)
    elif e['type']=='node' and t.get('highway')=='traffic_signals': sig.append(Point(P(e['lon'],e['lat'])))
PU=unary_union([p for p,_ in park]).intersection(Z); BU=unary_union(bld).intersection(Z)
# commercial land = parcels class 4xx
P=json.load(open('data/processed/parcels.geojson'))['features']
COM=unary_union([fw(shape(f['geometry'])).buffer(0) for f in P if f['properties']['g']==4]).intersection(Z)
st=fw(Point(-73.52886,40.6688)).buffer(2640.0)
acre=lambda a: round(a/SQFT_PER_ACRE,1)
res={'parking_ac':acre(PU.area),'building_ac':acre(BU.area),'commercial_land_ac':acre(COM.area),
     'commercial_parking_ac':acre(PU.intersection(COM).area),'commercial_bldg_ac':acre(BU.intersection(COM).area),
     'station_parking_ac':acre(PU.intersection(st).area),'station_comm_bldg_ac':acre(BU.intersection(COM).intersection(st).area),
     'intersections':nint,'int_per_sqmi':round(nint/AREA_SQMI),'dead_ends':len(dead),'area_sqmi':round(AREA_SQMI,2),'total_sqmi':round(TOTAL_SQMI,2),
     'rail_ft':round(railin.length),'rail_mi':round(railin.length/FT_PER_MI,2),'rail_crossings':len(xs),'rail_spacing_ft':round(railin.length/max(1,len(xs))),'rail_max_gap_ft':round(max(gaps)) if gaps else None,'crs':'EPSG:2263'}
print(res)
pk=[]
for p,t in park:
    q=p.intersection(Z)
    if q.is_empty or q.area<50*FT_PER_M**2: continue
    g=json.loads(json.dumps(mapping(bw(q).simplify(0.000005))))
    def rnd(o): return [rnd(x) for x in o] if isinstance(o,(list,tuple)) else round(o,6)
    g['coordinates']=rnd(g['coordinates'])
    pk.append({'type':'Feature','properties':{'ac':round(q.area/SQFT_PER_ACRE,2),'name':t.get('name',''),'access':t.get('access','')},'geometry':g})
json.dump({'type':'FeatureCollection','features':pk},open('data/processed/parking.geojson','w'),separators=(',',':'))
json.dump({'type':'FeatureCollection','summary':res,'features':xs+[{'type':'Feature','properties':{'kind':'deadend'},'geometry':{'type':'Point','coordinates':[round(v,6) for v in Pi(x,y)]}} for x,y in dead]},open('data/processed/design.geojson','w'),separators=(',',':'))
print('parking lots',len(pk))

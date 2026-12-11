"""Step 31: network walksheds, 1,320 ft walk from bus stops and 2,640 ft from LIRR stations, land within 164 ft
of each reached street, smoothed; manual Argyle Pl edit applied. Residents counted by parcel.
Out: data/processed/catchment.geojson; per-stop counts (cpop) on data/processed/transit_stops.geojson
Run from the repository root (or via scripts/run_pipeline.sh)."""
import json, math, pickle, sys
import networkx as nx
from shapely.geometry import shape, Point, LineString, mapping, MultiPoint
from shapely.ops import unary_union, transform, substring
from shapely.strtree import STRtree
import sys as _s, os as _o; _s.path.insert(0,_o.path.dirname(_o.path.abspath(__file__))); from projlib import P, Pi, fw, bw, ft, FT_PER_M, SQFT_PER_ACRE, SQFT_PER_SQMI, FT_PER_MI
BUF=ft(50); CLOSE=ft(35); OPEN=ft(20); USECUT=True   # apply the manual Argyle Pl edit (data/manual/cut_argyle.json)
D=pickle.load(open('data/interim/osmnets.pkl','rb')); G=D['walk']; N=D['N']
Z=fw(shape(json.load(open('data/processed/zcta11710.geojson'))['features'][0]['geometry']))
# population points
pts=[];pops=[]
for f in json.load(open('data/processed/parcels.geojson'))['features']:
    pp=f['properties'].get('pp')
    if pp: pts.append(fw(shape(f['geometry']).representative_point())); pops.append(pp)
for x in json.load(open('data/interim/pop_fallback.json')): pts.append(fw(Point(x['lon'],x['lat']))); pops.append(x['pop'])
ptree=STRtree(pts); TOT=sum(pops)
def popin(C):
    return sum(pops[i] for i in ptree.query(C,predicate='contains'))
edges=list(G.edges()); elines=[LineString([N[u],N[v]]) for u,v in edges]; etree=STRtree(elines)
S=json.load(open('data/interim/catch_stops.json'))
for k,s in enumerate(S):
    p=Point(P(*s['p'])); i=etree.nearest(p); u,v=edges[i]; L=elines[i]
    t=L.project(p); q=L.interpolate(t); n=('stop',k)
    G.add_edge(n,u,w=t); G.add_edge(n,v,w=L.length-t)
    s['node']=n; s['access']=p.distance(q); s['xy']=(q.x,q.y); s['uv']=(u,v)
print('max access',round(max(s['access'] for s in S)))
CUT=None
if USECUT:
    CUTD=json.load(open('data/manual/cut_argyle.json'))
    CUT=unary_union([fw(shape(CUTD['geometry'])).buffer(ft(1)), fw(LineString(CUTD['channel'])).buffer(ft(15),cap_style='round',quad_segs=8)]).buffer(ft(8),quad_segs=8).buffer(-ft(8),quad_segs=8)
def reach(stops,R):
    src=('src',); G.add_node(src)
    for s in stops: G.add_edge(src,s['node'],w=s['access'])
    d=nx.single_source_dijkstra_path_length(G,src,cutoff=R,weight='w'); G.remove_node(src)
    parts=[]
    for u,du in d.items():
        if isinstance(u,tuple): continue
        for v,a in G[u].items():
            if isinstance(v,tuple): continue
            w=a['w']; dv=d.get(v,math.inf); ln=LineString([N[u],N[v]])
            a1=R-du; a2=R-dv if dv<R else 0
            if a1+a2>=w: parts.append(ln)
            else:
                if a1>0: parts.append(substring(ln,0,a1))
                if a2>0: parts.append(substring(ln,w-a2,w))
    for s in stops:
        rem=R-s['access']
        for v in s['uv']:
            ln=LineString([s['xy'],N[v]]); parts.append(substring(ln,0,min(ln.length,rem)))
        if s['access']>ft(0.5): parts.append(LineString([P(*s['p']),s['xy']]))
    lines=unary_union(parts)
    shed=lines.buffer(BUF,quad_segs=8).buffer(CLOSE,quad_segs=8).buffer(-CLOSE,quad_segs=8).buffer(-OPEN,quad_segs=8).buffer(OPEN,quad_segs=8)
    if CUT is not None and any(s['agency']!='LIRR' for s in stops): shed=shed.difference(CUT).buffer(-ft(4),quad_segs=8).buffer(ft(4),quad_segs=8)
    return lines,shed.intersection(Z)
bus=[s for s in S if s['agency']!='LIRR']; rail=[s for s in S if s['agency']=='LIRR']
bl,bs=reach(bus,1320.0); rl,rs=reach(rail,2640.0)
anyc=unary_union([bs,rs])
st={'total':round(TOT),'bus':round(popin(bs)),'rail':round(popin(rs)),'any':round(popin(anyc)),'both':round(popin(bs.intersection(rs)))}
st['none']=st['total']-st['any']
for k in ('bus','rail','any','none','both'): st[k+'_pct']=round(100*st[k]/st['total'],1)
st['straight']={}   # filled by 32_straight_line_catchment.py
# holes near Argyle
holes=[]
for g in (bs.geoms if bs.geom_type!='Polygon' else [bs]):
    for r in g.interiors:
        from shapely.geometry import Polygon
        h=Polygon(r); 
        if h.area>500*FT_PER_M**2: holes.append((round(h.area),*[round(v,5) for v in Pi(h.centroid.x,h.centroid.y)]))
print('bus shed holes >500 m2:',holes)
routes={}; pers={}
for s in S:
    _,sh=reach([s],1320.0 if s['agency']!='LIRR' else 2640.0); pers[(s['agency'],s['id'])]=round(popin(sh))
    for r in s['routes']: routes.setdefault(r,[]).append(sh)
st['routes']={r:round(popin(unary_union(v))) for r,v in routes.items()}
st['method']='OSM walk network; parcel-based population'
print(json.dumps({k:v for k,v in st.items()}))
def rnd(o): return [rnd(x) for x in o] if isinstance(o,(list,tuple)) else round(o,6)
def feat(g,props,tol=0.000008):
    gg=json.loads(json.dumps(mapping(bw(g).simplify(tol)))); gg['coordinates']=rnd(gg['coordinates']); return {'type':'Feature','properties':props,'geometry':gg}
feats=[feat(rs,{'kind':'rail','pop':st['rail']}),feat(bs,{'kind':'bus','pop':st['bus']}),
       feat(rl.intersection(Z.buffer(ft(5))),{'kind':'rail-street'}),feat(bl.intersection(Z.buffer(ft(5))),{'kind':'bus-street'})]
json.dump({'type':'FeatureCollection','stats':st,'features':feats},open('data/processed/catchment.geojson','w'),separators=(',',':'))
ts=json.load(open('data/processed/transit_stops.geojson'))
for f in ts['features']:
    p=f['properties']; p['cpop']=pers.get((p['agency'],p['id']),p.get('cpop'))
json.dump(ts,open('data/processed/transit_stops.geojson','w'),separators=(',',':'))
print('stations',[(s['name'],pers[(s['agency'],s['id'])]) for s in rail])

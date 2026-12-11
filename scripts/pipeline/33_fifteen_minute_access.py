"""Step 33: 15-minute access. Network travel time from each residential parcel to the nearest destination in
8 categories, walking (3 mph), cycling on any road and on low-stress streets (9.3 mph).
Out: data/processed/destinations.geojson, fifteen_summary.json; w15/b15/l15 and wt/bt/lt on parcels
Run from the repository root (or via scripts/run_pipeline.sh)."""
import json, math, pickle
import networkx as nx
from collections import Counter, defaultdict
from shapely.geometry import shape, Point
from shapely.strtree import STRtree
from shapely.ops import transform
import sys as _s, os as _o; _s.path.insert(0,_o.path.dirname(_o.path.abspath(__file__))); from projlib import P, Pi, fw, bw, ft, FT_PER_M, SQFT_PER_ACRE, SQFT_PER_SQMI, FT_PER_MI
D=pickle.load(open('data/interim/osmnets.pkl','rb')); N=D['N']
Z=fw(shape(json.load(open('data/processed/zcta11710.geojson'))['features'][0]['geometry']))
CATS=[('grocery','Groceries'),('pharmacy','Pharmacy'),('school','School'),('park','Park or playground'),('library','Library'),('health','Healthcare'),('food','Café or restaurant'),('errand','Post office or bank')]
def cat(t):
    s=t.get('shop'); a=t.get('amenity'); l=t.get('leisure')
    if s in ('supermarket','greengrocer','grocery'): return 'grocery'
    if a=='pharmacy' or s=='chemist': return 'pharmacy'
    if a=='school': return 'school'
    if l in ('park','playground'): return 'park'
    if a=='library': return 'library'
    if a in ('clinic','doctors','hospital') or t.get('healthcare') in ('clinic','doctor','hospital','centre'): return 'health'
    if a in ('cafe','restaurant','fast_food') or s in ('bakery','deli'): return 'food'
    if a in ('post_office','bank'): return 'errand'
    return None
dest=defaultdict(list); out=[]
for e in json.load(open('data/raw/osm/pois.json'))['elements']:
    t=e.get('tags',{}); c=cat(t)
    if not c: continue
    lat=e.get('lat') or e.get('center',{}).get('lat'); lon=e.get('lon') or e.get('center',{}).get('lon')
    if lat is None: continue
    if c=='park' and t.get('access') in ('private','no'): continue
    dest[c].append(P(lon,lat)); 
    p=Point(P(lon,lat))
    if Z.buffer(1500).contains(p): out.append({'type':'Feature','properties':{'cat':c,'name':t.get('name',''),'in':Z.contains(p)},'geometry':{'type':'Point','coordinates':[round(lon,6),round(lat,6)]}})
print({c:len(v) for c,v in dest.items()})
print('inside 11710',Counter(f['properties']['cat'] for f in out if f['properties']['in']))
json.dump({'type':'FeatureCollection','features':out},open('data/processed/destinations.geojson','w'),separators=(',',':'))
# residential points
P=json.load(open('data/processed/parcels.geojson'))
res=[(i,fw(shape(f['geometry']).representative_point()),f['properties']['pp']) for i,f in enumerate(P['features']) if f['properties'].get('pp')]
fb=[(None,fw(Point(x['lon'],x['lat'])),x['pop']) for x in json.load(open('data/interim/pop_fallback.json'))]
res+=fb
STREET={'residential','tertiary','secondary','primary','trunk','unclassified','living_street','cycleway','tertiary_link','secondary_link','primary_link','trunk_link','pedestrian','path','track'}
def snapper(G):
    nodes=[n for n in G.nodes if not isinstance(n,tuple) and any(a.get('hw') in STREET for a in G[n].values())]; T=STRtree([Point(N[n]) for n in nodes])
    def snap(p):
        n=nodes[T.nearest(p)]; return n, p.distance(Point(N[n]))
    return snap
def snapany(G):
    nodes=[n for n in G.nodes if not isinstance(n,tuple)]; T=STRtree([Point(N[n]) for n in nodes])
    def snap(p):
        n=nodes[T.nearest(p)]; return n, p.distance(Point(N[n]))
    return snap
MODES=[('walk',D['walk'],ft(80.0),ft(2400)),('bike',D['bike'],ft(250.0),ft(7500)),('low',D['low'],ft(250.0),ft(7500))]
times={m:{} for m,*_ in MODES}
for m,G,speed,cut in MODES:
    G=G.copy(); snap=snapper(G); snapd=snapany(G)
    rs=[snap(p) for _,p,_ in res]
    for c,_ in CATS:
        src=('src',c); G.add_node(src)
        for xy in dest[c]:
            n,dd=snapd(Point(xy)); 
            if dd<ft(300): G.add_edge(src,n,w=dd) if not G.has_edge(src,n) or G[src][n]['w']>dd else None
        d=nx.single_source_dijkstra_path_length(G,src,cutoff=cut,weight='w'); G.remove_node(src)
        times[m][c]=[ (d[n]+a)/speed if n in d else None for n,a in rs]
    print(m,'done',flush=True)
# summarize
tot=sum(p for *_,p in res)
summary={'total':round(tot),'cats':[c for c,_ in CATS],'labels':dict(CATS)}
for m,*_ in MODES:
    cnt=[sum(1 for c,_ in CATS if times[m][c][k] is not None and times[m][c][k]<=15) for k in range(len(res))]
    summary[m]={'by_cat':{c:round(100*sum(p for k,(*_,p) in enumerate(res) if times[m][c][k] is not None and times[m][c][k]<=15)/tot,1) for c,_ in CATS},
                'dist':[round(sum(p for k,(*_,p) in enumerate(res) if cnt[k]==j)) for j in range(9)],
                'all8_pct':round(100*sum(p for k,(*_,p) in enumerate(res) if cnt[k]==8)/tot,1),
                'avg':round(sum(cnt[k]*p for k,(*_,p) in enumerate(res))/tot,2)}
    for k,(i,_,_) in enumerate(res):
        if i is None: continue
        pr=P['features'][i]['properties']
        pr[{'walk':'w15','bike':'b15','low':'l15'}[m]]=cnt[k]
        pr[{'walk':'wt','bike':'bt','low':'lt'}[m]]=[min(99,round(times[m][c][k])) if times[m][c][k] is not None else 99 for c,_ in CATS]
print(json.dumps(summary,indent=1))
json.dump(summary,open('data/processed/fifteen_summary.json','w'))
json.dump(P,open('data/processed/parcels.geojson','w'),separators=(',',':'))

"""Step 30: walking, cycling (any road) and low-stress cycling networks from raw OpenStreetMap ways, in EPSG:2263 feet.
Out: data/interim/osmnets.pkl
Run from the repository root (or via scripts/run_pipeline.sh)."""
import json, math, pickle
import networkx as nx
from collections import Counter
import sys as _s, os as _o; _s.path.insert(0,_o.path.dirname(_o.path.abspath(__file__))); from projlib import P, Pi, fw, bw
d=json.load(open('data/raw/osm/highways.json'))['elements']
N={e['id']:P(e['lon'],e['lat']) for e in d if e['type']=='node'}
W=[e for e in d if e['type']=='way']
print('ways',len(W),'nodes',len(N)); print(Counter(w['tags'].get('highway') for w in W).most_common(25))
NOWALK={'motorway','motorway_link','construction','proposed','raceway','bus_guideway','abandoned','platform','elevator','corridor','rest_area','services'}
def walkable(t):
    h=t.get('highway')
    if h in NOWALK: return False
    if t.get('foot') in ('no','private'): return False
    if t.get('access') in ('no','private') and t.get('foot') not in ('yes','designated','permissive'): return h in ('service',) and t.get('service')=='driveway'
    if h=='trunk' and t.get('foot')!='yes' and t.get('expressway')=='yes': return False
    return True
def bikeable(t):
    h=t.get('highway')
    if h in NOWALK|{'steps'}: return False
    if t.get('bicycle') in ('no','dismount'): return False
    if t.get('access') in ('no','private') and t.get('bicycle') not in ('yes','designated','permissive'): return False
    if h in ('footway','pedestrian') and t.get('bicycle') not in ('yes','designated','permissive'): return False
    if h=='trunk' and t.get('expressway')=='yes': return False
    return True
BIKEFAC=lambda t: any(str(t.get(k,'')).startswith(v) for k in ('cycleway','cycleway:both','cycleway:left','cycleway:right') for v in ('lane','track','separate','buffered'))
def lowstress(t):
    h=t.get('highway')
    if not bikeable(t): return False
    if h in ('trunk','trunk_link','primary','primary_link','secondary','secondary_link'): return BIKEFAC(t)
    if h=='tertiary':
        ms=str(t.get('maxspeed','30 mph')).split()[0]
        try: return BIKEFAC(t) or float(ms)<=30
        except: return True
    return True
def build(pred):
    G=nx.Graph()
    for w in W:
        t=w.get('tags',{})
        if not pred(t): continue
        ns=[n for n in w['nodes'] if n in N]
        for a,b in zip(ns,ns[1:]):
            if a!=b: G.add_edge(a,b,w=math.dist(N[a],N[b]),hw=t.get('highway'),way=w['id'])
    if pred.__name__=='lowstress':
        print('lowstress components',nx.number_connected_components(G)); return G
    cc=max(nx.connected_components(G),key=len)
    print(pred.__name__,'nodes',G.number_of_nodes(),'kept',len(cc))
    return G.subgraph(cc).copy()
Gw=build(walkable); Gb=build(bikeable); Gl=build(lowstress)
for n in Gw: Gw.nodes[n]['xy']=N[n]
pickle.dump({'N':N,'walk':Gw,'bike':Gb,'low':Gl},open('data/interim/osmnets.pkl','wb'))
# tag stats
roads=[w for w in W if w['tags'].get('highway') in ('residential','tertiary','secondary','primary','trunk','unclassified')]
print('roads with sidewalk tag',sum(1 for w in roads if 'sidewalk' in w['tags'] or 'sidewalk:both' in w['tags']),'of',len(roads))
print('footway=sidewalk ways',sum(1 for w in W if w['tags'].get('footway')=='sidewalk'),'crossing ways',sum(1 for w in W if w['tags'].get('footway')=='crossing'))
print('bike facility ways',sum(1 for w in W if BIKEFAC(w['tags']) or w['tags'].get('highway')=='cycleway'))

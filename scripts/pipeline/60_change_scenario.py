"""Step 60: "what change could add" scenarios for the candidate sites of Map 13 (draft 1, December 2026).

Candidate sites: commercial parcels (NYS class 4xx except apartments 411/413) whose interior point lies inside a transit
walkshed (catchment.geojson). Two scenarios:

A. New homes. Candidate acres x 15, 30 and 45 homes per acre (apartments over shops), by walkshed tier.

B. Daily-needs access. For groceries and healthcare, up to 3 new locations are placed one at a time on the candidate site
   that adds the most residents within a 15-minute walk (greedy). Walking follows step 33 exactly: OSM walk network from
   step 30, homes snapped to the nearest street or path node, destinations snapped to the nearest node within 984 ft
   (300 m), 3 mph (80 m per minute). Baseline times for the two categories are recomputed on the same network and points
   of interest, so before and after use identical inputs.

In:  data/interim/osmnets.pkl (step 30), data/raw/osm/pois.json, data/processed/parcels.geojson, catchment.geojson,
     data/interim/pop_fallback.json (optional)
Out: data/processed/change_scenario.json, data/processed/change_sites.geojson
Run from the repository root (or via scripts/run_pipeline.sh)."""
import json, pickle, os
import networkx as nx
from shapely.geometry import shape, Point, mapping
from shapely.ops import unary_union
from shapely.strtree import STRtree
import sys as _s, os as _o; _s.path.insert(0, _o.path.dirname(_o.path.abspath(__file__))); from projlib import P, Pi, fw, bw, ft

SPEED = ft(80.0); LIMIT = 15.0; SNAP = ft(300); CUT = ft(2400); DENS = (15, 30, 45); NEW = 3
D = pickle.load(open('data/interim/osmnets.pkl', 'rb')); G = D['walk']; N = D['N']
STREET = {'residential', 'tertiary', 'secondary', 'primary', 'trunk', 'unclassified', 'living_street', 'cycleway', 'tertiary_link',
          'secondary_link', 'primary_link', 'trunk_link', 'pedestrian', 'path', 'track'}
snodes = [n for n in G.nodes if any(a.get('hw') in STREET for a in G[n].values())]; stree = STRtree([Point(N[n]) for n in snodes])
anodes = list(G.nodes); atree = STRtree([Point(N[n]) for n in anodes])
def snap_street(p): n = snodes[stree.nearest(p)]; return n, p.distance(Point(N[n]))
def snap_any(p): n = anodes[atree.nearest(p)]; return n, p.distance(Point(N[n]))

# homes (parcel interior points with residents) and their snapped nodes
par = json.load(open('data/processed/parcels.geojson'))['features']
homes = [(fw(shape(f['geometry']).representative_point()), f['properties']['pp']) for f in par if f['properties'].get('pp')]
pop = [p for _, p in homes]; TOT = sum(pop)
hs = [snap_street(p) for p, _ in homes]

def times_from(points):
    """Minutes from the nearest of `points` (projected shapely Points) to every home; None if beyond the cut-off."""
    src = ('src',); G.add_node(src)
    for p in points:
        n, dd = snap_any(p)
        if dd < SNAP and (not G.has_edge(src, n) or G[src][n]['w'] > dd): G.add_edge(src, n, w=dd)
    d = nx.single_source_dijkstra_path_length(G, src, cutoff=CUT, weight='w'); G.remove_node(src)
    return [(d[n] + a) / SPEED if n in d else None for n, a in hs]

# existing destinations, categorized as in step 33
def cat(t):
    s = t.get('shop'); a = t.get('amenity')
    if s in ('supermarket', 'greengrocer', 'grocery'): return 'grocery'
    if a in ('clinic', 'doctors', 'hospital') or t.get('healthcare') in ('clinic', 'doctor', 'hospital', 'centre'): return 'health'
    return None
existing = {'grocery': [], 'health': []}
for e in json.load(open('data/raw/osm/pois.json'))['elements']:
    c = cat(e.get('tags', {}))
    if not c: continue
    lat = e.get('lat') or e.get('center', {}).get('lat'); lon = e.get('lon') or e.get('center', {}).get('lon')
    if lat is not None: existing[c].append(Point(P(lon, lat)))

# candidate sites
cat_ = json.load(open('data/processed/catchment.geojson'))['features']
rail = fw(shape([f for f in cat_ if f['properties']['kind'] == 'rail'][0]['geometry']))
bus = fw(shape([f for f in cat_ if f['properties']['kind'] == 'bus'][0]['geometry']))
anyc = rail.union(bus)
sites = []
for f in par:
    q = f['properties']; c = str(q.get('c'))
    if q.get('g') != 4 or c in ('411', '413'): continue
    g = fw(shape(f['geometry'])); rp = g.representative_point()
    if not anyc.contains(rp): continue
    sites.append(dict(a=q.get('a', ''), c=c, acres=g.area / 43560.0, tier='station' if rail.contains(rp) else 'bus', pt=rp, geom=g))
print('candidate sites', len(sites), 'acres', round(sum(s['acres'] for s in sites), 1))

# A. homes
acres = {t: sum(s['acres'] for s in sites if s['tier'] == t) for t in ('station', 'bus')}
homesA = {str(d): {t: round(acres[t] * d) for t in acres} | {'total': round(sum(acres.values()) * d)} for d in DENS}

# B. access, greedy placement
site_t = [times_from([s['pt']]) for s in sites]
out = {}
for c in ('grocery', 'health'):
    base = times_from(existing[c])
    ok = [t is not None and t <= LIMIT for t in base]
    steps = [dict(n=0, residents=round(sum(p for p, o in zip(pop, ok) if o)), pct=round(100 * sum(p for p, o in zip(pop, ok) if o) / TOT, 1))]
    chosen = []
    for k in range(NEW):
        best = max(range(len(sites)), key=lambda i: sum(p for p, o, t in zip(pop, ok, site_t[i]) if not o and t is not None and t <= LIMIT))
        gain = sum(p for p, o, t in zip(pop, ok, site_t[best]) if not o and t is not None and t <= LIMIT)
        ok = [o or (t is not None and t <= LIMIT) for o, t in zip(ok, site_t[best])]
        chosen.append(dict(rank=k + 1, site=best, a=sites[best]['a'], tier=sites[best]['tier'], gain=round(gain),
                           lonlat=[round(v, 6) for v in Pi(sites[best]['pt'].x, sites[best]['pt'].y)]))
        r = sum(p for p, o in zip(pop, ok) if o)
        steps.append(dict(n=k + 1, residents=round(r), pct=round(100 * r / TOT, 1)))
    out[c] = dict(existing=len(existing[c]), steps=steps, chosen=chosen)
    print(c, steps, [(x['a'], x['gain']) for x in chosen])

res = dict(total_residents=round(TOT), sites=len(sites), acres={k: round(v, 1) for k, v in acres.items()},
           homes=homesA, densities=list(DENS), access=out, walk_mph=3, limit_min=LIMIT,
           note='Baseline recomputed on the 22 Dec 2026 OSM download; Map 9 shares come from the 9 Dec 2026 run.')
json.dump(res, open('data/processed/change_scenario.json', 'w'), indent=1)
feats = []
for i, s in enumerate(sites):
    picks = [c for c in out for x in out[c]['chosen'] if x['site'] == i]
    feats.append({'type': 'Feature', 'properties': {'a': s['a'], 'c': s['c'], 'acres': round(s['acres'], 3), 'tier': s['tier'],
                  'new': ','.join(picks)}, 'geometry': json.loads(json.dumps(mapping(bw(s['geom']))))})
json.dump({'type': 'FeatureCollection', 'features': feats}, open('data/processed/change_sites.geojson', 'w'), separators=(',', ':'))
print(json.dumps(homesA))

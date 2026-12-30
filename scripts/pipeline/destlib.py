"""Daily-destination sources shared by steps 33 and 60 (28 Dec 2026).

load_destinations(N, G) -> (dest, features)
  dest:     {category: [projected (x, y) in EPSG:2263]} for routing
  features: GeoJSON point features (cat, name, src) for mapping

Sources, in order:
  1. OpenStreetMap points of interest (data/raw/osm/pois.json), categorized by tag as before. Veterinary places
     (amenity=veterinary, healthcare=veterinary, or a name containing "veterinar" / "animal hospital") are excluded.
  2. data/processed/supplementary_destinations.geojson (scripts/fetch/fetch_supplementary_destinations.py):
     - groceries from NYS Retail Food Stores (full-line, 5,000 sq ft or more), skipped when an OSM grocery lies
       within 300 ft (same store);
     - primary-care practice addresses from CMS NPPES, kept only where people would visit: on a 11710 parcel that is
       not residential (NYS class 2xx), or, outside 11710 (no parcel data), within 150 ft of a trunk, primary,
       secondary or tertiary road; skipped when an OSM health place lies within 150 ft."""
import json
from shapely.geometry import shape, Point
from shapely.strtree import STRtree
from projlib import P, fw

MAJOR = {'trunk', 'primary', 'secondary', 'tertiary', 'trunk_link', 'primary_link', 'secondary_link', 'tertiary_link'}


def cat(t):
    s = t.get('shop'); a = t.get('amenity'); l = t.get('leisure'); nm = (t.get('name') or '').lower()
    if s in ('supermarket', 'greengrocer', 'grocery'): return 'grocery'
    if a == 'pharmacy' or s == 'chemist': return 'pharmacy'
    if a == 'school': return 'school'
    if l in ('park', 'playground'): return 'park'
    if a == 'library': return 'library'
    if a in ('clinic', 'doctors', 'hospital') or t.get('healthcare') in ('clinic', 'doctor', 'hospital', 'centre'):
        if a == 'veterinary' or t.get('healthcare') == 'veterinary' or 'veterinar' in nm or 'animal hospital' in nm:
            return None
        return 'health'
    if a in ('cafe', 'restaurant', 'fast_food') or s in ('bakery', 'deli'): return 'food'
    if a in ('post_office', 'bank'): return 'errand'
    return None


def load_destinations(N, G):
    dest = {}; feats = []
    for e in json.load(open('data/raw/osm/pois.json'))['elements']:
        t = e.get('tags', {}); c = cat(t)
        if not c: continue
        lat = e.get('lat') or e.get('center', {}).get('lat'); lon = e.get('lon') or e.get('center', {}).get('lon')
        if lat is None: continue
        if c == 'park' and t.get('access') in ('private', 'no'): continue
        dest.setdefault(c, []).append(P(lon, lat))
        feats.append(dict(cat=c, name=t.get('name', ''), src='OpenStreetMap', lonlat=(lon, lat)))
    # major-road edges for the outside-11710 test
    segs = []
    from shapely.geometry import LineString
    for u, v, a in G.edges(data=True):
        if a.get('hw') in MAJOR and u in N and v in N:
            segs.append(LineString([N[u], N[v]]))
    road_tree = STRtree(segs)
    par = json.load(open('data/processed/parcels.geojson'))['features']
    pgeom = [fw(shape(f['geometry'])) for f in par]; ptree = STRtree(pgeom)
    Z = fw(shape(json.load(open('data/processed/zcta11710.geojson'))['features'][0]['geometry']))
    stats = {'grocery_added': 0, 'grocery_dup': 0, 'health_added': 0, 'health_home': 0, 'health_dup': 0}
    sup = json.load(open('data/processed/supplementary_destinations.geojson'))['features']
    for f in sup:
        q = f['properties']; c = q['cat']; lon, lat = f['geometry']['coordinates']; p = Point(P(lon, lat))
        near = min((p.distance(Point(xy)) for xy in dest.get(c, [])), default=1e9)
        if c == 'grocery':
            if near < 300: stats['grocery_dup'] += 1; continue
        else:
            if Z.contains(p):
                hits = [i for i in ptree.query(p.buffer(30)) if pgeom[i].distance(p) < 30]
                classes = {str(par[i]['properties'].get('c', '')) for i in hits}
                ok = bool(hits) and not all(cl.startswith('2') for cl in classes)
            else:
                i = road_tree.nearest(p); ok = segs[i].distance(p) <= 150
            if not ok: stats['health_home'] += 1; continue
            if near < 150: stats['health_dup'] += 1; continue
        dest.setdefault(c, []).append((p.x, p.y)); stats[c + '_added'] += 1
        feats.append(dict(cat=c, name=q.get('name', '').title() if c == 'grocery' else q.get('name', ''), src=q['source'], lonlat=(lon, lat)))
    print('supplementary destinations', stats)
    return dest, feats, stats

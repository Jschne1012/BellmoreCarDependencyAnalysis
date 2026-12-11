"""Step 45: reference (context) layers for the static layouts, so layouts/ reads only data/processed/.
Whole features are kept (no geometric clipping); each layout clips to its own frame.
Out (EPSG:4326 GeoJSON unless noted), all in data/processed/:
  ref_places.geojson            Census 2024 TIGER places (CDPs, villages, cities) near 11710
  ref_county_subdivisions.geojson  Census 2024 TIGER county subdivisions (towns, cities) in Nassau County
  ref_water.geojson             Census 2024 TIGER area water, Nassau County, near 11710
  ref_roads.geojson             Census 2024 TIGER primary (S1100) and secondary (S1200) roads near 11710
  ref_states.geojson            Census 2024 cartographic states (1:500k), New York and neighbors
  ref_counties.geojson          Census 2024 cartographic counties (1:500k), New York and neighbors
  ref_lirr_network.geojson      whole LIRR network from MTA GTFS shapes (one multiline)
  ref_lirr_stations.geojson     every LIRR stop from MTA GTFS stops.txt
  ref_streets_osm.geojson       OpenStreetMap drivable streets (motorway to residential, links, living streets)
  parks_nassau.geojson          Nassau County GIS parks and preserves (county, town, village), all of Nassau
  acs_zcta_comparison.json      ACS 2020-2024 tables for ZCTA 11710, Nassau County and New York State
                                (Census Reporter format: estimates and margins of error by table)
Run from the repository root (or via scripts/run_pipeline.sh)."""
import csv, json, warnings
import geopandas as gpd
from shapely.geometry import box, LineString, Point
from shapely.ops import unary_union
warnings.filterwarnings('ignore')
P = 'data/processed/'
NEAR = box(-73.70, 40.55, -73.36, 40.79)           # covers Map 1 and Map 2 frames with room to spare
NE = box(-85.0, 37.0, -66.0, 48.0)                  # New York and surrounding states for insets

def out(gdf, name):
    gdf = gdf.to_crs(4326)
    gdf.to_file(P + name, driver='GeoJSON')
    print(f'{name}: {len(gdf)} features')

def near(gdf, area=NEAR):
    g4 = gdf.to_crs(4326)
    return gdf[g4.intersects(area).values]

C = 'zip://data/raw/census/'
out(near(gpd.read_file(C + 'tl_2024_36_place.zip'))[['GEOID', 'NAME', 'NAMELSAD', 'LSAD', 'geometry']], 'ref_places.geojson')
cs = gpd.read_file(C + 'tl_2024_36_cousub.zip')
out(cs[cs.COUNTYFP == '059'][['GEOID', 'COUNTYFP', 'NAME', 'NAMELSAD', 'geometry']], 'ref_county_subdivisions.geojson')
out(near(gpd.read_file(C + 'tl_2024_36059_areawater.zip'))[['HYDROID', 'FULLNAME', 'MTFCC', 'geometry']], 'ref_water.geojson')
out(near(gpd.read_file(C + 'tl_2024_36_prisecroads.zip'))[['LINEARID', 'FULLNAME', 'RTTYP', 'MTFCC', 'geometry']], 'ref_roads.geojson')
stt = gpd.read_file(C + 'cb_2024_us_state_500k.zip')
out(near(stt, NE)[['STATEFP', 'STUSPS', 'NAME', 'geometry']], 'ref_states.geojson')
cty = gpd.read_file(C + 'cb_2024_us_county_500k.zip')
out(near(cty, NE)[['STATEFP', 'COUNTYFP', 'GEOID', 'NAME', 'STUSPS', 'geometry']], 'ref_counties.geojson')

# LIRR network and stations (GTFS coordinates are WGS84)
G = 'data/raw/gtfs/lirr/'
pts = {}
with open(G + 'shapes.txt', newline='', encoding='utf-8-sig') as fh:
    for r in csv.DictReader(fh):
        pts.setdefault(r['shape_id'], []).append((int(r['shape_pt_sequence']), float(r['shape_pt_lon']), float(r['shape_pt_lat'])))
net = unary_union([LineString([(x, y) for _, x, y in sorted(v)]) for v in pts.values() if len(v) > 1])
out(gpd.GeoDataFrame({'name': ['LIRR network']}, geometry=[net], crs=4326), 'ref_lirr_network.geojson')
st = []
with open(G + 'stops.txt', newline='', encoding='utf-8-sig') as fh:
    for r in csv.DictReader(fh):
        st.append(dict(stop_id=r['stop_id'], name=r['stop_name'], geometry=Point(float(r['stop_lon']), float(r['stop_lat']))))
out(gpd.GeoDataFrame(st, crs=4326), 'ref_lirr_stations.geojson')

# OpenStreetMap streets (texture layer on Map 2)
osm = json.load(open('data/raw/osm/highways.json'))
nodes = {e['id']: (e['lon'], e['lat']) for e in osm['elements'] if e['type'] == 'node'}
KEEP = {'motorway', 'trunk', 'primary', 'secondary', 'tertiary', 'unclassified', 'residential', 'living_street',
        'motorway_link', 'trunk_link', 'primary_link', 'secondary_link', 'tertiary_link'}
rows = []
for e in osm['elements']:
    if e['type'] == 'way' and e.get('tags', {}).get('highway') in KEEP:
        c = [nodes[n] for n in e['nodes'] if n in nodes]
        if len(c) > 1:
            rows.append(dict(osm_id=e['id'], highway=e['tags']['highway'], name=e['tags'].get('name'), geometry=LineString(c)))
out(gpd.GeoDataFrame(rows, crs=4326), 'ref_streets_osm.geojson')

# Nassau County parks
pk = gpd.read_file('data/raw/parks/nassau_parks.geojson')
out(pk[['ncid', 'pkname', 'owner', 'genericowner', 'facilitytype', 'acreage', 'source', 'geometry']], 'parks_nassau.geojson')

# ACS comparison tables (11710, Nassau County, New York State)
a = json.load(open('data/raw/acs/zcta.json'))
json.dump(dict(release=a['release'], tables=a['tables'], geography=a.get('geography'), data=a['data'],
               keys={'11710': '86000US11710', 'Nassau County': '05000US36059', 'New York State': '04000US36'}),
          open(P + 'acs_zcta_comparison.json', 'w'))
print('acs_zcta_comparison.json:', ', '.join(a['tables']))

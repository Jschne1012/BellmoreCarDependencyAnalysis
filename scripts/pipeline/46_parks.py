"""Step 46: all parkland in one layer. Nassau County's parks layer (county, town and village parks and preserves)
plus pocket parks it misses inside 11710, taken from Nassau parcels whose NYS property class is a park:
590 (parks), 962 (county park) or 963 (city, town or village park). Only the part of each such parcel not already
covered by the county layer is added. Parcels the county layer already covers by half or more are skipped (their
uncovered remainder is only digitizing slivers), and pieces under 0.01 acre are dropped.
In:  data/processed/parks_nassau.geojson, data/processed/parcels.geojson
Out: data/processed/parks.geojson (EPSG:4326) with source, name, owner, type, class_code, address, acres
Run from the repository root (or via scripts/run_pipeline.sh)."""
import warnings
import geopandas as gpd
import pandas as pd
from shapely.ops import unary_union
warnings.filterwarnings('ignore')
CRS = 2263
PARK_CLASSES = {'590': 'Park (class 590)', '962': 'County park (class 962)', '963': 'Town or village park (class 963)'}

nas = gpd.read_file('data/processed/parks_nassau.geojson').to_crs(CRS)
nas['geometry'] = nas.geometry.make_valid().buffer(0)
TYPE = {'PK': 'Park', 'PS': 'Preserve'}
a = gpd.GeoDataFrame(dict(source='Nassau County parks layer', name=nas.pkname, owner=nas.owner,
                          type=nas.facilitytype.map(TYPE).fillna(nas.facilitytype), class_code=None, address=None),
                     geometry=nas.geometry, crs=CRS)

par = gpd.read_file('data/processed/parcels.geojson').to_crs(CRS)
par = par[par.c.astype(str).isin(PARK_CLASSES)].copy()
N = unary_union(nas.geometry)
par['geometry'] = par.geometry.make_valid().buffer(0)
par = par[par.geometry.intersection(N).area / par.area < 0.5]      # parks the county layer already maps (edge slivers) are skipped
par['geometry'] = par.geometry.difference(N)
par = par[par.area / 43560 >= 0.01]
b = gpd.GeoDataFrame(dict(source='Nassau parcels (park property class)', name=None, owner=None,
                          type=par.c.astype(str).map(PARK_CLASSES), class_code=par.c.astype(str), address=par.a),
                     geometry=par.geometry, crs=CRS)

out = gpd.GeoDataFrame(pd.concat([a, b], ignore_index=True), crs=CRS)
out['acres'] = (out.area / 43560).round(2)
out.to_crs(4326).to_file('data/processed/parks.geojson', driver='GeoJSON')
print(f'parks.geojson: {len(a)} from the county layer + {len(b)} pocket-park parcels ({b.area.sum() / 43560:.1f} ac)')
for _, r in b.sort_values('address').iterrows():
    print(f'   {r.geometry.area / 43560:5.2f} ac  {r.class_code}  {r.address}')

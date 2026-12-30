"""Step 47: one water layer for the maps, Census TIGER area water plus the NHD water TIGER lacks (added 30 Dec 2026).

TIGER (step 45, ref_water.geojson) leaves out Bellmore Creek where it forms the eastern edge of 11710 south of
Merrick Rd, and the residential canals beside it. NHD (scripts/fetch/fetch_nhd.py) maps them.
Method (transformation W1):
  1. NHD polygons kept: Waterbody estuary (FTYPE 493), lakes and ponds (390), reservoirs (436); Area stream/river (460),
     canal/ditch (336) and bay/inlet (312). Foreshore (364), sea/ocean (445) and swamp/marsh (466) are left out.
  2. In EPSG:2263, the kept NHD area minus the TIGER water is split into pieces; each piece is opened by 8 ft (buffer
     -8 then +8 ft) to drop shoreline slivers where the two sources trace the same shore slightly differently, and
     pieces under 0.25 acre are dropped; pieces are simplified to 3 ft and written at 6 decimal places (about 4 in).
  3. NHD is clipped to step 45's reference area (-73.70 to -73.36, 40.55 to 40.79).
  4. Output = TIGER features unchanged + the remaining NHD pieces (FULLNAME empty, MTFCC 'NHD<ftype>').
In:  data/processed/ref_water.geojson, data/raw/nhd/nhd_layer9.geojson, nhd_layer12.geojson
Out: data/processed/water.geojson (EPSG:4326)"""
import json, warnings
import geopandas as gpd, pandas as pd
from shapely.geometry import box
from shapely.ops import unary_union
warnings.filterwarnings('ignore')
P = 'data/processed/'; CRS = 2263
NEAR = gpd.GeoSeries([box(-73.70, 40.55, -73.36, 40.79)], crs=4326).to_crs(CRS).iloc[0]   # step 45's area
tiger = gpd.read_file(P + 'ref_water.geojson').to_crs(CRS)
tiger['source'] = 'TIGER 2024'
keep = []
for layer, ft in ((12, (493, 390, 436)), (9, (460, 336, 312))):
    g = gpd.read_file(f'data/raw/nhd/nhd_layer{layer}.geojson').to_crs(CRS)
    g = g[g.FTYPE.isin(ft)].copy(); g['geometry'] = g.geometry.make_valid().buffer(0).intersection(NEAR)
    keep.append(g[~g.is_empty])
nhd = pd.concat(keep)
T = unary_union(tiger.geometry.make_valid().buffer(0))
rows = []
for ft, grp in nhd.groupby('FTYPE'):
    extra = unary_union(grp.geometry.make_valid().buffer(0)).difference(T)
    parts = [extra] if extra.geom_type == 'Polygon' else list(getattr(extra, 'geoms', []))
    for p in parts:
        q = p.buffer(-8).buffer(8)
        if q.is_empty or q.area < 0.25 * 43560: continue
        q = q.intersection(p).simplify(3)   # never wider than the NHD shape; 3 ft simplification keeps the file small
        rows.append(dict(HYDROID=None, FULLNAME=None, MTFCC=f'NHD{ft}', source='USGS NHD (large scale)', geometry=q))
add = gpd.GeoDataFrame(rows, crs=CRS)
out = pd.concat([tiger, add], ignore_index=True)
out = gpd.GeoDataFrame(out, crs=CRS).explode(index_parts=False)
out = out[out.geom_type.isin(['Polygon', 'MultiPolygon'])]
z = gpd.read_file(P + 'zcta11710.geojson').to_crs(CRS).geometry.iloc[0]
print(f'water.geojson: {len(tiger)} TIGER features + {len(add)} NHD pieces ({add.area.sum() / 43560:,.1f} ac; '
      f'{add.intersection(z).area.sum() / 43560:,.1f} ac inside 11710)')
out.to_crs(4326).to_file(P + 'water.geojson', driver='GeoJSON', COORDINATE_PRECISION=6)

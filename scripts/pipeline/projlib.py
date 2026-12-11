"""Shared projection for the Bellmore study: NAD83 / New York Long Island (ftUS), EPSG:2263.
All analysis coordinates, distances and areas are in US survey feet."""
from pyproj import Transformer
from shapely.ops import transform
ANALYSIS_EPSG=2263; EXPORT_EPSG=2263
FT_PER_M=1/0.3048006096012192      # US survey feet per metre
SQFT_PER_ACRE=43560.0; SQFT_PER_SQMI=27878400.0; FT_PER_MI=5280.0
def ft(metres): return metres*FT_PER_M
_f=Transformer.from_crs(4326,ANALYSIS_EPSG,always_xy=True); _b=Transformer.from_crs(ANALYSIS_EPSG,4326,always_xy=True)
def P(lon,lat): return _f.transform(lon,lat)
def Pi(x,y): return _b.transform(x,y)
def fw(g): return transform(_f.transform,g)
def bw(g): return transform(_b.transform,g)

"""Step 50: every layer to one GeoPackage in EPSG:2263 (US survey feet) for ArcGIS Pro / QGIS.
Out: outputs/gis/Bellmore_11710_NAD83_NY_Long_Island_ftUS.gpkg
Run from the repository root (or via scripts/run_pipeline.sh)."""
import json, geopandas as gpd, pandas as pd
from shapely.geometry import shape
OUT='outputs/gis/Bellmore_11710_NAD83_NY_Long_Island_ftUS.gpkg'
import os
if os.path.exists(OUT): os.remove(OUT)
CATS=['grocery','pharmacy','school','park','library','health','food','errand']
def load(path,filt=None,fix=None):
    d=json.load(open(path)); rows=[];geoms=[]
    for f in d['features']:
        if filt and not filt(f['properties']): continue
        p=dict(f['properties'])
        if fix: p=fix(p)
        p={k:(json.dumps(v) if isinstance(v,(list,dict)) else v) for k,v in p.items()}
        rows.append(p); geoms.append(shape(f['geometry']))
    return gpd.GeoDataFrame(pd.DataFrame(rows),geometry=geoms,crs=4326).to_crs(2263)
BRK=['lt10k','10_15k','15_20k','20_25k','25_30k','30_35k','35_40k','40_45k','45_50k','50_60k','60_75k','75_100k','100_125k','125_150k','150_200k','200k_plus']
def acs_fix(p):
    for key,pre in (('brk','hh_inc_'),('brk_moe','hh_inc_moe_')):
        v=p.pop(key,None)
        for b,x in zip(BRK,v or [None]*16): p[pre+b]=x
    return p
def parcel_fix(p):
    for key,mode in (('wt','walk'),('lt','bike_lowstress'),('bt','bike_any')):
        v=p.pop(key,None)
        for c,m in zip(CATS,v or [None]*8): p[f'{mode}_min_{c}']=None if m in (None,99) else m
    p['address']=p.pop('a',None); p['parid']=p.pop('s',None); p['class_code']=p.pop('c',None); p['class_group']=p.pop('g',None)
    p['acres']=p.pop('ac',None); p['residents_2020_est']=p.pop('pp',None)
    p['walk15_categories']=p.pop('w15',None); p['bike15_lowstress_categories']=p.pop('l15',None); p['bike15_any_categories']=p.pop('b15',None)
    return p
L={
 'boundary_zcta_11710':load('data/processed/zcta11710.geojson',lambda p:p.get('kind')=='zcta'),
 'parcels':load('data/processed/parcels.geojson',fix=parcel_fix),
 'census_blocks_2020':load('data/processed/blocks11710.geojson'),
 'acs_2020_2024_block_groups':load('data/processed/acs11710.geojson',fix=acs_fix),
 'acs_commute_by_earnings_tracts':load('data/processed/acs_tracts.geojson'),
 'epa_walkability_block_groups':load('data/processed/epa_walk.geojson'),
 'transit_routes':load('data/processed/transit_routes.geojson',lambda p:p.get('kind')=='route'),
 'transit_stops':load('data/processed/transit_stops.geojson'),
 'walksheds':load('data/processed/catchment.geojson',lambda p:p['kind'] in ('bus','rail')),
 'walkshed_streets':load('data/processed/catchment.geojson',lambda p:p['kind'].endswith('street')),
 'traffic_aadt_2019':load('data/processed/aadt.geojson'),
 'fatal_crashes_2018_2023':load('data/processed/crashes.geojson'),
 'daily_destinations':load('data/processed/destinations.geojson'),
 'surface_parking':load('data/processed/parking.geojson'),
 'rail_corridor_crossings':load('data/processed/design.geojson',lambda p:p.get('kind')!='deadend'),
 'dead_ends':load('data/processed/design.geojson',lambda p:p.get('kind')=='deadend'),
 'parks':load('data/processed/parks.geojson'),
}
from shapely.geometry import MultiPolygon, MultiLineString, Polygon, LineString
def multi(x):
    if isinstance(x,Polygon): return MultiPolygon([x])
    if isinstance(x,LineString): return MultiLineString([x])
    return x
for name,g in L.items():
    if len(set(g.geom_type))>1 or g.geom_type.iloc[0] in ('Polygon','LineString') and name not in ('boundary_zcta_11710',): g['geometry']=g.geometry.apply(multi)
    g.to_file(OUT,layer=name,driver='GPKG'); print(f'{name:32s} {len(g):6d} {g.geom_type.unique().tolist()}')
c=gpd.read_file(OUT,layer='boundary_zcta_11710'); print(c.crs.name, c.crs.to_epsg(), [round(v) for v in c.total_bounds], 'area sq mi', round(c.area.iloc[0]/27878400,2))
print(round(os.path.getsize(OUT)/1e6,1),'MB')

"""Download 2020 Census blocks intersecting ZCTA 11710 (TIGERweb). Run from the repository root."""
import json, math, sys, urllib.request, urllib.parse
from shapely.geometry import shape, mapping
from shapely.ops import transform
Z=shape(json.load(open('data/raw/census/zcta_11710.geojson'))['features'][0]['geometry'])
S=Z.buffer(0.0005).simplify(0.0003)
g={'rings':[list(map(list,S.exterior.coords))],'spatialReference':{'wkid':4326}}
U="https://tigerweb.geo.census.gov/arcgis/rest/services/TIGERweb/Tracts_Blocks/MapServer/12/query"
feats=[];off=0
while True:
    d=dict(geometry=json.dumps(g),geometryType='esriGeometryPolygon',inSR=4326,spatialRel='esriSpatialRelIntersects',
           outFields='GEOID,TRACT,BLOCK,POP100,HU100,AREALAND,AREAWATER',outSR=4326,f='geojson',resultOffset=off,resultRecordCount=2000,orderByFields='OBJECTID')
    r=json.load(urllib.request.urlopen(urllib.request.Request(U,data=urllib.parse.urlencode(d).encode()),timeout=180))
    fs=r.get('features',[]);feats+=fs;print(off,len(fs),r.get('error'),flush=True)
    if len(fs)<2000:break
    off+=2000
json.dump({'type':'FeatureCollection','features':feats},open('data/raw/census/blocks_2020_raw.geojson','w'))

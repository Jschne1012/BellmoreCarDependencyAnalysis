"""EPA Smart Location Database v3 block groups intersecting 11710, plus all Nassau County block groups for comparison."""
import json, subprocess, urllib.parse
from shapely.geometry import shape, mapping
Z=shape(json.load(open('data/raw/census/zcta_11710.geojson'))['features'][0]['geometry'])
U="https://geodata.epa.gov/arcgis/rest/services/OA/SmartLocationDatabase/MapServer/7/query"
F="GEOID10,GEOID20,NatWalkInd,D3B,D2B_E8MIXA,D1B,D4A,VMT_per_worker,TotPop,Ac_Land,Pct_AO0"
S=Z.simplify(0.0003)
g={'rings':[list(map(list,S.exterior.coords))],'spatialReference':{'wkid':4326}}
def q(params,out):
    subprocess.run(['curl','-sf','-m','180','-o',out,U,'--data-urlencode','f=json']+sum([['--data-urlencode',f'{k}={v}'] for k,v in params.items()],[]),check=True)
    return json.load(open(out))
r=q(dict(geometry=json.dumps(g),geometryType='esriGeometryPolygon',inSR=4326,spatialRel='esriSpatialRelIntersects',outFields=F,outSR=4326,returnGeometry='true',where='1=1'),'data/raw/epa/zip.json')
print('zip bgs',len(r['features']))
c=q(dict(where="STATEFP='36' AND COUNTYFP='059'",outFields='NatWalkInd,TotPop,VMT_per_worker,D3B',returnGeometry='false',resultRecordCount=2000),'data/raw/epa/nassau.json')
print('nassau bgs',len(c['features']))

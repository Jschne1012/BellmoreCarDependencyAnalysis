"""Step 10: ZIP 11710 boundary (Census 2020 ZCTA) plus a mask polygon for dimming the area outside it.
In:  data/raw/census/zcta_11710.geojson   Out: data/processed/zcta11710.geojson"""
import json
from shapely.geometry import shape
z=json.load(open('data/raw/census/zcta_11710.geojson'))['features'][0]
Z=shape(z['geometry'])
def rnd(c): return [[round(x,6),round(y,6)] for x,y in c]
geom={'type':'Polygon','coordinates':[rnd(Z.exterior.coords)]+[rnd(i.coords) for i in Z.interiors]}
mask={'type':'Polygon','coordinates':[[[-75,39.5],[-72,39.5],[-72,42],[-75,42],[-75,39.5]],rnd(Z.exterior.coords)]}
json.dump({'type':'FeatureCollection','features':[
 {'type':'Feature','properties':{'kind':'zcta','zcta':'11710','aland':z['properties']['AREALAND'],'awater':z['properties']['AREAWATER']},'geometry':geom},
 {'type':'Feature','properties':{'kind':'mask'},'geometry':mask}]},open('data/processed/zcta11710.geojson','w'),separators=(',',':'))
print('zcta written')

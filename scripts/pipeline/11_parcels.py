"""Step 11: Nassau County parcels with an 11710 address, trimmed to the fields the map uses and kept when
their interior point falls inside the ZIP 11710 boundary.
In:  data/raw/parcels/parcels_11710_raw.geojson, data/processed/zcta11710.geojson
Out: data/processed/parcels.geojson  (a=address, s=parcel id, c=NYS property class code, g=class group, ac=acres, sbl=section-block-lot)"""
import json
from shapely.geometry import shape
Z=shape([f for f in json.load(open('data/processed/zcta11710.geojson'))['features'] if f['properties']['kind']=='zcta'][0]['geometry'])
d=json.load(open('data/raw/parcels/parcels_11710_raw.geojson'))
out=[];drop=0
for f in d['features']:
    if not f.get('geometry'): drop+=1; continue
    p=f['properties']; code=str(p['category_description'] or '').split('.')[0]
    if not Z.contains(shape(f['geometry']).representative_point()): drop+=1; continue
    out.append({'type':'Feature','id':p['objectid'],'geometry':f['geometry'],'properties':{
      'a':(p['parcel_address'] or '').strip(),'s':(p['parid'] or '').strip(),'c':code,'g':int(code[0]) if code[:1].isdigit() else 0,
      'ac':float(p['land_acres']) if p['land_acres'] else None,
      'sbl':f"{p['t_section']:g}-{p['t_block']}-{p['t_lot_number_pref']:g}" if p['t_section'] is not None else ''}})
json.dump({'type':'FeatureCollection','features':out},open('data/processed/parcels.geojson','w'),separators=(',',':'))
print('parcels kept',len(out),'dropped',drop)

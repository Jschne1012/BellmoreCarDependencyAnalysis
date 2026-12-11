"""Step 43: Nassau County DOH fatal motor-vehicle crashes 2018-2023 inside 11710 or within about 400 m of it.
In:  data/raw/crash/all.geojson   Out: data/processed/crashes.geojson"""
import json
from shapely.geometry import shape
Z=shape([f for f in json.load(open('data/processed/zcta11710.geojson'))['features'] if f['properties']['kind']=='zcta'][0]['geometry'])
out=[]
for f in json.load(open('data/raw/crash/all.geojson'))['features']:
    if not f['geometry']: continue
    g=shape(f['geometry'])
    if not Z.buffer(0.004).contains(g): continue
    p=f['properties']; ev=p['First_Harmful_Event']
    kind='Pedestrian' if ev=='Pedestrian' else 'Cyclist' if ev=='Pedalcyclist' else 'Vehicle occupant'
    out.append({'type':'Feature','properties':{'year':p['Year'],'month':p['Month_Name'],'kind':kind,'event':ev,
      'manner':p['Manner_of_Collision'] if 'Not a Collision' not in (p['Manner_of_Collision'] or '') else '',
      'light':p['Light_Condition'],'killed':p['Num_of_Fatalities'],'inside':Z.contains(g),'tod':p['Time_of_Day']},
      'geometry':{'type':'Point','coordinates':[round(c,6) for c in f['geometry']['coordinates']]}})
json.dump({'type':'FeatureCollection','features':out},open('data/processed/crashes.geojson','w'),separators=(',',':'))
print('crashes',len(out),'inside',sum(f['properties']['inside'] for f in out))

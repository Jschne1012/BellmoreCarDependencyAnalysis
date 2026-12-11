"""Step 44: NYSDOT 2019 AADT segments in and around 11710 (NYS DEC copy).
Out: data/processed/aadt.geojson
Run from the repository root (or via scripts/run_pipeline.sh)."""
import json
from shapely.geometry import shape, LineString, MultiLineString, mapping
Z=shape(json.load(open('data/processed/zcta11710.geojson'))['features'][0]['geometry']).buffer(0.0004)
d=json.load(open('data/raw/aadt/hemp.json'))['features']
FC={11:'Interstate',12:'Freeway or expressway',14:'Principal arterial',16:'Minor arterial',17:'Major collector',18:'Minor collector',19:'Local road'}
out=[]
for f in d:
    a=f['attributes']; ps=f['geometry']['paths']
    g=MultiLineString(ps) if len(ps)>1 else LineString(ps[0])
    c=g.intersection(Z)
    if c.is_empty or c.length<0.0002: continue
    v=a['AADT'] or a['AADTLastAct']
    if not v: continue
    name=(a['RoadwayName'] or '').strip()
    rt=(a['RouteNumber'] or '').strip()
    if rt=='27': name='Sunrise Hwy (NY 27)'
    elif rt=='106': name='Newbridge Rd (NY 106)'
    elif rt=='105': name='NY 105'
    elif rt=='908M': name='Southern State Pkwy'
    elif not name: name='Route '+rt if rt else 'Unnamed'
    else: name=name.title().replace('No Jerusalem','N Jerusalem Rd')
    gg=json.loads(json.dumps(mapping(c.simplify(0.00001))))
    def rnd(o): return [rnd(x) for x in o] if isinstance(o,(list,tuple)) else round(o,6)
    gg['coordinates']=rnd(gg['coordinates'])
    out.append({'type':'Feature','properties':{'name':name,'aadt':round(v),'yr':a['YearLastAct'],'est':a['AADT'] is not None and a['YearLastAct']!=2019,
      'fc':FC.get(a['FunctionalClass'],''),'pkwy':rt=='908M' or a['FunctionalClass']==12,'lim':a['SpeedLimit'],'spd':a['AvgSpeed'],'p85':a['EightyFifthPercentileSpeed'],'trk':a['AvgTruckPercent']},'geometry':gg})
out.sort(key=lambda f:f['properties']['aadt'])
json.dump({'type':'FeatureCollection','features':out},open('data/processed/aadt.geojson','w'),separators=(',',':'))
print(len(out))
top={}
for f in out:
    p=f['properties']; top[p['name']]=max(top.get(p['name'],0),p['aadt'])
print(sorted(top.items(),key=lambda x:-x[1])[:12])
print([ (f['properties']['name'],f['properties']['lim'],f['properties']['spd'],f['properties']['p85']) for f in out if f['properties']['spd']][:12])

# relabel Southern State Parkway ramps that NYSDOT names by route code
d=json.load(open('data/processed/aadt.geojson'))
for f in d['features']:
    n=f['properties']['name']
    if n.startswith('908') or n.lower().startswith('ny 106 at 908') or n.lower().startswith('ny 27 at 908'):
        f['properties']['name']='Southern State Pkwy ramp'; f['properties']['pkwy']=True
json.dump(d,open('data/processed/aadt.geojson','w'),separators=(',',':'))

"""Step 13: dasymetric population. Each block's 2020 residents are placed on its residential parcels by estimated
housing units. Adds pp (residents) to data/processed/parcels.geojson; blocks without residential parcels go to
data/interim/pop_fallback.json at the block centre.
Run from the repository root (or via scripts/run_pipeline.sh)."""
import json, math
from collections import defaultdict
from shapely.geometry import shape
from shapely.strtree import STRtree
P=json.load(open('data/processed/parcels.geojson')); B=json.load(open('data/processed/blocks11710.geojson'))['features']
bg=[shape(f['geometry']) for f in B]; bt=STRtree(bg)
U={'210':1,'215':2,'220':2,'230':3,'280':2,'481':1,'482':1,'483':1.5}
APT={'411','413','280'}
byblk=defaultdict(list)
for f in P['features']:
    g=shape(f['geometry']); rp=g.representative_point(); f['_rp']=rp; f['_area']=g.area
    for i in bt.query(rp):
        if bg[i].contains(rp): byblk[i].append(f); break
assigned=0; fallback=[]
for i,b in enumerate(B):
    p=b['properties']; pop=p['pop']; hu=p['hu']
    fs=byblk.get(i,[])
    if pop==0: continue
    known={id(f):U.get(f['properties']['c'],0) for f in fs if f['properties']['c'] not in ('411','413')}
    apts=[f for f in fs if f['properties']['c'] in ('411','413')]
    K=sum(known.values()); R=max(hu-K,len(apts)) if apts else 0
    A=sum(f['_area'] for f in apts) or 1
    w={}
    for f in fs:
        c=f['properties']['c']
        if c in ('411','413'): w[id(f)]=R*f['_area']/A
        else: w[id(f)]=known.get(id(f),0)
    tot=sum(w.values())
    if tot==0:
        fallback.append((i,pop)); continue
    for f in fs:
        if w[id(f)]>0:
            f['properties']['pp']=round(pop*w[id(f)]/tot,2); assigned+=pop*w[id(f)]/tot
print('pop on parcels',round(assigned),'fallback blocks',len(fallback),'pop',sum(x[1] for x in fallback))
# fallback points at block representative point
fb=[{'lon':bg[i].representative_point().x,'lat':bg[i].representative_point().y,'pop':pop,'geoid':B[i]['properties']['geoid']} for i,pop in fallback]
json.dump(fb,open('data/interim/pop_fallback.json','w'))
for f in P['features']:
    f.pop('_rp',None); f.pop('_area',None)
json.dump(P,open('data/processed/parcels.geojson','w'),separators=(',',':'))

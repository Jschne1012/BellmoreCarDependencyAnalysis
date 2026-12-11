"""Step 12: 2020 Census blocks clipped to 11710, with population density (people per sq mi of land).
In: data/raw/census/blocks_2020_raw.geojson  Out: data/processed/blocks11710.geojson
Run from the repository root (or via scripts/run_pipeline.sh)."""
import json, math, sys
from shapely.geometry import shape, mapping
from shapely.ops import transform
Z=shape(json.load(open('data/processed/zcta11710.geojson'))['features'][0]['geometry'])
K=math.cos(math.radians(40.67))*111320;KY=110540
m2=lambda g: g.area*K*KY
out=[];dens=[];tot=0;totin=0;edge=0
for f in json.load(open('data/raw/census/blocks_2020_raw.geojson'))['features']:
    p=f['properties'];g=shape(f['geometry']).buffer(0)
    c=g.intersection(Z)
    if c.is_empty or m2(c)<100: continue
    share=min(1,m2(c)/m2(g)) if m2(g)>0 else 0
    if share<0.02: continue
    if share<0.98: edge+=1
    land=p['AREALAND']/2589988.11
    d=round(p['POP100']/land) if land>0 else None
    if c.geom_type not in('Polygon','MultiPolygon'):
        c=c.buffer(0)
    c=c.simplify(0.000005)
    pin=round(p['POP100']*share,1)
    geo=json.loads(json.dumps(mapping(c)))
    def rnd(o): return [rnd(x) for x in o] if isinstance(o,(list,tuple)) else round(o,6)
    geo['coordinates']=rnd(geo['coordinates'])
    out.append({'type':'Feature','properties':{'geoid':p['GEOID'],'pop':p['POP100'],'hu':p['HU100'],'d':d,'share':round(share,3),'pin':pin,'aland':p['AREALAND']},'geometry':geo})
    tot+=p['POP100'];totin+=pin
    if d and p['POP100']>0: dens.append(d)
json.dump({'type':'FeatureCollection','features':out},open('data/processed/blocks11710.geojson','w'),separators=(',',':'))
dens.sort();q=lambda x:dens[int(x*(len(dens)-1))]
print('blocks',len(out),'edge',edge,'pop whole',tot,'pop inside',round(totin),'zero-pop',sum(1 for f in out if f['properties']['pop']==0))
print('density quantiles',[q(x) for x in (0,.1,.25,.5,.75,.9,.97,1)])

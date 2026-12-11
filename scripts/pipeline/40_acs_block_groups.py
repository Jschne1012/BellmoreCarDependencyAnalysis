"""Step 40: ACS 2020-2024 block groups: median household income, vehicles, commute mode and time, with
11710 / Nassau / New York State comparisons. Out: data/processed/acs11710.geojson
Run from the repository root (or via scripts/run_pipeline.sh)."""
import json
from collections import defaultdict
from shapely.geometry import shape, mapping
Z=shape(json.load(open('data/processed/zcta11710.geojson'))['features'][0]['geometry'])
d=json.load(open('data/raw/acs/cr.json'))['data']; bg=json.load(open('data/raw/acs/bg.geojson'))['features']
blk=json.load(open('data/processed/blocks11710.geojson'))['features']
inpop=defaultdict(int)
for f in blk: inpop[f['properties']['geoid'][:12]]+=f['properties']['pop']
def metrics(t):
    E=lambda k:t[k[:6]]['estimate'][k]
    M=lambda k:t[k[:6]]['error'][k]
    o={}
    o['inc']=E('B19013001'); o['inc_moe']=M('B19013001')
    hh=E('B25044001'); o['hh']=hh
    if hh:
        z=E('B25044003')+E('B25044010'); o['zeroveh']=round(100*z/hh,1)
        veh=sum(k*(E(f'B25044{a:03d}')+E(f'B25044{b:03d}')) for k,(a,b) in enumerate([(3,10),(4,11),(5,12),(6,13),(7,14),(8,15)]))
        o['vph']=round(veh/hh,2)
        o['veh2p']=round(100*sum(E(f'B25044{a:03d}')+E(f'B25044{b:03d}') for a,b in [(5,12),(6,13),(7,14),(8,15)])/hh,1)
    w=E('B08301001'); o['workers']=w
    if w:
        o['drove']=round(100*E('B08301002')/w,1); o['alone']=round(100*E('B08301003')/w,1)
        o['transit']=round(100*E('B08301010')/w,1); o['rail']=round(100*E('B08301013')/w,1)
        o['walkbike']=round(100*(E('B08301018')+E('B08301019'))/w,1); o['wfh']=round(100*E('B08301021')/w,1)
    c=E('B08303001')
    if c:
        mids=[2.5,7,12,17,22,27,32,37,42,52,74.5,100]
        o['tt_mean']=round(sum(m*E(f'B08303{i:03d}') for i,m in zip(range(2,14),mids))/c,1)
        o['tt45']=round(100*sum(E(f'B08303{i:03d}') for i in (11,12,13))/c,1)
    return o
out=[]
for f in bg:
    g=f['properties']['GEOID']; pin=inpop.get(g,0); ptot=f['properties']['POP100']
    if pin==0: continue
    t=d['15000US'+g]; m=metrics(t); m.update(geoid=g,pin=pin,w=round(pin/ptot,3) if ptot else 0)
    geom=shape(f['geometry']).intersection(Z)
    gg=json.loads(json.dumps(mapping(geom.simplify(0.00001))))
    def rnd(o): return [rnd(x) for x in o] if isinstance(o,(list,tuple)) else round(o,6)
    gg['coordinates']=rnd(gg['coordinates'])
    out.append({'type':'Feature','properties':m,'geometry':gg})
z=json.load(open('data/raw/acs/zcta.json'))
summ={k.split('US')[0]+'US'+k.split('US')[1]:metrics(v) for k,v in z['data'].items()}
names={'86000US11710':'11710','05000US36059':'Nassau County','04000US36':'New York State'}
summ={names[k]:v for k,v in summ.items()}
json.dump({'type':'FeatureCollection','release':z['release'],'summary':summ,'features':out},open('data/processed/acs11710.geojson','w'),separators=(',',':'))
print(len(out),'block groups'); 
for k,v in summ.items(): print(k,{x:v.get(x) for x in ('inc','inc_moe','zeroveh','vph','veh2p','drove','alone','transit','rail','walkbike','wfh','tt_mean','tt45')})
import statistics
print('BG income range',min(f['properties']['inc'] or 0 for f in out),max(f['properties']['inc'] or 0 for f in out))
print('null inc',sum(1 for f in out if not f['properties']['inc']))
print('weights',sorted(f['properties']['w'] for f in out)[:8])

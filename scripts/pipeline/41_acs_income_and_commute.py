"""Step 41: household income distribution (B19001) by block group and commute mode by workers' earnings
(B08119) by tract. Out: adds to data/processed/acs11710.geojson; data/processed/acs_tracts.geojson
Run from the repository root (or via scripts/run_pipeline.sh)."""
import json, subprocess
from collections import defaultdict
from shapely.geometry import shape, mapping
Z=shape(json.load(open('data/processed/zcta11710.geojson'))['features'][0]['geometry'])
def rnd(o): return [rnd(x) for x in o] if isinstance(o,(list,tuple)) else round(o,6)
# --- B19001 -> block groups
B=json.load(open('data/raw/acs/b19001_bg.json'))['data']; C=json.load(open('data/raw/acs/b19001_cmp.json'))['data']
BANDS=[('lt50','Under $50,000',range(2,11)),('50_100','$50,000–99,999',range(11,14)),('100_150','$100,000–149,999',range(14,16)),('150_200','$150,000–199,999',[16]),('200p','$200,000 or more',[17])]
def dist(t):
    e=t['B19001']['estimate']; m=t['B19001']['error']; tot=e['B19001001'] or 0
    o={'hh_total':tot,'brk':[e[f'B19001{i:03d}'] for i in range(2,18)],'brk_moe':[m[f'B19001{i:03d}'] for i in range(2,18)]}
    for k,_,r in BANDS: o['ib_'+k]=round(100*sum(e[f'B19001{i:03d}'] for i in r)/tot,1) if tot else None
    return o
A=json.load(open('data/processed/acs11710.geojson'))
for f in A['features']:
    f['properties'].update(dist(B['15000US'+f['properties']['geoid']]))
A['income_dist']={ {'86000US11710':'11710','05000US36059':'Nassau County','04000US36':'New York State'}[k]:dist(v) for k,v in C.items()}
A['income_bands']=[[k,l] for k,l,_ in BANDS]
json.dump(A,open('data/processed/acs11710.geojson','w'),separators=(',',':'))
for k,v in A['income_dist'].items(): print(k,{b:v['ib_'+b] for b,_,_ in BANDS})
# --- B08119 -> tracts
T=json.load(open('data/raw/acs/b08119_tr.json'))['data']; TC=json.load(open('data/raw/acs/b08119_cmp.json'))['data']
EG=[('lt25','Under $25,000',[2,3,4]),('25_50','$25,000–49,999',[5,6]),('50_75','$50,000–74,999',[7,8]),('75p','$75,000 or more',[9])]
MODES=[('alone','Drove alone',10),('carpool','Carpooled',19),('transit','Public transit',28),('walk','Walked',37),('other','Bike, taxi or other',46),('wfh','Worked from home',55)]
def modes(t):
    e=t['B08119']['estimate']; o={'workers':e['B08119001']}
    for g,_,idx in EG:
        tot=sum(e[f'B08119{i:03d}'] for i in idx); o[f'w_{g}']=tot
        for m,_,base in MODES:
            n=sum(e[f'B08119{base+i-1:03d}'] for i in idx); o[f'{m}_{g}']=round(100*n/tot,1) if tot else None
    tot=e['B08119001']
    for m,_,base in MODES: o[f'{m}_all']=round(100*e[f'B08119{base:03d}']/tot,1) if tot else None
    for g,_,_ in EG+[('all',0,0)]:
        a,c=o.get(f'alone_{g}'),o.get(f'carpool_{g}'); o[f'car_{g}']=round(a+c,1) if a is not None and c is not None else None
    return o
blk=json.load(open('data/processed/blocks11710.geojson'))['features']; inpop=defaultdict(int)
for f in blk: inpop[f['properties']['geoid'][:11]]+=f['properties']['pop']
geoids=[k.split('US')[1] for k in T]
w="GEOID IN ("+",".join(f"'{g}'" for g in geoids)+")"
import os
if not os.path.exists('data/raw/acs/tracts.geojson'): subprocess.run(['curl','-sf','-m','120','-o','data/raw/acs/tracts.geojson','https://tigerweb.geo.census.gov/arcgis/rest/services/TIGERweb/Tracts_Blocks/MapServer/10/query','--data-urlencode',f'where={w}','--data-urlencode','outFields=GEOID,POP100,BASENAME','--data-urlencode','outSR=4326','--data-urlencode','f=geojson'],check=True)
out=[]
for f in json.load(open('data/raw/acs/tracts.geojson'))['features']:
    g=f['properties']['GEOID']; pin=inpop.get(g,0)
    if pin==0: continue
    p=modes(T['14000US'+g]); p.update(geoid=g,name=f['properties']['BASENAME'],pin=pin,w=round(pin/f['properties']['POP100'],3))
    gg=json.loads(json.dumps(mapping(shape(f['geometry']).intersection(Z).simplify(0.00001)))); gg['coordinates']=rnd(gg['coordinates'])
    out.append({'type':'Feature','properties':p,'geometry':gg})
cmp={ {'86000US11710':'11710','05000US36059':'Nassau County','04000US36':'New York State'}[k]:modes(v) for k,v in TC.items()}
json.dump({'type':'FeatureCollection','summary':cmp,'groups':[[g,l] for g,l,_ in EG],'modes':[[m,l] for m,l,_ in MODES],'features':out},open('data/processed/acs_tracts.geojson','w'),separators=(',',':'))
print(len(out),'tracts')
for g,l,_ in EG+[('all','All workers',0)]:
    z=cmp['11710']; n=cmp['Nassau County']
    print(f"{l:18s} workers {z.get('w_'+g,z['workers'])!s:>6}  car {z['car_'+g]}% (Nassau {n['car_'+g]}%)  transit {z['transit_'+g]}%  walk {z['walk_'+g]}%  other {z['other_'+g]}%  wfh {z['wfh_'+g]}%")

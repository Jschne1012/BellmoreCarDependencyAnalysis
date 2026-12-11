"""Step 42: EPA National Walkability Index for block groups in 11710, population-weighted against Nassau County.
Out: data/processed/epa_walk.geojson
Run from the repository root (or via scripts/run_pipeline.sh)."""
import json
from shapely.geometry import shape, Polygon, MultiPolygon, mapping
from shapely.ops import unary_union
Z=shape(json.load(open('data/processed/zcta11710.geojson'))['features'][0]['geometry'])
r=json.load(open('data/raw/epa/zip.json')); n=json.load(open('data/raw/epa/nassau.json'))
def esri2shp(g):
    ps=[Polygon(ring) for ring in g['rings']]
    return unary_union([p.buffer(0) for p in ps])
out=[];num=den=0
for f in r['features']:
    a=f['attributes']; G=esri2shp(f['geometry']); c=G.intersection(Z)
    sh=c.area/G.area if G.area else 0
    if sh<0.02: continue
    w=(a['TotPop'] or 0)*sh; num+=a['NatWalkInd']*w; den+=w
    gg=json.loads(json.dumps(mapping(c.simplify(0.00001))))
    def rnd(o): return [rnd(x) for x in o] if isinstance(o,(list,tuple)) else round(o,6)
    gg['coordinates']=rnd(gg['coordinates'])
    out.append({'type':'Feature','properties':{'geoid10':a['GEOID10'],'nwi':round(a['NatWalkInd'],2),'int':round(a['D3B'],1),'mix':round(a['D2B_E8MIXA'],3),'vmt':round(a['VMT_per_worker'],1) if a['VMT_per_worker'] else None,'share':round(sh,3)},'geometry':gg})
zw=round(num/den,2)
nf=[x['attributes'] for x in n['features'] if x['attributes']['NatWalkInd'] is not None]
nw=round(sum(x['NatWalkInd']*(x['TotPop'] or 0) for x in nf)/sum(x['TotPop'] or 0 for x in nf),2)
pct=round(100*sum(1 for x in nf if x['NatWalkInd']<zw)/len(nf))
zv=[f['properties']['vmt'] for f in out if f['properties']['vmt']]
print('11710 pop-weighted NWI',zw,'Nassau',nw,'11710 beats',pct,'% of Nassau BGs; range',min(f['properties']['nwi'] for f in out),max(f['properties']['nwi'] for f in out),len(out))
cat=lambda v:'Least walkable' if v<=5.75 else 'Below average' if v<=10.5 else 'Above average' if v<=15.25 else 'Most walkable'
from collections import Counter; print(Counter(cat(f['properties']['nwi']) for f in out))
json.dump({'type':'FeatureCollection','summary':{'nwi_11710':zw,'nwi_nassau':nw,'pct_rank':pct},'features':out},open('data/processed/epa_walk.geojson','w'),separators=(',',':'))

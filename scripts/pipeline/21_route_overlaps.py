"""Step 21: merge the Babylon and Montauk branches into one line, collapse each bus route to one centerline,
and store shared bus corridors once with every route on them (drawn side by side with line offsets).
Out: data/processed/transit_routes.geojson, data/processed/transit_stops.geojson
Run from the repository root (or via scripts/run_pipeline.sh)."""
import json, math, sys
from shapely.geometry import shape, LineString, MultiLineString, Point, mapping
from shapely.ops import linemerge, unary_union, transform, substring
from shapely.strtree import STRtree
import sys as _s, os as _o; _s.path.insert(0,_o.path.dirname(_o.path.abspath(__file__))); from projlib import P, Pi, fw, bw, ft, FT_PER_M, SQFT_PER_ACRE, SQFT_PER_SQMI, FT_PER_MI
TOL=ft(12); SEG=ft(10)
raw=json.load(open('data/interim/shapes_raw.geojson'))['features']
meta={}
for f in json.load(open('data/interim/transit_routes_raw.geojson'))['features']:
    p=f['properties']; meta[(p['agency'],p['id'])]=p
routes={}
for f in raw:
    q=f['properties']; p=meta[(q['agency'],q['route'])]
    if q['agency']=='LIRR':
        k='Babylon Branch'; p=dict(p,id='1',short='',long='Babylon Branch',color='#00985F')
    else: k=p['short'] or p['long']
    routes.setdefault(k,{'p':p,'shapes':[]})['shapes'].append(fw(shape(f['geometry'])))
def lines(g): return [g] if g.geom_type=='LineString' else [x for x in getattr(g,'geoms',[]) if x.geom_type=='LineString']
def collapse(shapes):
    shapes=sorted(shapes,key=lambda x:-x.length)
    kept=lines(shapes[0])
    for s in shapes[1:]:
        d=s.difference(unary_union(kept).buffer(TOL))
        kept+=[x for x in lines(d) if x.length>ft(60)]
    return linemerge(unary_union(kept)) if len(kept)>1 else kept[0]
for k in routes: routes[k]['g']=collapse(routes[k]['shapes'])
names=sorted(routes,key=lambda k:(routes[k]['p']['type'],len(k),k))
order={k:i for i,k in enumerate(names)}
buf={k:routes[k]['g'].buffer(TOL) for k in names}
pieces={}
MINRUN=3
for k in names:
    g=routes[k]['g']; lines=[g] if g.geom_type=='LineString' else list(g.geoms)
    for ln in lines:
        L=ln.length; n=max(1,int(L//SEG)); segs=[]; sets=[]
        for i in range(n):
            m=ln.interpolate((i+.5)*L/n)
            sets.append(frozenset(j for j in names if routes[j]['p']['type']==routes[k]['p']['type'] and buf[j].contains(m))|{k})
            segs.append(substring(ln,i*L/n,(i+1)*L/n))
        # smooth: short runs of a set larger than {k} revert to {k}
        i=0
        while i<n:
            j=i
            while j<n and sets[j]==sets[i]: j+=1
            if len(sets[i])>1 and j-i<MINRUN:
                for q in range(i,j): sets[q]=frozenset({k})
            i=j
        for S,sg in zip(sets,segs):
            if min(S,key=order.get)==k: pieces.setdefault(S,[]).append(sg)
out=[]
for S,segs in pieces.items():
    g=linemerge(unary_union(segs))
    g=g.simplify(ft(0.5))
    rs=sorted(S,key=order.get); n=len(rs)
    geo=json.loads(json.dumps(mapping(bw(g))))
    def rnd(o): return [rnd(x) for x in o] if isinstance(o,(list,tuple)) else round(o,6)
    geo['coordinates']=rnd(geo['coordinates'])
    rail=routes[rs[0]]['p']['type']==2
    out.append({'type':'Feature','properties':{'kind':'group','n':n,'rail':rail,'label':' · '.join(rs),'routes':rs},'geometry':geo})
    for i,r in enumerate(rs):
        p=routes[r]['p']
        out.append({'type':'Feature','properties':{'kind':'route','agency':p['agency'],'id':p['id'],'short':p['short'],'long':p['long'],
          'color':p['color'],'type':p['type'],'i':i,'n':n,'off':i-(n-1)/2},'geometry':geo})
json.dump({'type':'FeatureCollection','features':out},open('data/processed/transit_routes.geojson','w'),separators=(',',':'))
for S,segs in sorted(pieces.items(),key=lambda x:-len(x[0])):
    print(sorted(S,key=order.get), round(sum(s.length for s in segs)),'ft')
# stops
st=json.load(open('data/interim/transit_stops_raw.geojson'))
for f in st['features']:
    rs=['Babylon Branch' if r in ('Babylon Branch','Montauk Branch') else r for r in f['properties']['routes']]
    f['properties']['routes']=list(dict.fromkeys(rs))
json.dump(st,open('data/processed/transit_stops.geojson','w'),separators=(',',':'))

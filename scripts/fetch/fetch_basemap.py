"""Bundle the OpenFreeMap Liberty basemap for offline use in web/:
vector tiles (z8-11 western Long Island, z12-14 around Bellmore), sprites, Noto Sans glyph ranges,
and a style.json rewritten to load them through the page's pkg:// protocol.
Uses curl (OpenFreeMap's CDN rejects Python's default client). Run from the repository root."""
import json, math, os, subprocess
from concurrent.futures import ThreadPoolExecutor
W='web'; RAW='data/raw/basemap'; os.makedirs(RAW,exist_ok=True)
def get(url,out):
    os.makedirs(os.path.dirname(out),exist_ok=True)
    subprocess.run(['curl','-sf','--compressed','-o',out,url],check=True)
get('https://tiles.openfreemap.org/styles/liberty',f'{RAW}/liberty.json')
get('https://tiles.openfreemap.org/planet',f'{RAW}/planet.json')
TILES=json.load(open(f'{RAW}/planet.json'))['tiles'][0]          # e.g. .../planet/<date>/{z}/{x}/{y}.pbf
def tx(lon,z): return int((lon+180)/360*2**z)
def ty(lat,z):
    r=math.radians(lat); return int((1-math.log(math.tan(r)+1/math.cos(r))/math.pi)/2*2**z)
LI=(-74.1,40.45,-73.2,40.95); BELL=(-73.62,40.60,-73.45,40.74)
jobs=[]
for z in range(8,15):
    b=LI if z<=11 else BELL
    for x in range(tx(b[0],z),tx(b[2],z)+1):
        for y in range(ty(b[3],z),ty(b[1],z)+1):
            jobs.append((TILES.format(z=z,x=x,y=y),f'{W}/tiles/{z}/{x}/{y}.pbf'))
with ThreadPoolExecutor(8) as ex: list(ex.map(lambda j:get(*j),jobs))
print('tiles',len(jobs))
s=json.load(open(f'{RAW}/liberty.json'))
for name in ('ofm','ofm@2x'):
    for ext in ('json','png'): get(f"{s['sprite'].rsplit('/',1)[0]}/{name}.{ext}",f'{W}/sprites/{name}.{ext}')
for font in ('Noto Sans Regular','Noto Sans Bold','Noto Sans Italic'):
    for rng in ('0-255','256-511','8192-8447'):
        get(s['glyphs'].replace('{fontstack}',font.replace(' ','%20')).replace('{range}',rng),f"{W}/fonts/{font.replace(' ','')}/{rng}.pbf")
s['sources']={'openmaptiles':{'type':'vector','tiles':['pkg://tiles/{z}/{x}/{y}.pbf'],'minzoom':0,'maxzoom':14,
  'attribution':'<a href="https://openfreemap.org">OpenFreeMap</a> &copy; <a href="https://www.openmaptiles.org/">OpenMapTiles</a> Data from <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a>'}}
s['layers']=[l for l in s['layers'] if l.get('source')!='ne2_shaded']
s['sprite']='pkg://sprites/ofm'; s['glyphs']='pkg://fonts/{fontstack}/{range}.pbf'
json.dump(s,open(f'{W}/style.json','w'),separators=(',',':'))
print('basemap bundled')

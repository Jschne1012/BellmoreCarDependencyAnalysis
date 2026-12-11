"""Build a flat copy of the web map for hosts that cannot serve .pbf files or parent-folder paths
(the Claude artifact the study was first published as). Output: build/artifact/
- copies web/ and data/processed/*.geojson|json into one folder
- base64-encodes every .pbf tile and glyph file as .txt, and patches index.html to decode them
Run from the repository root: python3 tools/build_artifact.py"""
import base64, os, shutil, glob
OUT='build/artifact'
shutil.rmtree(OUT,ignore_errors=True); shutil.copytree('web',OUT)
for f in glob.glob('data/processed/*.geojson')+glob.glob('data/processed/*.json'): shutil.copy(f,OUT)
n=0
for root,_,files in os.walk(OUT):
    for f in files:
        if f.endswith('.pbf'):
            p=os.path.join(root,f)
            open(p[:-4]+'.txt','w').write(base64.b64encode(open(p,'rb').read()).decode()); os.remove(p); n+=1
t=open(f'{OUT}/index.html').read()
t=t.replace("const DATA='../data/processed/';","const DATA='';")
old="""  const r=await fetch(path,{signal:ac.signal});
  if(!r.ok){"""
assert old in t
t=t.replace(old,"""  const b64=path.endsWith('.pbf');
  if(b64)path=path.slice(0,-4)+'.txt';
  const r=await fetch(path,{signal:ac.signal});
  if(!r.ok){""")
old2="  return {data:p.type==='json'?await r.json():await r.arrayBuffer()};"
t=t.replace(old2,"""  if(b64){const s=atob((await r.text()).trim()),u=new Uint8Array(s.length);for(let i=0;i<s.length;i++)u[i]=s.charCodeAt(i);return {data:u.buffer}}
"""+old2)
open(f'{OUT}/index.html','w').write(t)
print(f'built {OUT}: {n} .pbf files encoded')

"""OpenStreetMap streets, destinations, parking, buildings and crossings via a public Overpass API instance.
Usage (from the repository root): python3 scripts/fetch/fetch_osm.py [highways|pois|land|water|all]
Set OVERPASS_URL to use another instance."""
import subprocess, sys, time, json, os
OP=os.environ.get("OVERPASS_URL","https://maps.mail.ru/osm/tools/overpass/api/interpreter")
os.makedirs("data/raw/osm",exist_ok=True)
def run(q,out):
    for i in range(5):
        r=subprocess.run(['curl','-s','-m','900','-o',out,'-w','%{http_code}',OP,'--data-urlencode','data='+q],capture_output=True,text=True)
        ok=False
        try: json.load(open(out)); ok=True
        except Exception: pass
        print(out,'http',r.stdout,'ok',ok,flush=True)
        if ok: return
        time.sleep(45)
    sys.exit(1)
BIG="40.605,-73.615,40.750,-73.445"; Z="40.640,-73.565,40.715,-73.495"
WHAT=sys.argv[1] if len(sys.argv)>1 else 'all'
if WHAT in ('highways','all'): run(f"""[out:json][timeout:500];
way["highway"]({BIG});
out body; >; out skel qt;""","data/raw/osm/highways.json"); time.sleep(20)
if WHAT in ('pois','all'): run(f"""[out:json][timeout:300];
(
 nwr["shop"~"^(supermarket|greengrocer|grocery|convenience|bakery|butcher|deli)$"]({BIG});
 nwr["amenity"~"^(pharmacy|school|library|clinic|doctors|hospital|cafe|restaurant|fast_food|post_office|bank|community_centre|place_of_worship|kindergarten|childcare)$"]({BIG});
 nwr["shop"="chemist"]({BIG});
 nwr["leisure"~"^(park|playground|sports_centre|fitness_centre)$"]({BIG});
 nwr["healthcare"]({BIG});
);
out center tags;""","data/raw/osm/pois.json")
if WHAT in ('land','all'): run(f"""[out:json][timeout:300];
(
 nwr["amenity"="parking"]({Z});
 way["building"]({Z});
 node["highway"~"^(crossing|traffic_signals)$"]({Z});
);
out geom tags;""","data/raw/osm/landuse.json")
if WHAT in ('water','all'): time.sleep(20); run(f"""[out:json][timeout:300];
(
 way["waterway"~"^(canal|river|stream|ditch|drain|tidal_channel)$"]({BIG});
 nwr["natural"="water"]({BIG});
 nwr["water"]({BIG});
 nwr["natural"="wetland"]({BIG});
);
out geom tags;""","data/raw/osm/water.json")

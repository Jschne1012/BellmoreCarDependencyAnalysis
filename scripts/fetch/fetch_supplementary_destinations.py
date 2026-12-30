"""Second sources for two destination types OpenStreetMap undercounts (added 28 Dec 2026, confirmed by Ryann).

Groceries: NYS Department of Agriculture and Markets, Retail Food Stores (data.ny.gov dataset 9a8c-vfzj). Kept: licence
           types including A, B and C (store, bakery, food processing: full-line markets) with 5,000 sq ft or more.
Healthcare: CMS NPPES NPI Registry API v2.1. Individual providers (NPI-1) whose primary taxonomy is Family Medicine,
           Internal Medicine, Pediatrics or General Practice, with a practice LOCATION address in the study ZIPs.
           One destination per distinct practice address.
Both are geocoded with the US Census Bureau geocoder (batch, Public_AR_Current) unless the source has coordinates.

Study ZIPs: 11710 plus its neighbours whose places can lie within a 15-minute walk of 11710 homes:
11566 Merrick, 11793 Wantagh, 11554 East Meadow, 11756 Levittown.

Out: data/raw/supplement/*.json (raw responses) and data/processed/supplementary_destinations.geojson
Run from the repository root."""
import json, os, re, time, csv, io, urllib.request, urllib.parse

ZIPS = ['11710', '11566', '11793', '11554', '11756']
TAX = ['Family Medicine', 'Internal Medicine', 'Pediatrics', 'General Practice']
OUT = 'data/raw/supplement'; os.makedirs(OUT, exist_ok=True)
UA = {'User-Agent': 'BellmoreCarDependencyAnalysis/1.0'}

def get(url):
    for k in range(4):
        try:
            return json.load(urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=60))
        except Exception as e:
            print('retry', k, e); time.sleep(5)
    raise SystemExit('failed: ' + url)

def norm(a):
    a = a.upper().replace('.', ' ').replace(',', ' ')
    a = re.sub(r'\b(STE|SUITE|UNIT|FL|FLOOR|RM|ROOM|#)\s*\S+', '', a)
    a = re.sub(r'\bROAD\b', 'RD', a); a = re.sub(r'\bAVENUE\b', 'AVE', a); a = re.sub(r'\bTURNPIKE\b', 'TPKE', a)
    a = re.sub(r'\bHIGHWAY\b', 'HWY', a); a = re.sub(r'\bSTREET\b', 'ST', a); a = re.sub(r'\bNEW BRIDGE\b', 'NEWBRIDGE', a)
    return re.sub(r'\s+', ' ', a).strip()

# ---------- groceries ----------
food = []
for z in ZIPS:
    q = urllib.parse.urlencode({'zip_code': z, '$limit': 1000})
    food += get('https://data.ny.gov/resource/9a8c-vfzj.json?' + q)
json.dump(food, open(f'{OUT}/nys_retail_food_stores.json', 'w'))
groc = []
for r in food:
    types = set((r.get('estab_type') or '').replace(' ', '').split(','))
    sq = float(r.get('square_footage') or 0)
    if {'A', 'B', 'C'} <= types and sq >= 5000:
        addr = f"{r.get('street_number', '')} {r.get('street_name', '')}".strip()
        coords = (r.get('georeference') or {}).get('coordinates')
        groc.append(dict(cat='grocery', name=r.get('dba_name') or r.get('entity_name'), addr=norm(addr), city=r.get('city', ''),
                         zip=r['zip_code'][:5], sqft=sq, lonlat=coords, source='NYS Retail Food Stores'))
print('groceries kept', len(groc))

# ---------- primary care ----------
prov = []
for z in ZIPS:
    for t in TAX:
        skip = 0
        while True:
            q = urllib.parse.urlencode({'version': '2.1', 'postal_code': z, 'enumeration_type': 'NPI-1', 'taxonomy_description': t,
                                        'limit': 200, 'skip': skip})
            r = get('https://npiregistry.cms.hhs.gov/api/?' + q)
            res = r.get('results', []); prov += res
            if len(res) < 200 or skip >= 1000: break
            skip += 200
json.dump(prov, open(f'{OUT}/nppes_primary_care.json', 'w'))
pc = {}
for p in prov:
    tx = [x for x in p.get('taxonomies', []) if x.get('primary')]
    if not tx or not any(t.lower() in (tx[0].get('desc') or '').lower() for t in TAX): continue
    for a in p.get('addresses', []):
        if a.get('address_purpose') != 'LOCATION' or a.get('state') != 'NY' or a.get('postal_code', '')[:5] not in ZIPS: continue
        key = (norm(a['address_1']), a['postal_code'][:5])
        pc.setdefault(key, dict(cat='health', name='Primary care practice', addr=key[0], city=a.get('city', ''), zip=key[1],
                                providers=0, lonlat=None, source='CMS NPPES'))
        pc[key]['providers'] += 1
health = list(pc.values())
print('primary-care providers', len(prov), 'practice addresses', len(health))

# ---------- geocode ----------
need = [d for d in groc + health if not d['lonlat']]
rows = io.StringIO(); w = csv.writer(rows)
for i, d in enumerate(need):
    w.writerow([i, d['addr'], d['city'], 'NY', d['zip']])
boundary = '----bellmore' + str(int(time.time()))
body = (f'--{boundary}\r\nContent-Disposition: form-data; name="benchmark"\r\n\r\nPublic_AR_Current\r\n'
        f'--{boundary}\r\nContent-Disposition: form-data; name="addressFile"; filename="a.csv"\r\nContent-Type: text/csv\r\n\r\n'
        + rows.getvalue() + f'\r\n--{boundary}--\r\n').encode()
req = urllib.request.Request('https://geocoding.geo.census.gov/geocoder/locations/addressbatch', data=body,
                             headers={**UA, 'Content-Type': f'multipart/form-data; boundary={boundary}'})
txt = urllib.request.urlopen(req, timeout=300).read().decode()
open(f'{OUT}/census_geocoder_result.csv', 'w').write(txt)
matched = 0
for r in csv.reader(io.StringIO(txt)):
    if len(r) > 5 and r[2] == 'Match':
        lon, lat = map(float, r[5].split(',')); need[int(r[0])]['lonlat'] = [lon, lat]; matched += 1
print('geocoded', matched, 'of', len(need))

feats = [{'type': 'Feature', 'properties': {k: v for k, v in d.items() if k != 'lonlat'},
          'geometry': {'type': 'Point', 'coordinates': [round(d['lonlat'][0], 6), round(d['lonlat'][1], 6)]}}
         for d in groc + health if d['lonlat']]
json.dump({'type': 'FeatureCollection', 'features': feats, 'retrieved': time.strftime('%Y-%m-%d'),
           'unmatched': [d['addr'] + ', ' + d['zip'] for d in groc + health if not d['lonlat']]},
          open('data/processed/supplementary_destinations.geojson', 'w'), indent=0)
print('written', len(feats))

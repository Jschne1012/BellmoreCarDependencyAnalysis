"""Download Nassau County parcels whose address ends in 11710 (2,000 records per request).
Writes data/raw/parcels/parcels_11710_raw.geojson. Run from the repository root."""
import json, urllib.request, urllib.parse, sys
B="https://gis.nassaucountyny.gov/server/rest/services/Hosted/Parcels_2026_Clean/FeatureServer/0/query"
fields="objectid,parid,parcel_address,category_description,luc,class,land_acres,t_section,t_block,t_lot_number_pref,school_dist"
feats=[]; off=0
while True:
    q=urllib.parse.urlencode({"where":"parcel_address like '%11710'","outFields":fields,"outSR":4326,"geometryPrecision":6,
      "orderByFields":"objectid","resultOffset":off,"resultRecordCount":2000,"f":"geojson"})
    d=json.load(urllib.request.urlopen(B+"?"+q, timeout=120))
    n=len(d["features"]); feats+=d["features"]; print(off,n,flush=True)
    if n<2000: break
    off+=2000
json.dump({"type":"FeatureCollection","features":feats},open("data/raw/parcels/parcels_11710_raw.geojson","w"),separators=(",",":"))
print("total",len(feats))

"""Download Nassau County's official parks layer (county, town and village parks and preserves, all of Nassau).
Writes data/raw/parks/nassau_parks.geojson. Run from the repository root."""
import json, urllib.request, urllib.parse
B = "https://gis.nassaucountyny.gov/server/rest/services/Hosted/Nassau_Parks/FeatureServer/0/query"
feats = []; off = 0
while True:
    q = urllib.parse.urlencode({"where": "1=1", "outFields": "objectid,ncid,pkname,owner,genericowner,facilitytype,acreage,source",
                                "outSR": 4326, "geometryPrecision": 6, "orderByFields": "objectid", "resultOffset": off,
                                "resultRecordCount": 2000, "f": "geojson"})
    d = json.load(urllib.request.urlopen(B + "?" + q, timeout=120))
    n = len(d["features"]); feats += d["features"]; print(off, n, flush=True)
    if n < 2000: break
    off += 2000
json.dump({"type": "FeatureCollection", "features": feats}, open("data/raw/parks/nassau_parks.geojson", "w"), separators=(",", ":"))
print("total", len(feats))

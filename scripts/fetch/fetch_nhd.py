"""USGS National Hydrography Dataset (NHD, large scale) water polygons near 11710, from The National Map service.
Added 30 Dec 2026: the Census TIGER area-water layer leaves out Bellmore Creek where it forms the eastern edge of 11710
south of Merrick Rd, and the residential canals beside it (Kopf, Clubhouse, Alder, Beach, Boundary). NHD maps them as
part of its estuary polygon.
Layers: 12 Waterbody (lakes, ponds, the estuary) and 9 Area (streams/rivers, canals as areas).
Out: data/raw/nhd/nhd_layer9.geojson, nhd_layer12.geojson (EPSG:4326). Run from the repository root."""
import os, subprocess, json, time
URL = 'https://hydro.nationalmap.gov/arcgis/rest/services/nhd/MapServer/{}/query'
BOX = '-73.70,40.55,-73.36,40.79'          # same area as step 45's reference layers
os.makedirs('data/raw/nhd', exist_ok=True)
for layer in (9, 12):
    out = f'data/raw/nhd/nhd_layer{layer}.geojson'
    for k in range(4):
        r = subprocess.run(['curl', '-s', '-m', '300', '-o', out, '-w', '%{http_code}', URL.format(layer),
                            '--data-urlencode', f'geometry={BOX}', '--data-urlencode', 'geometryType=esriGeometryEnvelope',
                            '--data-urlencode', 'inSR=4326', '--data-urlencode', 'spatialRel=esriSpatialRelIntersects',
                            '--data-urlencode', 'outFields=GNIS_NAME,FTYPE,FCODE,AREASQKM,FDATE',
                            '--data-urlencode', 'outSR=4326', '--data-urlencode', 'f=geojson'], capture_output=True, text=True)
        try:
            n = len(json.load(open(out))['features']); print(out, 'http', r.stdout, n, 'features'); break
        except Exception:
            print(out, 'http', r.stdout, 'retrying'); time.sleep(30)
    else:
        raise SystemExit('NHD download failed: ' + out)

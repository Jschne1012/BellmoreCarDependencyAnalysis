"""Map 5: Cars per Household, and How Workers Get to Work. 17x11 in landscape layout, EPSG:2263.
Left: average vehicles available per household by 2020 block group (ACS 2020-2024, table B25044).
Right: means of transportation to work for 11710, Nassau County and New York State (ACS 2020-2024, B08301).
Run from the repository root: python3 layouts/map05_vehicles_and_commute.py
Writes outputs/maps/Map05_Vehicles_and_Commute.pdf and .png (300 dpi).

Manual label placement: positions in data/manual/map05_label_positions.json ({label id: [x_ft, y_ft]})
override the automatic ones. To make that file, run with --workspace, which writes the unlabeled map frame
and every label to build/label_editor/ for tools/label_editor/build_editor.py (a drag-and-drop page)."""
import sys, os, csv, json, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from template import *
import geopandas as gpd
import pandas as pd
import numpy as np
from shapely.geometry import box, LineString, Point
from shapely.ops import unary_union
from matplotlib.lines import Line2D
from matplotlib.patches import Patch
from matplotlib.legend_handler import HandlerTuple

def rd(p): return gpd.read_file(p).to_crs(CRS)

# ---------- data ----------
zcta = rd('data/processed/zcta11710.geojson'); zcta = zcta[zcta.kind == 'zcta']
Z = zcta.geometry.iloc[0]
bg = rd("data/processed/acs11710.geojson"); bg["geometry"] = bg.geometry.make_valid().buffer(0)
places = rd('data/processed/ref_places.geojson')
water = rd('data/processed/water.geojson')      # TIGER area water + NHD canals and creeks (step 47)
roads = rd('data/processed/ref_roads.geojson')
parks = rd('data/processed/parks.geojson')   # county parks plus 11710 pocket parks
PARK = '#a6d49a'

ACS = json.load(open('data/processed/acs_zcta_comparison.json'))
GEO = {'11710': '86000US11710', 'Nassau County': '05000US36059', 'New York State': '04000US36'}

def vehicles(g):
    E = ACS['data'][g]['B25044']['estimate']
    e = lambda i: E[f'B25044{i:03d}']
    by = [e(a) + e(b) for a, b in [(3, 10), (4, 11), (5, 12), (6, 13), (7, 14), (8, 15)]]   # 0,1,2,3,4,5+
    hh = e(1)
    return dict(vph=sum(k * n for k, n in enumerate(by)) / hh, two=100 * sum(by[2:]) / hh, zero=100 * by[0] / hh, hh=hh)
VEH = {k: vehicles(g) for k, g in GEO.items()}

# commute categories (B08301 line numbers)
MODES = [('Drove alone', [3]), ('Carpooled', [4]), ('LIRR / commuter rail', [13]), ('Subway', [12]), ('Bus', [11]),
         ('Taxi or ride-hail', [16]), ('Walked', [19]), ('Bicycle', [18]), ('Other means', [14, 15, 17, 20]),
         ('Worked from home', [21])]
def commute(g):
    E = ACS['data'][g]['B08301']['estimate']; M = ACS['data'][g]['B08301']['error']
    T, MT = E['B08301001'], M['B08301001']
    out = []
    for name, ids in MODES:
        x = sum(E[f'B08301{i:03d}'] for i in ids)
        mx = math.sqrt(sum(M[f'B08301{i:03d}'] ** 2 for i in ids))
        p = x / T
        under = mx ** 2 - p ** 2 * MT ** 2
        mp = math.sqrt(under if under > 0 else mx ** 2 + p ** 2 * MT ** 2) / T     # ACS proportion MOE formula
        out.append((name, 100 * p, 100 * mp))
    E2 = lambda i: E[f'B08301{i:03d}']
    return out, dict(workers=T, car=100 * E2(2) / T, transit=100 * E2(10) / T, wfh=100 * E2(21) / T,
                     car_of_commuters=100 * E2(2) / (T - E2(21)))
COM = {k: commute(g) for k, g in GEO.items()}

# OSM streets for texture; LIRR network and stations (all built by pipeline step 45)
streets = rd('data/processed/ref_streets_osm.geojson').geometry
lirr = rd('data/processed/ref_lirr_network.geojson').geometry
stations = rd('data/processed/ref_lirr_stations.geojson')

# ---------- classes ----------
BRK = [1.90, 2.10, 2.30, 2.50]
RAMP = ['#fbe6d2', '#f5bf92', '#eb945a', '#d1652c', '#9c3a0c']
LAB = ['Under 1.90', '1.90 – 2.09', '2.10 – 2.29', '2.30 – 2.49', '2.50 or more']
bg['cls'] = np.digitize(bg.vph, BRK)
bg['col'] = [RAMP[c] for c in bg.cls]
counts = bg[bg.w >= 0.5].cls.value_counts().to_dict()

# ---------- page ----------
fig = page()
MX, MY, MW, MH = 0.6, 0.55, 7.0, 10.0
SCALE = 38000
ftin = SCALE / 12
bx = Z.bounds; cx, cy = (bx[0] + bx[2]) / 2 + 300, (bx[1] + bx[3]) / 2
MAIN = (cx - ftin * MW / 2, cy - ftin * MH / 2, cx + ftin * MW / 2, cy + ftin * MH / 2)
ax = frame(fig, MX, MY, MW, MH, MAIN, bg=C['water'], lw=1.2)
xmin, xmax = ax.get_xlim(); ymin, ymax = ax.get_ylim()
EXT = box(xmin, ymin, xmax, ymax)

# ---------- label registry (manual overrides + workspace export) ----------
WORKSPACE = '--workspace' in sys.argv
OVR_PATH = 'data/manual/map05_label_positions.json'
OVR = json.load(open(OVR_PATH)) if os.path.exists(OVR_PATH) else {}
LABELS = []
def put(lid, group, x, y, text, fs, weight='normal', style='normal', color=C['ink'], ha='center', va='center',
        rotation=0, halo=(2.6, 'white'), z=16, note=''):
    ax0, ay0 = x, y
    if lid in OVR: x, y = OVR[lid]
    LABELS.append(dict(id=lid, group=group, note=note, text=text, x=x, y=y, auto=[ax0, ay0], fs=fs, weight=weight,
                       style=style, color=color, ha=ha, va=va, rotation=rotation, halo=list(halo)))
    if not WORKSPACE:
        ax.text(x, y, text, fontsize=fs, fontweight=weight, fontstyle=style, color=color, ha=ha, va=va, rotation=rotation,
                rotation_mode='anchor' if rotation else 'default', path_effects=[pe.withStroke(linewidth=halo[0], foreground=halo[1])], zorder=z)
    return x, y
class _Rec:                      # stands in for an axis so template.line_label's placement can be registered
    def text(self, x, y, t, **k): self.last = (x, y, t, k)

wclip = water[water.intersects(EXT)].copy(); wclip['geometry'] = wclip.intersection(EXT)
W = unary_union(wclip.geometry.make_valid().buffer(0))
land = EXT.difference(W)
gpd.GeoSeries([land], crs=CRS).plot(ax=ax, color='#ebe8e1', lw=0, zorder=1)

sv = streets[streets.intersects(EXT)]
sv.plot(ax=ax, color='white', lw=0.45, zorder=2)

# choropleth (block groups are already clipped to 11710)
bgl = bg.copy(); bgl['geometry'] = bgl.geometry.difference(W)
bgl.plot(ax=ax, color=bgl.col, lw=0, zorder=3)
bgl[bgl.w < 0.5].plot(ax=ax, facecolor='none', edgecolor='#ffffff', hatch='////', lw=0, zorder=4, alpha=0.9)
# parkland (Nassau County parks layer), shaded green over the choropleth and the surrounding land; ponds stay water
pk = parks[parks.intersects(EXT)].copy(); pk['geometry'] = pk.geometry.make_valid().buffer(0).intersection(EXT).difference(W)
pk = pk[~pk.is_empty]
pk.plot(ax=ax, color=PARK, lw=0, zorder=4.5)
gpd.clip(sv, Z).plot(ax=ax, color='white', lw=0.35, alpha=0.55, zorder=5)
bgl.boundary.plot(ax=ax, color='white', lw=0.9, zorder=6)
gpd.GeoSeries([W], crs=CRS).boundary.plot(ax=ax, color=C['waterline'], lw=0.35, zorder=6)

# hamlet line between Bellmore and North Bellmore
pl = places[places.NAME.isin(['Bellmore', 'North Bellmore'])]
hl = pl[pl.NAME == 'Bellmore'].boundary.iloc[0].intersection(pl[pl.NAME == 'North Bellmore'].boundary.iloc[0])
gpd.GeoSeries([hl], crs=CRS).plot(ax=ax, color=C['ink'], lw=0.8, ls=(0, (4, 2)), alpha=0.7, zorder=7)


# Main roads the Census layer lacks here (Merrick Rd, Bellmore Ave): drawn from OpenStreetMap in the same style (28 Dec 2026)
_osm = rd('data/processed/ref_streets_osm.geojson')
OSM_MAIN = _osm[_osm.highway.isin(['primary', 'secondary', 'primary_link', 'secondary_link']) & _osm['name'].isin(['Merrick Road', 'Bellmore Avenue'])]
OSM_NAMES = {'Merrick Rd': 'Merrick Road', 'Bellmore Ave': 'Bellmore Avenue'}

# roads
rv = roads[roads.intersects(EXT)].copy(); rv['geometry'] = rv.intersection(EXT)
r1 = rv[rv.MTFCC == 'S1100']; r2 = rv[rv.MTFCC == 'S1200']
om = OSM_MAIN[OSM_MAIN.intersects(EXT)].copy(); om['geometry'] = om.intersection(EXT)
r2 = pd.concat([r2[['geometry']], om[['geometry']]], ignore_index=True)
r2.plot(ax=ax, color='white', lw=2.6, zorder=8); r1.plot(ax=ax, color='white', lw=4.2, zorder=8)
r2.plot(ax=ax, color='#7d838a', lw=1.1, zorder=9); r1.plot(ax=ax, color='#585e66', lw=2.4, zorder=9)

lv = lirr.intersection(EXT)
lv.plot(ax=ax, color=C['rail'], lw=2.4, zorder=10)
lv.plot(ax=ax, color='white', lw=1.0, ls=(0, (4, 4)), zorder=11)

zcta.boundary.plot(ax=ax, color='white', lw=4.2, zorder=12)
zcta.boundary.plot(ax=ax, color=C['ink'], lw=1.7, zorder=13)

svs = stations[stations.within(EXT.buffer(-600))]
svs.plot(ax=ax, color='white', edgecolor=C['ink'], markersize=58, lw=1.7, zorder=14)
for _, s in svs.iterrows():
    if s['name'] == 'Bellmore': continue          # station marker kept, label omitted on this layout
    put('station:' + s['name'], 'Station', s.geometry.x, s.geometry.y + 700, s['name'], 6.6, style='italic', va='bottom', z=15)

# block-group values
# Each value sits at the block group's population-weighted center: the mean of its 2020 Census block
# centroids weighted by block population inside 11710. A center that falls outside its own block group
# (possible in concave shapes) is moved to the nearest point inside it.
blk = rd('data/processed/blocks11710.geojson'); blk['bg'] = blk.geoid.str[:12]
blk['px'] = blk.geometry.representative_point().x; blk['py'] = blk.geometry.representative_point().y
moved = []; vboxes = []
for _, b in bg[bg.w >= 0.5].iterrows():
    g = b.geometry.difference(W)
    bb = blk[(blk.bg == b.geoid) & (blk.pin > 0)]
    p = Point((bb.px * bb.pin).sum() / bb.pin.sum(), (bb.py * bb.pin).sum() / bb.pin.sum())
    inner = g.buffer(-150)
    if not inner.contains(p):
        from shapely.ops import nearest_points
        p = nearest_points(inner if not inner.is_empty else g, p)[0]; moved.append(b.geoid)
    vx, vy = put('value:' + b.geoid, 'Block-group value', p.x, p.y, f'{b.vph:.2f}', 6.6, weight='bold', halo=(2.2, 'white'),
                 note=f'Block group {b.geoid}')
    vboxes.append(box(vx - 420, vy - 200, vx + 420, vy + 200))

# road labels
def rlab(names, lon, lat, text, fs=6.2, weight='normal', dy=0):
    g = rv[rv.FULLNAME.isin(names)]
    if not len(g):
        g = om[om['name'].isin([OSM_NAMES.get(n, n) for n in names])]
    if not len(g): return
    r = _Rec(); line_label(r, unary_union(g.geometry), ll2sp(lon, lat), text, fs=fs, color='#3b3f45', weight=weight, dy=dy, z=17)
    x, y, t, k = r.last
    put('road:' + text, 'Road', x, y, t, fs, weight=weight, color='#3b3f45', rotation=k['rotation'], z=17)
rlab(['Southern State Pkwy'], -73.5545, 40.6935, 'SOUTHERN STATE PKWY', fs=6.3, weight='bold', dy=-520)
rlab(['Wantagh State Pkwy'], -73.5085, 40.6585, 'WANTAGH STATE PKWY', fs=6.3, weight='bold', dy=-480)
rlab(['Sunrise Hwy', 'State Rte 27'], -73.5555, 40.6645, 'Sunrise Hwy (NY 27)', dy=560)
rlab(['Merrick Rd', 'State Rte 27A'], -73.5555, 40.6575, 'Merrick Rd (NY 27A)', dy=-500)
rlab(['Hempstead Tpke', 'State Rte 24'], -73.5505, 40.7115, 'Hempstead Tpke (NY 24)', dy=-500)
rlab(['Newbridge Rd', 'State Rte 106'], -73.5385, 40.7005, 'Newbridge Rd', dy=-430)
rlab(['Jerusalem Ave'], -73.5600, 40.6990, 'Jerusalem Ave', dy=420)
rlab(['Bellmore Ave'], -73.5232, 40.6815, 'Bellmore Ave', dy=380)

# place labels
# hamlet names: nearest open spot to each hamlet's center that clears the value labels, stations and major roads
obst = unary_union(vboxes + [g.buffer(500) for g in svs.geometry] + [g.buffer(180) for g in rv.geometry] + [lv.iloc[0].buffer(180)])
rend = fig.canvas.get_renderer()
def text_half(txt, fs, pad=260):
    t = ax.text(0, 0, txt, fontsize=fs, fontweight='bold'); e = t.get_window_extent(renderer=rend); t.remove()
    return e.width / fig.dpi * ftin / 2 + pad, e.height / fig.dpi * ftin / 2 + pad * 0.6
for nm, cdp in (('NORTH BELLMORE', 'North Bellmore'), ('BELLMORE', 'Bellmore')):
    hw, hh = text_half(nm, 10)
    area = places[places.NAME == cdp].geometry.iloc[0].intersection(Z).difference(W)
    c0 = area.centroid; best = None
    bx0, by0, bx1, by1 = area.bounds
    for gx in np.arange(bx0, bx1, 150):
        for gy in np.arange(by0, by1, 150):
            r = box(gx - hw, gy - hh, gx + hw, gy + hh)
            if not area.buffer(-60).contains(r) or r.intersects(obst): continue
            d = Point(gx, gy).distance(c0)
            if best is None or d < best[0]: best = (d, gx, gy)
    x, y = (best[1], best[2]) if best else (c0.x, c0.y)
    print('hamlet label', nm, 'offset from center (ft):', round(best[0]) if best else 'fallback')
    put('hamlet:' + nm, 'Hamlet (11710)', x, y, nm, 10, weight='bold', halo=(3, 'white'), z=18)
for nm, lon, lat, fs, col in (
                              ('MERRICK', -73.5640, 40.6560, 7.5, '#6b6459'), ('NORTH MERRICK', -73.5700, 40.6900, 7.5, '#6b6459'),
                              ('WANTAGH', -73.5020, 40.6700, 7.5, '#6b6459'), ('NORTH WANTAGH', -73.4960, 40.6980, 7.5, '#6b6459'),
                              ('LEVITTOWN', -73.5150, 40.7280, 7.5, '#6b6459'), ('EAST MEADOW', -73.5620, 40.7180, 7.5, '#6b6459')):
    x, y = ll2sp(lon, lat)
    if not EXT.buffer(-1500).contains(Point(x, y)): continue
    put('place:' + nm, 'Neighboring place', x, y, nm, fs, weight='bold', color=col, halo=(3, 'white'), z=18)

named = wclip[wclip.FULLNAME.notna()].dissolve('FULLNAME').reset_index(); named['a'] = named.area
done = []
for _, w in named.sort_values('a', ascending=False).iterrows():
    if w.a < 0.12 * 27878400 or len(done) >= 4: continue
    rp = w.geometry.representative_point()
    if not EXT.buffer(-1500).contains(rp): continue
    put('water:' + w.FULLNAME, 'Water', rp.x, rp.y, w.FULLNAME, 6.6, style='italic', color=C['waterlabel'], halo=(2.2, C['water']), z=15)
    done.append(w.FULLNAME)

grid_ticks(ax, step=5000)
conv = north_arrow(ax, 0.91, 0.92, size_in=0.55)
x0, y0 = xmin + 0.22 * ftin, ymin + 0.2 * ftin
ax.add_patch(FancyBboxPatch((x0, y0), 2.35 * ftin, 0.95 * ftin, boxstyle='round,pad=0,rounding_size=%f' % (0.06 * ftin),
                            fc='white', ec=C['rule'], lw=0.6, alpha=0.93, zorder=55))
scale_bar(ax, 0.05, 0.047, miles=(0, 0.25, 0.5, 1))
ax.text(x0 + 0.12 * ftin, y0 + 0.86 * ftin, f'Scale 1:{round(scale_denominator(ax)):,} at 17 × 11 in', fontsize=6.5, va='top', zorder=61)

if WORKSPACE:
    from matplotlib.transforms import Bbox
    os.makedirs('build/label_editor', exist_ok=True)
    fig.savefig('build/label_editor/map05_frame.png', dpi=200, bbox_inches=Bbox([[MX, MY], [MX + MW, MY + MH]]))
    json.dump(dict(map='Map 5: Cars per Household', frame_in=[MW, MH], extent=[xmin, ymin, xmax, ymax],
                   override_file=OVR_PATH, labels=LABELS), open('build/label_editor/map05_labels.json', 'w'))
    print('workspace written:', len(LABELS), 'labels'); sys.exit(0)

# ---------- right column ----------
RX, RW = 8.05, 8.4
v, n, s = VEH['11710'], VEH['Nassau County'], VEH['New York State']
c11 = COM['11710'][1]
fig.text(RX / PAGE_W, 10.42 / PAGE_H, (SERIES + ' · Map 5 · Built for driving').upper(), fontsize=7, color=C['accent'], fontweight='bold', va='top')
fig.text(RX / PAGE_W, 10.17 / PAGE_H, 'Cars per Household', fontsize=26, fontweight='bold', va='top')
fig.text(RX / PAGE_W, 9.62 / PAGE_H, 'Vehicles available per household, and how workers in ZIP 11710 get to work',
         fontsize=10.5, va='top')
fig.text(RX / PAGE_W, 9.30 / PAGE_H,
         f'The typical Bellmore household keeps two vehicles. {v["two"]:.1f}% of households have two or more, against {n["two"]:.1f}% '
         f'across Nassau County\nand {s["two"]:.1f}% statewide; only {v["zero"]:.1f}% have none. Even with an LIRR station in the middle of '
         f'the ZIP, {c11["car_of_commuters"]:.0f}% of\nresidents who travel to work go by car.',
         fontsize=8.3, va='top', color=C['mute'], linespacing=1.4)

# stat tiles
TY, TH = 8.62, 0.95
tw = (RW - 2 * 0.15) / 3
for i, (k, col) in enumerate((('11710', C['accent']), ('Nassau County', '#5d646b'), ('New York State', '#5d646b'))):
    tx = RX + i * (tw + 0.15)
    fig.add_artist(FancyBboxPatch((tx / PAGE_W, (TY - TH) / PAGE_H), tw / PAGE_W, TH / PAGE_H, transform=fig.transFigure,
                                  boxstyle='round,pad=0,rounding_size=0.004', fc='#faf8f4' if i else '#fdf1e7',
                                  ec=col if i == 0 else C['rule'], lw=0.9 if i == 0 else 0.6))
    fig.text((tx + 0.14) / PAGE_W, (TY - 0.12) / PAGE_H, ('ZIP ' + k) if k == '11710' else k, fontsize=7.4, fontweight='bold',
             color=col, va='top')
    fig.text((tx + 0.14) / PAGE_W, (TY - 0.33) / PAGE_H, f'{VEH[k]["vph"]:.2f}', fontsize=22, fontweight='bold', color=col if i == 0 else C['ink'], va='top')
    fig.text((tx + 1.05) / PAGE_W, (TY - 0.45) / PAGE_H, 'vehicles per\nhousehold', fontsize=7, color=C['mute'], va='top', linespacing=1.1)
    fig.text((tx + 0.14) / PAGE_W, (TY - 0.78) / PAGE_H, f'{VEH[k]["two"]:.1f}% of households have 2 or more',
             fontsize=6.8, color=C['mute'], va='top')

# map legend
LY = 7.42
rule(fig, RX, LY + 0.1, RW)
fig.text(RX / PAGE_W, LY / PAGE_H, 'Map legend', fontsize=9, fontweight='bold', va='top')
fig.text(RX / PAGE_W, (LY - 0.24) / PAGE_H, 'Average vehicles available per household, by block group',
         fontsize=7, va='top', color=C['mute'])
sw, sh = 0.62, 0.17
for i, (col, lab) in enumerate(zip(RAMP, LAB)):
    yy = LY - 0.50 - i * 0.205
    fig.add_artist(Rectangle((RX / PAGE_W, yy / PAGE_H), sw / PAGE_W, sh / PAGE_H, transform=fig.transFigure, fc=col, ec='white', lw=0.5))
    fig.text((RX + sw + 0.1) / PAGE_W, (yy + sh / 2) / PAGE_H, lab, fontsize=7, va='center')
    fig.text((RX + 2.05) / PAGE_W, (yy + sh / 2) / PAGE_H, f'{counts.get(i, 0)} block groups', fontsize=6.4, va='center', color=C['mute'])
yy = LY - 0.50 - 5 * 0.205
fig.add_artist(Rectangle((RX / PAGE_W, yy / PAGE_H), sw / PAGE_W, sh / PAGE_H, transform=fig.transFigure, fc='#eb945a', ec='white', lw=0.5))
fig.add_artist(Rectangle((RX / PAGE_W, yy / PAGE_H), sw / PAGE_W, sh / PAGE_H, transform=fig.transFigure, fc='none', ec='white', hatch='////', lw=0))
fig.text((RX + sw + 0.1) / PAGE_W, (yy + sh / 2) / PAGE_H, 'Block group mostly outside 11710 (value not labeled)', fontsize=7, va='center')
_nh = sum(1 for k in OVR if k.startswith('value:'))
_num = {1: 'one', 2: 'two', 3: 'three', 4: 'four', 5: 'five'}.get(_nh, str(_nh))
fig.text(RX / PAGE_W, (yy - 0.12) / PAGE_H, 'Values are placed at each block group\'s population-weighted center\n(2020 Census blocks)' +
         (f'; {_num} {"was" if _nh == 1 else "were"} shifted by hand for legibility.' if _nh else '.'),
         fontsize=6.4, va='top', color=C['mute'], fontstyle='italic')

H = [
    ((Line2D([], [], color='white', lw=4.0), Line2D([], [], color=C['ink'], lw=1.7)), 'ZIP 11710 (Census 2020 ZCTA)'),
    (Line2D([], [], color=C['ink'], lw=0.9, ls=(0, (4, 2)), alpha=0.7), 'Bellmore / North Bellmore line'),
    (Line2D([], [], color='#585e66', lw=2.4), 'Parkway'),
    (Line2D([], [], color='#7d838a', lw=1.2), 'Major road or state route (Census; OSM for Merrick Rd, Bellmore Ave)'),
    (Line2D([], [], color='#b9b5ad', lw=0.8), 'Local street (OpenStreetMap)'),
    ((Line2D([], [], color=C['rail'], lw=2.4), Line2D([], [], color='white', lw=1.0, ls=(0, (3, 3)))), 'LIRR Babylon Branch'),
    (Line2D([], [], marker='o', color='none', markerfacecolor='white', markeredgecolor=C['ink'], markeredgewidth=1.5, markersize=7), 'LIRR station'),
    (Patch(fc=PARK, ec='none', lw=0), 'Parkland'),
    (Patch(fc=C['water'], ec=C['waterline'], lw=0.5), 'Water'),
]
lax = fig.add_axes([(RX + 4.55) / PAGE_W, (LY - 1.95) / PAGE_H, 3.8 / PAGE_W, 1.57 / PAGE_H]); lax.axis('off')
lax.legend([h for h, _ in H], [t for _, t in H], loc='upper left', frameon=False, fontsize=7, handlelength=2.6,
           labelspacing=0.42, borderaxespad=0, handler_map={tuple: HandlerTuple(ndivide=None, pad=0)})
fig.text((RX + 4.55) / PAGE_W, (LY - 0.24) / PAGE_H, 'Reference features', fontsize=7, va='top', color=C['mute'])

# ---------- commute chart ----------
CY0 = 5.42
rule(fig, RX, CY0 + 0.1, RW)
fig.text(RX / PAGE_W, CY0 / PAGE_H, 'How workers get to work', fontsize=9, fontweight='bold', va='top')
fig.text(RX / PAGE_W, (CY0 - 0.24) / PAGE_H,
         f'Share of workers aged 16 and over by usual means of transportation to work. In 11710, {c11["car"]:.1f}% drive or carpool, '
         f'{c11["transit"]:.1f}% ride transit\nand {c11["wfh"]:.1f}% work from home ({c11["workers"]:,.0f} workers).',
         fontsize=7, va='top', color=C['mute'], linespacing=1.35)
cax = fig.add_axes([(RX + 1.45) / PAGE_W, 1.72 / PAGE_H, (RW - 1.85) / PAGE_W, (CY0 - 2.42) / PAGE_H])
series = [('11710', C['accent']), ('Nassau County', '#7d858c'), ('New York State', '#cdd0d4')]
nm = [m for m, _ in MODES]
yb = []
for i in range(len(nm)): yb.append(i + (0.45 if nm[i] == 'Worked from home' else 0))
yb = np.array(yb)
bh = 0.26
for j, (k, col) in enumerate(series):
    vals = [p for _, p, _ in COM[k][0]]; moes = [m for _, _, m in COM[k][0]]
    yy = yb + (j - 1) * bh
    cax.barh(yy, vals, height=bh * 0.92, color=col, zorder=3)
    if k == '11710':
        cax.errorbar(vals, yy, xerr=moes, fmt='none', ecolor=C['ink'], elinewidth=0.6, capsize=1.6, capthick=0.6, zorder=4)
    for y_, v_, m_ in zip(yy, vals, moes):
        xo = v_ + (m_ if k == '11710' else 0) + 0.9
        cax.text(xo, y_, f'{v_:.1f}%', va='center', ha='left', fontsize=6.5 if k == '11710' else 5.9,
                 fontweight='bold' if k == '11710' else 'normal', color=C['ink'] if k == '11710' else C['mute'], zorder=5)
cax.set_yticks(yb); cax.set_yticklabels(nm, fontsize=7.4)
cax.invert_yaxis()
cax.set_xlim(0, 75)
cax.set_xticks(range(0, 76, 10)); cax.set_xticklabels([f'{t}%' for t in range(0, 76, 10)], fontsize=6.4, color=C['mute'])
cax.xaxis.grid(True, color='#e6e3dc', lw=0.6, zorder=0)
for sp in ('top', 'right'): cax.spines[sp].set_visible(False)
cax.spines['left'].set_color(C['ink']); cax.spines['bottom'].set_color(C['rule'])
cax.tick_params(axis='y', length=0, pad=6); cax.tick_params(axis='x', length=0)
cax.set_ylim(yb[-1] + 0.6, yb[0] - 0.6)
sep = (yb[-2] + yb[-1]) / 2
cax.axhline(sep, color=C['rule'], lw=0.6, ls=(0, (3, 2)), zorder=1)
cax.text(74.5, sep - 0.08, 'not a trip to work', ha='right', va='bottom', fontsize=6, color=C['mute'], fontstyle='italic')
cax.set_xlabel('')
# bracket: car modes
cax.annotate('', xy=(-0.205, yb[0] - 0.42), xytext=(-0.205, yb[1] + 0.42), xycoords=('axes fraction', 'data'),
             arrowprops=dict(arrowstyle='-', color=C['accent'], lw=1.6), annotation_clip=False)
cax.text(-0.225, (yb[0] + yb[1]) / 2, 'BY CAR', rotation=90, va='center', ha='right', fontsize=6.4, fontweight='bold',
         color=C['accent'], transform=cax.get_yaxis_transform())
cax.annotate('', xy=(-0.205, yb[2] - 0.42), xytext=(-0.205, yb[4] + 0.42), xycoords=('axes fraction', 'data'),
             arrowprops=dict(arrowstyle='-', color='#5d646b', lw=1.6), annotation_clip=False)
cax.text(-0.225, (yb[2] + yb[4]) / 2, 'TRANSIT', rotation=90, va='center', ha='right', fontsize=6.4, fontweight='bold',
         color='#5d646b', transform=cax.get_yaxis_transform())
lh = [Patch(fc=c) for _, c in series]
cax.legend(lh, ['ZIP 11710 (whiskers: 90% margin of error)', 'Nassau County', 'New York State'], loc='center right',
           frameon=True, framealpha=0.95, edgecolor='none', fontsize=6.8, handlelength=1.4, bbox_to_anchor=(1.0, 0.42))

# ---------- notes ----------
rule(fig, RX, 1.38, RW)
fig.text(RX / PAGE_W, 1.28 / PAGE_H,
         'Data: US Census Bureau, American Community Survey 2020–2024 5-year estimates, tables B25044 (Tenure by Vehicles Available) and B08301 (Means of\n'
         'Transportation to Work), retrieved through Census Reporter. Vehicles available are cars, vans and trucks kept at home for household use; "5 or more" is\n'
         'counted as 5, so averages are slightly low. Block-group estimates carry wide margins of error; read classes as approximate. Block groups are 2020 geography\n'
         'clipped to ZCTA 11710. Parkland: Nassau County GIS parks plus park-class parcels. Streets: OpenStreetMap contributors (ODbL). Roads, water, places: Census 2024 TIGER/Line.\n'
         'Canals and creeks: USGS National Hydrography Dataset. LIRR: MTA GTFS. ' + CRS_NOTE,
         fontsize=5.9, va='top', color=C['mute'], linespacing=1.38)
fig.text(RX / PAGE_W, 0.45 / PAGE_H, CREDIT, fontsize=7.5, fontweight='bold', va='bottom')
fig.text((RX + RW) / PAGE_W, 0.45 / PAGE_H, f'Grid: state-plane feet · Arrow points to true north (convergence {abs(conv):.1f}°)',
         fontsize=6, color=C['mute'], va='bottom', ha='right')

ax.set_xlabel(''); ax.set_ylabel('')
os.makedirs('outputs/maps', exist_ok=True)
out = 'outputs/maps/Map05_Vehicles_and_Commute'
fig.savefig(out + '.pdf'); fig.savefig(out + '.png', dpi=300)
print('scale 1:', round(scale_denominator(ax)), 'classes', counts)
print({k: {a: round(b, 2) for a, b in d.items()} for k, d in VEH.items()})
for k in COM: print(k, [(a, round(b, 1), round(c, 1)) for a, b, c in COM[k][0]], {a: round(b, 1) for a, b in COM[k][1].items()})
print('water', done); print('labels moved inside their block group:', moved)

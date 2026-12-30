"""Map 2: Locating Bellmore. 17x11 in landscape layout, EPSG:2263.
Run from the repository root: python3 layouts/map02_locating_bellmore.py
Writes outputs/maps/Map02_Locating_Bellmore.pdf and .png (300 dpi)."""
import sys, csv, json, math
sys.path.insert(0, __import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from template import *
import geopandas as gpd
import pandas as pd
from shapely.geometry import box, LineString, Point
from shapely.ops import unary_union, linemerge
from matplotlib.lines import Line2D
from matplotlib.patches import Patch
from matplotlib.legend_handler import HandlerTuple

R = ''   # paths are relative to the repository root
def rd(p, **k): return gpd.read_file(p, **k).to_crs(CRS)

# ---------- data ----------
zcta = rd(R + 'data/processed/zcta11710.geojson'); zcta = zcta[zcta.kind == 'zcta']
Z = zcta.geometry.iloc[0]
P = R + 'data/processed/'
places = rd(P + 'ref_places.geojson')
cousub = rd(P + 'ref_county_subdivisions.geojson')
water = rd(P + 'water.geojson')                 # TIGER area water + NHD canals and creeks (step 47)
roads = rd(P + 'ref_roads.geojson')
states = rd(P + 'ref_states.geojson')
counties = rd(P + 'ref_counties.geojson')

# LIRR network and stations (built from the MTA GTFS feed by pipeline step 45)
lirr = rd(P + 'ref_lirr_network.geojson').geometry
stations = rd(P + 'ref_lirr_stations.geojson')

# ---------- page ----------
fig = page()
CX, CY = ll2sp(-73.531, 40.6655)
HW = 4.6 * FT_PER_MI
MAIN = (CX - HW, CY - HW * 10 / 11, CX + HW, CY + HW * 10 / 11)
ax = frame(fig, 0.6, 0.55, 11.0, 10.0, MAIN, bg=C['water'], lw=1.2)
xmin, xmax = ax.get_xlim(); ymin, ymax = ax.get_ylim()
EXT = box(xmin, ymin, xmax, ymax)

# land = extent minus water
wclip = water[water.intersects(EXT)].copy(); wclip['geometry'] = wclip.intersection(EXT)
WU = unary_union(wclip.geometry.buffer(0))
land = EXT.difference(WU)
gpd.GeoSeries([land], crs=CRS).plot(ax=ax, color=C['land'], lw=0, zorder=1)
gpd.GeoSeries([WU], crs=CRS).boundary.plot(ax=ax, color=C['waterline'], lw=0.35, zorder=2)

# 11710 highlight
gpd.GeoSeries([zcta.geometry.iloc[0].difference(WU)], crs=CRS).plot(ax=ax, color=C['accentfill'], alpha=0.55, lw=0, zorder=3)   # land only

# hamlet / village boundaries
pl = places[places.intersects(EXT)].copy(); pl['geometry'] = pl.intersection(EXT)
pl.boundary.plot(ax=ax, color=C['faint'], lw=0.55, ls=(0, (3, 2)), zorder=4)

# town boundaries
towns = cousub[(cousub.COUNTYFP == '059') & cousub.intersects(EXT)].copy()
tb = unary_union([g.boundary for g in towns.geometry]).intersection(EXT.buffer(-10))
tb = tb.difference(WU.buffer(200))  # keep the line on land
gpd.GeoSeries([tb], crs=CRS).plot(ax=ax, color='#6f6a62', lw=1.1, ls=(0, (6, 2, 1, 2)), zorder=5)


# Main roads the Census layer lacks here (Merrick Rd, Bellmore Ave): drawn from OpenStreetMap in the same style (28 Dec 2026)
_osm = rd('data/processed/ref_streets_osm.geojson')
OSM_MAIN = _osm[_osm.highway.isin(['primary', 'secondary', 'primary_link', 'secondary_link']) & _osm['name'].isin(['Merrick Road', 'Bellmore Avenue'])]
OSM_NAMES = {'Merrick Rd': 'Merrick Road', 'Bellmore Ave': 'Bellmore Avenue'}

# roads
rv = roads[roads.intersects(EXT)].copy(); rv['geometry'] = rv.intersection(EXT)
r2 = rv[rv.MTFCC == 'S1200']; r1 = rv[rv.MTFCC == 'S1100']
om = OSM_MAIN[OSM_MAIN.intersects(EXT)].copy(); om['geometry'] = om.intersection(EXT)
r2 = pd.concat([r2[['geometry']], om[['geometry']]], ignore_index=True)
r2.plot(ax=ax, color='white', lw=2.4, zorder=6); r1.plot(ax=ax, color='white', lw=4.4, zorder=6)
r2.plot(ax=ax, color=C['road2'], lw=1.2, zorder=7); r1.plot(ax=ax, color=C['road1'], lw=2.6, zorder=8)

# LIRR
lv = lirr.intersection(EXT)
lv.plot(ax=ax, color=C['rail'], lw=2.2, zorder=9)
lv.plot(ax=ax, color='white', lw=1.0, ls=(0, (4, 4)), zorder=10)

# 11710 outline on top of roads
zcta.boundary.plot(ax=ax, color='white', lw=4.0, zorder=11)
zcta.boundary.plot(ax=ax, color=C['accent'], lw=2.0, zorder=12)

# stations
sv = stations[stations.within(EXT.buffer(-800))]
lab_ok = EXT.buffer(-4500)
sv.plot(ax=ax, color='white', edgecolor=C['ink'], markersize=46, lw=1.6, zorder=13)
OFF = {'Bellmore': (0, -1500, 'center', 'top'), 'Merrick': (0, -1450, 'center', 'top'), 'Wantagh': (0, -1450, 'center', 'top'),
       'Freeport': (0, -1450, 'center', 'top'), 'Seaford': (0, -1450, 'center', 'top'), 'Baldwin': (0, -1450, 'center', 'top'),
       'Massapequa': (0, -1450, 'center', 'top')}
for _, s in sv.iterrows():
    if not lab_ok.contains(s.geometry): continue
    dx, dy, ha, va = OFF.get(s['name'], (900, 900, 'left', 'bottom'))
    ax.text(s.geometry.x + dx, s.geometry.y + dy, s['name'] + (' station' if s['name'] == 'Bellmore' else ''),
            ha=ha, va=va, fontsize=7.5 if s['name'] == 'Bellmore' else 6.5, fontstyle='italic',
            fontweight='bold' if s['name'] == 'Bellmore' else 'normal', path_effects=HALO, zorder=14)

# road labels (name, filter, anchor lon/lat, text)
def rlab(names, lon, lat, text, fs=6.3, weight='normal', dy=0):
    g = rv[rv.FULLNAME.isin(names)]
    if not len(g):
        g = om[om['name'].isin([OSM_NAMES.get(n, n) for n in names])]
    if len(g) == 0: return
    line_label(ax, unary_union(g.geometry), ll2sp(lon, lat), text, fs=fs, color='#3b3f45', weight=weight, dy=dy)
rlab(['Southern State Pkwy'], -73.585, 40.6795, 'SOUTHERN STATE PKWY', fs=6.6, weight='bold')
rlab(['Wantagh State Pkwy'], -73.506, 40.648, 'WANTAGH STATE PKWY', fs=6.6, weight='bold')
rlab(['Meadowbrook State Pkwy'], -73.578, 40.632, 'MEADOWBROOK STATE PKWY', fs=6.6, weight='bold')
rlab(['Seaford Oyster Bay Expy'], -73.4865, 40.6855, 'SEAFORD–OYSTER BAY EXPY', fs=6.6, weight='bold')
rlab(['Sunrise Hwy', 'State Rte 27'], -73.556, 40.6638, 'Sunrise Hwy (NY 27)', dy=650)
rlab(['Merrick Rd', 'State Rte 27A'], -73.5462, 40.6588, 'Merrick Rd (NY 27A)', dy=-480)   # west of the ZIP, clear of WANTAGH and the Merrick station label
rlab(['Hempstead Tpke', 'State Rte 24'], -73.585, 40.712, 'Hempstead Tpke (NY 24)', dy=-560)
rlab(['Newbridge Rd', 'State Rte 106'], -73.5445, 40.7005, 'Newbridge Rd (NY 106)', dy=-520)
rlab(['Jerusalem Ave'], -73.588, 40.7008, 'Jerusalem Ave', dy=480)

# place labels
for _, p in pl.iterrows():
    a = p.geometry.area / 27878400
    if p.NAME in ('Bellmore', 'North Bellmore') or a < 0.45: continue
    rp = p.geometry.representative_point()
    if not EXT.buffer(-2500).contains(rp): continue
    ax.text(rp.x, rp.y, p.NAME.upper(), ha='center', va='center', fontsize=7, color='#6b6459',
            fontweight='medium', path_effects=HALO, zorder=15, wrap=True)
for nm, lon, lat in (('BELLMORE', -73.5275, 40.6505), ('NORTH BELLMORE', -73.5352, 40.6895)):
    x, y = ll2sp(lon, lat)
    ax.text(x, y, nm, ha='center', va='center', fontsize=12, fontweight='bold', color=C['accent'],
            path_effects=[pe.withStroke(linewidth=3.2, foreground='white')], zorder=16)
x, y = ll2sp(-73.5340, 40.6795)
ax.text(x, y, 'ZIP 11710', ha='center', va='center', fontsize=8.5, fontweight='bold', color='#7a2a08', path_effects=HALO, zorder=16)

# town labels along the town line
hob = unary_union([g.boundary for g in towns[towns.NAME == 'Hempstead'].geometry]).intersection(
      unary_union([g.boundary for g in towns[towns.NAME == 'Oyster Bay'].geometry]))
for nm, d in (('TOWN OF HEMPSTEAD', -700), ('TOWN OF OYSTER BAY', 700)):
    line_label(ax, hob, ll2sp(-73.475, 40.640), nm, fs=6.6, color='#6f6a62', weight='bold', dy=d)

# water labels
named = wclip[wclip.FULLNAME.notna()].dissolve('FULLNAME').reset_index()
named['a'] = named.area
done = set()
for _, w in named.sort_values('a', ascending=False).iterrows():
    if w.a < 0.25 * 27878400 or w.FULLNAME in done: continue
    rp = w.geometry.representative_point()
    if not EXT.buffer(-2000).contains(rp): continue
    ax.text(rp.x, rp.y, w.FULLNAME.replace('Chnnl', 'Channel'), ha='center', va='center', fontsize=6.8,
            fontstyle='italic', color=C['waterlabel'], path_effects=HALO_W, zorder=15)
    done.add(w.FULLNAME)
    if len(done) >= 6: break

grid_ticks(ax, step=10000)
conv = north_arrow(ax, 0.955, 0.885, size_in=0.6)
# scale bar box
x0, y0 = xmin + 0.25 * ax._ft_per_in, ymin + 0.22 * ax._ft_per_in
ax.add_patch(FancyBboxPatch((x0, y0), 2.9 * ax._ft_per_in, 0.95 * ax._ft_per_in, boxstyle='round,pad=0,rounding_size=%f' % (0.06 * ax._ft_per_in),
                            fc='white', ec=C['rule'], lw=0.6, alpha=0.92, zorder=55))
scale_bar(ax, 0.045, 0.047, miles=(0, 0.5, 1, 2))
ax.text(x0 + 0.12 * ax._ft_per_in, y0 + 0.86 * ax._ft_per_in, f'Scale 1:{round(scale_denominator(ax), -3):,.0f} at 17 × 11 in',
        fontsize=6.5, va='top', zorder=61)

# ---------- right column ----------
RX, RW = 12.05, 4.45
fig.text(RX / PAGE_W, 10.42 / PAGE_H, (SERIES + ' · Map 2 · Setting').upper(), fontsize=7, color=C['accent'], fontweight='bold', va='top')
fig.text(RX / PAGE_W, 10.17 / PAGE_H, 'Locating Bellmore', fontsize=26, fontweight='bold', va='top')
fig.text(RX / PAGE_W, 9.62 / PAGE_H, 'Bellmore and North Bellmore, ZIP 11710\nTown of Hempstead, Nassau County, New York',
         fontsize=10.5, va='top', linespacing=1.35)
fig.text(RX / PAGE_W, 9.05 / PAGE_H,
         'Two hamlets on Long Island\'s South Shore, 24.5 miles east of Midtown\n'
         'Manhattan, on the LIRR Babylon Branch and Sunrise Highway.\n'
         '35,155 residents (2020 Census) on 4.9 square miles of land.', fontsize=8.3, va='top', color=C['mute'], linespacing=1.4)
rule(fig, RX, 8.32, RW)

# inset A: New York State
NYS = states[states.STUSPS == 'NY']
nb = NYS.total_bounds
axA = frame(fig, RX, 5.85, RW, 2.15, (nb[0] - 15000, nb[1] - 60000, nb[2] + 15000, nb[3] + 15000), bg='#f7f6f2', lw=0.8)
eA = box(*axA.get_xlim(), *axA.get_ylim()) if False else box(axA.get_xlim()[0], axA.get_ylim()[0], axA.get_xlim()[1], axA.get_ylim()[1])
ne = states[states.intersects(eA) & (states.STUSPS != 'NY')]
ne.plot(ax=axA, color='#e6e2d9', edgecolor='white', lw=0.6, zorder=1)
counties[counties.STATEFP == '36'].plot(ax=axA, color=C['land'], edgecolor='#d6d0c4', lw=0.3, zorder=2)
NYS.boundary.plot(ax=axA, color=C['ink'], lw=0.7, zorder=3)
counties[(counties.STATEFP == '36') & (counties.COUNTYFP == '059')].plot(ax=axA, color=C['accentfill'], edgecolor=C['accent'], lw=0.9, zorder=4)
for s, lon, lat in (('PA', -77.6, 41.55), ('NJ', -74.55, 40.25), ('CT', -72.75, 41.62), ('MA', -72.25, 42.38), ('VT', -72.75, 43.9), ('CANADA', -76.3, 44.9), ('NEW YORK', -75.4, 42.75)):
    x, y = ll2sp(lon, lat)
    if eA.contains(Point(x, y)):
        axA.text(x, y, s, ha='center', va='center', fontsize=6.5 if s != 'NEW YORK' else 8, color=C['mute'] if s != 'NEW YORK' else C['ink'],
                 fontweight='bold' if s == 'NEW YORK' else 'normal', zorder=5)
inset_scale(axA, 0.05, 0.07, miles=(0, 50, 100))

# inset B: New York City and Long Island
LIB = (*ll2sp(-74.28, 40.47), *ll2sp(-71.82, 41.17))
axB = frame(fig, RX, 3.35, RW, 2.15, LIB, bg=C['water'], lw=0.8)
eB = box(axB.get_xlim()[0], axB.get_ylim()[0], axB.get_xlim()[1], axB.get_ylim()[1])
cb = counties[counties.intersects(eB)]
cb.plot(ax=axB, color='#e6e2d9', edgecolor='white', lw=0.4, zorder=1)
li = cb[(cb.STATEFP == '36') & cb.COUNTYFP.isin(['059', '103', '081', '047'])]
li.plot(ax=axB, color=C['land'], edgecolor='#d6d0c4', lw=0.4, zorder=2)
cb[(cb.STATEFP == '36') & (cb.COUNTYFP == '059')].plot(ax=axB, color=C['accentfill'], edgecolor=C['accent'], lw=0.8, zorder=3)
lirr.intersection(eB).plot(ax=axB, color=C['rail'], lw=0.6, zorder=4)
zcta.plot(ax=axB, color='#7a2a08', lw=0, zorder=5)
mt = Point(ll2sp(-73.9855, 40.7580)); bc = Z.centroid
axB.plot([mt.x, bc.x], [mt.y, bc.y], color=C['accent'], lw=0.9, ls=(0, (3, 2)), zorder=6)
axB.plot(mt.x, mt.y, marker='*', color=C['ink'], markersize=7, zorder=7)
axB.text(mt.x - 6000, mt.y + 4000, 'Midtown\nManhattan', fontsize=5.8, ha='right', va='bottom', linespacing=1.0, path_effects=HALO, zorder=8)
d_mi = mt.distance(bc) / FT_PER_MI
mx, my = (mt.x + bc.x) / 2, (mt.y + bc.y) / 2
axB.text(mx, my + 5500, f'{d_mi:.1f} mi', fontsize=6.3, color=C['accent'], fontweight='bold', ha='center', va='top', path_effects=HALO, zorder=8)
for nm, lon, lat in (('NASSAU', -73.6, 40.83), ('SUFFOLK', -72.75, 40.87), ('QUEENS', -73.80, 40.645), ('BROOKLYN', -73.97, 40.615), ('NEW JERSEY', -74.18, 40.98), ('CONNECTICUT', -72.8, 41.12)):
    x, y = ll2sp(lon, lat)
    axB.text(x, y, nm, fontsize=5.6, color=C['mute'] if nm not in ('NASSAU',) else C['accent'], fontweight='bold' if nm == 'NASSAU' else 'normal',
             ha='center', va='center', path_effects=HALO, zorder=8)
for nm, lon, lat in (('Long Island Sound', -73.05, 41.02), ('Atlantic Ocean', -72.85, 40.6)):
    x, y = ll2sp(lon, lat)
    axB.text(x, y, nm, fontsize=5.8, fontstyle='italic', color=C['waterlabel'], ha='center', va='center', zorder=8)
extent_box(axB, (xmin, ymin, xmax, ymax), lw=1.0)
inset_scale(axB, 0.62, 0.07, miles=(0, 10, 20))
# NYS inset: box around inset B extent
extent_box(axA, (axB.get_xlim()[0], axB.get_ylim()[0], axB.get_xlim()[1], axB.get_ylim()[1]), lw=0.9)
fig.text(RX / PAGE_W, 8.15 / PAGE_H, 'New York State', fontsize=7.5, fontweight='bold', va='top')
fig.text(RX / PAGE_W, 5.67 / PAGE_H, 'New York City and Long Island', fontsize=7.5, fontweight='bold', va='top')
fig.text((RX + RW) / PAGE_W, 8.15 / PAGE_H, 'Red box: area of the inset below', fontsize=6.3, color=C['mute'], va='top', ha='right')
fig.text((RX + RW) / PAGE_W, 5.67 / PAGE_H, 'Red box: area of the main map', fontsize=6.3, color=C['mute'], va='top', ha='right')

# legend
rule(fig, RX, 3.12, RW)
fig.text(RX / PAGE_W, 3.0 / PAGE_H, 'Legend', fontsize=9, fontweight='bold', va='top')
H = [
    (Patch(fc=C['accentfill'], ec=C['accent'], lw=1.6), 'ZIP 11710 (Census 2020 ZCTA)'),
    (Line2D([], [], color=C['faint'], lw=0.9, ls=(0, (3, 2))), 'Hamlet or village boundary'),
    (Line2D([], [], color='#6f6a62', lw=1.2, ls=(0, (6, 2, 1, 2))), 'Town boundary'),
    (Line2D([], [], color=C['road1'], lw=2.6), 'Parkway or expressway'),
    (Line2D([], [], color=C['road2'], lw=1.3), 'Major road or state route'),
    ((Line2D([], [], color=C['rail'], lw=2.4), Line2D([], [], color='white', lw=1.0, ls=(0, (3, 3)))), 'LIRR line'),
    (Line2D([], [], marker='o', color='none', markerfacecolor='white', markeredgecolor=C['ink'], markeredgewidth=1.5, markersize=6.5), 'LIRR station'),
    (Patch(fc=C['water'], ec=C['waterline'], lw=0.5), 'Water'),
    (Patch(fc=C['accentfill'], ec=C['accent'], lw=0.8), 'Nassau County (insets)'),
]
lax = fig.add_axes([RX / PAGE_W, 1.75 / PAGE_H, RW / PAGE_W, 1.1 / PAGE_H]); lax.axis('off')
lg = lax.legend([h for h, _ in H], [t for _, t in H], loc='upper left', ncol=2, frameon=False, fontsize=7,
                handlelength=2.4, handleheight=1.0, columnspacing=1.2, labelspacing=0.75, borderaxespad=0,
                handler_map={tuple: HandlerTuple(ndivide=None, pad=0)})
# rail dashes in legend
lax.add_artist(lg)

# notes
rule(fig, RX, 1.68, RW)
fig.text(RX / PAGE_W, 1.58 / PAGE_H,
         CRS_NOTE + '\nAll frames share this system; insets are at smaller scales.\n'
         f'Grid convergence at the north arrow {abs(conv):.1f}°; arrow points to true north.',
         fontsize=6.1, va='top', color=C['mute'], linespacing=1.35)
fig.text(RX / PAGE_W, 1.12 / PAGE_H,
         'Sources: US Census Bureau 2024 TIGER/Line and cartographic boundary\n'
         'files; USGS National Hydrography Dataset (canals, creeks); Census 2020\n'
         'ZCTA 11710 and population; MTA LIRR GTFS (GO203_26).',
         fontsize=6.1, va='top', color=C['mute'], linespacing=1.35)
fig.text(RX / PAGE_W, 0.45 / PAGE_H, CREDIT, fontsize=7.5, fontweight='bold', va='bottom')

for a_ in (ax, axA, axB): a_.set_xlabel(''); a_.set_ylabel('')
out = 'outputs/maps/Map02_Locating_Bellmore'
import os; os.makedirs('outputs/maps', exist_ok=True)
fig.savefig(out + '.pdf')
fig.savefig(out + '.png', dpi=300)
print('scale 1:', round(scale_denominator(ax)), 'convergence', round(conv, 2), 'distance', round(d_mi, 1))
print('stations', sv['name'].tolist()); print('water labels', sorted(done))
print('places labelled', [p.NAME for _, p in pl.iterrows() if p.geometry.area / 27878400 >= 0.45])

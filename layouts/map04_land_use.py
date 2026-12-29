"""Map 4: Land Use. Parcel land use (NYS property class), surface parking, dead ends and LIRR crossings.
Zoning districts are not in the repository; property classes show how land is used today.
Run from the repository root: python3 layouts/map04_land_use.py
Writes outputs/maps/Map04_Land_Use.pdf and .png (300 dpi)."""
from story import *

par = layer('parcels.geojson').copy()
design = json.load(open(P + 'design.geojson')); D = design['summary']
dsg = layer('design.geojson'); parking = layer('parking.geojson')

# ---------- land-use classes from NYS property class codes (transformation L6) ----------
USES = [  # key, label, colour
    ('sf', 'Single-family homes (210)', '#f6dcc0'),
    ('mf', 'Two- and three-family, other residential (215–280)', '#eaa77a'),
    ('apt', 'Apartments (411, 413)', '#b9531f'),
    ('com', 'Shops, offices, services (other 4xx)', '#7a5c8c'),
    ('cs', 'Schools, churches, community (6xx)', '#6e8fb3'),
    ('pub', 'Utilities, rail, industry (7xx, 8xx)', '#8c8a84'),
    ('rec', 'Recreation and parks (5xx, 9xx)', PARK),
    ('vac', 'Vacant land (3xx)', '#d8d3c6'),
]
def use(c):
    c = str(c)
    if c == '210': return 'sf'
    if c in ('215', '220', '230', '280') or c[:1] == '2': return 'mf'
    if c in ('411', '413'): return 'apt'
    if c[:1] == '4': return 'com'
    if c[:1] == '6': return 'cs'
    if c[:1] in ('7', '8'): return 'pub'
    if c[:1] in ('5', '9'): return 'rec'
    if c[:1] == '3': return 'vac'
    return 'vac'
par['use'] = par.c.map(use)
par['ac2'] = par.area / 43560
COL = {k: col for k, _, col in USES}
area = par.groupby('use').ac2.sum(); TOT = area.sum()

fig, ax, ctx = base_page()
par.plot(ax=ax, color=par.use.map(COL), lw=0, zorder=3)
par.boundary.plot(ax=ax, color='white', lw=0.12, zorder=3.2)
draw_parks(ax, ctx, z=3.4)
pk = parking.copy(); pk.plot(ax=ax, facecolor='#4a4d52', edgecolor='none', alpha=0.85, zorder=4)
de = dsg[dsg.kind == 'deadend']; xs = dsg[dsg.kind != 'deadend']
de.plot(ax=ax, color=C['ink'], markersize=4, zorder=7)
draw_water_edges(ax, ctx)
overlay(ax, ctx, mute_roads=True)
xs.plot(ax=ax, marker='D', color=C['accent'], edgecolor='white', markersize=42, lw=1.0, zorder=16)

# ---------- right column ----------
sf = 100 * area['sf'] / TOT
header(fig, 4, 'Land Use',
       'How land in ZIP 11710 is used today, and how the street pattern shapes trips',
       f'Single-family homes cover {sf:.0f}% of parcel land. Shops and offices line Merrick Rd, Newbridge Rd, Jerusalem Ave and Bellmore Ave in\n'
       f'thin strips, apart from the homes they serve. The street grid itself is well connected, but only {D["rail_crossings"]} streets or paths cross the LIRR and\n'
       f'Sunrise Hwy in {D["rail_mi"]} miles; near the station surface parking covers more ground than shop and office buildings.')
tiles(fig, [('Single-family homes', f'{sf:.0f}%', 'of parcel\nland', f'{area["sf"]:,.0f} of {TOT:,.0f} acres', True),
            ('Crossing the rail line', f'{D["rail_crossings"]}', 'crossings in\n' + f'{D["rail_mi"]} miles', f'one every {D["rail_spacing_ft"]:,} ft on average', False),
            ('Near the station (½ mile)', f'{D["station_parking_ac"]:.0f} ac', 'surface\nparking', f'vs {D["station_comm_bldg_ac"]:.1f} ac of commercial buildings', False)])

LY = 7.42
section(fig, LY, 'Map legend', 'Land use by parcel, from New York State property class codes (Nassau County, 2026)')
rows = [(col, lab, f'{100 * area.get(k, 0) / TOT:.1f}% of land', None, None) for k, lab, col in USES]
y = swatches(fig, RX, LY - 0.56, rows, count_x=3.15)
ref_legend(fig, RX + 4.55, LY - 0.24, ['zip', 'parkway', 'road', 'lirr', 'station', 'water'],
           extra=[(Patch(fc='#4a4d52', ec='none', alpha=0.85), 'Surface parking lot (OpenStreetMap)'),
                  (Line2D([], [], marker='D', color='none', markerfacecolor=C['accent'], markeredgecolor='white', markersize=6), 'Street or path crossing the LIRR'),
                  (Line2D([], [], marker='o', color='none', markerfacecolor=C['ink'], markersize=2.5), 'Dead end')])

# land area chart
CY0 = 5.20
section(fig, CY0, 'Where the land goes', 'Acres of parcel land by use inside 11710 (streets, rail and water excluded)')
cax = fig.add_axes([(RX + 2.75) / PAGE_W, 2.05 / PAGE_H, (RW - 3.45) / PAGE_W, (CY0 - 2.65) / PAGE_H])
keys = [k for k, _, _ in USES][::-1]
vals = [area.get(k, 0) for k in keys]
cax.barh(range(len(keys)), vals, color=[COL[k] for k in keys], height=0.7, zorder=3)
for i, v in enumerate(vals):
    cax.text(v + 15, i, f'{v:,.0f} ac', va='center', fontsize=6.6, fontweight='bold' if keys[i] == 'sf' else 'normal')
cax.set_yticks(range(len(keys))); cax.set_yticklabels([dict((k, l) for k, l, _ in USES)[k] for k in keys], fontsize=7)
cax.set_xlim(0, 1950); cax.xaxis.grid(True, color='#e6e3dc', lw=0.6, zorder=0)
cax.set_xticks(range(0, 1801, 300)); cax.set_xticklabels([f'{t:,}' for t in range(0, 1801, 300)], fontsize=6.4, color=C['mute'])
for sp in ('top', 'right'): cax.spines[sp].set_visible(False)
cax.spines['left'].set_color(C['ink']); cax.spines['bottom'].set_color(C['rule']); cax.tick_params(length=0)
fig.text(RX / PAGE_W, 1.72 / PAGE_H,
         f'Street pattern: {D["intersections"]} intersections ({D["int_per_sqmi"]} per square mile) and {D["dead_ends"]} dead ends in {D["area_sqmi"]} square miles. '
         'Zoning districts are not mapped in this draft;\nproperty classes record how each parcel is used, not what zoning allows.',
         fontsize=6.8, va='top', color=C['mute'], fontstyle='italic', linespacing=1.35)

notes(fig, 'Data: Nassau County GIS, Parcels_2026_Clean (New York State property class codes), parcels kept when their interior point is inside ZCTA 11710.\n'
           'Surface parking, buildings and streets: OpenStreetMap contributors (ODbL), December 2026. Crossings: walkable OpenStreetMap ways meeting the LIRR\n'
           'line (MTA GTFS), grouped within 131 ft. Intersections: street nodes with 3 or more segments, clustered within 49 ft. Station area: ½ mile around\n'
           'Bellmore station. Roads, water: Census 2024 TIGER/Line.')
finish(fig, ax, ctx, 'Map04_Land_Use')
print({k: round(v, 1) for k, v in area.items()}, round(TOT, 1))

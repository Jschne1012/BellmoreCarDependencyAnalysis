"""Map 8: Walking to Transit. Street-network walksheds (1/4 mile to a bus stop, 1/2 mile to an LIRR station)
compared with straight-line circles, and the residents inside each.
Run from the repository root: python3 layouts/map08_walking_to_transit.py
Writes outputs/maps/Map08_Walking_to_Transit.pdf and .png (300 dpi)."""
from story import *

cat = layer('catchment.geojson'); S = json.load(open(P + 'catchment.geojson'))['stats']
stops = layer('transit_stops.geojson')
par = layer('parcels.geojson')

BUSF, RAILF, BOTHF = '#f3c9a8', '#a9c2d3', '#c9a89a'
fig, ax, ctx = base_page()
Z = ctx['Z']
# homes inside / outside a walkshed (transformation L9: parcel interior points tested against the walkshed union)
anyc = unary_union(cat[cat.kind.isin(['bus', 'rail'])].geometry)
res = par[par.pp.notna() & (par.pp > 0)].copy()
res['in'] = res.geometry.representative_point().within(anyc)
res[~res['in']].plot(ax=ax, color='#e2ddd3', lw=0, zorder=3)
bus = cat[cat.kind == 'bus'].geometry.iloc[0]; rail = cat[cat.kind == 'rail'].geometry.iloc[0]
gpd.GeoSeries([bus.difference(rail)], crs=CRS).plot(ax=ax, color=BUSF, lw=0, zorder=3.5)
gpd.GeoSeries([rail.difference(bus)], crs=CRS).plot(ax=ax, color=RAILF, lw=0, zorder=3.5)
gpd.GeoSeries([rail.intersection(bus)], crs=CRS).plot(ax=ax, color=BOTHF, lw=0, zorder=3.5)
cat[cat.kind == 'bus-street'].plot(ax=ax, color='#c2541f', lw=0.7, zorder=4)
cat[cat.kind == 'rail-street'].plot(ax=ax, color='#2f5f7e', lw=0.7, zorder=4)
draw_parks(ax, ctx)
# straight-line circles for comparison
circ = unary_union([g.buffer(2640 if r else 1320, 64) for g, r in zip(stops.geometry, stops.rail)]).intersection(Z)
gpd.GeoSeries([circ], crs=CRS).boundary.plot(ax=ax, color=C['ink'], lw=0.8, ls=(0, (3, 2)), zorder=7)
draw_water_edges(ax, ctx)
overlay(ax, ctx, mute_roads=True, station_labels=True)
B = stops[stops.agency != 'LIRR']
B[~B.outside.fillna(False).astype(bool)].plot(ax=ax, color='white', edgecolor='#c2541f', markersize=18, lw=1.0, zorder=21)
B[B.outside.fillna(False).astype(bool)].plot(ax=ax, color='white', edgecolor='#9aa0a6', markersize=14, lw=0.8, zorder=21)

# ---------- right column ----------
T = S['total']; st = S['straight']
header(fig, 8, 'Walking to Transit',
       'Who lives within a short walk of a bus stop or the LIRR station, measured along real streets',
       f'Planners count people within ¼ mile of a bus stop or ½ mile of a rail station as served by transit. Measured along streets, as\n'
       f'people actually walk, {S["any"]:,} of {T:,} residents ({S["any_pct"]}%) live that close. Straight-line circles would claim {st["any"]:,} ({100 * st["any"] / T:.1f}%):\n'
       f'the rail line, the parkways and breaks in the street grid make many walks longer than the map distance. Most of 11710 is outside both.')
tiles(fig, [('Within a walk of transit', f'{S["any_pct"]}%', 'of residents', f'{S["any"]:,} of {T:,}, measured along streets', True),
            ('Straight-line circles', f'{100 * st["any"] / T:.1f}%', 'would\nclaim', f'{st["any"] - S["any"]:,} more residents than really walk it', False),
            ('Near Bellmore station', f'{S["rail_pct"]}%', 'within\n½ mile', f'{S["rail"]:,} residents walk to the LIRR', False)])

LY = 7.42
section(fig, LY, 'Map legend', 'Walksheds along streets (land within 164 ft of a street reached on foot)')
rows = [(BUSF, '¼ mile walk to a bus stop', f'{S["bus"] - S["both"]:,} residents', None, None),
        (RAILF, '½ mile walk to Bellmore station', f'{S["rail"] - S["both"]:,} residents', None, None),
        (BOTHF, 'Both', f'{S["both"]:,} residents', None, None),
        ('#e2ddd3', 'Homes outside both', f'{S["none"]:,} residents', None, None)]
y = swatches(fig, RX, LY - 0.56, rows, count_x=2.35)
ref_legend(fig, RX + 4.55, LY - 0.24, ['zip', 'lirr', 'station', 'park'], title='Lines and stops',
           extra=[(Line2D([], [], color='#c2541f', lw=1.0), 'Street reached within ¼ mile of a bus stop'),
                  (Line2D([], [], color='#2f5f7e', lw=1.0), 'Street reached within ½ mile of the station'),
                  (Line2D([], [], color=C['ink'], lw=0.9, ls=(0, (3, 2))), 'Edge of straight-line circles'),
                  (Line2D([], [], marker='o', color='none', markerfacecolor='white', markeredgecolor='#c2541f', markersize=5), 'Bus stop')])

# chart: along streets vs straight line
CY0 = 5.20
section(fig, CY0, 'Along streets vs as the crow flies', 'Residents of 11710 within walking distance of transit, by how distance is measured')
cax = fig.add_axes([(RX + 1.75) / PAGE_W, 2.15 / PAGE_H, (RW - 2.45) / PAGE_W, (CY0 - 2.85) / PAGE_H])
cats = [('Bus stop (¼ mile)', 'bus'), ('LIRR station (½ mile)', 'rail'), ('Either', 'any'), ('Neither', 'none')]
y0 = np.arange(len(cats))
for j, (src, lab, col) in enumerate(((S, 'Along streets (this study)', C['accent']), (st, 'Straight-line circles', '#b9b5ad'))):
    vals = [src[k] for _, k in cats]
    cax.barh(y0 + (j - 0.5) * 0.36, vals, height=0.33, color=col, zorder=3, label=lab)
    for yi, v in zip(y0 + (j - 0.5) * 0.36, vals):
        cax.text(v + 300, yi, f'{v:,}  ({100 * v / T:.0f}%)', va='center', fontsize=6.4, fontweight='bold' if j == 0 else 'normal')
cax.set_yticks(y0); cax.set_yticklabels([c for c, _ in cats], fontsize=7.2); cax.invert_yaxis()
cax.set_xlim(0, 32000); cax.set_xticks(range(0, 30001, 10000)); cax.set_xticklabels(['0', '10,000', '20,000', '30,000'], fontsize=6.4, color=C['mute'])
cax.xaxis.grid(True, color='#e6e3dc', lw=0.6, zorder=0)
for sp in ('top', 'right'): cax.spines[sp].set_visible(False)
cax.spines['left'].set_color(C['ink']); cax.spines['bottom'].set_color(C['rule']); cax.tick_params(length=0)
cax.legend(frameon=False, fontsize=6.8, loc='upper right')
fig.text(RX / PAGE_W, 1.85 / PAGE_H, 'Every stop counts the same here, however rarely its bus comes (see Map 7).', fontsize=6.8,
         va='top', color=C['mute'], fontstyle='italic')

notes(fig, 'Data: walking network from OpenStreetMap contributors (ODbL), excluding parkways, expressways and private ways; stops from MTA LIRR\n'
           'and NICE Bus GTFS, including 14 stops just outside 11710. Walksheds: shortest street distance from each stop (1,320 ft bus, 2,640 ft rail),\n'
           'land within 164 ft of each reached street, smoothed; one hand edit near Merrick Rd and Argyle Pl. Residents: 2020 Census blocks placed on\n'
           'residential parcels by housing units (Nassau County GIS). Circles: same distances in a straight line, 64 segments per quarter circle.')
finish(fig, ax, ctx, 'Map08_Walking_to_Transit')

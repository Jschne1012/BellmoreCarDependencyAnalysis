"""Map 12: Where Need Is Greatest. Overlay of three access gaps at each home:
  transit: outside both walksheds (1/4 mile to a bus stop, 1/2 mile to the LIRR station, along streets);
  walking: fewer than 4 of the 8 daily destination types within a 15-minute walk;
  biking:  fewer than 4 of the 8 within 15 minutes by bike on low-stress streets.
Homes are shaded by how many gaps they have (0-3). Run from the repository root:
python3 layouts/map12_where_need_is_greatest.py  ->  outputs/maps/Map12_Where_Need_Is_Greatest.pdf and .png"""
from story import *

par = layer('parcels.geojson'); cat = layer('catchment.geojson')
S = json.load(open(P + 'fifteen_summary.json'))

# ---------- gap overlay (transformation L10) ----------
r = need_overlay()
COLS = ['#f4efe6', '#f5c6a0', '#e07f45', '#9c3a0c']
LAB = ['No gap', 'One gap', 'Two gaps', 'All three gaps']
popn = r.groupby('n').pp.sum().to_dict(); T = r.pp.sum()
gap = {k: r[r['g_' + k]].pp.sum() for k in ('transit', 'walk', 'bike')}

fig, ax, ctx = base_page()
r.plot(ax=ax, color=[COLS[int(v)] for v in r.n], lw=0, zorder=3)
par[~par.index.isin(r.index)].plot(ax=ax, color='#d9d5cc', lw=0, zorder=3)
draw_parks(ax, ctx)
draw_water_edges(ax, ctx)
overlay(ax, ctx, mute_roads=False)

# ---------- right column ----------
three = popn.get(3, 0); two = popn.get(2, 0)
header(fig, 12, 'Where Need Is Greatest',
       'Homes that miss on transit, walking and biking at once',
       f'This map stacks the earlier findings. Each home can miss on three counts: no bus stop or station within a short walk, fewer than four\n'
       f'daily needs within a 15-minute walk, and fewer than four within 15 minutes by bike on quiet streets. {two + three:,.0f} residents ({100 * (two + three) / T:.0f}%)\n'
       f'live in homes with two or more gaps, above all north of the Southern State Pkwy and south of Merrick Rd. For them, nearly every trip starts with a car.')
tiles(fig, [('Two or more gaps', f'{100 * (two + three) / T:.0f}%', 'of residents', f'{two + three:,.0f} people', True),
            ('All three gaps', f'{three:,.0f}', 'residents', f'{100 * three / T:.1f}% of 11710', False),
            ('No gap', f'{100 * popn.get(0, 0) / T:.0f}%', 'of residents', f'{popn.get(0, 0):,.0f} people', False)])

LY = 7.42
section(fig, LY, 'Map legend', 'Number of access gaps at each home')
rows = [(c, l, f'{popn.get(i, 0):,.0f} residents', None, None) for i, (c, l) in enumerate(zip(COLS, LAB))]
rows.append(('#d9d5cc', 'No residents', None, None, None))
swatches(fig, RX, LY - 0.56, rows, count_x=2.05)
ref_legend(fig, RX + 4.55, LY - 0.24, ['zip', 'parkway', 'road', 'lirr', 'station', 'park'])

CY0 = 5.20
section(fig, CY0, 'The three gaps', 'Residents of 11710 with each gap (a home can have more than one)')
items = [('Outside a ¼-mile walk to a bus stop and a ½-mile walk to the station (Map 8)', gap['transit']),
         ('Fewer than 4 of 8 daily needs within a 15-minute walk (Map 10)', gap['walk']),
         ('Fewer than 4 of 8 within 15 minutes by bike on quiet streets (Map 11)', gap['bike'])]
cax = fig.add_axes([(RX + 0.05) / PAGE_W, 2.6 / PAGE_H, (RW - 0.85) / PAGE_W, (CY0 - 3.05) / PAGE_H])
for i, (lab, v) in enumerate(items):
    cax.barh(i, v, color=C['accent'], height=0.42, zorder=3)
    cax.text(0, i - 0.36, lab, fontsize=7.2, va='bottom')
    cax.text(v + 300, i, f'{v:,.0f}  ({100 * v / T:.0f}%)', va='center', fontsize=6.8, fontweight='bold')
cax.set_ylim(2.6, -0.8); cax.set_xlim(0, T); cax.set_yticks([])
cax.set_xticks(range(0, 35001, 10000)); cax.set_xticklabels([f'{t:,}' for t in range(0, 35001, 10000)], fontsize=6.4, color=C['mute'])
cax.xaxis.grid(True, color='#e6e3dc', lw=0.6, zorder=0)
for sp in ('top', 'right', 'left'): cax.spines[sp].set_visible(False)
cax.spines['bottom'].set_color(C['rule']); cax.tick_params(length=0)
fig.text(RX / PAGE_W, 2.2 / PAGE_H,
         'The overlay counts gaps; it does not weight them. Thresholds: walksheds as on Map 8; "fewer than 4" is half of the eight destination types.\n'
         'Transit counts every stop equally, however rarely its bus comes, so the transit gap is if anything understated.',
         fontsize=6.8, va='top', color=C['mute'], fontstyle='italic', linespacing=1.35)

notes(fig, 'Data: results of Maps 8, 10 and 11, by home (Nassau County residential parcels, interior point). Walksheds: street-network distance from\n'
           'MTA LIRR and NICE Bus stops. 15-minute access: OpenStreetMap contributors (ODbL), walking at 3 mph and low-stress cycling at 9.3 mph.\n'
           f'Residents: 2020 Census blocks placed on residential parcels by housing units; {T:,.0f} residents on parcels (about 40 in blocks without a\n'
           'residential parcel are not shown).')
finish(fig, ax, ctx, 'Map12_Where_Need_Is_Greatest')
print({k: round(v) for k, v in popn.items()}, {k: round(v) for k, v in gap.items()}, round(T))

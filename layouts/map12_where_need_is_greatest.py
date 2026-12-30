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
COLS = GAPC   # cool for no gap, warm for need
LAB = ['No gap', 'One gap', 'Two gaps', 'All three gaps']
popn = r.groupby('n').pp.sum().to_dict(); T = r.pp.sum()
gap = {k: r[r['g_' + k]].pp.sum() for k in ('transit', 'walk', 'bike')}
# combinations of gaps (each resident counted once)
r['combo'] = [tuple(k for k, g in (('transit', a), ('walk', b), ('bike', c)) if g) for a, b, c in zip(r.g_transit, r.g_walk, r.g_bike)]
combo = r.groupby('combo').pp.sum().sort_values(ascending=False)

fig, ax, ctx = base_page()
r.plot(ax=ax, color=[COLS[int(v)] for v in r.n], lw=0, zorder=3)
par[~par.index.isin(r.index)].plot(ax=ax, color=NORES, lw=0, zorder=3)
draw_parks(ax, ctx)
draw_water_edges(ax, ctx)
overlay(ax, ctx, mute_roads=False)

# ---------- right column ----------
three = popn.get(3, 0); two = popn.get(2, 0)
header(fig, 12, 'Where Need Is Greatest',
       'Homes that miss on transit, walking and biking at once',
       f'This map stacks the earlier findings. Each home can miss on three counts: no bus stop or station within a short walk, fewer than four daily\n'
       f'needs within a 15-minute walk, and fewer than four within 15 minutes by bike on quiet streets. {two + three:,.0f} residents ({100 * (two + three) / T:.0f}%) have two or more\n'
       f'gaps, above all north of the Southern State Pkwy and on the waterfront streets of the far south. For them, few everyday trips are practical without a car.')
tiles(fig, [('Two or more gaps', f'{100 * (two + three) / T:.0f}%', 'of residents', f'{two + three:,.0f} people', True),
            ('All three gaps', f'{three:,.0f}', 'residents', f'{100 * three / T:.1f}% of 11710', False),
            ('No gap', f'{100 * popn.get(0, 0) / T:.0f}%', 'of residents', f'{popn.get(0, 0):,.0f} people', False)])

LY = 7.42
section(fig, LY, 'Map legend', 'Number of access gaps at each home')
rows = [(c, l, f'{popn.get(i, 0):,.0f} residents', None, None) for i, (c, l) in enumerate(zip(COLS, LAB))]
rows.append((NORES, 'No residents', None, None, None))
y = swatches(fig, RX, LY - 0.56, rows, count_x=2.05)
yr = ref_legend(fig, RX + 4.55, LY - 0.24, ['zip', 'parkway', 'road', 'lirr', 'station', 'park'])

CY0 = chart_top(y, yr)
section(fig, CY0, 'Which gaps come together', f'Residents of 11710 by their combination of gaps (each counted once; {T:,.0f} residents on home parcels)')
NAME = {'transit': 'transit', 'walk': 'walking', 'bike': 'quiet-street bike'}
def clab(c):
    if not c: return 'No gap'
    if len(c) == 3: return 'All three gaps'
    return ' + '.join(NAME[k] for k in c).capitalize() + (' only' if len(c) == 1 else '')
items = [(clab(c), v, len(c)) for c, v in combo.items() if v >= 1]
cax = fig.add_axes([(RX + 1.75) / PAGE_W, 2.65 / PAGE_H, (RW - 2.45) / PAGE_W, (CY0 - 3.25) / PAGE_H])
for i, (lab, v, n) in enumerate(items):
    cax.barh(i, v, color=COLS[n], height=0.62, zorder=3, edgecolor=C['rule'] if n == 0 else 'none', lw=0.5)
    cax.text(v + 250, i, f'{v:,.0f}  ({100 * v / T:.0f}%)', va='center', fontsize=6.6, fontweight='bold' if n >= 2 else 'normal')
cax.set_yticks(range(len(items))); cax.set_yticklabels([l for l, _, _ in items], fontsize=7.2); cax.invert_yaxis()
cax.set_xlim(0, 18000); cax.set_xticks(range(0, 15001, 5000)); cax.set_xticklabels([f'{t:,}' for t in range(0, 15001, 5000)], fontsize=6.4, color=C['mute'])
cax.xaxis.grid(True, color='#e6e3dc', lw=0.6, zorder=0)
for sp in ('top', 'right'): cax.spines[sp].set_visible(False)
cax.spines['left'].set_color(C['ink']); cax.spines['bottom'].set_color(C['rule']); cax.tick_params(length=0)
fig.text(RX / PAGE_W, 2.25 / PAGE_H,
         f'Each gap alone: transit {gap["transit"]:,.0f} ({100 * gap["transit"] / T:.0f}%), walking {gap["walk"]:,.0f} ({100 * gap["walk"] / T:.0f}%), quiet-street bike {gap["bike"]:,.0f} ({100 * gap["bike"] / T:.0f}%). No home has a walking gap without a transit gap.\n'
         'The overlay counts gaps; it does not weight them. Transit counts every stop equally, however rarely its bus comes, so that gap is if anything understated.',
         fontsize=6.6, va='top', color=C['mute'], fontstyle='italic', linespacing=1.4)

notes(fig, 'Data: results of Maps 8, 10 and 11, by home (Nassau County residential parcels, interior point). Walksheds: street-network distance from\n'
           'MTA LIRR and NICE Bus stops. 15-minute access: OpenStreetMap, NYS food store licences and CMS NPPES; walking at 3 mph, low-stress cycling\n'
           f'at 9.3 mph. Residents: 2020 Census blocks placed on residential parcels by housing units: {T:,.0f} on home parcels here; {35152 - T:,.0f} more in 4 small\n'
           'blocks with no home parcel (placed at the block centre on Maps 8–11) have no parcel to colour, so totals here are slightly lower.')
finish(fig, ax, ctx, 'Map12_Where_Need_Is_Greatest')
print({k: round(v) for k, v in popn.items()}, {k: round(v) for k, v in gap.items()}, round(T))

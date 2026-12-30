"""Map 10: The 15-Minute Walk. Each home shaded by how many of the 8 daily destination types it can reach on foot
within 15 minutes.
Run from the repository root: python3 layouts/map10_fifteen_minute_walk.py
Writes outputs/maps/Map10_The_15_Minute_Walk.pdf and .png (300 dpi)."""
from story import *

par = layer('parcels.geojson')
S = json.load(open(P + 'fifteen_summary.json'))
# five classes on the map (cool = more access): 0–2, 3–4, 5–6, 7, 8
CLS = [(0, 2, '0 – 2'), (3, 4, '3 – 4'), (5, 6, '5 – 6'), (7, 7, '7'), (8, 8, 'All 8')]
def k5(v): return next(i for i, (a, b, _) in enumerate(CLS) if a <= v <= b)
COL9 = [ACCESS5[k5(i)] for i in range(9)]

fig, ax, ctx = base_page()
res = par[par.pp.notna() & (par.pp > 0) & par.w15.notna()]
res.plot(ax=ax, color=[ACCESS5[k5(int(v))] for v in res.w15], lw=0, zorder=3)
par[~par.index.isin(res.index)].plot(ax=ax, color=NORES, lw=0, zorder=3)
draw_parks(ax, ctx)
draw_water_edges(ax, ctx)
overlay(ax, ctx, mute_roads=True)

# ---------- right column ----------
Wk = S['walk']; T = S['total']; dist = Wk['dist']
low = sum(dist[:3])
header(fig, 10, 'The 15-Minute Walk',
       'How many of the 8 daily destination types each home can reach on foot in 15 minutes',
       f'Only {Wk["all8_pct"]}% of residents live where all eight daily needs are a 15-minute walk away, mostly in the blocks around Bellmore\n'
       f'station and the Merrick Rd and Jerusalem Ave strips. The average resident can walk to {Wk["avg"]:.1f} of the 8. {low:,} people, largely\n'
       f'north of the Southern State Pkwy and on the waterfront streets of the far south, reach two or fewer, so most errands are too far to walk.')
tiles(fig, [('All 8 on foot', f'{Wk["all8_pct"]}%', 'of residents', f'{dist[8]:,} of {T:,} placed on homes', True),
            ('Average reached', f'{Wk["avg"]:.1f}', 'of 8 types', 'in a 15-minute walk', False),
            ('Two or fewer', f'{100 * low / T:.0f}%', 'of residents', f'{low:,} people', False)])

LY = 7.42
section(fig, LY, 'Map legend', 'Number of the 8 destination types within a 15-minute walk (3 mph along streets), by home')
rows = [(ACCESS5[i], f'{lab} destination types' if i < 4 else 'All 8 destination types', f'{sum(dist[a:b + 1]):,} residents', None, None)
        for i, (a, b, lab) in enumerate(CLS)][::-1] + [(NORES, 'No residents (shops, schools, utilities)', '', None, None)]
y = swatches(fig, RX, LY - 0.56, rows, count_x=2.55)
yr = ref_legend(fig, RX + 4.9, LY - 0.24, ['zip', 'parkway', 'road', 'lirr', 'station', 'park'], w=3.4)

CY0 = chart_top(y, yr)
section(fig, CY0, 'How many people reach how many needs', 'Residents of 11710 (35,152 placed on homes) by number of the 8 destination types within a 15-minute walk')
cax = fig.add_axes([(RX + 0.55) / PAGE_W, 2.05 / PAGE_H, (RW - 0.75) / PAGE_W, (CY0 - 2.7) / PAGE_H])
cax.bar(range(9), dist, color=COL9, edgecolor=[C['rule'] if k5(i) == 0 else 'none' for i in range(9)], lw=0.6, zorder=3, width=0.78)
for i, v in enumerate(dist):
    cax.text(i, v + 80, f'{v:,}\n{100 * v / T:.0f}%', ha='center', va='bottom', fontsize=6.4, linespacing=1.1)
cax.set_xticks(range(9)); cax.set_xticklabels([str(i) for i in range(9)], fontsize=7.2)
cax.set_xlabel('destination types within a 15-minute walk', fontsize=6.8, color=C['mute'])
cax.set_ylim(0, max(dist) * 1.22); cax.set_yticks([])
for sp in ('top', 'right', 'left'): cax.spines[sp].set_visible(False)
cax.spines['bottom'].set_color(C['ink']); cax.tick_params(length=0)

notes(fig, 'Data: OpenStreetMap contributors (ODbL), streets and places, 22 Dec 2026, plus NYS food store licences and CMS NPPES primary care (Map 9).\n'
           'Walking network excludes parkways, expressways and private ways. Time: shortest street route at 3 mph from each home (parcel interior point) to\n'
           'the nearest of each of the 8 types, including destinations outside 11710. Bars use the map\'s five colour classes. Residents: 2020 Census blocks\n'
           'placed on residential parcels by housing units (Nassau County GIS).')
finish(fig, ax, ctx, 'Map10_The_15_Minute_Walk')
print(dist, low)

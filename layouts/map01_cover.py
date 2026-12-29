"""Map 1: Cover. Title, central question, contents of the map story, and a hero map of 11710
(homes shaded by how many daily needs they reach on foot in 15 minutes, previewing Map 10).
Run from the repository root: python3 layouts/map01_cover.py
Writes outputs/maps/Map01_Cover.pdf and .png (300 dpi)."""
from story import *

par = layer('parcels.geojson')
summ = json.load(open(P + 'fifteen_summary.json'))
cat = json.load(open(P + 'catchment.geojson'))['stats']

fig, ax, ctx = base_page(scale=38000, shift=(-900, 0), geom=(0.6, 0.55, 9.3, 10.0))
RAMP9 = ['#fbeee2', '#f8dcc3', '#f5c6a0', '#efab7c', '#e78d58', '#d9703c', '#c2541f', '#9c3a0c', '#6e2a0f']
res = par[par.pp.notna() & (par.pp > 0) & par.w15.notna()].copy()
res.plot(ax=ax, color=[RAMP9[int(v)] for v in res.w15], lw=0, zorder=3)
oth = par[~par.index.isin(res.index)]
oth.plot(ax=ax, color='#d9d5cc', lw=0, zorder=3)
draw_parks(ax, ctx)
draw_water_edges(ax, ctx)
overlay(ax, ctx, mute_roads=True, station_labels=True)
conv = furniture(ax, ctx)

# ---------- right column ----------
X = 10.25; Wc = 6.2
fig.text(X / PAGE_W, 10.42 / PAGE_H, SERIES.upper() + ' · MAP STORY, DRAFT 1', fontsize=7.5, color=C['accent'], fontweight='bold', va='top')
fig.text(X / PAGE_W, 10.12 / PAGE_H, 'Can You Get Around\nBellmore Without a Car?', fontsize=30, fontweight='bold', va='top', linespacing=1.05)
fig.text(X / PAGE_W, 8.92 / PAGE_H, 'Bellmore and North Bellmore, New York (ZIP 11710)', fontsize=11, va='top')
fig.text(X / PAGE_W, 8.55 / PAGE_H,
         f'About {summ["total"]:,} people live in ZIP 11710, a Long Island suburb with its own LIRR station and\n'
         f'five NICE bus routes. This map story follows the trips residents make every day: to work, to\n'
         f'the store, to school and the park. It asks which of those trips can be made on foot,\n'
         f'by bike or by transit, and which places could change so more of them can.',
         fontsize=8.6, va='top', color=C['mute'], linespacing=1.45)

parts = [
    ('1 · Setting', [(1, 'Cover'), (2, 'Locating Bellmore'), (3, 'Who Lives Here')]),
    ('2 · Built for driving', [(4, 'Land Use'), (5, 'Cars per Household'), (6, 'Traffic and Safety')]),
    ('3 · Getting to work', [(7, 'Transit Service'), (8, 'Walking to Transit')]),
    ('4 · Daily needs', [(9, 'Daily Destinations'), (10, 'The 15-Minute Walk')]),
    ('5 · By bike', [(11, 'Walk or Bike')]),
    ('6 · What would help', [(12, 'Where Need Is Greatest'), (13, 'Where Change Fits'), (14, 'What Change Could Add'),
                             (15, 'Methods and Data')]),
]
y = 7.12
rule(fig, X, y + 0.12, Wc)
fig.text(X / PAGE_W, y / PAGE_H, 'Contents', fontsize=9, fontweight='bold', va='top'); y -= 0.32
for part, pages in parts:
    fig.text(X / PAGE_W, y / PAGE_H, part.upper(), fontsize=7, fontweight='bold', color=C['accent'], va='top'); y -= 0.2
    for n, t in pages:
        fig.text((X + 0.15) / PAGE_W, y / PAGE_H, f'{n:>2}', fontsize=7.6, color=C['mute'], va='top', ha='right')
        fig.text((X + 0.3) / PAGE_W, y / PAGE_H, t, fontsize=7.6, va='top'); y -= 0.185
    y -= 0.08

# hero map legend
ly = 2.05
rule(fig, X, ly + 0.12, Wc)
fig.text(X / PAGE_W, ly / PAGE_H, 'Cover map: daily needs within a 15-minute walk of home', fontsize=7.4, fontweight='bold', va='top')
fig.text(X / PAGE_W, (ly - 0.2) / PAGE_H, 'Number of the 8 everyday destination types reachable on foot (see Map 10)', fontsize=6.6, color=C['mute'], va='top')
for i, col in enumerate(RAMP9):
    fig.add_artist(Rectangle(((X + i * 0.42) / PAGE_W, (ly - 0.62) / PAGE_H), 0.42 / PAGE_W, 0.16 / PAGE_H, transform=fig.transFigure, fc=col, ec='white', lw=0.5))
    fig.text((X + i * 0.42 + 0.21) / PAGE_W, (ly - 0.66) / PAGE_H, str(i), fontsize=6.4, ha='center', va='top')
fig.add_artist(Rectangle(((X + 4.0) / PAGE_W, (ly - 0.62) / PAGE_H), 0.3 / PAGE_W, 0.16 / PAGE_H, transform=fig.transFigure, fc='#d9d5cc', ec='white'))
fig.text((X + 4.38) / PAGE_W, (ly - 0.54) / PAGE_H, 'No residents', fontsize=6.6, va='center')
fig.text(X / PAGE_W, 0.9 / PAGE_H, 'Projection: NAD83 / New York Long Island (ftUS), EPSG:2263. Data: Census 2020, ACS 2020–2024,\n'
         'Nassau County GIS, OpenStreetMap contributors (ODbL), MTA and NICE Bus GTFS. Full sources on Map 15.',
         fontsize=5.9, color=C['mute'], va='top', linespacing=1.38)
fig.text(X / PAGE_W, 0.45 / PAGE_H, CREDIT, fontsize=7.5, fontweight='bold', va='bottom')
ax.set_xlabel(''); ax.set_ylabel('')
fig.savefig('outputs/maps/Map01_Cover.pdf'); fig.savefig('outputs/maps/Map01_Cover.png', dpi=300)
print('cover written')

"""Map 1: Cover. Title, central question, contents of the map story, and a hero map of 11710
(homes shaded by how many access gaps they have, previewing Map 12).
Run from the repository root: python3 layouts/map01_cover.py
Writes outputs/maps/Map01_Cover.pdf and .png (300 dpi)."""
from story import *

par = layer('parcels.geojson')
summ = json.load(open(P + 'fifteen_summary.json'))
cat = json.load(open(P + 'catchment.geojson'))['stats']

fig, ax, ctx = base_page(scale=38000, shift=(-900, 0), geom=(0.6, 0.55, 9.3, 10.0))
GAPC = ['#d6e6ec', '#f5c6a0', '#e07f45', '#9c3a0c']
need = need_overlay()
need.plot(ax=ax, color=[GAPC[int(v)] for v in need.n], lw=0, zorder=3)
par[~par.index.isin(need.index)].plot(ax=ax, color=NORES, lw=0, zorder=3)
draw_parks(ax, ctx)
draw_water_edges(ax, ctx)
overlay(ax, ctx, mute_roads=True, station_labels=True)
conv = furniture(ax, ctx)

# ---------- right column ----------
X = 10.25; Wc = 6.2
fig.text(X / PAGE_W, 10.42 / PAGE_H, SERIES.upper() + ' · MAP STORY', fontsize=7.5, color=C['accent'], fontweight='bold', va='top')
fig.text(X / PAGE_W, 10.12 / PAGE_H, 'Can You Get Around\nBellmore Without a Car?', fontsize=30, fontweight='bold', va='top', linespacing=1.05)
fig.text(X / PAGE_W, 8.92 / PAGE_H, 'Bellmore and North Bellmore, New York (ZIP 11710)', fontsize=11, va='top')
fig.text(X / PAGE_W, 8.55 / PAGE_H,
         f'ZIP 11710 is a Long Island suburb of {CENSUS_POP:,} people (2020 Census) with its own LIRR station and five\n'
         f'NICE bus routes. This map story follows the trips residents make every day: to work, to\n'
         f'the store, to school and the park. It asks which of those trips can be made on foot,\n'
         f'by bike or by transit, and which places could change so more of them can.',
         fontsize=8.6, va='top', color=C['mute'], linespacing=1.45)

parts = [
    ('1 · Setting', [(1, 'Cover'), (2, 'Locating Bellmore'), (3, 'Who Lives Here')]),
    ('2 · Built for driving', [(4, 'Land Use'), (5, 'Cars per Household'), (6, 'Traffic and Safety')]),
    ('3 · Getting to work', [(7, 'Transit Service'), (8, 'Walking to Transit')]),
    ('4 · Daily needs', [(9, 'Daily Destinations'), (10, 'The 15-Minute Walk')]),
    ('5 · By bike', [(11, 'By Bike on Quiet Streets')]),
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
fig.text(X / PAGE_W, ly / PAGE_H, 'Cover map: access gaps at each home', fontsize=7.4, fontweight='bold', va='top')
fig.text(X / PAGE_W, (ly - 0.2) / PAGE_H, 'Outside a short walk to transit, few daily needs on foot, few by bike on quiet streets (see Map 12)', fontsize=6.6, color=C['mute'], va='top')
for i, (col, lab) in enumerate(zip(GAPC + [NORES], ['No gap', 'One', 'Two', 'All three', 'No residents'])):
    fig.add_artist(Rectangle(((X + i * 1.2) / PAGE_W, (ly - 0.62) / PAGE_H), 0.3 / PAGE_W, 0.16 / PAGE_H, transform=fig.transFigure, fc=col, ec='#cfcac0', lw=0.4))
    fig.text((X + i * 1.2 + 0.38) / PAGE_W, (ly - 0.54) / PAGE_H, lab, fontsize=6.6, va='center')
fig.text(X / PAGE_W, 0.9 / PAGE_H, 'Projection: NAD83 / New York Long Island (ftUS), EPSG:2263. Data: Census 2020, ACS 2020–2024,\n'
         'Nassau County GIS, OpenStreetMap contributors (ODbL), MTA and NICE Bus GTFS. Full sources on Map 15.',
         fontsize=5.9, color=C['mute'], va='top', linespacing=1.38)
fig.text(X / PAGE_W, 0.45 / PAGE_H, CREDIT, fontsize=7.5, fontweight='bold', va='bottom')
ax.set_xlabel(''); ax.set_ylabel('')
fig.savefig('outputs/maps/Map01_Cover.pdf'); fig.savefig('outputs/maps/Map01_Cover.png', dpi=300)
print('cover written')

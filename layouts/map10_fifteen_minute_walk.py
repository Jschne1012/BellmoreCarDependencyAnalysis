"""Map 10: The 15-Minute Walk. Each home shaded by how many of the 8 daily destination types it can reach on foot
within 15 minutes.
Run from the repository root: python3 layouts/map10_fifteen_minute_walk.py
Writes outputs/maps/Map10_The_15_Minute_Walk.pdf and .png (300 dpi)."""
from story import *

par = layer('parcels.geojson')
S = json.load(open(P + 'fifteen_summary.json'))
RAMP9 = ['#fbeee2', '#f8dcc3', '#f5c6a0', '#efab7c', '#e78d58', '#d9703c', '#c2541f', '#9c3a0c', '#6e2a0f']

fig, ax, ctx = base_page()
res = par[par.pp.notna() & (par.pp > 0) & par.w15.notna()]
res.plot(ax=ax, color=[RAMP9[int(v)] for v in res.w15], lw=0, zorder=3)
par[~par.index.isin(res.index)].plot(ax=ax, color='#d9d5cc', lw=0, zorder=3)
draw_parks(ax, ctx)
draw_water_edges(ax, ctx)
overlay(ax, ctx, mute_roads=True)

# ---------- right column ----------
Wk = S['walk']; T = S['total']; dist = Wk['dist']
low = sum(dist[:3])
header(fig, 10, 'The 15-Minute Walk',
       'How many of the 8 daily destination types each home can reach on foot in 15 minutes',
       f'Only {Wk["all8_pct"]}% of residents live where all eight daily needs are a 15-minute walk away, mostly in the blocks around Bellmore\n'
       f'station and the Merrick Rd and Jerusalem Ave strips. The average resident can walk to {Wk["avg"]:.1f} of the 8. {low:,} people,\n'
       f'mostly south of Merrick Rd and north of the Southern State Pkwy, reach two or fewer, so nearly every errand starts with the car.')
tiles(fig, [('All 8 on foot', f'{Wk["all8_pct"]}%', 'of residents', f'{dist[8]:,} people', True),
            ('Average reached', f'{Wk["avg"]:.1f}', 'of 8 types', 'in a 15-minute walk', False),
            ('Two or fewer', f'{100 * low / T:.0f}%', 'of residents', f'{low:,} people', False)])

LY = 7.42
section(fig, LY, 'Map legend', 'Number of the 8 destination types within a 15-minute walk (3 mph along streets), by home')
for i, col in enumerate(RAMP9):
    fig.add_artist(Rectangle(((RX + i * 0.48) / PAGE_W, (LY - 0.72) / PAGE_H), 0.48 / PAGE_W, 0.2 / PAGE_H, transform=fig.transFigure, fc=col, ec='white', lw=0.5))
    fig.text((RX + i * 0.48 + 0.24) / PAGE_W, (LY - 0.78) / PAGE_H, str(i), fontsize=6.8, ha='center', va='top')
fig.text(RX / PAGE_W, (LY - 0.98) / PAGE_H, 'none', fontsize=6.4, color=C['mute'], va='top')
fig.text((RX + 9 * 0.48) / PAGE_W, (LY - 0.98) / PAGE_H, 'all 8', fontsize=6.4, color=C['mute'], va='top', ha='right')
fig.add_artist(Rectangle((RX / PAGE_W, (LY - 1.45) / PAGE_H), 0.48 / PAGE_W, 0.2 / PAGE_H, transform=fig.transFigure, fc='#d9d5cc', ec='white'))
fig.text((RX + 0.6) / PAGE_W, (LY - 1.35) / PAGE_H, 'No residents (shops, schools, utilities)', fontsize=7, va='center')
ref_legend(fig, RX + 4.9, LY - 0.24, ['zip', 'parkway', 'road', 'lirr', 'station', 'park'], w=3.4)

CY0 = 5.20
section(fig, CY0, 'How many people reach how many needs', 'Residents of 11710 by number of the 8 destination types within a 15-minute walk')
cax = fig.add_axes([(RX + 0.55) / PAGE_W, 2.05 / PAGE_H, (RW - 0.75) / PAGE_W, (CY0 - 2.7) / PAGE_H])
cax.bar(range(9), dist, color=RAMP9, edgecolor=[C['rule']] * 2 + ['none'] * 7, lw=0.6, zorder=3, width=0.78)
for i, v in enumerate(dist):
    cax.text(i, v + 80, f'{v:,}\n{100 * v / T:.0f}%', ha='center', va='bottom', fontsize=6.4, linespacing=1.1)
cax.set_xticks(range(9)); cax.set_xticklabels([str(i) for i in range(9)], fontsize=7.2)
cax.set_xlabel('destination types within a 15-minute walk', fontsize=6.8, color=C['mute'])
cax.set_ylim(0, max(dist) * 1.22); cax.set_yticks([])
for sp in ('top', 'right', 'left'): cax.spines[sp].set_visible(False)
cax.spines['bottom'].set_color(C['ink']); cax.tick_params(length=0)

notes(fig, 'Data: OpenStreetMap contributors (ODbL), streets and points of interest, December 2026. Walking network excludes parkways,\n'
           'expressways and private ways. Time: shortest street route at 3 mph from each home (parcel interior point) to the nearest destination of\n'
           'each of the 8 types (groceries, pharmacy, school, park or playground, library, healthcare, café or restaurant, post office or bank), including\n'
           'destinations outside 11710. Residents: 2020 Census blocks placed on residential parcels by housing units (Nassau County GIS).')
finish(fig, ax, ctx, 'Map10_The_15_Minute_Walk')
print(dist, low)

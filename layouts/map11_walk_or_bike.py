"""Map 11: Walk or Bike. Daily destination types reachable in 15 minutes by bike on low-stress streets, with the
"islands" whose low-stress streets reach none; compared with walking and with riding on any road.
Run from the repository root: python3 layouts/map11_walk_or_bike.py
Writes outputs/maps/Map11_Walk_or_Bike.pdf and .png (300 dpi)."""
from story import *

par = layer('parcels.geojson')
S = json.load(open(P + 'fifteen_summary.json')); T = S['total']
RAMP9 = ['#fbeee2', '#f8dcc3', '#f5c6a0', '#efab7c', '#e78d58', '#d9703c', '#c2541f', '#9c3a0c', '#6e2a0f']
ISL = '#2f5f7e'

fig, ax, ctx = base_page()
res = par[par.pp.notna() & (par.pp > 0) & par.l15.notna()]
isl = res[res.l15 == 0]; rest = res[res.l15 > 0]
rest.plot(ax=ax, color=[RAMP9[int(v)] for v in rest.l15], lw=0, zorder=3)
isl.plot(ax=ax, color=ISL, lw=0, zorder=3)
par[~par.index.isin(res.index)].plot(ax=ax, color='#d9d5cc', lw=0, zorder=3)
draw_parks(ax, ctx)
draw_water_edges(ax, ctx)
overlay(ax, ctx, mute_roads=False)

# ---------- right column ----------
Wk, Bk, Lo = S['walk'], S['bike'], S['low']
islands = Lo['dist'][0]
header(fig, 11, 'Walk or Bike',
       'Daily needs within 15 minutes by bike, on streets where it feels safe to ride',
       f'A bike puts almost everything within reach: riding on any road, {Bk["all8_pct"]}% of residents could reach all eight daily needs in 15\n'
       f'minutes. But that means riding on Sunrise Hwy, Merrick Rd and other busy roads with no bike lane. Kept to low-stress streets, the\n'
       f'share falls to {Lo["all8_pct"]}%, and {islands:,} residents live on "islands" whose quiet streets lead to none of the eight.')
tiles(fig, [('Low-stress bike, all 8', f'{Lo["all8_pct"]}%', 'of residents', 'quiet streets and bike lanes only', True),
            ('Any road, all 8', f'{Bk["all8_pct"]}%', 'of residents', 'if busy arterials are ridden', False),
            ('Low-stress islands', f'{islands:,}', 'residents', 'reach none of the 8 on quiet streets', False)])

LY = 7.42
section(fig, LY, 'Map legend', 'Number of the 8 destination types within 15 minutes by bike on low-stress streets (9.3 mph), by home')
for i, col in enumerate(RAMP9):
    c_ = ISL if i == 0 else col
    fig.add_artist(Rectangle(((RX + i * 0.48) / PAGE_W, (LY - 0.72) / PAGE_H), 0.48 / PAGE_W, 0.2 / PAGE_H, transform=fig.transFigure, fc=c_, ec='white', lw=0.5))
    fig.text((RX + i * 0.48 + 0.24) / PAGE_W, (LY - 0.78) / PAGE_H, str(i), fontsize=6.8, ha='center', va='top')
fig.text(RX / PAGE_W, (LY - 0.98) / PAGE_H, '0 = low-stress island', fontsize=6.4, color=ISL, va='top', fontweight='bold')
fig.text((RX + 9 * 0.48) / PAGE_W, (LY - 0.98) / PAGE_H, 'all 8', fontsize=6.4, color=C['mute'], va='top', ha='right')
fig.text(RX / PAGE_W, (LY - 1.22) / PAGE_H,
         'Low-stress: avoids riding along trunk, primary and secondary roads without a bike lane, and\n'
         'other main roads posted above 30 mph. Crossing those roads is allowed.', fontsize=6.6, color=C['mute'], va='top', linespacing=1.35)
ref_legend(fig, RX + 4.9, LY - 0.24, ['zip', 'parkway', 'road', 'lirr', 'station', 'park'], w=3.4)

CY0 = 5.20
section(fig, CY0, 'Walk, quiet-street bike or any-road bike', 'Share of 11710 residents who can reach each destination type within 15 minutes, by mode')
cats = sorted(S['cats'], key=lambda c: Wk['by_cat'][c])
cax = fig.add_axes([(RX + 1.55) / PAGE_W, 2.05 / PAGE_H, (RW - 2.25) / PAGE_W, (CY0 - 2.7) / PAGE_H])
y0 = np.arange(len(cats)); h = 0.26
for j, (m, lab, col) in enumerate(((Wk, 'Walk', '#b9b5ad'), (Lo, 'Bike, low-stress streets', C['accent']), (Bk, 'Bike, any road', '#6e2a0f'))):
    vals = [m['by_cat'][c] for c in cats]
    cax.barh(y0 + (j - 1) * h, vals, height=h * 0.9, color=col, zorder=3, label=lab)
cax.set_yticks(y0); cax.set_yticklabels([S['labels'][c] for c in cats], fontsize=7.2)
cax.set_xlim(0, 100); cax.set_xticks(range(0, 101, 25)); cax.set_xticklabels([f'{t}%' for t in range(0, 101, 25)], fontsize=6.4, color=C['mute'])
cax.xaxis.grid(True, color='#e6e3dc', lw=0.6, zorder=0)
for sp in ('top', 'right'): cax.spines[sp].set_visible(False)
cax.spines['left'].set_color(C['ink']); cax.spines['bottom'].set_color(C['rule']); cax.tick_params(length=0)
cax.legend(frameon=False, fontsize=6.6, loc='upper right', bbox_to_anchor=(1.0, -0.07), ncol=3)

notes(fig, 'Data: OpenStreetMap contributors (ODbL), streets, bike facilities and points of interest, December 2026. Bike time: shortest route at 9.3 mph\n'
           'from each home (parcel interior point) to the nearest destination of each type. Any road: every road a bike may legally use (no parkways,\n'
           'expressways or private ways). Low-stress: as described in the legend; bike facility = a cycleway lane, track or buffered lane tagged in OpenStreetMap; untagged\n'
           'speed limits on tertiary roads taken as 30 mph. Residents: 2020 Census blocks placed on residential parcels (Nassau County GIS).')
finish(fig, ax, ctx, 'Map11_Walk_or_Bike')

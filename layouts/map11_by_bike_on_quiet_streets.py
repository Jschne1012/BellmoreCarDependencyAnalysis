"""Map 11: By Bike on Quiet Streets. Daily destination types reachable in 15 minutes by bike on low-stress streets, with the
"islands" whose low-stress streets reach none; compared with walking and with riding on any road.
Run from the repository root: python3 layouts/map11_by_bike_on_quiet_streets.py
Writes outputs/maps/Map11_By_Bike_on_Quiet_Streets.pdf and .png (300 dpi)."""
from story import *

par = layer('parcels.geojson')
S = json.load(open(P + 'fifteen_summary.json')); T = S['total']
# four classes: cool = more access, warm orange = islands (need)
CLS = [(8, 8, 'All 8 destination types', ACCESS5[4]), (5, 7, '5 – 7 destination types', ACCESS5[2]),
       (1, 4, '1 – 4 destination types', ACCESS5[0]), (0, 0, 'None: a low-stress island', NEED_RED)]
def col4(v): return next(c for a, b, _, c in CLS if a <= v <= b)

fig, ax, ctx = base_page()
res = par[par.pp.notna() & (par.pp > 0) & par.l15.notna()]
isl = res[res.l15 == 0]; rest = res[res.l15 > 0]
rest.plot(ax=ax, color=[col4(int(v)) for v in rest.l15], lw=0, zorder=3)
isl.plot(ax=ax, color=NEED_RED, lw=0, zorder=3)
par[~par.index.isin(res.index)].plot(ax=ax, color=NORES, lw=0, zorder=3)
draw_parks(ax, ctx)
draw_water_edges(ax, ctx)
overlay(ax, ctx, mute_roads=False)

# ---------- right column ----------
Wk, Bk, Lo = S['walk'], S['bike'], S['low']
islands = Lo['dist'][0]
Ld = Lo['dist']
header(fig, 11, 'By Bike on Quiet Streets',
       'Daily needs within 15 minutes by bike, on streets where it feels safe to ride',
       f'A bike brings far more within reach than walking. Kept to quiet streets and bike lanes, {Lo["all8_pct"]}% of residents could reach all eight daily\n'
       f'needs in 15 minutes, against {Wk["all8_pct"]}% on foot. But {islands:,} residents live on "islands" whose quiet streets lead to none of the eight: getting\n'
       f'anywhere means riding on Newbridge Rd, Bellmore Ave or another busy road with no bike lane, where almost everything ({Bk["all8_pct"]}%) is in reach.')
tiles(fig, [('Quiet-street bike, all 8', f'{Lo["all8_pct"]}%', 'of residents', f'{Wk["all8_pct"]}% on foot', True),
            ('Average reached', f'{Lo["avg"]:.1f}', 'of 8 types', f'{Wk["avg"]:.1f} on foot', False),
            ('Low-stress islands', f'{islands:,}', 'residents', 'reach none of the 8 on quiet streets', False)])

LY = 7.42
section(fig, LY, 'Map legend', 'Destination types within 15 minutes by bike on low-stress streets (9.3 mph), by home')
rows = [(c, lab, f'{sum(Ld[a:b + 1]):,} residents', None, None) for a, b, lab, c in CLS] + [(NORES, 'No residents', '', None, None)]
y = swatches(fig, RX, LY - 0.56, rows, count_x=2.55)
fig.text(RX / PAGE_W, (y - 0.06) / PAGE_H,
         'Low-stress: avoids riding along trunk, primary and secondary roads without a bike lane, and\n'
         'other main roads posted above 30 mph. Crossing those roads is allowed.', fontsize=6.6, color=C['mute'], va='top', linespacing=1.35)
y -= 0.42
yr = ref_legend(fig, RX + 4.9, LY - 0.24, ['zip', 'parkway', 'road', 'lirr', 'station', 'park'], w=3.4)

CY0 = chart_top(y, yr)
section(fig, CY0, 'On foot vs by bike on quiet streets', 'Share of 11710 residents (of 35,152 placed on homes) who can reach each destination type within 15 minutes')
cats = sorted(S['cats'], key=lambda c: Lo['by_cat'][c] - Wk['by_cat'][c])
cax = fig.add_axes([(RX + 1.55) / PAGE_W, 2.15 / PAGE_H, (RW - 2.25) / PAGE_W, (CY0 - 2.85) / PAGE_H])
y0 = np.arange(len(cats))
for i, c in enumerate(cats):
    wv, lv = Wk['by_cat'][c], Lo['by_cat'][c]
    cax.plot([wv, lv], [i, i], color='#c9c3b8', lw=2.2, zorder=2, solid_capstyle='round')
    cax.scatter([wv], [i], s=46, color='#8a8f96', zorder=3, edgecolor='white', lw=0.8)
    cax.scatter([lv], [i], s=58, color=ACCESS5[3], zorder=4, edgecolor='white', lw=0.8)
    lo_, hi_ = (wv, lv) if wv <= lv else (lv, wv)
    cax.text(lo_ - 1.6, i, f'{(wv if wv <= lv else lv):.0f}%', ha='right', va='center', fontsize=6.4, color=C['mute'] if wv <= lv else C['ink'],
             fontweight='normal' if wv <= lv else 'bold')
    cax.text(hi_ + 1.6, i, f'{(lv if wv <= lv else wv):.0f}%', ha='left', va='center', fontsize=6.4,
             color=C['ink'] if wv <= lv else C['mute'], fontweight='bold' if wv <= lv else 'normal')
cax.set_yticks(y0); cax.set_yticklabels([S['labels'][c] for c in cats], fontsize=7.2)
cax.set_xlim(20, 105); cax.set_xticks(range(25, 101, 25)); cax.set_xticklabels([f'{t}%' for t in range(25, 101, 25)], fontsize=6.4, color=C['mute'])
cax.set_ylim(-0.6, len(cats) - 0.4)
cax.xaxis.grid(True, color='#e6e3dc', lw=0.6, zorder=0)
for sp in ('top', 'right'): cax.spines[sp].set_visible(False)
cax.spines['left'].set_color(C['ink']); cax.spines['bottom'].set_color(C['rule']); cax.tick_params(length=0)
cax.legend(handles=[Line2D([], [], marker='o', color='none', markerfacecolor='#8a8f96', markersize=6.5, label='Walk'),
                    Line2D([], [], marker='o', color='none', markerfacecolor=ACCESS5[3], markersize=7, label='Bike, quiet streets')],
           frameon=False, fontsize=6.6, loc='lower right', bbox_to_anchor=(1.0, 1.0), ncol=2)
fig.text(RX / PAGE_W, 1.78 / PAGE_H,
         f'Parks and healthcare score slightly lower by bike: some are reached on foot by paths or busy-road sidewalks a quiet-street ride avoids. '
         f'Riding on any road,\n{Bk["all8_pct"]}% of residents reach all eight in 15 minutes.',
         fontsize=6.8, va='top', color=C['mute'], fontstyle='italic', linespacing=1.4)

notes(fig, 'Data: OpenStreetMap contributors (ODbL), streets, bike facilities and places, 22 Dec 2026, plus NYS food store licences and CMS NPPES (Map 9).\n'
           'Bike time: shortest route at 9.3 mph from each home (parcel interior point) to the nearest destination of each type. Any road: every road a bike\n'
           'may legally use (no parkways, expressways or private ways). Bike facility = a cycleway lane, track or buffered lane tagged in OpenStreetMap;\n'
           'untagged speed limits on tertiary roads taken as 30 mph. Residents: 2020 Census blocks placed on residential parcels (Nassau County GIS).')
finish(fig, ax, ctx, 'Map11_By_Bike_on_Quiet_Streets')

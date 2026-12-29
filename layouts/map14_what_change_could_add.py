"""Map 14: What Change Could Add. Two scenarios for the candidate sites of Map 13 (pipeline step 60):
new homes over shops at 15, 30 and 45 per acre, and residents gaining a grocery or a clinic within a 15-minute walk
if up to three of each opened on the sites. Run from the repository root:
python3 layouts/map14_what_change_could_add.py  ->  outputs/maps/Map14_What_Change_Could_Add.pdf and .png"""
from story import *

R = json.load(open(P + 'change_scenario.json'))
sites = layer('change_sites.geojson')
par = layer('parcels.geojson')
cmp_ = json.load(open(P + 'acs_zcta_comparison.json'))
HH = cmp_['data'][cmp_['keys']['11710']]['B11001']['estimate']['B11001001']
gro, hea = R['access']['grocery'], R['access']['health']

fig, ax, ctx = base_page()
res = par[par.pp.notna() & (par.pp > 0)]
res.plot(ax=ax, color='#efebe3', lw=0, zorder=3)
draw_parks(ax, ctx)
TC = {'station': '#6a2c91', 'bus': '#b08cc9'}
sites.plot(ax=ax, color=sites.tier.map(TC), edgecolor='white', lw=0.3, zorder=7)
draw_water_edges(ax, ctx)
overlay(ax, ctx, mute_roads=True, station_labels=True)
# chosen sites: groceries (G1-G3) and clinics (C1-C3), greedy order
for c, letter, col in (('grocery', 'G', C['accent']), ('health', 'C', '#2f5f7e')):
    for x in R['access'][c]['chosen']:
        px, py = ll2sp(*x['lonlat'])
        ax.plot(px, py, marker='o', ms=15, mfc=col, mec='white', mew=1.4, zorder=24)
        ax.text(px, py, f'{letter}{x["rank"]}', ha='center', va='center', fontsize=6.4, fontweight='bold', color='white', zorder=25)

# ---------- right column ----------
h30 = R['homes']['30']['total']
header(fig, 14, 'What Change Could Add',
       'Two scenarios for the candidate sites: homes over shops, and new daily-needs stores',
       f'If the {R["acres"]["station"] + R["acres"]["bus"]:.0f} acres of commercial land near transit allowed apartments over shops at 30 homes per acre, they could hold about\n'
       f'{h30:,} homes, {100 * h30 / HH:.0f}% more than the {HH:,.0f} households in 11710 today, all within a short walk of a bus stop or the station. Three new\n'
       f'grocery stores on the best-placed sites would bring groceries within a 15-minute walk of {gro["steps"][-1]["pct"]:.0f}% of residents, up from {gro["steps"][0]["pct"]:.0f}%.')
tiles(fig, [('New homes at 30 per acre', f'{h30 / 1000:.1f}k', 'homes', f'{R["homes"]["15"]["total"]:,} at 15 and {R["homes"]["45"]["total"]:,} at 45 per acre', True),
            ('Groceries on foot', f'{gro["steps"][-1]["pct"]:.0f}%', 'with 3 new\nstores', f'up from {gro["steps"][0]["pct"]:.0f}% ({gro["steps"][-1]["residents"] - gro["steps"][0]["residents"]:,} more residents)', False),
            ('Healthcare on foot', f'{hea["steps"][-1]["pct"]:.0f}%', 'with 3 new\nclinics', f'up from {hea["steps"][0]["pct"]:.0f}% ({hea["steps"][-1]["residents"] - hea["steps"][0]["residents"]:,} more residents)', False)])

LY = 7.42
section(fig, LY, 'Map legend', 'Candidate sites (Map 13) and the scenario\'s new stores')
rows = [(TC['station'], 'Candidate site, ½-mile walk to station', f'{R["acres"]["station"]:.0f} ac', None, None),
        (TC['bus'], 'Candidate site, ¼-mile walk to a bus stop', f'{R["acres"]["bus"]:.0f} ac', None, None),
        ('#efebe3', 'Homes', None, None, None)]
swatches(fig, RX, LY - 0.56, rows, count_x=3.3)
MK = lambda col: Line2D([], [], marker='o', color='none', markerfacecolor=col, markeredgecolor='white', markersize=10)
ref_legend(fig, RX + 4.55, LY - 0.24, ['zip', 'lirr', 'station', 'park'],
           extra=[(MK(C['accent']), 'G1–G3: new grocery store (order placed)'), (MK('#2f5f7e'), 'C1–C3: new clinic (order placed)')])

# chart 1: homes by density
CY0 = 5.20
section(fig, CY0, 'Scenario A: homes over shops', None)
cax = fig.add_axes([(RX + 0.05) / PAGE_W, 2.1 / PAGE_H, 3.6 / PAGE_W, (CY0 - 2.65) / PAGE_H])
d = R['densities']; xs = np.arange(len(d))
st = [R['homes'][str(v)]['station'] for v in d]; bs = [R['homes'][str(v)]['bus'] for v in d]
cax.bar(xs, st, color=TC['station'], width=0.6, zorder=3, label='½-mile walk to station')
cax.bar(xs, bs, bottom=st, color=TC['bus'], width=0.6, zorder=3, label='¼-mile walk to a bus stop')
for x, a, b in zip(xs, st, bs):
    cax.text(x, a + b + 80, f'{a + b:,}', ha='center', va='bottom', fontsize=7, fontweight='bold')
cax.set_xticks(xs); cax.set_xticklabels([f'{v} homes\nper acre' for v in d], fontsize=7)
cax.set_ylim(0, max(a + b for a, b in zip(st, bs)) * 1.25); cax.set_yticks([])
for sp in ('top', 'right', 'left'): cax.spines[sp].set_visible(False)
cax.spines['bottom'].set_color(C['ink']); cax.tick_params(length=0)
cax.legend(frameon=False, fontsize=6.4, loc='upper left')
fig.text(RX / PAGE_W, (CY0 - 0.24) / PAGE_H, 'New homes if candidate land allowed apartments over shops', fontsize=7, va='top', color=C['mute'])

# chart 2: access steps
fig.text((RX + 4.35) / PAGE_W, (CY0 + 0.0) / PAGE_H, 'Scenario B: new daily-needs stores', fontsize=9, fontweight='bold', va='top')
fig.text((RX + 4.35) / PAGE_W, (CY0 - 0.24) / PAGE_H, 'Residents within a 15-minute walk, by number of new locations', fontsize=7, va='top', color=C['mute'])
bax = fig.add_axes([(RX + 4.5) / PAGE_W, 2.1 / PAGE_H, 3.75 / PAGE_W, (CY0 - 2.65) / PAGE_H])
for c, lab, col in ((gro, 'Groceries', C['accent']), (hea, 'Healthcare', '#2f5f7e')):
    ys = [s['pct'] for s in c['steps']]
    bax.plot(range(4), ys, marker='o', color=col, lw=2, ms=5, zorder=3, label=lab)
    for i, y in enumerate(ys):
        dy = 2.5 if lab == 'Groceries' else -6.5
        bax.text(i, y + dy, f'{y:.0f}%', ha='center', fontsize=6.6, color=col, fontweight='bold' if i in (0, 3) else 'normal')
bax.set_xticks(range(4)); bax.set_xticklabels(['today', '+1', '+2', '+3'], fontsize=7)
bax.set_ylim(0, 85); bax.set_yticks(range(0, 81, 20)); bax.set_yticklabels([f'{t}%' for t in range(0, 81, 20)], fontsize=6.4, color=C['mute'])
bax.yaxis.grid(True, color='#e6e3dc', lw=0.6, zorder=0)
for sp in ('top', 'right', 'left'): bax.spines[sp].set_visible(False)
bax.spines['bottom'].set_color(C['ink']); bax.tick_params(length=0)
bax.legend(frameon=False, fontsize=6.6, loc='lower right')
fig.text(RX / PAGE_W, 1.72 / PAGE_H, 'Scenarios, not forecasts: they show what the land could hold, not what the market would build or what zoning allows today.',
         fontsize=6.8, va='top', color=C['mute'], fontstyle='italic')

notes(fig, 'Method: pipeline step 60. Candidate sites as on Map 13. Scenario A: candidate acres × 15, 30 or 45 homes per acre; households today: ACS\n'
           '2020–2024 B11001. Scenario B: groceries and clinics placed one at a time on the candidate site that adds the most residents within a\n'
           '15-minute walk (3 mph along OpenStreetMap streets, the method of Map 10). Before and after use the 22 December 2026 OpenStreetMap download,\n'
           'so "today" can differ slightly from Map 9. Residents: 2020 Census blocks placed on residential parcels (Nassau County GIS).')
finish(fig, ax, ctx, 'Map14_What_Change_Could_Add')

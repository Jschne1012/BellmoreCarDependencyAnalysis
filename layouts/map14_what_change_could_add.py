"""Map 14: What Change Could Add. Two scenarios for the candidate sites of Map 13 (pipeline step 60):
new homes over shops at 15, 30 and 45 per acre, and residents gaining a grocery store or a pharmacy within a 15-minute
walk if up to three of each opened on the sites. Run from the repository root:
python3 layouts/map14_what_change_could_add.py  ->  outputs/maps/Map14_What_Change_Could_Add.pdf and .png"""
from story import *

R = json.load(open(P + 'change_scenario.json'))
sites = layer('change_sites.geojson')
par = layer('parcels.geojson')
cmp_ = json.load(open(P + 'acs_zcta_comparison.json'))
HH = cmp_['data'][cmp_['keys']['11710']]['B11001']['estimate']['B11001001']
gro, pha = R['access']['grocery'], R['access']['pharmacy']
CS = json.load(open(P + 'catchment.geojson'))['stats']
PPH = 2.0                                   # stated assumption: people per new apartment
h30 = R['homes']['30']['total']; new_res = round(h30 * PPH, -2)
near_now = 100 * CS['any'] / CS['total']; near_after = 100 * (CS['any'] + h30 * PPH) / (CS['total'] + h30 * PPH)
HOMEC = '#d9d1c2'

fig, ax, ctx = base_page()
res = par[par.pp.notna() & (par.pp > 0)]
res.plot(ax=ax, color=HOMEC, lw=0, zorder=3)
draw_parks(ax, ctx)
TC = {'station': '#6a2c91', 'bus': '#b08cc9'}
sites.plot(ax=ax, color=sites.tier.map(TC), edgecolor='white', lw=0.3, zorder=7)
draw_water_edges(ax, ctx)
overlay(ax, ctx, mute_roads=True, station_labels=True)
# chosen sites: groceries (G1-G3) and pharmacies (P1-P3), greedy order. Markers sit on the site; a short leader moves the
# tag off labels where needed (offsets in feet)
PHC = '#2f5f7e'
OFF = {('grocery', 3): (-700, 450), ('pharmacy', 2): (650, 350), ('pharmacy', 3): (-650, -350)}
for c, letter, col in (('grocery', 'G', C['accent']), ('pharmacy', 'P', PHC)):
    for x in R['access'][c]['chosen']:
        sx, sy = ll2sp(*x['lonlat']); dx, dy = OFF.get((c, x['rank']), (0, 0)); px, py = sx + dx, sy + dy
        if dx or dy:
            ax.plot([sx, px], [sy, py], color=col, lw=0.9, zorder=23.5); ax.plot(sx, sy, 'o', ms=3.5, color=col, zorder=23.6)
        ax.plot(px, py, marker='o', ms=15, mfc=col, mec='white', mew=1.4, zorder=24)
        ax.text(px, py, f'{letter}{x["rank"]}', ha='center', va='center', fontsize=6.4, fontweight='bold', color='white', zorder=25)

# ---------- right column ----------
header(fig, 14, 'What Change Could Add',
       'Two scenarios for the candidate sites: homes over shops, and new daily-needs stores',
       f'If the {R["acres"]["station"] + R["acres"]["bus"]:.0f} acres of commercial land near transit allowed apartments over shops at 30 homes per acre, they could hold about\n'
       f'{h30:,} homes ({100 * h30 / HH:.0f}% more than the {HH:,.0f} households today), all within a short walk of a bus stop or the station. At about {PPH:.0f} people\n'
       f'per apartment, the share of residents near transit would rise from {near_now:.0f}% to about {near_after:.0f}%. Three small-format grocers would lift grocery access from {gro["steps"][0]["pct"]:.0f}% to {gro["steps"][-1]["pct"]:.0f}%.')
tiles(fig, [('New homes at 30 per acre', f'{h30 / 1000:.1f}k', 'homes', f'{R["homes"]["15"]["total"]:,} at 15 and {R["homes"]["45"]["total"]:,} at 45 per acre', True),
            ('Groceries on foot', f'{gro["steps"][-1]["pct"]:.0f}%', 'with 3 small\ngrocers', f'up from {gro["steps"][0]["pct"]:.0f}% ({gro["steps"][-1]["residents"] - gro["steps"][0]["residents"]:,} more residents)', False),
            ('A pharmacy on foot', f'{pha["steps"][-1]["pct"]:.0f}%', 'with 3 new\npharmacies', f'up from {pha["steps"][0]["pct"]:.0f}% ({pha["steps"][-1]["residents"] - pha["steps"][0]["residents"]:,} more residents)', False)])

LY = 7.42
section(fig, LY, 'Map legend', 'Candidate sites (Map 13) and the scenario\'s new stores')
rows = [(TC['station'], 'Candidate site, ½-mile walk to station', f'{R["acres"]["station"]:.0f} ac', None, None),
        (TC['bus'], 'Candidate site, ¼-mile walk to a bus stop', f'{R["acres"]["bus"]:.0f} ac', None, None),
        (HOMEC, 'Homes today', None, None, None)]
y = swatches(fig, RX, LY - 0.56, rows, count_x=3.3)
MK = lambda col: Line2D([], [], marker='o', color='none', markerfacecolor=col, markeredgecolor='white', markersize=10)
yr = ref_legend(fig, RX + 4.55, LY - 0.24, ['zip', 'lirr', 'station', 'park'],
           extra=[(MK(C['accent']), 'G1–G3: new grocery store (order placed)'), (MK(PHC), 'P1–P3: new pharmacy (order placed)')])

# chart 1: homes by density
CY0 = chart_top(y, yr)
CB = 3.62                                   # chart bottom (page inches); the action box sits below
section(fig, CY0, 'Scenario A: homes over shops', None)
cax = fig.add_axes([(RX + 0.05) / PAGE_W, CB / PAGE_H, 3.6 / PAGE_W, (CY0 - 0.5 - CB) / PAGE_H])
d = R['densities']; xs = np.arange(len(d))
st = [R['homes'][str(v)]['station'] for v in d]; bs = [R['homes'][str(v)]['bus'] for v in d]
cax.bar(xs, st, color=TC['station'], width=0.6, zorder=3, label='½-mile walk to station')
cax.bar(xs, bs, bottom=st, color=TC['bus'], width=0.6, zorder=3, label='¼-mile walk to a bus stop')
for x, a, b in zip(xs, st, bs):
    cax.text(x, a + b + 80, f'{a + b:,}', ha='center', va='bottom', fontsize=7, fontweight='bold')
cax.set_xticks(xs); cax.set_xticklabels([f'{v} homes\nper acre' for v in d], fontsize=7)
cax.set_ylim(0, max(a + b for a, b in zip(st, bs)) * 1.3); cax.set_yticks([])
for sp in ('top', 'right', 'left'): cax.spines[sp].set_visible(False)
cax.spines['bottom'].set_color(C['ink']); cax.tick_params(length=0)
cax.legend(frameon=False, fontsize=6.4, loc='upper left')
fig.text(RX / PAGE_W, (CY0 - 0.24) / PAGE_H, 'New homes if candidate land allowed apartments over shops', fontsize=7, va='top', color=C['mute'])

# chart 2: access steps
fig.text((RX + 4.35) / PAGE_W, (CY0 + 0.0) / PAGE_H, 'Scenario B: new daily-needs stores', fontsize=9, fontweight='bold', va='top')
fig.text((RX + 4.35) / PAGE_W, (CY0 - 0.24) / PAGE_H, 'Residents within a 15-minute walk, by number of new stores', fontsize=7, va='top', color=C['mute'])
bax = fig.add_axes([(RX + 4.5) / PAGE_W, CB / PAGE_H, 3.75 / PAGE_W, (CY0 - 0.5 - CB) / PAGE_H])
for c, lab, col, dy in ((gro, 'Groceries', C['accent'], 3.0), (pha, 'Pharmacy', PHC, -8.0)):
    ys = [s_['pct'] for s_ in c['steps']]
    bax.plot(range(4), ys, marker='o', color=col, lw=2, ms=5, zorder=3, label=lab)
    for i, yv in enumerate(ys):
        bax.text(i, yv + dy, f'{yv:.0f}%', ha='center', fontsize=6.6, color=col, fontweight='bold' if i in (0, 3) else 'normal')
bax.set_xticks(range(4)); bax.set_xticklabels(['today', '+1', '+2', '+3'], fontsize=7)
bax.set_ylim(20, 85); bax.set_yticks(range(20, 81, 20)); bax.set_yticklabels([f'{t}%' for t in range(20, 81, 20)], fontsize=6.4, color=C['mute'])
bax.yaxis.grid(True, color='#e6e3dc', lw=0.6, zorder=0)
for sp in ('top', 'right', 'left'): bax.spines[sp].set_visible(False)
bax.spines['bottom'].set_color(C['ink']); bax.tick_params(length=0)
bax.legend(frameon=False, fontsize=6.6, loc='lower right')
fig.text(RX / PAGE_W, (CB - 0.40) / PAGE_H,
         'All three pharmacy sites and two of the three grocery sites are on the bus corridors (Newbridge Rd, Bellmore Rd, Merrick Rd, Bellmore Ave); only G1 is near the station.\n'
         'Scenarios, not forecasts: they show what the land could hold, not what the market would build or what zoning allows today.',
         fontsize=6.6, va='top', color=C['mute'], fontstyle='italic', linespacing=1.4)

# what would help: actions tied to the pages that show the need
BX0, BY0, BW, BH = RX, 1.52, RW, 1.24
fig.add_artist(Rectangle((BX0 / PAGE_W, BY0 / PAGE_H), BW / PAGE_W, BH / PAGE_H, transform=fig.transFigure, fc='#f1f6f4', ec='#9cc9b8', lw=0.8))
fig.text((BX0 + 0.16) / PAGE_W, (BY0 + BH - 0.14) / PAGE_H, 'What would help', fontsize=9, fontweight='bold', va='top', color='#006d4c')
ACTS = [('Buses worth waiting for', 'Run the n54 / n55 and n19 more often at midday and add weekend n19 service (Maps 7, 12).'),
        ('Quiet links out of the islands', 'Short bike links and protected crossings of Newbridge Rd and Bellmore Ave (Maps 6, 11).'),
        ('Homes on station parking', 'Allow apartments and mixed use on the 33 acres of station-area parking (Maps 4, 13).'),
        ('Homes over shops', 'Allow 2–4 storeys of apartments over shops on Merrick Rd, Newbridge Rd and Jerusalem Ave (Maps 13, 14).'),
        ('Small grocers and pharmacies', 'Recruit them for the best-placed sites, starting with G1 and P1 (Map 14).')]
for i, (h, t) in enumerate(ACTS):
    yy = BY0 + BH - 0.40 - i * 0.17
    fig.text((BX0 + 0.16) / PAGE_W, yy / PAGE_H, f'{i + 1}', fontsize=7, fontweight='bold', color='#006d4c', va='center')
    fig.text((BX0 + 0.34) / PAGE_W, yy / PAGE_H, h, fontsize=7, fontweight='bold', va='center')
    fig.text((BX0 + 2.45) / PAGE_W, yy / PAGE_H, t, fontsize=6.8, va='center', color='#3b3f45')

notes(fig, 'Method: pipeline step 60. Scenario A: candidate acres × 15, 30 or 45 homes per acre; households today: ACS 2020–2024 B11001; residents near\n'
           'transit (Map 8) recomputed with 2 people per new apartment, all on candidate land. Scenario B: groceries and pharmacies placed one at a time on the\n'
           'candidate site that adds the most residents within a 15-minute walk (3 mph along streets, as on Maps 9–10, same destinations and network).',
      y=1.32)
finish(fig, ax, ctx, 'Map14_What_Change_Could_Add')

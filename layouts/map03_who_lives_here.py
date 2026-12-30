"""Map 3: Who Lives Here. Population density by 2020 Census block, and household income.
Run from the repository root: python3 layouts/map03_who_lives_here.py
Writes outputs/maps/Map03_Who_Lives_Here.pdf and .png (300 dpi)."""
from story import *

blk = layer('blocks11710.geojson')
acs = json.load(open(P + 'acs11710.geojson'))
cmp_ = json.load(open(P + 'acs_zcta_comparison.json'))
GEO = cmp_['keys']

fig, ax, ctx = base_page()
W = ctx['W']

# ---------- density classes (people per square mile of land, 2020 Census) ----------
BRK = [6000, 8000, 10000, 12000]
RAMP = ['#ecebf2', '#cdcadf', '#a9a3c6', '#7f77a6', '#544a7d']   # neutral purple-grey: density is context, not need
LAB = ['Under 6,000', '6,000 – 7,999', '8,000 – 9,999', '10,000 – 11,999', '12,000 or more']
b = blk.copy(); b['geometry'] = b.geometry.make_valid().buffer(0).difference(W)
pop = b[b['pop'] > 0].copy(); empty = b[b['pop'] == 0]
pop['cls'] = np.digitize(pop.d, BRK)
pop.plot(ax=ax, color=[RAMP[c] for c in pop.cls], lw=0, zorder=3)
empty.plot(ax=ax, color='#d9d5cc', lw=0, zorder=3)
draw_parks(ax, ctx)
gpd.clip(ctx['streets'], ctx['Z']).plot(ax=ax, color='white', lw=0.35, alpha=0.55, zorder=5)
b.boundary.plot(ax=ax, color='white', lw=0.25, zorder=5.5)
draw_water_edges(ax, ctx)
overlay(ax, ctx)

# residents per class, weighted by population inside 11710
cls_pop = pop.groupby('cls').pin.sum().to_dict()
tot = float(pop.pin.sum())
mid_share = 100 * (cls_pop.get(1, 0) + cls_pop.get(2, 0) + cls_pop.get(3, 0)) / tot

# ---------- right column ----------
inc = {k: acs['summary'][k]['inc'] for k in ('11710', 'Nassau County', 'New York State')}
dist = acs['income_dist']
hh = cmp_['data'][GEO['11710']]['B11001']['estimate']['B11001001']
header(fig, 3, 'Who Lives Here',
       'Where ZIP 11710\'s residents live (map), and what households earn (chart)',
       f'{CENSUS_POP:,} people lived in 11710 at the 2020 Census, in {hh:,.0f} households (ACS). {mid_share:.0f}% of residents live on blocks of 6,000 to\n'
       f'12,000 people per square mile of land, the density of a single-family suburb on small lots. Households here earn more than the county and state: the median is\n'
       f'${inc["11710"]:,.0f}, and {dist["11710"]["ib_200p"]:.0f}% of households earn $200,000 or more.')
tiles(fig, [('ZIP 11710', f'${inc["11710"] / 1000:,.0f}k', 'median household\nincome', f'± ${acs["summary"]["11710"]["inc_moe"]:,.0f} (90% margin of error)', True),
            ('Nassau County', f'${inc["Nassau County"] / 1000:,.0f}k', 'median household\nincome', f'{dist["Nassau County"]["ib_200p"]:.0f}% of households earn $200k+', False),
            ('New York State', f'${inc["New York State"] / 1000:,.0f}k', 'median household\nincome', f'{dist["New York State"]["ib_200p"]:.0f}% of households earn $200k+', False)])

LY = 7.42
section(fig, LY, 'Map legend', 'Residents per square mile of land, by 2020 Census block')
rows = [(c, l, f'{100 * cls_pop.get(i, 0) / tot:.0f}% of residents', None, None) for i, (c, l) in enumerate(zip(RAMP, LAB))]
rows.append(('#d9d5cc', 'No residents (commercial, parks, rail)', None, None, None))
yb = swatches(fig, RX, LY - 0.56, rows)
yr = ref_legend(fig, RX + 4.55, LY - 0.24, ['zip', 'parkway', 'road', 'lirr', 'station', 'park', 'water'])

# income distribution chart
CY0 = chart_top(yb, yr)
section(fig, CY0, 'Household income',
        'Share of households by annual income, ACS 2020–2024. Bands follow table B19001.')
cax = fig.add_axes([(RX + 0.55) / PAGE_W, 1.78 / PAGE_H, (RW - 0.75) / PAGE_W, (CY0 - 2.55) / PAGE_H])
bands = acs['income_bands']
series = [('11710', C['accent']), ('Nassau County', '#7d858c'), ('New York State', '#cdd0d4')]
x = np.arange(len(bands)); bw_ = 0.26
for j, (k, col) in enumerate(series):
    vals = [dist[k]['ib_' + key] for key, _ in bands]
    xx = x + (j - 1) * bw_
    cax.bar(xx, vals, width=bw_ * 0.92, color=col, zorder=3)
    for xi, v in zip(xx, vals):
        cax.text(xi, v + 0.8, f'{v:.0f}%', ha='center', va='bottom', fontsize=6.4 if k == '11710' else 5.8,
                 fontweight='bold' if k == '11710' else 'normal', color=C['ink'] if k == '11710' else C['mute'])
cax.set_xticks(x); cax.set_xticklabels([l for _, l in bands], fontsize=7.2)
cax.set_ylim(0, 42); cax.set_yticks(range(0, 46, 10)); cax.set_yticklabels([f'{t}%' for t in range(0, 46, 10)], fontsize=6.4, color=C['mute'])
cax.yaxis.grid(True, color='#e6e3dc', lw=0.6, zorder=0)
for sp in ('top', 'right', 'left'): cax.spines[sp].set_visible(False)
cax.spines['bottom'].set_color(C['ink']); cax.tick_params(length=0)
cax.legend([Patch(fc=c) for _, c in series], ['ZIP 11710', 'Nassau County', 'New York State'], loc='upper left',
           frameon=False, fontsize=6.8, handlelength=1.4)

notes(fig, 'Data: US Census Bureau, 2020 Census (blocks, P1 total population; density uses each block\'s land area), and American Community\n'
           'Survey 2020–2024 5-year estimates, tables B19013 (median household income), B19001 (household income) and B11001 (households),\n'
           'retrieved through Census Reporter. Blocks are clipped to ZCTA 11710; class shares count residents inside 11710. Parkland: Nassau County GIS\n'
           'parks plus park-class parcels. Streets: OpenStreetMap contributors (ODbL). Roads: Census TIGER; water: TIGER + USGS NHD. LIRR: MTA GTFS.')
finish(fig, ax, ctx, 'Map03_Who_Lives_Here')
print('residents by class', {LAB[k]: round(v) for k, v in sorted(cls_pop.items())}, 'total', round(tot))

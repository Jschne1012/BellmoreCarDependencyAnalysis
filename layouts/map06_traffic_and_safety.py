"""Map 6: Traffic and Safety. NYSDOT 2019 traffic volumes (AADT) and fatal crashes 2018-2023.
Run from the repository root: python3 layouts/map06_traffic_and_safety.py
Writes outputs/maps/Map06_Traffic_and_Safety.pdf and .png (300 dpi)."""
from story import *

aadt = layer('aadt.geojson').sort_values('aadt')
# one name per street (NYSDOT names some segments by route number): transformation L7b
CANON = {'NY 105': 'Jerusalem Ave', 'Newbridge Rd (NY 106)': 'Newbridge Rd'}
aadt['street'] = aadt['name'].replace(CANON)
cr = layer('crashes.geojson')

fig, ax, ctx = base_page()
draw_parks(ax, ctx)
draw_water_edges(ax, ctx)
overlay(ax, ctx, roads=True, road_labels=True, hamlets=True, mute_roads=True)

# ---------- traffic volume classes (transformation L7) ----------
BRK = [5000, 15000, 25000, 60000]
COLS = ['#9aa0a6', '#eeb48a', '#e07f45', '#b9461a', '#6e2a0f']
LW = [0.6, 2.4, 3.6, 5.0, 6.4]
LAB = ['Under 5,000', '5,000 – 14,999', '15,000 – 24,999', '25,000 – 59,999', '60,000 or more']
aadt['cls'] = np.digitize(aadt.aadt, BRK)
for k in range(5):
    s = aadt[aadt.cls == k]
    if len(s):
        if k: s.plot(ax=ax, color='white', lw=LW[k] + 1.6, zorder=9.3 + k * 0.02)
        s.plot(ax=ax, color=COLS[k], lw=LW[k], zorder=9.31 + k * 0.02, capstyle='round')

# ---------- fatal crashes ----------
CRASH = '#c2410c'
KIND = {'Pedestrian': (CRASH, 'o'), 'Cyclist': (CRASH, 's'), 'Vehicle occupant': (CRASH, '^')}
for kind, (col, mk) in KIND.items():
    s = cr[cr.kind == kind]
    s[s.inside].plot(ax=ax, color=col, marker=mk, markersize=92, edgecolor='white', lw=1.4, zorder=21)
    s[~s.inside].plot(ax=ax, facecolor='#a9adb2', marker=mk, markersize=60, edgecolor='white', lw=1.3, zorder=21)
inside = cr[cr.inside]
walkbike = int(inside.kind.isin(['Pedestrian', 'Cyclist']).sum())

# ---------- right column ----------
top = aadt.groupby('street').aadt.max().sort_values(ascending=False)
sun = int(top['Sunrise Hwy (NY 27)'])
nb = aadt[(aadt.street == 'Newbridge Rd') & (aadt.length >= 2000)].aadt; nb_lo, nb_hi = int(nb.min()), int(nb.max())   # segments 2,000 ft or longer
header(fig, 6, 'Traffic and Safety',
       'Daily traffic on 11710\'s roads, and where people died in crashes',
       f'Car trips concentrate on a few arterials. Sunrise Hwy carries about {round(sun, -3):,.0f} vehicles a day past Bellmore station and Merrick Rd\n'
       f'about {round(top["Merrick Rd"], -3):,.0f}; Newbridge Rd {round(nb_lo, -3) // 1000:.0f},000–{round(nb_hi, -3) // 1000:.0f},000 for most of its length, up to {round(top["Newbridge Rd"], -3):,.0f} near the Southern State Pkwy. From 2018 to 2023,\n'
       f'{len(inside)} people died in crashes inside 11710; {walkbike} were walking or riding a bike, on roads people cross to reach a bus stop or the station.')
tiles(fig, [('Sunrise Hwy at the station', f'{sun / 1000:.0f}k', 'vehicles\nper day', f'{sun:,} (NYSDOT 2019 annual average)', True),
            ('Fatal crashes in 11710', f'{len(inside)}', 'deaths,\n2018–2023', f'plus {int((~cr.inside).sum())} just outside the ZIP', False),
            ('Walking or biking', f'{walkbike} of {len(inside)}', 'people\nkilled', f'{int((inside.kind == "Pedestrian").sum())} pedestrian, {int((inside.kind == "Cyclist").sum())} cyclists', False)])

LY = 7.42
section(fig, LY, 'Map legend', 'Annual average daily traffic (vehicles per day), NYSDOT 2019')
for i in range(5):
    yy = LY - 0.56 - i * 0.205
    fig.add_artist(Line2D([RX / PAGE_W, (RX + 0.62) / PAGE_W], [(yy + 0.085) / PAGE_H] * 2, transform=fig.transFigure,
                          color=COLS[i], lw=LW[i], solid_capstyle='butt'))
    fig.text((RX + 0.72) / PAGE_W, (yy + 0.085) / PAGE_H, LAB[i], fontsize=7, va='center')
    fig.text((RX + 2.05) / PAGE_W, (yy + 0.085) / PAGE_H, f'{int((aadt.cls == i).sum())} segments', fontsize=6.4, va='center', color=C['mute'])
MK = lambda m, f, e: Line2D([], [], marker=m, color='none', markerfacecolor=f, markeredgecolor=e, markersize=8, markeredgewidth=1.2)
yr = ref_legend(fig, RX + 4.55, LY - 0.24, ['zip', 'lirr', 'station', 'park'], title='Fatal crashes, 2018–2023 (one person killed each)',
           extra=[(MK('o', CRASH, 'white'), 'Pedestrian'), (MK('s', CRASH, 'white'), 'Cyclist'),
                  (MK('^', CRASH, 'white'), 'Vehicle occupant'), (MK('o', '#a9adb2', 'white'), 'Grey symbol: just outside 11710')])

# traffic chart: busiest named roads (excluding parkway ramps)
CY0 = chart_top(LY - 0.56 - 5 * 0.205, yr)
section(fig, CY0, 'The busiest local roads', 'Highest annual average daily traffic on each street in or beside 11710, vehicles per day (NYSDOT 2019)')
names = [n for n in top.index if 'ramp' not in n and 'Pkwy' not in n][:8]
vals = [top[n] for n in names]
cax = fig.add_axes([(RX + 1.85) / PAGE_W, 2.05 / PAGE_H, (RW - 2.6) / PAGE_W, (CY0 - 2.65) / PAGE_H])
cols = [COLS[int(np.digitize(v, BRK))] for v in vals]
cax.barh(range(len(names)), vals, color=cols, height=0.68, zorder=3)
for i, v in enumerate(vals):
    cax.text(v + 700, i, f'{v:,.0f}', va='center', fontsize=6.6, fontweight='bold' if names[i].startswith('Sunrise') else 'normal')
cax.set_yticks(range(len(names))); cax.set_yticklabels(names, fontsize=7.2); cax.invert_yaxis()
cax.set_xlim(0, 65000); cax.set_xticks(range(0, 60001, 20000))
cax.set_xticklabels([f'{t // 1000}k' for t in range(0, 60001, 20000)], fontsize=6.4, color=C['mute'])
cax.xaxis.grid(True, color='#e6e3dc', lw=0.6, zorder=0)
for sp in ('top', 'right'): cax.spines[sp].set_visible(False)
cax.spines['left'].set_color(C['ink']); cax.spines['bottom'].set_color(C['rule']); cax.tick_params(length=0)

lst = inside.sort_values(['year'])
txt = '; '.join(f'{r.month[:3]} {r.year} {r.kind.lower()}' for r in lst.itertuples())
fig.text(RX / PAGE_W, 1.72 / PAGE_H, f'Not shown: Southern State Pkwy, {int(top["Southern State Pkwy"]):,} vehicles a day, closed to walking and cycling.\nDeaths inside 11710: ' + txt + '.', fontsize=6.6, va='top', color=C['mute'], fontstyle='italic',
         linespacing=1.4)

notes(fig, 'Data: New York State DOT 2019 annual average daily traffic (AADT), as republished by NYS DEC; segments within about 130 ft of ZCTA 11710;\n'
           'NY 105 is Jerusalem Ave and NY 106 Newbridge Rd. Fatal crashes: Nassau County Department of Health, motor-vehicle fatalities 2018–2023, mapped where\n'
           'recorded; "just outside" = within about 1,300 ft of the ZIP. Traffic counts are pre-2020 and may differ today. Parkland: Nassau County GIS plus\n'
           'park-class parcels. Roads: Census TIGER; water: TIGER + USGS NHD. LIRR: MTA GTFS.')
finish(fig, ax, ctx, 'Map06_Traffic_and_Safety')
print(top.head(10).to_dict())

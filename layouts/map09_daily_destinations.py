"""Map 9: Daily Destinations. The 8 everyday destination types used for the 15-minute analysis, and the share of
residents who can walk to each within 15 minutes.
Run from the repository root: python3 layouts/map09_daily_destinations.py
Writes outputs/maps/Map09_Daily_Destinations.pdf and .png (300 dpi)."""
from story import *

dest = layer('destinations.geojson')
S = json.load(open(P + 'fifteen_summary.json'))
CATS = S['cats']; LBL = S['labels']
COL = {'grocery': '#c2410c', 'pharmacy': '#b0417e', 'school': '#2f6f9e', 'park': '#3f8f3a', 'library': '#6a4c93',
       'health': '#d1453b', 'food': '#d99a2b', 'errand': '#4a4d52'}
MKR = {'grocery': 'o', 'pharmacy': 'P', 'school': 's', 'park': '^', 'library': 'D', 'health': 'X', 'food': 'o', 'errand': 'v'}

fig, ax, ctx = base_page()
gpd.GeoSeries([ctx['Z'].difference(ctx['W'])], crs=CRS).plot(ax=ax, color='#f6f3ec', lw=0, zorder=2.5)   # land only: water stays blue
gpd.clip(ctx['streets'], ctx['Z']).plot(ax=ax, color='white', lw=0.5, zorder=2.6)
draw_parks(ax, ctx)
draw_water_edges(ax, ctx)
overlay(ax, ctx, mute_roads=True, station_labels=False)
SZ = {c: 42 for c in CATS}; SZ['grocery'] = 120   # symbols 25% larger than draft 1; groceries stand out
for c in CATS[::-1]:
    s = dest[dest.cat == c]
    if c == 'grocery':   # accent disc with a white ring and a dark edge
        s.plot(ax=ax, color='white', marker='o', markersize=SZ[c] * 1.9, edgecolor=C['ink'], lw=0.8, zorder=22)
        s.plot(ax=ax, color=COL[c], marker='o', markersize=SZ[c], edgecolor='white', lw=0, zorder=22.5)
    else:
        s.plot(ax=ax, color=COL[c], marker=MKR[c], markersize=SZ[c], edgecolor='white', lw=1.0, zorder=20)

# ---------- right column ----------
w = S['walk']['by_cat']; n_in = dest[dest['in']].cat.value_counts().to_dict()
header(fig, 9, 'Daily Destinations',
       'Eight kinds of everyday places, and how many residents can walk to each in 15 minutes',
       f'A "15-minute neighborhood" lets people reach daily needs on foot. In 11710, parks, schools and doctors\' offices are within a short walk\n'
       f'of most homes, but there are only {n_in.get("grocery", 0)} grocery stores, {n_in.get("pharmacy", 0)} pharmacies and {n_in.get("library", 0)} libraries inside the ZIP, all on the commercial strips.\n'
       f'Only {w["grocery"]:.0f}% of residents can walk to groceries in 15 minutes, {w["pharmacy"]:.0f}% to a pharmacy and {w["library"]:.0f}% to a library.')
tiles(fig, [('Groceries on foot', f'{w["grocery"]:.0f}%', 'of residents\nin 15 min', f'{n_in.get("grocery", 0)} grocery stores inside 11710', True),
            ('A pharmacy on foot', f'{w["pharmacy"]:.0f}%', 'of residents\nin 15 min', f'{n_in.get("pharmacy", 0)} pharmacies inside 11710', False),
            ('A doctor on foot', f'{w["health"]:.0f}%', 'of residents\nin 15 min', f'{n_in.get("health", 0)} primary-care offices or clinics inside 11710', False)])

LY = 7.42
section(fig, LY, 'Map legend', 'Destinations inside 11710 and up to 1,500 ft beyond (OpenStreetMap, NYS food store licences, CMS NPPES)')
for i, c in enumerate(CATS):
    col_ = i // 4; row = i % 4
    xx = RX + col_ * 2.6; yy = LY - 0.56 - row * 0.22
    if c == 'grocery':
        fig.add_artist(Line2D([(xx + 0.15) / PAGE_W], [(yy + 0.085) / PAGE_H], transform=fig.transFigure, marker='o', color='none',
                              markerfacecolor='white', markeredgecolor=C['ink'], markeredgewidth=0.8, markersize=12))
    fig.add_artist(Line2D([(xx + 0.15) / PAGE_W], [(yy + 0.085) / PAGE_H], transform=fig.transFigure, marker=MKR[c], color='none',
                          markerfacecolor=COL[c], markeredgecolor='white', markersize=8.5))
    fig.text((xx + 0.35) / PAGE_W, (yy + 0.085) / PAGE_H, f'{LBL[c]} ({n_in.get(c, 0)} in 11710)', fontsize=7, va='center')
yr = ref_legend(fig, RX + 5.4, LY - 0.24, ['zip', 'lirr', 'station', 'park'], w=2.9)

CY0 = chart_top(LY - 0.56 - 3 * 0.22, yr)
section(fig, CY0, 'Within a 15-minute walk', 'Share of 11710 residents (of 35,152 placed on homes) who can walk to the nearest destination of each type within 15 minutes (3 mph, along streets)')
order = sorted(CATS, key=lambda c: w[c])
cax = fig.add_axes([(RX + 1.55) / PAGE_W, 2.05 / PAGE_H, (RW - 2.25) / PAGE_W, (CY0 - 2.7) / PAGE_H])
cax.barh(range(len(order)), [w[c] for c in order], color=[COL[c] for c in order], height=0.66, zorder=3)
for i, c in enumerate(order):
    cax.text(w[c] + 1.2, i, f'{w[c]:.0f}%', va='center', fontsize=6.8, fontweight='bold')
cax.set_yticks(range(len(order))); cax.set_yticklabels([LBL[c] for c in order], fontsize=7.2)
cax.set_xlim(0, 100); cax.set_xticks(range(0, 101, 25)); cax.set_xticklabels([f'{t}%' for t in range(0, 101, 25)], fontsize=6.4, color=C['mute'])
cax.axvline(50, color=C['rule'], lw=0.8, ls=(0, (3, 2)), zorder=1)
cax.xaxis.grid(True, color='#e6e3dc', lw=0.6, zorder=0)
for sp in ('top', 'right'): cax.spines[sp].set_visible(False)
cax.spines['left'].set_color(C['ink']); cax.spines['bottom'].set_color(C['rule']); cax.tick_params(length=0)
fig.text(RX / PAGE_W, 1.78 / PAGE_H, 'Destinations outside 11710 count too: a resident near the edge may walk to a store in Merrick or Wantagh.',
         fontsize=6.8, va='top', color=C['mute'], fontstyle='italic')

notes(fig, 'Data: OpenStreetMap contributors (ODbL, retrieved 22 Dec 2026); groceries also from NYS Agriculture & Markets Retail Food Stores (full-line\n'
           'stores of 5,000 sq ft or more not already mapped); primary-care offices from CMS NPPES (family, internal and general medicine, pediatrics; one\n'
           'per address, Census geocoder; home offices left out). Veterinary places and private parks excluded. Walking time: shortest street route at 3 mph\n'
           'from each home (parcel interior point) to the nearest destination of each type. Residents: 2020 Census blocks placed on residential parcels.')
finish(fig, ax, ctx, 'Map09_Daily_Destinations')
print(n_in)

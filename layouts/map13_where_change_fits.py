"""Map 13: Where Change Fits. Land-use stand-in for zoning: shop and office parcels (NYS property class 4xx, except
apartments 411/413) plus surface parking lots inside a transit walkshed, as sites where land-use change could
add homes and daily needs. Zoning districts are not in the repository.
Run from the repository root: python3 layouts/map13_where_change_fits.py
Writes outputs/maps/Map13_Where_Change_Fits.pdf and .png (300 dpi)."""
import re
from story import *

par = layer('parcels.geojson'); cat = layer('catchment.geojson'); parking = layer('parking.geojson')
need = need_overlay()     # Map 12's gap overlay

# ---------- candidate sites (transformation L11) ----------
rail = cat[cat.kind == 'rail'].geometry.iloc[0]; bus = cat[cat.kind == 'bus'].geometry.iloc[0]
anyc = rail.union(bus)
com = par[(par.g == 4) & ~par.c.astype(str).isin(['411', '413'])].copy()
rp = com.geometry.representative_point()
com = com[rp.within(anyc)].copy()
com['tier'] = np.where(com.geometry.representative_point().within(rail), 'station', 'bus')
def street(a):
    a = re.sub(r'^[\d\-A-Z]*\d+[A-Z]?\s+', '', (a or '').upper()); a = re.sub(r'\s+(N BELLMORE|NORTH BELLMORE|BELLMORE)\b.*$', '', a)
    return a.strip().title()
com['street'] = com.a.map(street)
sites = com[['tier', 'street', 'a', 'c', 'geometry']].copy()
sites['acres'] = sites.area / 43560
A = sites.acres.sum(); As = sites[sites.tier == 'station'].acres.sum()
park_on = gpd.overlay(parking[['geometry']], com[['geometry']], how='intersection').area.sum() / 43560

fig, ax, ctx = base_page()
need[need.n >= 2].plot(ax=ax, color='#f5d9c2', lw=0, zorder=3)
need[need.n < 2].plot(ax=ax, color='#efebe3', lw=0, zorder=3)
draw_parks(ax, ctx)
gpd.GeoSeries([rail], crs=CRS).boundary.plot(ax=ax, color='#2f5f7e', lw=1.0, ls=(0, (4, 2)), zorder=6)
gpd.GeoSeries([bus], crs=CRS).boundary.plot(ax=ax, color='#c2541f', lw=0.8, ls=(0, (4, 2)), zorder=6)
TC = {'station': '#6a2c91', 'bus': '#b08cc9'}
sites.plot(ax=ax, color=sites.tier.map(TC), edgecolor='white', lw=0.3, zorder=7)
pon = gpd.overlay(parking[['geometry']], com[['geometry']], how='intersection')
pon.plot(ax=ax, facecolor='none', edgecolor='white', hatch='////', lw=0, zorder=7.5)
draw_water_edges(ax, ctx)
overlay(ax, ctx, mute_roads=True, station_labels=True)

# ---------- right column ----------
by_st = sites.groupby('street').acres.sum().sort_values(ascending=False)
header(fig, 13, 'Where Change Fits',
       'Commercial land and parking within walking distance of transit, where land use could change',
       f'Zoning districts are not mapped in this draft, so this page uses today\'s land use instead. {A:.0f} acres of shop, office and parking land\n'
       f'lie inside a walkshed, {As:.0f} of them within a ½-mile walk of Bellmore station. Today it holds shops, offices and {park_on:.0f} acres of open-air parking. Allowing\n'
       f'homes above shops and new daily-needs uses here would put more people where transit and stores already are (Map 14).')
tiles(fig, [('Candidate land', f'{A:.0f} ac', 'inside a\nwalkshed', f'{len(com)} shop and office parcels', True),
            ('Near the station', f'{As:.0f} ac', 'within a\n½-mile walk', 'Bellmore LIRR station', False),
            ('Surface parking', f'{100 * park_on / A:.0f}%', 'of the\ncandidate land', f'{park_on:.0f} acres of open-air lots', False)])

LY = 7.42
section(fig, LY, 'Map legend', 'Candidate sites (commercial land use standing in for zoning)')
rows = [(TC['station'], 'Commercial parcel, ½-mile walk to station', f'{sites[sites.tier == "station"].acres.sum():.0f} ac', None, None),
        (TC['bus'], 'Commercial parcel, ¼-mile walk to a bus stop', f'{sites[sites.tier == "bus"].acres.sum():.0f} ac', None, None),
        (TC['bus'], 'Surface parking on those parcels', f'{park_on:.0f} ac', 'white', '////'),
        ('#f5d9c2', 'Homes with 2 or more access gaps (Map 12)', None, None, None),
        ('#efebe3', 'Other homes', None, None, None)]
swatches(fig, RX, LY - 0.56, rows, count_x=3.3)
ref_legend(fig, RX + 4.55, LY - 0.24, ['zip', 'lirr', 'station', 'park'],
           extra=[(Line2D([], [], color='#2f5f7e', lw=1.0, ls=(0, (4, 2))), 'Edge of ½-mile walk to the station'),
                  (Line2D([], [], color='#c2541f', lw=1.0, ls=(0, (4, 2))), 'Edge of ¼-mile walk to a bus stop')])

CY0 = 5.20
section(fig, CY0, 'Candidate land by street', 'Acres of candidate sites, grouped by the street in each parcel\'s address')
top = by_st.head(8)[::-1]
cax = fig.add_axes([(RX + 2.6) / PAGE_W, 2.2 / PAGE_H, (RW - 3.3) / PAGE_W, (CY0 - 2.85) / PAGE_H])
cax.barh(range(len(top)), top.values, color='#8a5aab', height=0.65, zorder=3)
for i, v in enumerate(top.values):
    cax.text(v + 0.4, i, f'{v:.1f} ac', va='center', fontsize=6.6)
cax.set_yticks(range(len(top))); cax.set_yticklabels(top.index, fontsize=7.2)
cax.set_xlim(0, top.max() * 1.25); cax.xaxis.grid(True, color='#e6e3dc', lw=0.6, zorder=0)
cax.tick_params(axis='x', labelsize=6.4, colors=C['mute'])
for s_ in ('top', 'right'): cax.spines[s_].set_visible(False)
cax.spines['left'].set_color(C['ink']); cax.spines['bottom'].set_color(C['rule']); cax.tick_params(length=0)
fig.text(RX / PAGE_W, 1.85 / PAGE_H, 'A first screen, not a site plan: ownership, building condition, flood risk and current zoning are not checked here.',
         fontsize=6.8, va='top', color=C['mute'], fontstyle='italic')

notes(fig, 'Data: Nassau County GIS, Parcels_2026_Clean; candidate parcels are New York State property class 4xx (commercial) except apartments\n'
           '(411, 413), kept when their interior point lies inside a transit walkshed (Map 8); tier by the station walkshed. Surface parking:\n'
           'OpenStreetMap contributors (ODbL), open-air lots only. Commuter lots on rail and public land are not counted. Walksheds: street-network\n'
           'distance from MTA LIRR and NICE Bus stops. Homes with access gaps: Map 12.')
finish(fig, ax, ctx, 'Map13_Where_Change_Fits')
print('acres', round(A, 1), 'station', round(As, 1), 'parking', round(park_on, 1), 'parcels', len(com)); print(by_st.head(10).round(1).to_dict())

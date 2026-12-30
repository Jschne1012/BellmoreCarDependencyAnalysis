"""Map 13: Where Change Fits. Land-use stand-in for zoning: shop and office parcels (NYS property class 4xx, except
apartments 411/413) plus surface parking lots inside a transit walkshed, as sites where land-use change could
add homes and daily needs. Zoning districts are not in the repository.
Run from the repository root: python3 layouts/map13_where_change_fits.py
Writes outputs/maps/Map13_Where_Change_Fits.pdf and .png (300 dpi)."""
import re
import pandas as pd
from matplotlib.patches import Patch, Rectangle as Rect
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
RAILE, BUSE = '#2f5f7e', '#c2541f'
plt.rcParams['hatch.linewidth'] = 0.7
gpd.GeoSeries([rail], crs=CRS).boundary.plot(ax=ax, color=RAILE, lw=0.8, zorder=6)
gpd.GeoSeries([bus], crs=CRS).boundary.plot(ax=ax, color=BUSE, lw=0.7, zorder=6)
TC = {'station': '#6a2c91', 'bus': '#b08cc9'}
sites.plot(ax=ax, color=sites.tier.map(TC), edgecolor='white', lw=0.3, zorder=7)
pon = gpd.overlay(parking[['geometry']], com[['geometry']], how='intersection')
HATCH = '#2a1838'
pon.plot(ax=ax, facecolor='none', edgecolor=HATCH, hatch='////', lw=0, zorder=7.5)
draw_water_edges(ax, ctx)
overlay(ax, ctx, mute_roads=True, station_labels=True, skip_labels=('Merrick Rd (NY 27A)',))   # under the inset


# ---------- inset: station area and Merrick Rd strip at 1:12,000 (transformation L11b) ----------
IX0, IY0, IW, IH = 0.18, 1.55, 2.62, 2.75          # page inches, over open water and land outside the ZIP
ICX, ICY = 1115930, 182520                          # EPSG:2263 feet; 1 in = 1,000 ft
IEXT = (ICX - IW * 500, ICY - IH * 500, ICX + IW * 500, ICY + IH * 500)
ax.add_patch(Rect((IEXT[0], IEXT[1]), IEXT[2] - IEXT[0], IEXT[3] - IEXT[1], fc='none', ec=C['ink'], lw=0.9, zorder=30))
iax = frame(fig, MX + IX0, MY + IY0, IW, IH, IEXT, bg=C['water'], lw=1.0)
IB = box(*IEXT)
gpd.GeoSeries([IB.difference(ctx['W'])], crs=CRS).plot(ax=iax, color=LAND, lw=0, zorder=1)
need[need.intersects(IB)].plot(ax=iax, color=['#f5d9c2' if n >= 2 else '#efebe3' for n in need[need.intersects(IB)].n], edgecolor='white', lw=0.3, zorder=2)
ist = ctx['streets'][ctx['streets'].intersects(IB)]
ist.plot(ax=iax, color='white', lw=1.6, zorder=3)
gpd.GeoSeries([rail], crs=CRS).boundary.plot(ax=iax, color=RAILE, lw=0.9, zorder=4)
gpd.GeoSeries([bus], crs=CRS).boundary.plot(ax=iax, color=BUSE, lw=0.8, zorder=4)
sites[sites.intersects(IB)].plot(ax=iax, color=sites[sites.intersects(IB)].tier.map(TC), edgecolor='white', lw=0.5, zorder=5)
pon[pon.intersects(IB)].plot(ax=iax, facecolor='none', edgecolor=HATCH, hatch='////', lw=0, zorder=5.5)
gpd.GeoSeries([ctx['W'].intersection(IB)], crs=CRS).plot(ax=iax, color=C['water'], lw=0, zorder=5.3)
gpd.GeoSeries([ctx['W'].intersection(IB)], crs=CRS).boundary.plot(ax=iax, color=C['waterline'], lw=0.5, zorder=5.4)
lv = layer('ref_lirr_network.geojson').geometry.intersection(IB)
lv.plot(ax=iax, color=C['rail'], lw=3.2, zorder=6); lv.plot(ax=iax, color='white', lw=1.2, ls=(0, (4, 4)), zorder=6.1)
bst = layer('ref_lirr_stations.geojson'); bst = bst[bst['name'] == 'Bellmore']
bst.plot(ax=iax, color='white', edgecolor=C['ink'], markersize=90, lw=1.8, zorder=7)
iax.text(bst.geometry.x.iloc[0], bst.geometry.y.iloc[0] + 150, 'Bellmore station', fontsize=6.8, fontstyle='italic', fontweight='bold',
         ha='center', va='bottom', path_effects=HALO, zorder=9)
INAMES = [('Sunrise Highway', 'Sunrise Hwy', 0.80, 170), ('Merrick Road', 'Merrick Rd', 0.25, 0), ('Bellmore Avenue', 'Bellmore Ave', 0.55, 0),
          ('Bedford Avenue', 'Bedford Ave', 0.40, 0), ('Royle Street', 'Royle St', 0.5, 0)]
for nm, lab, at, dy in INAMES:
    g = ist[ist['name'] == nm]
    if not len(g): raise ValueError('inset label matches no street: ' + nm)
    gl = unary_union(g.geometry.intersection(IB.buffer(-150)))
    ln = max(([gl] if gl.geom_type == 'LineString' else list(gl.geoms)), key=lambda q: q.length)
    q = ln.interpolate(at, normalized=True)
    line_label(iax, gl, (q.x, q.y), lab, fs=6.4, weight='bold' if nm in ('Sunrise Highway', 'Merrick Road') else 'normal', dy=dy, z=10)
iax.set_xlabel(''); iax.set_ylabel('')
iax.text(0.0, 1.012, 'Inset: station area and Merrick Rd, 1:12,000', transform=iax.transAxes, fontsize=6.8, fontweight='bold', va='bottom',
         path_effects=HALO, zorder=11, clip_on=False)
sb = 500 / (iax.get_xlim()[1] - iax.get_xlim()[0])
iax.plot([0.0, sb], [-0.022, -0.022], transform=iax.transAxes, color=C['ink'], lw=2.4, zorder=11, solid_capstyle='butt', clip_on=False)
iax.text(sb + 0.02, -0.022, '500 ft', transform=iax.transAxes, fontsize=6, va='center', zorder=11, path_effects=HALO, clip_on=False)

# ---------- right column ----------
by_st = sites.groupby('street').acres.sum().sort_values(ascending=False)
header(fig, 13, 'Where Change Fits',
       'Commercial land and parking within walking distance of transit, where land use could change',
       f'Zoning districts are not in the study\'s data, so this page uses today\'s land use instead. {A:.0f} acres of shop, office and parking land\n'
       f'lie inside a walkshed, {As:.0f} of them within a ½-mile walk of Bellmore station. Today it holds shops, offices and {park_on:.0f} acres of open-air parking. Allowing\n'
       f'homes above shops and new daily-needs uses here would put more people where transit and stores already are (Map 14).')
tiles(fig, [('Candidate land', f'{A:.0f} ac', 'inside a\nwalkshed', f'{len(com)} shop and office parcels', True),
            ('Near the station', f'{As:.0f} ac', 'within a\n½-mile walk', 'Bellmore LIRR station', False),
            ('Surface parking', f'{100 * park_on / A:.0f}%', 'of the\ncandidate land', f'{park_on:.0f} acres of open-air lots', False)])

LY = 7.42
section(fig, LY, 'Map legend', 'Candidate sites (commercial land use standing in for zoning)')
rows = [(TC['station'], 'Commercial parcel, ½-mile walk to station', f'{sites[sites.tier == "station"].acres.sum():.0f} ac', None, None),
        (TC['bus'], 'Commercial parcel, ¼-mile walk to a bus stop', f'{sites[sites.tier == "bus"].acres.sum():.0f} ac', None, None),
        (TC['bus'], 'Surface parking on those parcels', f'{park_on:.0f} ac', HATCH, '////'),
        ('#f5d9c2', 'Homes with 2 or more access gaps (Map 12)', None, None, None),
        ('#efebe3', 'Other homes', None, None, None)]
y = swatches(fig, RX, LY - 0.56, rows, count_x=3.3)
yr = ref_legend(fig, RX + 4.55, LY - 0.24, ['zip', 'lirr', 'station', 'park'],
           extra=[(Line2D([], [], color=RAILE, lw=1.0), 'Edge of ½-mile walk to the station'),
                  (Line2D([], [], color=BUSE, lw=1.0), 'Edge of ¼-mile walk to a bus stop'),
                  (Patch(fc='none', ec=C['ink'], lw=0.9), 'Inset area (1:12,000)')])

CY0 = chart_top(y, yr)
section(fig, CY0, 'Candidate land by street', 'Acres of candidate sites, grouped by the street in each parcel\'s address')
top = by_st.head(8)
top = pd.concat([top, pd.Series({f'Other streets ({len(by_st) - 8})': by_st.iloc[8:].sum()})])[::-1]
cax = fig.add_axes([(RX + 2.6) / PAGE_W, 2.2 / PAGE_H, (RW - 3.3) / PAGE_W, (CY0 - 2.85) / PAGE_H])
cax.barh(range(len(top)), top.values, color=['#c9c3b8'] + ['#8a5aab'] * (len(top) - 1), height=0.65, zorder=3)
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

"""Shared parts for the Bellmore map story pages (December 2026).

Every story page uses the same left map frame as Map 5: 7 x 10 in at 1:38,000, centred on ZIP 11710,
in EPSG:2263, so the pages line up when flipped through. The right column (x from 8.05 in, 8.4 in wide)
holds the series line, title, subtitle, interpretive paragraph, stat tiles, legend, charts and notes.

    from story import *
    fig, ax, ctx = base_page()          # page, frame and base layers (land, streets, parks, water)
    ...draw the page's data at zorder 3-7...
    overlay(ax, ctx)                     # roads, LIRR, ZIP outline, stations, place labels, furniture
    header(fig, 7, 'Title', 'Subtitle', 'Paragraph')
    ...
    finish(fig, ax, ctx, 'Map07_Short_Title', notes)

Layers are read from data/processed/ and reprojected to EPSG:2263 on read (transformation L1)."""
import os, sys, json, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from template import *
import geopandas as gpd
import numpy as np
from shapely.geometry import box, Point, LineString
from shapely.ops import unary_union
from matplotlib.lines import Line2D
from matplotlib.patches import Patch, Rectangle, FancyBboxPatch
from matplotlib.legend_handler import HandlerTuple

plt.rcParams['text.parse_math'] = False      # dollar signs in text are literal
PARK = '#a6d49a'
# Colour meaning across the deck: warm orange = car dependence and need; cool blue-green = access (colour-blind safe)
ACCESS5 = ['#edf8f6', '#b2e2d8', '#66c2a4', '#2ca25f', '#006d4c']
NEED_RED = '#c2410c'
NORES = '#d9d5cc'
CENSUS_POP = 35155     # 2020 Census, blocks in ZCTA 11710 (sum of POP100 x area share, blocks11710.geojson)
LAND = '#ebe8e1'
P = 'data/processed/'
RX, RW = 8.05, 8.4
MX, MY, MW, MH = 0.6, 0.55, 7.0, 10.0
SCALE = 38000


def rd(name):
    return gpd.read_file(P + name).to_crs(CRS)


_cache = {}
def layer(name):
    if name not in _cache:
        _cache[name] = rd(name)
    return _cache[name]


def zip_boundary():
    z = layer('zcta11710.geojson')
    return z[z.kind == 'zcta']


def base_page(scale=SCALE, shift=(300, 0), streets=True, geom=None):
    """New page with the standard frame and background layers drawn (zorder 1-2)."""
    zcta = zip_boundary(); Z = zcta.geometry.iloc[0]
    fig = page()
    ftin = scale / 12
    fx, fy, fw, fh = geom or (MX, MY, MW, MH)
    bx = Z.bounds; cx, cy = (bx[0] + bx[2]) / 2 + shift[0], (bx[1] + bx[3]) / 2 + shift[1]
    ext = (cx - ftin * fw / 2, cy - ftin * fh / 2, cx + ftin * fw / 2, cy + ftin * fh / 2)
    ax = frame(fig, fx, fy, fw, fh, ext, bg=C['water'], lw=1.2)
    xmin, xmax = ax.get_xlim(); ymin, ymax = ax.get_ylim()
    EXT = box(xmin, ymin, xmax, ymax)
    water = layer('water.geojson')                 # TIGER area water + NHD canals and creeks (step 47)
    wclip = water[water.intersects(EXT)].copy(); wclip['geometry'] = wclip.intersection(EXT)
    W = unary_union(wclip.geometry.make_valid().buffer(0))
    land = EXT.difference(W)
    gpd.GeoSeries([land], crs=CRS).plot(ax=ax, color=LAND, lw=0, zorder=1)
    sv = layer('ref_streets_osm.geojson'); sv = sv[sv.intersects(EXT)]
    if streets:
        sv.plot(ax=ax, color='white', lw=0.45, zorder=2)
    parks = layer('parks.geojson')
    pk = parks[parks.intersects(EXT)].copy()
    pk['geometry'] = pk.geometry.make_valid().buffer(0).intersection(EXT).difference(W)
    pk = pk[~pk.is_empty]
    ctx = dict(zcta=zcta, Z=Z, EXT=EXT, W=W, wclip=wclip, streets=sv, parks=pk, ftin=ftin, fig=fig)
    return fig, ax, ctx


def draw_parks(ax, ctx, z=4.5):
    ctx['parks'].plot(ax=ax, color=PARK, lw=0, zorder=z)


def draw_water_edges(ax, ctx):
    """Water drawn over the page's data fills (parcels and blocks run out into the canals), then the shoreline.
    Zorder 5.3 keeps it under roads, outlines, symbols and labels (6 and up)."""
    if ctx.get('water_drawn'): return
    gpd.GeoSeries([ctx['W']], crs=CRS).plot(ax=ax, color=C['water'], lw=0, zorder=5.3)
    gpd.GeoSeries([ctx['W']], crs=CRS).boundary.plot(ax=ax, color=C['waterline'], lw=0.35, zorder=6)
    ctx['water_drawn'] = True


MAIN_HW = ('trunk', 'primary', 'secondary', 'trunk_link', 'primary_link', 'secondary_link')
# (source, names, anchor lon/lat or None = middle of the road inside 11710, text, offset ft, bold)
PARTS = {1: 'Setting', 2: 'Setting', 3: 'Setting', 4: 'Built for driving', 5: 'Built for driving', 6: 'Built for driving',
         7: 'Getting to work', 8: 'Getting to work', 9: 'Daily needs', 10: 'Daily needs', 11: 'By bike',
         12: 'What would help', 13: 'What would help', 14: 'What would help', 15: 'Methods'}
def series_line(n, kind='Map'):
    return f'{SERIES} · {kind} {n} · {PARTS[n]}'.upper()

ROAD_LABELS = [
    ('tiger', ['Southern State Pkwy'], (-73.5545, 40.6935), 'SOUTHERN STATE PKWY', -520, True),
    ('tiger', ['Wantagh State Pkwy'], (-73.5085, 40.6585), 'WANTAGH STATE PKWY', -480, True),
    ('osm', ['Sunrise Highway'], (-73.5555, 40.6645), 'Sunrise Hwy (NY 27)', 560, False),
    ('osm', ['Merrick Road'], (-73.5470, 40.6570), 'Merrick Rd (NY 27A)', -430, False),
    ('osm', ['Newbridge Road'], (-73.5385, 40.7005), 'Newbridge Rd', -430, False),
    ('osm', ['Jerusalem Avenue'], (-73.5600, 40.6990), 'Jerusalem Ave', 420, False),
    ('osm', ['Bellmore Avenue'], (-73.5232, 40.6815), 'Bellmore Ave', 380, False),
]
HAMLETS = [('NORTH BELLMORE', -73.5395, 40.6872), ('BELLMORE', -73.5290, 40.6590)]
NEIGHBORS = [('MERRICK', -73.5640, 40.6560), ('WANTAGH', -73.5020, 40.6700)]


def overlay(ax, ctx, roads=True, road_labels=True, skip_labels=(), stations=True, station_labels=True, hamlets=True,
            neighbors=True, outline=True, mute_roads=False):
    """Reference layers drawn over the page's data (zorder 8-18), then frame furniture."""
    EXT = ctx['EXT']
    draw_water_edges(ax, ctx)
    rv = layer('ref_roads.geojson'); rv = rv[rv.intersects(EXT)].copy(); rv['geometry'] = rv.intersection(EXT)
    ctx['roads'] = rv
    sv = ctx['streets']; main = sv[sv.highway.isin(MAIN_HW)]
    ctx['main'] = main
    if roads:
        # parkways and expressways from TIGER (S1100); main roads from OpenStreetMap, which has every road the text names
        r1 = rv[rv.MTFCC == 'S1100']; r2 = main
        a = 0.55 if mute_roads else 1.0
        r2.plot(ax=ax, color='white', lw=2.6, zorder=8, alpha=a); r1.plot(ax=ax, color='white', lw=4.2, zorder=8, alpha=a)
        r2.plot(ax=ax, color='#7d838a', lw=1.1, zorder=9, alpha=a); r1.plot(ax=ax, color='#585e66', lw=2.4, zorder=9, alpha=a)
    lirr = layer('ref_lirr_network.geojson').geometry
    lv = lirr.intersection(EXT)
    lv.plot(ax=ax, color=C['rail'], lw=2.4, zorder=10)
    lv.plot(ax=ax, color='white', lw=1.0, ls=(0, (4, 4)), zorder=11)
    if outline:
        ctx['zcta'].boundary.plot(ax=ax, color='white', lw=4.2, zorder=12)
        ctx['zcta'].boundary.plot(ax=ax, color=C['ink'], lw=1.7, zorder=13)
    st = layer('ref_lirr_stations.geojson'); svs = st[st.within(EXT.buffer(-600))]
    if stations:
        svs.plot(ax=ax, color='white', edgecolor=C['ink'], markersize=58, lw=1.7, zorder=14)
        if station_labels:
            for _, s in svs.iterrows():
                main_st = s['name'] == 'Bellmore'
                ax.text(s.geometry.x, s.geometry.y + 700, 'Bellmore station' if main_st else s['name'], fontsize=7.2 if main_st else 6.4,
                        fontstyle='italic', fontweight='bold' if main_st else 'normal', ha='center', va='bottom',
                        path_effects=HALO, zorder=24)
    if roads and road_labels:
        for src, names, anchor, text, dy, bold in ROAD_LABELS:
            if text in skip_labels: continue
            g = rv[rv.FULLNAME.isin(names)] if src == 'tiger' else main[main['name'].isin(names)]
            if not len(g):
                raise ValueError(f'road label {text!r}: no {src} geometry named {names}')
            line_label(ax, unary_union(g.geometry), ll2sp(*anchor), text, fs=6.3 if bold else 6.2, color='#3b3f45',
                       weight='bold' if bold else 'normal', dy=dy, z=17)
    if hamlets:
        for nm, lon, lat in HAMLETS:
            x, y = ll2sp(lon, lat)
            ax.text(x, y, nm, fontsize=10, fontweight='bold', ha='center', va='center',
                    path_effects=[pe.withStroke(linewidth=3, foreground='white')], zorder=23)
    if neighbors:
        for nm, lon, lat in NEIGHBORS:
            x, y = ll2sp(lon, lat)
            if EXT.buffer(-1500).contains(Point(x, y)):
                ax.text(x, y, nm, fontsize=7.5, fontweight='bold', color='#6b6459', ha='center', va='center',
                        path_effects=[pe.withStroke(linewidth=3, foreground='white')], zorder=18)
    ctx['stations'] = svs


def furniture(ax, ctx):
    ftin = ctx['ftin']; xmin, xmax = ax.get_xlim(); ymin, ymax = ax.get_ylim()
    grid_ticks(ax, step=5000)
    conv = north_arrow(ax, 0.91, 0.92, size_in=0.55)
    x0, y0 = xmin + 0.22 * ftin, ymin + 0.2 * ftin
    ax.add_patch(FancyBboxPatch((x0, y0), 2.35 * ftin, 0.95 * ftin, boxstyle='round,pad=0,rounding_size=%f' % (0.06 * ftin),
                                fc='white', ec=C['rule'], lw=0.6, alpha=0.93, zorder=55))
    scale_bar(ax, 0.05, 0.047, miles=(0, 0.25, 0.5, 1))
    ax.text(x0 + 0.12 * ftin, y0 + 0.86 * ftin, f'Scale 1:{round(scale_denominator(ax)):,} at 17 × 11 in', fontsize=6.5, va='top', zorder=61)
    return conv


def header(fig, n, title, subtitle, para, y_para=9.30):
    fig.text(RX / PAGE_W, 10.42 / PAGE_H, series_line(n), fontsize=7, color=C['accent'], fontweight='bold', va='top')
    fig.text(RX / PAGE_W, 10.17 / PAGE_H, title, fontsize=26, fontweight='bold', va='top')
    fig.text(RX / PAGE_W, 9.62 / PAGE_H, subtitle, fontsize=10.5, va='top')
    fig.text(RX / PAGE_W, y_para / PAGE_H, para, fontsize=8.3, va='top', color=C['mute'], linespacing=1.4)


def tiles(fig, items, ty=8.62, th=0.95):
    """Stat tiles across the right column. items = [(label, value, unit, note, highlight)]."""
    n = len(items); gap = 0.15; tw = (RW - gap * (n - 1)) / n
    for i, (lab, val, unit, note, hi) in enumerate(items):
        tx = RX + i * (tw + gap); col = C['accent'] if hi else '#5d646b'
        fig.add_artist(FancyBboxPatch((tx / PAGE_W, (ty - th) / PAGE_H), tw / PAGE_W, th / PAGE_H, transform=fig.transFigure,
                                      boxstyle='round,pad=0,rounding_size=0.004', fc='#fdf1e7' if hi else '#faf8f4',
                                      ec=col if hi else C['rule'], lw=0.9 if hi else 0.6))
        fig.text((tx + 0.14) / PAGE_W, (ty - 0.12) / PAGE_H, lab, fontsize=7.4, fontweight='bold', color=col, va='top')
        t = fig.text((tx + 0.14) / PAGE_W, (ty - 0.33) / PAGE_H, val, fontsize=22, fontweight='bold', color=col if hi else C['ink'], va='top')
        fig.text((tx + 0.14 + 0.19 * len(val) + 0.12) / PAGE_W, (ty - 0.45) / PAGE_H, unit, fontsize=7, color=C['mute'], va='top', linespacing=1.1)
        fig.text((tx + 0.14) / PAGE_W, (ty - 0.78) / PAGE_H, note, fontsize=6.8, color=C['mute'], va='top')


def section(fig, y, title, sub=None):
    rule(fig, RX, y + 0.1, RW)
    fig.text(RX / PAGE_W, y / PAGE_H, title, fontsize=9, fontweight='bold', va='top')
    if sub:
        fig.text(RX / PAGE_W, (y - 0.24) / PAGE_H, sub, fontsize=7, va='top', color=C['mute'], linespacing=1.35)


def swatches(fig, x, y, rows, sw=0.62, sh=0.17, step=0.205, count_x=2.05):
    """Legend swatches. rows = [(facecolor, label, count_text or None, edgecolor or None, hatch or None)]."""
    for i, (col, lab, cnt, ec, hatch) in enumerate(rows):
        yy = y - i * step
        fig.add_artist(Rectangle((x / PAGE_W, yy / PAGE_H), sw / PAGE_W, sh / PAGE_H, transform=fig.transFigure, fc=col,
                                 ec=ec or 'white', lw=0.5, hatch=hatch))
        fig.text((x + sw + 0.1) / PAGE_W, (yy + sh / 2) / PAGE_H, lab, fontsize=7, va='center')
        if cnt:
            fig.text((x + count_x) / PAGE_W, (yy + sh / 2) / PAGE_H, cnt, fontsize=6.4, va='center', color=C['mute'])
    return y - len(rows) * step


REF = {
    'zip': ((Line2D([], [], color='white', lw=4.0), Line2D([], [], color=C['ink'], lw=1.7)), 'ZIP 11710 (Census 2020 ZCTA)'),
    'parkway': (Line2D([], [], color='#585e66', lw=2.4), 'Parkway'),
    'road': (Line2D([], [], color='#7d838a', lw=1.2), 'Main road (OpenStreetMap)'),
    'street': (Line2D([], [], color='#b9b5ad', lw=0.8), 'Local street (OpenStreetMap)'),
    'lirr': ((Line2D([], [], color=C['rail'], lw=2.4), Line2D([], [], color='white', lw=1.0, ls=(0, (3, 3)))), 'LIRR Babylon Branch'),
    'station': (Line2D([], [], marker='o', color='none', markerfacecolor='white', markeredgecolor=C['ink'], markeredgewidth=1.5, markersize=7), 'LIRR station'),
    'park': (Patch(fc=PARK, ec='none', lw=0), 'Parkland'),
    'water': (Patch(fc=C['water'], ec=C['waterline'], lw=0.5), 'Water'),
}


def ref_legend(fig, x, ytop, keys, extra=(), w=3.8, title='Reference features'):
    H = list(extra) + [REF[k] for k in keys]
    h = 0.175 * len(H) + 0.05
    fig.text(x / PAGE_W, ytop / PAGE_H, title, fontsize=7, va='top', color=C['mute'])
    lax = fig.add_axes([x / PAGE_W, (ytop - 0.24 - h) / PAGE_H, w / PAGE_W, h / PAGE_H]); lax.axis('off')
    lax.legend([a for a, _ in H], [b for _, b in H], loc='upper left', frameon=False, fontsize=7, handlelength=2.6,
               labelspacing=0.42, borderaxespad=0, handler_map={tuple: HandlerTuple(ndivide=None, pad=0)})
    return ytop - 0.24 - h


def chart_top(*bottoms, gap=0.32):
    """Top of the next right-column section: just below the lowest legend block."""
    return min(bottoms) - gap


def notes(fig, text, y=1.28):
    rule(fig, RX, y + 0.1, RW)
    fig.text(RX / PAGE_W, y / PAGE_H, text + '\n' + CRS_NOTE, fontsize=5.9, va='top', color=C['mute'], linespacing=1.38, wrap=False)


def finish(fig, ax, ctx, name, conv=None):
    if conv is None:
        conv = furniture(ax, ctx)
    fig.text(RX / PAGE_W, 0.45 / PAGE_H, CREDIT, fontsize=7.5, fontweight='bold', va='bottom')
    fig.text((RX + RW) / PAGE_W, 0.45 / PAGE_H, f'Grid: state-plane feet · Arrow points to true north (convergence {abs(conv):.1f}°)',
             fontsize=6, color=C['mute'], va='bottom', ha='right')
    ax.set_xlabel(''); ax.set_ylabel('')
    os.makedirs('outputs/maps', exist_ok=True)
    out = 'outputs/maps/' + name
    fig.savefig(out + '.pdf'); fig.savefig(out + '.png', dpi=300)
    print('wrote', out, 'scale 1:', round(scale_denominator(ax)))


def residents_points():
    """Residential parcels as points with residents (pp), plus the fallback block points (dasymetric step 13)."""
    par = layer('parcels.geojson')
    r = par[par.pp.notna() & (par.pp > 0)].copy()
    r['geometry'] = r.geometry.representative_point()
    return r


def pct(x, d=1):
    return f'{x:.{d}f}%'


GAPC = ['#d6e6ec', '#f5c6a0', '#e07f45', '#9c3a0c']   # no gap (cool) to all three gaps (warm)


def need_overlay():
    """Access gaps per home (Map 12, transformation L10): outside both transit walksheds; fewer than 4 of 8 daily
    needs within a 15-minute walk; fewer than 4 of 8 within 15 minutes by bike on low-stress streets."""
    par = layer('parcels.geojson'); cat = layer('catchment.geojson')
    anyc = unary_union(cat[cat.kind.isin(['bus', 'rail'])].geometry)
    r = par[par.pp.notna() & (par.pp > 0)].copy()
    r['g_transit'] = ~r.geometry.representative_point().within(anyc)
    r['g_walk'] = r.w15.fillna(0) < 4
    r['g_bike'] = r.l15.fillna(0) < 4
    r['n'] = r[['g_transit', 'g_walk', 'g_bike']].sum(axis=1)
    return r

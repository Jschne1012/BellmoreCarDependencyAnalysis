"""Tabloid (17x11 in) landscape layout template for the Bellmore 11710 Car Dependency Study.
All frames are drawn in NAD83 / New York Long Island (ftUS), EPSG:2263.
Shared furniture: neatline, title block, main/inset frames, north arrow, scale bar,
state-plane grid ticks, legend, notes (projection, sources, credit)."""
import math, os, glob
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib import font_manager

# Fira Sans (SIL Open Font License) ships in layouts/fonts so every machine renders the same type
for _f in glob.glob(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'fonts', '*.ttf')):
    font_manager.fontManager.addfont(_f)
from matplotlib.patches import Rectangle, Polygon as MPoly, FancyBboxPatch
from matplotlib import patheffects as pe
from pyproj import Transformer

CRS = 2263
FT_PER_MI = 5280.0
PAGE_W, PAGE_H = 17.0, 11.0
CREDIT = 'Map by Jadon Schneider, December 2026'
SERIES = 'Bellmore 11710 Car Dependency Study'
CRS_NOTE = ('Projection: NAD83 / New York Long Island (ftUS), EPSG:2263, Lambert Conformal Conic. '
            'Units: US survey feet.')

# palette shared by every layout
C = dict(
    ink='#1c1f22', mute='#5d646b', faint='#9aa0a6', rule='#c9c4ba',
    land='#f4f1ea', land2='#e7e3da', water='#cde0e8', waterline='#a7c4d1', waterlabel='#4f7c90',
    accent='#c2410c', accentfill='#f3c9a8', road1='#6b7078', road2='#9ba0a6', rail='#1c1f22',
    paper='#ffffff')

plt.rcParams.update({
    'font.family': 'Fira Sans', 'font.size': 8, 'text.color': C['ink'],
    'axes.edgecolor': C['ink'], 'axes.linewidth': 0.8, 'pdf.fonttype': 42, 'ps.fonttype': 42,
    'svg.fonttype': 'none'})

HALO = [pe.withStroke(linewidth=2.6, foreground='white')]
HALO_W = [pe.withStroke(linewidth=2.2, foreground=C['water'])]

_to = Transformer.from_crs(4326, CRS, always_xy=True)
_from = Transformer.from_crs(CRS, 4326, always_xy=True)
def ll2sp(lon, lat): return _to.transform(lon, lat)
def sp2ll(x, y): return _from.transform(x, y)


def page():
    fig = plt.figure(figsize=(PAGE_W, PAGE_H), dpi=100)
    fig.patch.set_facecolor(C['paper'])
    # neatline: outer border plus thin inner rule
    fig.add_artist(Rectangle((0.25 / PAGE_W, 0.25 / PAGE_H), 16.5 / PAGE_W, 10.5 / PAGE_H,
                             transform=fig.transFigure, fill=False, lw=1.6, ec=C['ink']))
    fig.add_artist(Rectangle((0.32 / PAGE_W, 0.32 / PAGE_H), 16.36 / PAGE_W, 10.36 / PAGE_H,
                             transform=fig.transFigure, fill=False, lw=0.4, ec=C['ink']))
    return fig


def frame(fig, x, y, w, h, extent, bg=C['water'], lw=1.0):
    """Map frame at page position (inches) showing extent=(xmin,ymin,xmax,ymax) in EPSG:2263.
    The extent is widened to the frame's aspect so scale is the same in x and y."""
    ax = fig.add_axes([x / PAGE_W, y / PAGE_H, w / PAGE_W, h / PAGE_H])
    xmin, ymin, xmax, ymax = extent
    cx, cy = (xmin + xmax) / 2, (ymin + ymax) / 2
    sx, sy = (xmax - xmin) / w, (ymax - ymin) / h
    s = max(sx, sy)
    ax.set_xlim(cx - s * w / 2, cx + s * w / 2)
    ax.set_ylim(cy - s * h / 2, cy + s * h / 2)
    ax.set_aspect('equal')
    ax.set_facecolor(bg)
    ax.set_xticks([]); ax.set_yticks([])
    for sp in ax.spines.values(): sp.set_linewidth(lw)
    ax._ft_per_in = s
    return ax


def scale_denominator(ax):
    return ax._ft_per_in * 12.0


def grid_ticks(ax, step=10000, fs=5.6):
    """State-plane coordinate ticks on the frame edge (US survey feet)."""
    x0, x1 = ax.get_xlim(); y0, y1 = ax.get_ylim()
    xs = [v for v in range(int(math.ceil(x0 / step) * step), int(x1), step)]
    ys = [v for v in range(int(math.ceil(y0 / step) * step), int(y1), step)]
    tl = ax._ft_per_in * 0.07
    for v in xs:
        for yy, d, va in ((y0, 1, 'top'), (y1, -1, 'bottom')):
            ax.plot([v, v], [yy, yy + d * tl], color=C['ink'], lw=0.6, clip_on=False, zorder=50)
        ax.text(v, y0 - tl * 1.3, f'{v:,}', ha='center', va='top', fontsize=fs, color=C['mute'], clip_on=False)
    for v in ys:
        for xx, d in ((x0, 1), (x1, -1)):
            ax.plot([xx, xx + d * tl], [v, v], color=C['ink'], lw=0.6, clip_on=False, zorder=50)
        ax.text(x0 - tl * 1.3, v, f'{v:,}', ha='right', va='center', rotation=90, fontsize=fs, color=C['mute'], clip_on=False)


def north_arrow(ax, fx, fy, size_in=0.55):
    """True-north arrow at frame fraction (fx, fy); rotated by the grid convergence at that point."""
    x0, x1 = ax.get_xlim(); y0, y1 = ax.get_ylim()
    x = x0 + fx * (x1 - x0); y = y0 + fy * (y1 - y0)
    lon, lat = sp2ll(x, y)
    xn, yn = ll2sp(lon, lat + 0.01)
    ang = math.atan2(xn - x, yn - y)            # radians east of grid north
    L = size_in * ax._ft_per_in
    def rot(px, py):
        return (x + px * math.cos(ang) + py * math.sin(ang), y - px * math.sin(ang) + py * math.cos(ang))
    tip = rot(0, L * 0.55); left = rot(-L * 0.22, -L * 0.45); right = rot(L * 0.22, -L * 0.45); notch = rot(0, -L * 0.22)
    ax.add_patch(MPoly([tip, left, notch], closed=True, fc=C['ink'], ec=C['ink'], lw=0.6, zorder=60))
    ax.add_patch(MPoly([tip, right, notch], closed=True, fc='white', ec=C['ink'], lw=0.6, zorder=60))
    nx, ny = rot(0, L * 0.82)
    ax.text(nx, ny, 'N', ha='center', va='center', fontsize=11, fontweight='bold', zorder=61, path_effects=HALO)
    return math.degrees(ang)


def scale_bar(ax, fx, fy, miles=(0, 0.5, 1, 2), feet_label=True, fs=6.5):
    """Alternating-segment scale bar in miles, with feet equivalents, at frame fraction (fx, fy)."""
    x0, x1 = ax.get_xlim(); y0, y1 = ax.get_ylim()
    X = x0 + fx * (x1 - x0); Y = y0 + fy * (y1 - y0)
    h = ax._ft_per_in * 0.075
    for i, (a, b) in enumerate(zip(miles, miles[1:])):
        ax.add_patch(Rectangle((X + a * FT_PER_MI, Y), (b - a) * FT_PER_MI, h,
                               fc=C['ink'] if i % 2 == 0 else 'white', ec=C['ink'], lw=0.7, zorder=60))
    for m in miles:
        lab = '0' if m == 0 else (f'{m:g}' if m != miles[-1] else f'{m:g} mile' + ('' if m == 1 else 's'))
        ax.text(X + m * FT_PER_MI, Y + h * 1.9, lab, ha='center' if m != miles[-1] else 'left' if False else 'center',
                va='bottom', fontsize=fs, zorder=61, path_effects=HALO)
        if feet_label and m:
            ax.text(X + m * FT_PER_MI, Y - h * 0.9, f'{int(m * FT_PER_MI):,} ft', ha='center', va='top',
                    fontsize=fs - 1, color=C['mute'], zorder=61, path_effects=HALO)


def inset_scale(ax, fx, fy, miles, fs=5.5):
    scale_bar(ax, fx, fy, miles=miles, feet_label=False, fs=fs)


def extent_box(ax, ext, color=C['accent'], lw=1.2, label=None, fs=6):
    xmin, ymin, xmax, ymax = ext
    ax.add_patch(Rectangle((xmin, ymin), xmax - xmin, ymax - ymin, fill=False, ec=color, lw=lw, zorder=40))
    if label:
        ax.text(xmax, ymax, label, ha='left', va='bottom', fontsize=fs, color=color, fontweight='bold',
                zorder=41, path_effects=HALO)


def text_block(fig, x, y, w, lines):
    """Stacked text in page inches; lines = [(text, size, weight, color, gap_after_in)] from y downward."""
    cy = y
    for t, size, weight, color, gap in lines:
        fig.text(x / PAGE_W, cy / PAGE_H, t, fontsize=size, fontweight=weight, color=color, va='top',
                 ha='left', wrap=True)
        cy -= gap
    return cy


def rule(fig, x, y, w, lw=0.6, color=None):
    fig.add_artist(plt.Line2D([x / PAGE_W, (x + w) / PAGE_W], [y / PAGE_H, y / PAGE_H],
                              transform=fig.transFigure, lw=lw, color=color or C['rule']))


def line_label(ax, geom, anchor, text, fs=6.5, color=C['ink'], weight='normal', style='normal', dy=0, halo=HALO, z=45):
    """Label a line geometry near anchor (x, y), rotated along the line."""
    from shapely.geometry import Point
    from shapely.ops import nearest_points, linemerge
    p = Point(anchor)
    lines = [geom] if geom.geom_type == 'LineString' else list(getattr(geom, 'geoms', []))
    best = min(lines, key=lambda g: g.distance(p))
    d = best.project(p)
    a = best.interpolate(max(0, d - 400)); b = best.interpolate(min(best.length, d + 400))
    ang = math.degrees(math.atan2(b.y - a.y, b.x - a.x))
    if ang > 90: ang -= 180
    if ang < -90: ang += 180
    q = best.interpolate(d)
    nx, ny = -math.sin(math.radians(ang)), math.cos(math.radians(ang))
    ax.text(q.x + nx * dy, q.y + ny * dy, text, rotation=ang, rotation_mode='anchor', ha='center', va='center',
            fontsize=fs, color=color, fontweight=weight, fontstyle=style, path_effects=halo, zorder=z)

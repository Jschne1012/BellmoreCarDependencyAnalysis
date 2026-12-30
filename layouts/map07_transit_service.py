"""Map 7: Transit Service. LIRR and NICE Bus routes in 11710 and how often each stop is served at midday.
Run from the repository root: python3 layouts/map07_transit_service.py
Writes outputs/maps/Map07_Transit_Service.pdf and .png (300 dpi)."""
from story import *

routes = layer('transit_routes.geojson'); stops = layer('transit_stops.geojson')
# Okabe-Ito colours (colour-blind safe). n54 and n55 share their whole route through 11710, so they are drawn as one line.
ROUTE_COL = {'n19': '#0072b2', 'n19X': '#e69f00', 'n54 / n55': '#009e73', 'Mini Mile': '#cc79a7'}
ROUTE_NAME = {'n19': 'n19 Merrick Rd', 'n19X': 'n19X Sunrise Hwy Express', 'n54 / n55': 'n54 / n55 Jerusalem Ave',
              'Mini Mile': 'Mini Mile E Meadow / Merrick / Bellmore'}
LABEL_AT = {'n19': 0.3, 'n19X': 0.55, 'n54 / n55': 0.5, 'Mini Mile': 0.72}
DIR = json.load(open(P + 'lirr_bellmore_direction.json'))['westbound']   # step 24: trains toward the city
GAP = 75   # ft between parallel routes on a shared corridor

fig, ax, ctx = base_page()
draw_parks(ax, ctx)
draw_water_edges(ax, ctx)
overlay(ax, ctx, mute_roads=True, station_labels=True)

# ---------- bus routes, shared corridors drawn side by side (transformation L8) ----------
bus = routes[(routes.kind == 'route') & (routes.agency != 'LIRR')].copy()
bus['key'] = [('n54 / n55' if (r.short or r.long) in ('n54', 'n55') else (r.short or r.long)) for r in bus.itertuples()]
bus = bus[~((bus.short == 'n55'))]          # n55 drawn with n54
drawn = {}
for _, r in bus.iterrows():
    key = r.key
    g = r.geometry
    lines = [g] if g.geom_type == 'LineString' else list(g.geoms)
    for ln in lines:
        o = ln.offset_curve(r.off * GAP) if r.off else ln
        if o.is_empty: continue
        gpd.GeoSeries([o], crs=CRS).plot(ax=ax, color='white', lw=3.8, zorder=19)
        gpd.GeoSeries([o], crs=CRS).plot(ax=ax, color=ROUTE_COL.get(key, '#555'), lw=2.2, zorder=19.5)
        drawn.setdefault(key, []).append(o)
# route labels: a coloured tag on each route's longest piece
for key, ls_ in drawn.items():
    ln = max(ls_, key=lambda g: g.length)
    q = ln.interpolate(LABEL_AT.get(key, 0.5), normalized=True)
    ax.text(q.x, q.y, key, fontsize=6.4, fontweight='bold', color='white', ha='center', va='center', zorder=25,
            bbox=dict(boxstyle='round,pad=0.25', fc=ROUTE_COL[key], ec='white', lw=0.8))

# ---------- stops by midday headway ----------
B = stops[(stops.agency != 'LIRR')].copy()
B['hw'] = B.f_hw.fillna(999)
HCLS = [(30, 'Every 30–33 minutes', '#9c3a0c'), (90, 'Every 45–90 minutes', '#d9703c'), (180, 'Every 2–3 hours', '#f0b083'),
        (999, 'Once at midday', '#f8dcc3')]
def hcls(v):
    if v <= 33: return 0
    if v <= 90: return 1
    if v <= 180: return 2
    return 3
B['k'] = B.hw.map(hcls)
inside = B[~B.outside.fillna(False).astype(bool)]
outside = B[B.outside.fillna(False).astype(bool)]
outside.plot(ax=ax, color='#c9c6bf', edgecolor='white', markersize=22, lw=0.8, zorder=20)
for k, (_, _, col) in enumerate(HCLS):
    s = inside[inside.k == k]
    s.plot(ax=ax, color=col, edgecolor=C['ink'], markersize=38, lw=0.8, zorder=21)

# ---------- right column ----------
st = stops[(stops.agency == 'LIRR') & (stops['name'] == 'Bellmore')].iloc[0]
n15 = int((inside.hw <= 15).sum()); nb = len(inside)
nosat = int((inside.f_sat.fillna(0) == 0).sum()); nosun = int((inside.f_sun.fillna(0) == 0).sum())
best = int(inside.hw.min())
header(fig, 7, 'Transit Service',
       'Where the trains and buses run in 11710, and how often they come',
       f'Toward the city, Bellmore station has a train about every {DIR["midday_wait_min"]} minutes at midday and {DIR["wk"]} departures each weekday. The buses\n'
       f'are thinner still: '
       f'none of the {nb} bus stops in 11710 sees a bus every 15 minutes at midday, the best is every {best} minutes, and {nosun} stops\n'
       f'have no Sunday service (n19, n19X and the Mini Mile run weekdays only). A bus that comes once an hour or less is hard to plan a day around.')
tiles(fig, [('Bellmore station, toward the city', f'{DIR["midday_wait_min"]} min', 'midday\nwait', f'{DIR["wk"]} weekday, {DIR["sat"]} Saturday trains toward NYC', True),
            ('Bus stops every 15 min', f'{n15} of {nb}', 'at midday', f'best: a bus every {best} minutes', False),
            ('No Sunday bus', f'{nosun}', 'of ' + f'{nb} stops', f'{nosat} with no Saturday service either', False)])

LY = 7.42
section(fig, LY, 'Map legend', 'Bus stops in 11710 by midday wait (weekday, 9 am – 3 pm, all routes at the stop)')
counts = inside.k.value_counts().to_dict()
for i, (_, lab, col) in enumerate(HCLS):
    yy = LY - 0.56 - i * 0.205
    fig.add_artist(Line2D([(RX + 0.31) / PAGE_W], [(yy + 0.085) / PAGE_H], transform=fig.transFigure, marker='o', color='none',
                          markerfacecolor=col, markeredgecolor=C['ink'], markersize=7.5, markeredgewidth=0.7))
    fig.text((RX + 0.72) / PAGE_W, (yy + 0.085) / PAGE_H, lab, fontsize=7, va='center')
    fig.text((RX + 2.35) / PAGE_W, (yy + 0.085) / PAGE_H, f'{counts.get(i, 0)} stops', fontsize=6.4, va='center', color=C['mute'])
yy = LY - 0.56 - 4 * 0.205
fig.add_artist(Line2D([(RX + 0.31) / PAGE_W], [(yy + 0.085) / PAGE_H], transform=fig.transFigure, marker='o', color='none',
                      markerfacecolor='#c9c6bf', markeredgecolor='white', markersize=6))
fig.text((RX + 0.72) / PAGE_W, (yy + 0.085) / PAGE_H, 'Stop just outside 11710', fontsize=7, va='center')
yr = ref_legend(fig, RX + 4.55, LY - 0.24, ['zip', 'lirr', 'station', 'park'], title='NICE Bus routes',
           extra=[(Line2D([], [], color=c, lw=2.2), ROUTE_NAME[k]) for k, c in ROUTE_COL.items()])

# chart: departures per hour by time of day, Bellmore station vs best bus stop
CY0 = chart_top(LY - 0.56 - 5 * 0.205, yr)
section(fig, CY0, 'Trains and buses per hour, one direction', 'Weekday departures per hour: Bellmore station toward the city vs the busiest bus stop in 11710 (each bus stop serves one direction)')
bb = inside.sort_values('f_wk', ascending=False).iloc[0]
periods = [('Morning peak\n6–9 am', 'f_am'), ('Midday\n9 am–3 pm', 'f_mid'), ('Evening peak\n3–7 pm', 'f_pm'), ('Night\n7 pm–midnight', 'f_eve')]
cax = fig.add_axes([(RX + 0.55) / PAGE_W, 2.05 / PAGE_H, (RW - 0.75) / PAGE_W, (CY0 - 2.7) / PAGE_H])
x = np.arange(4); w = 0.34
rail_row = {'f_am': DIR['per_hour_am'], 'f_mid': DIR['per_hour_mid'], 'f_pm': DIR['per_hour_pm'], 'f_eve': DIR['per_hour_eve']}
for j, (row, lab, col) in enumerate(((rail_row, 'Bellmore station, toward the city', C['ink']), (bb, f'Busiest bus stop: {bb["name"]}', C['accent']))):
    vals = [row[f] for _, f in periods]
    cax.bar(x + (j - 0.5) * w, vals, width=w * 0.92, color=col, zorder=3, label=lab)
    for xi, v in zip(x + (j - 0.5) * w, vals):
        cax.text(xi, v + 0.12, f'{v:.1f}', ha='center', va='bottom', fontsize=6.4)
cax.set_xticks(x); cax.set_xticklabels([p for p, _ in periods], fontsize=7)
cax.set_ylim(0, 5); cax.set_yticks(range(0, 6)); cax.set_yticklabels([str(t) for t in range(0, 6)], fontsize=6.4, color=C['mute'])
cax.set_ylabel('departures per hour', fontsize=6.6, color=C['mute'])
cax.yaxis.grid(True, color='#e6e3dc', lw=0.6, zorder=0)
for sp in ('top', 'right', 'left'): cax.spines[sp].set_visible(False)
cax.spines['bottom'].set_color(C['ink']); cax.tick_params(length=0)
cax.legend(frameon=False, fontsize=6.8, loc='upper right')

notes(fig, 'Data: MTA LIRR GTFS (GO203_26; westbound trains to Penn, Grand Central or Atlantic Terminal, GTFS direction 1) and NICE Bus GTFS\n'
           '(16 Nov 2026 – 9 Jan 2027). Departures counted Wed 9 Dec 2026 (weekday), Sat 12 and Sun 13 Dec; midday wait = 60 ÷ departures per hour,\n'
           '9 am – 3 pm, all routes at the stop combined; trips that do not pick up are skipped. n54 and n55 share their route in 11710 and are drawn\n'
           'as one line. Parkland: Nassau County GIS plus park-class parcels. Roads: Census TIGER; water: TIGER + USGS NHD.')
finish(fig, ax, ctx, 'Map07_Transit_Service')
print('busiest bus stop', bb['name'], bb.f_wk, 'n15', n15, 'nosat', nosat, 'nosun', nosun)

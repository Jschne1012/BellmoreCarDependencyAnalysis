"""Map 7: Transit Service. LIRR and NICE Bus routes in 11710 and how often each stop is served at midday.
Run from the repository root: python3 layouts/map07_transit_service.py
Writes outputs/maps/Map07_Transit_Service.pdf and .png (300 dpi)."""
from story import *

routes = layer('transit_routes.geojson'); stops = layer('transit_stops.geojson')
ROUTE_COL = {'n19': '#2f6f9e', 'n19X': '#d1453b', 'n54': '#2f7a3f', 'n55': '#7db35a', 'Mini Mile': '#7a5c8c'}
ROUTE_NAME = {'n19': 'n19 Merrick Rd', 'n19X': 'n19X Sunrise Hwy Express', 'n54': 'n54 Jerusalem Ave / Washington Ave',
              'n55': 'n55 Jerusalem Ave / Broadway', 'Mini Mile': 'Mini Mile E Meadow / Merrick / Bellmore'}
GAP = 75   # ft between parallel routes on a shared corridor

fig, ax, ctx = base_page()
draw_parks(ax, ctx)
draw_water_edges(ax, ctx)
overlay(ax, ctx, mute_roads=True, station_labels=True)

# ---------- bus routes, shared corridors drawn side by side (transformation L8) ----------
bus = routes[(routes.kind == 'route') & (routes.agency != 'LIRR')]
for _, r in bus.iterrows():
    key = r.short or r.long
    g = r.geometry
    lines = [g] if g.geom_type == 'LineString' else list(g.geoms)
    for ln in lines:
        o = ln.offset_curve(r.off * GAP) if r.off else ln
        if o.is_empty: continue
        gpd.GeoSeries([o], crs=CRS).plot(ax=ax, color='white', lw=3.6, zorder=19)
        gpd.GeoSeries([o], crs=CRS).plot(ax=ax, color=ROUTE_COL.get(key, '#555'), lw=2.0, zorder=19.5)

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
    s.plot(ax=ax, color=col, edgecolor=C['ink'], markersize=34, lw=0.7, zorder=21)

# ---------- right column ----------
st = stops[(stops.agency == 'LIRR') & (stops['name'] == 'Bellmore')].iloc[0]
n15 = int((inside.hw <= 15).sum()); nb = len(inside)
nosat = int((inside.f_sat.fillna(0) == 0).sum()); nosun = int((inside.f_sun.fillna(0) == 0).sum())
best = int(inside.hw.min())
header(fig, 7, 'Transit Service',
       'Where the trains and buses run in 11710, and how often they come',
       f'Bellmore station has a train about every {int(st.f_hw)} minutes at midday, {int(st.f_wk)} departures each weekday. The buses are another story:\n'
       f'none of the {nb} bus stops in 11710 sees a bus every 15 minutes at midday, the best is every {best} minutes, and {nosun} stops have\n'
       f'no Sunday service. A bus that comes once an hour or less is hard to plan a day around.')
tiles(fig, [('Bellmore LIRR station', f'{int(st.f_hw)} min', 'midday\nwait', f'{int(st.f_wk)} weekday, {int(st.f_sat)} Saturday departures', True),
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
ref_legend(fig, RX + 4.55, LY - 0.24, ['zip', 'lirr', 'station', 'park'], title='NICE Bus routes',
           extra=[(Line2D([], [], color=c, lw=2.2), ROUTE_NAME[k]) for k, c in ROUTE_COL.items()])

# chart: departures per hour by time of day, Bellmore station vs best bus stop
CY0 = 5.20
section(fig, CY0, 'Trains and buses per hour', 'Weekday departures per hour by time of day: Bellmore LIRR station vs the busiest bus stop in 11710')
bb = inside.sort_values('f_wk', ascending=False).iloc[0]
periods = [('Morning peak\n6–9 am', 'f_am'), ('Midday\n9 am–3 pm', 'f_mid'), ('Evening peak\n3–7 pm', 'f_pm'), ('Night\n7 pm–midnight', 'f_eve')]
cax = fig.add_axes([(RX + 0.55) / PAGE_W, 2.05 / PAGE_H, (RW - 0.75) / PAGE_W, (CY0 - 2.7) / PAGE_H])
x = np.arange(4); w = 0.34
for j, (row, lab, col) in enumerate(((st, 'Bellmore LIRR station', C['ink']), (bb, f'Busiest bus stop: {bb["name"]}', C['accent']))):
    vals = [row[f] for _, f in periods]
    cax.bar(x + (j - 0.5) * w, vals, width=w * 0.92, color=col, zorder=3, label=lab)
    for xi, v in zip(x + (j - 0.5) * w, vals):
        cax.text(xi, v + 0.12, f'{v:.1f}', ha='center', va='bottom', fontsize=6.4)
cax.set_xticks(x); cax.set_xticklabels([p for p, _ in periods], fontsize=7)
cax.set_ylim(0, 8); cax.set_yticks(range(0, 9, 2)); cax.set_yticklabels([str(t) for t in range(0, 9, 2)], fontsize=6.4, color=C['mute'])
cax.set_ylabel('departures per hour', fontsize=6.6, color=C['mute'])
cax.yaxis.grid(True, color='#e6e3dc', lw=0.6, zorder=0)
for sp in ('top', 'right', 'left'): cax.spines[sp].set_visible(False)
cax.spines['bottom'].set_color(C['ink']); cax.tick_params(length=0)
cax.legend(frameon=False, fontsize=6.8, loc='upper right')

notes(fig, 'Data: MTA LIRR GTFS (GO203_26) and NICE Bus GTFS (16 Nov 2026 – 9 Jan 2027). Departures counted on Wednesday 9 December 2026\n'
           '(weekday), Saturday 12 and Sunday 13 December; midday wait = 60 ÷ departures per hour between 9 am and 3 pm, all routes at the stop\n'
           'combined; trips that do not pick up are skipped. Routes are drawn side by side where they share a street. Parkland: Nassau County GIS\n'
           'plus park-class parcels. Roads, water: Census 2024 TIGER/Line.')
finish(fig, ax, ctx, 'Map07_Transit_Service')
print('busiest bus stop', bb['name'], bb.f_wk, 'n15', n15, 'nosat', nosat, 'nosun', nosun)

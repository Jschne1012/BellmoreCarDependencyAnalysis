"""Map 15: Methods and Data. Sources, methods by page, limitations. Text page, no map frame.
Run from the repository root: python3 layouts/map15_methods_and_data.py
Writes outputs/maps/Map15_Methods_and_Data.pdf and .png (300 dpi)."""
from story import *

fig = page()
X0 = 0.7
fig.text(X0 / PAGE_W, 10.42 / PAGE_H, (SERIES + ' · Map 15').upper(), fontsize=7, color=C['accent'], fontweight='bold', va='top')
fig.text(X0 / PAGE_W, 10.17 / PAGE_H, 'Methods and Data', fontsize=26, fontweight='bold', va='top')
fig.text(X0 / PAGE_W, 9.62 / PAGE_H, 'How the maps in this study were made, and what they can and cannot show', fontsize=10.5, va='top')

COLS = [0.7, 6.05, 11.4]; CW = 5.0
def block(col, y, title, body, fs=7.2):
    x = COLS[col]
    rule(fig, x, y + 0.1, CW)
    fig.text(x / PAGE_W, y / PAGE_H, title, fontsize=9, fontweight='bold', va='top')
    t = fig.text(x / PAGE_W, (y - 0.25) / PAGE_H, body, fontsize=fs, va='top', color=C['ink'], linespacing=1.42)
    return t

block(0, 9.1, 'Study area and projection',
      'ZIP 11710 is represented by the Census 2020 ZIP Code Tabulation Area\n'
      '(ZCTA) 11710, covering Bellmore and North Bellmore in the Town of\n'
      'Hempstead, Nassau County. Every distance, buffer and area is measured\n'
      'in NAD83 / New York Long Island (ftUS), EPSG:2263, in US survey feet.\n'
      'Maps are drawn in the same projection at 1:38,000 (Maps 3–14).')
block(0, 7.75, 'Where people live',
      'Each 2020 Census block\'s residents are placed on its residential\n'
      'parcels by estimated housing units (one-family 1, two-family 2,\n'
      'three-family 3; apartment buildings share the block\'s remaining units\n'
      'by lot area). Every "residents" figure in this study counts these\n'
      'parcel-level estimates, 35,152 in all.')
block(0, 6.4, 'Walking and biking',
      'Street networks come from OpenStreetMap. Walking excludes parkways,\n'
      'expressways and private ways. "Low-stress" cycling avoids riding along\n'
      'trunk, primary and secondary roads without a bike lane, and other main\n'
      'roads posted above 30 mph, but allows crossing them. Times use the\n'
      'shortest street route: walking 3 mph, cycling 9.3 mph.')
block(0, 5.05, 'Transit',
      'Walksheds: land within 164 ft of any street reached within ¼ mile of a\n'
      'bus stop or ½ mile of an LIRR station, including 14 stops just outside\n'
      '11710; one hand edit near Merrick Rd and Argyle Pl. Frequency: GTFS\n'
      'departures on Wed 9, Sat 12 and Sun 13 December 2026; midday is\n'
      '9 am to 3 pm, all routes at a stop combined.')
block(0, 3.7, '15-minute access',
      'Eight destination types: groceries, pharmacy, school, park or\n'
      'playground, library, healthcare, café or restaurant, post office or\n'
      'bank, from OpenStreetMap tags. A type counts as reached if its nearest\n'
      'location, inside or outside 11710, is within 15 minutes of the home.')

block(1, 9.1, 'Pages and what they measure',
      ' 2  Locating Bellmore: Census places, roads, water; LIRR network\n'
      ' 3  Who Lives Here: 2020 block density; ACS household income\n'
      ' 4  Land Use: NYS property classes on Nassau County parcels;\n'
      '     intersections, dead ends, crossings of the LIRR; parking\n'
      ' 5  Cars per Household: ACS vehicles (B25044), commute (B08301)\n'
      ' 6  Traffic and Safety: NYSDOT 2019 AADT; fatal crashes 2018–2023\n'
      ' 7  Transit Service: GTFS routes and departures per stop\n'
      ' 8  Walking to Transit: street walksheds vs straight-line circles\n'
      ' 9  Daily Destinations: share reaching each type on foot\n'
      '10  The 15-Minute Walk: types reached per home on foot\n'
      '11  Walk or Bike: types reached per home on low-stress streets\n'
      '12  Where Need Is Greatest: count of three gaps per home (outside\n'
      '     walksheds; under 4 of 8 on foot; under 4 of 8 by low-stress bike)\n'
      '13  Where Change Fits: commercial parcels (class 4xx except\n'
      '     apartments) inside a walkshed, standing in for zoning\n'
      '14  What Change Could Add: homes at 15/30/45 per acre; up to three\n'
      '     new groceries and clinics placed where each adds most residents')
block(1, 4.75, 'Limitations',
      'ACS block-group estimates carry wide margins of error. OpenStreetMap\n'
      'may miss shops and clinics (only 3 grocery stores and 3 clinics or\n'
      'doctors are mapped in 11710), so access shares may be low. Sidewalks\n'
      'are mapped on too few streets to model. Traffic counts date from 2019.\n'
      'Zoning districts are not yet mapped: Maps 13 and 14 use today\'s land\n'
      'use instead, and scenarios are not forecasts.', fs=7.2)

src = [('US Census Bureau', '2020 Census blocks and ZCTA; ACS 2020–2024 5-year\n(via Census Reporter); 2024 TIGER/Line and\ncartographic boundaries'),
       ('Nassau County GIS', 'Parcels_2026_Clean; Nassau_Parks'),
       ('OpenStreetMap contributors', 'Streets, paths, destinations, parking (ODbL);\nretrieved 9 and 22 December 2026'),
       ('MTA', 'LIRR GTFS (GO203_26)'),
       ('NICE Bus', 'GTFS, 16 November 2026 – 9 January 2027'),
       ('NYSDOT', '2019 annual average daily traffic (NYS DEC copy)'),
       ('Nassau County DOH', 'Motor-vehicle fatalities 2018–2023'),
       ('US EPA', 'Smart Location Database v3'),
       ('OpenFreeMap', 'Liberty basemap (web map only)')]
x = COLS[2]; y = 9.1
rule(fig, x, y + 0.1, CW)
fig.text(x / PAGE_W, y / PAGE_H, 'Data sources', fontsize=9, fontweight='bold', va='top'); y -= 0.3
for a, b in src:
    fig.text(x / PAGE_W, y / PAGE_H, a, fontsize=7.2, fontweight='bold', va='top')
    fig.text((x + 1.75) / PAGE_W, y / PAGE_H, b, fontsize=7, va='top', color=C['mute'], linespacing=1.35)
    y -= 0.2 + 0.155 * b.count('\n') + 0.1
block(2, 3.7, 'Reproducing this study',
      'Code, processed data and a log of every transformation are in the\n'
      'project repository (BellmoreCarDependencyAnalysis): download scripts,\n'
      'pipeline steps 10–60, and one layout script per page. Every number on\n'
      'these maps is computed by those scripts from the sources listed here.')
fig.text(X0 / PAGE_W, 0.45 / PAGE_H, CREDIT, fontsize=7.5, fontweight='bold', va='bottom')
fig.text((16.3) / PAGE_W, 0.45 / PAGE_H, CRS_NOTE, fontsize=6, color=C['mute'], va='bottom', ha='right')
fig.savefig('outputs/maps/Map15_Methods_and_Data.pdf'); fig.savefig('outputs/maps/Map15_Methods_and_Data.png', dpi=300)
print('methods page written')

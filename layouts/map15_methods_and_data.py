"""Map 15: Methods and Data. Sources, methods by page, limitations and the definitions used on the pages.
Text page, no map frame. Run from the repository root: python3 layouts/map15_methods_and_data.py
Writes outputs/maps/Map15_Methods_and_Data.pdf and .png (300 dpi)."""
from story import *

S = json.load(open(P + 'fifteen_summary.json'))
SUP = S['supplementary']
DIR = json.load(open(P + 'lirr_bellmore_direction.json'))['westbound']
REPO = 'github.com/Jschne1012/BellmoreCarDependencyAnalysis'

fig = page()
X0 = 0.7
fig.text(X0 / PAGE_W, 10.42 / PAGE_H, series_line(15, kind='Page'), fontsize=7, color=C['accent'], fontweight='bold', va='top')
fig.text(X0 / PAGE_W, 10.17 / PAGE_H, 'Methods and Data', fontsize=26, fontweight='bold', va='top')
fig.text(X0 / PAGE_W, 9.62 / PAGE_H, 'How the maps in this study were made, and what they can and cannot show', fontsize=10.5, va='top')

COLS = [0.7, 6.05, 11.4]; CW = 5.0
def block(col, y, title, body, fs=7.2):
    x = COLS[col]
    rule(fig, x, y + 0.1, CW)
    fig.text(x / PAGE_W, y / PAGE_H, title, fontsize=9, fontweight='bold', va='top')
    fig.text(x / PAGE_W, (y - 0.25) / PAGE_H, body, fontsize=fs, va='top', color=C['ink'], linespacing=1.42)

# ---------- column 1: how ----------
block(0, 9.1, 'Study area and projection',
      'ZIP 11710 is represented by the Census 2020 ZIP Code Tabulation Area\n'
      '(ZCTA) 11710: Bellmore and North Bellmore in the Town of Hempstead,\n'
      'Nassau County. Every distance, buffer and area is measured in NAD83 /\n'
      'New York Long Island (ftUS), EPSG:2263, in US survey feet. Maps 3–14\n'
      'are drawn in the same projection at 1:38,000.')
block(0, 7.8, 'Where people live',
      'Each 2020 Census block\'s residents are placed on its residential parcels\n'
      'by estimated housing units. Resident counts and shares use these\n'
      f'estimates: {S["total"]:,} residents placed on homes (the Census counts\n'
      f'{CENSUS_POP:,}). Map 12 colours parcels only, so its total is 35,113.')
block(0, 6.65, 'Walking and biking',
      'Street networks: OpenStreetMap, retrieved 22 December 2026. Walking\n'
      'excludes parkways, expressways and private ways. Times use the shortest\n'
      'street route from each home (parcel interior point): walking 3 mph,\n'
      'cycling 9.3 mph. A destination type counts as reached if its nearest\n'
      'location, inside or outside 11710, is within 15 minutes.')
block(0, 5.35, 'Transit',
      'Walksheds: land within 164 ft of any street reached within ¼ mile of a\n'
      'bus stop or ½ mile of an LIRR station, including 14 stops just outside\n'
      '11710; one hand edit near Merrick Rd and Argyle Pl. Frequency: GTFS\n'
      'departures on Wed 9, Sat 12 and Sun 13 December 2026; midday is\n'
      '9 am – 3 pm, all routes at a stop combined.')

# ---------- column 2: pages, limitations ----------
block(1, 9.1, 'Pages and what they measure',
      ' 2  Locating Bellmore: places, roads, water, LIRR network\n'
      ' 3  Who Lives Here: 2020 block density; ACS household income\n'
      ' 4  Land Use: property classes, street grid, surface parking\n'
      ' 5  Cars per Household: ACS vehicles (B25044), commute (B08301)\n'
      ' 6  Traffic and Safety: NYSDOT 2019 AADT; fatal crashes 2018–2023\n'
      ' 7  Transit Service: GTFS routes and departures per stop\n'
      ' 8  Walking to Transit: street walksheds vs straight-line circles\n'
      ' 9  Daily Destinations: share reaching each type on foot\n'
      '10  The 15-Minute Walk: types reached per home on foot\n'
      '11  By Bike on Quiet Streets: types reached by low-stress bike\n'
      '12  Where Need Is Greatest: three access gaps per home\n'
      '13  Where Change Fits: commercial land near transit\n'
      '14  What Change Could Add: homes, grocers and pharmacies')
block(1, 6.4, 'Limitations',
      'ACS block-group estimates carry wide margins of error. OpenStreetMap\n'
      'may still miss some shops, cafés and banks; groceries and primary care\n'
      'are filled in from state and federal lists, but clinics without a\n'
      'listed physician may be missing. Sidewalks are mapped on too few\n'
      'streets to model. Traffic counts date from 2019. Zoning districts are\n'
      'not in the data: Maps 13 and 14 use today\'s land use, and their\n'
      'scenarios are not forecasts.')

# ---------- column 3: sources, reproducing ----------
src = [('US Census Bureau', '2020 Census blocks and ZCTA; ACS 2020–2024 5-year\n(via Census Reporter); 2024 TIGER/Line; geocoder'),
       ('Nassau County GIS', 'Parcels_2026_Clean; Nassau_Parks'),
       ('OpenStreetMap contributors', 'Streets, paths, destinations, parking (ODbL);\nretrieved 22 and 28 December 2026'),
       ('NYS Agriculture & Markets', 'Retail Food Stores (data.ny.gov)'),
       ('CMS', 'NPPES NPI Registry, primary-care physicians'),
       ('MTA', 'LIRR GTFS (GO203_26)'),
       ('NICE Bus', 'GTFS, 16 November 2026 – 9 January 2027'),
       ('USGS', 'National Hydrography Dataset: canals and creeks\nTIGER lacks, such as Bellmore Creek'),
       ('NYSDOT', '2019 annual average daily traffic (NYS DEC copy)'),
       ('Nassau County DOH', 'Motor-vehicle fatalities 2018–2023')]
x = COLS[2]; y = 9.1
rule(fig, x, y + 0.1, CW)
fig.text(x / PAGE_W, y / PAGE_H, 'Data sources', fontsize=9, fontweight='bold', va='top'); y -= 0.3
for a, b in src:
    fig.text(x / PAGE_W, y / PAGE_H, a, fontsize=7.2, fontweight='bold', va='top')
    fig.text((x + 1.85) / PAGE_W, y / PAGE_H, b, fontsize=7, va='top', color=C['mute'], linespacing=1.35)
    y -= 0.2 + 0.155 * b.count('\n') + 0.08
block(2, 5.35, 'Reproducing this study',
      'Code, processed data and a log of every transformation are in the\n'
      f'project repository, {REPO}:\n'
      'download scripts, pipeline steps 10–60 and one layout script per page.\n'
      'Every number on these pages is computed by those scripts from the\n'
      'sources listed here.')

# ---------- lower third: definitions ----------
DY = 3.95
rule(fig, X0, DY + 0.1, 15.6, lw=0.9, color=C['ink'])
fig.text(X0 / PAGE_W, DY / PAGE_H, 'Definitions used on these pages', fontsize=11, fontweight='bold', va='top')
DEFS = [
    ('Access gap (Maps 1, 12)', 'A home has a transit gap outside both walksheds; a walking gap\n'
     'if fewer than 4 of the 8 types are within a 15-minute walk; a bike gap\n'
     'if fewer than 4 of 8 are within 15 minutes by low-stress bike.'),
    ('Low-stress street (Map 11)', 'Any street a bike may use except trunk, primary and secondary\n'
     'roads without a bike lane and other main roads posted above 30 mph\n'
     '(untagged tertiary roads taken as 30 mph). Crossing them is allowed.'),
    ('Residents placed on homes', f'Census block population spread over residential parcels by housing\n'
     f'units: {S["total"]:,} in all. Four small blocks with no home parcel (39\n'
     'residents) are placed at the block centre and left off Map 12.'),
    ('Candidate site (Maps 13, 14)', 'A parcel in NYS property class 4xx (commercial), except apartments\n'
     '(411, 413), whose interior point lies inside a walkshed; station tier\n'
     'if inside the ½-mile station walkshed. 340 parcels, 107 acres.'),
    ('Train frequency (Map 7)', f'Trains toward Penn Station, Grand Central or Atlantic Terminal only\n'
     f'(GTFS direction 1): {DIR["wk"]} each weekday, about every {DIR["midday_wait_min"]} minutes at midday.\n'
     'Counting both directions would halve the wait on paper, not for a rider.'),
    ('Supplementary destinations (Maps 9–14)', f'Groceries of 5,000 sq ft or more from NYS licences not already in\n'
     f'OpenStreetMap ({SUP["grocery_added"]} added); primary-care offices from CMS NPPES, one per\n'
     f'address, home offices left out ({SUP["health_added"]} added). Veterinary places excluded.'),
    ('The LIRR viaduct (Maps 4, 8)', 'The Babylon Branch runs on an elevated viaduct through 11710;\n'
     'streets pass under it, so it is not a barrier to walking and no\n'
     'crossing points are mapped.'),
    ('Scenario densities (Map 14)', '15, 30 and 45 homes per acre of candidate land; residents near\n'
     'transit recomputed at an assumed 2 people per new apartment.'),
]
for i, (h, t) in enumerate(DEFS):
    col, row = i % 3, i // 3
    x = COLS[col]; yy = DY - 0.42 - row * 0.92
    fig.text(x / PAGE_W, yy / PAGE_H, h, fontsize=7.6, fontweight='bold', va='top')
    fig.text(x / PAGE_W, (yy - 0.2) / PAGE_H, t, fontsize=6.9, va='top', color='#3b3f45', linespacing=1.38)

fig.text(X0 / PAGE_W, 0.45 / PAGE_H, CREDIT, fontsize=7.5, fontweight='bold', va='bottom')
fig.text((16.3) / PAGE_W, 0.45 / PAGE_H, CRS_NOTE, fontsize=6, color=C['mute'], va='bottom', ha='right')
fig.savefig('outputs/maps/Map15_Methods_and_Data.pdf'); fig.savefig('outputs/maps/Map15_Methods_and_Data.png', dpi=300)
print('methods page written')

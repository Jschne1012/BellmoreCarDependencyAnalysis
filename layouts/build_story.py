"""Render every page of the Bellmore map story (draft 1) in order and join them into one PDF.
Run from the repository root: python3 layouts/build_story.py
Writes outputs/maps/Bellmore_11710_Map_Story_Draft1.pdf (17 x 11 in, 15 pages)."""
import subprocess, sys
from pypdf import PdfWriter, PdfReader

PAGES = [  # (script, output name) in story order
    ('map01_cover', 'Map01_Cover'),
    ('map02_locating_bellmore', 'Map02_Locating_Bellmore'),
    ('map03_who_lives_here', 'Map03_Who_Lives_Here'),
    ('map04_land_use', 'Map04_Land_Use'),
    ('map05_vehicles_and_commute', 'Map05_Vehicles_and_Commute'),
    ('map06_traffic_and_safety', 'Map06_Traffic_and_Safety'),
    ('map07_transit_service', 'Map07_Transit_Service'),
    ('map08_walking_to_transit', 'Map08_Walking_to_Transit'),
    ('map09_daily_destinations', 'Map09_Daily_Destinations'),
    ('map10_fifteen_minute_walk', 'Map10_The_15_Minute_Walk'),
    ('map11_walk_or_bike', 'Map11_Walk_or_Bike'),
    ('map12_where_need_is_greatest', 'Map12_Where_Need_Is_Greatest'),
    ('map13_where_change_fits', 'Map13_Where_Change_Fits'),
    ('map14_what_change_could_add', 'Map14_What_Change_Could_Add'),
    ('map15_methods_and_data', 'Map15_Methods_and_Data'),
]
if '--no-render' not in sys.argv:
    for script, _ in PAGES:
        print('==', script, flush=True)
        subprocess.run([sys.executable, '-W', 'ignore', f'layouts/{script}.py'], check=True, stdout=subprocess.DEVNULL)
w = PdfWriter()
for _, name in PAGES:
    w.add_page(PdfReader(f'outputs/maps/{name}.pdf').pages[0])
w.add_metadata({'/Title': 'Bellmore 11710 Car Dependency Study: Map Story, Draft 1', '/Author': 'Jadon Schneider'})
with open('outputs/maps/Bellmore_11710_Map_Story_Draft1.pdf', 'wb') as f:
    w.write(f)
print('wrote outputs/maps/Bellmore_11710_Map_Story_Draft1.pdf,', len(PAGES), 'pages')

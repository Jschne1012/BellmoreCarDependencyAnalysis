"""Render every page of the Bellmore map story in order and join them into one PDF.
Run from the repository root: python3 layouts/build_story.py
Writes outputs/maps/Bellmore_11710_Map_Story.pdf (17 x 11 in, 15 pages, vector) and
outputs/maps/Bellmore_11710_Map_Story_small.pdf (the same pages as 150 dpi images, under 10 MB, for email)."""
import io, os, subprocess, sys
from PIL import Image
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
    ('map11_by_bike_on_quiet_streets', 'Map11_By_Bike_on_Quiet_Streets'),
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
META = {'/Title': 'Bellmore 11710 Car Dependency Study: Map Story', '/Author': 'Jadon Schneider'}
w.add_metadata(META)
OUT = 'outputs/maps/Bellmore_11710_Map_Story.pdf'
with open(OUT, 'wb') as f:
    w.write(f)
print('wrote', OUT, len(PAGES), 'pages', round(os.path.getsize(OUT) / 1e6, 1), 'MB')

# small copy: each page's 300 dpi PNG resampled to DPI and stored as JPEG, so the file can be emailed
DPI, Q = 150, 80
imgs = []
for _, name in PAGES:
    im = Image.open(f'outputs/maps/{name}.png').convert('RGB')
    im = im.resize((round(17 * DPI), round(11 * DPI)), Image.LANCZOS)
    b = io.BytesIO(); im.save(b, 'JPEG', quality=Q, optimize=True); imgs.append(Image.open(io.BytesIO(b.getvalue())))
SMALL = 'outputs/maps/Bellmore_11710_Map_Story_small.pdf'
imgs[0].save(SMALL, 'PDF', resolution=DPI, save_all=True, append_images=imgs[1:], title=META['/Title'], author=META['/Author'])
print('wrote', SMALL, round(os.path.getsize(SMALL) / 1e6, 1), 'MB')

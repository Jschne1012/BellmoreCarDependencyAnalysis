"""Build a temporary drag-and-drop label editor for a static layout.
1. python3 layouts/map02_vehicles_and_commute.py --workspace   (writes build/label_editor/map02_*)
2. python3 tools/label_editor/build_editor.py map02            (writes build/label_editor/map02_editor.html)
Open the page, drag labels, copy the JSON it shows, and save it as the override file the page names
(for Map 2: data/manual/map02_label_positions.json). Then re-run the layout script."""
import sys, json, base64, io, os
from PIL import Image

key = sys.argv[1] if len(sys.argv) > 1 else 'map02'
d = json.load(open(f'build/label_editor/{key}_labels.json'))
im = Image.open(f'build/label_editor/{key}_frame.png').convert('RGB')
buf = io.BytesIO(); im.save(buf, 'JPEG', quality=86, optimize=True)
img64 = base64.b64encode(buf.getvalue()).decode()
tpl = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'editor_template.html')).read()
html = (tpl.replace('__TITLE__', d['map'] + ' · label editor')
           .replace('__IMG__', 'data:image/jpeg;base64,' + img64)
           .replace('__DATA__', json.dumps(dict(key=key, map=d['map'], frame_in=d['frame_in'], extent=d['extent'],
                                                override_file=d['override_file'], labels=d['labels']))))
out = f'build/label_editor/{key}_editor.html'
open(out, 'w').write(html)
print(out, f'{len(html) / 1e6:.2f} MB', len(d['labels']), 'labels')

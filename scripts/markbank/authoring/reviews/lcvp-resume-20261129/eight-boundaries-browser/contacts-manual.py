from pathlib import Path
from PIL import Image, ImageDraw, ImageStat
import json
import math
import argparse

parser = argparse.ArgumentParser()
parser.add_argument('--source', default='tmp/lcvp-release-review/eight-boundaries-browser-manual')
source = Path(parser.parse_args().source)
out = source / 'contacts'
out.mkdir(exist_ok=True)
data = json.loads((source / 'results.json').read_text())
assert len(data['results']) == 4 * len(data['selected'])
assert all(r['ok'] for r in data['results']) and not data['errors']
captured = []
groups = []
for theme in ['light', 'dark']:
    for kind in ['question', 'answer']:
        rows = [r for r in data['results'] if r['width'] == 390 and r['theme'] == theme]
        groups.append((f'phone-{theme}-{kind}', rows, 4, 2, 390, 844, kind))
    rows = [r for r in data['results'] if r['width'] == 1440 and r['theme'] == theme and r['changedCard']]
    for kind in ['question', 'answer']:
        groups.append((f'changed-desktop-{theme}-{kind}', rows, 4, 2, 720, 450, kind))
rows = [r for r in data['results'] if r['width'] == 390 and r['theme'] == 'light' and r['id'] in ['lcvp-2016-cl-b2a', 'lcvp-2021-cl-a6i', 'lcvp-2025-cl-b3ii-2']]
groups.append(('original-sources', rows, 3, 1, 390, 844, 'source'))
for row in data['results']:
    for kind in ['question', 'answer']:
        file = source / f"{row['id']}-{row['width']}-{row['theme']}-{kind}.jpg"
        with Image.open(file) as im:
            variation = ImageStat.Stat(im.convert('L')).stddev[0]
        assert variation > 5, str(file)
        captured.append({'file': file.name, 'luminanceStdDev': round(variation, 2)})
manifest = []
for name, rows, cols, nrows, width, height, kind in groups:
    for start in range(0, len(rows), cols * nrows):
        selected = rows[start:start + cols * nrows]
        sheet = Image.new('RGB', (cols * width, math.ceil(len(selected) / cols) * (height + 24)), '#eee')
        draw = ImageDraw.Draw(sheet)
        files = []
        for index, row in enumerate(selected):
            file = source / f"{row['id']}-{row['width']}-{row['theme']}-{kind}.jpg"
            with Image.open(file) as im:
                x, y = index % cols * width, index // cols * (height + 24)
                draw.text((x + 3, y + 3), row['id'], fill='black')
                sheet.paste(im.resize((width, height)), (x, y + 24))
            files.append(file.name)
        target = out / f'{name}-{start // (cols * nrows) + 1:02d}.jpg'
        sheet.save(target, quality=85)
        manifest.append({'file': target.name, 'captures': files})
(source / 'capture-validation.json').write_text(json.dumps({'capturesChecked': len(captured), 'blankCaptures': 0, 'minimumVariation': min(x['luminanceStdDev'] for x in captured), 'limits': 'Pixel variation rejects blank frames; manual inspection remains separate.'}, indent=2) + '\n')
(out / 'manifest.json').write_text(json.dumps(manifest, indent=2) + '\n')
print(json.dumps({'contacts': len(manifest), 'scenarios': len(data['results']), 'sampledCards': len(data['selected'])}))

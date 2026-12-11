#!/usr/bin/env python3
"""Make a bounded, lossless review pack on the runner; retain raw captures separately."""
import argparse
import hashlib
import json
import pathlib
import shutil

from PIL import Image, ImageDraw, ImageFont

p = argparse.ArgumentParser(description=__doc__)
p.add_argument('--captures', type=pathlib.Path, required=True)
p.add_argument('--output', type=pathlib.Path, required=True)
a = p.parse_args()
assert not a.output.exists()
a.output.mkdir(parents=True)
sha = lambda b: hashlib.sha256(b).hexdigest()
results_bytes = (a.captures / 'results.json').read_bytes()
results = json.loads(results_bytes)
assert len(results['results']) == results['batch']['expectedCases'] and not results['errors'] and not results['writes']
batch = results['batch']
selected = results['integration']['scaleChangedCardIds'][batch['index'] * 4:(batch['index'] + 1) * 4]
assert batch['cardIds'] == selected and batch['expectedCases'] == len(selected) * 2
assert len(set(selected)) == len(selected) and 1 <= len(selected) <= 4
assert {(r['card'], r['flow']) for r in results['results']} == {
    (card, flow) for card in batch['cardIds'] for flow in ['normal', 'study']}
width = batch['width']
assert width in [390, 1280]
assert all(r['width'] == width and r['theme'] == batch['theme'] for r in results['results'])
unique, aliases = {}, []
for item in results['images']:
    file = pathlib.Path(item['file'])
    assert file.name == item['file'] and file.suffix == '.png'
    body = (a.captures / file).read_bytes()
    assert len(body) == item['bytes'] and sha(body) == item['sha256']
    if item['sha256'] in unique:
        aliases.append({**item, 'identicalTo': unique[item['sha256']]['file']})
        continue
    with Image.open(a.captures / file) as im:
        assert im.width == width
        rgba = im.convert('RGBA')
        assert rgba.getchannel('A').getextrema() == (255, 255), 'Preserve every source pixel'
        rgb = im.convert('RGB')
        pixel_sha = sha(rgb.tobytes())
        height = im.height
    unique[item['sha256']] = {**item, 'width': width, 'height': height,
                            'rgbPixelSha256': pixel_sha,
                            'kind': 'source' if 'settled-source' in item['file'] else 'card'}
font = ImageFont.load_default(size=13)
sheets = []
(a.output / 'sheets').mkdir()
for kind in ['card', 'source']:
    items = sorted((i for i in unique.values() if i['kind'] == kind), key=lambda i: i['file'])
    columns = 4 if width == 390 else 2
    count = columns * 2
    for offset in range(0, len(items), count):
        group = items[offset:offset + count]
        height = max(i['height'] for i in group)
        header = 62
        rows = (len(group) + columns - 1) // columns
        canvas = Image.new('RGB', (columns * width, rows * (height + header)), '#e5e5e5')
        draw = ImageDraw.Draw(canvas)
        placements = []
        for index, item in enumerate(group):
            x, y = index % columns * width, index // columns * (height + header)
            label = item['file']
            line_size = max(38, width // 8)
            assert len(label) <= line_size * 3
            for line, at in enumerate(range(0, len(label), line_size)):
                draw.text((x + 5, y + 3 + line * 17), label[at:at + line_size], font=font, fill='black')
            with Image.open(a.captures / item['file']) as image:
                canvas.paste(image.convert('RGB'), (x, y + header))
            placements.append({**item, 'x': x, 'y': y + header, 'scale': 1})
        file = f'sheets/{kind}-{offset // count:03}.png'
        canvas.save(a.output / file)
        with Image.open(a.output / file) as saved:
            for item in placements:
                rect = (item['x'], item['y'], item['x'] + item['width'], item['y'] + item['height'])
                assert sha(saved.crop(rect).convert('RGB').tobytes()) == item['rgbPixelSha256']
        sheets.append({'file': file, 'sha256': sha((a.output / file).read_bytes()),
                       'bytes': (a.output / file).stat().st_size, 'images': placements,
                       'nativePixelsNoScaling': True, 'actuallyViewed': False})
shutil.copyfile(a.captures / 'results.json', a.output / 'results.json')
manifest = {'status': 'PREPARED_NOT_ACTUALLY_INSPECTED', 'batch': batch,
            'canonicalHead': results['integration']['canonicalHead'],
            'integrationSha256': sha(json.dumps(results['integration'], sort_keys=True).encode()),
            'resultsSha256': sha(results_bytes), 'rawImages': len(results['images']),
            'distinctImages': len(unique), 'exactDuplicates': aliases, 'sheets': sheets,
            'rawCaptureArtifactRetainedSeparately': True,
            'losslessSheetPixelComparisonPassed': True,
            'limits': 'All native sheets still require actual visual review. Only byte-identical captures are deduplicated. No resize, crop or lossy compression.'}
(a.output / 'visual-manifest.json').write_text(json.dumps(manifest, indent=2) + '\n')
total = sum(f.stat().st_size for f in a.output.rglob('*') if f.is_file())
assert total < 64 * 1024**2, 'Split an oversized review pack; do not download raw gigabytes'
print(json.dumps({'batch': batch, 'raw': len(results['images']), 'distinct': len(unique),
                  'nativeSheets': len(sheets), 'reviewBytes': total}))

"""Make lossless native-pixel review sheets; retain every original capture remotely."""
import argparse
import hashlib
import json
import pathlib
import re
import shutil
from PIL import Image, ImageDraw, ImageFont

p = argparse.ArgumentParser(description=__doc__)
p.add_argument('--captures', type=pathlib.Path, required=True)
p.add_argument('--output', type=pathlib.Path, required=True)
a = p.parse_args()
assert not a.output.exists()
a.output.mkdir(parents=True)
sha = lambda raw: hashlib.sha256(raw).hexdigest()
review_bytes = (a.captures / 'review.json').read_bytes()
review = json.loads(review_bytes)
batch = review['batch']
assert not review['errors'] and not review['writes']
assert len(review['results']) == batch['expectedCases'] == 16
ids = batch['cardIds']
assert len(ids) == len(set(ids)) == 4
assert {(r['cardId'], r['viewport']['width'], r['theme']) for r in review['results']} == {
    (card, width, theme) for card in ids for width in [390, 1280] for theme in ['light', 'dark']
}
unique, aliases = {}, []
for item in review['captures']:
    file = pathlib.Path(item['file'])
    assert file.name == item['file'] and file.suffix == '.png'
    raw = (a.captures / file).read_bytes()
    assert len(raw) == item['bytes'] and sha(raw) == item['sha256']
    match = re.search(r'-(390|1280)-(light|dark)-', file.name)
    assert match, file
    width, theme = int(match[1]), match[2]
    if item['sha256'] in unique:
        aliases.append({**item, 'identicalTo': unique[item['sha256']]['file']})
        continue
    with Image.open(a.captures / file) as image:
        assert image.width == width
        assert image.convert('RGBA').getchannel('A').getextrema() == (255, 255)
        pixel_sha = sha(image.convert('RGB').tobytes())
        height = image.height
    unique[item['sha256']] = {**item, 'width': width, 'height': height, 'theme': theme,
                            'rgbPixelSha256': pixel_sha, 'kind': 'reader' if '-reader-' in file.name else 'card'}
font = ImageFont.load_default(size=13)
sheets = []
(a.output / 'sheets').mkdir()
for width in [390, 1280]:
    for theme in ['light', 'dark']:
        for kind in ['card', 'reader']:
            items = sorted((i for i in unique.values() if (i['width'], i['theme'], i['kind']) == (width, theme, kind)), key=lambda i: i['file'])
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
                file = f'sheets/{width}-{theme}-{kind}-{offset // count:03}.png'
                canvas.save(a.output / file)
                with Image.open(a.output / file) as saved:
                    for item in placements:
                        rect = (item['x'], item['y'], item['x'] + item['width'], item['y'] + item['height'])
                        assert sha(saved.crop(rect).convert('RGB').tobytes()) == item['rgbPixelSha256']
                sheets.append({'file': file, 'sha256': sha((a.output / file).read_bytes()),
                               'bytes': (a.output / file).stat().st_size, 'images': placements,
                               'nativePixelsNoScaling': True, 'actuallyViewed': False})
shutil.copyfile(a.captures / 'review.json', a.output / 'review.json')
for name in ['review-cases.json', 'original-pdfs.json']:
    shutil.copyfile(a.captures / name, a.output / name)
manifest = {'status': 'PREPARED_NOT_ACTUALLY_INSPECTED', 'batch': batch,
            'canonicalHead': review['manifest']['sourceHead'], 'qaHead': review['manifest']['qaHead'],
            'reviewSha256': sha(review_bytes), 'rawImages': len(review['captures']),
            'distinctImages': len(unique), 'exactDuplicates': aliases, 'sheets': sheets,
            'rawCaptureArtifactRetainedSeparately': True, 'losslessSheetPixelComparisonPassed': True,
            'limits': 'All native sheets require actual visual review. Only byte-identical captures are deduplicated. No resizing, cropping or lossy compression.'}
(a.output / 'visual-manifest.json').write_text(json.dumps(manifest, indent=2) + '\n')
total = sum(f.stat().st_size for f in a.output.rglob('*') if f.is_file())
assert total < 64 * 1024**2, 'Split an oversized pack; never download raw gigabytes'
print(json.dumps({'batch': batch['index'], 'raw': len(review['captures']), 'distinct': len(unique),
                  'nativeSheets': len(sheets), 'reviewBytes': total}))

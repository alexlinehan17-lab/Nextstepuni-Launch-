#!/usr/bin/env python3
"""Remote-only source crops and lossless native-size inspection sheets."""
import datetime
import hashlib
import json
import os
import pathlib
import sys

import fitz
from PIL import Image, ImageDraw, ImageFont

assert os.environ.get('GITHUB_ACTIONS') == 'true', 'Keep source renders on the runner'
here = pathlib.Path(__file__).resolve().parent
out = pathlib.Path(sys.argv[1]).resolve()
out.mkdir(parents=True, exist_ok=True)
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
prepared = here / 'ordinary-art-philosophy-source-regions-prepared.json'
regions = json.loads(prepared.read_text())
contracts = here / 'ordinary-art-philosophy-source-contracts.json'
assert sha(contracts) == regions['sourceContractSha256']
sources = json.loads((here / 'ordinary-general-guidance.json').read_text())['sources']
docs = {}
pdf_hashes = {}
for source in sources:
    kind = 'paper' if '/exampapers/' in source['path'] else 'scheme'
    prefix = 'exampapers' if kind == 'paper' else 'markingschemes'
    path = here / (prefix + '-LC008GLP000EV.pdf')
    assert sha(path) == source['sha256']
    docs[kind] = fitz.open(path)
    pdf_hashes[kind] = source['sha256']

paper_x=here/'exampapers-LC008GLP004EV.pdf'
assert sha(paper_x)==regions['paperX']['sha256']
docs['paperX']=fitz.open(paper_x)
pdf_hashes['paperX']=sha(paper_x)

all_regions = [region for task in regions['tasks'] for kind in ['paper', 'scheme', 'paperX'] for region in task[kind]] + regions['generalScheme']
assert len(all_regions) == 123
unique, images = {}, []
for entry in all_regions:
    r = entry['region']
    key = json.dumps([entry['kind'], r], sort_keys=True)
    if key in unique:
        images[unique[key]]['usages'].append(entry['label'])
        continue
    index = len(images)
    unique[key] = index
    page = docs[entry['kind']][r['p']-1]
    box = fitz.Rect(r['x0']*page.rect.width, r['y0']*page.rect.height,
                    r['x1']*page.rect.width, r['y1']*page.rect.height)
    file = f'crop-{index:03d}.png'
    pix = page.get_pixmap(matrix=fitz.Matrix(2, 2), clip=box, alpha=False)
    pix.save(out/file)
    images.append({'file': file, 'sha256': sha(out/file), 'width': pix.width, 'height': pix.height,
                   'pdfSha256': pdf_hashes[entry['kind']], 'kind': entry['kind'], 'region': r,
                   'usages': [entry['label']], 'expectedText': entry['expectedText'],
                   'actuallyViewed': False})

font = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 20)
sheets, pending, height = [], [], 20


def write_sheet(entries):
    number = len(sheets)
    width = max(item['width'] for item in entries) + 40
    canvas = Image.new('RGB', (width, 20 + sum(item['height']+65 for item in entries)), 'white')
    draw = ImageDraw.Draw(canvas)
    y = 20
    placements = []
    for entry in entries:
        label = f"{entry['file']} | {entry['usages'][0]} | PDF page {entry['region']['p']}"
        draw.text((20, y), label, fill='black', font=font)
        y += 35
        with Image.open(out/entry['file']) as image:
            canvas.paste(image, (20, y))
        placements.append({'file': entry['file'], 'sha256': entry['sha256'],
                           'x': 20, 'y': y, 'width': entry['width'], 'height': entry['height'], 'scale': 1})
        y += entry['height'] + 30
    file = f'sheet-{number:03d}.png'
    canvas.save(out/file)
    sheets.append({'file': file, 'sha256': sha(out/file), 'images': placements, 'actuallyViewed': False})


for entry in images:
    if pending and height + entry['height'] + 65 > 2700:
        write_sheet(pending)
        pending, height = [], 20
    pending.append(entry)
    height += entry['height'] + 65
if pending:
    write_sheet(pending)
assert {item['file'] for sheet in sheets for item in sheet['images']} == {item['file'] for item in images}
png_bytes = sum(p.stat().st_size for p in out.glob('*.png'))
assert png_bytes < 30*1024**2, 'Keep this review artifact below30MiB'
manifest = {'at': datetime.datetime.now(datetime.timezone.utc).isoformat(), 'head': os.environ['GITHUB_SHA'],
            'status': 'RENDERED_SOURCE_CROPS_NOT_YET_ACTUALLY_INSPECTED', 'sourceRegionsSha256': sha(prepared),
            'sourceContractsSha256': sha(contracts), 'rendererSha256': sha(pathlib.Path(__file__)),
            'regionReferences': len(all_regions), 'uniqueImages': len(images), 'nativeScale': 2,
            'images': images, 'sheets': sheets, 'totalPngBytes': png_bytes,
            'limits': 'Original-source regions only, not current app/UI or card acceptance. No image resized on a sheet.'}
(out/'crop-manifest.json').write_text(json.dumps(manifest, ensure_ascii=False, indent=2)+'\n')
print(json.dumps({key: value for key, value in manifest.items() if key not in ['images', 'sheets']}))

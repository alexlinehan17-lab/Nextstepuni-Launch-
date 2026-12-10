#!/usr/bin/env python3
"""Remove six actually observed preceding-line fragments from original PDF crops."""
import copy
import datetime
import hashlib
import json
import pathlib
import shutil

import fitz

root = pathlib.Path(__file__).resolve().parent
output = root / 'run-48601446012'
assert shutil.disk_usage(root).free > 4_050_000_000
pdf = pathlib.Path('/Users/alexlinehan/Documents/Nextstepuni-Classical-Studies-20261130/paper-trail-corpus/exampapers/2012/LC008ALP000EV.pdf')
assert hashlib.sha256(pdf.read_bytes()).hexdigest() == 'e46a9384a817c928f4ed7ab6b5beb1ab49da937a5632d5dcd129980716335b55'
doc = fitz.open(pdf)
original = root / 'higher-art-philosophy-source-regions-prepared.json'
regions = json.loads(original.read_text())
manifest = json.loads((output / 'crop-manifest.json').read_text())
targets = {'t10ic-question': 'crop-062.png', 't10iib-question': 'crop-068.png',
           't10iic-question': 'crop-070.png', 't10iiib-question': 'crop-078.png',
           't10ivb-question': 'crop-084.png', 't10ivc-question': 'crop-086.png'}
corrections = []
for task in regions['tasks']:
    for region in task['paper']:
        label = region['label']
        if label not in targets:
            continue
        before = copy.deepcopy(region['region'])
        page = doc[before['p'] - 1]
        after = copy.deepcopy(before)
        after['y0'] += 1.5 / page.rect.height
        rect = fitz.Rect(after['x0'] * page.rect.width, after['y0'] * page.rect.height,
                         after['x1'] * page.rect.width, after['y1'] * page.rect.height)
        file = output / ('corrected-' + label + '.png')
        assert not file.exists(), 'Preserve the previous crop correction'
        page.get_pixmap(matrix=fitz.Matrix(2, 2), clip=rect, alpha=False).save(file)
        assert file.stat().st_size < 200_000
        old_image = next(i for i in manifest['images'] if i['file'] == targets[label])
        correction = {'label': label, 'kind': 'paper', 'originalFile': targets[label],
                      'originalSha256': old_image['sha256'], 'originalRegion': before,
                      'correctedRegion': after, 'trimTopPdfPoints': 1.5,
                      'file': file.name, 'sha256': hashlib.sha256(file.read_bytes()).hexdigest(),
                      'reason': 'Actual source-sheet inspection found tiny preceding-line fragments at the top edge; trim only the original padding.',
                      'actuallyViewed': False}
        corrections.append(correction)
        region['region'] = after
        region['actuallyViewedAsCrop'] = False
        region['cropCorrection'] = correction
assert len(corrections) == 6
regions.update(at=datetime.datetime.now(datetime.timezone.utc).isoformat(),
               status='SIX_SOURCE_CROP_CORRECTIONS_AWAIT_ACTUAL_REVIEW',
               initialRegionsSha256=hashlib.sha256(original.read_bytes()).hexdigest(),
               corrections=corrections)
dest = root / 'higher-art-philosophy-source-regions-corrected.json'
assert not dest.exists()
dest.write_text(json.dumps(regions, ensure_ascii=False, indent=2) + '\n')
print(json.dumps(corrections, indent=2))

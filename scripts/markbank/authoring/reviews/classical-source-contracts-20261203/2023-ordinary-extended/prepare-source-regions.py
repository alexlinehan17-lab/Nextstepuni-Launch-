#!/usr/bin/env python3
"""Pin and render the original regions for the remaining 2023 extended responses."""
import hashlib
import json
import shutil
from datetime import datetime, timezone
from pathlib import Path

import fitz

ROOT = Path('/Users/alexlinehan/Documents/Nextstepuni-Classical-Studies-20261130')
SOURCE = ROOT / 'scripts/markbank/authoring/reviews/classical-studies-20261130/2023-ol'
OUT = Path(__file__).resolve().parent
PAGES = {'paper': [], 'scheme': [], 'illustrations': []}


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    assert shutil.disk_usage(OUT).free >= 8 * 1024**3, 'Free disk below shared guard'
    sources = json.loads((SOURCE / 'sources.json').read_text())
    records = []
    regions = json.loads((OUT / 'regions-spec.json').read_text())
    for source in sources:
        path = ROOT / source['path']
        assert sha(path) == source['sha256'], path
        with fitz.open(path) as doc:
            assert len(doc) == source['pdfPages']
            for number in PAGES[source['role']]:
                target = OUT / f"{source['role']}-{number:02d}.png"
                doc[number - 1].get_pixmap(matrix=fitz.Matrix(1.7, 1.7), alpha=False).save(target)
                records.append({'role': source['role'], 'pdfPage': number,
                                'sourcePath': str(path), 'sourceSha256': source['sha256'],
                                'imagePath': str(target), 'imageSha256': sha(target),
                                'visuallyChecked': False})
            for item in regions:
                if item['role'] != source['role']:
                    continue
                page = doc[item['pdfPage'] - 1]
                def clip(rect):
                    return fitz.Rect(*(value * (page.rect.width if i % 2 == 0 else page.rect.height)
                                       for i, value in enumerate(rect)))
                target = OUT / (item['key'] + '.png')
                page.get_pixmap(matrix=fitz.Matrix(2, 2), clip=clip(item['region']), alpha=False).save(target)
                item.update(sourcePath=str(path), sourceSha256=source['sha256'],
                            imagePath=str(target), imageSha256=sha(target), visuallyChecked=False,
                            text=page.get_text(clip=clip(item.get('textRegion', item['region']))))
    receipt = {'at': datetime.now(timezone.utc).isoformat(),
               'status': 'Original source preparation only; no authored cards or visual acceptance',
               'sourceRecords': sources, 'pages': records}
    (OUT / 'source-pages.json').write_text(json.dumps(receipt, indent=2) + '\n')
    (OUT / 'regions.json').write_text(json.dumps(regions, indent=2) + '\n')
    print(json.dumps({'renderedOriginalPages': len(records), 'receipt': str(OUT / 'source-pages.json')}))


if __name__ == '__main__':
    main()

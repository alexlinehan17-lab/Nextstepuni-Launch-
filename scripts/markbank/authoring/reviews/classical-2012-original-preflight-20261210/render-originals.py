#!/usr/bin/env python3
"""Render exact original PDFs for first source review, before any card/map lookup."""
import datetime
import hashlib
import json
import os
import pathlib
import subprocess
import sys

here = pathlib.Path(__file__).resolve().parent
out = pathlib.Path(sys.argv[1]).resolve()
out.mkdir(parents=True, exist_ok=True)
manifest = json.loads((here / 'source-manifest.json').read_text())
records = []
for original in manifest['originals']:
    pdf = here / original['file']
    assert hashlib.sha256(pdf.read_bytes()).hexdigest() == original['sha256']
    folder = out / pdf.stem
    folder.mkdir()
    subprocess.run(['pdftoppm', '-r', '144', '-png', str(pdf), str(folder / 'page')], check=True)
    subprocess.run(['pdftotext', '-layout', str(pdf), str(folder / 'text.txt')], check=True)
    pages = sorted(folder.glob('page-*.png'), key=lambda p: int(p.stem.split('-')[-1]))
    assert len(pages) == original['pages']
    for number, page in enumerate(pages, 1):
        records.append({'document': original['file'], 'pdfSha256': original['sha256'],
                        'page': number, 'image': str(page.relative_to(out)),
                        'sha256': hashlib.sha256(page.read_bytes()).hexdigest(),
                        'actuallyViewed': False})
    assert hashlib.sha256(pdf.read_bytes()).hexdigest() == original['sha256']
report = {
    'at': datetime.datetime.now(datetime.timezone.utc).isoformat(),
    'head': os.environ['GITHUB_SHA'],
    'status': 'RENDERED_ORIGINALS_AWAITING_ACTUAL_SOURCE_REVIEW',
    'dpi': 144, 'documents': len(manifest['originals']), 'pages': len(records),
    'sourceManifestSha256': hashlib.sha256((here / 'source-manifest.json').read_bytes()).hexdigest(),
    'images': records,
}
(out / 'render-manifest.json').write_text(json.dumps(report, indent=2) + '\n')
print(json.dumps({key: value for key, value in report.items() if key != 'images'}))

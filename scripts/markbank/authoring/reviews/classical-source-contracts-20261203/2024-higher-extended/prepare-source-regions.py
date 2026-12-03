#!/usr/bin/env python3
"""Render exact SEC source regions; no runtime authoring or source alteration."""
import hashlib
import json
import shutil
from pathlib import Path
import fitz

OUT = Path(__file__).resolve().parent
SPECS = [('q11b-quotation', 'paper', 14, [0.09, 0.138, 0.91, 0.23]), ('q11b-question', 'paper', 15, [0.09, 0.065, 0.92, 0.335]), ('optional-allocation', 'paper', 20, [0.09, 0.065, 0.92, 0.09]), ('q12-question', 'paper', 20, [0.09, 0.098, 0.92, 0.154]), ('q13-question', 'paper', 20, [0.09, 0.181, 0.92, 0.232]), ('q14-question', 'paper', 20, [0.09, 0.259, 0.92, 0.356]), ('q15-question', 'paper', 20, [0.09, 0.385, 0.92, 0.438]), ('q16-question', 'paper', 20, [0.09, 0.467, 0.92, 0.635]), ('allocation-conditions', 'scheme', 13, [0.075, 0.08, 0.91, 0.347]), ('development', 'scheme', 13, [0.075, 0.357, 0.91, 0.636]), ('quality', 'scheme', 13, [0.075, 0.655, 0.91, 0.925]), ('unit-example', 'scheme', 14, [0.09, 0.095, 0.9, 0.515]), ('combined-descriptors', 'scheme', 15, [0.06, 0.08, 0.94, 0.775]), ('zero-annotation', 'scheme', 3, [0.25, 0.35, 0.89, 0.38])]

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def main():
    assert shutil.disk_usage(OUT).free >= 8 * 1024**3
    sources = json.loads((OUT / 'source-inputs.json').read_text())
    docs = {}
    for source in sources:
        assert sha(Path(source['path'])) == source['sha256']
        docs[source['kind']] = (fitz.open(source['path']), source)
    rows = []
    for key, role, number, rect in SPECS:
        doc, source = docs[role]
        page = doc[number - 1]
        clip = fitz.Rect(*(v * (page.rect.width if i % 2 == 0 else page.rect.height)
                           for i, v in enumerate(rect)))
        target = OUT / (key + '.png')
        page.get_pixmap(matrix=fitz.Matrix(2, 2), clip=clip, alpha=False).save(target)
        rows.append(dict(key=key, role=role, pdfPage=number, region=rect,
                         sourcePath=source['path'], sourceSha256=source['sha256'],
                         imagePath=str(target), imageSha256=sha(target),
                         text=page.get_text(clip=clip), actuallyInspected=False))
    (OUT / 'regions.json').write_text(json.dumps(rows, indent=2) + '\n')
    print(f'Rendered {len(rows)} exact source regions; visual inspection pending.')

if __name__ == '__main__':
    main()

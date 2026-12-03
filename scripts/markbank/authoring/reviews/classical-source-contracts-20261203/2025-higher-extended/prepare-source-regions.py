#!/usr/bin/env python3
"""Render exact SEC source regions; no runtime authoring or source alteration."""
import hashlib
import json
import shutil
from pathlib import Path
import fitz

OUT = Path(__file__).resolve().parent
SPECS = [('q11b-quotation', 'paper', 16, [0.09, 0.14, 0.92, 0.492]), ('q11b-question', 'paper', 18, [0.09, 0.065, 0.92, 0.314]), ('optional-allocation', 'paper', 23, [0.09, 0.065, 0.92, 0.088]), ('q12-question', 'paper', 23, [0.09, 0.097, 0.92, 0.23]), ('q13-question', 'paper', 23, [0.09, 0.253, 0.92, 0.295]), ('q14-question', 'paper', 23, [0.09, 0.315, 0.92, 0.37]), ('q15-question', 'paper', 23, [0.09, 0.395, 0.92, 0.449]), ('q16-question', 'paper', 23, [0.09, 0.474, 0.92, 0.581]), ('allocation-conditions', 'scheme', 11, [0.09, 0.132, 0.95, 0.387]), ('development', 'scheme', 11, [0.09, 0.392, 0.96, 0.658]), ('quality', 'scheme', 11, [0.09, 0.683, 0.95, 0.929]), ('unit-example', 'scheme', 12, [0.06, 0.132, 0.95, 0.358]), ('combined-descriptors', 'scheme', 12, [0.06, 0.367, 0.95, 0.868]), ('zero-annotation', 'scheme', 3, [0.25, 0.354, 0.91, 0.407])]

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

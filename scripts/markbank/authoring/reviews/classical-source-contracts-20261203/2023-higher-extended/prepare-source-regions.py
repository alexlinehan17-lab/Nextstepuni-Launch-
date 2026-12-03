#!/usr/bin/env python3
"""Render exact SEC source regions; no runtime authoring or source alteration."""
import hashlib
import json
import shutil
from pathlib import Path
import fitz

OUT = Path(__file__).resolve().parent
SPECS = [
    ('q11b-quotation', 'paper', 14, [.09, .138, .91, .23]),
    ('q11b-question', 'paper', 15, [.09, .065, .92, .335]),
    ('optional-allocation', 'paper', 20, [.09, .065, .92, .09]),
    ('q12-question', 'paper', 20, [.09, .098, .92, .163]),
    ('q13-question', 'paper', 20, [.09, .194, .92, .259]),
    ('q14-question', 'paper', 20, [.09, .289, .92, .386]),
    ('q15-question', 'paper', 20, [.09, .417, .92, .482]),
    ('q16-question', 'paper', 20, [.09, .512, .92, .644]),
    ('allocation-conditions', 'scheme', 13, [.075, .08, .90, .355]),
    ('development', 'scheme', 13, [.075, .357, .90, .64]),
    ('quality', 'scheme', 13, [.075, .655, .90, .927]),
    ('unit-example', 'scheme', 14, [.075, .08, .94, .515]),
    ('combined-descriptors', 'scheme', 15, [.035, .08, .94, .78]),
    ('zero-annotation', 'scheme', 3, [.25, .35, .89, .38]),
]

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

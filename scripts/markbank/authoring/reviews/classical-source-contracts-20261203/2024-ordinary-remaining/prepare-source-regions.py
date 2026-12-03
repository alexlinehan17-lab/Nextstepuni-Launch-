#!/usr/bin/env python3
"""Render exact SEC source regions; no runtime authoring or source alteration."""
import hashlib
import json
import shutil
from pathlib import Path
import fitz

OUT = Path(__file__).resolve().parent
SPECS = [('q10a-question', 'paper', 14, [0.09, 0.09, 0.92, 0.2]), ('q10b-instruction', 'paper', 14, [0.09, 0.52, 0.92, 0.56]), ('alexander-1', 'paper', 14, [0.1, 0.56, 0.25, 0.585]), ('alexander-2', 'paper', 14, [0.1, 0.715, 0.25, 0.74]), ('caesar-1', 'paper', 15, [0.1, 0.07, 0.25, 0.095]), ('caesar-2', 'paper', 15, [0.1, 0.225, 0.25, 0.25]), ('q13-question', 'paper', 21, [0.09, 0.205, 0.92, 0.311]), ('q10a-guidance', 'scheme', 9, [0.135, 0.375, 0.9, 0.497]), ('q10b-guidance', 'scheme', 9, [0.135, 0.497, 0.9, 0.555]), ('allocation-conditions', 'scheme', 11, [0.09, 0.105, 0.91, 0.391]), ('development', 'scheme', 11, [0.09, 0.42, 0.9, 0.636]), ('quality', 'scheme', 11, [0.09, 0.636, 0.9, 0.833]), ('combined-descriptors', 'scheme', 12, [0.045, 0.107, 0.91, 0.535]), ('zero-annotation', 'scheme', 3, [0.25, 0.35, 0.89, 0.38])]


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

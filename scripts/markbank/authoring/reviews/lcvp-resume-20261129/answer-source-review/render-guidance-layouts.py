"""Render the remaining non-linear scheme excerpts through heavy.sh."""
from pathlib import Path
import hashlib
import json
import sys
import fitz

P = Path(__file__).resolve().parent
O = P / 'guidance-layouts'
O.mkdir(exist_ok=True)
manifest = json.loads((P.parent / 'ledger-source-census/original-pdf-hashes.json').read_text())
extra_note = '--2023-note' in sys.argv
records = json.loads((O / 'sources.json').read_text()) if extra_note else []
selected = [(2023, [9])] if extra_note else [(2024, [10]), (2015, [9]), (2014, [14]), (2013, [6, 7]), (2011, [21])]
for year, pages in selected:
    rel = f'paper-trail-corpus/markingschemes/{year}/LC462CLP000EV.pdf'
    source = Path(manifest[rel]['verifiedLocalPath'])
    digest = hashlib.sha256(source.read_bytes()).hexdigest()
    assert digest == manifest[rel]['sha256']
    with fitz.open(source) as document:
        for page_number in pages:
            page = document[page_number - 1]
            name = f'{year}-scheme-page-{page_number}'
            page.get_pixmap(matrix=fitz.Matrix(1.5, 1.5), alpha=False).save(O / (name + '.png'))
            (O / (name + '.txt')).write_text(page.get_text())
            (O / (name + '-spans.json')).write_text(json.dumps(page.get_text('dict'), ensure_ascii=False, indent=2)+'\n')
            records = [r for r in records if not (r['source'] == rel and r['physicalPage'] == page_number)]
            records.append(dict(source=rel, localPath=str(source), sourceSha256=digest,
                                physicalPage=page_number, image=name+'.png'))
(O / 'sources.json').write_text(json.dumps(records, indent=2)+'\n')
print(f'Rendered {sum(len(pages) for _, pages in selected)} original guidance pages; visual inspection remains separate.')

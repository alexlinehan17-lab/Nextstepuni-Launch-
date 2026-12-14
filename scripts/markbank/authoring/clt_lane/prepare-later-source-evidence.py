"""Prepare source evidence only; do not write an authored card or source file."""
import hashlib
import json
import subprocess
from pathlib import Path
import pymupdf

lane = Path(__file__).parent
out = lane / 'remaining-reviewed-preview'
proof = []
for level in ['hl', 'ol']:
    source = Path(f'examiner-reports/classical-studies/schemes/2014-{level}.pdf')
    old = source.with_suffix('.md')
    target = out / f'2014-{level}-glyph-reextracted.md'
    subprocess.run(['python3', 'scripts/markbank/extract-scheme.py', str(source), '-o', str(target),
                    '--glyph-ids', '--unnamed-glyphs'], check=True)
    proof.append({'source': str(source), 'pdfSha256': hashlib.sha256(source.read_bytes()).hexdigest(),
                  'beforeSha256': hashlib.sha256(old.read_bytes()).hexdigest(),
                  'candidateSha256': hashlib.sha256(target.read_bytes()).hexdigest(),
                  'beforeControl3': old.read_text().count('\x03'),
                  'candidateControl3': target.read_text().count('\x03'),
                  'applied': False})
(out / '2014-glyph-reextraction-proof.json').write_text(json.dumps(proof, indent=2) + '\n')
for year, level, pages in [(2018,'hl',[36,37]),(2017,'hl',[34]),(2016,'hl',[31]),
                           (2015,'hl',[21]),(2015,'ol',[20]),(2014,'hl',[29])]:
    source = Path(f'examiner-reports/classical-studies/schemes/{year}-{level}.pdf')
    doc = pymupdf.open(source)
    for number in pages:
        target = lane / f'codex-review/{year}-{level}-criteria-p{number}.png'
        if not target.exists():
            doc[number-1].get_pixmap(dpi=110).save(target)
        print(target, flush=True)
print('Source candidates and seven appendix captures ready; not applied.', flush=True)

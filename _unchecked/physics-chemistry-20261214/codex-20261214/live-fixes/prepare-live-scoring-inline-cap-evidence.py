"""Read original source units/pages for the live scoring audit. No authoring writes."""
import hashlib
import json
import shutil
import subprocess
import sys
from pathlib import Path
import fitz

O = Path(__file__).parent
R = Path('/Users/alexlinehan/nsu-design-work/pc-live-preview-20261215')
assert shutil.disk_usage(O).free >= 8 * 1024**3
assert subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=R, text=True).strip() == '859a766cc5b6fc80fb96faa244fa20ece1d09d5a'
audit = json.loads((O / 'live-scoring-candidate-audit.json').read_text())
authored = R / 'scripts/markbank/authored/physics-and-chemistry.json'
assert hashlib.sha256(authored.read_bytes()).hexdigest() == audit['authoredSha256']
cards = {c['id']: c for c in json.loads(authored.read_text())}
ids = {'pc-2026-hl-q3-b-iv'}
sys.path.insert(0, str(R / 'scripts/markbank/authoring'))
import pc_all

dest = O / 'scoring-source-review'
dest.mkdir(exist_ok=True)
units, images, pdfs, problems = {}, {}, {}, []
for year, level in [(2026, 'hl')]:
    ledger = pc_all.ledger_for(year, level)
    draft = pc_all._Draft(year, level, False, ledger=ledger.LEDGER,
                          glyphs=getattr(ledger, 'GLYPHS', None),
                          letters=getattr(ledger, 'LETTERS', None))
    path = Path(draft.scheme.path)
    pdfs[f'{year}-{level}'] = {'path': str(path), 'sha256': hashlib.sha256(path.read_bytes()).hexdigest()}
    pages = set()
    for cid in sorted(ids):
        card = cards[cid]
        if card['year'] != year or card['level'] != ('higher' if level == 'hl' else 'ordinary'):
            continue
        label = card['questionRef'].split(' ', 2)[2]
        matches = [u for u in draft.units if u.label == label]
        if len(matches) != 1:
            problems.append({'card': cid, 'label': label, 'sourceUnits': len(matches)})
            continue
        unit = matches[0]
        unit_pages = sorted(set(unit.pages) | {a.page for a in unit.answers if a.page})
        units[cid] = {'questionRef': card['questionRef'], 'pages': unit_pages,
                      'reprint': unit.reprint, 'tariff': unit.tariff,
                      'answers': [{'text': a.text, 'cell': a.cell, 'note': a.note,
                                   'page': a.page, 'bbox': a.bbox} for a in unit.answers],
                      'currentRows': card['rows'], 'totalMarks': card['totalMarks'],
                      'status': 'Original source image and condition scope await personal review'}
        pages.update(unit_pages)
    for page in sorted(pages):
        image = dest / f'{year}-{level}-scheme{page}.png'
        prior = json.loads((dest / 'evidence.json').read_text())
        if image.exists():
            assert hashlib.sha256(image.read_bytes()).hexdigest() == prior['sourceImages'][image.name]
        else:
            draft.scheme.doc[page - 1].get_pixmap(matrix=fitz.Matrix(1.7, 1.7), alpha=False).save(image)
        images[image.name] = hashlib.sha256(image.read_bytes()).hexdigest()
report = {'status': 'Original pages prepared; no new scoring approval or source mutation',
          'candidateInventorySha256': hashlib.sha256((O / 'live-scoring-candidate-audit.json').read_bytes()).hexdigest(),
          'sourcePdfs': pdfs, 'sourceImages': images, 'units': units, 'problems': problems,
          'limits': 'This packet is evidence only. Read each printed condition and its scope before changing controls. Retain all identities and published totals. Previously confirmed titration/table repairs retain their existing receipts.'}
(dest / 'inline-cap-evidence.json').write_text(json.dumps(report, ensure_ascii=False, indent=2) + '\n')
assert not problems, problems
assert set(units) == ids
assert not subprocess.check_output(['git', 'diff', '--name-only', 'HEAD'], cwd=R, text=True).strip()
print(json.dumps({'sourceUnits': len(units), 'originalPages': len(images), 'problems': problems}))

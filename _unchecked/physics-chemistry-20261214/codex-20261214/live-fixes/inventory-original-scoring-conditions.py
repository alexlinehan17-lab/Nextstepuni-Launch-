"""Inventory conditions in original scheme units, including notes missing from authored cards.

Read-only evidence audit; no scoring decisions, figures or production writes.
"""
import hashlib
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

O = Path(__file__).parent
R = Path('/Users/alexlinehan/nsu-design-work/pc-live-preview-20261215')
assert shutil.disk_usage(O).free >= 8 * 1024**3
assert subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=R, text=True).strip() == '859a766cc5b6fc80fb96faa244fa20ece1d09d5a'
cards = [c for c in json.loads((R / 'scripts/markbank/authored/physics-and-chemistry.json').read_text())
         if c['year'] in (2025, 2026)]
assert len(cards) == 640
reviewed = set(json.loads((O / 'scoring-source-review/review-decisions.json').read_text())['cards'])
pending = {'pc-2026-hl-q3-b-iv'}
pattern = re.compile(r'partial|\bmax(?:imum)?\b|\baward.{0,35}\d|\bdeduct|\bpenalt', re.I)
sys.path.insert(0, str(R / 'scripts/markbank/authoring'))
import pc_all
units, covered, pdfs, unmatched = {}, [], {}, []
for year, level in [(2025, 'hl'), (2025, 'ol'), (2026, 'hl'), (2026, 'ol')]:
    ledger = pc_all.ledger_for(year, level)
    draft = pc_all._Draft(year, level, False, ledger=ledger.LEDGER,
        glyphs=getattr(ledger, 'GLYPHS', None), letters=getattr(ledger, 'LETTERS', None))
    path = Path(draft.scheme.path)
    pdfs[f'{year}-{level}'] = {'path': str(path), 'sha256': hashlib.sha256(path.read_bytes()).hexdigest()}
    for unit in draft.units:
        hits = [a for a in unit.answers if pattern.search(a.text)]
        if not hits:
            continue
        matches = [c for c in cards if c['year'] == year
                   and c['level'] == ('higher' if level == 'hl' else 'ordinary')
                   and c['questionRef'].split(' ', 2)[2] == unit.label]
        key = f'{year}-{level}-{unit.label}'
        if matches and all(c['id'] in reviewed | pending for c in matches):
            covered.append(key)
            continue
        entry = {'year': year, 'level': level, 'label': unit.label,
            'cards': [c['id'] for c in matches], 'pages': sorted(set(unit.pages)),
            'tariff': unit.tariff, 'reprint': unit.reprint,
            'answers': [{'text': a.text, 'cell': a.cell, 'note': a.note, 'page': a.page, 'bbox': a.bbox}
                        for a in unit.answers],
            'currentRows': {c['id']: c['rows'] for c in matches},
            'status': 'Unreviewed source-condition candidate; not a confirmed missing control'}
        units[key] = entry
        if not matches:
            unmatched.append(key)
out = O / 'scoring-source-review/original-condition-inventory.json'
out.write_text(json.dumps({'status': 'Source inventory only; personal interpretation/control review required',
    'sourcePdfs': pdfs, 'alreadyReviewedOrPendingUnits': covered,
    'newCandidateUnits': units, 'unitsWithoutExactCardLabel': unmatched,
    'limits': 'Do not infer an award or change a card from this text match. Preserve published scope and total.'},
    ensure_ascii=False, indent=2) + '\n')
assert not subprocess.check_output(['git', 'diff', '--name-only', 'HEAD'], cwd=R, text=True).strip()
print(json.dumps({'alreadyReviewedOrPendingUnits': len(covered), 'newCandidateUnits': len(units),
                  'unitsWithoutExactCardLabel': unmatched}))

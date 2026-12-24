"""Prepare the five reviewed 2021/2022 gaps outside authored data."""
import collections
import json
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, 'scripts/markbank/authoring')
from clt_all import Sitting, card_id, unit_label

lane = Path(__file__).parent
review = json.loads((lane / 'review-newer-parts.json').read_text())
selected = {p['id']: p for p in review['parts'] if p['id'].startswith(('clas-2021-', 'clas-2022-'))}
cards = []
reports = []
for year, level in [(2021, 'ol'), (2022, 'hl'), (2022, 'ol')]:
    s = Sitting(year, level)
    asks = list(s.P.asks())
    drafts = []
    for ask in asks:
        cid = card_id(year, level, ask.key)
        if cid not in selected:
            continue
        source = selected[cid]
        entry = {
            'contextParts': source['contextParts'],
            'photoLetters': source['photoLetters'],
            'why': 'Question, complete guidance and necessary context read against the source. Photograph cuts independently viewed; no unrelated figure or earlier part retained.',
        }
        if cid == 'clas-2022-hl-t7iiib':
            entry['publishedAllocations'] = [10, 10]
        else:
            entry['reference'] = True
        s.ledger.setdefault('units', {})[unit_label(ask.key)] = entry
        drafts.append(s._draft(ask, [a for a in asks if a.key[0] == ask.key[0]]))
    s._trace(drafts)
    result = [c for d in drafts if (c := s._finish(d))]
    assert not s.flags, (year, level, s.flags)
    for c in result:
        expected = selected[c['id']]
        assert c['questionText'] == expected['questionText']
        assert c.get('stem', '') == expected['stem']
        assert c['totalMarks'] == expected['marks']
        assert bool(c.get('sourceMaterial')) == bool(expected['photoLetters'])
    cards += result
    reports.append({'sitting': f'{year}-{level}', 'parts': len(result), 'sourceFlags': s.flags})
assert len(cards) == len(selected) == 5
file = lane / 'newer-legacy-drafts.json'
file.write_text(json.dumps(cards, ensure_ascii=False, indent=2) + '\n')
js = """
import {readFileSync} from 'node:fs';
import {isPublishedAllocationRow} from './utils/markBankPublishedAllocations.mjs';
const cards=JSON.parse(readFileSync(process.argv[1],'utf8'));
const rows=cards.flatMap(c=>c.rows).filter(r=>r.publishedAllocations);
if(rows.length!==1||!rows.every(isPublishedAllocationRow)) throw new Error('Rejected printed allocation');
console.log('PASS: existing published-allocation contract accepts the 2022 Ovid response');
"""
subprocess.run(['node', '--input-type=module', '-e', js, str(file)], check=True)
(lane / 'newer-legacy-preview-proof.json').write_text(json.dumps({
    'preparedCards': 5, 'sourceReports': reports,
    'publishedAllocationAccepted': True, 'authoredWritten': False,
    'visualAccepted': False, 'releaseReady': False,
}, indent=2) + '\n')
print('Saved five source-checked newer drafts; no authored data written', flush=True)

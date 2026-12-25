"""Check reviewed future sittings without writing authored cards or release ledgers."""
import copy
import json
import re
import sys
import pymupdf
from pathlib import Path

sys.path.insert(0, 'scripts/markbank/authoring')
from clt_all import Sitting, card_id, unit_label
from clt_scheme import CltScheme

lane = Path(__file__).parent
out = lane / 'remaining-reviewed-preview'
out.mkdir(exist_ok=True)
for year, level, number in [(2012, 'hl', 5), (2012, 'hl', 6), (2012, 'hl', 19), (2012, 'hl', 20), (2012, 'ol', 10)]:
    target = lane / f'codex-review/{year}-{level}-source-typos-p{number}.png'
    if target.exists():
        continue
    page = pymupdf.open(f'examiner-reports/classical-studies/schemes/{year}-{level}.pdf')[number - 1]
    page.get_pixmap(dpi=120).save(str(target))
contexts = json.loads((lane / 'batch2-context-review.json').read_text())['dependencies']
reports = []
allocation_cases = []
for year, level in [(y, l) for y in range(2018, 2011, -1) for l in ['hl', 'ol']] + [(2010, 'hl'), (2010, 'ol'), (2011, 'hl')]:
    tag = f'{year}-{level}'
    s = Sitting(year, level)
    review_path = lane / f'review-{tag}.json'
    review = json.loads(review_path.read_text()) if review_path.exists() else {}
    for key in ['opens', 'relabel', 'paperTotalAllocations']:
        s.ledger.setdefault(key, {}).update(review.get(key, {}))
    for label, entry in review.get('units', {}).items():
        s.ledger.setdefault('units', {}).setdefault(label, {}).update(copy.deepcopy(entry))
    dependencies = review.get('contextDependencies', review.get('contextDependenciesSoFar', contexts.get(tag, {})))
    for short, parts in dependencies.items():
        m = re.fullmatch(r'(\d+)(i{1,3}|iv)', short)
        assert m, short
        for part, earlier in parts.items():
            label = f'Topic {m[1]}({m[2]}) ({part})'
            entry = s.ledger.setdefault('units', {}).setdefault(label, {})
            entry['contextParts'] = list(earlier) if isinstance(earlier, str) else earlier
            entry['contextWhy'] = 'The source review identifies these earlier printed parts as necessary context.'
    s.ledger['questionContextReviewed'] = True
    s.S = CltScheme(year, level, relabel=s.ledger.get('relabel'), opens=s.ledger.get('opens'))
    first = json.loads((lane / f'findings/{tag}.json').read_text())['filing']
    asks = {card_id(year, level, a.key): a for a in s.P.asks()}
    selected_labels = {unit_label(asks[cid].key) for cid in first}
    cards = [c for c in s.cards() if c['id'] in first]
    (out / f'{tag}-ledger.json').write_text(json.dumps(s.ledger, ensure_ascii=False, indent=2) + '\n')
    (out / f'{tag}-cards.json').write_text(json.dumps(cards, ensure_ascii=False, indent=2) + '\n')
    flags = [f for f in s.flags if f[1] in selected_labels]
    report = {'sitting': tag, 'expected': len(first), 'drafted': len(cards),
              'flags': flags, 'readerProblems': s.S.problems,
              'unresolvedSourceReview': review.get('pending', []),
              'releaseReady': False}
    reports.append(report)
    (out / 'report.json').write_text(json.dumps(reports, ensure_ascii=False, indent=2) + '\n')
    for c in cards:
        ask = asks[c['id']]
        unit = s.S.units.get(ask.key)
        if unit is None or c['tariffModel']['kind'] != 'questionTotal' or len(unit.alloc or []) < 2:
            continue
        allocation_cases.append({'id': c['id'], 'totalMarks': c['totalMarks'],
                                 'sourceGuide': unit.guide_text, 'allocationsRead': unit.alloc,
                                 'questionText': c['questionText'], 'sourcePages': unit.pages,
                                 'guidance': '\n\n'.join(r['verbatim'] for r in c['rows']),
                                 'releaseReady': False})
    print(tag, len(cards), '/', len(first), 'flags', len(flags), flush=True)
(out / 'report.json').write_text(json.dumps(reports, ensure_ascii=False, indent=2) + '\n')
(out / 'published-scoring-cases.json').write_text(json.dumps(allocation_cases, ensure_ascii=False, indent=2) + '\n')
print('Saved preview only:', sum(r['drafted'] for r in reports), 'drafts;', len(allocation_cases), 'allocation cases', flush=True)

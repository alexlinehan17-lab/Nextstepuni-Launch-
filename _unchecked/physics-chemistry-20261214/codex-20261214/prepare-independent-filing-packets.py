"""Read-only release audit and blind second-reader packets. No production writes."""
import ast
import hashlib
import json
import re
from collections import Counter
from pathlib import Path

R = Path('/Users/alexlinehan/nsu-design-work/physics-chemistry')
O = Path(__file__).parent
D = O / 'independent-filings'
D.mkdir(exist_ok=True)
H = 'physics-and-chemistry-common-'
read = lambda p: json.loads(p.read_text())
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()

cwpath = R / 'data/examTopics/physics-and-chemistry-local-crosswalk.json'
cw = read(cwpath)
holds = {}
for heading, nodes in cw['curriculumCrosswalk'].items():
    for node in nodes:
        holds.setdefault(node, set()).add(heading)
listed = {(m['year'], m['level'], m['n']): set(m['topicIds'])
          for m in cw['localQuestionMappings'] if m['lang'] == 'ev'}
taxonomy = read(R / 'data/examTopics/physics-and-chemistry.json')
headings = {t['id'].removeprefix(H): t['label']
            for t in taxonomy['levels']['common']['topics']}
tree = ast.parse((R / 'scripts/markbank/authoring/pc_all.py').read_text())
explicit6 = next(ast.literal_eval(n.value) for n in tree.body
                 if isinstance(n, ast.Assign) and any(isinstance(t, ast.Name) and t.id == 'FILING_READ' for t in n.targets))
explicit7 = read(O / 'pr7-explicit-filing-decisions.json')
explicitd = read(O / 'deferred/explicit-filing-decisions.json')
source6 = R / 'scripts/markbank/authored/physics-and-chemistry.json'
source7 = O / 'pr7-cuts/authored.json'
sourced = O / 'deferred/review-cards-current.json'
batches = {
    'pr6': ([c for c in read(source6) if c['year'] in (2012, 2013)],
            read(R / 'scripts/atlas-model/filings/physics-and-chemistry.json')['asks'], explicit6, source6),
    'pr7': (read(source7)[0]['cards'], read(O / 'pr7-filing-preview.json')['asks'], explicit7, source7),
    'deferred': (read(sourced), read(O / 'deferred/filing-reviewed-preview.json')['asks'], explicitd, sourced),
}
summary = {}
for batch, (cards, filings, explicit, source) in batches.items():
    assert len(cards) == {'pr6': 562, 'pr7': 604, 'deferred': 144}[batch]
    own = {c['id']: c for c in cards}
    figures = {}
    if batch == 'pr6':
        figures.update(read(R / 'components/MarkBank/figures-physics-and-chemistry.json'))
    elif batch == 'deferred':
        figures.update(read(O / 'deferred/review-figures-current.json'))
    else:
        years = (2010, 2011)
        for year in years:
            for level in ('hl', 'ol'):
                figures.update(read(O / f'{year}-{level}-review-figures.json'))
        for c in cards:
            for key, embedded in [('questionFigureKey', 'questionFigure'), ('figureKey', 'figure')]:
                if c.get(key) and c.get(embedded):
                    figures.setdefault(c[key], {}).update(c[embedded])
    first, evidence, candidates = {}, {}, []
    for c in sorted(cards, key=lambda x: x['id']):
        cid = c['id']
        q = re.search(r'Q(\d+)', c['questionRef']).group(1)
        a = holds.get(c['topicId'], set())
        b = set() if batch == 'deferred' else listed.get((c['year'], c['level'], q), set())
        intersection = a & b
        chosen = [explicit[cid][0]] if cid in explicit else [x.removeprefix(H) for x in filings[cid][0]]
        assert 1 <= len(chosen) <= 2 and set(chosen) <= headings.keys()
        reason = explicit[cid][1] if cid in explicit else 'Owner reviewed all asks; retained this canonical heading in the recorded batch review.'
        first[cid] = {'headings': chosen, 'reason': reason,
                      'cardSha256': hashlib.sha256(json.dumps(c, sort_keys=True, ensure_ascii=False).encode()).hexdigest()}
        # A unique crosswalk/Atlas agreement only settles the part when its chosen heading agrees too.
        settled = len(intersection) == 1 and set(H + x for x in chosen) == intersection
        evidence[cid] = {'crosswalk': sorted(a), 'atlasQuestion': sorted(b),
                         'intersection': sorted(intersection), 'settledByAgreement': settled}
        if not settled:
            candidates.append(cid)
    packet_cards = []
    used_figures = {}
    for cid in candidates:
        c = own[cid]
        clean = {k: v for k, v in c.items() if k not in ('topicId', 'subjectId', 'conceptId', 'kind')}
        clean['hints'] = {k: v for k, v in evidence[cid].items() if k in ('crosswalk', 'atlasQuestion')}
        level = 'hl' if c['level'] == 'higher' else 'ol'
        suffix = '-deferred' if batch == 'deferred' else ''
        clean['sourcePdfs'] = {}
        for kind, folder, name in [('paper', 'papers', f'{c["year"]}-{level}{suffix}-paper.pdf'),
                                   ('scheme', 'schemes', f'{c["year"]}-{level}{suffix}.pdf')]:
            p = R / 'examiner-reports/physics-and-chemistry' / folder / name
            assert p.exists(), p
            clean['sourcePdfs'][kind] = {'path': str(p), 'sha256': sha(p)}
        for key in ('questionFigureKey', 'figureKey'):
            if c.get(key):
                f = dict(figures[c[key]])
                p = R / 'public' / f['src'].lstrip('/')
                assert p.exists(), p
                assert hashlib.md5(p.read_bytes()).hexdigest() == f['md5'], p
                f.update(localPath=str(p), sha256=sha(p))
                used_figures[c[key]] = f
        packet_cards.append(clean)
    packet = {'instructions': 'Independent second reading under CARD-STANDARD section 9 and standard-model/stage1/READING.md. Do not open first-reading, current filing or prior proposal files. Read each own ask, retained context, published rows and necessary local figures. Hints are evidence, not decisions. Choose one permitted heading; two only when the own answer needs both. Return exact id -> {headings: [short heading id], reason: at most 12 words, reader: identity, evidence: viewed source paths and hashes}. Do not edit release files or access SEC. Write ' + batch + '-second-reading.json beside this packet. No new helper or subject owner.',
              'batch': batch, 'allowedHeadings': headings, 'cards': packet_cards,
              'figures': used_figures, 'sourceSnapshotSha256': sha(source), 'crosswalkSha256': sha(cwpath)}
    for name, value in [(batch+'-first-reading.json', first), (batch+'-evidence-audit.json', evidence),
                        (batch+'-second-reading-input.json', packet)]:
        p = D / name
        if p.exists():
            assert read(p) == value, 'Preserve the original packet: ' + str(p)
        else:
            p.write_text(json.dumps(value, ensure_ascii=False, indent=2)+'\n')
    summary[batch] = {'cards': len(cards), 'settledByMatchingEvidence': len(cards)-len(candidates),
                      'secondReadingRequired': len(candidates), 'figures': len(used_figures),
                      'inputSha256': sha(D / (batch+'-second-reading-input.json')),
                      'firstReadingSha256': sha(D / (batch+'-first-reading.json')),
                      'evidenceAuditSha256': sha(D / (batch+'-evidence-audit.json')),
                      'status': 'First reading recorded; no independent result found or claimed.'}
(D / 'audit-summary.json').write_text(json.dumps(summary, indent=2)+'\n')
print(json.dumps(summary, indent=2))

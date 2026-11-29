"""Consolidate existing unresolved filings; do not invent another reader."""
from pathlib import Path
from datetime import datetime, timezone
import hashlib
import json
import re
import subprocess
import fitz

here = Path(__file__).resolve().parent
out = here / 'filing-review'
out.mkdir(exist_ok=True)
frozen = '8166f87df23e23d7f6f363ee910d4ec3cb32a77b'
base = 'docs/markbank/review/lcvp/2026-11-19'
git = lambda *args: subprocess.check_output(['git', *args])
sha = lambda data: hashlib.sha256(data).hexdigest()
main = git('rev-parse', 'origin/main').decode().strip()
source_paths = ['data/examTopics/registry.ts', 'data/examTopics/link-modules-local-crosswalk.json', 'scripts/paper-trail/topic-tags/tags/link-modules.json']
raw_sources = {p: git('show', main + ':' + p) for p in source_paths}
registry = raw_sources[source_paths[0]].decode()
block = registry.split('const LINK_MODULES_CURRICULUM_CROSSWALK: Record<string, string[]> = {', 1)[1].split('\n};', 1)[0]
crosswalk = {h: re.findall(r"'([^']+)'", v) for h, v in re.findall(r"'([^']+)':\s*\[([^\]]*)\]", block)}
local = json.loads(raw_sources[source_paths[1]])
tags = json.loads(raw_sources[source_paths[2]])
formats = {'link-modules-common-audio-visual', 'link-modules-common-case-study'}
scheme_pages = {
    'lcvp-2010-cl-a5': 4,
    'lcvp-2012-cl-a3': 5, 'lcvp-2012-cl-a6': 6,
    'lcvp-2013-cl-a3': 4,
    'lcvp-2013-cl-c3a': 12, 'lcvp-2013-cl-c3b': 12,
    'lcvp-2013-cl-c3c': 13, 'lcvp-2013-cl-c3c-2': 13,
    'lcvp-2013-cl-c6c': 17,
    'lcvp-2023-cl-deferred-a4': 4, 'lcvp-2023-cl-deferred-a6': 5,
}
items = []
for sitting in ['2010', '2012', '2013', '2023-deferred']:
    raw = git('show', f'{frozen}:{base}/{sitting}/filing-additions.json')
    (out / f'{sitting}-original-filing-additions.json').write_bytes(raw)
    filings = json.loads(raw)
    cards = {c['id']: c for c in json.loads(git('show', f'{frozen}:{base}/{sitting}/candidate.json'))}
    reading_name = sitting + ('-main' if '-' not in sitting else '') + '-reading.json'
    reading = json.loads((here / reading_name).read_text())
    source = next(s for s in reading['sources'] if s['role'] == 'scheme')
    assert sha(Path(source['path']).read_bytes()) == source['sha256']
    pdf = fitz.open(source['path'])
    for pending in filings['pending']:
        c = cards[pending['cardId']]
        page = scheme_pages[c['id']]
        item = {
            'id': c['id'], 'sitting': sitting,
            'questionRef': c['questionRef'], 'questionText': c['questionText'],
            'stem': c.get('stem', ''), 'rows': c['rows'],
            'topicId': c['topicId'],
            'paperPages': c['sourceMaterial']['pages'],
            'schemePhysicalPage': page,
            'sourceReading': '../' + reading_name,
            'schemePath': source['path'], 'schemeSha256': source['sha256'],
            'originalSchemePageText': pdf[page - 1].get_text(),
            'originalPendingRecord': pending,
            'originalFilingRecordSha256': sha(raw),
            'decision': None,
        }
        if c['id'].startswith('lcvp-2013-cl-c'):
            n = str(11 + int(re.search(r'-c(\d)', c['id'])[1]))
            paper = next(p for p in tags if p['year'] == 2013 and p['level'] == 'common' and p['lang'] == 'ev' and p['fileid'] == 'LC462CLP000EV.pdf')
            q = next(q for q in paper['q'] if q['n'] == n)
            associations = [a for a in local['associations'] if any(t['year'] == 2013 and t['n'] == n and t['lang'] == 'ev' and t['fileid'] == 'LC462CLP000EV.pdf' for t in a.get('targets', []))]
            atlas = sorted({a['topicId'] for a in associations}) if associations else sorted({h for h, nodes in crosswalk.items() if h not in formats and any(q.get(k) in nodes for k in ['primary', 'secondary'])})
            internal = sorted(h for h, nodes in crosswalk.items() if c['topicId'] in nodes and h not in formats)
            item['currentEvidenceComparison'] = {
                'atlasQuestion': n, 'preExistingAtlasHeadings': atlas,
                'partCurriculumHeadings': internal,
                'exactSingleHeadingAgreement': len(atlas) == len(internal) == 1 and atlas == internal,
            }
            assert not item['currentEvidenceComparison']['exactSingleHeadingAgreement']
        items.append(item)
assert len(items) == 11 and {i['id'] for i in items} == set(scheme_pages)
report = {
    'preparedAt': datetime.now(timezone.utc).isoformat(),
    'status': 'Coordinator source reading required; all decisions remain null.',
    'frozenDraftCommit': frozen, 'observedMain': main,
    'mainSources': [{'path': p, 'sha256': sha(b)} for p, b in raw_sources.items()],
    'exposure': 'This worker saw the previous heading proposals. No independent second-reading claim is made.',
    'items': items,
    'limits': ['No application, topicId, canonical filing or generated output changed.', 'Six earlier reader disagreements remain; five informed first readings still fail exact single-heading evidence agreement.', 'The separate 2023 deferred C4(b) count difference is in ../2023-deferred-count-review.md.'],
}
(out / 'eleven-source-cases.json').write_text(json.dumps(report, ensure_ascii=False, indent=2) + '\n')
print('11 unresolved source cases preserved; 5 current evidence comparisons remain ambiguous; no filings invented.')

"""Compare all 33 Russian sittings with frozen, source-reviewed task forms.

The denominator is the separate paper-reading record, never array length.
This checks task identity, wording, marks and booklet routing, not answers,
scoring behaviour, heading correctness, recordings or live completion.
"""
from collections import Counter
from copy import deepcopy
from pathlib import Path
import datetime
import hashlib
import json
import re
import subprocess
import sys
import fitz

power = subprocess.check_output(['pmset', '-g', 'batt'], text=True)
charge = re.search(r'(\d+)%', power)
assert 'AC Power' in power or (charge and int(charge[1]) > 25), power

out = Path(__file__).resolve().parent
resume = out.parent
app = Path(sys.argv[1]) if len(sys.argv) > 1 else Path('/Users/alexlinehan/Documents/Nextstepuni-Russian-Release-20261119')
sys.path.insert(0, str(resume / 'source-task-check'))
from check_russian_reviewed_tasks import FIELDS, check

def read(path):
    return json.loads(path.read_text())

def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def write(name, value):
    (out / name).write_text(json.dumps(value, ensure_ascii=False, indent=2) + '\n')

frozen = out / 'inputs'
candidate_path = frozen / 'proposed-runtime-cards.json'
assert digest(candidate_path) == 'ead99fad7da0d16d09bb89f0e31c9b736750c2b7f5181bff43c2db250097fd3e'
approval = read(frozen / 'approval.json')
assert digest(frozen / 'proposal.json') == approval['proposalSha256']
cards = read(candidate_path)
by_id = {c['id']: c for c in cards}
assert len(by_id) == len(cards) == 1495
for change in read(frozen / 'proposal.json')['changes']:
    assert all(by_id[change['id']].get(k) == change['proposed'].get(k) for k in FIELDS)
amendment = read(frozen / 'source-task-binding-amendment.json')
assert all(by_id[amendment['before']['id']].get(k) == amendment['before']['expected'][k] for k in FIELDS)
by_id[amendment['after']['id']]['questionText'] = amendment['after']['expected']['questionText']

scope_path = frozen / 'source-scope-index.json'
scope = read(scope_path)
historical = read(resume / 'earlier-reading-evidence/evidence.json')
subprocess.run([sys.executable, str(resume / 'earlier-reading-evidence/verify-evidence.py'), str(app)], check=True)
crosswalk = read(frozen / 'reading-label-crosswalk.json') + read(out / '2018-reading-label-crosswalk.json')
labels = {r['id']: r['readingLabel'] for r in crosswalk}
assert all(r['matchedPages'] for r in crosswalk if 'matchedPages' in r)
short = {'higher': 'hl', 'ordinary': 'ol'}
sittings, tasks, source_proof = [], [], []
for sitting in scope['sittings']:
    year, level = sitting['year'], sitting['level']
    if sitting['readingRecord']:
        evidence_path = app / sitting['readingRecord']
        record = read(evidence_path)
        assert record['totalAsks'] == sitting['recordedAsks']
        assert record['writtenAsks'] + record['listeningAsks'] == record['totalAsks']
        evidence = {'path': sitting['readingRecord'], 'sha256': digest(evidence_path)}
    else:
        earlier = next(r for r in historical['sittings'] if (r['year'], r['level']) == (year, level))
        assert earlier['asksCountedFromPapers'] == sitting['recordedAsks']
        record = earlier['historicalReadingRecord']
        evidence = {'path': 'earlier-reading-evidence/evidence.json', 'year': year, 'level': level,
                    'sha256': digest(resume / 'earlier-reading-evidence/evidence.json')}
    for source in sitting['sources']:
        pdf_path = app / source['localPath']
        assert digest(pdf_path) == source['sha256']
        with fitz.open(pdf_path) as pdf:
            assert len(pdf) == source['pages']
        fields = {'paper': ['paperPagesInspected', 'writtenPagesReviewed'],
                  'aural': ['auralPagesInspected', 'auralPagesReviewed'],
                  'scheme': ['schemePagesInspected', 'schemePagesReviewed']}[source['kind']]
        field = next(k for k in fields if k in record)
        assert record[field] == list(range(1, source['pages'] + 1))
        source_proof.append({'year': year, 'level': level, 'path': source['localPath'],
                             'sha256': source['sha256'], 'pages': source['pages'], 'readingEvidence': evidence})
    selected = [c for c in by_id.values() if (c['year'], short[c['level']]) == (year, level)]
    counts = Counter()
    for card in selected:
        asks = 2 if card['id'] == 'ru-2015-hl-l3-3' else 1
        label = labels.get(card['id'], card['section'])
        counts[label] += asks
        tasks.append({'id': card['id'], 'asks': asks, 'readingEvidence': evidence,
                      'readingSection': label, 'expected': {k: card[k] for k in FIELDS}})
    assert sum(counts.values()) == sitting['recordedAsks']
    if sitting['readingRecord']:
        assert dict(counts) == record['countsBySection'], (year, level)
    sittings.append({'year': year, 'level': level, 'asksCountedFromPapers': sitting['recordedAsks']})
assert len(sittings) == 33 and len(source_proof) == 99
assert sum(s['asksCountedFromPapers'] for s in sittings) == 1496
write('task-bindings.json', {'sittings': sittings, 'tasks': tasks, 'originalSources': source_proof,
      'frozenCandidateSha256': digest(candidate_path), 'approval': approval,
      'sourceScopeIndexSha256': digest(scope_path), 'readingLabelCrosswalk': crosswalk,
      'explicitFontAmendment': amendment, 'wholeSubjectCompletion': False})

results = {}
captures = resume / 'source-task-check/submitted-final-batches'
for label in ['base-main', 'batch6', 'batch7', 'batch8', 'batch9', 'prospective-union']:
    path = captures / ('prospective-union-cards.json' if label == 'prospective-union' else label + '/cards.json')
    result = check(read(path), tasks, sittings)
    result['scope'] = 'All 33 source-reviewed sittings: exact task fields only; answers, headings, scoring, recordings and live completion are not established.'
    result['inputSha256'] = digest(path)
    result['isMergedLiveRuntime'] = False
    assert not result['orphans'] and not result['duplicates']
    if label == 'prospective-union':
        assert result['coveredAsks'] == 1496 and result['openAsks'] == 0
    write(label + '-result.json', result)
    results[label] = {k: result[k] for k in ['countedAsks', 'coveredAsks', 'openAsks', 'gapCards']}
negative_probes = []
for sitting in historical['sittings']:
    sample = next(c for c in cards if (c['year'], short[c['level']]) == (sitting['year'], sitting['level']))
    result = check([c for c in cards if c['id'] != sample['id']], tasks, sittings)
    assert result['openAsks'] == 1 and result['gaps'][0]['id'] == sample['id']
    negative_probes.append({'kind': 'remove-earlier-sitting-task', 'id': sample['id'], 'caught': True})
wrong_glyph = deepcopy(list(by_id.values()))
next(c for c in wrong_glyph if c['id'] == amendment['before']['id'])['questionText'] = amendment['before']['expected']['questionText']
result = check(wrong_glyph, tasks, sittings)
assert result['openAsks'] == 1 and result['gaps'][0]['id'] == amendment['before']['id']
negative_probes.append({'kind': 'undo-reviewed-font-correction', 'id': amendment['before']['id'], 'caught': True})
write('negative-probes.json', negative_probes)
write('summary.json', {'at': datetime.datetime.now(datetime.timezone.utc).isoformat(),
      'sittings': 33, 'sourceAsks': 1496, 'sourcePdfHashesVerified': 99,
      'recordedWholePaperPageRangesVerified': 99, 'taskFields': list(FIELDS), 'results': results,
      'additionalNegativeProbesCaught': len(negative_probes),
      'newReadingClaimed': False, 'applicationChanged': False, 'wholeSubjectCompletion': False,
      'extraGapVersusPrevious13TaskReport': 'This full-scope index also requires the separately source-verified 2010 Higher guided-writing font correction. Earlier split-only comparisons used the original text for branches without that correction.'})
print(json.dumps(results, indent=2), flush=True)

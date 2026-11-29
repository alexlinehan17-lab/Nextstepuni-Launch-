from collections import Counter
from copy import deepcopy
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys
import fitz

from check_russian_reviewed_tasks import FIELDS, check

app = Path('/Users/alexlinehan/Documents/Nextstepuni-Russian-Release-20261119')
out = Path(__file__).resolve().parent
target_pin = '62465e123a49ffa4e0b12db605f3d7caee047a64'
main_pin = '15ef7d378ce8261a8a869e23a6329f357c5c4dfe'
review = 'scripts/markbank/authoring/reviews/russian-resume-20261129/'
dependencies = []


def write(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + '\n')


def pinned(relative):
    raw = subprocess.check_output(['git', 'show', f'{target_pin}:{relative}'], cwd=app)
    dependencies.append({'commit': target_pin, 'path': relative,
                         'sha256': hashlib.sha256(raw).hexdigest(), 'bytes': len(raw)})
    return json.loads(raw)


manifest = pinned(review + 'replay-inputs/manifest.json')
targets_path = review + 'replay-inputs/approved-runtime-targets.json'
targets = pinned(targets_path)
expected_hash = next(x['sha256'] for x in manifest['files'] if x['path'] == 'approved-runtime-targets.json')
assert dependencies[-1]['sha256'] == expected_hash
assert len(targets) == 559
shared = pinned(review + 'replay-inputs/scripts/markbank/authoring/reviews/russian-r7-split-20261119/2015-hl-shared-listening-allocation.json')
assert shared['cardId'] == 'ru-2015-hl-l3-3' and shared['printedAsks'] == 2 and shared['cards'] == 1
tasks = []
source_files = []
crosswalk = {r['id']: r for r in json.loads((out / 'reading-label-crosswalk.json').read_text())}
crosswalk_verified = []
short = {'higher': 'hl', 'ordinary': 'ol'}
for sitting in manifest['sittings']:
    year, level = sitting['year'], sitting['level']
    record_path = review + f'{year}-{level}-reading.json'
    record = pinned(record_path)
    assert record['totalAsks'] == sitting['asksCountedFromPapers']
    assert record['writtenAsks'] + record['listeningAsks'] == record['totalAsks']
    for kind, relative, pages_key in [
        ('paper', f'examiner-reports/russian/papers/{year}-{level}-000-paper.pdf', 'paperPagesInspected'),
        ('aural', f'examiner-reports/russian/papers/{year}-{level}-A00-paper.pdf', 'auralPagesInspected'),
        ('scheme', f'examiner-reports/russian/schemes/{year}-{level}.pdf', 'schemePagesInspected'),
    ]:
        source = record['sources'][kind]
        raw = (app / relative).read_bytes()
        actual = hashlib.sha256(raw).hexdigest()
        assert actual == source['sha256'], relative
        assert record[pages_key] == list(range(1, source['pages'] + 1)), (record_path, pages_key)
        source_files.append({'path': relative, 'sha256': actual, 'pages': source['pages'], 'readingRecord': record_path})
    selected = [c for c in targets if (c['year'], short[c['level']]) == (year, level)]
    assert len(selected) == sitting['candidateCards']
    sections = Counter()
    for card in selected:
        asks = 2 if card['id'] == shared['cardId'] else 1
        label = card['section']
        if card['id'] in crosswalk:
            binding = crosswalk[card['id']]
            assert binding['cardSection'] == card['section']
            normal = lambda s: re.sub(r'[\W_]+', '', s.casefold())
            assert normal(binding['sourceQuote']) in normal(card['questionText'])
            with fitz.open(app / f'examiner-reports/russian/papers/{year}-{level}-000-paper.pdf') as pdf:
                page = pdf[binding['paperPage'] - 1]
                assert any(normal(binding['sourceQuote']) in normal(page.get_text(sort=sort)) for sort in (False, True)), binding
            label = binding['readingLabel']
            crosswalk_verified.append(binding)
        sections[label] += asks
        tasks.append({'id': card['id'], 'asks': asks, 'readingRecord': record_path,
                      'readingSection': label,
                      'sharedAllocationEvidence': shared if asks == 2 else None,
                      'expected': {k: card[k] for k in FIELDS}})
    assert dict(sections) == record['countsBySection'], (record_path, dict(sections), record['countsBySection'])
assert len(crosswalk_verified) == len(crosswalk)
bindings = {'targetCommit': target_pin, 'targetSha256': expected_hash, 'sittings': manifest['sittings'],
            'tasks': tasks, 'dependencies': dependencies, 'originalSources': source_files,
            'sourceVerifiedReadingLabelCrosswalk': crosswalk_verified,
            'method': 'Paper-reading totals and section counts are retained separately. Each source-reviewed expected task is checked by exact identity, question, marks and route. Shared 2015 listening allocation retains two asks on one card.'}
write(out / 'task-bindings.json', bindings)
write(out / 'source-integrity.json', {'originalSourcesVerified': len(source_files),
      'sittingsWithCompleteRecordedPageReads': len(manifest['sittings']), 'countedAsks': sum(s['asksCountedFromPapers'] for s in manifest['sittings']), 'dependencies': dependencies})

observed = {}
for label, pin in [('main', main_pin), ('submitted-446', target_pin)]:
    subprocess.run(['node', str(out / 'capture-russian-cards.cjs'), str(app), pin, str(out / label)], check=True)
    cards = json.loads((out / label / 'cards.json').read_text())
    result = check(cards, tasks, manifest['sittings'])
    write(out / label / 'result.json', result)
    observed[label] = {k: result[k] for k in ['countedAsks', 'coveredAsks', 'openAsks', 'gapCards']}
    print(label, observed[label], flush=True)

# This is a positive check of the already reviewed candidate, not a new claim
# that all these candidate cards have been applied or generated together.
positive = check(targets, tasks, manifest['sittings'])
assert positive['coveredAsks'] == 560 and positive['openAsks'] == 0
assert not positive['orphans'] and not positive['duplicates']
write(out / 'reviewed-candidate-result.json', positive)

probes = []
for removed in targets:
    result = check([c for c in targets if c['id'] != removed['id']], tasks, manifest['sittings'])
    weight = 2 if removed['id'] == shared['cardId'] else 1
    assert result['openAsks'] == weight
    assert [g['id'] for g in result['gaps']] == [removed['id']]
    probes.append({'kind': 'delete-card', 'id': removed['id'], 'missingAsksCaught': weight})
sample = targets[0]
for field in FIELDS:
    changed = deepcopy(sample)
    changed[field] = -1 if isinstance(changed[field], int) else '__deliberate_mismatch__'
    result = check([changed if c['id'] == sample['id'] else c for c in targets], tasks, manifest['sittings'])
    assert result['openAsks'] >= 1
    probes.append({'kind': 'wrong-field', 'field': field, 'missingAsksCaught': result['openAsks']})
result = check(targets + [deepcopy(sample)], tasks, manifest['sittings'])
assert sample['id'] in result['duplicates'] and result['openAsks'] == 1
probes.append({'kind': 'duplicate-card', 'id': sample['id'], 'caught': True})
orphan = deepcopy(sample)
orphan['id'] = 'ru-deliberate-orphan'
result = check(targets + [orphan], tasks, manifest['sittings'])
assert result['orphans'] == [orphan['id']]
probes.append({'kind': 'orphan-card', 'caught': True})
write(out / 'negative-probes.json', probes)
write(out / 'summary.json', {
    'at': datetime.now(timezone.utc).isoformat(), 'observed': observed,
    'positiveCandidateAsks': 560, 'originalSourcesVerified': len(source_files),
    'deletionProbesCaught': len(targets), 'otherNegativeProbesCaught': len(probes) - len(targets),
    'applicationChanged': False, 'wholeSubjectCompletion': False,
    'limitation': 'Task identity, question, route and mark-boundary check for thirteen older sittings. Answers, headings, recordings and the other twenty sittings are outside this check.'})
print('All 559 deletion probes and 11 other negative probes caught.', flush=True)

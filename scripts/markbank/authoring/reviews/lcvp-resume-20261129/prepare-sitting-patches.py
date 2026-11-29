"""Prepare per-sitting LCVP patches outside the application during the freeze.

These review records are not applied. Every future application must re-check the
exact before records against refreshed main and run the required sitting checks.
"""
from pathlib import Path
import collections
import datetime
import hashlib
import json
import subprocess

P = Path(__file__).resolve().parent
O = P / 'sitting-patches'
O.mkdir(exist_ok=True)
repo = '/Users/alexlinehan/Documents/Nextstepuni-LCVP-Release-20261119'
pin = '47fb0f0669d7877e9fd264c2c5b89f0b8b309072'
candidate_path = P / 'answer-source-review/2011-paper-scheme-differences/candidate-905.json'
def read(path): return json.loads(path.read_text())
def sha(data): return hashlib.sha256(data).hexdigest()
def write(name, value):
    path = O / name
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2)+'\n')
    return sha(path.read_bytes())
def sitting(c): return f"{c['year']}-{'deferred' if '-deferred-' in c['id'] else 'main'}"

raw = subprocess.check_output(['git', '-C', repo, 'show', pin + ':scripts/markbank/authored/lcvp.json'])
before = json.loads(raw)
after = read(candidate_path)
old = {c['id']: c for c in before}
new = {c['id']: c for c in after}
assert len(before) == len(old) == 563 and len(after) == len(new) == 905
assert set(old) <= set(new)
assert all(new[cid]['conceptId'] == c['conceptId'] for cid, c in old.items())

# All 92 original approval groups preserve their exact printed mark allocations.
earlier = read(P / 'approved-inputs/effective-approved-pairs.json')
latest = read(P / 'remaining-eleven-live-review/review.json')['pairs']
pairs = [(p['before'], p['after']) for p in earlier] + [(p['before'], p['proposedAfter']) for p in latest]
assert len(pairs) == 92
approved_ids = set()
approval_checks = []
for previous, approved in pairs:
    cid = previous['id']
    assert cid not in approved_ids and previous == old[cid]
    approved_ids.add(cid)
    ids = [c['id'] for c in approved]
    assert all(new[c['id']]['totalMarks'] == c['totalMarks'] for c in approved)
    assert sum(new[x]['totalMarks'] for x in ids) == previous['totalMarks']
    approval_checks.append(dict(beforeId=cid, afterIds=ids, unchangedCombinedMarks=previous['totalMarks']))
assert sum(len(p['afterIds']) for p in approval_checks) == 153
source_only = {'lcvp-2020-cl-b1', 'lcvp-2021-cl-b1'}
changed = {cid for cid in old if old[cid] != new[cid]}
assert changed == approved_ids | source_only
for cid in source_only:
    assert {k for k in set(old[cid]) | set(new[cid]) if old[cid].get(k) != new[cid].get(k)} == {'questionText'}
assert all(cid in approved_ids for cid in old if old[cid]['totalMarks'] != new[cid]['totalMarks'])

measurement = read(P / 'whole-subject-measurement/current-measurement.json')
counts = {str(s['year'])+'-'+s['sitting']:s['asks'] for s in measurement['sittings']}
assert dict(collections.Counter(sitting(c) for c in after)) == counts
pending_filings = {'lcvp-2021-cl-c3b', 'lcvp-2021-cl-c3b-2', 'lcvp-2021-cl-c3c',
                   'lcvp-2024-cl-c3d', 'lcvp-2024-cl-c3d-2'}
records = []
for key in sorted(counts):
    current = [c for c in before if sitting(c) == key]
    target = [c for c in after if sitting(c) == key]
    replacements = [c for c in current if c['id'] in changed]
    additions = [c for c in target if c['id'] not in old]
    relevant = {c['id'] for c in replacements + additions}
    patch_after = [c for c in target if c['id'] in relevant]
    patch = dict(sourceSitting=key, countedAsks=counts[key], baseMain=pin,
        before=replacements, after=patch_after,
        newIds=[c['id'] for c in additions], retainedIds=[c['id'] for c in replacements],
        deletionIds=[], applicationChanged=False)
    if relevant:
        digest = write(key+'.json', patch)
        records.append(dict(sitting=key, asksCounted=counts[key], existingCards=len(current),
            unchangedExisting=len(current)-len(replacements), changedExisting=len(replacements),
            newCards=len(additions), preparedCards=len(target), patch=key+'.json', sha256=digest,
            pendingFilingIds=sorted(c['id'] for c in target if c['id'] in pending_filings)))
    else:
        records.append(dict(sitting=key, asksCounted=counts[key], existingCards=len(current),
            unchangedExisting=len(current), changedExisting=0, newCards=0, preparedCards=len(target),
            patch=None, note='2014 is already merged and identical.'))
assert sum(r['changedExisting'] for r in records) == 94
assert sum(r['newCards'] for r in records) == 342
assert sum(r['unchangedExisting'] for r in records) == 469
write('approval-group-checks.json', approval_checks)
summary = dict(at=datetime.datetime.now(datetime.timezone.utc).isoformat(), baseMain=pin,
    baseAuthoredSha256=sha(raw), preparedCandidateSha256=sha(candidate_path.read_bytes()),
    sourceAsks=905, sourceSittings=19, patches=18, existingCards=563,
    retainedIds=563, retainedConcepts=563, changedExisting=94, newCards=342,
    unchangedExisting=469, originalApprovedGroups=92, approvedGroupAfterAsks=153,
    changedExistingMarkValues=sum(old[c]['totalMarks'] != new[c]['totalMarks'] for c in old),
    allMarkChangesMatchApprovedAllocations=True, sourceOnlyQuestionRepairs=sorted(source_only),
    applicationChanged=False, sittings=records,
    orderAfterRussian=[f'{y}-main' for y in range(2010,2014)]+['2022-deferred','2023-deferred']+[f'{y}-main' for y in range(2015,2027)],
    requirementsBeforeApplication=['Respect EVENING MERGES LANDED and refresh from main as instructed.',
        'Re-check every before card against actual refreshed authoring data; stop on unexpected drift.',
        'Use the canonical section 9 filings and the coordinator decisions; five My Own Place asks remain unresolved.',
        'The 21:00 coordinator ruling is applied: redundant singleton parts are removed from 52 rows on 21 prepared cards; the unchanged main builder builds all 21.',
        'One runtime commit per sitting; required generation, source, preservation, Atlas and application checks still apply.',
        'The separate proposed 2020 C4(d) labels and 2023 C1(c) note wording are not included pending coordinator review.'])
write('manifest.json', summary)
print(json.dumps({k:summary[k] for k in ['patches','sourceAsks','existingCards','changedExisting','newCards','unchangedExisting','changedExistingMarkValues','allMarkChangesMatchApprovedAllocations','applicationChanged']}))

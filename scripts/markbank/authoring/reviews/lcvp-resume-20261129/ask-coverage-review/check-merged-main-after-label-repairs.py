"""Audit unchanged merged runtime and revised draft against the latest bindings.

Run through heavy.sh. This is the explicit source-ask check, not a release check.
"""
from pathlib import Path
import datetime
import hashlib
import importlib.util
import json
import subprocess

P = Path(__file__).resolve().parent
R = P.parent
fixed = R / 'answer-source-review/2011-question-labels'
repo = '/Users/alexlinehan/Documents/Nextstepuni-LCVP-Release-20261119'
main = '47fb0f0669d7877e9fd264c2c5b89f0b8b309072'
submitted = 'bf227d71c9e3f48ee0011f460a6ddee9fe717fdb'
deck = 'components/MarkBank/cards/lcvp/common.ts'
def read(p): return json.loads(p.read_text())
def git(*args): return subprocess.check_output(['git', '-C', repo, *args])
actual_main = git('show', main + ':' + deck)
actual_submitted = git('show', submitted + ':' + deck)
assert actual_main == actual_submitted
previous = read(P / 'submitted-386-result.json')
snapshot = P / 'submitted-386-runtime-coverage-fields.json'
# The previous audit pinned the actual snapshot bytes; do not trust a mutable export.
snapshot_sha = hashlib.sha256(snapshot.read_bytes()).hexdigest()
assert snapshot_sha in previous['inputFiles'].values()
spec = importlib.util.spec_from_file_location('lcvp_source_ask_audit', P / 'check_lcvp_source_asks.py')
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)
bindings = fixed / 'bindings-with-source-label-repairs.json'
results = {}
for name, cards, exclusions in [
    ('merged-main', snapshot, P / 'submitted-386-exclusions.json'),
    ('latest-prepared', fixed / 'candidate-905-with-source-label-repairs.json', P / 'draft-exclusions.json'),
]:
    result = module.audit(read(cards), read(exclusions), R / 'ledger-source-census', bindings)
    result['at'] = datetime.datetime.now(datetime.timezone.utc).isoformat()
    result['inputSha256'] = {str(p): hashlib.sha256(p.read_bytes()).hexdigest() for p in [cards, exclusions, bindings]}
    result['runtimeProvenance'] = dict(mergedMain=main, submitted=submitted, generatedDeck=deck,
        generatedDeckSha256=hashlib.sha256(actual_main).hexdigest(), byteIdentical=True,
        reusedSnapshotSha256=snapshot_sha)
    result['inputKind'] = 'actual generated runtime snapshot' if name == 'merged-main' else 'unapplied prepared draft'
    (P / f'{name}-latest-binding-result.json').write_text(json.dumps(result, ensure_ascii=False, indent=2)+'\n')
    results[name] = {k: result[k] for k in ['sourceAsks','observedCards','coveredAsks','openAsks','excluded','orphans','duplicateIdentities','unreadSourceRecords','passed']}
assert results['latest-prepared']['passed']
assert not results['merged-main']['passed']
(P / 'latest-binding-summary.json').write_text(json.dumps(results, indent=2)+'\n')
print(json.dumps(results))

"""Prepare a subject-reader patch only after every required reading is settled.

Usage: python3 prepare-settled-filing-integration.py pr6|pr7|deferred
No release files are changed. Apply the resulting patch on its recorded reader
base, run the canonical writer/build-ask-topics, and review exactly the expected
filing delta before the normal release gates.
"""
import difflib
import hashlib
import json
import subprocess
import sys
from pathlib import Path
from settled_filing_support import extend_reader

O = Path(__file__).parent
D = O / 'independent-filings'
R = Path('/Users/alexlinehan/nsu-design-work/physics-chemistry')
batch = sys.argv[1]
assert batch in ('pr6', 'pr7', 'deferred')
if '--linked-deferred' in sys.argv:
    assert batch == 'deferred'
    D = D / 'deferred-linked'
read = lambda p: json.loads(p.read_text())
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
result_path = D / f'{batch}-settled-filings.json'
if not result_path.exists():
    print(json.dumps({'batch': batch, 'status': 'Held: complete independent decisions have not arrived; no patch prepared'}))
    raise SystemExit(2)
# The comparator revalidates exact IDs, source hashes and independent methods.
subprocess.run([sys.executable, str(O / 'compare-independent-filings.py'), batch] + (['--linked-deferred'] if '--linked-deferred' in sys.argv else []), check=True)
result = read(result_path)
summary = read(D / 'audit-summary.json')[batch]
decisions = result['decisions']
assert len(decisions) == summary['secondReadingRequired']
assert result['inputSha256'] == summary['inputSha256']
first = read(D / f'{batch}-first-reading.json')
cards = {c['id']: c for c in read(R / 'scripts/markbank/authored/physics-and-chemistry.json')}
assert set(first) <= cards.keys(), 'Generate the batch before preparing its filing integration'
for cid, original in first.items():
    assert hashlib.sha256(json.dumps(cards[cid], sort_keys=True, ensure_ascii=False).encode()).hexdigest() == original['cardSha256'], (cid, 'The independently read card changed')
filing = read(R / 'scripts/atlas-model/filings/physics-and-chemistry.json')
assert set(first) <= filing['asks'].keys()
expected = json.loads(json.dumps(filing))
prefix = 'physics-and-chemistry-common-'
changes = {}
for cid, decision in decisions.items():
    assert decision['how'] in ('r2', 'r3')
    value = [[prefix + h for h in decision['headings']], decision['how']]
    if expected['asks'][cid] != value:
        changes[cid] = {'before': expected['asks'][cid], 'after': value}
    expected['asks'][cid] = value
reader = R / 'scripts/markbank/authoring/pc_all.py'
source = reader.read_text()
amended = extend_reader(source, decisions)
assert extend_reader(amended, decisions) == amended
patch = D / f'{batch}-settled-reader.patch'
patch.write_text(''.join(difflib.unified_diff(source.splitlines(True), amended.splitlines(True),
    fromfile='a/scripts/markbank/authoring/pc_all.py', tofile='b/scripts/markbank/authoring/pc_all.py')))
expected_path = D / f'{batch}-settled-expected-filing.json'
expected_path.write_text(json.dumps(expected, ensure_ascii=False, separators=(',', ':')) + '\n')
receipt = {'status': 'Complete independent decisions prepared; canonical integration and release gates still required',
           'batch': batch, 'settledReceiptSha256': sha(result_path), 'readerBeforeSha256': sha(reader),
           'readerPatchSha256': sha(patch), 'expectedFilingSha256': sha(expected_path),
           'independentDecisions': len(decisions), 'changes': changes,
           'otherFilingsPreserved': len(filing['asks']) - len(decisions), 'productionWrites': False}
(D / f'{batch}-settled-integration.json').write_text(json.dumps(receipt, indent=2) + '\n')
print(json.dumps({k: receipt[k] for k in ['status', 'batch', 'independentDecisions', 'otherFilingsPreserved', 'productionWrites']}))

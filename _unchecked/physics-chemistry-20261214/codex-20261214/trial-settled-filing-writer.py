"""Exercise the subject writer with actual agreed readings; no production writes.

This verifies persistence only. The 26 outstanding PR6 third readings remain a
release gate, and no partial set is exported as a completed release decision.
"""
import hashlib
import json
import sys
import types
from pathlib import Path
from settled_filing_support import extend_reader

O = Path(__file__).parent
D = O / 'independent-filings'
R = Path('/Users/alexlinehan/nsu-design-work/physics-chemistry')
reader = R / 'scripts/markbank/authoring/pc_all.py'
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
read = lambda p: json.loads(p.read_text())
comparison = read(D / 'pr6-comparison.json')
assert len(comparison['agreed']) == 282 and len(comparison['disagreements']) == 26
assert sha(D / 'pr6-second-reading.json') == comparison['secondSha256']
assert sha(D / 'pr6-first-reading.json') == comparison['firstSha256']
first = read(D / 'pr6-first-reading.json')
cards = read(R / 'scripts/markbank/authored/physics-and-chemistry.json')
for card in cards:
    if card['id'] in first:
        assert hashlib.sha256(json.dumps(card, sort_keys=True, ensure_ascii=False).encode()).hexdigest() == first[card['id']]['cardSha256'], card['id']
T = D / 'writer-trial'
for sub in ('data', 'components/MarkBank/cards', 'scripts/atlas-model/filings'):
    (T / sub).mkdir(parents=True, exist_ok=True)
for link, target in [(T / 'data/examTopics', R / 'data/examTopics'),
                     (T / 'components/MarkBank/cards/physics-and-chemistry', R / 'components/MarkBank/cards/physics-and-chemistry')]:
    if link.is_symlink():
        assert link.resolve() == target.resolve()
    else:
        assert not link.exists()
        link.symlink_to(target, target_is_directory=True)
sys.path.insert(0, str(reader.parent))
source = reader.read_text()
patched = extend_reader(source, comparison['agreed'])
assert extend_reader(patched, comparison['agreed']) == patched
module = types.ModuleType('pc_settled_writer_trial')
module.__file__ = str(reader)
exec(compile(patched, str(reader), 'exec'), module.__dict__)
module.ROOT = str(T)
module.AUTHORED = str(R / 'scripts/markbank/authored/physics-and-chemistry.json')
output = Path(module.write_filing())
actual = read(output)
before = read(R / 'scripts/atlas-model/filings/physics-and-chemistry.json')
expected = json.loads(json.dumps(before))
prefix = 'physics-and-chemistry-common-'
for cid, decision in comparison['agreed'].items():
    assert expected['asks'][cid][0] == [prefix + h for h in decision['headings']]
    expected['asks'][cid] = [[prefix + h for h in decision['headings']], decision['how']]
assert actual == expected, 'The writer changed a heading or unrelated filing'
assert len(actual['asks']) == 4209
assert reader.read_text() == source
receipt = {'status': 'Writer trial passed; outstanding third readings and integration still required',
           'readerSha256': sha(reader), 'secondReadingSha256': comparison['secondSha256'],
           'agreedMethodRecords': 282, 'outstandingThirdReadings': 26,
           'totalFilings': len(actual['asks']), 'unrelatedFilingsUnchanged': 3927,
           'allHeadingsUnchanged': True, 'productionWrites': False,
           'trialOutputSha256': sha(output)}
(D / 'writer-trial-receipt.json').write_text(json.dumps(receipt, indent=2) + '\n')
print(json.dumps(receipt, indent=2))

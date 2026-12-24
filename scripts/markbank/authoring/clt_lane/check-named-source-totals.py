import json
import subprocess
import sys
from pathlib import Path
sys.path.insert(0, 'scripts/markbank/authoring')
from clt_all import Sitting

lane = Path(__file__).parent
authored = json.loads(Path('scripts/markbank/authored/classical-studies.json').read_text())
ids = set(json.loads(Path('scripts/markbank/authoring/clt_ids.json').read_text()))
expected = {c['id']: c for c in authored if c['id'] in ids}
actual = {}
for year, level in [(2020, 'hl'), (2019, 'hl'), (2019, 'ol')]:
    sitting = Sitting(year, level)
    actual.update({c['id']: c for c in sitting.cards()})
    assert not sitting.flags and not sitting.S.problems
assert len(actual) == len(expected) == 267
assert actual == expected, [cid for cid in actual if actual[cid] != expected.get(cid)]
print('PASS: all 267 prepared cards are exactly unchanged', flush=True)
subprocess.run(['npx', 'vitest', 'run', 'test/classicalTenTopicReader.test.ts',
                '-t', 'reads distinct named source totals', '--maxWorkers=1'], check=True)
subprocess.run(['python3', str(lane / 'preview-remaining-reviewed.py')], check=True)
reports = json.loads((lane / 'remaining-reviewed-preview/report.json').read_text())
assert len(reports) == 17 and sum(r['drafted'] for r in reports) == 1431
assert all(r['drafted'] == r['expected'] and not r['flags'] and not r['readerProblems'] for r in reports)
(lane / 'named-source-totals-proof.json').write_text(json.dumps({
    'unchangedPreparedCards': 267, 'futureSourceDrafts': 1431,
    'futureSittings': 17, 'sourceFlags': 0, 'readerProblems': 0,
    'authoredWritten': False, 'releaseReady': False,
}, indent=2) + '\n')
print('PASS: all 1,431 future source drafts present, no reader or source flags', flush=True)

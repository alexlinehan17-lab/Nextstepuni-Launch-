"""One FIFO heavy job at a time, <=8 cards; successful groups are never repeated."""
import hashlib
import json
import subprocess
import sys
from pathlib import Path

O = Path(__file__).resolve().parent
S = O / 'next-preview-generation-v2'
LANES = O.parents[2]
read = lambda p: json.loads(p.read_text())
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
plan = read(S / 'app-plan.json')
files = ['capture-stable-preview-group.py', 'next_preview_interactions.py', 'probe-stable-source-controls.mjs']
binding = {name: sha(O / name) for name in files}
binding['app-plan.json'] = sha(S / 'app-plan.json')
receipt = S / 'capture-stable-driver-inputs.json'
assert read(S / 'stable-control-capture-comparison.json')['status'] == 'Accepted focused capture comparison'
if receipt.exists():
    assert read(receipt) == binding
else:
    receipt.write_text(json.dumps(binding, indent=2)+'\n')
assert (S / 'app-fast-pilot.done.json').exists(), 'Collect successful comparison pilot before continuation'
for i, ids in enumerate(plan['chunks']):
    assert sha(S / 'app-plan.json') == binding['app-plan.json']
    assert all(sha(O / name) == binding[name] for name in files)
    marker = S / f'app-stable-group-{i:02}.done.json'
    previous = S / f'app-group-{i:02}.done.json'
    if previous.exists():
        assert read(previous)['cards'] == ids
        continue
    if marker.exists():
        assert read(marker)['cards'] == ids
        continue
    print('Queued group', i+1, 'of', len(plan['chunks']), len(ids), 'cards', flush=True)
    log = S / f'app-stable-group-{i:02}.log'
    with log.open('a') as stream:
        subprocess.run(['bash', str(LANES / 'tools/heavy.sh'), sys.executable,
                        str(O / 'capture-stable-preview-group.py'), str(i)], stdout=stream, stderr=subprocess.STDOUT, check=True)
    assert read(marker)['cards'] == ids
    print('Completed group', i+1, flush=True)


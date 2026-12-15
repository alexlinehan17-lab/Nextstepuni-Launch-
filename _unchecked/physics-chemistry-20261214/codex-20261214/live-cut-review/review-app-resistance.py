"""Check one complete circuit introductory sentence; all circuit geometry remains unchanged."""
import copy
import hashlib
import json
import shutil
import subprocess
import sys
from pathlib import Path
import cutsnap

HERE = Path(__file__).parent
LIVE = HERE.parent / 'live-fixes'
R = Path(json.loads((LIVE / 'isolated-preview.json').read_text())['root'])
assert shutil.disk_usage(HERE).free >= 8 * 1024**3
assert subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=R, text=True).strip() == '859a766cc5b6fc80fb96faa244fa20ece1d09d5a'
proposal = HERE / 'app-refinements-resistance-proposed.json'
assert cutsnap.check(str(proposal)) == 0
subprocess.run([sys.executable, str(HERE / 'draw.py'), 'app-refinements-resistance-review',
                '--prop', proposal.name, '--width', '700', '--maxh', '1500', '--cols', '1'], check=True)
out = HERE / 'app-refinements-resistance-review'
(out / 'receipt.json').write_text(json.dumps({
    'status': 'Ink-boundary checks passed; personal source-render inspection owed',
    'proposalSha256': hashlib.sha256(proposal.read_bytes()).hexdigest(),
    'cards': list(json.loads(proposal.read_text())),
    'imageSha256': {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(out.glob('sheet-*.png'))},
}, indent=2) + '\n')

print(json.dumps({'status': 'Source-render and boundary proof prepared; personal review owed', 'cards': list(json.loads(proposal.read_text()))}))

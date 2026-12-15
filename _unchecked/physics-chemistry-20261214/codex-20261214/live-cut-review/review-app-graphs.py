"""Check and render graph-reference refinements; no release files are written."""
import hashlib
import json
import shutil
import subprocess
import sys
from pathlib import Path
import cutsnap

HERE = Path(__file__).parent
assert shutil.disk_usage(HERE).free >= 8 * 1024**3
proposal = HERE / 'app-refinements-graphs-proposed.json'
assert cutsnap.check(str(proposal)) == 0
subprocess.run([sys.executable, str(HERE / 'draw.py'), 'app-refinements-graphs-review',
                '--prop', proposal.name, '--width', '700', '--maxh', '1500'], check=True)
out = HERE / 'app-refinements-graphs-review'
(out / 'receipt.json').write_text(json.dumps({
    'status': 'Ink-boundary checks passed; personal source-render inspection owed',
    'proposalSha256': hashlib.sha256(proposal.read_bytes()).hexdigest(),
    'cards': list(json.loads(proposal.read_text())),
    'imageSha256': {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(out.glob('sheet-*.png'))},
}, indent=2) + '\n')

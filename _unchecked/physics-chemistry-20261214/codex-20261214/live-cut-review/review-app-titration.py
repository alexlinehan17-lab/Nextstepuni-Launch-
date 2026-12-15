"""Original-table crop proof and exact adjacent scoring-source render; OUT only."""
import hashlib
import json
import shutil
import subprocess
import sys
from pathlib import Path
import fitz
import cutsnap

HERE = Path(__file__).parent
R = Path('/Users/alexlinehan/nsu-design-work/physics-chemistry')
assert shutil.disk_usage(HERE).free >= 8 * 1024**3
proposal = HERE / 'app-refinements-titration-proposed.json'
assert cutsnap.check(str(proposal)) == 0
subprocess.run([sys.executable, str(HERE / 'draw.py'), 'app-refinements-titration-review',
                '--prop', proposal.name, '--width', '700', '--maxh', '1500', '--cols', '1'], check=True)
out = HERE / 'app-refinements-titration-review'
scheme = R / 'examiner-reports/physics-and-chemistry/schemes/2025-ol.pdf'
with fitz.open(scheme) as doc:
    doc[17].get_pixmap(matrix=fitz.Matrix(2, 2), alpha=False).save(out / 'scheme18.png')
receipt = {'status': 'Ink-boundary checks passed; personal source-render inspection owed',
           'proposalSha256': hashlib.sha256(proposal.read_bytes()).hexdigest(),
           'cards': list(json.loads(proposal.read_text())),
           'schemeSha256': hashlib.sha256(scheme.read_bytes()).hexdigest(),
           'imageSha256': {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(out.glob('*.png'))},
           'scoringScope': 'Source confirmation only: no row, tariff, total, reader or app mutation.'}
(out / 'receipt.json').write_text(json.dumps(receipt, indent=2) + '\n')
print(json.dumps(receipt, indent=2))

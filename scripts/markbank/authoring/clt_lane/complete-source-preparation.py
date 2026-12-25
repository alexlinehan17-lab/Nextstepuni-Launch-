"""Run only the remaining, newly changed source checks under heavy.sh."""
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path
lane=Path(__file__).parent
def run(command):
    free=shutil.disk_usage('/').free/(1024**3)
    battery=subprocess.check_output(['pmset','-g','batt'],text=True)
    percent=re.search(r'(\d+)%;',battery)
    if free<8 or ('AC Power' not in battery and percent and int(percent[1])<30):
        raise SystemExit(f'HELD: resource gate; {free:.1f} GiB free; {battery.strip()}')
    subprocess.run(command,check=True)
run(['python3',str(lane/'apply-and-check-2014-glyph-sources.py')])
run(['python3',str(lane/'check-later-allocation-candidates.py'),'clas-2015-hl-t1iva'])
run(['node',str(lane/'check-modern-cap-candidates.mjs')])
out=lane/'remaining-reviewed-preview'
before=json.loads((out/'published-allocation-candidates.json').read_text())
additional=json.loads((out/'published-allocation-candidates-additional.json').read_text())
assert len(before)==428 and len(additional)==1
assert not {c['id'] for c in before}&{c['id'] for c in additional}
(out/'published-allocation-combined-proof.json').write_text(json.dumps({'sourceTracedAndPredicateAccepted':429,
    'previous428Repeated':False,'newlyChecked':['clas-2015-hl-t1iva'],
    'authoredWritten':False,'visualAccepted':False,'releaseReady':False},indent=2)+'\n')
print('Remaining source checks finished; 429 allocation candidates and 13 capped candidates prepared.',flush=True)

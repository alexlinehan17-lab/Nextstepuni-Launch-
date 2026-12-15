#!/bin/bash
set -euo pipefail
OUT=/Users/alexlinehan/Documents/NextStepUni-MarkBank-Lanes-20261104/physics-chemistry/codex-20261214
node scripts/markbank/build-deck.mjs scripts/markbank/authored/physics-and-chemistry.json > "$OUT/pr586-restart-deck.log" 2>&1
node scripts/build-subject-showcase.mjs > "$OUT/pr586-restart-showcase.log" 2>&1
python3 - <<'INNER'
from pathlib import Path
import subprocess
p=Path('scripts/markbank/coverage-baseline.json')
p.write_bytes(subprocess.check_output(['git','show','2625af090bc487c26e2624623e14916e8d90bdaa:'+str(p)]))
INNER
set +e
python3 scripts/markbank/authoring/reconcile.py physics-and-chemistry --baseline write > "$OUT/pr586-restart-reconcile.log" 2>&1
rc=$?
set -e
if [ "$rc" != 0 ] && [ "$rc" != 120 ]; then cat "$OUT/pr586-restart-reconcile.log"; exit "$rc"; fi
python3 - <<'INNER'
import json,subprocess
from pathlib import Path
files=['components/MarkBank/cards/sizes.json','components/landing/subjectShowcase.json','scripts/markbank/coverage-baseline.json']
for f in files:
 expected=json.loads(subprocess.check_output(['git','show','HEAD:'+f]));actual=json.loads(Path(f).read_text())
 assert expected==actual, f+' regenerated differently from the automatic merge'
 print(f,'canonical rebuild equals merge')
for level in ['higher','ordinary']:
 f='components/MarkBank/cards/physics-and-chemistry/'+level+'.ts'
 assert Path(f).read_bytes()==subprocess.check_output(['git','show','790c6581f15b97f044b1b1c9fe89901c20a53587:'+f]),f+' PC cards changed'
print('Both PC decks remain byte-identical to reviewed head790c6581f1')
INNER

#!/bin/bash
set -euo pipefail
OUT=/Users/alexlinehan/Documents/NextStepUni-MarkBank-Lanes-20261104/physics-chemistry/codex-20261214
python3 - <<'PY'
from pathlib import Path
import subprocess
for f in ['scripts/markbank/coverage-baseline.json','test/fixtures/atlasModelKnownMisses.json']:
    Path(f).write_bytes(subprocess.check_output(['git','show','origin/main:'+f]))
PY
set +e
python3 scripts/markbank/authoring/reconcile.py physics-and-chemistry --baseline write > "$OUT/pr586-main-reconcile.log" 2>&1
rc=$?
set -e
if [ "$rc" != 0 ] && [ "$rc" != 120 ]; then cat "$OUT/pr586-main-reconcile.log"; exit "$rc"; fi
if ! ATLAS_MISSES_WRITE=1 npx vitest run test/atlasModelChecks.test.ts > "$OUT/pr586-main-atlas-write.log" 2>&1; then
  npx vitest run test/atlasModelChecks.test.ts > "$OUT/pr586-main-atlas-check.log" 2>&1
fi
python3 - <<'PY'
import json,subprocess
from pathlib import Path
for f in ['scripts/markbank/coverage-baseline.json','test/fixtures/atlasModelKnownMisses.json']:
    a=json.loads(subprocess.check_output(['git','show','HEAD:'+f]));b=json.loads(Path(f).read_text())
    print(f,'regenerated equals merge:',a==b)
    assert a==b, f+' unexpectedly differs after regeneration'
PY

#!/bin/bash
set -euo pipefail
OUT=/Users/alexlinehan/Documents/NextStepUni-MarkBank-Lanes-20261104/physics-chemistry/codex-20261214/live-fixes
test -f "$OUT/preview-generation/generation-complete.json"
test -f "$OUT/preview-generation/review-commit.json"
export PC_PREVIEW_CHUNK="${1:?Supply the zero-based capture group}"
python3 - <<'PY'
import json,hashlib,shutil,subprocess,os,re
from pathlib import Path
O=Path('/Users/alexlinehan/Documents/NextStepUni-MarkBank-Lanes-20261104/physics-chemistry/codex-20261214/live-fixes');R=Path(json.loads((O/'isolated-preview.json').read_text())['root'])
assert shutil.disk_usage(R).free>=8*1024**3
battery=subprocess.check_output(['pmset','-g','batt'],text=True)
charge=re.search(r'(\d+)%',battery)
assert 'AC Power' in battery or (charge and int(charge.group(1))>=30),'Battery below30% while unplugged: preserve checkpoints and pause'
receipt=json.loads((O/'preview-generation/generation-complete.json').read_text())
for path,sha in receipt['sourceHashes'].items():assert hashlib.sha256((R/path).read_bytes()).hexdigest()==sha,path
assert not subprocess.check_output(['git','diff','--name-only','HEAD'],cwd=R,text=True).strip()
chunks=json.loads((O/'preview-generation/capture-chunks.json').read_text());index=int(os.environ['PC_PREVIEW_CHUNK']);assert 0<=index<len(chunks)
PY
PC_PREVIEW_IDS="$(python3 - <<'PY'
import json,os
from pathlib import Path
p=Path('/Users/alexlinehan/Documents/NextStepUni-MarkBank-Lanes-20261104/physics-chemistry/codex-20261214/live-fixes/preview-generation/capture-chunks.json')
print(','.join(json.loads(p.read_text())[int(os.environ['PC_PREVIEW_CHUNK'])]))
PY
)"
cd /Users/alexlinehan/Documents/NextStepUni-MarkBank-Lanes-20261104/tools/card-photos
export CHROME_BIN=/Users/alexlinehan/Library/Caches/ms-playwright/chromium_headless_shell-1194/chrome-mac/headless_shell
trap 'python3 serve.py stop pcfix' EXIT
python3 serve.py start pcfix
python3 card_photos.py PCLIVEPREVIEW after --builds pcfix --workers 1 --only "$PC_PREVIEW_IDS"
CARD_THEME=dark python3 card_photos.py PCLIVEPREVIEWDARK after --builds pcfix --workers 1 --only "$PC_PREVIEW_IDS"

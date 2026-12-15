#!/bin/bash
set -euo pipefail
OUT=/Users/alexlinehan/Documents/NextStepUni-MarkBank-Lanes-20261104/physics-chemistry/codex-20261214
test -f "$OUT/pr6-generation-complete.json"
python3 - <<'PY'
import hashlib,json,shutil
from pathlib import Path
root=Path('/Users/alexlinehan/nsu-design-work/physics-chemistry')
assert shutil.disk_usage(root).free>=8*1024**3
paths=['scripts/markbank/authored/physics-and-chemistry.json','components/MarkBank/cards/physics-and-chemistry/higher.ts','components/MarkBank/cards/physics-and-chemistry/ordinary.ts','components/MarkBank/cards/pictures/physics-and-chemistry.json','components/MarkBank/figures-physics-and-chemistry.json']
Path('/Users/alexlinehan/Documents/NextStepUni-MarkBank-Lanes-20261104/physics-chemistry/codex-20261214/pr6-photo-source.json').write_text(json.dumps({p:hashlib.sha256((root/p).read_bytes()).hexdigest() for p in paths},indent=2))
PY
cd /Users/alexlinehan/Documents/NextStepUni-MarkBank-Lanes-20261104/tools/card-photos
export CHROME_BIN=/Users/alexlinehan/Library/Caches/ms-playwright/chromium_headless_shell-1194/chrome-mac/headless_shell
trap 'python3 serve.py stop pc' EXIT
python3 serve.py start pc
python3 card_photos.py PC6 after --builds pc --workers 1
CARD_THEME=dark python3 card_photos.py PC6DARK after --builds pc --workers 1

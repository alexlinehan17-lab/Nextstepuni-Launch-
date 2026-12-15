#!/bin/bash
set -euo pipefail
cd /Users/alexlinehan/Documents/NextStepUni-MarkBank-Lanes-20261104/tools/card-photos
export CHROME_BIN=/Users/alexlinehan/Library/Caches/ms-playwright/chromium_headless_shell-1194/chrome-mac/headless_shell
trap 'python3 serve.py stop pc' EXIT
python3 serve.py start pc
python3 card_photos.py PC6FIX after --builds pc --workers 1
CARD_THEME=dark python3 card_photos.py PC6FIXDARK after --builds pc --workers 1

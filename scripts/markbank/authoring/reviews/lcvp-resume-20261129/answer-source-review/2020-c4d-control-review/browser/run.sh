#!/bin/bash
# Invoke through the shared heavy.sh wrapper. Only this harness's temporary files are written.
set -eu
SOURCE_LAYOUT_HERE="$(cd "$(dirname "$0")" && pwd)"
SOURCE_LAYOUT_APP=/Users/alexlinehan/Documents/Nextstepuni-Russian-Release-20261119
SOURCE_LAYOUT_TEMP="$SOURCE_LAYOUT_APP/tmp/russian-release/lcvp-2020-numeric-controls-20261129"
node "$SOURCE_LAYOUT_HERE/prepare-cards.cjs"
test ! -e "$SOURCE_LAYOUT_TEMP"
mkdir -p "$SOURCE_LAYOUT_TEMP"
cp "$SOURCE_LAYOUT_HERE/review.html" "$SOURCE_LAYOUT_HERE/review.jsx" "$SOURCE_LAYOUT_HERE/cards.json" "$SOURCE_LAYOUT_TEMP/"
cd "$SOURCE_LAYOUT_APP"
export PLAYWRIGHT_CORE="${PLAYWRIGHT_CORE:-$HOME/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules/playwright-core/index.mjs}"
export SOURCE_LAYOUT_OUTPUT="$SOURCE_LAYOUT_HERE"
node node_modules/vite/bin/vite.js --host 127.0.0.1 --port 5743 --strictPort --config scripts/markbank/authoring/reviews/russian-resume-20261129/browser/vite.config.mjs > "$SOURCE_LAYOUT_HERE/vite.log" 2>&1 &
SOURCE_LAYOUT_VITE=$!
cleanup() {
  kill "$SOURCE_LAYOUT_VITE" 2>/dev/null || true
  wait "$SOURCE_LAYOUT_VITE" 2>/dev/null || true
  rm -f "$SOURCE_LAYOUT_TEMP/review.html" "$SOURCE_LAYOUT_TEMP/review.jsx" "$SOURCE_LAYOUT_TEMP/cards.json"
  rmdir "$SOURCE_LAYOUT_TEMP"
}
trap cleanup EXIT INT TERM
ready=0
for attempt in $(seq 1 90); do
  if curl -fsS -m 3 -o /dev/null http://127.0.0.1:5743/tmp/russian-release/lcvp-2020-numeric-controls-20261129/review.html; then ready=1; break; fi
  kill -0 "$SOURCE_LAYOUT_VITE" 2>/dev/null || break
  sleep 1
done
test "$ready" = 1
node "$SOURCE_LAYOUT_HERE/check.mjs"

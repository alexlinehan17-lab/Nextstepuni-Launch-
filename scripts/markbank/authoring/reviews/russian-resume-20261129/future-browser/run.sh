#!/bin/bash
# Run through the plans folder's tools/heavy.sh. No SEC or recording requests.
set -eu
HERE=scripts/markbank/authoring/reviews/russian-resume-20261129/future-browser
OUT=tmp/russian-release/future-browser
mkdir -p "$OUT"
export PLAYWRIGHT_CORE="${PLAYWRIGHT_CORE:-$HOME/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules/playwright-core/index.mjs}"
node node_modules/vite/bin/vite.js --host 127.0.0.1 --port 5739 --strictPort --config "$HERE/../browser/vite.config.mjs" > "$OUT/vite.log" 2>&1 &
RU_VITE=$!
stop() { kill "$RU_VITE" 2>/dev/null || true; wait "$RU_VITE" 2>/dev/null || true; }
trap stop EXIT INT TERM
ready=0
for attempt in $(seq 1 90); do
  if curl -fsS -m 3 -o /dev/null "http://127.0.0.1:5739/$HERE/review.html"; then ready=1; break; fi
  kill -0 "$RU_VITE" 2>/dev/null || break
  sleep 1
done
if [ "$ready" -ne 1 ]; then tail -n 30 "$OUT/vite.log"; exit 1; fi
perl -e 'alarm shift @ARGV; exec @ARGV or die "exec: $!"' 1200 node "$HERE/check.mjs"

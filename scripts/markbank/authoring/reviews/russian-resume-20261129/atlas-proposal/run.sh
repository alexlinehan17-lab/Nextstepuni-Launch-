#!/bin/bash
set -eu
HERE=scripts/markbank/authoring/reviews/russian-resume-20261129
export PLAYWRIGHT_CORE="${PLAYWRIGHT_CORE:-$HOME/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules/playwright-core/index.mjs}"
node node_modules/vite/bin/vite.js --host 127.0.0.1 --port 5739 --strictPort --config "$HERE/browser/vite.config.mjs" > "$HERE/atlas-proposal/vite.log" 2>&1 &
RU_ATLAS_VITE=$!
trap 'kill "$RU_ATLAS_VITE" 2>/dev/null || true; wait "$RU_ATLAS_VITE" 2>/dev/null || true' EXIT INT TERM
for attempt in $(seq 1 90); do
 if curl -fsS -m 3 -o /dev/null "http://127.0.0.1:5739/$HERE/atlas-proposal/review.html"; then break; fi
 kill -0 "$RU_ATLAS_VITE" 2>/dev/null || exit 1
 sleep 1
done
node "$HERE/atlas-proposal/capture.mjs"

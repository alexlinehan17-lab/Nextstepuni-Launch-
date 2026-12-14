#!/bin/bash
# usage: run_shots.sh <tree> <label>   (run THROUGH tools/heavy.sh): serve the tree locally, capture, stop the server
tree=$1; label=$2; S=/private/tmp/claude-501/s/308413058962/scratchpad; port=4317
cd "$tree" || exit 1
cp $S/sf-shot.html $S/vite.sf-local.config.ts . || exit 1
npx vite --config vite.sf-local.config.ts --port $port --strictPort --host 127.0.0.1 > $S/vite-$label.log 2>&1 &
vp=$!
for i in $(seq 1 60); do curl -s -o /dev/null http://127.0.0.1:$port/sf-shot.html && break; sleep 2; done
node $S/shots.cjs "$label" $port > $S/shots-$label.json 2> $S/shots-$label.err
rc=$?
kill $vp 2>/dev/null; sleep 1; pkill -P $vp 2>/dev/null
rm -f sf-shot.html vite.sf-local.config.ts
echo "shots rc=$rc"

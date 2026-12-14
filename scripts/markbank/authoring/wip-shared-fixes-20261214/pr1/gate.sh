#!/bin/bash
# usage: gate.sh <tree> <logdir>   (run THROUGH tools/heavy.sh)  typecheck, typecheck:test, lint, full vitest
tree=$1; out=$2; mkdir -p "$out"; cd "$tree" || exit 1
node --max-old-space-size=8192 ./node_modules/typescript/lib/tsc.js --noEmit > "$out/typecheck.log" 2>&1; echo "typecheck rc=$?" > "$out/_summary.txt"
node --max-old-space-size=12288 ./node_modules/typescript/lib/tsc.js --noEmit -p tsconfig.test.json > "$out/typecheck-test.log" 2>&1; echo "typecheck:test rc=$?" >> "$out/_summary.txt"
./node_modules/.bin/eslint . --max-warnings 0 > "$out/lint.log" 2>&1; echo "lint rc=$?" >> "$out/_summary.txt"
NODE_OPTIONS=--max-old-space-size=6144 npx vitest run --exclude 'test/*.measure.test.ts' > "$out/vitest.log" 2>&1; echo "vitest rc=$?" >> "$out/_summary.txt"
echo DONE >> "$out/_summary.txt"

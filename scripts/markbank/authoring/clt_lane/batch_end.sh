#!/bin/bash
# Classical Studies batch end. Run from the worktree root AFTER `clt_all.py Y L ... --write` for the batch and after
# every card of the batch has a settled heading. Arguments: the batch's sittings, "2019 hl 2019 ol".
# Stops at the first failure. Heavy checks (typecheck, lint, vitest) are separate, one at a time through heavy.sh.
#   bash ~/Documents/NextStepUni-MarkBank-Lanes-20261104/classical-studies/batch_end.sh 2020 hl 2019 hl 2019 ol
set -euo pipefail
LANES=~/Documents/NextStepUni-MarkBank-Lanes-20261104
S=classical-studies
echo '== build-deck'; node scripts/markbank/build-deck.mjs scripts/markbank/authored/$S.json | grep -v 'REPAIRED\|OVER CAP' | tail -4
echo '== filing'; python3 scripts/markbank/authoring/clt_filing.py "$@" --write
echo '== ask topics'; node scripts/atlas-model/build-ask-topics.mjs $S | tail -3
echo '== atlas known misses'
ATLAS_MISSES_WRITE=1 bash $LANES/tools/heavy.sh npx vitest run test/atlasModelChecks.test.ts 2>&1 | tail -3 || true
bash $LANES/tools/heavy.sh npx vitest run test/atlasModelChecks.test.ts 2>&1 | tail -3
echo '== showcase'; node scripts/build-subject-showcase.mjs | tail -2
echo '== landing ask topics'; node scripts/landing/ask-topics.mjs | tail -2
echo '== pictures'; bash $LANES/tools/heavy.sh python3 scripts/markbank/pictures/build.py --subject $S | tail -4
python3 scripts/markbank/pictures/verify.py | tail -6
python3 $LANES/classical-studies/merge_receipt.py
echo '== coverage baseline'; python3 scripts/markbank/authoring/reconcile.py $S --baseline write | tail -4
git status --short | grep -v '^??' | head -40

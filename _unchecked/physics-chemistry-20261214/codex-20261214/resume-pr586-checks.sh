#!/bin/bash
set -euo pipefail
npx vitest run test/atlasModelChecks.test.ts
node scripts/build-subject-showcase.mjs
node scripts/landing/ask-topics.mjs
python3 scripts/markbank/pictures/build.py --subject physics-and-chemistry
python3 scripts/markbank/pictures/verify.py
python3 /Users/alexlinehan/Documents/NextStepUni-MarkBank-Lanes-20261104/physics-chemistry/merge_receipt.py
python3 scripts/markbank/authoring/reconcile.py physics-and-chemistry --baseline write
set +e
npx vitest run test/markBankDeck test/markBankPicturesOnCard test/markBankCoverage test/atlasModel test/markBankServing test/studyclixQuestionParity
rc=$?
printf 'SUBJECT_SUITE_EXIT=%s\n' "$rc"
exit 0

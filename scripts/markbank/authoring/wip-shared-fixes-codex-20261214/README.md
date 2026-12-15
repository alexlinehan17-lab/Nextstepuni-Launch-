# Shared fixes: unchecked checkpoint, 14 December 2026

Do not merge this branch and do not open a pull request from it. It preserves work stopped by the lane rule requiring at least 8 GiB free disk space. Only 5.8 GiB was available at the checkpoint.

## Already live

PR #585 removed Agricultural Economics and Technical Drawing. Squash commit 4fc4f649db0e85b5e87fbd2ddc35f4807bc610d1; main Verify and deploy 49399771246 succeeded, including hosting and backend.

## PR2 preparation

The separate branch codex/shared-fixes-latin-greek-atlas-20261214 is at e5f94ae707. It adds ten printed question rows to the Latin/Ancient Greek source waves, regenerates the Atlas tags, and corrects Latin to 241 covered of 1,213 printed parts (30 papers, 87 excluded, 885 open). Other subjects' tags and coverage entries are identical; no card changed.

It is NOT ready for a pull request. After restoring disk headroom, rebuild the Latin and Ancient Greek Atlas models, regenerate the known-miss fixture, run its check again, regenerate showcase/landing data and complete the required preservation/deck/curriculum checks and unchanged-subject proof. Integrate current main once, regenerate conflicted generated files, then use normal required CI and squash merge. Confirm deployment before starting PR3. Follow the authoritative lane handoff and current resume notes.

## PR3 preparation

These three files are preparation only. After PR2 is merged and deployed, start a fresh branch from current main:

1. Copy english_printed.py to scripts/markbank/authoring/english_printed.py.
2. Review and apply english-integration.patch with git apply --check first. It changes only English census/reconciliation behaviour and refuses incomplete English baseline writes. Preserve later main changes; do not overwrite paper_census.py or reconcile.py with an old full copy.
3. Run english_printed.py --write to generate scripts/markbank/authored/english-printed-census.json. Copy englishPrintedCensus.test.ts.txt to test/englishPrintedCensus.test.ts and run the checks through the heavy lock.
4. Reconcile English with --open; then --baseline write, verifying that only English's baseline entry changes. Prove every other subject's deck and reconcile output unchanged against the current main base, accounting for unrelated lane work since the earlier handoff.
5. Complete checks, normal required CI, squash merge and main deployment.

Observed in read-only preparation: all 80 papers read; 3,160 printed parts; 3,105 live cards plus 55 declared identical printings; zero missing parts, orphans or unread papers. Every per-paper count matches the saved independent visual review. The three embedded Python regression scenarios pass (missing/changed/unreadable files, canonical-card removal, incomplete baseline refusal). The TypeScript tests have not run, and the committed census has not yet been generated.

The integration patch applied cleanly in --check against main containing #584 and #589. Its full source snapshots were used only for isolated preparation, never copied over the active repository.

## Local continuation

Read ~/Documents/NextStepUni-MarkBank-Lanes-20261104/shared-fixes/RESUME-CODEX-20261214.md and the original codex-handoff-2026-12-14/shared-fixes.md. Worktree: ~/nsu-design-work/shared-fixes. Never stage its three measurement scratch files. Never start Latin or Ancient Greek card authoring. Stay off examinations.ie.


## Prepared artifact checks, 15 December 2026

The reader generated `english-printed-census.json` from all 80 pinned source papers: 3,160 printed parts. The two independent-census/live-card assertions passed against that artifact and current English cards. Focused TypeScript and lint passed after correcting the JSON tuple assertion (`as unknown as`); no production behaviour changed. The three Python integration/failure scenarios had already passed against the isolated draft integration. Full in-branch integration and tests still follow PR #594 deployment.

This remains a recovery snapshot, never a release branch. The app still has its original English reconciliation and 3,105/3,105 baseline. Do not merge this branch.

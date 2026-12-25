# Mark Bank serving review — 30 November 2026

Alex requested every subject checked for completed work missing from production and
published questions which students cannot reach, with verified repairs released.
This is a serving and release review, not a new claim that every exam task has been
authored. Existing source-authoring lanes continue separately.

Baseline: main `cd09d2ef4d7e42557aaf396ae381ad9d1b4c7c7d`.

## Confirmed on production

The public production deck loaders returned **80,983 cards in 95 decks across 55
subjects**, with no load failures after correcting a missing `structuredClone`
global in the audit harness. All other browser globals used by this data-only
inspection are isolated. No student account, stored progress or UI was accessed.
The report records every fetched JavaScript asset's SHA-256.

- Japanese has 1,053 Higher and 888 Ordinary cards; no Common exam deck. Its Atlas
  topic list is shared (`common`), but the menu filtered that group out at both
  exam levels. It fell back to the curriculum, with 29 empty topics across the
  first five groups. All 637 Higher and 429 Ordinary written cards are in the
  later Written Paper — Task Types group. The 875 audio cards belong in Listening
  Studio. The initial library selection was also frozen before cards loaded.
- Every other loaded subject's written cards is filed under a heading that the
  production model menu exposes. This proves a data route, not a completed UI
  acceptance check or reliable audio playback.
- Biology Higher loads four preserved hand-built cards in addition to the 3,392
  advertised generated cards. This is a count discrepancy, not missing content.
- Physics and Chemistry is present in the subject catalog without a deck. The
  branch/source inventory must establish whether completed work exists for it.

## Visibility fixes in #463

Shared Atlas heading groups now appear at Higher and Ordinary while retaining the
cards' actual exam levels. Their label is Topics; the actual LCVP Common deck still
says Common. The library selects a populated topic when cards arrive and retains
subsequent deliberate student selections. Foundation quizzes use the available
Foundation decks for Mathematics and Irish. Card-to-Atlas links preserve the exact
booklet file ID and prioritize the requested question, including deferred papers
whose year and question number overlap the main sitting.

No exam text, marks, card IDs or design styles change in #463. Tests cover every
shipped card's menu/Listening Studio route, both Japanese levels, actual Common
LCVP, asynchronous arrival, Foundation quizzes and exact booklet/question focus.

## Review evidence and releases

Source and production match exactly at the baseline: 80,983 full card objects in
95 decks across 55 subjects. The existing app UI opened and started all 95 decks.
An isolated approved-design branch also passed all 95 deck openings/starts and
Japanese Higher/Ordinary at phone/laptop widths in light/dark (run46752254036 at
2538c6851); representative screenshots were visually inspected. That QA branch
contains #432 and must never merge into main. The design release remains separately
authorized by Alex. The original #463 head9d6bbd4ca passed all required CI checks;
latest35e722d9f also passed all required checks after #464/main9982663b.
#463 merged as cf0939b2a on 1 December at23:23 UTC; deployment verification is pending.

Completed-work discovery inspected 1,013 refs (701 distinct tips), all 55 subject
trees and 37 worktrees. Current source/runtime IDs, full hashes and reviewed source
PRs identify 462 additional completed cards: Russian10, LCVP342, Arabic110. They
are prepared in separate #468 with canonical combined regeneration, provenance,
source decisions and the full subject ledger. Older drafts, split/replaced IDs and
aliases are not automatically additional finished work. Physics and Chemistry,
Hebrew Studies and the Climate Action/Drama2027 samples have no completed authored
deck in that inventory; Agricultural Economics was intentionally removed by Alex.

## Work still required

Verify the deployed Japanese headings and practice routes after #463 deployment. Release #468 and
verify the exact production card union. Refresh active worktree/PR readiness,
including the 12 uncommitted Arabic2024 Ordinary candidates and other terminals'
finished card repairs; confirm each release against live loaders. Recording access
is separately tracked: the verified 2026 LCVP original is hosted for #468, while
remaining recordings still need verification. No source or pre-release browser
check here is described as a completed production deployment.


## Reproduction

`node --experimental-vm-modules scripts/markbank/serving-audit/capture-live.mjs /tmp/serving-live.json`

The live capture executes public JavaScript in memory with a minimal DOM bootstrap.
It reads the Leaving Cert and the Junior Cycle subject lists, and
`compare-runtime.mjs` fails when either group was not read at all.
It fails if its inspected export bindings change. It does not imitate an account
or claim to reproduce the student's exact navigation. `--retry-failures` retries
only failed decks after checking that the production entry/chunks are unchanged.

`python3 scripts/markbank/serving-audit/branch-inventory.py /tmp/serving-branches.json`

The branch inventory's counts are candidate discovery only. A larger count is not
proof of completion or permission to replace a newer reviewed deck.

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

## Changes in this branch

The menu accepts shared Atlas heading groups at Higher and Ordinary while retaining
the cards' actual levels. Its label is Topics rather than Common Level when used
for a Higher or Ordinary deck. LCVP's actual Common deck remains Common.

The library derives its initial populated topic when questions arrive, and retains
subsequent deliberate student selections. No card content, marks, IDs, concept IDs,
curriculum metadata, topic filings, CSS or layout is changed.

Regression coverage checks both Japanese levels, actual Common LCVP, every shipped
card's menu/Listening Studio route, and the library's asynchronous arrival state.
Remote CI and approved-design browser acceptance are pending. Nothing is live yet.

## Remaining work

- Finish the full local/fetched-branch and worktree inventory; compare candidate
  card IDs and content, not counts alone. Distinguish superseded drafts from
  completed work awaiting release.
- Review existing Russian and LCVP release PRs and overlapping source-audit PRs.
- Check the actual subject access/picker, menu opening and question-start routes,
  both levels and themes, including the approved design branch.
- Resolve any further serving failures, complete required checks, release through
  the authorized process, and rerun production verification for every subject.

## Reproduction

`node --experimental-vm-modules scripts/markbank/serving-audit/capture-live.mjs /tmp/serving-live.json`

The live capture executes public JavaScript in memory with a minimal DOM bootstrap.
It fails if its inspected export bindings change. It does not imitate an account
or claim to reproduce the student's exact navigation. `--retry-failures` retries
only failed decks after checking that the production entry/chunks are unchanged.

`python3 scripts/markbank/serving-audit/branch-inventory.py /tmp/serving-branches.json`

The branch inventory's counts are candidate discovery only. A larger count is not
proof of completion or permission to replace a newer reviewed deck.

## Physics and Chemistry: 2015 and 2014, both levels

Cards for the four sittings 2015 Higher, 2015 Ordinary, 2014 Higher and 2014 Ordinary: every printed part of the four papers, each answer lifted from the published marking scheme with its marks.

**Coverage after this pull request: 2,979 of 3,626 printed parts** (3,647 cards). Before: 2,625 of 3,596. The count of printed parts rose by 30 because the census of the 2010 to 2013 papers was audited against the printed pages and repaired (see below); no part was removed to make a number.

### What is in it
- **Ledgers** `pc_2015_hl.py`, `pc_2015_ol.py`, `pc_2014_hl.py`, `pc_2014_ol.py`: each prints zero PROBLEM, zero UNCOVERED and zero TOTAL lines in check mode.
- **Reader passes 7 and 8** (`pc_scheme.py`, `pc_paper.py`, `pc_cards.py`, `pc_all.py`). Every sitting already written (2014 to 2026) is rebuilt card for card under two hash seeds: zero differences.
- **Census repairs** (`paper.py`, `paper_census.py`), each gated to one Physics and Chemistry sitting with a dated comment: 2012 and 2013 (both levels), 2010 and 2011 (both levels). 2011 Higher Q3(b) prints no ask and no mark (it is a lettered lead-in to (c) to (e)); it is not counted as a part and its words are the stem of those cards.
- **Pictures**: 48 hand cuts for the two years in `page-choices.json`, every one drawn and looked at as the card stacks it; 140 ledger crops looked at. Six cards whose words name a figure they do not need are listed with the reason in `residue.json`.
- **Filing**: every new card filed under one of the subject's 28 Topic Atlas headings. Topic Atlas questions for this subject with no card: 144 before, 96 now (2010 to 2013 remain).
- **StudyClix parity**: the 2014 and 2015 headings read part by part; two infrared asks re-filed by reading (2015 Higher Q3(c)), the remaining differences pinned.

### Checks run locally
- `pc_all.py` check mode: 0 / 0 / 0 for all four sittings.
- Reproduction of the written deck, seeds 0 and 1: TOTAL DIFF 0.
- `pictures/verify.py`: clean for this subject; receipt merged.
- `reconcile.py physics-and-chemistry`: baseline written (3,647 cards, 2,979 of 3,626).
- Deck, pictures, coverage, Atlas model, serving and StudyClix tests: no failing line names this subject (other subjects fail only in the sparse local tree); typecheck passes locally.
- Card photographs: all 40 original captures inspected (ten cards × laptop/phone × light/dark) in the current approved design. Fixed four mirror stems that inherited unrelated prism context and removed an adjacent mark allocation from the radon graph. All 20 replacement captures for those five cards inspected on head `8d220c0814`; pass at both sizes and themes. Review receipts: lane `codex-20261214/photo-review/REVIEW.md` and `photo-review-fixes/REVIEW.md`.
- Final local suite: 353 tests passed. The 37 failures are missing other-subject image assets in the sparse worktree; no failure names Physics and Chemistry. Full-tree CI remains required on the latest head.

### Shared files touched
`scripts/markbank/authoring/paper.py`, `paper_census.py` (sitting-gated tables only; every other subject's census is unchanged), `scripts/markbank/pictures/page-choices.json`, `residue.json`, `verify-receipt.json`, `scripts/markbank/coverage-baseline.json`, `test/fixtures/atlasModelKnownMisses.json`, `test/fixtures/studyclixModelTopicDifferences.json`.

No live card id, concept id or mark changes.

Continued from Claude’s handoff by Codex on 14 December 2026.


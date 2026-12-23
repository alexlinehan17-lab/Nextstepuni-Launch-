# Arabic 2016 release source evidence

- 34 Higher + 34 Ordinary printed parts, paper and scheme matched by question/letter.
- All ten underlined-word crops rendered in source-review; inspect each before copying to public.
- Higher scheme PDF p4: Q5 three row names include trailing punctuation; preserve labels.
- Higher scheme PDF p9–10: Q10 typed underline is not an answer; Q10 total cannot price Q11(a).
- Both levels: Q11/Q12 notes preserve the two marks for ending and one for justification.
- Ordinary scheme PDF p9: Q11(e) accepted alternatives belong to that part, not a sixth answer.
- Ordinary scheme PDF p8: Q9(c) printed arithmetic error explicitly disclosed, 23+7+5=35.
- Higher paper PDF p9: Q12 tariff omitted by print; source scheme gives five at 3.
- Madda recovered only by geometric orphan placement onto a unique alif/lam-alif. Three live cards deliberately change; other non-note live fields must match exactly.
- The 60 live note restorations were checked against twelve source notes; source-review/notes.json records files/pages/hashes.

Do not release until all full source pages, crop boundaries, independent third topic reading, build and live-card proof, checks and current-design screenshots are complete.

## Review completed so far

Read both 2016 papers' question/passage pages 2–11 and all answer-bearing scheme pages 3–11 against the 68 cards. Preserved the Higher Q5 typo, Q12 printed tariff omission, all grids, both parsing tables and accepted alternatives. All ten new underline crops and six repaired live punctuation crops were inspected and accepted with clear edges. The twelve additional pages were inspected: the 2017–2019 shared 70-word instructions, 2022 Ordinary Q4/Q9(c) raised letters, and 2025 Ordinary Q15 raised letters all match their printed source.

Detached-mark source review is now queued: 48 changed word occurrences on 39 new/live cards, in `mark-review-input.json`. Retain the three old source-repair entries until the current reader proves their exact after text; current trial produces all three correctly, so the trial repair file removes those redundant entries.

Current proof: 750 authored, 68 new, 576 prior authored objects exact, 106 deliberately changed. Six live PNG crops also change (five overlap authored note repairs). No existing id, concept, topic, reference or total marks changed. Source/screen/build/filing gates remain open.

## Detached mark source check — 14 December 2026

Inspected all six contact sheets in `mark-review/` (48 changed word occurrences, 39 cards) against the before/after list. Each restored hamza, short vowel, shadda or tanween is visible in the selected printed source line; no mismatches found. The sheets identify card, field, paper/scheme and PDF page; `receipts.json` retains the source path and line rectangle. This accepts the printed-word restoration only; card-screen checks remain pending.

## Attached source-reader boundary gate

The card-only review did not prove the full source reader. Work A is held for 59 explicit source bindings. Applying those virtually to this stage leaves 42 unbounded contexts among this release’s new/changed cards (26 new 2016 contexts and 16 existing-card repairs). `../source-boundaries-B/` prepares their own-question/shared-context regions, still to render and inspect. After A is live, regenerate the 2016 author/proof from its new boundary map and add these reviewed bindings; the current cached preservation proof and prepare-release assertions are intentionally stale until rebased. Five live answer-word repairs also require the coordinator list review in ANSWER-REVIEW-TASK.md; the topic third reading remains separate.

## Attached-reader boundary review, 14 December 2026

Inspected all 24 sheets / 82 candidate regions for 42 sources (26 new, 16 existing repairs). Regions 22 and 44 were blank end sheets and are removed; the 80 retained regions preserve all required context and only each own question. Scratch author now includes the accepted A and B boundaries: 750 cards, same 106 deliberate changes / 576 unchanged / 68 additions. The proof is rebased to A's corrected authored content and must still be bound to the deployed #590 commit. No B release code is applied yet.

## Release preflight, 15 December 2026

All source and independent decisions above remain accepted. The evidence-only preflight passes against reviewed A head6e9f:682 prior records matched,106 deliberate repairs,576 exact records,68 new;16 crop hashes,all five independent answer decisions and22 settled topic readings verified. Preparation now completes every guard before the first worktree write. Actual application, filing, generators, current-design card/source-reader checks, CI and deployment still await A live.

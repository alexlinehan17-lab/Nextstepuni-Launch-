# Additional Link Modules check against every source ask

This review-only audit complements the shared printed-part ledger. It changes no application or shared code. The coordinator owns #440, which adds the two deferred booklets and prevents cards crossing between June and deferred sittings. Its 820 printed parts and the 905 paper-derived asks measure different things: 95 additional asks share a printed part, while ten extra printed-part entries arise from three optional term lists and the reported 2010 reader fault. The net difference is 85. No new denominator is inferred from card arrays.

The explicit source-ask audit uses the 19 dated paper censuses and their verified file hashes as its denominator. A separately reviewed binding assigns each of the 905 asks to its exact card ID. Each card must retain the corresponding concept, year, sitting, question reference, mark allocation, source question text and original-page link. All card identities are checked for duplicates and orphans. Exclusions cause failure. A sibling card cannot stand in for a missing separately marked ask.

The checked question words include the newly inspected 2020 B1 term order. `bindings-with-term-order-fix.json` records that single update to the previous binding evidence. `candidate-905-with-term-order-fix.json` combines the prepared coordinator rulings with that source-layout correction; it is not a deployed deck.

`capture-generated-cards.cjs` reads the exact committed generated TypeScript deck, checks its SHA-256, loads its CARDS export and records the coverage fields. The runtime snapshot is independent of the author's JSON. `runtime-snapshot-manifest.json` pins each original commit and generated path. Full answer correctness, headings, source playback and deployment are separate requirements and are not claimed by this check.

Run the probes through the shared wrapper:

```sh
bash /Users/alexlinehan/Documents/NextStepUni-MarkBank-Lanes-20261104/tools/heavy.sh python3 run-coverage-probes.py
```

The probes compare the complete prepared draft, actual observed main and the frozen #386 submission. Each of the 183 real cards in multi-ask groups is deleted in turn and must expose its exact missing source ask. Seven additional negative checks change a deferred citation, year, mark or concept; duplicate a bound card; add an orphan; and add an exclusion. Results are written beside this file. A prepared-draft pass is not live completion.

After the evening freeze, the sitting workflow can run this additional check on each actual generated deck alongside the existing ledger, with all incomplete asks reported until every batch lands. The coordinator can review this subject-owned check without changing the shared census model.

## Executed results

The run completed through heavy.sh on 29 November. These are source-ask coverage checks only:

| Input | Generated or prepared cards | Covered source asks | Open source asks |
|---|---:|---:|---:|
| Observed main `eb6f666d1060544fd74cb9206c82350fc74def1a` | 518 generated | 461 / 905 | 444 |
| Frozen #386 `bf227d71c9e3f48ee0011f460a6ddee9fe717fdb` | 563 generated | 506 / 905 | 399 |
| Complete prepared draft | 905 prepared | 905 / 905 | 0 |

All three inputs have zero exclusions, orphans, duplicate identities and unread records for the 19 available written papers. Actual main and #386 correctly fail completion because asks remain open. All 183 real multi-ask-card deletions and all seven other negative checks were caught. The per-sitting breakdown and exact missing/mismatching asks are in each result JSON. Neither the 905 draft nor this check is claimed to validate every answer, filing, recording or live deployment.

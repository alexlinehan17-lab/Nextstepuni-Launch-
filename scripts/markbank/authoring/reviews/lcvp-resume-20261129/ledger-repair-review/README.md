# LCVP automatic ledger does not yet cover the measured scope

The source readings count **905 asks in 19 available written sittings**. The current automatic ledger counts **730 leaves in 17 June papers**. The difference is 75 net June asks plus the 100 deferred asks omitted entirely. The per-paper differences and exact source evidence are in measurement-comparison.json. This is not a request to change a counter to 905: the ledger must independently represent and match every source ask.

At main 98fe2418c, census_lcvp reads only year-cl-paper.pdf. The shared reconciler's deferred-subject list also omits LCVP. Its generic reference parser removes the “— Deferred sitting” suffix, so an LCVP deferred card can be matched to June. Merely adding two census papers would still leave that routing unsafe. The actual unchanged reconciler was exercised with one real 2023 deferred A1 card and source-based question fixtures. With only June in the supplied census it incorrectly reports June covered and no orphan; with both sittings present it reports two asks covered by that one card. `deferred-cross-coverage-result.json` preserves the complete inputs and results. This is a focused reproduction, not a full-subject run.

Proposed repair for coordinator review before any shared change:

1. Use an LCVP-only audited task census from the original independent source readings, including their paper/scheme pages, hashes, separately assessed boundaries and the final 19 November rules. Keep 2011 at 45 and 2023 deferred at 52. Do not derive the denominator from candidate cards or accept a bare per-paper total.
2. Give June and deferred separate source identities and validate both the card ID and citation. The existing 2022/2023 original source pairs and saved 2024/2025 absence evidence remain explicit.
3. Bind each existing/new card to its exact source ask. Preserve every existing ID/concept. A whole printed reference must not silently cover several separately assessed asks after a required split; shared-award cases need explicit source evidence rather than blanket prefix coverage.
4. Reconcile all 19 sittings and both Atlas directions, with no excluded, orphan or unread paper concealed by missing inventory. Check deletion of an individual split/deferred card is reported as an open ask; reject June/deferred cross-coverage and inconsistent sitting labels.
5. Keep every other subject's output byte-identical, show that comparison to the coordinator, then let the subject's normal generation write its baseline. No shared code, baseline or application card has changed in this packet.

This blocks a truthful final whole-subject reconciliation; it does not reopen the already verified 2014 batch.

# Shared Select all does not select component marks

The real review screen reproduced a scoring failure on the corrected 2011 source fixture: open `lcvp-2011-cl-a6`, reveal, press **Select all — I had them all**, then press Got it. The result is **0 marks claimed out of 4**. The inspected screenshot still shows both response controls at zero. A1, which has a single ordinary point, selected correctly before this case failed.

`claimAll-source.txt` records the current implementation. It sets `all[rowId] = 'yes'` and bounded-menu picks. It does not set the `partClaimId(rowId, part.id)` keys that `partsMarksClaimed` reads. The fixture, failed browser result and unchanged source hash are preserved here. SessionScreen bytes match the observed main reference in `preparation.json`.

Coordinator action: repair the shared Select all behavior so it sets each component to its printed maximum, retaining bounded options, route rules and ordinary rows. This is a shared-code item under PLAN section 8; Codex has made no shared edit. The later individual-control check is a separate investigation and cannot turn this failed bulk-control result into a pass.

The evidence concerns one future card in the actual component. It is not a production-wide reproduction or approval to change another subject's cards.

Accounting current-frame review, 10 December 2026

This staging folder is a review harness, not a product branch. Copy its named files onto a QA-only branch based
on the integrated immutable PR #522 head once Serving posts it. Set ACCOUNTING_SOURCE_HEAD in the workflow to
that exact forty-character commit, never a moving branch. Never merge this QA branch.

The source contract retains all 24 independently accepted complete authored objects from 03ca724e and the
SHA-256 of every one of the 32 original PDFs. The preparer imports both production loadAuthoredCards and
loadCards, checks the authored objects against that source contract, then freezes the actual served objects
after current picture augmentation. It also checks that the complete production tree is unchanged from the
release head; only this harness and its workflow may differ.

The current-source gate finding is in ../current-picture-gate-finding.json. Claude owns the shared generator
repair. Until it and the subject picture regeneration are included, the preparer's inline-context assertion
must fail. Do not waive it or inject displayInline in the harness to make captures pass.

The browser script checks each of 24 cards at 390 × 844 and 1280 × 800, light and dark. It captures the full
question/context and untouched marking guidance; then top/bottom views of partial, cleared and fully claimed
states. Original readers are captured at 100%, plus both horizontal pan edges at 200% on the phone. Assertions
check every exact row and published score, and confirm the approved ABC Diatype Regular face has actually
loaded in the reader rather than accepting a CSS family name alone. Original PDFs are supplied only after hash checks. Synthetic callbacks
record results without writing a student's data. These are desktop-browser viewport checks, not a real iPhone,
authenticated saved Study session or live deployment acceptance.

The remote workflow partitions the exact 24-card manifest into six deterministic batches of four cards, with
two jobs at a time. Each job records its four IDs and 16 unique card/viewport/theme cases in review.json and
uploads a separate artifact. Completion requires all six matching-source batches and all 96 unique cases;
one passing batch is not acceptance of the other cards. This bounds the artifact downloads for local review.

Passing automation is not visual acceptance. Inspect the question, context, full guidance, necessary reader
boundaries and control states, keep the exact screenshot hashes, and write actual observations separately.
Previous 295fb/7cbb captures remain historical. Do not erase or relabel them as current-frame evidence.

Local heavy commands must run through the shared heavy.sh, with the disk reserve respected. The intended full
run is on GitHub Actions because local disk is currently below the reserve. No npm install/build/browser has
been run from this staging folder.

Disk incident constraint, 10 December 15:45 UTC: keep local free space above 4 GB for all work, and above
8 GiB for heavy work. Check df before downloading any artifact. Do not fetch, unshallow, make a full checkout
or download artifacts that can pull gigabytes onto the Mac. Review evidence must be downloaded in bounded
parts only when both the compressed download and extraction fit above the reserve; a remote run passing
does not authorize an unbounded local artifact download. Broad historical Git searches can trigger promisor
fetches and must not be used. The prepared workflow has not been launched.

Source-scale successor: 591f8f7a66ce66f1afaabea3b1bb0e0a25f8a8b8. Adds common-width assertions for all nine affected cards both inline and in the original-question reader at every reviewed zoom. All prior source/object/state assertions remain intact. Never merge this QA branch.

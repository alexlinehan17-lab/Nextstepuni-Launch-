# Accounting: 24-card draft repair

Rebuilds exactly 24 reviewed Accounting tasks from base `db678`: 23 priced-row repairs and the 2015 Ordinary Q6(a) source-context control. All 81,655 other runtime objects, deck metadata, card order, menus and filings are unchanged. Generated outputs were rebuilt with the canonical compiler and row author.

The checkpoint pins every product input/output and evidence byte. Large receipts are lossless gzip; both compressed and original hashes are recorded. Original source contracts and negative compiler checks are immutable historical evidence from `8e28`. The narrow local checks pass 346 tests, application/test types and scoped lint. Initial missing sparse-checkout fixtures are documented with failed logs retained.

This remains a draft. The approved-frame remote 96 cases passed, but only 208 of 1,210 native sheets have actually been visually inspected. Independent original-first source review, remaining approved visual inspection, component-semantic reconciliation, latest PR checks and live verification are pending. Design PR #432 and QA branches must not be merged as part of this repair.

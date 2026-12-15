# Physics and Chemistry independent filing review

PR6 is the first priority, then PR7 and deferred. CARD-STANDARD §9 requires an independent second reading when the part-level crosswalk and Atlas question do not agree uniquely with the chosen filing, with a third reader settling differences. The existing owner read every ask; no independent result was found for these packets. These are missing release gates, not completed reviews.

- PR6: 308 of 562 cards need a second reading; 254 have matching unique evidence. Input `pr6-second-reading-input.json`; output `pr6-second-reading.json`.
- PR7: 328 of 604 need a second reading; 276 have matching unique evidence. Input `pr7-second-reading-input.json`; output `pr7-second-reading.json`.
- Deferred: all 144 need a second reading because no deferred Atlas question mapping exists. Input `deferred-second-reading-input.json`; output `deferred-second-reading.json`.

Use an eligible existing terminal. Do not start a helper or change subject ownership. Read the chosen input and `standard-model/stage1/READING.md`; do not open first-reading, evidence-audit, current filing or prior proposal files. The input supplies exact current card text, published rows, local PDFs and verified figure paths/hashes. Hints are evidence, not decisions. Every required ID needs a permitted heading and a reason of at most 12 words. The source owner alone compares and integrates; a second reader is ineligible for a later third reading of those cards.

PR6's actual committed catalogue is used, not older review-image metadata. PR7 uses the latest 604-card runtime draft and its embedded figure metadata, not obsolete 602-card drafts. Every required figure exists and its recorded MD5 matches. No generation, source download, source edit, CI run or release mutation is needed for reading.

No review assignment or delivery is claimed by this request. Do not duplicate the separate 23-card live third-reading task.

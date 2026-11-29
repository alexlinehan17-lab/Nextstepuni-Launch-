# First actual generator check, 29 November 2026

The unchanged main builder at a2c2c1025d4682a4aed9a07ec4d8ce8297402199 builds 43 of the 48 preserved draft cards. This is a failed check, not a pass or reconciliation.

Four cards fail criterion-parts validation: lcvp-2010-cl-a8, lcvp-2010-cl-c3b, lcvp-2010-cl-c3d and lcvp-2010-cl-c5c. The shared singleton-parts issue is already with the coordinator.

lcvp-2010-cl-c3a fails the standalone question check because its draft questionText is only “CV”. The printed instruction remains in its stem. Restore the exact printed instruction in the question before the next check; preserve this original input and failure evidence.

The helper now follows the coordinator's 21 November 13:00 power ruling: work may continue while awake above 25%; the prior AC-only hold was too strict. Alex withdrew the disk stop rule on 29 November. Heavy commands still use tools/heavy.sh.

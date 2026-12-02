# Isolated reader review — NEVER MERGE

This branch contains the separately gated design/screens work (#432). It is only for screenshots and interaction checks. Each enabled batch restores canonical card/assets directly from its pinned release head before the test. The real SessionScreen uses noop save callbacks and reduced-motion preference, with no CSS/RAF overrides. No accounts or production writes. Source loading and every page must complete; technical pass is followed by independent visual inspection.

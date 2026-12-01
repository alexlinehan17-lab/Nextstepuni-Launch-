# Classical approved-design verification only

This branch contains design/screens (#432) and MUST NEVER MERGE.

The review opens the real app through its existing localhost demo account and Topic Atlas card route. It does not change application UI or write production student data. Exact generated deck files come from the release heads pinned in CLASSICAL-QA.json. The two batches are checked separately: 28 source corrections first, then seven new cards using their exact complete generated Ordinary module. No generated arrays are merged by hand.

Each card opens at phone 390×844 and laptop 1280×900, in light and dark. Phone safe areas are 59/34. The runner checks exact question presence, horizontal overflow, actual source rendering and marking-scheme reveal. Question, answer and source-reader captures are retained for visual inspection. A successful runner is not by itself visual acceptance, independent source review, scoring acceptance or live confirmation.

The 25-category and section 11 evidence is on the respective release branches. Shared discursive/open-example scoring remains with #461. Neither release is declared ready by this verification branch.

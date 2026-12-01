# Maths own-question release handoff

Four existing 2012 Project Maths tasks retain their exact wording, identities, marks, scales and solution figures. This source-only patch extends the existing source reader with optional inspected question/marking regions; it imports no design styles or audit-only reader features.

- Ordinary Q5(c): the question figure/reader retain f’s graph, the straight-line definition and both given g values, and all of(c). The separate draw-g task is removed. Scheme11/29 retain all own algebra methods and5C credit notes.
- Ordinary Q7(a): the reader retains Clark’s rule, definitions and complete dose task, excluding Young’s-rule(b). Scheme14/31 retain its solution and10B* notes.
- Ordinary Q7(f): retain its question/chart and measurement mode. Scheme16/31 show its own BSA solution and5C* notes; the shared once-only units/rounding condition is retained separately. The scheme’s worked chart line for(g) is excluded.
- Foundation Q6: all five printed parts remain one25D task, with question pages8/9 and measurement mode. Scheme12/13 retain all solutions/the complete graph;26 is clipped to Q6, excluding Q5. Published awards remain0,15,19,22,25.

Ordinary general marking rules24 and Foundation21 remain complete. The neighbouring all-question allocation-index pages25/22 are removed only from these four cards; own task credit notes already show their scales. The region validator rejects incomplete page mappings and invalid geometry. Both the modern scale and older step-mark reader paths honour optional regions, without widening task pages when general pages are added.

Original PDF hashes, every exact rectangle and inspected crop hash are in review.json. The guarded replay accepts either this branch’s older wording or the reader’s independently restored wording, preserving whichever is present. It updates only region fields/the Q5(c) image digest. The two paper authoring declarations also reproduce all62 review records exactly with these regions.

Validation: canonical build5188/drop0; all5188IDs/order retained;5184card blocks byte-identical and only the four reviewed records change. All294distinct tests across7files pass, including the3repository-required suites and8new reader/scoring checks. Configured test types, targeted lint and guarded source/pixel replay pass. Existing Paper Trail source-association warnings on this older portable base are separate from the successful deck build; regenerate on the reader’s restored inventory.

Apply the source commit only to the final Maths reader branch; regenerate its cards and scoped content hash there. The separate generated checkpoint records this older base and must not overwrite restored question text. Dependency: sourceBindingRegions.mjs and its validation tests from174ac409 (already supplied for Construction/#442). Replay with python3 scripts/markbank/authoring/maths_boundaries_20261201.py; --write reproduces exact fields, retaining reviewed wording and pinned inspected image bytes.

Current approved phone/laptop/light/dark review, final-main checks, release and live confirmation remain required. This is not a main merge or visual/live acceptance claim. Never merge a QA branch containing#432.

Runner portability: PNG compression bytes may differ across platforms even with the pinned image-library versions. Replay therefore requires the saved inspected asset SHA256 (and Maths MD5) to remain exact, and every decoded pixel, mode and dimension of the fresh original-PDF render to match it. It retains the inspected bytes; it never replaces or tolerates changed source pixels. The assets must already be present from the reviewed source commit.

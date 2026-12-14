# 2022 deferred Higher census review — 14 December 2026

All printed question pages 2–11 rendered and read in this session. No SEC request.
The initial 91-leaf trial misses the first two romans of the Q2 and Q3 runs.
The four exact source fragments in inline-proposal.json, tested by an in-memory
table override only, produce 95 leaves and zero continuity flags. No shared reader
or census file has yet been changed for this sitting. Gate these fragments to this
exact deferred source, never June 2022.

Manual census counts by question: 1=18, 2=6, 3=7, 4=4, 5=3, 6=7,
7=19, 8=4, 9=8, 10=7, 11=5, 12=7; total95. Four newly recovered leaves:
Q2(i)/(ii) and Q3(i)/(ii), continuing the roman runs already counted.

The initial source audit provisionally counted105 by treating every inline roman
as a leaf. That was corrected using LEDGER-NOTES-R6.md’s explicit census convention:
romans inside a sentence of a letter the census holds whole stay one leaf. Thus
Q6(d), Q7(j), Q8(a), Q11(a), Q12(b) remain whole census leaves. Their individual
priced asks must still be separate cards where the scheme assigns marks one to one.

Further source handling before release:
- Q12(b)'s chloride/crystal-structure and low-solubility/justify asks are left
  in paper.Paper.stems because this question prints no per-part closing mark.
  They must remain on the appropriate final roman/card split, not disappear.
- Q12(d)'s entire ethanol calculation and final exothermic/justify ask are likewise
  in stems after the sealed definition. Keep the actual source words and equations,
  stopping before the page footer and copyright page. Every part carries 22 marks
  under Q12's shared rubric.
- pc_scheme.Scheme._leaves currently calls census_merged without its deferred
  file and can therefore use June's part layout. Correct it for deferred input.
- Add census_pc_deferred, reconcile's deferred list/regex, deferredIds.mjs entry.
- Initial authoring trial is only 85 cards/680 marks, 75/91 and 21 problems;
  deferred-2022-initial.txt contains units and diagnostics. None is authored.

Coverage releases remain ordered: #586, 2012/2013, 2010/2011, then this sitting,
then the separate live fixes. This audit is preparatory work while CI runs.

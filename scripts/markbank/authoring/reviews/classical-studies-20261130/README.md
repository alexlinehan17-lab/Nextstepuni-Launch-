# Classical Studies source measurement

Codex began this independent measurement on 30 November 2026, from main
`cd09d2ef4d7e42557aaf396ae381ad9d1b4c7c7d`. The coordinator's 2,599 asks and
115 old exclusions have not yet been independently re-counted here.

The saved SEC listing identifies 33 English question papers, 33 associated
illustration booklets and 33 nominal English schemes for 2010–2026. The 2011 Ordinary scheme entry
was subsequently found to contain an alternate question paper; see the source
issue below. The inventory
checks source hashes and page counts, not question coverage. No live card,
shared code, generated application data or original source file changes.

The initial inventory found five illustration PDFs absent from the local corpus: 2016 Ordinary,
2017 Higher, 2020 Higher, 2021 Higher and 2023 Ordinary. A local Documents
filename search found no alternate official-named copy. These are local
source gaps, not evidence that the SEC did not publish the booklets.
All 33 question papers and schemes were present. That initial inventory made no network requests. The later hosted-source recovery below clears those five local gaps.

The saved 31 August listing has no Classical Studies 2022–2025 deferred entry
and no 2020 Ordinary entry. The exact saved records and deferred-view coverage
are retained. This does not establish current archive availability.

The 2024 Ordinary illustration booklet is officially named
`LC008GLP0004BV.pdf`; its archive label lacks “Picture/Illustration”. The
initial label-based inventory failed its alias hash check. The correction
preserves that official name and uses a verified local reader alias. Its
failure and correction are recorded in `inventory-correction.json`.

`prepare_reading.py YEAR LEVEL` renders every source page and extracts text
without using the existing ask parser. Run it through the plans folder's
`tools/heavy.sh`. Rendered pages are temporary; the source hashes, text,
independent reading ledger and any parser comparison are retained here.
Preparation alone is never recorded as a complete paper reading.

## First four papers read

| Sitting | Asks counted from paper and scheme | Raw reader rows | Unique reader keys |
|---|---:|---:|---:|
| 2026 Higher | 33 | 34 | 34 |
| 2026 Ordinary | 41 | 45 | 44 |
| 2025 Higher | 33 | 37 | 37 |
| 2025 Ordinary | 49 | 43 | 43 |
| Total | 156 | 159 | 158 |

Each sitting directory has its full source text/hashes, independent hand ledger,
reading notes, exact reader-count comparison and selected source-page renders.
The reader ran only after the source count was recorded. These are first-reader
records for coordinator review; the existing parser comparison is not an
independent second reading. No card, filing, shared reader or application data
is changed. At that checkpoint, twenty-nine question papers remained to be read before authoring.

The most significant diagnostics are the false 2026 Higher question from
answer-space furniture; the duplicate 2026 Ordinary direction; separately
marked facts lost inside combined parts; choice prompts split into compulsory
rows; and the missing second 2026 Ordinary Q9 illustration page. The 2025
Ordinary scheme mislabels the Pantheon image. Details and source pages sit
beside each ledger. No correction to an existing live card is implied by this
source-evidence pull request.

`first-four-integrity.json` verifies all 12 source PDF hashes, the extracted
page sequences, unique source addresses, the exact reader-count bridges and
Section A totals. It does not prove authoring, Atlas coverage or live status.

## Further source reading

2024 Higher is read: 39 asks versus 37 reader rows. The three fixed numbered
architectural targets and four temple/patron facts have separate printed
marks; the two matching-table alternatives and three leadership prompts
remain choices. Full source evidence and the exact count difference are in
`2024-hl/`. Q14/Q16 each share 80 marks between two printed parts without
an allocation. This brings measurement to five of 33 papers, 195 asks,
zero new cards, with 28 papers still unread at that checkpoint.

`measurement-progress.json` calculates the cumulative total from the saved
ledgers. It records the correction of a progress-only arithmetic error:
156 + 39 = 195; no individual paper ledger changed.

2024 Ordinary is now read: 52 asks versus 46 unique reader rows. The exact
bridge, separate-question versus matching boundaries, printed Mercury example
and Q4(b) nine-mark/ten-band conflict are retained in `2024-ol/`. At that checkpoint, six
readings totalled 247 asks, with 27 available papers unread.

`verify_measurement.py` checks saved source hashes/page sequences, unique
addresses, reader-count bridges and Section A totals and calculates cumulative
progress. Run it through `tools/heavy.sh`; its passing result is evidence
integrity only, never independent confirmation of a human count or live coverage.

2023 Higher is read: 53 asks versus 37 reader rows. Its fixed numbered god
facts, seating areas and separate text responses explain the main differences.
The scheme names Q13/Q16 as subdivided but the paper labels Q14/Q16; the
conflict and shared totals are retained. At that checkpoint: seven of 33 papers,
300 asks counted, zero new cards, 26 available papers unread. The 2023
Ordinary illustration booklet was then restored as described below.

## Hosted illustration sources recovered

All five missing local Paper X files were recovered from the app's existing
Firebase Storage corpus: 2016 Ordinary, 2017 Higher, 2020 Higher, 2021 Higher
and 2023 Ordinary. Object identities and expected sizes came from the existing
Classical Studies entries in `paperTrailData.ts` and the app's public addressing
function; no SEC request or recording download was made. All five returned
PDFs with the expected byte counts and verified metadata MD5 hashes. Their
covers were rendered through `tools/heavy.sh` and inspected for year, level
and Paper X identity. SHA-256 values, source URLs, HTTP metadata, cover text
and screenshots are retained in `hosted-source-recovery.json` and
`recovered-source-covers/`. These are source identity checks, not complete
readings of those sittings.

The refreshed inventory now has all 99 listed PDFs locally (33 question papers,
33 schemes and 33 illustration booklets), 1,524 PDF pages, zero missing local
files. Existing files were not overwritten. The original missing-file evidence
is preserved in commit `a1201422fd81aa055b4a93e801fd41f792e65b9d`;
`previous-source-register.json` is still a historical source register. The
saved archive's 2020 Ordinary/deferred absences still need current verification.

## Eight source readings complete

2023 Ordinary adds 54 asks versus 52 reader rows. Its five separately marked opinion/explanation pairs, fixed text fields, true/false grid and diagram/prompt choices explain every difference. The 30-mark Q11(b) structure, conflicting descriptor heading and Horace attribution are retained. The purple region in Image Z appears in both PyMuPDF and PDFium; both renders are retained for source-figure review.

At the eight-paper checkpoint, measurement was **354 asks from eight of 33 available papers**, zero new cards, **25 unread**. All 24 complete-reading PDF hashes, page sequences, unique addresses, count differences and Section A totals pass. All 99 listed sources are local. Next: 2022 Higher. Source reading precedes authoring, and these records still need independent second review.

## First older-structure paper read

2022 Higher adds 99 asks across 88 printed parts. All forty 50-mark question groups and all 88 printed-part marks/pages check against the manually saved ledger. The eight fixed-response splits, the shared potter-related cap and the fifteen/twenty-mark frieze conflict are documented in `2022-hl/`. The review-only integrity helper now supports explicit topic/question total checks; all eight previous reading ledgers are byte-identical.

At that checkpoint: **453 asks from nine of 33 available papers**, zero new cards, **24 unread**. All 27 complete-reading source PDF hashes and both paper structures’ mark-total checks passed.

## 2022 Ordinary source reading

`2022-ol/` records 115 independently counted asks across 110 printed parts. The unchanged reader finds all 110 parts with matching totals/pages; five fixed-response boundaries add five asks. Keep the explicit independent-review notes for those boundaries, the Propertius request/recipient task and Plato class lists. The Oedipus/Jocasta pair shares fifteen with the printed 8+7 left unassigned to either named person. The review-only helper counts that shared group once. No earlier reading ledger changes.

The source’s Pharsalus components total nineteen beside twenty, and its music answer gives 10+10 followed by ten while the paper prints twenty. Both conflicts are retained. The scheme references an appendix which is absent from the provided PDF. Source page renders and full text are pushed; no card or shared reader changes.

At that checkpoint: **568 asks from ten of 33 available papers**, zero new cards, 23 unread. All thirty complete-reading source PDF hashes, source addresses, count differences and question totals passed.

## 2021 Higher source reading

`2021-hl/` records 100 independently counted asks across 86 printed parts. All parts match the reader’s marks and pages; nine response boundaries add fourteen asks. The Oedipus/Tiresias and two-work response groups retain unequal point values without allocating them to named targets. The vase activity has an answer but no allocated mark after the two five-mark names; it remains in the count. Independent boundary review is still required.

Five printed paper/scheme mark conflicts are retained: T1(i)(a)/(b), T4(ii)(b)/(c), T4(iii)(b). The actual appendix and all illustration pages are inspected. The review-only helper checks a source block with some assigned and some unassigned requests without inventing a zero or adding to its printed total. All earlier ledgers and application/shared-reader bytes remain unchanged.

At that checkpoint: **668 asks from eleven of 33 available papers**, **zero new cards**, **22 unread**. All 33 source PDF hashes, source addresses, count differences and question-total checks pass. All 99 listed source PDFs remain local. Next: 2021 Ordinary, then remaining papers before authoring. Independent second review, current archive verification and Russian/LCVP release/shared repairs remain.

## 2021 Ordinary source reading

`2021-ol/` records 113 first-reader asks across 104 printed parts. All 104 marks/pages match the unchanged reader; six response boundaries add nine asks. Named people and qualities retain shared unequal marks without invented allocations. The food/housing/property mapping and description/portrait boundary require independent review, alongside the supported-identity questions kept together. The Parthenon scheme prints 7+6+6 beside twenty; both source figures are retained. One reader row absorbs the page footer.

At that checkpoint: **781 asks from twelve of 33 available papers**, **zero new cards**, **21 unread**. All 36 source PDF hashes, source addresses, count differences and question totals pass. All eleven earlier reading ledgers and application/shared-reader bytes are unchanged. Next: 2020 Higher, then the remaining source readings before authoring. The saved archive has no 2020 Ordinary entry; current archive verification is still required.

## 2020 Higher source reading

`2020-hl/` records 95 first-reader asks across 87 printed parts. All 87 marks/pages match the unchanged reader. Five response boundaries add eight asks: the two leaders' preparations, vase identity/use, building identity/location, two sculpture eras and five specified plan labels. The leaders retain shared fifteen marks with 8+7 unassigned to either name. Chosen themes, printed alternatives, supported opinions and discursive marking criteria remain whole tasks.

The Sallust answer's listed points add to nineteen beside twenty. T10(iii)(c) prints ten on the paper but five in the scheme. The Erechtheion answers give contradictory colours/materials for the frieze. Exact source wording and renders are retained; no live-card mark or answer change is implied. Two reader rows absorb page footers. Appendix 1 and all seven illustrated Paper X pages are inspected.

Current measurement: **876 asks from thirteen of 33 available papers**, **zero new cards**, **20 unread**. All 39 source PDF hashes and question-total checks pass; all twelve earlier ledgers and application/shared-reader bytes are unchanged. Next: 2019 Higher and Ordinary, then the remaining papers before authoring. The saved archive's absence of 2020 Ordinary/deferred entries still needs current verification; first-reader evidence still needs independent second review.

## 2019 Higher source reading after session recovery

`2019-hl/` records 93 first-reader asks across 85 printed parts. All marks and
paper pages match the unchanged reader. Four boundaries add eight asks: two
Cicero examples, two sculpture identities, five fixed plan labels and a
three-response interpretation of the arch descriptions/comparison. The latter
retains the shared 35 marks without assigning point groups to responses and
requires independent review. The suitable/banned-stories account remains one
response because its two point marks are not assigned to those categories;
that judgment is also flagged. Two 26/25 scheme arithmetic conflicts and two
reader footer captures are preserved. Appendix 1 and all illustrated pages
are inspected.

Current measurement: **969 asks from fourteen of 33 available papers**,
**zero new cards**, **19 unread**. All 42 complete-reading source PDF hashes
and question totals pass; all thirteen earlier ledgers and application/shared
reader bytes remain unchanged. Next: 2019 Ordinary. The full goal was restored
in thread `01a22d0f-7a50-7462-bda0-1b1a2dbd0eed` following the forced closure.

## 2019 Ordinary source reading and completed comparison

`2019-ol/` records 100 first-reader asks across 95 printed parts. All marks and
paper pages match the unchanged reader. Three boundaries add five asks: three
fixed temple labels, two relief definitions and three principal painting figures.
The latter two groups retain unequal point marks without assigning them to
named responses. Three any-two pools remain single choice tasks. Independent
review must check those decisions and the retained wealth/poverty explanation.

Paper X reverses the scheme's a/b feature identities. T8(ii)(d) prints fifteen
on the paper but twenty-five in the scheme; T4(iv)(a)'s components add to
twenty-six beside twenty-five. Both values and exact source wording are retained.
One reader row absorbs a page footer. The manual reading was pushed while the
comparison queued behind the shared resource lock; its before-reader hashes
still match the ledger and archived note after comparison.

Current measurement: **1,069 asks from fifteen of 33 available papers**, **zero
new cards**, **18 unread**. All 45 source PDF hashes and question totals pass;
all fourteen earlier ledgers and application/shared-reader bytes are unchanged.
Next: 2018 Higher. The separate archive-access record is not evidence of any
paper's publication or absence. Alex's logged-in Studyclix session and existing
Paper Trail sources are available for missing source discovery.

## 2018 Higher source reading

`2018-hl/` records 93 first-reader asks across 78 printed parts. All marks and
paper pages match the unchanged reader. Nine response boundaries add fifteen
asks, including five theatre labels and five Trier labels. The two statue
periods retain a shared ten, and the sculpture-development comparison retains
a shared thirty. Both need independent boundary review, alongside the simile
award mapping and the high/low-relief commentary kept together.

The vase-origin point line prints ten beside five; the scheme apparently refers
to a different Titus panel, reverses an agreement/disagreement argument, gives
inconsistent Dido place names and broadens an Aeneid prompt to Odyssey. These
source issues and two reader footer captures are preserved without rewriting
the paper or scheme. All illustrated pages and the actual appendix are inspected.

Current measurement: **1,162 asks from sixteen of 33 available papers**, **zero
new cards**, **17 unread**. All 48 complete-reading PDF hashes and question totals
pass. All fifteen earlier ledgers and application/shared-reader bytes are unchanged.
Next: 2018 Ordinary, then the remaining source readings before authoring.

## 2018 Ordinary source reading

`2018-ol/` records 108 first-reader asks across 101 printed parts. All marks and
paper pages match the unchanged reader. Seven boundaries add seven asks. Three
any-two pools remain single tasks. The two leaders, figure-name/scene and
food/housing groups retain unequal shared point awards without assigning them
to particular responses. Independent boundary and mapping review remains.

The four named qualities remain one thirty-five-mark response because the
scheme prints three points, not four separate awards or an any-three choice.
The explained change in attitude, Horace's advice across three poems and the
general features of two busts also stay together pending independent review.
Hephaestus/Hephaestion, the unallocated two-point twenty and the Charioteer's
two-point five are retained as source wording/allocation issues. Two reader
rows absorb footers. Full source texts and selected renders are saved.

Current measurement: **1,270 asks from seventeen of 33 available papers**, **zero
new cards**, **16 unread**. All 51 complete-reading source PDF hashes and question
totals pass. All sixteen earlier ledgers and application/shared-reader bytes are
unchanged. Next: 2017 Higher, then the remaining source readings before authoring.

## 2017 Higher source reading

`2017-hl/` records 105 first-reader asks across 89 printed parts. All marks and
paper pages match the unchanged reader. Twelve response boundaries add sixteen
asks. Explicit unequal allocations are preserved; the two men's behaviour,
three metope roles and two emperors' characters retain shared totals with no
invented allocation. Whole comparisons and holistic responses stay intact,
including the choice of one epic to compare with the Táin. Independent boundary
and mapping review remains.

The vase's scheme identity/use and the plan's g/h label mapping are flagged
against the actual photographs without silently correcting the source. The
Horace rubric mislabel and 8/4/8 point order are preserved. Seven reader rows
absorb footers; the later painting parts require context from the first part.
All source texts, before-reader hashes and selected evidence images are saved.

Current measurement: **1,375 asks from eighteen of 33 available papers**, **zero
new cards**, **15 unread**. All 54 complete-reading source PDF hashes and question
totals pass. All seventeen earlier ledgers and application/shared-reader bytes
are unchanged. Next: 2017 Ordinary, then remaining readings before authoring.

## 2017 Ordinary source reading

`2017-ol/` records 105 first-reader asks across 100 printed parts. All marks and
paper pages match the unchanged reader. Five boundaries add five asks. The two
printed any-two pools stay intact. The names and roles of Plato's three classes
form two tasks with three answer slots each, against the labelled 15/25 scheme
allocation, not six invented fixed targets. Venus's how/why responses retain a
shared twenty-five with the unequal points unassigned. These decisions and the
retained Granicus narrative guidelines, Gordian Knot versions, two-episode
character response and twice-lost-wife account require independent review.

The Nike answers have shifted labels after an empty (b), but map to the four
printed parts by content and marks. The scheme's one-point/two-episode wording,
apparent missing rescue account and missing explicit Bore example are preserved
for source review. Seven reader rows absorb footers; cross-part pronouns and the
last temple parts require their full source context when authored.

Current measurement: **1,480 asks from nineteen of 33 available papers**, **zero
new cards**, **14 unread**. All 57 complete-reading source PDF hashes and question
totals pass. All eighteen earlier ledgers and application/shared-reader bytes are
unchanged. Next: 2016 Higher. Alex resumed the goal; its controller now reports
active, superseding the earlier blocked-status checkpoint.

## 2016 Higher source reading

`2016-hl/` records 95 first-reader asks across 83 printed parts. All marks and
paper pages match the unchanged reader. Nine boundaries add twelve asks. The
statue-development responses retain a shared thirty-five without assigning the
unequal point values to either figure. Fixed labels and separately priced
identifications are counted; whole judgments, relationship summaries, multi-text
discussions and unlabelled answer slots remain intact pending independent review.

The sculpture period/figure mapping, apparent Oceanus/Prometheus name slip,
paper wording, inconsistent foot/metre values and appendix's blank D-band cell
are preserved for source review. No printed question-total conflict was found.
Seven reader rows absorb footers. Cross-part context must accompany later cards.
All illustrated pages and the actual appendix were inspected.

Current measurement: **1,575 asks from twenty of 33 available papers**, **zero
new cards**, **13 unread**. All 60 complete-reading source PDF hashes and question
totals pass. All nineteen earlier ledgers and application/shared-reader bytes are
unchanged. Next: 2016 Ordinary, then the remaining readings before authoring.
The full automatic goal remains active.

## 2016 Ordinary source reading

`2016-ol/` records 101 first-reader asks across 94 printed parts. All paper pages
and 91 direct mark values match the reader. The three Catullus parts have a
single fifty-mark label on the paper; the reader gives null/null/fifty, while
the scheme explicitly assigns lover/friend/brother 17/17/16. These are source
allocations, not invented equal splits. Four further boundaries add seven asks;
two unequal groups remain shared, and all three any-two pools stay intact.

Independent review must check those boundaries and the retained comparisons,
simile account, sculpture identity and baths-plan description. The Propertius
summary/enjoyment task mismatch, Oedipus name slip and flagged chronology and
attribution questions remain explicit. Seven rows absorb page footers. Chosen-
poem and other cross-part context must accompany the eventual cards. All
illustrated pages were inspected; this supplied scheme contains no appendix.

Current measurement: **1,676 asks from twenty-one of 33 available papers**, **zero
new cards**, **12 unread**. All 63 complete-reading source PDF hashes and question
totals pass. All twenty earlier ledgers and application/shared-reader bytes are
unchanged. Next: 2015 Higher, then remaining source readings before authoring.
The full automatic goal remains active.

## 2015 Higher source reading

`2015-hl/` records 91 first-reader asks across 80 printed parts. All marks and
paper pages match the unchanged reader. Seven boundaries add eleven asks. The
Parthenon identity/location responses retain shared ten because the source's
8/2/3 awards conflict with that total. The town type/location reason retain
shared fifteen with unequal points unassigned. Priced answer components for a
single historical event stay together; all boundary decisions need independent
review. The materials question preserves the roof/foundation alternative route.

The scheme's two points conflict with the paper's one requested theatre
difference. Its Virgil total is partly obscured in the render, while the paper,
extracted text and visible 14/14/7 grid confirm thirty-five. All figures and the
actual appendix were inspected. Five rows absorb footer text, including both
blank-page labels at the end; cross-part context must accompany eventual cards.
`SOURCE-VERIFICATION-2016.md` adds primary-source checks for previously flagged
period, chronology and shipwreck issues without altering SEC text or ledgers.

Current measurement: **1,767 asks from twenty-two of 33 available papers**, **zero
new cards**, **11 unread**. All 66 complete-reading source PDF hashes and question
totals pass. All twenty-one earlier ledgers and application/shared-reader bytes
are unchanged. Next: 2015 Ordinary, then remaining readings before authoring.
The full automatic goal remains active.

## 2015 Ordinary source reading

`2015-ol/` records 106 first-reader asks across 104 printed parts. All marks and
paper pages match the unchanged reader. Temple identity/location and the two
metope figures each have explicit five-plus-five awards. Whole narratives,
supported identifications and multi-theme essays remain intact where the scheme
provides generic points or a global rubric; no unequal named prices are invented.
The retained Cacus and drama boundaries, Catullus essay and stele period/reasons
require independent review alongside both explicit splits.

The portrait judgment prints ten on the paper but fifteen in the scheme. A grave-
marker function answers a location prompt. Other name, repetition and historical
issues are preserved for review. The separate `SOURCE-VERIFICATION-2015.md`
records museum and primary-text checks without altering SEC text or the frozen
ledger. Five reader rows absorb footers, including the final blank-page labels;
cross-part context must accompany the eventual cards, while titles restricted to
one printed part must not be extended to unrelated parts.

Current measurement: **1,873 asks from twenty-three of 33 available papers**, **zero
new cards**, **10 unread**. All 69 complete-reading source PDF hashes and question
totals pass. All twenty-two earlier ledgers and application/shared-reader bytes
are unchanged. Next: 2014 Higher, then remaining readings before authoring.
The full automatic goal remains active.

## 2014 Higher source reading

`2014-hl/` records 101 first-reader asks across 90 printed parts. All marks and
paper pages match the unchanged reader. Eight boundaries add eleven asks,
including explicitly named wealth/poverty thirteen/twelve and Aula Palatina
description/purpose ten/five. The wealth/poverty answer also has a combined cap;
its reduction has no stated per-side allocation. The Táin either-epic comparison
stays one task. Ambiguous figure/activity awards and the materials response
remain whole for independent review, alongside all other boundary decisions.

Two Thucydides-speech component sums conflict with their final totals, the Virgil
imagery allocation prints 87., and Suetonius in the paper becomes Tacitus in the
scheme. These and other historical flags are preserved, not silently corrected.
The literal appendix and all caps are saved. Five reader rows absorb footers,
including the final blank-page labels; cross-part context and Photograph I must
accompany the eventual cards. All question and illustrated pages were inspected.

Current measurement: **1,974 asks from twenty-four of 33 available papers**, **zero
new cards**, **9 unread**. All 72 complete-reading source PDF hashes and question
totals pass. All twenty-three earlier ledgers and application/shared-reader bytes
are unchanged. Next: 2014 Ordinary, then remaining readings before authoring.
The full automatic goal remains active.

## 2014 Ordinary source reading

`2014-ol/` records 105 first-reader asks across 95 printed parts. All marks and
paper pages match the unchanged reader, including both any-two pools as single
fifty-mark rows. Five boundaries add ten asks. Poses/drapery share fifteen with
unequal awards unassigned; four qualities share thirty where only three have
scheme allocations. Justice remains unallocated, never zero or an invented ten;
the separate justice definition keeps its own tariff.

The first choice pool has Brasidas/Nicias in the paper but Cleon/Agis in the
scheme. Preserve all printed options and the missing guidance. The Medea account
remains whole under ambiguous both-deaths wording; other retained narratives,
open poem treatments and compound judgments need independent boundary review.
Five footer captures, cross-part/Photograph H context and source issues are
recorded. The two mosaic figures need positional verification; duplicated plan
label c counts once. All question and illustrated pages were inspected.

Current measurement: **2,079 asks from twenty-five of 33 available papers**, **zero
new cards**, **8 unread**. All 75 complete-reading source PDF hashes and question
totals pass. All twenty-four earlier ledgers and application/shared-reader bytes
are unchanged. Next: 2013 Higher, then remaining readings before authoring.
The full automatic goal remains active.

## 2013 Higher source reading

`2013-hl/` records 102 first-reader asks across 86 printed parts. All marks and
paper pages match the unchanged reader. Ten boundaries add sixteen asks; four
groups preserve shared totals without assigning unequal values by list order.
These cover the Opis speech, Catullus themes, government forms and three fixed
Horace pieces. All splits and retained comparisons need independent review.

The paper omits (iv) before its Oedipus questions; the scheme and reader supply
the correct logical address. Five footer captures, cross-part/Photograph A/C/D
contexts, seven caps and two partial credits are recorded. The source documents
and all illustrated pages have been read. SOURCE-VERIFICATION-2013.md confirms
against primary texts the Medea chorus error and Syracuse visit-scope mismatch,
with an explicit caveat for the exact prescribed excerpt. Other source flags
remain open; the SEC wording and frozen reading ledger are unchanged.

Current measurement: **2,181 asks from twenty-six of 33 available papers**, **zero
new cards**, **7 unread**. All 78 complete-reading source PDF hashes and question
totals pass. All twenty-five earlier ledgers and application/shared-reader bytes
are unchanged. Next: 2013 Ordinary, then remaining readings before authoring.
The full automatic goal remains active.
## 2013 Ordinary source reading

`2013-ol/` records 97 first-reader asks across 90 printed parts. All marks and
paper pages match the unchanged reader. Five response boundaries add seven asks.
Three groups retain shared totals and unassigned unequal values: horrors and
monsters, building name/location and the identities/descriptions of two column
orders. The printed mark pairing is preserved without invented allocation.
Three any-two pools remain whole, with all original options and two answer slots.

The paper's Agrippina wife of Claudius is replaced by a different Agrippina's
biography in the scheme. Bessus is extra scheme material, not a printed choice.
Five footer captures and cross-part/Photograph A–E contexts are recorded. All
question and illustrated pages were inspected. SOURCE-VERIFICATION-2013.md
confirms against Aeneid Book 2 that Anchises holds the sacred objects, contrary
to the scheme's attribution to Aeneas. Medea's closing exchange also confirms
the burial-location discrepancy. Other source and mapping flags remain open; original SEC wording and frozen ledgers are unchanged.

Current measurement: **2,278 asks from twenty-seven of 33 available papers**, **zero
new cards**, **6 unread**. All 81 complete-reading source PDF hashes and question
totals pass. All twenty-six earlier ledgers and application/shared-reader bytes
are unchanged. Next: 2012 Higher, then remaining readings before authoring.
The full automatic goal remains active.

## 2012 Higher source reading

`2012-hl/` records 89 first-reader asks across 82 printed parts. All marks and
paper pages match the unchanged reader. Four boundaries add seven asks: two
speeches, vase type/use, five plan labels and two stages of Lepcis development.
The latter share twenty-five with unequal 13/12 values unassigned. The two a
labels identify one aa street, not extra targets.

The Olympia designer/date question stays one ten-mark task because the scheme
awards full marks for either answer, with seven for the broader Classical period.
Frogs's named criteria, supported identities and the sculptural-decoration account
stay whole with explicit reasons requiring independent boundary review. Three
scheme heading errors do not misaddress the paper reader. Five footer captures
and cross-part/Photograph A/H context are recorded. All question and illustrated
pages were inspected. SOURCE-VERIFICATION-2012.md records four primary-text
checks on Aemilia, temple restorations, Crassus's survivors and building patrons;
other source flags remain open. SEC wording and frozen ledgers are preserved.

Current measurement: **2,367 asks from twenty-eight of 33 available papers**, **zero
new cards**, **5 unread**. All 84 complete-reading source PDF hashes and question
totals pass. All twenty-seven earlier ledgers and application/shared-reader bytes
are unchanged. Next: 2012 Ordinary, then remaining readings before authoring.
The full automatic goal remains active.

## 2012 Ordinary source reading

`2012-ol/` records 98 first-reader asks across 91 printed parts. All marks and
paper pages match the unchanged reader. Five boundaries add seven asks: two
futures, three temple labels, two gods, three class roles and two painting figures.
The two futures share twenty-five with unequal 13/12 values unassigned. Both
any-two-of-three pools stay whole, including the internally lettered Caesar options.

The Varus paper forty/ten is preserved alongside the scheme's combined fifty
notation. Three omission caps, partial credit and the general cumulative-credit
rule are retained. Several blocks have sparse or absent factual guidance; current
source-version verification is required before final R4 classification. Five footer
captures and cross-part/Photograph E/F contexts are recorded. All question and
illustrated pages were inspected. SOURCE-VERIFICATION-2012.md confirms Julia's
final-location and Laocoon singular/plural discrepancies and supports the three-year
remarriage statement in the checked Suetonius translation. Other flags and all
independent boundary review remain open; SEC wording and frozen ledgers are unchanged.

Current measurement: **2,465 asks from twenty-nine of 33 available papers**, **zero
new cards**, **4 unread**. All 87 complete-reading source PDF hashes and question
totals pass. All twenty-eight earlier ledgers and application/shared-reader bytes
are unchanged. Next: 2011 Higher, then remaining readings before authoring.
The full automatic goal remains active.

## 2011 Higher source reading

`2011-hl/` records 92 first-reader asks across 84 printed parts. All marks and
paper pages match the unchanged reader. Three boundaries add eight asks: vase
type/function, four theatre terms and five fixed plan labels. No shared unassigned
group or any-N pool occurs. The better-ruler choice remains one judgment requiring
both emperors under one grid/topic.

Mantinea's named 10/20/10 stages stay inside one battle account. The vase description
and artistic comment, awning evidence, comparisons and essays remain whole with
written reasons for independent review. Six partial-credit routes and the unusual
voyage-comparison grid are preserved. Five footer captures and cross-part/Photograph
A/D contexts are recorded. The Prometheus scheme heading repeats iii, while the
paper reader retains iv. All question and illustrated pages were inspected.
SOURCE-VERIFICATION-2011.md confirms the Aegospotami fleet-identity discrepancy
and Alexander/Darius encounter mismatch against ancient texts. Other source flags,
figure mappings and independent boundary review remain open; SEC wording and
frozen ledgers are unchanged.

Current measurement: **2,557 asks from thirty of 33 available papers**, **zero
new cards**, **3 unread**. All 90 complete-reading source PDF hashes and question
totals pass. All twenty-nine earlier ledgers and application/shared-reader bytes
are unchanged. Next: 2011 Ordinary, then remaining readings before authoring.
The full automatic goal remains active.

## 2011 Ordinary source mismatch — reading remains open

`2011-ol/SOURCE-ISSUE.md` records that the saved nominal marking scheme is an
eight-page alternate question paper. A fresh public Paper Trail download is
byte-identical. Topic 10(i)(b)/(c) reverses interior and exterior relative to
the real question paper. Both page renders and the cover are retained. The
source was not overwritten, and the hosted object was not changed. Alternative
public-source checks have not recovered a usable English Ordinary scheme.

No 2011 Ordinary ask ledger or reader run exists, and no absence-of-scheme
claim is made. Measurement remains **30 complete first readings / 2,557 asks /
three incomplete papers / zero new cards**. The previously reported 33 local
schemes are nominal archive entries, not proof of 33 valid marking schemes.
Continue with 2010 Higher and Ordinary while recovering this source and
completing current official archive verification under R4.

## 2010 Higher source reading

`2010-hl/` records 92 first-reader asks across 82 printed parts. All 82 pages
match the unchanged reader. Seventy-nine allocations match; T2(iv)(c) has no
printed paper tariff and uses the scheme's explicit twenty, while the reader
misreads Propertius' printed 25/25 as null/fifty. Six boundaries add ten asks.
The figure/sculptor pair shares fifteen with 8/7 unassigned, and the temple
description/unusual-features split preserves inclusive, overlapping marking.
Two caps, ambiguous Classical partial credit, five footer captures and
cross-part/Photograph C/G contexts are saved for independent review.

`SOURCE-VERIFICATION-2010.md` confirms that Plutarch supports the Calanus
attribution and qualifies the Plato class/family generalisations without
claiming unrestricted adult occupational mobility. Other source flags remain.
The thirty earlier ledgers and application/shared-reader bytes are unchanged.
The required three-file 259-pass evidence is retained unchanged.

Measurement is **31 complete first readings / 2,649 asks / 93 verified PDF
hashes / zero new cards**. Two readings remain incomplete: 2010 Ordinary and
2011 Ordinary, whose nominal marking scheme is a question paper. Read 2010
Ordinary while recovering the actual 2011 scheme. Current official archive
verification, independent review, authoring, card/Atlas coverage and live
release remain. Neither the source counts nor passing integrity establish
subject completion.

## 2010 Ordinary source reading

`2010-ol/` records 101 first-reader asks across 94 printed parts. All 94 marks
and pages match the unchanged reader. Six boundaries add seven asks: Catullus'
three roles, Tiberius' two relationships, temple identity/location, statue
period/reasons, relief variety/depth and two mosaic figures. Relationships
retain shared fifteen with unassigned 8/7. Both any-two-of-three pools remain
single tasks; named-poem and three-men responses without separate prices stay
whole. Three partial-credit routes, Athena's unquantified full-mark requirement,
five sparse-guidance flags, footer captures and dependent contexts are retained.

The separate 2010 source note distinguishes Anaxarchus' argument from the
seers' consolation and explains why Sulpicius' hypothetical future should not
be converted into a claim that Tullia had never married. Frozen ledgers and
literal SEC wording are unchanged.

Measurement is **32 complete first readings / 2,750 asks / 2,509 raw reader
rows / 2,508 unique reader keys / 96 verified PDF hashes / zero new cards**.
All thirty-one earlier ledgers and application/shared-reader bytes are
unchanged; the required three-file 259-pass evidence is retained. The sole
incomplete reading among the 33 saved papers is 2011 Ordinary, whose nominal
scheme is a question paper. Actual scheme recovery, current official archive
verification, independent review, whole-subject reconciliation, card authoring,
Atlas coverage and coordinator release remain. The saved listing still cannot
establish nonpublication of 2020 Ordinary or deferred sittings.

The later `2011-ol/paper-only-reading.json` completes that paper's visual and
illustration sweep: 91 printed parts, three any-two pools, all eleven content
images retained. This does not add a completed reading or scheme-supported
ask count. Further public-source attempts are recorded in
`additional-recovery-checks-20261130.json`; Studyclix's frontend endpoint
requires authentication (HTTP 401) and the logged-in browser host is unavailable.
No actual scheme or current official nonpublication evidence was recovered.

## Existing-card source worklist

`EXISTING-CARD-SOURCE-REVIEW.md` and the JSON worklist compare all 516 existing
cards with the 32 frozen independent readings. There are 2,152 tasks without a
candidate card reference and 50 cards whose references overlap several tasks.
These are review candidates, not a coverage sign-off. Three existing-card
mark discrepancies have focused paper/scheme image evidence; two contain
Q11(a) guidance incorrectly attached to Q10(a). No card, identity, score or
shared reader was changed. The 516 existing generated Atlas entries match
their filing headings and source identities; full source coverage and live
navigation are not established by that stored-data check.

#!/usr/bin/env python3
"""Exam question papers, any subject — the printed wording, lifted.

Nothing in this module composes question text. Every string it returns is a
slice of examiner-reports/<subject>/papers/<year>-<level>[-<component>]-paper.pdf
as pymupdf reads it, with page furniture removed and whitespace collapsed.

That distinction is the reason the module exists. The marking scheme prints a
compressed cue for the examiner — "Identify the following plants" — while the
paper prints what the candidate actually read: "Identify each of the following
plants." Only the second belongs on a card, and only the paper has it.

    P = Paper('agricultural-science', 2021, 'hl')
    P.text(1, 'a')          -> 'Identify each of the following plants.'
    P.text(2, 'b', 'iii')   -> 'Identify one way the student could improve ...'
    P.stem(13, 'a')         -> the stimulus prose printed above the parts

Why blocks and not lines
------------------------
Reading the pages as lines drags a neighbouring column into the question: on
2021 HL Q6 the tick-box options 'Ribosome / Mitochondria / Chloroplast' land
inside part (iii), and on Q15(b)(ii) an entire graph axis does. pymupdf's block
segmentation keeps a part marker and its own text together in one block and
leaves the option list, the table and the ruled answer boxes as separate blocks,
so walking blocks rather than lines removes that whole class of contamination.

A part occasionally runs across two blocks, which shows up as text that stops
without terminal punctuation. Continuation handles exactly that case and stops
as soon as the sentence closes, so it cannot swallow a table.
"""
import collections
import os
import re

import pymupdf

# The SEC typesets "configuration" with a single ﬁ glyph and "ti" with Ɵ, and a
# card must not carry them. The table is read out of schemeText.mjs rather than
# restated, so it cannot drift from the fold the rest of the pipeline applies.
def _ligatures():
    js = os.path.join(ROOT_DIR, 'scripts', 'markbank', 'schemeText.mjs')
    with open(js, encoding='utf-8') as fh:
        for line in fh:
            if 'LIGATURES = {' in line:
                body = line.split('{', 1)[1].rsplit('}', 1)[0]
                return {k.strip().strip("'"): v.strip().strip("'")
                        for k, v in (pair.split(':', 1)
                                     for pair in body.split(',') if ':' in pair)}
    return {}


ROOT_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(
    os.path.abspath(__file__)))))
LIGATURES = _ligatures()
LIG_RE = re.compile('[' + ''.join(re.escape(c) for c in LIGATURES) + ']') if LIGATURES else None


def unligature(text):
    if not text or LIG_RE is None:
        return text
    return LIG_RE.sub(lambda m: LIGATURES[m.group(0)], text)

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(
    os.path.abspath(__file__)))))
def papers_dir(subject):
    return os.path.join(ROOT, 'examiner-reports', subject, 'papers')

# Subjects head their questions differently and both forms have to be read:
# Agricultural Science and Economics print "Question 4", Chemistry and Physics
# print "4." straight into the text. The bare form is anchored on a following
# capital or bracket so it cannot match a numbered answer line or a figure.
# A section rubric and the first question head can be set in one block, and the
# head is then invisible because QHEAD anchors at the start. Chemistry 2021 HL
# lost Questions 1 and 4 that way, Physics 2021 HL lost 1 and 6, Business and
# Home Economics lost Question 1 — whole questions, not parts. The head is only
# taken when a full stop ends the rubric immediately before it, so that a rubric
# reading "one question from questions 2, 3, 4 and 5." does not hand back a 5.
# A question head can also sit part-way down a block, behind the tail of the
# question before it: on page 8 of 2021 Higher Level Chemistry, "7. (a) Define
# an acid" runs on from the end of Question 6(d) inside one block, and splitting
# on part markers alone stranded the "7." at the end of Question 6. The head must
# follow a closed sentence AND introduce a part, which is what separates it from
# a figure caption or a numbered line; the caller then requires the number to be
# one the paper is actually due.
# Either spelling of a question head. Maths writes "Question 1" where the
# science papers write "1.", and the rubric sentence above it is set in the
# same block -- "Answer any four questions from this section. Question 1" --
# so a head only recognised at the start of a block was invisible. Every
# Q1 in the Maths corpus was lost that way, and with it its parts.
QHEAD_AHEAD = r'(?=\d{1,2}\.\s+[A-Z(]|Question\s+\d{1,2}\b)'
INLINE_QHEAD = re.compile(r'(?<=[.)?:])\s+' + QHEAD_AHEAD)
# Subjects whose booklets close an ask with its ruled answer line and set the
# next question's head straight after it in the same text block. Biology's
# 2010-2018 single booklets do this throughout: 2017 HL page 5 is one block
# from "4. From your knowledge of microorganisms" to "5. Indicate whether ...",
# and the "5." follows "____" rather than a closed sentence, so INLINE_QHEAD
# never split it and Question 5 vanished into Question 4(g). The answer line
# ends the ask as surely as a full stop does. Every reviewed Biology sitting
# (2018 HL, 2019-2026) censuses byte-identically with it.
ANSWER_LINE_HEADS = {'biology'}
INLINE_QHEAD_AFTER_LINE = re.compile(r'(?:(?<=[.)?:])|(?<=_))\s+' + QHEAD_AHEAD)

RUBRIC_HEAD = re.compile(
    r'^(?:(?:SECTION|Section)\s+[A-D]\b'
    # 'Answer five questions', 'Answer any four questions', and Economics'
    # 'Answer 5 out of 6 questions.' — the last was unmatched, so the head
    # welded behind it was invisible and six sittings lost Q11 onward.
    r'|Answer\s+(?:any\s+)?[\w\-]+(?:\s+out\s+of\s+[\w\-]+)?\s+questions?\b)'
    # The full stop is optional: Economics prints 'Answer 3 out of 6
    # questions Question 11' with no punctuation at all, and demanding the
    # stop left six sittings' Question 11 welded invisible. Minimal
    # matching stops at the FIRST head-shaped token, and the lookahead
    # still refuses the bare '5' of 'questions 2, 3, 4 and 5.'
    r'.*?\.?\s+' + QHEAD_AHEAD, re.S)

# The '\d.' head may be followed by an opening quote: Construction Studies'
# 2019-2025 alternative Q10 opens with a quotation.
# A head may be followed by a lower-case CAMEL-CASE product name: 2024 HL
# Technology opens Question 13 "13. eBörd is a smart table...", and the
# capital-only lookahead rejected it -- so Question 13's two parts filed
# themselves under Question 12, whose own ask was then dropped as a stem with
# children. Narrow on purpose: a second character in upper case is what makes
# it a name rather than the running prose of "1. and then...".
QHEAD = re.compile('^(?:Question\\s+(\\d{1,2})\\b'
                   '|(\\d{1,2})\\.\\s+(?=[A-Z(\\d"\u201c\u2018]|[a-z][A-Z]))')
MARKER = re.compile(r'^\(([a-z]{1,4})\)\s*')
# Letters run past (h): Chemistry's Q4 runs to (l) and Physics' lettered-choice
# questions to (l) as well — every part after (h) was invisible and 61 shipped
# cards orphaned against a census that had never seen their asks. And past (l):
# EVERY ONE of Engineering's ten sittings sets Question 1 (a) to (m), and a
# class stopping at l lost part (m) on all ten — ten asks the SEC printed and
# the denominator had never counted. Widening can only ever ADD a part, since
# MARKER anchors at the start of the line. 'i' is NOT in
# the letter class: alone it is a roman first, and only the (h)-context rule in
# Paper.__init__ may upgrade it. Romans run past (viii): Biology prints (ix),
# Physics (ix)-(xii), and the old alternation topped out at viii so '(ix)'
# could never split a block or key a part.
LETTER = re.compile(r'[a-hj-m]')
# And past (m), for one sitting: 2020 HL Engineering sets Question 1 as Section
# A, "(a)" to "(m)", and Section B, "(n)" to "(r)" (paper pages 3-4), each
# Section B part with romans of its own. Read with the class above, (n) to (r)
# were no markers at all: their romans were filed under Q1(m) and the
# census counted 18 of Question 1's 28 asks, with no flag, because a letter
# run that stops early has no gap in it. No roman uses n to r, so the wider
# class cannot steal a roman. Gated to the sitting, and every 2010-2019 Higher
# paper sets the same Section B: each was switched on only after its pages were
# rendered and its Question 1 read against them (2026-11-04). The class alone
# read some of them whole; the rest needed the run's markers widened with it
# (INLINE_MARKER_WIDE, TRAILING_MARKER_WIDE, LINE_OPENING_MARKER_WIDE), a
# lower-case roman run split (_split_roman_run) and the ninth-letter test of
# _i_is_letter, all four used by these sittings alone. Engineering Questions 2-8
# read identically either way in all eleven.
LETTER_RUNS = {('engineering', y, 'hl'): re.compile(r'[a-hj-r]')
               for y in range(2010, 2021)}
# Physics and Chemistry sets Question 1 (Physics) and Question 7 (Chemistry) as
# short items "(a)" to "(o)" (2010-2015) or "(r)" (2016-2026), "answer eleven"
# of them, in every sitting at both levels. Read with the default class the
# census stopped at "(m)" and filed "(n)" onward under it.
LETTER_RUNS.update({('physics-and-chemistry', y, lv): re.compile(r'[a-hj-r]')
                    for y in range(2010, 2027) for lv in ('hl', 'ol')})
# The marker patterns below stop at (l) or (m) for the same reason; a sitting in
# LETTER_RUNS reads them to (r) as well (see _wide_marker).
_WIDE_LETTERS = 'a-hj-r'
ROMAN = re.compile(r'i{1,3}|iv|vi{0,3}|ix|xi{0,3}')
RUBRIC = re.compile(r'^Answer (either|any|all)\b')
# A part marker orphaned at the very end of a block: pymupdf glues a marker
# whose content follows on the next line to the TAIL of the previous block —
# "...gene and allele. (ii)" — and the marker then vanishes, its children
# glued to the sibling before it. Seven Biology flags and two silent losses.
# Guarded by the punctuation before it, so "...shown in part (iii)" mid-prose
# is never stripped.
TRAILING_MARKER = re.compile(
    r'[.?!:]\s+(\((?:[a-hj-l]|i{1,3}|iv|vi{0,3}|ix|xi{0,3})\))\s*$')
TRAILING_MARKER_WIDE = re.compile(
    r'[.?!:]\s+(\((?:[a-hj-r]|i{1,3}|iv|vi{0,3}|ix|xi{0,3})\))\s*$')
# A cross-reference that lands at a block start — "(b) (iii) above." — reads
# as a real letter+roman marker and re-files the tail of the current ask into
# an earlier leaf. 25 instances across eight Biology papers.
CROSSREF = re.compile(
    r'^\([a-hj-l]\)\s*\([ivx]{1,4}\)\s*(?:\d\.\s*)?(?:above\b|,)')
# Misprints in the SEC's own papers, applied by (subject, year, level). No
# numbering heuristic can catch these: 2023 HL Biology prints a bold "16."
# where "(b)" belongs inside Question 15, which filed Q15(b) under a fake Q16
# and merged the real Q16 into it.
MISPRINTS = {
    # 2011 OL Hebrew Studies repeats a part letter twice (read on the page,
    # 8 Dec 2026). Section B Q1 prints (a), (b), (b): the second (b) is the
    # 50-mark essay. Section C Q2 prints (a), (a), (b): the second (a) is the
    # 25-mark comment on a quoted line and the (b) the 50-mark essay. Every
    # other sitting prints (a) 25, (b) 25, (c) 50, and so does every other
    # question of this one. Read by heb_paper.py, which matches line starts.
    ('hebrew-studies', 2011, 'ol'): [
        ('(b) Write a short essay discussing the stance taken', lambda t: '(c)' + t[3:]),
        ('(a) In your opinion, why does the author', lambda t: '(b)' + t[3:]),
        ('(b) Write a short essay outlining the most important religious symbols', lambda t: '(c)' + t[3:]),
    ],
    ('biology', 2023, 'hl'): [
        ('16. (i) Draw a large diagram', lambda t: '(b) ' + t[4:]),
    ],
    # 2024 HL Chemistry Q2(c) prints "(ii)" twice; the second is the third
    # part, which the scheme marks (iii) (the co-product of soap-making).
    ('chemistry', 2024, 'hl'): [
        ('(ii) Name the co\u2010product formed', lambda t: '(iii) ' + t[5:]),
    ],
    # 2020 OL prints Q14(c)'s second part as "(iii)" and its third as "(iii)"
    # again; the scheme numbers them (ii) and (iii).
    ('biology', 2020, 'ol'): [
        ('(iii) What is meant by the term heterotrophic?', lambda t: '(ii)' + t[5:]),
    ],
    # 2018 HL prints Q14(a)'s fifth part as "(iv)" again; the scheme numbers
    # it (v), between (iv) and (vi).
    ('biology', 2018, 'hl'): [
        ('(iv) The graph below shows variations', lambda t: '(v)' + t[4:]),
    ],
    # 2026 OL Economics page 8 sets Question 8's head in the same block as the
    # last cell of Question 7's answer table ("Explanation 2", where 2 is the
    # completed example), so the head is glued behind a bare number and never
    # read. The cell is the paper's worked example, not an ask; drop it.
    ('economics', 2026, 'ol'): [
        ('Explanation 2 Question 8', lambda t: t[len('Explanation 2 '):]),
    ],
    # 2017 OL page 2 sets Question 2's dichotomous key as one block, its steps
    # numbered "1." to "4." in the head form ("3. Animal has three pairs of
    # legs Musca ____", "4. Animal has long cylindrical body Nematode ____").
    # Steps 3 and 4 follow an answer line, so each split off as a head: a
    # phantom Question 3 took key step 3, a phantom Question 4 took step 4 and
    # the real Question 3's (a)-(e), and the real "3." and "4." heads on page 3
    # were then rejected as repeats -- Question 4's own (a)-(e) filed as the
    # tail of the phantom Q4(e). The step numbers are the key's, not heads.
    ('biology', 2017, 'ol'): [
        ('3. Animal has three pairs of legs', lambda t: t[3:]),
        ('4. Animal has long cylindrical body', lambda t: t[3:]),
    ],
    # 2013 OL page 11 prints Question 13's third part as "(b)" again ("(b)
    # Answer the following questions in relation to an investigation you
    # carried out into fermentation by yeast cells."), after (a) and the
    # membrane (b); the scheme (p12) numbers it (c). Read as a second (b), its
    # five romans merged into the membrane (b)'s first five.
    ('biology', 2013, 'ol'): [
        ('(b) Answer the following questions in relation to an investigation you carried out into fermentation',
         lambda t: '(c)' + t[3:]),
    ],
    # 2011 OL pages 12 and 13 print the heads of Questions 14 and 15 as "14.
    # Answer any two of (a), (b), (c) (30, 30)" with no full stop after "(c)"
    # (rendered and looked at), so the reader splits off "(c) (30, 30)" as the
    # opening of a part (c); the real (a) and (b) then read as letters going
    # backwards and were lost. The "(c)" of the head's own list is not a part.
    ('biology', 2011, 'ol'): [
        ('(c) (30, 30)', lambda t: t[len('(c) '):]),
    ],
    # 2022 HL Physics and Chemistry page 4 (rendered and looked at, 10 Dec 2026) prints Question 4's second part
    # "Under a microscope it was observed that tiny pollen grains ..." with the head "5." where "(b)" belongs (the
    # scheme, p13, numbers it 4(b)), and the text layer sets the head of Question 4 as "4. a ( )", its marker's
    # brackets after the letter. Read as printed, (a)'s romans filed under Q3(c), the pollen grains opened a
    # letterless Q5 that took Q4(c) too, and the real Q5's (b) and (c) were read into Q5(a).
    ('physics-and-chemistry', 2022, 'hl'): [
        ('4. a ( )', lambda t: '4. (a)' + t[len('4. a ( )'):]),
        ('5. Under a microscope it was observed', lambda t: '(b)' + t[2:]),
    ],
}
# A question head the text layer welds onto the END of the block before it,
# with no closed sentence between them for INLINE_QHEAD to split at: 2020 OL
# Biology's Q4 table ends in the cell "(e) Converts starch into maltose" and
# the block carries on "5. A selection of different cells ...", which filed
# the whole of Question 5 as the tail of Q4(e). Keyed by sitting, like
# MISPRINTS: the block is split straight after the named text.
WELDED_HEADS = {
    ('biology', 2020, 'ol'): ['(e) Converts starch into maltose'],
    # 2018 OL page 4 is one block from "5. Indicate whether each of the
    # following statements" to "6. The diagram shows a plant cell.": Q5(g)'s
    # row ends in its circle options "T F", not a full stop or an answer line,
    # so the "6." was never split off, Question 6 vanished into Q5(g), and
    # with no Question 6 read, the reader (due a 6) took no head after it --
    # Questions 7 to 15 all filed as romans of Q5(g).
    ('biology', 2018, 'ol'): ['(g) Scientific discoveries are first published in newspapers T F'],
    # 2017 OL page 4 is one block from "5. Indicate whether the following
    # statements" to "6. The diagram shows part of the organism Rhizopus.":
    # Q5(g)'s row ends in its circle options "T F", so the "6." was never
    # split off and Question 6 vanished into Q5(g). Page 5 is one block from
    # the Section B rubric to Q7(b)(v): the page sets "(iii)" at the start of
    # the line "1. What did you use to cut the section of stem?", and the text
    # layer welds that marker to the end of (ii)'s answer line, so Q7(b)(iii)
    # and its two numbered asks filed as the tail of Q7(b)(ii).
    ('biology', 2017, 'ol'): ['(g) An immobilised enzyme is one that has lost its function. T F',
                              'State one reason why you used a herbaceous stem rather than a woody one. '
                              + '_' * 73],
    # 2016 HL page 13 is one block. Q13(b)(i) ends in its bold row of parts to
    # label, "pinna semi-circular canals stirrup ear drum cochlea Eustachian
    # tube", with no full stop, and the page sets "(ii)" on its own line under
    # it before "1. Briefly outline the function of the pinna." Flattened, the
    # "(ii)" trails the last part's name with nothing to split at, so Q13(b)(ii)
    # and its five numbered asks filed as the tail of Q13(b)(i).
    ('biology', 2016, 'hl'): ['stirrup ear drum cochlea Eustachian tube'],
    # 2016 OL page 3 is one block from "3. Indicate whether the following
    # statements are true or false" to Q4(e)(ii) "One treatment for the
    # disorder.": Q3(g)'s row ends in its circle options "T F", so the "4.
    # The diagram shows a section of the human skeleton." was never split off,
    # Question 4 vanished into Q3(g), and Q4(e)(i)-(ii) filed as romans of
    # Q3(g).
    ('biology', 2016, 'ol'): ['(g) Oxygen passes from our lungs to our blood by osmosis. T F'],
    # 2015 OL page 13 sets Question 15's head "15. Answer any two of (a), (b),
    # (c). (30, 30)" and, on a line of its own under it, above the three fruit
    # photographs, the marker "(a)"; the text layer reads that marker into the
    # head's block, after "(30, 30)" with no full stop before it for
    # TRAILING_MARKER to carry it. With no (a) read, the inline "(b) The
    # diagram shows the human skin." and "(c) (i) Draw a diagram of Rhizopus."
    # were not taken as letters, and all eighteen romans of (a), (b) and (c)
    # filed as six romans of a letterless Q15.
    ('biology', 2015, 'ol'): ['15. Answer any two of (a), (b), (c). (30, 30)'],
    # 2014 HL page 8 is one block from "9." to Q9(b)(ii)'s last answer line.
    # Q9(b)(i)'s third numbered ask, "3. Where did you find the semilunar
    # valves during the dissection?", closes on its ruled answer line, and the
    # page sets "(ii)" on its own line under it before "1. When you
    # investigated the effect of exercise ...". Flattened, the "(ii)" trails
    # the answer line with no full stop before it for TRAILING_MARKER to carry
    # it, the head split before "1." strands it there, and Q9(b)(ii) and its
    # two numbered asks filed as the tail of Q9(b)(i).
    ('biology', 2014, 'hl'): ['Where did you find the semilunar valves during the dissection? ' + '_' * 75],
    # 2013 OL page 3 is one block from "3. Indicate whether the following
    # statements are true (T) or false (F)" to "4. The diagram shows the cell
    # cycle.": Q3(g)'s row ends in its circle options "T F", so the "4." was
    # never split off, Question 4's head filed as the tail of Q3(g), and its
    # (a)-(d) (the next block) were read as repeats of Q3's letters and lost.
    ('biology', 2013, 'ol'): ['(g) Grazing food chains begin with animals. T F'],
    # 2012 OL page 3 is one block from "3. Indicate whether each of the
    # following statements is true (T) or false (F)" to Q4(a)'s "Does the
    # diagram represent a root or a stem?": Q3(g)'s row "An organ is a group of
    # systems." ends in its circle options "T F", so "4. The diagram below
    # represents a transverse section through part of a plant." was never
    # split off, Question 4's head filed as the tail of Q3(g), and its (a)-(d)
    # were read as repeats of Q3's letters and lost.
    ('biology', 2012, 'ol'): ['(g) An organ is a group of systems. T F'],
    # 2016 OL Engineering page 3 sets Question 2's "(a)" on a line of its own
    # under the head, and the text layer reads it into the head's block after
    # "(45 marks)", with no full stop before it for TRAILING_MARKER to carry.
    # With no (a) read, (b), (c) and (d) were not taken as letters either, and
    # Question 2's asks filed as three letterless romans.
    ('engineering', 2016, 'ol'): ['Question 2. (45 marks)'],
    # 2014 OL Engineering page 2 reads Q1(j)-(m) as one block that ends "(m)
    # Name the two drive systems shown at (i) and (ii). (i) (ii)": the last two
    # markers are the labels printed beside the two drive photographs, and
    # TRAILING_MARKER carried the "(ii)" into a part of its own (census
    # Q1(m)(i) 'and', Q1(m)(ii) holding the page footer). Split off after the
    # ask, the labels stand as a block FIGURE_BLOCKS takes out.
    ('engineering', 2014, 'ol'): ['(m) Name the two drive systems shown at (i) and (ii).'],
    # 2018 OL Physics and Chemistry page 3 (rendered and looked at, 11 Dec 2026) sets Question 2's last lines, its
    # bracketed data "[acceleration due to gravity, g = 9.8 m s–2]", and the head "3. State Snell's law of refraction
    # of light. (6)" as one block: the data ends on "]", not a full stop, so the "3." was never split off and all of
    # Question 3 filed as the tail of Q2(ii) (the census held no leaf of Question 3).
    ('physics-and-chemistry', 2018, 'ol'): ['[acceleration due to gravity, g = 9.8 m s–2]'],
    # 2010 HL Physics and Chemistry page 8 the same way (rendered and looked at, 14 Dec 2026): Q10(e)(ii)'s data line
    # "[Ag = 108; 1 faraday = 96 485 C]" and the head "11. Explain each of the following terms: ..." are one block, so
    # all of Question 11 filed as the tail of Q10(e)(ii) and the census held no Question 11.
    ('physics-and-chemistry', 2010, 'hl'): ['[Ag = 108; 1 faraday = 96 485 C]'],
}
# Subjects where a letter going BACKWARDS inside a question is never a new
# part. Biology prints genotypes in brackets: 2020 OL Q11(c) sets the dogs'
# gametes as "(B), (b) X (b)", and the "(b)" opening a line re-opened part
# (b) and filed all six of (c)'s romans under it.
BACKWARD_LETTER_IS_TEXT = {'biology'}
# Subjects whose papers print a run of SUB-letters inside a roman: 2024 Physics
# and Chemistry sets "(i) State two assumptions of the kinetic theory that are
# obeyed" over "(a) by all gases," and "(b) by only some gases." (Higher paper
# p5; letter column x 85, roman x 113, sub-letter x 142). Read as letters, the
# "(b)" opened Q4(b) and Q4(a)'s romans (ii)-(v) filed under it (census Q4(b)(v)
# for (a)(v)); 2024 OL Q12(b)(iii)(c) opened a Q12(c) that took (b)(iv). Inside
# an open roman, an "(a)" whose words open in lower case, and the letters that
# follow it in order the same way, are that roman's own words. Every one of
# these subjects' sub-letters (34, all in 2024) follows a roman whose sentence
# is unfinished ("Calculate how many") or opens in lower case; a letter of
# theirs never does either.
SUB_LETTER_SUBJECTS = {'physics-and-chemistry'}
# The older Physics and Chemistry papers (2010-2022) set each sentence of a part as a block of its own and print the
# part's mark "(21)" only after its last ask: once the part's first sentence closes, the blocks after it were filed
# as the letter's stem, and the part's text stopped there (2022 Ordinary Q6(c) "Consider the descriptions in the
# table about electromagnetic induction." without its matching ask, its demonstration ask or its "(21)" and "(12)";
# 2021 Higher Q6(a)(iii) without "How much energy was converted ...? (21)"). Blocks after a sealed part that end, before
# any new marker, in a block holding a mark are that part's words (they stay in the stem too; no part is added or
# lost, only a part's text grows). Through the year named; the 2023 paper on is carded as read.
TRAILING_MARK_SUBJECTS = {'physics-and-chemistry': 2022}
# Subjects whose answer tables set several bare part markers in one block:
# 2020 OL Biology Q5 labels the boxes under its cell drawings "(a)", "(b) (c)",
# "(d)", "(e)", "(f) (g)", and a block reading "(b) (c)" was taken as one
# marker -- the last -- so (b) and (f) vanished and (c) to (g) jumped the run.
# Each marker in such a block is read on its own.
BARE_MARKER_RUNS = {'biology'}
_BARE_RUN = re.compile(r'^\([a-h]\)(?:\s+\([a-h]\))+$')
# Engineering captions a row of photographs with nothing but their romans, and
# the text layer can hand two captions over as one block: 2026 OL Q2(d) (paper
# page 3, y 757) sets three mechanism photographs captioned "(i)", "(ii)" and
# "(iii)", the block "(ii) (iii)" was taken as one marker -- the last -- and
# (ii) vanished (census flag roman-gap Q2(d), sub-markers found i and iii).
# Each caption in such a block is read on its own, as Biology's letters are.
# Gated to the sitting, each switched on only after its pages were rendered and
# every caption the split recovers was found printed there (2026-11-04):
#   2010 OL Q6(a)(iii), Q7(c)(iii); 2013 OL Q4(b)(ii), Q6(a)(i), Q7(c)(iii);
#   2016 OL Q6(a)(iii); 2017 OL Q1(h)(i), Q7(c)(iii); 2018 OL Q2(a)(ii),
#   Q7(c)(iii); 2019 OL Q6(a)(iii); 2026 OL Q2(d)(ii).
# Left off where the split would put a caption somewhere the page does not:
# 2015 OL's Q1(h) captions would take over the letter (i) and
# lose (i)-(m). 2012 and 2014 OL lose no caption romans. On the Higher papers it
# moves other readings (Q8(a)(i)) and is never on.
BARE_ROMAN_RUNS = {('engineering', y, 'ol') for y in (2010, 2013, 2016, 2017, 2018, 2019, 2026)}
# 2015 OL, switched on once FIGURE_BLOCKS takes Q1(h)'s and Q1(m)'s captions
# out first (below): the split then recovers Q2(a)(ii), the second furnace
# drawing's caption, and Q6(a)(iii), the third lathe component's, both printed
# on paper page 3 and page 5 (rendered and read 2026-11-04).
BARE_ROMAN_RUNS.add(('engineering', 2015, 'ol'))
# 2011 OL, switched on once STRIP_SET_PAGES reads its page 5 line by line
# (below): that text layer printed Q6(a)'s four captions after (b), so the
# split, alone, added a (b)(iii). Read in printed order the captions fall under
# (a), and the split recovers Q2(a)(iii), the third furnace drawing's caption
# on page 3, and Q6(a)(i)-(iv), the four work-holding photographs' (rendered
# and read 2026-11-05).
BARE_ROMAN_RUNS.add(('engineering', 2011, 'ol'))
_BARE_ROMAN = r'\((?:i{1,3}|iv|vi{0,3}|ix|x)\)'
_BARE_ROMAN_RUN = re.compile(rf'^{_BARE_ROMAN}(?:\s+{_BARE_ROMAN})+$')
# Chemistry prints 'Leaving Certificate Examination, 2021' (comma), Physics
# 'Leaving Certificate, 2021' — the strict form let footers leak into leaf
# text.
PAGE_FURNITURE = re.compile(
    r'^(?:Leaving Certificate(?:\s+Examination)?[,\s]+\d{4}'
    r'|There is no examination material on this page'
    r'|Do not hand this up)')
# Answer-booklet scaffolding: a numbered answer line, or a short fill-in label
# ending in a colon ('Named crop:', 'Symptoms:'). Verified across all ten
# papers: 294 such lines occur and not one is the opening line of a part.
FURNITURE = re.compile(r'^(\d{1,2}\.|[^.?!]{1,34}:)$')
TERMINAL = re.compile(r'[.?!]$')
# Biology, Chemistry and Physics set several parts inside one block, so a marker
# turns up mid-text: "(ii) How did the student make the temperature 0 °C?".
# Anchored on a following capital or bracket, which keeps "(15)" and "(a)" of a
# chemical name out of it.
# The lookahead accepts what a part can actually open with: a capital, a
# bracket, a digit ('(vi) 90 g of...'), a quote, or a mathematical-alphanumeric
# glyph — Chemistry 2022 OL Q10(a) opens '(vi) 𝐇...' and the [A-Z(] class lost
# the part.
# A gas or liquid state symbol is not a part either. 2023 HL Chemistry Q9 sets
# the equilibrium "PCl3 (g) + Cl2 (g) ⇌ PCl5 (g) ΔH = –87.9 kJ mol–1" in its
# stem, and the Greek capital the lookahead admits read the last "(g)" as Q9(g):
# an ask the paper never prints, held open by the census against a question
# whose four parts were all carded. So a "(g)" or "(l)" written straight after
# a formula and followed by the reaction's ΔH is passed over; no part opens
# "ΔH =" straight after a formula.
INLINE_MARKER = re.compile(
    r'\s(?=\((?:[a-hj-m]|i{1,3}|iv|vi{0,3}|ix|xi{0,3})\)'
    '\s+[A-Z(0-9"\u201c\u2018\'\u0391-\u03a9\U0001d400-\U0001d7ff])')
INLINE_MARKER_WIDE = re.compile(
    r'\s(?=\((?:[a-hj-r]|i{1,3}|iv|vi{0,3}|ix|xi{0,3})\)'
    '\s+[A-Z(0-9"\u201c\u2018\'\u0391-\u03a9\U0001d400-\U0001d7ff])')
# Chemistry goes further: a "(g)" or "(l)" written straight after a formula is
# that formula's state, whatever follows it. 2019 HL Q9 ends its stem's
# equation "2A (g) -> B (g) + 3C (g)" and runs straight on with "The graph
# shows that ...", and 2010 HL Q7 breaks its equilibrium "PCl5 (g) <-> PCl3 (g)
# + Cl2 (g)" across lines the same way: each read as a part (g) holding the
# equation, an ask neither paper prints. No Chemistry part from 2010 to 2026
# opens straight after a letter or digit, so no real part is lost.
# Subject-gated: across the other subjects the same rule moves the readings of
# Biology OL 2011-2018 and Physics 2026 HL Q4, which are those audits' to change.
STATE_SYMBOL_SUBJECTS = {'chemistry'}
INLINE_MARKER_STATES = re.compile(
    r'(?:(?<![A-Za-z0-9\u2080-\u2089])\s|\s(?!\([gl]\)\s))'
    r'(?=\((?:[a-hj-m]|i{1,3}|iv|vi{0,3}|ix|xi{0,3})\)'
    '\s+[A-Z(0-9"\u201c\u2018\'\u0391-\u03a9\U0001d400-\U0001d7ff])')
# 2016 HL Chemistry Q6(e) (paper page 7, y 403-417) prints "Draw the molecular
# structure of (i) octane, (ii) 2,2,4-trimethylpentane, (iii) ethylbenzene."
# -- three romans inside one sentence under one mark (9), which the census keeps
# as one ask, as it does this paper's Q4(a), Q4(e), Q7(a) and Q10(b). The digit
# the marker lookahead admits ("(vi) 90 g of ...") split it at "(ii) 2,2,4-":
# complete_leading_romans then made an (i) of "octane," and (iii)'s ask was
# filed inside (ii). A piece opening with a listed text is no part on that
# paper and is joined back to the piece before it. Gated to the sitting: no
# other paper's reading may move because of it.
INLINE_NOT_MARKERS = {('chemistry', 2016, 'hl'): ['(ii) 2,2,4-trimethylpentane, (iii) ethylbenzene.']}
# 2010 OL Chemistry Q7(b) (paper page 5, x 70, y 320) prints "Give the systematic (IUPAC)
# names for (i) C2H2, (ii) CH3COOH." on one line under one mark (6). The capital each formula
# opens with let the marker lookahead split it: the census counted a leaf "C2H2," (flag
# empty-leaf) and a leaf "CH3COOH. (6)", where this paper's Q2(b), Q6(a), Q7(a) and Q8(b),
# their romans in a sentence the same way, are each one ask. Joined back, as 2016 HL's.
INLINE_NOT_MARKERS[('chemistry', 2010, 'ol')] = ['(i) C2H2,', '(ii) CH3COOH.']
# The inverse: romans set INSIDE a sentence, each opening its ask in lower case,
# that the paper prices as parts of their own. 2023 HL Physics Q4 (paper page 4,
# lines 22-23) prints "How did the student (ii) cool the water, (iii) dry the
# steam?" and "Why did the student (iv) cool the water, (v) dry the steam?" under
# its (i) and before its (vi), group mark (24); the scheme (page 9) prices (ii),
# (iii), (iv) and (v) each on its own. The lower case after each marker kept the
# marker lookahead from splitting them, so the census read Q4(i) and Q4(vi) only
# (flag roman-gap) and the cards for Q4(ii)-(v) were orphans. A piece holding a
# listed text after its start is split there. Gated to the sitting: no other
# paper's reading may move because of it.
INLINE_SENTENCE_MARKERS = {('physics', 2023, 'hl'): ['(ii) cool the water,', '(iii) dry the steam?',
                                                     '(iv) cool the water,', '(v) dry the steam?']}
# 2020 HL Physics prints romans inside a sentence three times (rendered and looked at):
# Q6 (paper page 5) "Calculate (v) how long the ball was in the air," before its (vi) and
# (vii); Q8 (page 7) "Define (i) radioactivity, (ii) the becquerel. (9)" before its (iii);
# Q9 (page 7) "Calculate (iv) the tension in the string, (v) the speed of sound in the
# string. (24)" between its (iii) and (vi). The scheme (PDF pages 10, 12, 13) prices each of
# Q6(v), Q8(i), Q8(ii), Q9(iv) and Q9(v) on its own ("6", "6", "3", "12", "6"). Each
# reached the walker inside one block opening in a word, so the census read Q6 without
# (v), Q8 from (iii), Q9 without (iv) and (v) (flags roman-gap).
INLINE_SENTENCE_MARKERS[('physics', 2020, 'hl')] = [
    '(v) how long the ball was in the air,',
    '(i) radioactivity,', '(ii) the becquerel.',
    '(iv) the tension in the string,', '(v) the speed of sound in the string.']
# 2019 HL, independently checked against paper pp3/5/6/8 and scheme pp8/11/13/15:
# these inline lower-case romans are separately marked tasks. Q3 has six
# method questions; Q6, Q8 and Q10 each contain a two-part calculation/readout.
# Keep this repair specific to the reviewed sitting.
INLINE_SENTENCE_MARKERS[('physics', 2019, 'hl')] = [
    '(i) crush the ice,', '(ii) dry the ice?',
    '(iii) crushed,', '(iv) dried?',
    '(v) use warm water,', '(vi) use melting ice?',
    '(i) its radius of orbit,', '(ii) its angular velocity.',
    '(i) point A,', '(ii) the slope of the graph?',
    '(i) the wavelength of the sound wave,', '(ii) the speed of sound in air.']
# 2018 HL Q9, paper p7 and scheme p12: inline lower-case romans are
# separately priced (3, 6, 6, 3), not one holistic prose answer.
INLINE_SENTENCE_MARKERS[('physics', 2018, 'hl')] = [
    '(i) list the primary colours of light,',
    '(ii) name a pair of complementary colours of light.',
    '(iii) a long straight current‐carrying wire,',
    '(iv) a current‐carrying solenoid.']
# 2016 HL Physics and Chemistry, paper pp4/8 and scheme pp17/26 (rendered and looked at, 12 Dec 2026): Q6(c) prints
# "... calculate the current flowing through (iii) a 100 W filament bulb," inside the paragraph after (ii), then
# "(iv) a 25 W CFL." on a line of its own; Q10(d) prints "... calculate (vii) the current I, (viii) the mass of oxygen
# gas released. (33)" after (vi). The scheme prices each roman on its own ("6", "3"; "6", "9"); the census read
# Q6(c) without (iii) and Q10(d) without (vii) and (viii), their words in (ii)'s and (vi)'s.
INLINE_SENTENCE_MARKERS[('physics-and-chemistry', 2016, 'hl')] = [
    '(iii) a 100 W filament bulb,', '(vii) the current I,', '(viii) the mass of oxygen gas released.']
# 2014 and 2015 Physics and Chemistry (census audit, 12 Dec 2026, each page rendered and looked at; the scheme prices
# every one of these romans on its own). Repaired where a letter's romans open lines of their own (2014 HL Q2(c),
# Q2(d), Q6(a); 2015 HL Q5(d), Q6(d), Q12(c)) or where the census reads some of a run and misses the rest (2014 OL
# Q2: (i), (ii), (v) read; 2015 OL Q2: (v) only). Romans printed inside one sentence of a letter the census holds
# whole ("Define (i) work, (ii) power.") stay one leaf, as in every other sitting of the subject; their cards are
# filed per roman by the ledger. 2015 OL Q9(a) is split as well: "The following reaction occurs:" is read as page
# furniture, and the asks after it fell out of the leaf's text.
INLINE_SENTENCE_MARKERS[('physics-and-chemistry', 2014, 'hl')] = [
    '(i) one precaution taken', '(ii) how the applied force was measured,', '(iii) how the timing system',
    '(i) the acceleration of the object,', '(ii) the force applied to the object,', '(iii) the work done,',
    '(iv) the power developed.', '(v) the distance travelled,', '(vi) the force acting on the object?',
    '(i) the mass of sphere A', '(ii) the gravitational force between']
INLINE_SENTENCE_MARKERS[('physics-and-chemistry', 2014, 'ol')] = [
    '(iii) the weight of the bale of hay,', '(iv) the potential energy lost by the bale of hay in its fall,']
INLINE_SENTENCE_MARKERS[('physics-and-chemistry', 2015, 'hl')] = [
    '(i) the current drawn from a 2.8 V battery', '(ii) the electrical energy that would be used',
    '(i) advantageous to the environment,', '(ii) harmful to the environment.',
    '(i) the number of moles contained', '(ii) the number of moles of sulfuric acid', '(iii) the volume of oxygen,',
    '(iv) the number of moles of calcium carbonate', '(v) the mass of calcium sulfate formed.']
INLINE_SENTENCE_MARKERS[('physics-and-chemistry', 2015, 'ol')] = [
    '(i) mass,', '(ii) acceleration.', '(iii) the acceleration of the toy car',
    '(iv) the net force produced by the toy car', '(i) oxidised,', '(ii) reduced.']
# 2012 and 2013 Physics and Chemistry (census audit, 12 Dec 2026, pages rendered and looked at): 2012 OL Q2 reads
# only (v) of its five romans (the scheme prices each); 2013 HL Q6(b)'s three "Calculate" romans open lines of their
# own, and Q2(e)(i) opens its own line under "(e) Calculate" (its text took (iv)'s closing ask). 2012 HL Q1(e) "What
# phenomenon occurs at (i) A, (ii) B?" and 2013 HL Q7(i) "Identify (i) the conjugate acid of H2PO4– (ii) the
# conjugate base of HF." are one sentence of a short item, held whole as the subject's other such items are.
INLINE_SENTENCE_MARKERS[('physics-and-chemistry', 2012, 'ol')] = [
    '(i) acceleration,', '(ii) kinetic energy.', '(iii) the acceleration of the athlete',
    '(iv) the net force produced by the athlete']
INLINE_SENTENCE_MARKERS[('physics-and-chemistry', 2013, 'hl')] = [
    '(i) the refractive index of the glass', '(ii) the critical angle for the glass',
    '(iii) the speed of light in the glass.', '(i) the change in momentum when a large raindrop']
INLINE_NOT_MARKERS[('physics-and-chemistry', 2012, 'hl')] = ['(i) A,', '(ii) B?']
INLINE_NOT_MARKERS[('physics-and-chemistry', 2013, 'hl')] = ['(ii) the conjugate base of HF.']
# 2010 and 2011 Physics and Chemistry (census audits, 14 Dec 2026, every paper page rendered and looked at; the scheme
# prices each of these romans on its own). Runs the census read only in part: 2010 HL Q2 ("Define (i) mass, (ii)
# weight. (6)" before (iii)-(viii) on lines of their own), 2010 OL Q2 ((v)-(vii) read of seven) and Q11 ((v), (vi) read
# of six), 2011 OL Q2 ((iii)-(vii) read of seven). Held whole, as the subject's other one-sentence items are: 2010 HL
# Q7(c) "What type of bond holds the carbon atoms together: (i) within each layer, (ii) between adjacent layers?"
# (the scheme prices it together, "5, 1"); 2011 OL Q6(b) "Name each of the regions labelled (i) A, (ii) B. (12)" (its
# capitals had opened romans, as 2012 HL Q1(e)'s did) and Q4, whose two runs "(i) heat, (ii) temperature." and "(i)
# Xθ, (ii) X100, represent? (12)" print the same romans twice (the census held one fragment, "(ii) 100 X , represent?",
# the subscript read before its letter); their cards are filed by the ledger.
INLINE_SENTENCE_MARKERS[('physics-and-chemistry', 2010, 'hl')] = ['(i) mass,', '(ii) weight.']
INLINE_SENTENCE_MARKERS[('physics-and-chemistry', 2010, 'ol')] = [
    '(i) velocity,', '(ii) acceleration.', '(iii) the acceleration of the bumper car',
    '(iv) the distance travelled by the bumper car', '(i) ethanol,', '(ii) ethene.', '(iii) ethanol,', '(iv) sodium.']
INLINE_SENTENCE_MARKERS[('physics-and-chemistry', 2011, 'ol')] = ['(i) weight,', '(ii) work.']
INLINE_NOT_MARKERS[('physics-and-chemistry', 2010, 'hl')] = ['(ii) between adjacent layers?']
INLINE_NOT_MARKERS[('physics-and-chemistry', 2011, 'ol')] = ['(ii) 100 X , represent?', '(i) A,', '(ii) B. (12)']
PHYSICS_DEFERRED_INLINE = {(2022, 'hl'): [
    '(iii) the value of d,', '(iv) the value of',
    '(i) displacement,', '(ii) velocity.',
    '(iv) the energy of a photon', '(v) the energy of the most',
    '(i) potential difference,', '(ii) resistance.',
    '(vi) as an', '(vii) as a voltmeter.',
    '(iv) maximum velocity,', '(v) maximum acceleration?',
    '(iii) plate A,', '(iv) plate B.',
    '(vi) plate A,', '(vii) plate B,', '(viii) plate X,', '(ix) plate Y.',
]}

# A block opening with a marker that is words of the question's lead-in, not a part. 2010 OL
# Chemistry Q3 (paper page 3, x 70, y 466-481) says what the student was asked, "(i) to
# identify the salts by means of flame tests, (ii) to confirm the identity of the anion
# ...", before its parts (a) and (b) (18, 32). Read as a roman it made Q3 a roman-major
# question, its (a) and (b) were then taken for lines of an ask, and the census counted
# Q3(i)-(iii) where the paper prints Q3(a) and (b)(i)-(iii). A block opening with a listed
# text is read as words of what is open (the ask, or else the lead-in), as CROSSREF's are.
# Gated to the sitting: no other paper's reading may move because of it.
PROSE_MARKER_BLOCKS = {('chemistry', 2010, 'ol'): ['(i) to identify the salts by means of flame tests,']}
# 2011 HL Physics and Chemistry Q7(k) (paper page 6, a strip-set page where every printed line is its own block):
# "(k) From the following list of hydrides, select (i) an acidic substance, / (ii) a substance that is gaseous at room
# temperature." is one sentence of a short item (the scheme prices it together, "5, 1"); its second line opens on
# "(ii)". Held whole, as the subject's other one-sentence items are.
PROSE_MARKER_BLOCKS[('physics-and-chemistry', 2011, 'hl')] = ['(ii) a substance that is gaseous at room temperature.']
# 2010 HL Physics and Chemistry Q7(c) (paper page 6): "What type of bond holds the carbon atoms together:" then, on a
# line of its own, "(i) within each layer, (ii) between adjacent layers?" (INLINE_NOT_MARKERS joins the two romans;
# the line is then words of (c), one leaf, as Q7(h) and Q7(j) beside it are).
PROSE_MARKER_BLOCKS[('physics-and-chemistry', 2010, 'hl')] = ['(i) within each layer, (ii) between adjacent layers?']
# Mathematics only. The SEC's maths font maps its italic letters onto Syriac
# and Arabic Supplement code points (U+0700-U+077F: "f(x)" arrives as
# "\u0742(\u0754)"), so a part that opens with a function -- 2017 HL Paper 1
# Q3(b) "(b) f(x) = ln(3x\u00b2 + 2) and g(x) = x + 5" -- failed the lookahead
# above, stayed welded to the tail of (a), and its card shipped as an orphan.
# Gated to maths so every other subject's census is unchanged by
# construction: no other subject's papers set their letters in that font.
MATHS_INLINE_MARKER = re.compile(
    r'\s(?=\((?:[a-hj-l]|i{1,3}|iv|vi{0,3}|ix|xi{0,3})\)'
    '\s+[A-Z(0-9"\u201c\u2018\'\u0391-\u03a9\U0001d400-\U0001d7ff\u0700-\u077f])')
# 2026 HL Physics, two readings of the same kind (rendered and looked at):
# * Q4 (paper page 5) prints its data table's units in brackets, "mass of copper
#   calorimeter (g) | 64.6" and two rows more; each "(g) <value>" cell reached the
#   walker as a block of its own, and the first, read as a LETTER, made Q4 letter-major:
#   its romans (i)-(vi) filed under a phantom Q4(g), and (vi)'s "(a) the energy gained
#   by the calorimeter," "(b) the mass of steam used," "(c) the specific latent heat"
#   were promoted to parts Q4(a)-(c). The paper prints Q4(i)-(vi), (vi) holding (a)-(c).
#   A unit cell is words of the lead-in (its table), not a part.
# * Q14 (pages 16-18) is letter-major, (a)-(d), and prints letters INSIDE five romans:
#   (a)(iii) "(a) Resolve ... (b) Calculate ...", (b)(i) "(a) angular velocity, (b)
#   frequency.", (b)(iii) "(a) Calculate ... (b) State ...", and in (d)'s Part (a)
#   (iv) "(a) the strong nuclear force ... (b) how many times stronger ...", Part (b)
#   (iii) "(a) Draw a circuit diagram ... (b) Label the input voltage ...". Each was
#   read as a top-level letter: Q14(a)(iii) and Q14(b)(iii) came out empty, (b)(i) read
#   "Explain what is meant by Explain what is meant by a bi-polar transistor.", and
#   (d)'s Part (b) (i), (ii), (iv) filed under Q14(b). Read as lines of the roman that
#   is open, each stays in its own ask; (d)'s Part (b) romans then share the keys of
#   Part (a)'s, the two printed alternatives of "Answer either part (a) or part (b)."
#   (carded as routes of one leaf each).
PROSE_MARKER_BLOCKS[('physics', 2026, 'hl')] = [
    '(g) 64.6', '(g) 144.7', '(g) 145.8',
    '(a) Resolve the velocity of the boat', '(b) Calculate the magnitude and the',
    '(a) angular velocity,', '(b) frequency.',
    '(a) Calculate the minimum frequency heard', '(b) State the observed frequency',
    '(a) the strong nuclear force between the two protons,', '(b) how many ',
    '(a) Draw a circuit diagram to show how a transistor', '(b) Label the input voltage']
# 2025 HL Physics Q14 (paper page 18, rendered and looked at) is letter-major, (a)-(d),
# and prints two letters INSIDE (c)(iv): "(iv) A sample of Iodine-131 contains 2 x 10^15
# atoms. Calculate" / "(a) the rate of decay of the sample," / "(b) how long it would take
# for 1.75 x 10^15 nuclei to decay. (11)". Each was read as a top-level letter, so the
# walker stood at (b) when "(d) (i) State Coulomb's law." arrived; the jump from (b) to
# (d) was taken for a table unit, and (d)'s five romans (i)-(v) filed under Q14(b)'s keys
# (the census read Q14(b)(i) as "State which glass Y or Z ... State Coulomb's law" and
# printed no Q14(d)). Read as lines of the roman that is open, (a) and (b) stay in
# Q14(c)(iv), and (d)(i)-(v) are keyed as the paper prints them.
PROSE_MARKER_BLOCKS[('physics', 2025, 'hl')] = [
    '(a) the rate of decay of the sample,', '(b) how long it would take for 1.75']
# 2026 OL Physics Q14 (pages 15 and 17, rendered and looked at) is letter-major, (a)-(d),
# and prints letters INSIDE four romans: (b)(ii) "(a) Copy and complete the diagram ... (b)
# Label a node and an antinode on your diagram.", (d)(i) "(a) the magnet is moved into the
# coil, (b) the magnet is moved out of the coil.", (d)(iii) "(a) the magnet is moved in and
# out of the coil more quickly, (b) a similar sized copper rod ...", (d)(iv) "(a) Suggest a
# reason why a galvanometer ... (b) Draw the circuit symbol for a galvanometer. (28)". Each
# was read as a top-level letter: Q14(b)(ii) took (d)(ii)'s "Calculate the magnetic flux",
# (d)(iii) and (d)(iv) filed under Q14(b)'s (iii) and (iv), and the census printed
# Q14(d)(i) alone. Read as lines of the roman that is open, each stays in its own ask and
# (d)(ii)-(iv) are keyed as the paper prints them.
PROSE_MARKER_BLOCKS[('physics', 2026, 'ol')] = [
    '(a) Copy and complete the diagram on the right to show the fundamental frequency in a pipe closed',
    '(b) Label a node and an antinode on your diagram.',
    '(a) the magnet is moved into the coil,', '(b) the magnet is moved out of the coil.',
    '(a) the magnet is moved in and out of the coil more quickly,',
    '(b) a similar sized copper rod is moved in and out of the coil.',
    '(a) Suggest a reason why a galvanometer may be used', '(b) Draw the circuit symbol for a galvanometer.']
# 2024 OL Physics Q14 (paper page 13, rendered and looked at) is letter-major, (a)-(d), and
# prints two letters INSIDE (b)(iv): "(iv) (a) Draw a circuit diagram to show a semiconductor
# diode connected in series with a filament bulb." / "(b) Indicate if the bulb is lighting or
# not. (10)". Each was read as a top-level letter: the (a) ask filed as words of Q14(a)'s
# lead-in, the (b) ask as words of Q14(b)'s, and the census read Q14(b)(iv) empty (flag
# empty-leaf). Read as lines of the roman that is open, both stay in Q14(b)(iv).
PROSE_MARKER_BLOCKS[('physics', 2024, 'ol')] = [
    '(a) Draw a circuit diagram to show a semiconductor diode connected in series',
    '(b) Indicate if the bulb is lighting or not.']
# A block holding nothing but figure labels ('A B C', 'A: B: C:'). It captions
# the artwork, so it belongs to the figure, not to the question's prose.
LABELS_ONLY = re.compile(r'^[A-H]\s*:?(\s+[A-H]\s*:?)*$')


ROMAN_RUN = ['i', 'ii', 'iii', 'iv', 'v', 'vi', 'vii', 'viii', 'ix', 'x',
             'xi', 'xii']


def _next_marker(tok):
    """The token that would come after this one in a printed run."""
    if tok in ROMAN_RUN:
        i = ROMAN_RUN.index(tok)
        return ROMAN_RUN[i + 1] if i + 1 < len(ROMAN_RUN) else None
    if len(tok) == 1 and tok.isalpha():
        nxt = chr(ord(tok) + 1)
        return 'j' if nxt == 'i' else nxt
    return None


# A marker that OPENS a printed line. Either it has the line to itself, or the
# ask begins on it in lower case -- 2023 HL Chemistry sets "(vi)" alone and
# then "(vii) are not involved in bonding?" on one line. A cross-reference
# never opens a line: it sits inside a sentence ("at part (a) above").
# The gap after the marker may be set in no-break spaces: 2022 HL Chemistry
# prints "(iii)\xa0\xa0 sulfur (S)," and [ \t] lost Q10(c)(iii).
LINE_OPENING_MARKER = re.compile(
    r'^\(([a-hj-l]|i{1,3}|iv|vi{0,3}|ix|xi{0,3})\)(?:[ \t]*$|[ \t]+(?=[a-z]))')
# Subject-gated (Chemistry, the reader that met it): the same marker with any
# white space after it, no-break spaces included.
ANY_SPACE_MARKER_SUBJECTS = {'chemistry'}
LINE_OPENING_MARKER_ANY_SPACE = re.compile(
    r'^\(([a-hj-l]|i{1,3}|iv|vi{0,3}|ix|xi{0,3})\)(?:\s*$|\s+(?=[a-z]))')
LINE_OPENING_MARKER_WIDE = re.compile(
    r'^\(([a-hj-r]|i{1,3}|iv|vi{0,3}|ix|xi{0,3})\)(?:[ \t]*$|[ \t]+(?=[a-z]))')


def _split_own_line_markers(raw, any_space=False, wide=False, maths=False):
    """Flatten a block, but let a marker printed ALONE on its line start one.

    A block is flattened to a single line, and INLINE_MARKER -- which finds the
    markers inside it -- requires the ask to begin with a CAPITAL. That rule is
    right for running prose, where "(a), (b) and (c)" is a cross-reference and
    not a marker: relaxing the case would admit 470 of those across the corpus,
    nearly all of them rubrics ("Answer either (a) or (b)") and back-references
    ("at part (a) above").

    But a shared stem hands its asks to LOWERCASE continuations. 2023 HL
    Chemistry Q10(a) prints "A single benzene molecule has 42 electrons. How
    many of these electrons" and then "(iii) are involved in carbon to hydrogen
    bonding,". Flattened, that is indistinguishable from a cross-reference; on
    the page it is not, because the marker has a line to ITSELF. So split
    before flattening and the case rule never has to be relaxed.

    Chemistry's paper census gains 117 leaves and Home Economics one; the other eight subjects gain
    and lose none, because their PDFs already break those markers into blocks
    of their own. The asks were being lost, not merely mis-keyed: five cards
    were shipping as ORPHANS against parts the census said the paper does not
    print, and the paper prints every one of them.
    """
    lines = [l.strip() for l in raw.splitlines() if l.strip()]
    out, cur, last = [], [], None
    for i, line in enumerate(lines):
        m = (LINE_OPENING_MARKER_WIDE if wide else
             LINE_OPENING_MARKER_ANY_SPACE if any_space else LINE_OPENING_MARKER).match(line)
        tok = m.group(1) if m else None
        alone = m and line == m.group(0).strip()
        # Alone on its line, with the ask starting below it: a marker.
        split = bool(cur and alone and i + 1 < len(lines)
                     and lines[i + 1][:1].islower())
        # Sharing its line with the ask, in lower case: a marker ONLY where it
        # continues a run this block has already broken. 2023 HL Chemistry sets
        # "(vi)" alone and then "(vii) are not involved in bonding?" on one
        # line. Without the run test this also split "suggest how (i) health
        # and wellbeing and\n(ii) responsible living might influence food
        # choices" -- one 20-mark ask in 2021 HL Home Economics, whose "(i)"
        # sits mid-line and is rightly left alone -- into a phantom second
        # part. The census's own roman-gap flag caught it: a lone (ii).
        if cur and m and not alone and last and tok == _next_marker(last):
            split = True
        # A wide-run sitting (LETTER_RUNS) opens a letter's romans in lower
        # case straight under the letter's own line: 2010 HL Engineering sets
        # "(n)" alone, its ask, then "(i) mobile phone;", and the run test
        # above never fires because (i) does not follow (n).
        if wide and cur and m and not alone and tok == 'i' and last \
                and last not in ROMAN_RUN:
            split = True
        # Older Maths papers also use ordinary italic ASCII: 2015 OL P1
        # Q3(c) starts "g(x) is a function" on its own printed line, in the
        # same PDF block as (b). Require both a line-leading marker and
        # function notation; do not relax the general lowercase prose rule.
        if maths and cur and m and re.match(r'^\([a-z]+\)\s+[a-z]\(', line):
            split = True
        if split:
            out.append(' '.join(' '.join(x.split()) for x in cur))
            cur = []
        if split or (m and alone):
            last = tok
        cur.append(line)
    if cur:
        out.append(' '.join(' '.join(x.split()) for x in cur))
    return out


# Subjects whose PAPERS (not just schemes) reach the text layer through a
# mangled subset font. Technology's papers print "SecƟon A" and "quesƟons",
# which no marker regex matches: 2021 Ordinary censused 4 asks against its
# neighbours' 26. The repair is opt-in per subject rather than global because
# applying it to Chemistry also repairs a PUA delta inside an equilibrium
# equation, and the reader then reads that equation's gas-state symbol "(g)"
# as a part marker — a false ask, and a pre-existing marker bug (2023 HL Q9
# already shows it) that is not this pipeline's to change by accident.
# Applied Maths' 2023-2025 answer booklets are set in the same Word subset
# fonts: "There are ten quesƟons on this paper" and "QuesƟon 1" are what the
# text layer holds, so QHEAD matched nothing at all and the 2024 Higher paper
# censused as ZERO asks. The 2021-2022 papers set their algebra in the same
# way — "଺ହ u" for six fifths of u — and glyphmap.json already knows both.
MANGLED_PAPERS = {'technology', 'applied-maths'}

_GLYPHS = {}


def _repair(text, subject):
    """Undo the subset-font mangling in the paper's text layer.

    Word embeds its fonts as subsets whose ToUnicode CMap is wrong, so
    "Section A" reaches the text layer as "SecƟon A". glyphmap.json is derived
    from the corpus by derive_glyphs.py (never hand-mapped). Every key is
    above U+0100, so ordinary text — fadas included — is untouched.
    """
    if subject not in _GLYPHS:
        import json
        here = os.path.dirname(os.path.abspath(__file__))
        table = {}
        for name in ('glyphmap.json', f'glyphmap-{subject}.json'):
            path = os.path.join(here, name)
            if os.path.exists(path):
                with open(path) as fh:
                    table.update({ord(k): v for k, v in json.load(fh).items()})
        _GLYPHS[subject] = table
    return text.translate(_GLYPHS[subject])


# Subjects that print a question's number in a left gutter, as its own text
# block beside the question rather than welded to it. A lone "1." is otherwise
# indistinguishable from the answer booklet's numbered ruled lines — which is
# why the reader refuses it (see _all_blocks) — so the join is made here, on
# the geometry: a marker-only block whose baseline overlaps the block to its
# right, and which sits to the left of it, IS that block's marker.
GUTTER_MARKERS = {'technology'}
# Subjects whose papers set the part-level OR as the LAST LINE of the ask
# above it rather than as a block of its own. Engineering centres the word
# under the ask it closes, and the block segmentation takes it into that
# block: 2023 Ordinary prints "(iii) Malleability. OR" and then a bare "(d)"
# whose own (i) and (ii) are a different question, and "(iii) Name two items
# of personal protective equipment (PPE) ... operating a lathe. OR" before a
# second (c). Read as text, the word stayed on the first branch's last roman
# and the second branch's romans welded onto the first's with nothing
# between them -- "Toughness, Describe two areas where robotic technology is
# used in health care." -- which is one ask with two halves, not the choice
# the paper sets. Subject-gated, like GUTTER_MARKERS, because it is a claim
# about how this subject's papers are typeset: no other subject's reading
# may move because of it.
TRAILING_OR = {'engineering'}
# Subjects whose older papers close a question with a printed rule and set the
# next question's head straight after it in the same block: 2010-2012 Higher
# Chemistry reads "(d) ... (12) ___________ 3. A stopwatch was started ...",
# and with no closed sentence before the "3." the inline head was invisible,
# so Questions 3 and 7 of 2010, 2 of 2011 and 2, 5 and 7 of 2012 vanished from
# the census. The rule is dropped so the head follows the closing "(12)".
# Subject-gated: Biology, Business and Home Economics papers print the same
# shape, and their readings must not move because of a Chemistry fix.
RULED_HEADS = {'chemistry'}
_RULED_HEAD = re.compile(r'\s*_{3,}\s*(?=\d{1,2}\.\s+[A-Z(])')
# 2015 OL Chemistry (paper page 4) closes Question 4 with a rule DRAWN as a
# vector line (y 504, x 218-395), not typed as "____", and the text layer sets
# the next head in the same block as Q4(k)B's word list: "... calcium gold
# mercury sodium 5. The diagram shows a small part of a sodium chloride (NaCl)
# crystal ...". With no closed sentence before the "5." (INLINE_QHEAD) and no
# underscores to drop (_RULED_HEAD), Question 5 was invisible and its six asks
# were filed under Question 4 (census flag "question-gap: questions found [1, 2,
# 3, 4, 6, 7, 8, 9, 10, 11]"). The head is split off where the page prints it.
# Gated to the sitting: no other paper's reading may move because of it.
DRAWN_RULE_HEADS = {('chemistry', 2015, 'ol'): ['5. The diagram shows a small part']}
# 2012 HL Chemistry (paper page 5) sets the three conversions Q6(a) asks about in a
# column right of its words: "(i) C6H14 (l) -> 4H2 (g) + [benzene] (l)", "(ii) C14H30 (l)
# -> ... + X (g)", "(iii) CH3(CH2)6CH3 (l) -> [2,2,4-trimethylpentane, drawn] (l)" (x 257-538,
# y 49-152). Its text block opens at y 23.8, above the "6." head (y 49.3), so it was read
# first and its romans were filed under Question 5: the census counted Q5(e)(i)-(iii) holding
# the equations and lost Q5(e) itself ("Boron trichloride (BCl3) is a colourless gas. Would
# you expect (i) the B-Cl bonds, (ii) the BCl3 molecules, to be polar or non-polar? Justify
# your answers." (9)). The romans number a figure's equations, which Q6(a) asks about in one
# sentence ("For each conversion, (i) to (iii), name the process involved." (8)): no ask is
# printed there, and the block is left out as a figure's. Gated to the sitting.
FIGURE_BLOCKS = {('chemistry', 2012, 'hl'): [
    '(i) C6H14 (l) → 4H2 (g) + (l) (ii) C14H30 (l) → C7H16 (l) + C3H6 (g) + X (g) '
    '(iii) CH3(CH2)6CH3 (l) → (l)']}
# 2026 OL Engineering Q2(c) (paper page 3) labels its mountain-bike photograph
# "saddle seat", "frame", "tyre" and "mountain bike" (x 291-549, y 496-641), and
# the text layer sets those callouts after Q2(d)'s captions, so they were read
# as the words of Q2(d)(iii), the third mechanism photograph's caption. They are
# the photograph's labels, which Q2(c)(i) asks about ("for each of the parts
# labelled on the mountain bike shown"): no ask is printed there. Gated to the
# sitting.
FIGURE_BLOCKS[('engineering', 2026, 'ol')] = ['saddle seat frame', 'tyre', 'mountain bike']
# 2011 HL Engineering Q1(m) (paper page 3) captions its two thread drawings "(i)"
# and "(ii)", which the ask names ("the thread machined at (i) and ... the
# thread rolled at (ii) shown below"); read as markers, the captions made a
# Q1(m)(ii) holding the page footer and the Section B heading. One ask, no parts.
FIGURE_BLOCKS[('engineering', 2011, 'hl')] = ['(i) (ii)']
# 2011 HL Physics and Chemistry Q7(o) (paper page 6) labels its two ring drawings "(i)" and "(ii)", which the ask names
# ("Name the two aromatic compounds (i) and (ii), shown in Figure 12 ..."; the scheme prices it as one item, "5, 1"):
# read as markers the labels made Q7(o)(i) "and" and Q7(o)(ii) holding the figure's caption. One ask, no parts.
FIGURE_BLOCKS[('physics-and-chemistry', 2011, 'hl')] = ['(i) (ii)']
# 2010 HL Physics and Chemistry Q1(o) (paper page 2) prints the fusion equation "2 1 H + 2 1 H → 4 2 He + energy" as a
# block of its own; once Question 2's inline "(i)" is a marker the block read as the head of Question 2 ("2 ..."),
# and Q1(o) lost its ask "Explain why a large quantity of energy is produced in this reaction." into Q2's stem.
FIGURE_BLOCKS[('physics-and-chemistry', 2010, 'hl')] = ['2 1 H + 2 1 H → 4 2 He + energy']
# 2015 OL Engineering paper page 2. Q1(h) captions its two thread pictures
# "(i)" and "(ii)" ("Name the thread forms suitable for each of the following:
# (i) Engineering machine vice, (ii) Machine screw.", the names set on the same
# line), and the text layer hands the two labels over as a block of their own
# after Section B's "(i) Describe the main operating features ...": read as
# markers they made the letter (i) a roman run, the census counting Q1(i)(i)
# "...of the following: A" and Q1(i)(ii) "Spot welding machine ...". Q1(m)
# names its two tool photographs "(i)" and "(ii)" in its own sentence ("Name
# the two cutting tools shown at (i) and (ii).") and the labels came as two
# more blocks, making a Q1(m)(i) with no words and a Q1(m)(ii) holding the
# page footer. "A" is (g)'s label on the cam drawing ("Name the mechanism
# labelled A"), read into Q1(i)'s words. All four are the pictures' labels:
# no ask is printed there, so each part is one ask, as 2011 HL Q1(m) is.
FIGURE_BLOCKS[('engineering', 2015, 'ol')] = ['(i) (ii)', '(i)', '(ii)', 'A']
# 2014 OL Engineering paper page 2, the same two layouts: Q1(g) captions its
# two thread drawings "(i)" and "(ii)" ("Identify the two thread forms
# shown."), and the text layer sets the pair as a block of its own after
# Section B's "(i) Describe ...", where, read as markers, it made the letter
# (i) a roman run (the census counted Q1(i)(i) and Q1(i)(ii)); Q1(m)'s two
# photograph labels, split off its block by WELDED_HEADS, are the same pair.
# One ask each.
FIGURE_BLOCKS[('engineering', 2014, 'ol')] = ['(i) (ii)']
# 2020 OL Physics Q3 (paper page 3, rendered and looked at) prints a graph between its (ii) and
# (iii): 1/length (m-1) from 0 to 4.5 against frequency (Hz) from 0 to 600. Its vertical axis
# labels reach the walker as blocks of their own ("4.5", "4", "3.5", ...), and the lone "4"
# (its neighbours "4.5" and "3.5" are no bare integers, so the axis rule missed it) was read
# as the head of Question 4: Q3(iii)-(vi) were filed under Q4's keys, the real "4." was taken
# for words of Q4(vi), and the census read Q3(i)-(ii) and Q4(i)-(vi) where the paper prints
# Q3(i)-(vi) and Q4(i)-(vi). The axis labels are a figure's, not words of any part. Each is
# printed once on this paper. Gated to the sitting.
FIGURE_BLOCKS[('physics', 2020, 'ol')] = ['4.5', '4', '3.5', '3', '1/length (m–1)', '2.5', '2', '1.5', '1',
                                          '0.5', '0', '0 100 200 300 400 500 600', 'frequency (Hz)']
_TRAILING_OR = re.compile(r'\s+OR\s*$')
_BARE_MARKER = re.compile(r'^\((?:[ivx]{1,4}|[a-m])\)$')


def _before_trailing_or(text):
    """The block without its trailing OR, or None if it carries none.

    The word counts only after a closed sentence, or after a bare marker:
    2024 Ordinary sets "(iv) OR" under the fourth of four instrument
    photographs, whose markers carry no words of their own. A sentence that
    merely ends on the word is not one.
    """
    m = _TRAILING_OR.search(text)
    if not m:
        return None
    head = text[:m.start()].rstrip()
    if head.endswith(('.', '?', '!')) or _BARE_MARKER.match(head):
        return head
    return None


_MARKER_ONLY = re.compile(r'^\(?(\d{1,2}|[a-z]|[ivx]{1,4})[.)]?$')


def _join_gutter_markers(blocks):
    """Weld a gutter marker onto the block it heads.

    The blocks arrive sorted by (top, left), so a marker set in the left
    gutter normally comes FIRST and its question follows. Not always: the
    marker's own box can start a few points lower than the paragraph beside it
    -- "8." at y=290 against a question block at y=287 -- and the sort then
    puts the marker after the text it heads. Looking only forward left those
    markers standing alone, which cost 2021 Higher its Question 8 and 2021
    Ordinary its Question 5: the question's text was filed under the question
    before it, and the marker became an empty question the census then
    dropped. So the partner is looked for on both sides, forward first.
    """
    out, used = [], set()
    partner = {}

    def _tail_marker_first(b):
        # A head the PDF stores at the END of its own question's block:
        # 2014 Ordinary page 4 is one block, "In the box provided, make a well
        # proportioned 2D sketch of ... arrow A." and then "7." on a line of
        # its own, so Question 7 was read as more of Question 6. Only a block
        # of prose with no ruled answer line and no other numbered line, whose
        # LAST line is the bare number, is turned round.
        lines = [l.strip() for l in b[4].splitlines() if l.strip()]
        if len(lines) < 2 or not re.fullmatch(r'\d{1,2}\.', lines[-1]) \
                or any('_' in l or re.match(r'\d{1,2}\.', l) for l in lines[:-1]) \
                or not re.search(r'[a-z]{3,}', ' '.join(lines[:-1])):
            return b
        return (b[0], b[1], b[2], b[3], '\n'.join([lines[-1]] + lines[:-1]) + '\n')

    blocks = [_tail_marker_first(b) for b in blocks]

    def _pair(i, b, slack):
        hits = []
        for j in list(range(i + 1, min(i + 4, len(blocks)))) + \
                list(range(i - 1, max(i - 4, -1), -1)):
            o = blocks[j]
            # An empty block is never the question: 2020 Higher boxes each
            # short question and sets its marker in a box-high gutter block,
            # which overlaps every blank answer-line block beneath it, and
            # the first of those was taken as Q3's text while the question
            # itself was filed under Q2.
            right = o[0] > b[0] or (slack and o[0] > b[0] - 15
                                    and o[4].lstrip(' \t').startswith('\n'))
            if j in used or not right or not o[4].split() \
                    or _MARKER_ONLY.match(' '.join(o[4].split())):
                continue
            # Same line, give or take a leading-height's slack.
            if abs(o[1] - b[1]) <= 14 or (b[1] <= o[3] and o[1] <= b[3]):
                hits.append(j)
        if not hits:
            return False
        # Of the blocks that qualify, the one whose top is level with the
        # marker's: 2017 Ordinary sets "5." at y=321 beside its stem block
        # (y=316) and above the (i) block (y=337), which the marker's own box
        # also overlaps; taking the first that qualified welded "5." to (i)
        # and filed the stem under Question 4(ii).
        j = min(hits, key=lambda k: (abs(blocks[k][1] - b[1]), hits.index(k)))
        partner[i] = j
        used.add(j)
        return True

    for i, b in enumerate(blocks):
        text = ' '.join(b[4].split())
        if not _MARKER_ONLY.match(text):
            continue
        if _pair(i, b, False):
            continue
        # Failing that, a block whose first line is EMPTY takes its left edge
        # from that blank line, not from its prose: 2012 Ordinary's Question
        # 10 opens with a space set at x=65, four points left of its own
        # "10." at x=69, and 2014 and 2015 Higher's Question 4 with blank
        # lines at x=34 beside a "4." at x=45; each marker was left standing
        # alone and its question filed under the one before. Tried only where
        # nothing qualifies strictly, because 2014 Ordinary's "1." has its
        # stimulus beside it AND such a block overlapping it below.
        if _pair(i, b, True):
            continue
        # The older papers (2010-2012) set the number on a line of its own at
        # the top of the question's box and start the question on the line
        # BELOW it: 2012 Ordinary's "11." ends at y=338 and "Name the gear
        # arrangement shown at A." begins at y=343. The next block with any
        # text in it, to the marker's right and starting within a line's gap
        # of its foot, is the question it heads.
        for j in range(i + 1, min(i + 4, len(blocks))):
            o = blocks[j]
            if not o[4].split():
                continue
            if j not in used and o[0] > b[0] \
                    and not _MARKER_ONLY.match(' '.join(o[4].split())) \
                    and 0 <= o[1] - b[3] <= 8:
                partner[i] = j
                used.add(j)
            break
    for i, b in enumerate(blocks):
        if i in used:
            j = next((k for k, v in partner.items() if v == i), None)
            if j is None:
                out.append(b)
                continue
            m = blocks[j]
            out.append((min(m[0], b[0]), min(m[1], b[1]), b[2], b[3],
                        f"{' '.join(m[4].split())} {' '.join(b[4].split())}"))
            continue
        if i in partner:
            continue                 # emitted at its partner's position
        out.append(b)
    return out


def _unweld(block, anchors):
    """A block split straight after each anchor text it contains (WELDED_HEADS)."""
    for anchor in anchors:
        at = block.find(anchor + ' ')
        if at >= 0:
            cut = at + len(anchor)
            return [block[:cut]] + _unweld(block[cut:].strip(), anchors)
    return [block]


# Pages whose text layer is set in overlapping vertical strips: every printed
# line is stored as several pieces, and the glyph at each strip edge is set
# twice at the same place ("Namme the liquidd part of thee blood."), so no
# block holds a whole line. 2011 OL Biology pages 11-13 (Questions 13-15; the
# pages render cleanly and the scheme reads normally). Keyed (subject, year,
# level) -> {file name: pages}; strip_set_lines() reads those pages instead.
STRIP_SET_PAGES = {
    ('biology', 2011, 'ol'): {'2011-ol-paper.pdf': (11, 12, 13)},
    # 2013 OL Engineering page 5 sets Q6(b) and Q6(c)'s lead-in, "(c) A
    # turning process used on a centre lathe is shown below.", in ONE text
    # block that starts above Q6(b)'s four photograph captions, so the
    # captions "(i) (ii) (iii) (iv)" were read after (c) and filed as (c)'s
    # romans (census Q6(c)(iv), a part the paper does not print). Read line by
    # line, top to bottom, the captions fall under (b) where they are printed.
    ('engineering', 2013, 'ol'): {'2013-ol-paper.pdf': (5,)},
    # 2011 OL Engineering page 5 the same way: Q6(a)'s four photograph
    # captions "(i) (ii) (iii) (iv)" sit in the text layer after (b), and were
    # read as (b)'s romans (census Q6(b)(iv), a part the paper does not print,
    # and roman-gap Q6(b)). Read line by line they fall under (a).
    ('engineering', 2011, 'ol'): {'2011-ol-paper.pdf': (5,)},
    # 2010 OL Engineering page 3: Question 3's head and (a) share one block
    # with Question 2's (d), and (a)'s two romans "(i) soften copper ...;" and
    # "(ii) reduce the hardness ..." sit inside it indented, where the reader
    # does not split them (census Q3(a), one leaf for two asks). Read line by
    # line they are (a)(i) and (a)(ii).
    ('engineering', 2010, 'ol'): {'2010-ol-paper.pdf': (3,)},
    ('physics', 2011, 'ol'): {'2011-ol-paper.pdf': (1, 4, 5, 10)},
    # 2011 HL Physics and Chemistry pages 6 and 7 (Questions 7, 8 and 9; rendered and looked at, 14 Dec 2026): the
    # pages print cleanly but the text arrives in vertical strips ("What t is an atomic c orbital? Expla Descr"), so
    # the census read thirteen junk leaves for Question 7 and no Question 8 or 9.
    ('physics-and-chemistry', 2011, 'hl'): {'2011-hl-paper.pdf': (6, 7)},
}


def strip_set_lines(page, indices=False, clip=None):
    """A strip-set page's printed lines as (baseline, text), top to bottom.

    Every glyph is pooled from every strip, grouped into lines by baseline and
    read left to right. A glyph set again at the same place, the same
    character within 1pt, is a strip edge and kept once: on 2011 OL pp11-13
    those repeats sit 0.00-0.06pt apart, a printed double letter ("ll", "ee")
    3.3pt or more. A gap wider than 1.5pt between glyphs is a word space."""
    blocks = page.get_text('rawdict')['blocks']
    spans = [s for b in blocks for ln in b.get('lines', []) for s in ln['spans']]
    main_size = max((s['size'] for s in spans if len(s['chars']) > 8), default=12)
    baselines = {round(round(s['origin'][1], 1)) for s in spans if .9 * main_size <= s['size'] <= 1.1 * main_size}
    superscript = str.maketrans('0123456789-−+', '⁰¹²³⁴⁵⁶⁷⁸⁹⁻⁻⁺')
    rows = collections.defaultdict(list)
    for b in blocks:
        for ln in b.get('lines', []):
            for sp in ln['spans']:
                y = round(round(sp['origin'][1], 1))
                raised = indices and sp['size'] < .9 * main_size and sp['flags'] & 1
                nearby = [b for b in baselines if 0 < b - y < .8 * main_size] if raised else []
                target = min(nearby) if nearby else y
                for ch in sp['chars']:
                    if clip is not None:
                        x0, y0, x1, y1 = ch['bbox']
                        if not (clip[0] <= (x0 + x1) / 2 <= clip[2] and clip[1] <= (y0 + y1) / 2 <= clip[3]):
                            continue
                    c = ch['c'].translate(superscript) if nearby else ch['c']
                    rows[target].append((ch['bbox'][0], ch['bbox'][2], c))
    out = []
    for y in sorted(rows):
        kept = []
        for x0, x1, c in sorted(rows[y]):
            if kept and c == kept[-1][2] and abs(x0 - kept[-1][0]) < 1.0:
                continue
            kept.append((x0, x1, c))
        text, last = '', None
        for x0, x1, c in kept:
            if last is not None and x0 - last > 1.5 and not text.endswith(' ') and c != ' ':
                text += ' '
            text += c
            last = x1
        text = ' '.join(text.split())
        if text:
            out.append((y, text))
    return out


def _deduplicated_lines(page):
    """Read an overlapping-fragment text layer in physical line order.

    The 2011 Higher Project Paper 1 jewellery page repeats glyphs where
    narrow PDF text fragments overlap. Its blocks mix distant lines, hiding
    Q5 and attaching its parts to Q4. Keep each printed glyph once at its
    original baseline; do not rewrite the question or use the card ledger.
    """
    rows = {}
    for block in page.get_text('rawdict')['blocks']:
        for line in block.get('lines', []):
            for span in line['spans']:
                for char in span['chars']:
                    x, y = char['origin']
                    row = rows.setdefault(round(y, 1), [])
                    if not any(c['c'] == char['c'] and abs(c['origin'][0] - x) < .5
                               for c in row):
                        row.append(char)
    return [''.join(c['c'] for c in sorted(row, key=lambda c: c['origin'][0])).strip()
            for _, row in sorted(rows.items())]


def _blocks(path, subject=None, strip_pages=(), any_space=False, wide=False, maths=False, skip_pages=()):
    """Every non-empty text block, in page then top-to-bottom, left-to-right order.
    A strip-set page (STRIP_SET_PAGES) gives one block per rebuilt line."""
    with pymupdf.open(path) as doc:
        pages = [[(0, 0, 0, 0, line) for line in _deduplicated_lines(doc[n])]
                 if maths and os.path.basename(path) == '2011-hl-130-paper.pdf' and n == 7 else
                 [(0, y, 0, y, t, i, 0) for i, (y, t) in enumerate(strip_set_lines(doc[n], indices=subject == 'physics'))]
                 if n + 1 in strip_pages else
                 sorted(doc[n].get_text('blocks'), key=lambda b: (round(b[1], 1), b[0]))
                 for n in range(doc.page_count) if n + 1 not in skip_pages]
    if subject in GUTTER_MARKERS:
        pages = [_join_gutter_markers(p) for p in pages]
    for page in pages:
        for b in page:
            for text in _split_own_line_markers(_repair(b[4], subject) if subject else b[4], any_space,
                                                wide, maths=maths):
                if text and not PAGE_FURNITURE.match(text):
                    yield text


def _i_is_letter(blocks, index, letters=None, head_ends=False):
    """Is a lone "(i)" after "(h)" the ninth letter or the first roman?

    Decided by what follows: a "(j)" ahead of any "(ii)" means the letter run
    continues. Chemistry 2024 HL Q4 runs (a)-(l); Biology prints (h)(i)(ii)
    roman runs. Neither side can be a default without breaking the other.

    In a sitting whose letter run goes past (m) (LETTER_RUNS), a second "(i)"
    ahead of any "(ii)" decides it too: a roman run never restarts at (i), so
    the first was the letter and the second opens its own romans. 2010 HL
    Engineering sets "(i) What contribution did any one of the following make
    to technology? (i) Steve Jobs (ii) John Logie Baird (iii) John P. Holland."
    and the old test, meeting the (ii), filed Q1(i)-(r) under (h).
    """
    # The same test inside the block the "(i)" opens: Physics and Chemistry
    # 2026 Higher Q7(i) reads "(i) Identify from the following list (i) a basic
    # oxide and" / "(ii) a covalent hydride." -- the second "(i)" is the first
    # roman, so the first was the letter, and (j) to (r) follow. Wide-run
    # sittings only (LETTER_RUNS), like the rule below.
    if letters is not None and index < len(blocks) and re.search(r'\S\s*\(i\)\s', blocks[index].strip()[3:]):
        return True
    for text in blocks[index + 1:index + 10]:
        t = text.strip()
        if letters is not None and re.match(r'^\(i\)', t):
            return True
        if head_ends and re.match(r'^\d{1,2}\.\s', t):
            # (Physics and Chemistry 2010-2017: the next question's head ahead of any "(ii)" ends the run at a lone
            # "(i)", and a roman run never stops at (i): it was the letter. 2012 Higher Q11(i), "Name and draw the
            # structural formula of CH3COOC2H5 ...", the last item before "12. Answer any three".)
            return True
        if re.match(r'^\(ii\)', t):
            return False
        if re.match(r'^\(j\)', t):
            return True
    return False


def _opens_a_question(blocks, index, open_letter=None, letters=None):
    """Does a bare number here start a question, or label a graph?

    A question's first part is (a), or (i), or prose. So if the next part
    marker after this number is (d), the number is not a head and we are still
    inside the question that number belongs to. The graph in 2022 HL Paper 1
    Q7 labels its x-axis up to 8, and that "8" was read as Question 8 -- taking
    parts (d) to (g) of Question 7 with it. The neighbour test that catches an
    axis of several labels cannot catch a single one.

    And a roman next to a bare number while a LETTER is open is that letter's
    own numbering continuing, not a new question: three Maths papers had a
    stray figure label accepted as a head because "(i)" followed it, which
    created bare-roman leaves under a question that never printed them.
    """
    prose = False
    for text in blocks[index + 1:index + 7]:
        letter, roman, _ = _leading(text, letters)
        if letter or roman:
            # A roman straight after the bare number while a letter is open is
            # that letter's own numbering (the Maths figure-label case) — but
            # only when it arrives IMMEDIATELY. A head followed by paragraphs
            # of stimulus and THEN (i) is a real passage question: 2025 OL
            # Physics Q13 opens with five prose blocks before its (i).
            if roman and not letter and open_letter is not None and not prose:
                return False
            return letter in (None, 'a') and roman in (None, 'i')
        if len(text) >= 60:
            prose = True
    return True


def _split_roman_run(piece):
    """A piece that opens a roman run, cut before each next roman in it.

    For wide-run sittings (LETTER_RUNS) only. 2010 HL Engineering prints
    "(i) LED (ii) IC (iii) http (iv) DVD." on one line; INLINE_MARKER wants a
    capital after a marker, so "(iii) http" stayed inside "(ii) IC". A roman
    that CONTINUES the run the piece opens is a marker whatever its case.
    """
    m = re.match(r'^\((i{1,3}|iv|vi{0,3}|ix|xi{0,3})\)\s', piece)
    if not m:
        return [piece]
    nxt = _next_marker(m.group(1))
    at = piece.find(f' ({nxt}) ') if nxt else -1
    if at < 0:
        return [piece]
    return [piece[:at].strip()] + _split_roman_run(piece[at:].strip())


def _leading(text, letters=None):
    """Strip leading part markers. '(a) (i) Explain x' -> ('a', 'i', 'Explain x').

    `letters` is the sitting's letter class where LETTER_RUNS widens it."""
    letter = roman = None
    while True:
        m = MARKER.match(text)
        if not m:
            break
        tok = m.group(1)
        if (letters or LETTER).fullmatch(tok):
            letter, roman = tok, None
        elif ROMAN.fullmatch(tok):
            roman = tok
        else:
            break
        text = text[m.end():]
    return letter, roman, text


class Paper:
    """One paper, indexed by question number and part path."""

    def __init__(self, subject, year, level, component=None, *, files=None):
        level = {'higher': 'hl', 'ordinary': 'ol'}.get(level, level)
        self.subject, self.year, self.level = subject, year, level
        self.component = component
        # A sitting may be printed as several booklets — Biology sets Sections A
        # and B in one and Section C in another — and the question numbering
        # runs on across them, so every component is read in order as one paper.
        root = papers_dir(subject)
        # `component` reads ONE booklet. Merging is right where the numbering
        # runs on across booklets, which is what Biology does; Mathematics sets
        # two papers that both start at Question 1, so merging them collides
        # every question number in the year.
        want = rf'{year}-{level}-{component}-paper\.pdf' if component else \
            rf'{year}-{level}(-\d+)?-paper\.pdf'
        self.files = list(files) if files is not None else sorted(
            os.path.join(root, f) for f in os.listdir(root)
            if re.fullmatch(want, f))
        if not self.files:
            raise FileNotFoundError(f'no {year} {level} paper for {subject}')
        self.path = self.files[0]

        self.parts, self.stems = {}, {}
        # Keys whose words arrive only AFTER a part-level OR: the first
        # printing of the address named a thing and asked nothing -- 2025
        # Ordinary Engineering sets "(i)", "(ii)", "(iii) (iv)" under four
        # instruments, then OR, then "(c) (i) State one advantage of using a
        # Printed Circuit Board (PCB)". The text is filed exactly as before;
        # this only records which branch it came from, so that a reader of the
        # SCHEME, which answers both branches at one key, can answer the ask
        # from the branch that asked it. It changes no part's text.
        self.after_or = set()
        q = letter = roman = None
        sub_run = None           # the last sub-letter read inside the open roman (SUB_LETTER_SUBJECTS)
        open_key = None          # the part a continuation block may extend
        or_pending = False       # a standalone OR announces a choice variant
        or_part = False          # ... of a PART, and of everything under it
        dot_heads = 0            # how many 'N.'-style heads were accepted
        qkind = {}               # q -> 'letter'|'roman': which marker opened it
        blocks = list(self._all_blocks())
        letters = LETTER_RUNS.get((subject, year, level))
        # A contents page lists "Question 12", "Question 13" and so on as bare
        # blocks with nothing under them. The second Biology booklet prints one,
        # and reading those as heads walked the parser up to 15 before the real
        # Question 11 arrived — so 11 to 15 were all rejected as going backwards
        # and four questions of that paper were unreachable. A real head is
        # never bare, and never has another bare head as its neighbour.
        bare = [i for i, t in enumerate(blocks)
                if re.fullmatch(r'Question\s+\d{1,2}|\d{1,2}\s+Question', t)]
        contents = {i for i in bare if i - 1 in bare or i + 1 in bare}
        # Same argument, one step further: a lone number standing beside other
        # lone numbers is a graph axis, not a head. The Argand diagram in 2021
        # OL Paper 1 Q2 labels its axes -5 to 7, and the "3" among those labels
        # was read as Question 3 -- which then swallowed Q2(b) and Q2(c) and
        # filed them under a question they have nothing to do with.
        lone = [i for i, t in enumerate(blocks)
                if re.fullmatch(r'[-\u2212]?\d{1,2}\.?', t.strip())]
        axis = {i for i in lone if i - 1 in lone or i + 1 in lone}
        # A stacked fraction's DENOMINATOR welds itself onto the sentence set
        # below it, and a denominator that happens to be the next question
        # number opens that question early. 2021 Ordinary Applied Maths ends
        # Q3(b) with "tan a = 3/4", the 4 sits on its own row, and the block
        # reaches the walker as "4. The cliff is 98 m high and the particle
        # lands...". Read as a head it took Q3(b)'s own (i) and (ii) with it,
        # and the real "4. (a) Masses of 5 kg..." three blocks later was then
        # rejected for going backwards -- so Question 4 lost both its letters
        # and Q3(b) lost both its romans.
        # Neither the number nor its neighbours can tell the two apart. What
        # can is that the SEC prints a question's first part with it: the
        # false head carries no part marker and the real one, printed later
        # under the same number, does. A standalone OR between them means the
        # second printing is a choice VARIANT (Construction Studies sets Q10
        # twice that way), and then both are real.
        def _dot(i):
            m = re.match(r'^(\d{1,2})\.\s+', blocks[i])
            return int(m.group(1)) if m else None

        def _opens_part(i):
            m = re.match(r'^\d{1,2}\.\s+', blocks[i])
            return m is not None and _leading(blocks[i][m.end():], letters)[:2] != (None, None)

        dotted = collections.defaultdict(list)
        for i in range(len(blocks)):
            n = _dot(i)
            if n is not None:
                dotted[n].append(i)
        false_heads = set()
        for n, idx in dotted.items():
            for a, b in zip(idx, idx[1:]):
                if _opens_part(a) or not _opens_part(b):
                    continue
                if any(re.fullmatch(r'OR', blocks[k]) for k in range(a, b)):
                    continue
                false_heads.add(a)

        or_next = False          # a TRAILING OR, taking effect after its block
        # (TRAILING_MARK_SITTINGS) the blocks printed after a sealed part, held until a mark closes them.
        held = None
        trailing_mark = subject in TRAILING_MARK_SUBJECTS and year <= TRAILING_MARK_SUBJECTS[subject]
        for index, text in enumerate(blocks):
            if or_next:
                or_pending = or_part = True
                or_next = False
            if index in contents:
                continue
            if index in false_heads and not (self.subject == 'maths' and index > 0
                                             and re.search(r'\d\s*:\s*$', blocks[index - 1])):
                # The fraction denominator above. Strip it and read what
                # follows as the prose it is -- it is the tail of the part
                # that is open, not a new question.
                text = re.sub(r'^\d{1,2}\.\s+', '', text)
            # A standalone OR announces that the next head, though it repeats
            # the current question number, is a printed ALTERNATIVE the
            # student may choose instead — Construction Studies HL sets Q10
            # twice this way every year. The variant files under -q so its
            # parts never collide with the first printing's.
            if re.fullmatch(r'OR', text):
                # The alternative runs from here to the end of the question:
                # 2024 HL Engineering Q8 sets a second (c) with its own (i) and
                # (ii), and each of them lands on the key its twin already
                # holds. The flag has to outlast the (c) that opens the branch
                # or only the (c) itself is separated and its children still
                # weld onto their twins.
                or_pending = or_part = True
                continue
            # The same OR set as the last line of the block above it (see
            # TRAILING_OR). It announces the same choice wherever it is
            # printed, and it is read as one only where a sentence has just
            # closed or a bare marker stands in front of it, so a sentence
            # that merely contains the word is left as it is. The block's own
            # text is filed first, exactly as before -- the flag takes effect
            # from the NEXT block, as a standalone OR printed there would --
            # and everything after it is the alternative: or_part outlasts the
            # (c) or (d) that re-opens the part, so its romans are separated
            # from their twins too.
            if self.subject in TRAILING_OR:
                head = _before_trailing_or(text)
                if head is not None:
                    text, or_next = head, True
            if text.startswith('OR ') and QHEAD.match(text[3:]):
                or_pending, text = True, text[3:]
            # 2025 HL Economics letterspaces a head as 'Question 1 2' — two
            # digits, one question. QHEAD would happily read it as Question 1
            # and the forward guard would then discard it, so the joined
            # reading must come FIRST, taken only when the join is the next
            # question due and the split reading is not.
            sp = re.match(r'^Question\s+(\d)\s+(\d)\b', text)
            if sp and q is not None:
                joined_q = int(sp.group(1) + sp.group(2))
                if q < joined_q <= q + 3 and not q < int(sp.group(1)) <= q + 3:
                    text = f'Question {joined_q}' + text[sp.end():]
            # 2010 Project Maths prints Q9A/Q9B after Q8. Recognise the
            # numeric boundary here so their parts cannot overwrite Q8.
            # census_merged separately rereads the untouched source blocks
            # to retain both complete alternatives under their printed IDs.
            if self.subject == 'maths' and self.year == 2010 \
                    and self.level in {'hl', 'ol'} and self.component == '230':
                text = re.sub(r'^Question\s+9[AB]\b', 'Question 9', text)
            m = QHEAD.match(text)
            # Older Maths papers put the first "1." in its own block.
            # Require the opening (a) immediately after it: a cover-page
            # instruction or a number in a diagram must not start the paper.
            if self.subject == 'maths' and q is None and text == '1.' \
                    and index + 1 < len(blocks) \
                    and _leading(blocks[index + 1])[0] == 'a':
                m = QHEAD.match(text + ' X')
            # A ratio can wrap after its colon. In 2011 OL Paper 1 Q1(a),
            # "4 : 3. Aoife gets €56." becomes two blocks, and accepting the
            # "3." as a head skips all of Q2 and misfiles Q1's remaining parts.
            # The preceding numeric ratio operand distinguishes this from a
            # rubric ending in a colon before a genuine question head.
            ratio_tail = (self.subject == 'maths' and m and m.group(2)
                          and index > 0
                          and re.search(r'\d\s*:\s*$', blocks[index - 1]))
            if ratio_tail:
                rest = text[m.end():].strip()
                if _leading(rest)[:2] != (None, None):
                    # The next part may share this block with the ratio's
                    # final operand (2017 HL Paper 2 Q3). Keep both pieces.
                    tail = (self.parts.get(open_key) if open_key
                            else self.stems.get((q, letter)))
                    if tail:
                        tail[-1] = f'{tail[-1].rstrip()} {m.group(2)}.'
                        text = rest
                m = None
            if not m and q is not None and not ratio_tail:
                # Not every head is printed as "N." followed by a word. 2025 OL
                # Physics sets "12." in a block of its own with part (a) in the
                # next block, its Question 13 drops the full stop, and 2022 OL
                # Biology prints a bare "12". A lone number is normally the ruled
                # answer lines in an Agricultural Science booklet, so these forms
                # are only read as a head when the number is the very next
                # question due — no gap, no tolerance.
                loose = re.match(r'(\d{1,2})\.?(\s+|$)', text)
                # Only papers that head questions 'N.' earn loose bare-number
                # heads at all: Agricultural Science writes the literal
                # 'Question N' everywhere, and a stray '19' in a diagram was
                # its only bare number — accepted, it invented a Question 19.
                # A page number can sit directly beside the question head that
                # shares its value — 2025 OL Physics prints the footer '13'
                # above the bare '13' that heads Question 13, and the axis
                # adjacency rule ate the head, losing the whole question. Two
                # adjacent lone tokens of EQUAL value are page-number + head;
                # an axis run's neighbours always differ.
                twin_page = (index in axis
                             and loose is not None
                             and ((index - 1 in axis and blocks[index - 1].strip().rstrip('.')
                                   == loose.group(1))
                                  or (index + 1 in axis and blocks[index + 1].strip().rstrip('.')
                                      == loose.group(1))))
                if loose and dot_heads and (index not in axis or twin_page) \
                        and int(loose.group(1)) == q + 1 \
                        and _opens_a_question(blocks, index, letter, letters):
                    text = f'{loose.group(1)}. {text[loose.end():]}'.strip()
                    m = QHEAD.match(text) or QHEAD.match(text + ' X')
            if not m:
                unrubriced = RUBRIC_HEAD.sub('', text, count=1)
                if unrubriced != text:
                    text = unrubriced
                    m = QHEAD.match(text)
            if m:
                found = int(m.group(1) or m.group(2))
                # Questions run forward, and a head that jumps too far ahead
                # is something else that looks like one. Three failures, all in
                # Biology: a numbered list inside 2025 OL Question 15 starts at
                # "2." and threw every part after it back under Question 2; the
                # 2021 HL experiment write-up numbers its own sub-questions 2 to
                # 4; and the second booklet of that paper opens with a contents
                # page reading "Question 14" to "Question 17", which claimed
                # those numbers before the real heads reached them and cost six
                # questions. Backwards is always wrong; the gap allows for a
                # question this parser missed and for a paper that resumes at 11
                # after a Section A ending at 8.
                variant = or_pending and q is not None and found == abs(q)
                # An instructions page numbers its own rules '1.' to '6.' in
                # exactly the dot-head form, and with q still unset those were
                # accepted — walking the counter to 6 before the paper's first
                # real head, which the backwards guard then rejected wholesale
                # (Engineering 2021 HL lost Questions 1–6 this way). A WORDED
                # 'Question 1' arriving while not a single part has been filed
                # proves everything accepted so far was page furniture, not a
                # question: restart the numbering from the real head.
                if m.group(1) and found == 1 and q is not None and not self.parts:
                    q, dot_heads = None, 0
                    self.stems = {}
                rest = text[m.end():].strip()
                if q is not None and not (q < found <= q + 3) and not variant:
                    # A question's OWN number reprinted above one of its parts.
                    # Two printings do this and neither is a new question: the
                    # SEC re-heads a part carried onto a new page ("5. (b)"),
                    # and a stacked fraction's denominator welds itself onto
                    # the marker below it — 2021 HL Applied Maths sets
                    # "8mu/5 <= T <= 16mu/5." with the 5 on its own row, and
                    # the block reaches the walker as "5. (b) A smooth sphere
                    # P has mass 2m...". Read as a head it is rejected here for
                    # going backwards, and then the text no longer opens with a
                    # marker, so the whole of Q5(b) was filed as a continuation
                    # of Q5(a)(ii) and vanished from the census. Both readings
                    # agree on what follows: it is this question's part.
                    tail = text[m.end():].strip()
                    if found == abs(q) and _leading(tail, letters)[:2] != (None, None):
                        text = tail
                    # Mathematics only: the number is the wrapped END of the
                    # previous line, not a head. 2017 HL Paper 2 Q3 prints
                    # "|AG| : |GP| = 2 : 1." with the "1." wrapped onto the
                    # line that opens "(a) Find the co-ordinates of P.", so the
                    # block reads "1. (a) Find ...". The backwards guard
                    # rightly refused Question 1, but the whole block then fell
                    # into the stem and Q3(a) was never keyed. Give the number
                    # back to the line it ends and read the part. Gated to
                    # maths, so no other subject's census can move.
                    if self.subject == 'maths' and m.group(2) and rest \
                            and _leading(rest)[:2] != (None, None):
                        tail = (self.parts.get(open_key) if open_key
                                else self.stems.get((q, letter)))
                        if tail and re.search(r'[:=]$', tail[-1].rstrip()):
                            tail[-1] = f'{tail[-1].rstrip()} {m.group(2)}.'
                            text = rest
                else:
                    if m.group(2):
                        dot_heads += 1
                    q = -found if variant else found
                    or_pending = or_part = False
                    letter, roman, open_key = None, None, None
                    self.stems.setdefault((q, None), [])
                    rest = text[m.end():].strip()
                    if rest and _leading(rest, letters)[:2] != (None, None):
                        # "7. (a) Define an acid ..." — the head is welded to its
                        # own first part, and filing that as stimulus prose loses
                        # the part: 2021 HL Chemistry read Question 7(a) as stem
                        # and then hung (i) and (ii) off no letter at all.
                        text = rest
                    else:
                        if rest and not RUBRIC.match(rest):
                            self.stems[(q, None)].append(rest)
                        continue
            if q is None:
                continue
            if RUBRIC.match(text):
                continue

            if CROSSREF.match(text):
                # "(b) (iii) above." is the tail of the CURRENT ask referring
                # back, not a marker — reading it as one re-filed the rest of
                # the sentence into an earlier leaf.
                if open_key:
                    self.parts[open_key].append(text)
                else:
                    self.stems.setdefault((q, letter), []).append(text)
                continue
            if any(text.startswith(t) for t in PROSE_MARKER_BLOCKS.get((self.subject, self.year, self.level), ())):
                # (2010 OL Chemistry Q3's lead-in; see PROSE_MARKER_BLOCKS.)
                if open_key:
                    self.parts[open_key].append(text)
                else:
                    self.stems.setdefault((q, letter), []).append(text)
                continue

            found_letter, found_roman, rest = _leading(text, letters)
            if self.subject == 'physics' and (self.year, self.level) == (2023, 'hl') \
                    and all('/deferredexams/' in str(p) for p in self.files) \
                    and q == 12 and letter == 'a' and roman in ('vi', 'vii') \
                    and any(text.startswith(prefix) for prefix in (
                        '(a) What type of hadron is this sigma particle?',
                        '(b) What charge does this sigma particle have?',
                        '(a) What type of hadron is this kaon?',
                        '(b) What charge does this kaon have?')):
                # Paper p11 nests (a)/(b) below roman vi/vii inside Q12(a).
                # Preserve both asks in that roman leaf, without mistaking
                # their (b) for the electronics option on the next page.
                self.parts[open_key].append(text)
                continue
            if self.subject in SUB_LETTER_SUBJECTS and found_letter and not found_roman \
                    and roman is not None and (q, letter, roman) in self.parts \
                    and found_letter == (chr(ord(sub_run) + 1) if sub_run else 'a') \
                    and (re.match(r'[a-z]', rest or (blocks[index + 1] if index + 1 < len(blocks) else ''))
                         or re.search(r'\b[A-Za-z]{2,}$', ' '.join(self.parts[(q, letter, roman)]).strip())):
                # (See SUB_LETTER_SUBJECTS: "(a) by all gases," inside 2024 HL Q4(a)(i); and where the
                # sub-letter's word is a capitalised unit, the roman's own sentence, unfinished on a word,
                # says it: "(iv) Calculate how many" over "(a) Faradays of electricity are transferred,",
                # Q10(c). A roman ending in a figure's labels or a page number is not unfinished: the
                # garbled 2011 Higher paper, its Question 8 head unread, ends Q7(h)(ii) "page 6 of 12 2".)
                sub_run = found_letter
                open_key = (q, letter, roman)
                self.parts[open_key].append(text)
                continue
            if found_roman == 'i' and not found_letter and letter == 'h' \
                    and _i_is_letter(blocks, index, letters,
                                     head_ends=self.subject == 'physics-and-chemistry' and self.year <= 2017):
                # Not gated on (h) being roman-free: Physics 2025 HL Q6 sets
                # romans UNDER (h) and then continues the letter run at (i) —
                # the (j) ahead already decides, and demanding a roman-free (h)
                # silently dropped four printed asks.
                # After (h), a lone (i) is the ninth LETTER when the run goes
                # on to (j) — Chemistry's Q4 runs (a) to (l) — and the first
                # roman when it does not. The blocks ahead decide.
                found_letter, found_roman = 'i', None
            if self.subject in BACKWARD_LETTER_IS_TEXT and found_letter and letter is not None \
                    and found_letter < letter and not or_part:
                # See BACKWARD_LETTER_IS_TEXT: a bracketed allele, not a part.
                if open_key:
                    self.parts[open_key].append(text)
                else:
                    self.stems.setdefault((q, letter), []).append(text)
                continue
            if found_letter and letter is not None and found_letter > letter \
                    and ord(found_letter) - ord(letter) > 1 \
                    and found_letter not in ('j', 'k', 'l', 'm'):
                # Letters arrive in order. A jump — (g) landing while (b) is
                # open — is a unit in a table ("Average Daily Gain (ADG) (g)"),
                # and keying it filed two years' worth of Agricultural Science
                # asks under a letter the paper never printed.
                if open_key:
                    self.parts[open_key].append(f'({found_letter}) {rest}')
                else:
                    self.stems.setdefault((q, letter), []).append(
                        f'({found_letter}) {rest}')
                continue
            if found_letter and letter is not None and found_letter < letter \
                    and rest and not re.search(r'[A-Za-z]', rest):
                # Letters never run backwards inside a question. A lower letter
                # followed only by figures is a cross-reference a table wrapped
                # onto a new line: 2021 OL Agricultural Science Q17(b) heads a
                # column "Calculated at part" / "(a) 80 65 35", and keying that
                # "(a)" filed (b)(ii) and (b)(iii) under (a) -- two printed
                # parts read as orphans.
                if open_key:
                    self.parts[open_key].append(f'({found_letter}) {rest}')
                else:
                    self.stems.setdefault((q, letter), []).append(
                        f'({found_letter}) {rest}')
                continue
            if found_letter in ('j', 'k', 'l', 'm') and letter != (
                    'i' if found_letter == 'j'
                    else chr(ord(found_letter) - 1)):
                # The high letters only ever CONTINUE a run: (k) out of
                # nowhere is Construction Studies' thermal-conductivity
                # symbol, not part (k) — extending the alphabet without this
                # guard invented a phantom Q5(k) in all ten HL papers. (m) is
                # in the tuple for the same reason and a commoner one: it is
                # the symbol for the METRE, and admitting it without the guard
                # gave Physics four new orphans in one run.
                if open_key:
                    self.parts[open_key].append(f'({found_letter}) {rest}')
                else:
                    self.stems.setdefault((q, letter), []).append(
                        f'({found_letter}) {rest}')
                continue
            if found_letter or found_roman:
                sub_run = None
                if qkind.get(q) is None:
                    qkind[q] = 'letter' if found_letter else 'roman'
                if qkind.get(q) == 'roman' and found_letter and not found_roman:
                    # A roman-major question (Physics: parts are (i)..(x))
                    # enumerates WITHIN a part as (a), (b) — those are lines
                    # of the current ask, not new top-level parts, and keying
                    # them invented letter leaves the paper never printed.
                    if open_key:
                        self.parts[open_key].append(f'({found_letter}) {rest}')
                    else:
                        self.stems.setdefault((q, None), []).append(
                            f'({found_letter}) {rest}')
                    continue
                if found_letter:
                    letter, roman = found_letter, found_roman
                else:
                    roman = found_roman
                key = (q, letter, roman)
                self.parts.setdefault(key, [])
                if rest:
                    # A PART-level OR. The standalone OR above announces a
                    # choice variant, and where the variant repeats the whole
                    # question the head handler takes it (q becomes -q, and
                    # or_pending is cleared there). Where it repeats only a
                    # PART, no head arrives: 2021 OL Engineering prints "(d)
                    # Explain any two of the following terms: (i) Malleability
                    # ...", then OR, then "(d) (i) State two advantages of
                    # robotics in manufacturing." The second printing re-opens
                    # keys the first already filled and the two branches ran
                    # together into one sentence -- "Malleability, State two
                    # advantages of robotics in manufacturing." -- which reads
                    # as one ask with two halves rather than a choice between
                    # two. The word the paper printed goes back between them.
                    # Never twice over: two OR lines in a row (2025 OL English
                    # stacks them between prescribed-poetry options) would
                    # otherwise leave "OR OR" in the middle of the ask.
                    # Driven by or_part, not or_pending: the flag has to
                    # OUTLAST the (c) that opens the branch or only that (c)
                    # is separated and its children still weld onto their
                    # twins — 2024 HL Q8 sets a second (c) with its own (i)
                    # and (ii). 2024 OL Q6(c)(ii) is the pair this fixes:
                    # "Explain the term CAD." and, past the OR, "…integrated
                    # into computer numerical control."
                    if or_part and not self.parts[key]:
                        self.after_or.add(key)
                    if or_part and self.parts[key] \
                            and self.parts[key][-1].strip() != 'OR':
                        self.parts[key].append('OR')
                    self.parts[key].append(rest)
                # A part that opens a group ('(a)' with prose but no roman yet)
                # doubles as the stem for the romans beneath it.
                open_key = key
                continue

            if FURNITURE.match(text):
                open_key = None
                continue

            joined = ' '.join(self.parts[open_key]) if open_key else ''
            # Sealed by a full stop only when there are words to seal: a bare
            # given like "g′(5) = 6." is a premise, not a closed ask, and
            # sealing on it filed the real instruction into the stem.
            sealed = TERMINAL.search(joined) and re.search(r'[A-Za-z]{3,}', joined)
            if open_key and not sealed:
                self.parts[open_key].append(text)      # continuation
                continue

            if trailing_mark:
                # See TRAILING_MARK_SUBJECTS: the blocks after a sealed part are held (and filed as stems, as
                # before); a block holding the group's mark "(21)" before any new marker gives them all to the part.
                if open_key:
                    held = (open_key, q, letter, [])
                if held is not None and held[1:3] == (q, letter):
                    held[3].append(text)
                    # (A mark stands apart: "Section 53(5)" in the closing copyright notice is not one.) The part may
                    # print a second group after its first mark ("... (18)" then "Figure 14 shows ... State the net
                    # charge on sphere Y after it was earthed. (15)", 2022 Ordinary Q6(d)): it is held on.
                    if re.search(r'(?:^|(?<=[\s.?!:]))\(\s*\d{1,3}\s*\)', text):
                        self.parts[held[0]].extend(held[3])
                        held = (held[0], q, letter, [])
                else:
                    held = None
            if letter is None:
                self.stems.setdefault((q, None), []).append(text)
            else:
                self.stems.setdefault((q, letter), []).append(text)
            open_key = None

        # An alternative may repeat a marker and put nothing after it — 2021
        # OL Q3 sets "(d) Explain any two of the following terms:" and then,
        # after the OR, a bare "(d)" whose own romans carry the text. The OR
        # placed on the letter then has nothing to join, and a part ending in
        # "OR" reads as an ask cut off mid-choice.
        for _blocks in self.parts.values():
            while _blocks and _blocks[-1].strip() == 'OR':
                _blocks.pop()

        self._adopt_unlettered()

    def _all_blocks(self):
        """Blocks, split where a block sets several parts at once.

        The number that heads a question stays welded to the first piece.
        Splitting "9. (a) (i) What is meant by enzyme denaturation?" at its
        first marker leaves "9." alone, and a lone "9." cannot be told from the
        booklet's numbered answer lines — which is how Biology lost questions 8
        to 15 and, when a lone number was allowed to head a question, how
        Agricultural Science lost the parts underneath every ruled answer box.
        """
        fixes = MISPRINTS.get((self.subject, self.year, self.level), [])
        # (2015 OL Chemistry: a head set after a drawn rule; see DRAWN_RULE_HEADS.)
        split_at = '\\s+(?=OR\\s+\\d{1,2}\\.\\s+[A-Z("\u201c\u2018])' + ''.join(
            '|\\s+(?=' + re.escape(h) + ')'
            for h in DRAWN_RULE_HEADS.get((self.subject, self.year, self.level), []))
        if self.subject == 'maths':
            split_at = '\n|' + split_at
        welded = WELDED_HEADS.get((self.subject, self.year, self.level), [])
        wide = (self.subject, self.year, self.level) in LETTER_RUNS
        trailing = TRAILING_MARKER_WIDE if wide else TRAILING_MARKER
        carry = ''
        inline = MATHS_INLINE_MARKER if self.subject == 'maths' else INLINE_MARKER
        for path in self.files:
            deferred_physics = self.subject == 'physics' and '/deferredexams/' in str(path)
            cuts = INLINE_SENTENCE_MARKERS.get((self.subject, self.year, self.level), [])
            if deferred_physics:
                # 2022 deferred paper pp3/6/8/9/11/13/14: these lower-case
                # inline romans are individually priced in the scheme. Keep
                # this source-specific repair separate from the main sitting.
                cuts = PHYSICS_DEFERRED_INLINE.get((self.year, self.level), [])
            blocks = _blocks(path, subject=self.subject if self.subject in MANGLED_PAPERS else None,
                             strip_pages=STRIP_SET_PAGES.get((self.subject, self.year, self.level), {})
                             .get(os.path.basename(path), ()),
                             any_space=self.subject in ANY_SPACE_MARKER_SUBJECTS,
                             wide=wide, maths=self.subject == 'maths')
            if welded:
                blocks = [piece for block in blocks for piece in _unweld(block, welded)]
            for block in blocks:
              # 2011 OL Paper 2 welds the standalone Q9 head to the end of
              # Q8(c)(ii). Preserve the boundary before processing parts.
              # A terminal full stop before a final dotted integer rules out
              # decimal operands and the wrapped 2 : 1. vector ratio.
              if self.subject == 'maths':
                  block = re.sub(r'(?<=[.!?])\s+(?=\d{1,2}\.$)', '\n', block)
                  # 2010 HL Paper 1 puts Q4's head after the out-of-order
                  # fifth-root formula in Q3(c)(ii). The preceding equation
                  # has no terminal full stop, so the general rule above
                  # cannot see the independently inspected page-3 boundary.
                  if (self.year, self.level, self.component) == (2010, 'hl', '100') \
                          and 'Choose one of the roots w,' in block:
                      block = re.sub(r'\s+(?=4\.\s+\(a\))', '\n', block)
                  # The companion Paper 2 has four heads welded behind
                  # out-of-order formula fragments or an unpunctuated rubric.
                  # These are the visually checked numbered (a) boundaries,
                  # not numeric operands inside the preceding equations.
                  if (self.year, self.level, self.component) == (2010, 'hl', '200'):
                      block = re.sub(r'\s+(?=[2468]\.\s+\(a\))', '\n', block)

              if block in FIGURE_BLOCKS.get((self.subject, self.year, self.level), ()):
                  continue           # (2012 HL Chemistry: a figure's numbered equations; see FIGURE_BLOCKS.)
              if self.subject in RULED_HEADS:
                  block = _RULED_HEAD.sub(' ', block)
              # A choice question prints its alternative welded on after a
              # standalone OR — Construction Studies HL sets Q10 twice this
              # way — and the second head must stand alone to be read at all.
              for text in re.split(split_at, block):
               for text in (INLINE_QHEAD_AFTER_LINE if self.subject in ANSWER_LINE_HEADS else INLINE_QHEAD).split(text):
                text = text.strip()
                if not text:
                    continue
                head = re.match(r'(\d{1,2}\.)\s+(?=\()', text)
                prefix = ''
                if head:
                    prefix, text = head.group(1) + ' ', text[head.end():]
                marker = (INLINE_MARKER_STATES if self.subject in STATE_SYMBOL_SUBJECTS
                          else MATHS_INLINE_MARKER if self.subject == 'maths'
                          else INLINE_MARKER_WIDE if wide else INLINE_MARKER)
                pieces = [p.strip() for p in marker.split(text) if p.strip()]
                if wide:
                    pieces = [q for p in pieces for q in _split_roman_run(p)]
                # (2016 HL Chemistry Q6(e): a sentence's romans; see INLINE_NOT_MARKERS.)
                for joined in INLINE_NOT_MARKERS.get((self.subject, self.year, self.level), []):
                    at = [j for j, p in enumerate(pieces) if j and p.startswith(joined)]
                    for j in reversed(at):
                        pieces[j - 1:j + 1] = [pieces[j - 1] + ' ' + pieces[j]]
                # (2023 HL Physics Q4: romans inside a sentence; see INLINE_SENTENCE_MARKERS.)
                for cut in cuts:
                    split = []
                    for p in pieces:
                        k = p.find(cut, 1)
                        while k > 0:
                            split.append(p[:k].strip())
                            p = p[k:]
                            k = p.find(cut, 1)
                        split.append(p)
                    pieces = [p for p in split if p]
                for i, piece in enumerate(pieces):
                    piece = (prefix + piece) if i == 0 else piece
                    if carry:
                        piece, carry = f'{carry} {piece}', ''
                    for prefix_txt, fix in fixes:
                        if piece.startswith(prefix_txt):
                            piece = fix(piece)
                    t = trailing.search(piece)
                    if t:
                        carry = t.group(1)
                        piece = piece[:t.start(1)].rstrip()
                    if piece and ((self.subject in BARE_MARKER_RUNS and _BARE_RUN.match(piece))
                                  or ((self.subject, self.year, self.level) in BARE_ROMAN_RUNS
                                      and _BARE_ROMAN_RUN.match(piece))):
                        yield from piece.split()
                    elif piece:
                        yield piece
        if carry:
            yield carry

    def _adopt_unlettered(self):
        """A question with no (a) or (i) IS a part, and was being lost.

        Short-answer sections ask the whole question outright — "1. State two
        causes of protein denaturation and give one example in each case." —
        with no marker anywhere in it. Parts were only ever recorded when a
        marker was seen, so every such question fell into the stem and vanished
        from paths(). Home Economics lost seven of its fourteen questions that
        way, all the odd-numbered ones, which are its Section A.
        """
        for (qnum, letter), lines in list(self.stems.items()):
            if letter is not None or not lines:
                continue
            if any(k[0] == qnum for k in self.parts):
                continue                      # the question has lettered parts
            self.parts[(qnum, None, None)] = list(lines)

    @staticmethod
    def _flat(lines):
        return unligature(' '.join(' '.join(lines).split())) or None

    @staticmethod
    def _prose(lines):
        return [l for l in lines if not LABELS_ONLY.match(l)]

    def text(self, qnum, letter=None, roman=None):
        """The printed wording of one part, verbatim. None if the part is absent."""
        got = self.parts.get((qnum, letter, roman))
        return self._flat(got) if got is not None else None

    def stem(self, qnum, letter=None):
        """Stimulus prose printed above the parts, verbatim."""
        return self._flat(self._prose(self.stems.get((qnum, letter)) or []))

    def paths(self):
        return sorted(self.parts, key=lambda k: (k[0], k[1] or '', k[2] or ''))

    def suspect(self, qnum, letter=None, roman=None):
        """True when this part's text needs human eyes before it becomes a card.

        Question text is normally sentences, so text that stops without terminal
        punctuation is the signal that block segmentation cut it short or pulled
        in a neighbour. It is only a signal, not a verdict: of the 41 parts it
        flags across the ten papers, most are legitimately unpunctuated — a
        true/false statement, a word bank, a match-the-item list, a fill-in-the-
        blank, or a question ending in a colon above its sub-headings. The
        authoring layer refuses to card a flagged part until the caller has
        looked at the page and said so.
        """
        t = self.text(qnum, letter, roman)
        return not t or not TERMINAL.search(t)

    @staticmethod
    def ref(key):
        q, letter, roman = key
        return f'Q{q}' + (f'({letter})' if letter else '') + (f'({roman})' if roman else '')


if __name__ == '__main__':
    import sys
    P = Paper(sys.argv[1], int(sys.argv[2]), sys.argv[3])
    for key in P.paths():
        print(f'{P.ref(key):<14} {(P.text(*key) or "")}')

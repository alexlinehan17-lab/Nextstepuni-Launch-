#!/usr/bin/env python3
"""Author every Engineering part the scheme states and prices.

    python3 scripts/markbank/authoring/eng_all.py            # emit JSON
    python3 scripts/markbank/authoring/eng_all.py --report   # counts, refusals

Census-driven, like Computer Science: 806 asks is too many to enumerate by
hand, and every card is the scheme's own text against the paper's own ask.

WHAT THE TARIFF NOTATION MEANS, and the deck convention each maps to. All four
are the paper's own arithmetic; none is inferred.

  "Any two @ 8 + 8"      the candidate picks two from the scheme's list and
  "Any three parts @ 5"  each is worth the same -> an anyN row whose group is
                         the list, claimMax two, perOption eight.

  "3 + 2" with as many   the scheme has priced each point in turn -> one row
  points as terms        per point carrying its own mark.

  "3 + 2" with MORE      the split is ORDERED, not per point: the question
  points than terms      asks for two safety precautions, the scheme lists
                         five, and the first answer given earns 3 and the
                         second 2. Which point it is does not decide its
                         value, so per-row values do not exist -- orderedSplit,
                         rows carrying none, exactly as Chemistry's "ANY TWO:
                         (3 + 2)" already does.

  "5" with one point     one row at five.
  "5" with several       the points are alternatives and any one earns the
                         five -> an alt row.

REFUSALS, each the rule already in force elsewhere:

  * the ask is an option the candidate chooses BETWEEN, not a question. The
    papers print those with roman markers -- "Select any two of the plastic
    materials listed below: (i) Polyvinyl Chloride (PVC), (ii) Nylon," -- and
    the census counts them as leaves because that is what they look like.
  * the scheme states nothing at this key or above it,
  * it prints no tariff that reads one way,
  * the wording files under no syllabus topic.
"""
import argparse
import collections
import json
import os
import re
import sys

DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, DIR)
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(DIR)))

import reconcile as R                                       # noqa: E402
from paper_census import census_subject                     # noqa: E402
# COMMAND_WORD lives in lib because lib decides the same question there -- a
# part that does not open with one cannot stand on its own and takes the cue
# printed above it. Two copies of one rule drift; this is the one copy.
from lib import (Author, Refused, COMMAND_WORD,          # noqa: E402
                 LABELLED_POINT)

from eng_scheme import EngScheme                            # noqa: E402
from eng_topics import topic_for, concept_for               # noqa: E402
import cardlint                                             # noqa: E402
import eng_lists                                            # noqa: E402
import eng_rownotes                                         # noqa: E402
import eng_residue                                          # noqa: E402
import eng_deferred                                         # noqa: E402
import eng_audit_20261130                                    # noqa: E402

MAX_ROWS = 12

# Parts whose printed text Paper.suspect() flags and a person has since opened
# the page for. lib.card refuses a flagged part unless it is handed checked=,
# and the string it is handed has to be an OBSERVATION about the page, not a
# reassurance -- so each entry below says what was actually seen and where.
#
# Keyed by (year, level) plus the key the card is CITED at, which is not always
# the census leaf: a part that resolves up to the letter is flagged on the
# letter's own text.
#
# Sittings are owned one agent to two, so keep each sitting's block together
# and in order -- five people merge this file.
CHECKED = {
    # ---- 2021 Higher Level, paper page 4 ------------------------------------
    # Q2(b) opens with two lines about the National Transport Authority's bus
    # order and closes "Explain each of the following types of hybrid vehicle
    # technology:", with the three types printed under it one per line. (i) and
    # (ii) close on semicolons because the list runs on; (iii) closes on a full
    # stop and is not flagged at all, which is the same list read by the same
    # reader. The scheme prices all three in turn -- 4, 3, 3.
    (2021, 'hl', 2, 'b', 'i'):
        'page 4, first line of Q2(b)\'s list: "Full hybrid;" under the cue '
        'ending "Explain each of the following types of hybrid vehicle '
        'technology:", with (ii) and (iii) printed beneath it',
    (2021, 'hl', 2, 'b', 'ii'):
        'page 4, second line of that list: "Mild hybrid;" with '
        '"(iii) Plug-in hybrid." printed beneath it',
    # ---- 2021 Higher Level, paper pages 5, 6 and 7 --------------------------
    # Questions 3, 4 and 5 each set a part (c) or (a) as one instruction over
    # a printed list: "Select any two from (i), (ii) or (iii) below and explain
    # the difference between the terms in each:" and then the three pairs, one
    # per line, each closing on a SEMICOLON because the list runs on. The
    # semicolon is what the flag is raised on. Each pair below was read off the
    # page it is named for, and the cue lib joins on is the sentence printed
    # immediately above it.
    (2021, 'hl', 3, 'a', 'i'):
        'page 5 sets Q3(a) as one instruction over three lines; (i) reads '
        '"Brinell hardness test and Vickers hardness test;" and its semicolon '
        'is the list running on to (ii), not a truncation',
    (2021, 'hl', 3, 'a', 'ii'):
        'page 5, the second line of the same list: "Yield strength and '
        'ultimate tensile strength;" with (iii) printed beneath it',
    (2021, 'hl', 4, 'c', 'i'):
        'page 6 sets Q4(c) the same way; (i) reads "Optical pyrometer and '
        'thermocouple pyrometer;" with (ii) and (iii) under it',
    (2021, 'hl', 5, 'c', 'i'):
        'page 7 sets Q5(c) the same way; (i) reads "Solid solution alloy and '
        'partial solubility alloy;" with (ii) and (iii) under it',
    (2021, 'hl', 5, 'c', 'ii'):
        'page 7, the second line of that list: "Crystalline and amorphous '
        'solid structures;" with (iii) printed beneath it',
    # ---- 2025 Ordinary Level, paper page 3 --------------------------------
    # Folded in from eng-e5's eng_reviewed/2025-ol.json. Q2(b) is withheld
    # below at the letter it resolves to, so neither of these is reached
    # today; they are kept because they are still true of the page, and a
    # reader that one day prices (b)'s romans on their own will need them.
    (2025, 'ol', 2, 'b', 'i'):
        'page 3: (b) reads "Select one of the furnaces labelled at Q2(a) '
        'above and answer each of the following:" and sets (i), (ii), (iii) '
        'as one list. (i) and (ii) close on a semicolon because the list runs '
        'on; (iii) closes on a full stop. Nothing is cut off.',
    (2025, 'ol', 2, 'b', 'ii'):
        'page 3: the same list under (b). "Describe how the charge is '
        'heated;" is the second of its three items and is punctuated as one, '
        'with (iii) "Name the metal produced." closing it.',
}

# Parts whose printed picture a person has opened the page for and found
# DECORATIVE: the ask mentions it, and nothing in the scheme's answer is read
# off it. The figure gates refuse such a part as pointing at printed matter
# the card cannot carry; this is the reviewed exception, the same escape card
# lint's NO_DEPENDENCY gives, and the card id sits in cardlint-reviewed.json
# beside it so the author and the lint agree. Keyed like CHECKED, by the key
# the card is CITED at. Folded in from eng-e5's eng_reviewed/ judgements.
NO_FIGURE = {
    (2025, 'hl', 1, 'h', None):
        'page 3 prints a climbing carabiner beside (h), (i) and (j). The ask '
        'is "Outline two reasons why anodised aluminum is suitable for the '
        'manufacture of the climbing carabiner shown", and the scheme answers '
        'it with the properties of the material -- corrosion resistance, '
        'hardness, resistance to wear, strength-to-weight ratio, colour '
        'range. Not one of them is read off the photograph.',
    (2025, 'hl', 5, 'b', 'ii'):
        '"determine from the diagram" means the diagram the candidate has '
        'just drawn: (b)(i) on page 7 reads "Draw the equilibrium diagram '
        'according to the given data and label the liquidus and solidus '
        'lines", and the data is the table printed above it. The paper prints '
        'no equilibrium diagram of its own.',
    (2025, 'ol', 3, 'b', None):
        'page 4 prints a photograph of a concrete saw with its blade arrowed, '
        'and the parts under it are "Describe any two of the following '
        'processes: (i) Annealing, (ii) Tempering, (iii) Quenching." The '
        'scheme answers all three in general terms -- soaking temperatures, '
        'cooling rates, effect on the steel -- and names no feature of the '
        'saw. The photograph sets the scene and answers nothing.',
    (2025, 'ol', 7, 'a', 'i'):
        'page 8 prints the Model Off-Road Sand Car with "axle" and "axle '
        'bracket" arrowed, and the ask names both in its own words: "the type '
        'of fit required, which allows the axle to rotate inside the axle '
        'bracket". The scheme answers "Clearance fit", which follows from the '
        'sentence and not from the photograph.',
}

# Parts the author CAN build and a person can see are wrong. Worse than an
# open ask, because a card would teach the error, and so said by name, with
# what the page shows. Keyed by the key the card would be cited at.
WITHHELD = {
    (2023, 'ol', 3, 'd', None):
        'the paper sets two alternative part (d)s either side of an OR -- "(d) '
        'Explain any two of the following metal properties: (i) Toughness, '
        '(ii) Ductility, (iii) Malleability." and then "(d) (i) Describe two '
        'areas where robotic technology is used in health care. (ii) State '
        'two ways in which exoskeleton suits can help the recovery process." '
        'A card at the letter strings both branches\' romans into one list '
        'under the first branch\'s instruction and prices the result as the '
        'first branch\'s twelve marks.',
    (2025, 'hl', 5, 'b', 'ii'):
        'the ask reads a ratio off the equilibrium diagram the candidate draws '
        'in (b)(i) from the table on page 7, so the card has to carry that '
        'table. It reaches the stem prefixed by Question 5(a)\'s figure '
        'captions -- "Structure A Structure B Structure C % of Zinc in alloy '
        '10 14 20 ..." -- which the stem gate rightly reads as label soup and '
        'drops, and the card would then ask for a ratio from data it does not '
        'show. NO_FIGURE above still stands: no printed diagram is needed.',
    (2025, 'ol', 3, 'b', None):
        'page 4 prints the photograph\'s two captions, "blade" and "concrete '
        'saw", beside option (i), and the paper reader takes them as the rest '
        'of it, so the card lists "(i) Annealing, blade concrete saw". The '
        'reader cannot yet tell a caption from prose: eng-e5\'s caption pass '
        'was not ported, because across the ten papers it rewrites 2021-2024 '
        'asks and stems too, and it takes the standalone OR printed under the '
        '2022 and 2023 Ordinary instrument photographs for a caption.',
    (2025, 'ol', 2, 'b', None):
        'scheme page 7 answers the three furnaces as three blocks -- "Furnace '
        'A \u2013 Blast furnace" with its own (i), (ii), (iii), then Furnace B, '
        'then '
        'Furnace C -- and prices (i) 3, (ii) 6 and (iii) 3 in the marks column '
        'beside them. The reader files every furnace\'s (i) under one key and '
        'lands the "Furnace B" and "Furnace C" headings inside (iii), so a card '
        'at (b) lists nine answers with no way to tell which furnace each '
        'belongs to.',
    (2025, 'ol', 4, 'd', None):
        'the summary grid prices (d) "One part @ 8 marks (8)", which the author '
        'reads as one answer worth eight; scheme page 13 heads it "Two safety '
        'precautions:" and prices it "Award 2 @ 4 Marks" in the marks column. '
        'A card here offers either precaution alone for the whole eight marks.',
    (2025, 'ol', 5, 'c', None):
        'scheme page 16 heads the two precautions "Safety precautions when '
        'using a 3D printer." -- a heading closed with a full stop, where 2024 '
        'Ordinary Q5(c) closes the same heading with a colon ("Safety '
        'precautions when using a strip heater:") -- and the reader takes it '
        'for the first marking point, so a card here shows the heading as the '
        'answer.',
}

# Cards that USED to ship and were withdrawn because they were wrong, with the
# reason (authoring/withdrawn/engineering.json; see the README beside it). A
# withdrawn id is never re-emitted: the author refuses to build it rather than
# leave rebaseline.py and the preservation test to notice a card coming back.
# Nothing read the file before this: eng-2023-ol-q3-d-ii was listed there on
# main and shipped regardless. It is no longer listed -- paper.py now carries
# the paper's own OR between its two branches (TRAILING_OR), which is what the
# withdrawal was about -- and the card ships under the id it always had.
WITHDRAWN_PATH = os.path.join(DIR, 'withdrawn', 'engineering.json')
WITHDRAWN = (json.load(open(WITHDRAWN_PATH, encoding='utf-8'))
             if os.path.exists(WITHDRAWN_PATH) else {})

# An "ask" that is really one of the options the question lists. It has no
# sentence in it: "Nylon,", "Full hybrid;", "Ferdinand Porsche", "Basin".
NOT_AN_ASK = re.compile(r'^[^.?!]{0,40}[,;.]?$')
# A marking point that decodes one of the letters printed on the figure.
# lib's own LABELLED_POINT wants the letter FIRST -- "A = Buttercup" -- and
# this subject names the thing before it: "Structure A: Body-Centred Cubic
# (BCC) Structure.", "Defect B - vacancy". The noun is optional so both
# spellings are read, and the meaning is taken from the scheme's own words.
ENG_LABEL = re.compile(r'^(?:[A-Za-z]{3,12}\s+)?([A-H])\s*'
                       r'[=:\u2010\u2013\u2014-]\s*(.+)$')
# The group total the Ordinary table prints at the end of a multi-line rule.
TAIL_GROUP_TOTAL = re.compile(r'\s*\(\s*\d{1,3}\s*\)\s*$')
# One line of such a rule: "Three parts @ 2 marks".
GROUP_RULE = re.compile(
    r'\b(one|two|three|four|five|six|seven|eight|nine|ten)\s+'
    r'(?:[a-z]+s?\s+)?@\s*(\d{1,2})\s*marks?', re.I)
WORDN = {'one': 1, 'two': 2, 'three': 3, 'four': 4, 'five': 5, 'six': 6,
         'seven': 7, 'eight': 8, 'nine': 9, 'ten': 10}
# Printed on the page but not stated by anyone: the running footer, and a
# heading that INTRODUCES the marking points rather than being one. Both were
# reaching cards as the whole answer -- "Page 17" for eighteen marks, "A -
# Vacuum forming:" for ten, "Any two:" for twelve.
# ... and SIXTY characters, not twenty-eight. A line that ENDS on a colon is a
# lead-in whatever its length: "Safety features integrated into computerised
# machines:" is 53 characters and heads the four answers beneath it, and
# fifteen such headings across the ten sittings were reaching cards as marking
# points. Every point that ends on a colon and is longer than that is a
# heading too; the cap is kept only so the pattern cannot swallow a whole
# paragraph that happens to close on one.
NOT_A_POINT = re.compile(r'^(?:Page\s+\d+|\d+\s+of\s+\d+)\s*$'
                         r'|^[^.?!]{0,60}:\s*$', re.I)
# The examiner talking to the examiner rather than stating an answer.
CREDIT_RULE = re.compile(
    # "Award 3", "Allow 3 marks", "Accept any other valid answer (3)". The
    # aside is always about MARKS, and requiring it to say so is what separates
    # it from an answer that happens to open on the same verb: "Allow all pipes
    # and fittings to cool down before handling." is one of the two safety
    # precautions 2024 Ordinary Q4(d) is priced for, and "Allows the weld to
    # cool slower, this improves weld quality" is 2021 Higher Q6(a)(iv)'s.
    # Four marking points across the subject were being thrown away as
    # examiner-talk; not one real aside was being caught here, because
    # parse_tariff and the right-margin rule take those out upstream.
    r'^(?:(?:award|allow|accept)\b[^.?!]{0,40}?\b(?:\d{1,2}|marks?)\b'
    r'|max\b|total\b|note:|any other|or\b'
    # A bare "Any three" is the examiner saying how many of the points
    # below to credit, not one of them. It shipped as a card's whole
    # twelve-mark answer.
    r'|any\s+(?:one|two|three|four|five|six|seven|eight|nine|ten|\d+)\s*[:.]?$)',
    re.I)


# The paper's own masthead, printed on the back cover and swept into the stem
# of the last part on it: "Leaving Certificate - Higher Level Engineering -
# Materials and Technology Thursday 8 June Morning 9:30 - 12:30". Six cards
# across the corpus carried it as the setup for Question 9(c) -- four of them
# already shipped -- and it sets nothing up. It is not a stem the reader got
# wrong; it is the page's own furniture, which is why it comes off here rather
# than in the reader.
MASTHEAD = re.compile(r'Leaving Certificate\b.{0,90}?\b(?:Morning|Afternoon)\b',
                      re.I | re.S)


def keeps_stem(stem, figure):
    """Whether this card's stimulus prose is worth showing.

    A stem earns its place by saying something the card does not. Once the
    QUESTION FIGURE is bound, the labels printed on that figure no longer do:
    "1400 1000 600 200 C X Temperature °C 723°C 0.83% % Carbon 1 2 3 4 5 6"
    is the axis of the diagram now shown above it, and "defect A defect B" is
    written on the picture itself. What separates them from a real stem is
    that a real one is a SENTENCE -- "Give brief answers to any ten of the
    following:" closes on its colon, and a run of labels closes on nothing.
    """
    text = ' '.join((stem or '').split())
    if not text or cardlint.label_junk(text) or MASTHEAD.search(text):
        return False
    if figure and not re.search(r'[.?!:]$', text):
        return False
    return True


def names_the_part(point, ask):
    """Whether this 'marking point' is the scheme reprinting the ask.

    Two ways it does so, both of them the scheme naming the part rather than
    answering it. Verbatim -- 2021 OL Q6(b) lists cutting fluids, clearance
    angle and chuck key as the three things to describe and heads each answer
    with the same words -- and in PARAPHRASE: the paper asks "Outline the
    impact of a line defect in the crystal structure of a material" and the
    scheme heads the answer "The impact of a line defect in crystal
    structures." Taken as the answer, either shows the student the question
    again.

    The paraphrase test is that the point brings NOTHING of its own: every
    content word it has is already in the ask. "The heat treatment process
    which occurs is annealing." names annealing, which the ask does not, and
    is the answer; "Name tool A and give one use for this tool." names
    nothing the ask has not already named.
    """
    flat = re.sub(r'[^a-z0-9]', '', point.lower())
    bare = re.sub(r'[^a-z0-9]', '', ask.lower())
    if not flat:
        return True
    if flat in bare:
        return True
    # A number the ask does not print is something of the point's own, and it
    # is usually the whole answer: 2023 OL Q7(b)(i) asks for the "Largest
    # diameter of the hole in the copper fitting" and the scheme answers
    # "Largest diameter of the hole in the copper fitting: 16.03 mm". Every
    # word of that is the question; the 16.03 is not.
    if set(re.findall(r'\d+', point)) - set(re.findall(r'\d+', ask)):
        return False
    asked = re.findall(r'[a-z]{4,}', ask.lower())
    mine = re.findall(r'[a-z]{4,}', point.lower())
    if not mine:
        return False
    # Prefix-stemmed, because the SEC pluralises freely between the two
    # documents: "crystal structure" in the ask, "crystal structures" in the
    # scheme's restatement of it.
    stems = {w[:5] for w in asked}
    return all(w[:5] in stems for w in mine)


def looks_like_an_ask(text):
    t = ' '.join((text or '').split())
    if not t:
        return False
    # Case-INSENSITIVE. A sentence capitalises its first word, so counting
    # lower-case runs always read one word short, and a four-word ask whose
    # first word is its command word came out at three: "Explain the term TEU."
    # was filed as one of the options a question lists rather than the question
    # it is, and 2024 Higher Q2(b)(i) resolved up to the whole of Question 2.
    if len(re.findall(r'[A-Za-z]{3,}', t)) < 4:
        return False
    if COMMAND_WORD.match(t):
        return True
    return not NOT_AN_ASK.match(t) or len(t) > 45


def cardable(points):
    """The marking points a card may claim, the examiner's asides removed."""
    out = []
    for p in points:
        t = ' '.join(p.split())
        if len(t) < 3 or CREDIT_RULE.match(t) or NOT_A_POINT.match(t):
            continue
        out.append(t)
    return out


def cardable_indexed(points):
    """(index, text) into the SCHEME's own list, not into a filtered copy.

    lib.card rebuilds its candidates from the scheme and `use` selects into
    that, so a filtered copy would silently shift every index past the first
    thing removed -- the fault that put a lead-in on nineteen Computer Science
    cards.
    """
    out = []
    for i, p in enumerate(points):
        t = ' '.join(p.split())
        if len(t) < 3 or CREDIT_RULE.match(t) or NOT_A_POINT.match(t):
            continue
        out.append((i, t))
    return out


def per_roman(S, q, letter, kids):
    """What ONE roman under this letter is worth, or None if the rule is the
    letter's own total.

    "Any three parts @ 6 marks" against five romans is a choice among them and
    each is worth six. A rule naming ONE part against several romans is not:
    at 2025 Ordinary Q2(b) the one part is the FURNACE the candidate picks,
    and (i), (ii) and (iii) are answered about it for twelve marks BETWEEN
    them -- "Select one of the furnaces labelled at Q2(a) above and answer
    each of the following". Priced as twelve apiece, that question shipped
    three cards claiming thirty-six marks for a part worth twelve.

    Only a rule naming one part is excluded, because a rule naming three
    against four romans really is a choice among them, and Ordinary drops the
    "Any" from it as often as it prints it. (Ported from eng-e5.)
    """
    rule = S.rule(q, letter, None)
    if not rule:
        return None
    n, per = rule
    return None if (n == 1 and kids > 1) else per


def resolve(S, q, letter, roman, kids=0):
    """The nearest PRICED key at or above this leaf, and what it covers.

    Requiring the points and the tariff at the SAME key found 56 cards in 806
    asks, because at Ordinary Level the two are almost never at the same
    depth: the scheme prices the letter and answers its romans.
    """
    # Before climbing to the question: if the question states what EACH of its
    # parts is worth, this part is priced and does not need to climb. Question
    # 1 is answered "any ten of the following" and prices only the question, so
    # every one of its thirteen to eighteen parts resolved to the whole
    # question and one card carried all of them.
    per = S.per_part(q)
    if per and (letter or roman) and not S.tariff(q, letter, roman):
        keep = cardable_indexed(S.points_under(q, letter, roman))
        if keep:
            return (q, letter, roman), keep
    # The same at the LETTER. "Any three parts @ 6 marks" prices each of (b)'s
    # romans at six, so a roman with an answer of its own does not have to
    # climb to (b) and drag its siblings with it. That matters beyond the
    # tariff: a card at (b) carries every roman's text, and one roman saying
    # "shown opposite" refuses the whole part -- 54 of the figure refusals are
    # a parent condemned by one child.
    if roman and letter and not S.tariff(q, letter, roman):
        parent = per_roman(S, q, letter, kids)
        if parent:
            keep = cardable_indexed(S.points_under(q, letter, roman))
            if keep:
                return (q, letter, roman), keep
    for key in ((q, letter, roman), (q, letter, None), (q, None, None)):
        priced = S.tariff(*key)
        if priced:
            keep = cardable_indexed(S.points_under(*key))
            if keep:
                return key, keep
            # PRICED but unanswered is a failure to read THIS key, and
            # climbing past it answers the part with its neighbours' work:
            # 2021 OL Q2(d) asks which metals make solder, bronze and brass,
            # and the question above it answers about three furnaces. The
            # part goes unresolved instead.
            return None, []
    return None, []


def holds(points, n):
    """Whether this prose states N things, however few points it is split into.

    The scheme often writes a multi-part answer as ONE run: "Name the type of
    flame produced for each of the following" is priced three parts at three
    marks and answered "Excess acetylene: Carburising flame Excess oxygen:
    Oxidising flame Equal amounts: Neutral flame" -- all three, on one line.
    Counting the pieces it is punctuated into says whether they are all there,
    and "Material: Rubber" against three materials says they are not.
    """
    # ' / ' counts as well, because it is the schemes' own separator for
    # alternatives -- scheme.py says so and every subject's reader honours it.
    # 2024 Ordinary Q6(a) asks for three lathe processes, is priced "Any three
    # parts @ 5 marks (15)", and is answered "Parallel turning / Facing /
    # Knurling / Drilling / Undercutting / Parting off / Taper turning." on one
    # line: seven, written as a run. SPACED, so that "and/or" and "kN/mm²" are
    # not mistaken for a list.
    # The FULL STOP counts too. The scheme writes 2025 Higher Q4(a)(i)'s two
    # reasons as two sentences -- "...increase the hardness of the outer
    # surface while the core remains relatively soft." and "This results in
    # the plough point having an increased resistance to both fatigue failure
    # and abrasive wear." -- with no other punctuation between them, so the
    # prose held both reasons and was read as holding one. It does not weaken
    # the case the refusal was written for: 2022 Higher Q3(b)(iii) is priced
    # "2 + 2" for two metals and the scheme gives the single sentence
    # "Young's Modulus of elasticity for metal B = 60 kN/mm²", which is still
    # one piece however it is split. (Ported from eng-e5.)
    run = ' '.join(points)
    parts = [c for c in re.split(r'[;,:.]|\s/\s', run)
             if re.search(r'[A-Za-z]{3,}', c)]
    if len(parts) >= n:
        return True
    # A LABELLED answer punctuates itself with the letters printed on the
    # picture rather than with commas: "A = Liquidus line B = Solidus line C =
    # Eutectoid line" is the three things "2 + 2 + 2" pays for, written as one
    # run, and split on punctuation it counted as one.
    return len(re.findall(r'(?<![A-Za-z])[A-H]\s*[=:\u2010\u2013\u2014-]\s*\S',
                          run)) >= n


# A part that says its sub-parts are ALL to be answered, as against a choice
# among them. 2025 Ordinary Q2(b) reads "Select one of the furnaces labelled
# at Q2(a) above and answer each of the following:" and is priced "One part @
# 12 marks" -- the one part is the furnace, and (i), (ii) and (iii) are all
# answered about it for twelve marks between them. Read as a choice, the card
# offered "Furnace A - Blast furnace" as one of eleven alternatives each worth
# the whole twelve. (Ported from eng-e5.)
ALL_REQUIRED = re.compile(r'\beach of the following\b|\banswer all\b', re.I)


def rows_for(notation, total, rule, points, required=False):
    """(row kind, marks per row, tariff model) for a part, or None to refuse."""
    points = points[:MAX_ROWS]
    if rule:
        n, per = rule
        if required:
            # The scheme has written out every branch of the choice and the
            # table prices the branch, not the point. The card shows what the
            # scheme states and the total the table prints, and divides
            # nothing between them.
            return ('point', None, {'kind': 'questionTotal'}, None)
        if n <= len(points):
            return ('anyN', None, {'kind': 'fixed'}, (n, per))
        # Fewer points than parts, but the prose may hold them all.
        if holds(points, n):
            return ('point', None, {'kind': 'questionTotal'}, None)
        return None
    # The Ordinary table states a rule over SEVERAL LINES, and only the last
    # carries the GROUP TOTAL in brackets: "Three parts @ 3 marks" then "Three
    # parts @ 2 marks (15)". Read as one more term the 15 joined the split and
    # the marks summed to 20 against a stated 15, which lib rightly refused.
    # It is the total, not a term, and it comes off before the terms are taken.
    plain = TAIL_GROUP_TOTAL.sub('', notation or '').strip()
    # Both lines price the SAME parts, once each. "Three parts @ 3 marks;
    # Three parts @ 2 marks (15)" is 2021 OL Q2(c): three labelled wheelchair
    # parts, three marks for naming a material and two for the reason, and the
    # scheme answers them as three points of "Material: ... Reason: ...". So
    # each point is worth the two rates added, and three of them make the 15
    # the table prints. Only where the counts AGREE, and only where the
    # arithmetic closes on the stated total -- "One part @ 6 marks; Two parts
    # @ 3 marks (12)" prices different parts at different rates and is left
    # alone.
    pairs = [(WORDN.get(c.lower()), int(v))
             for c, v in GROUP_RULE.findall(plain)]
    if len(pairs) > 1 and all(pairs[0][0] == c and c for c, _ in pairs):
        n, per = pairs[0][0], sum(v for _, v in pairs)
        if total is not None and n * per == total and len(points) == n:
            return ('point', [per] * n, {'kind': 'fixed'}, None)
    terms = [int(x) for x in re.findall(r'\d{1,2}', plain)]
    if len(terms) > 1:
        if len(terms) == len(points):
            return ('point', terms, {'kind': 'fixed'}, None)
        if len(points) > len(terms):
            return ('point', None,
                    {'kind': 'orderedSplit', 'notation': notation}, None)
        # FEWER points than the split names. The scheme has not left anything
        # out -- it has written the whole answer as one run of prose. "Give
        # two reasons why tubular aluminium is used in scaffolding" is priced
        # "3 + 2" and answered "Aluminium tubing has a high strength-to-weight
        # ratio, it is lightweight, resists corrosion...", both reasons in one
        # sentence. The card shows what the scheme wrote and states the total
        # the table prints, and divides nothing.
        #
        # A RULE is different: "Three parts @ 5 marks" against two points
        # means a part really is missing, and a card claiming fifteen marks
        # for two of three parts would be wrong. That stays refused above.
        if holds(points, len(terms)):
            return ('point', None, {'kind': 'questionTotal'}, None)
        # ... and only when the prose really does hold as many clauses as the
        # split names parts. "Calculate Young's modulus for metal A and for
        # metal B" is priced "2 + 2" and the scheme read gives one line,
        # "Young's Modulus of elasticity for metal B = 60 kN/mm²". Metal A's
        # answer is missing, and a card stating four marks over it would be
        # showing half an answer for full marks.
        return None
    if len(points) == 1:
        return ('point', [total], {'kind': 'fixed'}, None)
    # One total, several points, and no split stated anywhere. Treating them
    # as alternatives paid the whole tariff for each — "4" against two points
    # became 4 marks apiece — and lib.card rightly refused it. The scheme has
    # not said how the four are divided, so the card does not say either: it
    # shows the points the scheme states and the total the table prints, and
    # claims nothing in between. Never guess a tariff.
    return ('point', None, {'kind': 'questionTotal'}, None)


def topic_for_part(A, q, letter, roman, ask):
    """The syllabus topic for a residue part, by the main loop's own order.

    The ask first, then the part and question above it, then the stimulus --
    the cascade main() applies inline, kept here for eng_residue so the loop
    itself is untouched.
    """
    topic, _ = topic_for(ask)
    if topic:
        return topic
    for above in ((q, letter, None), (q, None, None)):
        if above == (q, letter, roman):
            continue
        try:
            topic, _ = topic_for(A.paper.text(*above) or '')
        except Exception:                                    # noqa: BLE001
            topic = None
        if topic:
            return topic
    try:
        topic, _ = topic_for((A.paper.stem(q, letter) or '') + ' '
                             + (A.paper.stem(q) or ''))
    except Exception:                                        # noqa: BLE001
        topic = None
    return topic


# The tariff a scheme prints under a part's last roman, "(Any three) 6 + 6 + 6".
PART_TARIFF = re.compile(r'\(Any\s+\w+\)\s*\d{1,2}(?:\s*\+\s*\d{1,2})+', re.I)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--report', action='store_true')
    ap.add_argument('--all', action='store_true')
    ap.add_argument('--verdicts', help='write one line per REFUSED leaf, with '
                                       'the reason, for counting where the '
                                       'open asks actually are')
    args = ap.parse_args()

    # The crops question_art.py cut for the parts that point at a picture,
    # keyed by the part they were cut FOR. A card that carries the crop is no
    # longer a ghost, so this is read before the figure gate below.
    figs = {}
    # A roman's crop offered to the rest of its letter, kept apart from the
    # crops cut for a part itself -- see the lookup below.
    shared = {}
    manifest = os.path.join(ROOT, 'components/MarkBank/figures.json')
    if os.path.exists(manifest):
        for key in json.load(open(manifest)):
            m = re.match(r'engineering-(\d{4})-(HL|OL)-paper-q(\d+)'
                         r'([a-hj-z])?((?:i|ii|iii|iv|v|vi|vii|viii)?)-art$', key)
            if m:
                year, level = int(m.group(1)), m.group(2).lower()
                q, le, rm = int(m.group(3)), m.group(4) or None, m.group(5) or None
                figs[(year, level, q, le, rm)] = key
                # The picture is printed ONCE for the part that owns it, and
                # every part beneath it may show it -- 2021 HL Q2(d) prints
                # one hybrid vehicle diagram, (d)(i) identifies it and (d)(ii)
                # describes its operation from the labels on it. Registering
                # the letter as well is what lets the siblings find it.
                if rm:
                    shared.setdefault((year, level, q, le, None), key)

    idx = R.leaf_index(census_subject('engineering'))
    cards, refused = [], collections.Counter()
    residue = {}
    figs_all = (json.load(open(manifest)) if os.path.exists(manifest) else {})
    verdicts = []
    examples = collections.defaultdict(list)

    # June's sittings, then each deferred one (keyed 'Deferred' by
    # paper_census.census_engineering_deferred), which is read and carded as a
    # sitting of its own under the level token '<level>-deferred'
    # (eng_deferred): its own paper and scheme, its own ids and citations.
    for (year, level, paper), leaves in sorted(
            idx.items(), key=lambda kv: (kv[0][0], kv[0][1], kv[0][2] or '')):
        deferred = paper == 'Deferred'
        if deferred:
            level = level + eng_deferred.SUFFIX
        # A sitting is authored once its scheme has been extracted to the
        # markdown the provenance gate reads; until then it stays open in the
        # ledger rather than stopping every other sitting. The census now
        # walks the whole 2010-2026 archive and the practical-test briefs
        # ('cl', no written asks), and only 2021-2025 have schemes extracted.
        if not leaves or not os.path.exists(os.path.join(
                ROOT, 'examiner-reports', 'engineering', 'schemes',
                f'{year}-{level}.md')):
            continue
        A = (eng_deferred.DeferredAuthor(year, level) if deferred
             else Author('engineering', year, level))
        # The SAME scheme instance lib.card builds the card from, so that what
        # this loop resolves and selects with `use` is the list the card is
        # made of -- including which branch of an OR a key is answered from.
        S = A.scheme_table._scheme
        seen, noted = set(), set()
        siblings = collections.defaultdict(list)
        for lf in sorted(leaves):
            if lf[1] and lf[2]:
                siblings[(lf[0], lf[1])].append(lf[2])
        for leaf in sorted(leaves):
            q, letter, roman = leaf[0], leaf[1], leaf[2]
            ref = (f'{year} {level.upper()} Q{q}'
                   + (f'({letter})' if letter else '')
                   + (f'({roman})' if roman else ''))
            try:
                ask = A.paper.text(q, letter, roman) or ''
            except Exception:                                # noqa: BLE001
                ask = ''

            def note(reason):
                verdicts.append((year, level, q, letter, roman, ref, reason))
                # A promoted parent is reached once per option beneath it.
                # Counting it each time trebles a single refusal and makes the
                # report read as three problems.
                if ref in noted:
                    return
                noted.add(ref)
                refused[reason] += 1
                examples[reason].append(f'{ref}: {" ".join(ask.split())[:70]}')

            if not looks_like_an_ask(ask):
                # The census counts each roman as a leaf, and under "Discuss
                # the contribution that any one of the following has made to
                # technology:" the romans are Ferdinand Porsche, Hedy Lamarr
                # and Nikolaus Otto. None is an ask; the PARENT is, the
                # student picks one, and the scheme prices the parent "Any one
                # @ 5" with one point per name.
                #
                # A ref shallower than the census covers everything beneath
                # it, so ONE card at the parent answers all three -- and
                # without it neither the parent nor its options are carded at
                # all, because the parent is not a leaf.
                if letter and roman:
                    try:
                        above = ' '.join((A.paper.text(q, letter, None)
                                          or '').split())
                    except Exception:                        # noqa: BLE001
                        above = ''
                    # ... but only where the scheme treats them as options.
                    # 2021 HL Q2(b) also prints three bare items -- "Full
                    # hybrid;", "Mild hybrid;", "Plug-in hybrid." -- and the
                    # scheme prices each of them in turn, "(i) 4 (ii) 3
                    # (iii) 3", and answers each in turn. Those are three
                    # questions, not one question's menu, and promoting them
                    # sent the part climbing past a letter the scheme never
                    # prices to the QUESTION, where one card would have
                    # carried the whole of Question 2 for fifty marks.
                    # The cue above them is the ask, and lib.card joins it on
                    # for exactly this shape.
                    if (S.tariff(q, letter, roman) is not None
                            and cardable(S.points_under(q, letter, roman))
                            and above.endswith(':')):
                        ask = f'{above} {" ".join(ask.split())}'
                    elif looks_like_an_ask(above):
                        # The options are part of the parent's ask: without
                        # the three names "Discuss the contribution that any
                        # one of the following has made to technology:"
                        # cannot be answered, and files under no topic
                        # either, because every topic word it has is in the
                        # names. Both halves are printed, and the paper sets
                        # them exactly this way -- lead-in, then the list.
                        items = []
                        for sib in siblings.get((q, letter), ()):
                            try:
                                t = ' '.join((A.paper.text(q, letter, sib)
                                              or '').split())
                            except Exception:                # noqa: BLE001
                                t = ''
                            if t:
                                items.append(t.rstrip(' ;,.'))
                        ref = f'{year} {level.upper()} Q{q}({letter})'
                        ask = f'{above} {"; ".join(items)}.' if items else above
                        roman = None
                    else:
                        note('an option the question lists, not an ask')
                        continue
                else:
                    note('an option the question lists, not an ask')
                    continue
            key, keep = resolve(S, q, letter, roman,
                                len(siblings.get((q, letter), ())))
            # A "marking point" that repeats the ask is the scheme naming the
            # part, not answering it. 2021 OL Q6(b) lists cutting fluids,
            # clearance angle and chuck key as the three things to describe,
            # and the scheme heads each answer with the same words; taken as
            # the answer, the card shows the student the question again.
            # Indices are kept, because `use` selects into the SCHEME's own
            # list and a filtered copy shifts every one past the first drop.
            keep = [(i, t) for i, t in keep if not names_the_part(t, ask)]
            points = [t for _, t in keep]
            if not key:
                note('the scheme states and prices nothing at this key or above')
                continue
            if key in seen:
                continue
            lead = S.lead(*key) or ''
            # The ask decides ALONE first. Blending the scheme's lead into
            # the same haystack let the lead outvote the question: "Draw the
            # electronic symbol for each electronic component named" filed
            # under Metrology, and "Identify any two lubricants commonly used
            # when machining" under Plastics. Each source is consulted in turn,
            # nearest first, and the first one that shelves the part wins.
            topic = None
            for source in (ask, f'{ask} {lead}'):
                topic, _ = topic_for(source)
                if topic:
                    break
            if not topic:
                # A part's own words are often too generic to shelve it --
                # "Label the main parts of the furnace" names no furnace --
                # and the QUESTION says which. Consulted only as a fallback,
                # so the ask decides whenever it can: a safety part under a
                # heat-treatment question is a safety part.
                # The QUESTION head carries no text of its own in this
                # subject -- the context sits on the parent PART, which is
                # where "Select one of the furnaces shown at Q2(a) above"
                # lives -- so the walk goes up one level at a time.
                for above in ((q, letter, None), (q, None, None)):
                    if above == (q, letter, roman):
                        continue
                    try:
                        parent = A.paper.text(*above) or ''
                    except Exception:                        # noqa: BLE001
                        continue
                    topic, _ = topic_for(parent)
                    if topic:
                        break
                if not topic:
                    # Last, the question's STIMULUS. "Name tool A shown and
                    # give one use for this tool" names no topic at all and
                    # neither does the part above it; what says the subject is
                    # the prose the question opens with.
                    try:
                        topic, _ = topic_for(
                            (A.paper.stem(q, letter) or '') + ' '
                            + (A.paper.stem(q) or ''))
                    except Exception:                        # noqa: BLE001
                        topic = None
            if not topic:
                note('files under no syllabus topic')
                continue
            # Card lint's own two gates, applied BEFORE the card is written
            # rather than after it is flagged. Engineering asks about printed
            # matter constantly -- "Describe, with the aid of a diagram(s), a
            # suitable mechanism", "Identify the crystal structures A, B and
            # C" -- and this subject has had no figure pass yet, so a card
            # that points at a picture it cannot show is refused.
            stem = ''
            try:
                stem = A.paper.stem(q, key[1]) or A.paper.stem(q) or ''
            except Exception:                                # noqa: BLE001
                pass
            # The same join lib.card will make. A part that is only a cue --
            # "Answer any three of the following:" -- hands its ask to the
            # romans beneath it, and the diagram reference arrives from one of
            # THEM: checking the cue alone let three cards through pointing at
            # a mechanism they could not show.
            whole = ask
            if key[2] is None and len(' '.join(ask.split())) < 40:
                # lib.card's own rule, copied so the two agree: the children
                # of the CITED key, which for a whole-question card is every
                # lettered part beneath it.
                kids = sorted((k for k in A.paper.parts
                               if k[0] == q
                               and (k[1] == key[1] if key[1]
                                    else k[1] is not None or k[2])
                               and (k[1], k[2]) != (key[1], key[2])),
                              key=lambda k: (k[1] or '', k[2] or ''))
                whole = ' '.join([ask] + [(A.paper.text(*k) or '') for k in kids])
            joined = ' '.join(f'{stem} {whole}'.split())
            figure = (figs.get((year, level, q, key[1], key[2]))
                      or figs.get((year, level, q, letter, roman))
                      or figs.get((year, level, q, key[1], None)))
            # A sibling roman's picture only where this part, or the letter it
            # sits under, points at printed matter. One iron-carbon diagram is
            # printed for the whole of 2021 Higher Q4(b) -- "(b) The diagram
            # shows ..." -- and every roman beneath it reads off it; but under
            # "Answer any three of the following:" each roman is a question of
            # its own, and 2021 Higher Q7(b)(i), "Describe the main differences
            # between natural rubber and synthetic rubber", was shown the
            # plastic pultrusion line printed for (b)(ii). Forty such cards
            # across 2021-2025 carried a picture of a different question.
            if not figure and shared.get((year, level, q, key[1], None)):
                try:
                    up = ' '.join(((A.paper.text(q, key[1], None) or '') + ' '
                                   + (A.paper.stem(q, key[1]) or '')).split())
                except Exception:                            # noqa: BLE001
                    up = ''
                need = f'{joined} {up}'
                own = shared[(year, level, q, key[1], None)]
                part = re.search(r'-q\d+([a-m])([ivx]+)-art$', own)
                # ... or this part refers to the one the picture was cut for
                # ("any one of the manufacturing processes named by you at
                # 5(a)(i) above"), or the letter's stem is the picture's own
                # caption and this ask names it ("Brake disc" over "a suitable
                # hardening heat treatment process for the brake disc").
                cites = bool(part) and re.search(
                    rf'\b{q}\s*\(\s*{part.group(1)}\s*\)\s*\(\s*{part.group(2)}\s*\)',
                    whole)
                try:
                    caption = ' '.join((A.paper.stem(q, key[1]) or '').split())
                except Exception:                            # noqa: BLE001
                    caption = ''
                captioned = (caption and len(caption.split()) <= 4
                             and not re.search(r'[.?!:]$', caption)
                             and caption.lower() in ' '.join(whole.split()).lower())
                if (cardlint.FIG_REF.search(need)
                        or cardlint.NAMES_LETTERS.search(need)
                        or cites or captioned):
                    figure = own
            here = (year, level) + key
            if here in WITHHELD:
                note(WITHHELD[here])
                continue
            wid = (f'eng-{year}-{level}-q{q}'
                   + (f'-{key[1]}' if key[1] else '')
                   + (f'-{key[2]}' if key[2] else ''))
            if wid in WITHDRAWN:
                note(f'withdrawn: {WITHDRAWN[wid]}')
                continue
            # A reviewed judgement that the picture is not needed (NO_FIGURE).
            no_fig = here in NO_FIGURE
            if not figure and not no_fig and (
                    (cardlint.FIG_REF.search(joined)
                     and not cardlint.SELF_WORK.search(joined)
                     and not cardlint.NO_DEPENDENCY.search(joined))
                    or cardlint.NAMES_LETTERS.search(joined)):
                note('points at printed matter the card cannot carry')
                continue
            # A card that NAMES a lettered part needs the letters decoded as
            # well as shown, which is what card lint asks for.
            #
            # THE SCHEME DECODES THEM. "Identify the regions labelled A, B, C,
            # D and E" is answered "A = Austenite and Ferrite", "B = Austenite"
            # and so on down, one line per letter -- the paper prints the
            # label and the scheme says what it means, which is exactly the
            # pair lib's labels='auto' lifts. Nothing is typed here: a letter
            # reaches the key only when a marking point carries it.
            #
            # Such a card is a DIAGRAM card, and the build asks a diagram card
            # for the crop on the answer side, so the same crop is bound there
            # rather than as shared question-side context.
            labels = None
            if figure and points and cardlint.NAMES_LETTERS.search(joined) \
                    and all(LABELLED_POINT.match(p) for p in points):
                labels = 'auto'
            # Where only SOME points carry a letter, the key is still lifted
            # from the scheme's own text rather than typed -- "Structure A:
            # Body-Centred Cubic (BCC) Structure." gives A its meaning.
            if labels is None and cardlint.NAMES_LETTERS.search(joined):
                got = {}
                for _, t_ in keep:
                    mm = ENG_LABEL.match(t_)
                    if mm:
                        got.setdefault(mm.group(1), mm.group(2).strip())
                labels = got or None
            if cardlint.NAMES_LETTERS.search(joined) and not labels:
                note('names a lettered part this author cannot decode')
                continue
            tariff_here = S.tariff(*key)
            notation_here = S.notation(*key)
            rule_here = S.rule(*key)
            if tariff_here is None and (key[1] or key[2]):
                # Priced by the question's "@ N marks each", or by the
                # letter's "Any three parts @ 6 marks" -- either way it is
                # what this part is worth and what the scheme printed.
                per = S.per_part(key[0])
                if not per and key[2] and key[1]:
                    per = per_roman(S, key[0], key[1],
                                    len(siblings.get((key[0], key[1]), ())))
                if per:
                    tariff_here, rule_here = per, None
                    notation_here = f'{per} marks'
            # Read off the KEY's own ask, not the leaf's: the rule being
            # applied is the key's, and it is the key that says whether its
            # sub-parts are a choice or a list.
            try:
                key_ask = ' '.join((A.paper.text(*key) or '').split())
            except Exception:                                # noqa: BLE001
                key_ask = ''
            shape = rows_for(notation_here, tariff_here, rule_here, points,
                             required=bool(ALL_REQUIRED.search(key_ask)))
            if not shape:
                note('the printed split does not fit the points stated')
                continue
            kind, marks, model, group = shape
            # A lettered card is a DIAGRAM card: the build wants its crop on
            # the answer side, beside the key that decodes it. Every other card
            # keeps it as shared question-side context.
            answer_fig = figure if labels else None
            question_fig = None if labels else figure
            cid = wid
            try:
                if kind == 'anyN':
                    # No labels here: anyN claims ONE row holding the whole
                    # group, so labels='auto' would decode the first letter and
                    # no other. A part that needs a key and cannot have a whole
                    # one is withdrawn by the check below instead.
                    n, per = group
                    A.card(*key, topic=topic, concept=concept_for(ask),
                           source='table', card_id=cid,
                           checked=CHECKED.get((year, level) + key),
                           labels=labels,
                           use=[[i for i, _ in keep[:MAX_ROWS]]],
                           marks=[n * per], tariff='fixed',
                           row_kind='anyN', total=n * per, group=(n, per),
                           question_figure=question_fig, figure=answer_fig,
                           stem=keeps_stem(stem, figure),
                           notes=f'The scheme prints {notation_here!r}.')
                elif model['kind'] == 'orderedSplit':
                    # Rows carry no marks and the total is given, which is the
                    # shape lib already has for a scale: `ladder`. Which point
                    # it is does not decide its value, so inventing one per row
                    # is the thing being avoided.
                    A.card(*key, topic=topic, concept=concept_for(ask),
                           source='table', card_id=cid,
                           checked=CHECKED.get((year, level) + key),
                           labels=labels,
                           use=[i for i, _ in keep[:MAX_ROWS]],
                           tariff='orderedSplit',
                           question_figure=question_fig, figure=answer_fig,
                           notation=model['notation'],
                           ladder=tariff_here,
                           stem=keeps_stem(stem, figure))
                elif model['kind'] == 'questionTotal':
                    A.card(*key, topic=topic, concept=concept_for(ask),
                           source='table', card_id=cid,
                           checked=CHECKED.get((year, level) + key),
                           labels=labels,
                           use=[i for i, _ in keep[:MAX_ROWS]],
                           tariff='questionTotal',
                           question_figure=question_fig, figure=answer_fig,
                           total=tariff_here,
                           stem=keeps_stem(stem, figure),
                           notes=f'The scheme prints {notation_here!r}.')
                else:
                    A.card(*key, topic=topic, concept=concept_for(ask),
                           source='table', card_id=cid,
                           checked=CHECKED.get((year, level) + key),
                           labels=labels,
                           use=[i for i, _ in keep[:MAX_ROWS]],
                           marks=marks, tariff='fixed',
                           question_figure=question_fig, figure=answer_fig,
                           total=tariff_here,
                           stem=keeps_stem(stem, figure))
                # Card lint reads the text the CARD carries, which lib builds
                # from the key's own ask with its children joined on.
                # Rebuilding that here to guess at it was wrong in both
                # directions, so the finished card is tested with card lint's
                # own condition and withdrawn if it points at a picture it
                # cannot show. Twenty-one Engineering cards were shipping that
                # way -- "Identify the hybrid vehicle configuration shown
                # opposite", with nothing opposite.
                made = A.cards[-1] if A.cards else None
                # A card that NAMES lettered parts needs those letters
                # DECODED as well as shown, and this author cannot supply a
                # label key. Having a figure is not enough: the deck build
                # drops such a card, and a card the author writes and the
                # build throws away leaves the authored file and the deck
                # disagreeing about what the subject holds.
                if made is not None:
                    final = f'{made.get("stem") or ""} {made.get("questionText") or ""}'
                    if cardlint.NAMES_LETTERS.search(final) \
                            and not made.get('labelKey'):
                        A.cards.pop()
                        note('names a lettered part this author cannot decode')
                        continue
                if made is not None and not no_fig and not (
                        made.get('figureKey')
                        or made.get('questionFigureKey')):
                    stem_t = made.get('stem') or ''
                    qtext = made.get('questionText') or ''
                    final = f'{stem_t} {qtext}'
                    hit = cardlint.FIG_REF.search(final)
                    table_only = bool(hit) and re.search(
                        r'(?:table|chart|graph)\b', hit.group(0), re.I) \
                        and cardlint.INLINE_TABLE.search(final)
                    ghost = (hit and not cardlint.SELF_WORK.search(final)
                             and not cardlint.NO_DEPENDENCY.search(final)
                             and not table_only)
                    lettered = (cardlint.NAMES_LETTERS.search(qtext)
                                and not cardlint.INVITES_DRAWING.search(qtext))
                    if ghost or lettered:
                        A.cards.pop()
                        note('points at printed matter the card cannot carry')
                        continue
                seen.add(key)
            except Refused as exc:
                note(str(exc).split(':', 1)[-1].strip()[:60])
        # The parts this loop refuses and a person has since authored from
        # the page (eng_residue/), built by the same lib.card under the same
        # gates. Last, so nothing above can move because of them.
        residue[(year, level)] = eng_residue.build(
            A, year, level, {c['id'] for c in A.cards}, set(figs_all),
            topic_for_part, keeps_stem, concept_for,
            checked=lambda key, y=year, lv=level: CHECKED.get((y, lv) + key),
            withdrawn=set(WITHDRAWN))
        cards.extend(A.cards)

    # Layout the page prints and a one-line string loses: a list the paper
    # sets down the page, one item a row, and a scheme table's two cells.
    # Line breaks and a " — " between cells only; every word stays the page's.
    eng_lists.vertical_lists(cards)
    eng_lists.table_cells(cards)
    eng_lists.degree_signs(cards)
    # Two (c) branches either side of an OR on a card priced as a whole:
    # each branch a route, so a student claims the branch they answered.
    eng_lists.or_routes(cards)
    # Alternatives the session would run together with "or" in one row: each
    # its own option in a count-1 menu at the row's price.
    eng_lists.alternative_menus(cards)
    # A card's notes never ship; what a student must see (an OR, the "12 + 12
    # + 11" price, a reading of the scheme, scheme text no row carries, a
    # misprint) goes on the row it qualifies, as the row's contextNote.
    eng_rownotes.promote(cards)
    # Exact source-reviewed context, alternatives and heading corrections.
    eng_audit_20261130.apply(cards)
    # A part's tariff is never an answer. "(Any three) 6 + 6 + 6", printed under
    # (b)'s last roman, shipped as a claimable row on four 2021-2022 Higher cards.
    for c in cards:
        for r in c.get('rows') or []:
            texts = [r.get('verbatim') or ''] + list((r.get('group') or {}).get('options') or []) \
                + list(r.get('accepts') or [])
            if any(PART_TARIFF.search(t) for t in texts):
                raise SystemExit(f'{c["id"]} {r["id"]}: a part tariff is not an answer: '
                                 f'{r.get("verbatim")!r}')

    if args.verdicts:
        with open(args.verdicts, 'w', encoding='utf-8') as fh:
            json.dump([{'year': v[0], 'level': v[1], 'q': v[2], 'letter': v[3],
                        'roman': v[4], 'ref': v[5], 'reason': v[6]}
                       for v in verdicts], fh, indent=1)
        print(f'wrote {args.verdicts}: {len(verdicts)} refusals')
    if args.report:
        total = sum(len(v) for v in idx.values())
        print(f'{len(cards)} card(s) from {total} asks, '
              f'{sum(len(v) for v in residue.values())} of them from eng_residue')
        limit = 60 if args.all else 3
        for reason, n in refused.most_common():
            print(f'   {n:4} REFUSED  {reason}')
            for e in examples[reason][:limit]:
                print(f'             {e}')
        return 0
    print(json.dumps(cards, ensure_ascii=False, indent=1))
    return 0


if __name__ == '__main__':
    sys.exit(main())

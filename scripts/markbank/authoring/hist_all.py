#!/usr/bin/env python3
"""Author every History ask the papers print and the schemes answer.

    python3 scripts/markbank/authoring/hist_all.py --report
    python3 scripts/markbank/authoring/hist_all.py > scripts/markbank/authored/history.json
    python3 scripts/markbank/authoring/hist_all.py --exclusions   # rewrite the ledger

Census-driven. It walks every ask each carded paper prints (PAPERS: 2021-2026
at both levels and in both fields, then back a paper at a time from 2020, the
one year the SEC set Later Modern alone) rather than choosing what to card.

WHAT IS CARDED, AND WHAT IS EXCLUDED
------------------------------------
History is the first subject in this bank where most of the paper cannot be
carded, and the reason is printed in the scheme rather than deduced.

*Carded.* The Documents-Based Question, and Ordinary Level's Part A. The
comprehension parts get a flat tariff list — "(a) To fight desegregation/
maintain segregation 5M" — and Part A gets five one-line answers at (6) apiece.
The comparison and criticism parts get the examiner's own model answer, priced
once on the ask with no per-point split.

*Excluded, until carded as essays.* Every essay: Higher Level's Sections 2
and 3, Ordinary Level's parts B and C, and the documents question's
contextualisation part. The whole scheme entry for one of those is a ceiling —
"1. Max. CM = 60 Max. OE = 40" — and there is no answer under it to lift. Each
still gets an entry in exclusions/history.json carrying that printed line as
its evidence, written by --exclusions from the scheme itself so it cannot
drift from what the SEC prints — except on a paper in ESSAY_PAPERS.

*Essay cards.* Alex's rule (2026-10-28) is that every printed ask is a card,
and an essay is marked by paragraph, which the scheme DOES print: a Cumulative
Mark built from a band ladder paragraph by paragraph up to a printed maximum,
and an Overall Evaluation on one band, each with its descriptors, plus the
question's own NOTE ("TWO elements … If only ONE, Max. CM = 50"). On a paper
in ESSAY_PAPERS every such ask is a `history-essay` rubric card carrying that
apparatus verbatim (hist_scheme.paragraph_marking) and no model answer, which
the scheme does not print. Papers join ESSAY_PAPERS one at a time, as each is
reviewed in the browser.

THE TWO TARIFF MODELS, BOTH READ
--------------------------------
`fixed` where the scheme prints the part's own marks and answers it in one
line: comprehension (5M at Higher, 8M at Ordinary) and Part A (6). One row,
carrying those marks, which reconcile against the total exactly.

`questionTotal` where the scheme prints ONE total for the ask and then lists
candidate points without dividing the marks between them — every comparison and
criticism part. Rows carry `marks: null`, which is what that model means. A
per-point value here would be the sixth guessed tariff in this bank.

LAW 4, WITHOUT A REPRINTED QUESTION
-----------------------------------
The scheme does not reprint the question it is marking, so align.py's cue join
has nothing to score. Two other joins are available and both are used:

  * the TOPIC TITLE. Both documents print it — "Ireland: Topic 1 / Ireland and
    the Union, 1815-1870" — and it is the level at which a mis-numbering would
    do real damage, moving thirteen asks at once. Every topic on every paper is
    scored against every topic in its own scheme, and must pick its own.
  * the TARIFF. The marks the PAPER prints for a unit must equal what the
    SCHEME prices under it: A (30 marks) against five answers at (6); B (30)
    against "Max CM = 20 marks Max OE = 10 marks"; each Higher essay's (100)
    against "Max. CM = 60 Max. OE = 40"; the documents question's (20) against
    four parts at 5M. Every one of the 1,430 is checked and reported.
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

from hist_paper import HistPaper, FIELDS                      # noqa: E402
from hist_scheme import HistScheme, GRID_WORDS, NOTE_CAP      # noqa: E402
from hist_topics import topic_for, concept_for, TITLES        # noqa: E402
from hist_rows import split_priced, step_counted             # noqa: E402
from hist_figures import figure_key                          # noqa: E402
from align import bag, score                                  # noqa: E402

LEVELS = ('hl', 'ol')
FIELD_KEYS = ('lm', 'em')
LEVEL_WORD = {'hl': 'higher', 'ol': 'ordinary'}
EXCLUSIONS = os.path.join(DIR, 'exclusions', 'history.json')

# The papers whose essays and contextualisation part are carded as
# `history-essay` rubric cards rather than excluded. 2025 Higher Later Modern
# is the prototype (lane batch 1, 4 Nov 2026); the rest follow once it has
# been reviewed.
ESSAY_PAPERS = {
    (2010, 'hl', 'em'),
    (2010, 'hl', 'lm'),
    (2010, 'ol', 'em'),
    (2010, 'ol', 'lm'),
    (2011, 'hl', 'em'),
    (2011, 'hl', 'lm'),
    (2011, 'ol', 'em'),
    (2011, 'ol', 'lm'),
    (2012, 'hl', 'em'),
    (2012, 'hl', 'lm'),
    (2012, 'ol', 'em'),
    (2012, 'ol', 'lm'),
    (2013, 'hl', 'em'),
    (2013, 'hl', 'lm'),
    (2013, 'ol', 'em'),
    (2013, 'ol', 'lm'),
    (2014, 'hl', 'em'),
    (2014, 'hl', 'lm'),
    (2014, 'ol', 'em'),
    (2014, 'ol', 'lm'),
    (2015, 'hl', 'em'),
    (2015, 'hl', 'lm'),
    (2015, 'ol', 'em'),
    (2015, 'ol', 'lm'),
    (2016, 'hl', 'em'),
    (2016, 'hl', 'lm'),
    (2016, 'ol', 'em'),
    (2016, 'ol', 'lm'),
    (2017, 'hl', 'em'),
    (2017, 'hl', 'lm'),
    (2017, 'ol', 'em'),
    (2017, 'ol', 'lm'),
    (2018, 'hl', 'em'),
    (2018, 'hl', 'lm'),
    (2018, 'ol', 'em'),
    (2018, 'ol', 'lm'),
    (2019, 'hl', 'em'),
    (2019, 'hl', 'lm'),
    (2019, 'ol', 'em'),
    (2019, 'ol', 'lm'),
    (2020, 'hl', 'lm'),
    (2020, 'ol', 'lm'),
    (2021, 'hl', 'em'),
    (2021, 'hl', 'lm'),
    (2021, 'ol', 'em'),
    (2021, 'ol', 'lm'),
    (2022, 'hl', 'em'),
    (2022, 'hl', 'lm'),
    (2022, 'ol', 'em'),
    (2022, 'ol', 'lm'),
    (2023, 'hl', 'em'),
    (2023, 'hl', 'lm'),
    (2023, 'ol', 'em'),
    (2023, 'ol', 'lm'),
    (2024, 'hl', 'em'),
    (2024, 'hl', 'lm'),
    (2024, 'ol', 'em'),
    (2024, 'ol', 'lm'),
    (2025, 'hl', 'em'),
    (2025, 'hl', 'lm'),
    (2025, 'ol', 'em'),
    (2025, 'ol', 'lm'),
    (2026, 'hl', 'em'),
    (2026, 'hl', 'lm'),
    (2026, 'ol', 'em'),
    (2026, 'ol', 'lm'),
}
# The papers carded. A paper is carded whole, essays included, so these are
# the essay papers; each joins one at a time, as it is read and reviewed
# (2021-2026 in lane batches 1-2, then back from 2020).
PAPERS = sorted(ESSAY_PAPERS, key=lambda p: (p[0], p[1], FIELD_KEYS.index(p[2])))
# The deferred sittings carded so far (hist_paper.DEFERRED_PAPERS lists every
# one the SEC set), each its own sitting: ids "hist-2023-hl-deferred-lm-...",
# citations "... — Deferred sitting", the form Physics and Home Economics use.
DEFERRED_ESSAY_PAPERS = {
    (2022, 'hl', 'lm'),
    (2022, 'ol', 'lm'),
    (2023, 'hl', 'lm'),
    (2023, 'ol', 'lm'),
}
DEFERRED = 'deferred'
DEFERRED_REF = ' — Deferred sitting'


def sittings_to_card():
    """(year, level, field, sitting) for every paper carded: June first, then deferred."""
    return ([(y, l, f, None) for y, l, f in PAPERS]
            + [(y, l, f, DEFERRED) for y, l, f in sorted(DEFERRED_ESSAY_PAPERS)])

# Topic titles the SCHEME misprints, keyed (year, level, field, unit): (the
# title it prints, a word the paper's questions under the unit and the
# scheme's answers under it must both contain). The answers decide the join,
# the title does not. 2017 Ordinary Early Modern heads Europe Topic 2's answers
# with Topic 1's title, "Europe from Renaissance to Reformation, 1492-1567",
# while the paper's Topic 2 is "Religion and power: politics in the later 16th
# century, 1567-1609"; Topic 1 is that paper's documents question and sets no
# Section 3 unit. The answers ("Universal grief", "About a million in debt",
# "ONE achievement of Philip II as king of Spain") are the paper's Topic 2
# questions on the Venetian ambassador's report on the death of Philip II.
# 2016 repeats the Early Modern slip at both levels and adds one in Later
# Modern. Higher Early Modern's Europe Topic 2 essays sit under Topic 1's
# title (and its number, which hist_scheme renumbers); their NOTE asks for
# "strengths + weaknesses", as the paper's Q1 does of Spain under Philip II.
# Ordinary Early Modern's Topic 2 answers ("Duke of Sidonia", the Armada) are
# headed with Topic 1's title. Ordinary Later Modern's Ireland Topic 3 answers
# (Kathleen Lynn: Liberty Hall, Chief Medical Officer, the Easter Rising) are
# headed with Topic 4's title, "The Irish Diaspora, 1840-1966".
SCHEME_TITLE_MISPRINTS = {
    (2017, 'ol', 'em', '3 Topic 2'): ('Europe from Renaissance to Reformation, 1492-1567', 'Philip II'),
    (2016, 'hl', 'em', '3 Topic 2'): ('Europe from Renaissance to Reformation, 1492-1567', 'strengths'),
    (2016, 'ol', 'em', '3 Topic 2'): ('Europe from Renaissance to Reformation, 1492-1567', 'Sidonia'),
    (2016, 'ol', 'lm', '2 Topic 3'): ('The Irish Diaspora, 1840-1966', 'Easter Rising'),
}

# NextStepUni's own guidance under the panel, never presented as the SEC's,
# for each way the scheme marks: (CM mode, prints an OE).
ESSAY_GUIDE = {
    ('paragraph', True): ('Place each paragraph you wrote, in the order you '
                          'wrote it, on the one band that fits it. The CM '
                          'stops at its maximum, so a paragraph past it counts '
                          '0m. Then place your whole answer on one OE band.'),
    ('core-statement', True): ('Count the Core Statements you completed and '
                               'place an incomplete last one if you wrote one. '
                               'The CM stops at its maximum, so a Core Statement '
                               'past it counts 0m. Then place your whole answer '
                               'on one OE band.'),
    ('core-statement', False): ('Count the Core Statements you completed and '
                                'place an incomplete last one if you wrote one. '
                                'The CM stops at its maximum, so a Core '
                                'Statement past it counts 0m.'),
}

# The floor a topic-title pairing has to clear. The two documents print the
# same title, so a real pair scores near 1.0; the floor is where a pair would
# be resting on the key alone, which Law 4 forbids.
TITLE_FLOOR = 0.60

# The scheme's own words for "this list is not exhaustive". Where the examiner
# says it, every row of that ask is openList, which is the card model's field
# for it and what turns on the session's "I wrote a different valid point".
OPEN_LIST = re.compile(
    r'\b(?:may include|could include|might include|such as the following'
    r'|points could include|etc\.)', re.I)

UNIT_RE = re.compile(r'^(?:(\d) Topic (\d)(?: ([ABC]))?|Extra A|1)$')


def unit_parts(unit):
    """('2', 3, 'A') for "2 Topic 3 A"; ('1', None, None) for the DBQ."""
    if unit == '1':
        return '1', None, None
    if unit == 'Extra A':
        return None, None, 'A'
    m = UNIT_RE.match(unit)
    return m.group(1), int(m.group(2)), m.group(3)


def slug(unit):
    if unit == '1':
        return 's1'
    if unit == 'Extra A':
        return 'extra-a'
    section, topic, part = unit_parts(unit)
    return f's{section}t{topic}' + (part.lower() if part else '')


def card_id(year, level, field, key, sitting=None):
    unit, q, letter, roman = key
    bits = ['hist', str(year), level] + ([sitting] if sitting else []) + [field, slug(unit)]
    if q is not None:
        bits.append(f'q{q}')
    if letter:
        bits[-1] += letter
    if roman:
        bits[-1] += roman
    return '-'.join(bits)


def question_ref(year, level, field, key, sitting=None):
    unit, q, letter, roman = key
    ref = f'{year} {level.upper()} {FIELDS[field]} Section {unit}'
    if q is not None or letter is not None or roman is not None:
        ref += ' Q' + ('' if q is None else str(q))
        if letter:
            ref += f'({letter})'
        if roman:
            ref += f'({roman})'
    return ref + (DEFERRED_REF if sitting == DEFERRED else '')


def source_material(P, year, level, field, unit, pages, title, label):
    return {
        'kind': 'source-text',
        'label': label,
        'title': title,
        'pages': pages,
        'attribution': (f'SEC History {year} '
                        f'{"Higher" if level == "hl" else "Ordinary"} Level '
                        f'{"deferred " if P.sitting == DEFERRED else ""}'
                        f'examination paper, {FIELDS[field]} — '
                        '© State Examinations Commission.'),
        'presentationNote': ('Read the exact source as it appeared in the '
                             'examination paper, then answer the question '
                             'above.'),
    }


def _bands(bands):
    return [{k: b[k] for k in ('label', 'marks', 'printed', 'descriptor') if k in b}
            for b in bands]


def _alternatives(text):
    """The four printed alternatives of a part B or C, or None.

    "1. The Tithe War. 2. William Dargan. ..." -- numbered 1 to 4 in print
    order. The 2022 Ordinary Later Modern paper prints its Europe Topic 4
    part B's second alternative as "2 The 1973 oil crisis." (no full stop on
    the page), so the stop is optional for the NEXT number in the run when a
    capital follows; the text is kept exactly as printed.
    """
    starts, pos = [], 0
    for k in range(1, 5):
        m = re.compile(rf'(?:^|\s)({k})\.?\s+(?=[A-Z\u201c"\u2018\'(])').search(text, pos)
        if not m:
            return None
        starts.append(m.start(1))
        pos = m.end()
    return [text[a:(starts[i + 1] if i + 1 < len(starts) else len(text))].strip()
            for i, a in enumerate(starts)]


def essay_card(P, S, year, level, field, key, ask, section, topic_id, ref):
    """One `history-essay` rubric card, or the reason it cannot be made."""
    unit = key[0]
    part = unit.rsplit(' ', 1)[-1] if level == 'ol' and unit != '1' else None
    question = P.asks[key]
    if level == 'hl':
        marking = S.paragraph_marking('q4' if unit == '1' else 'essay')
        cm, oe = marking['cm'], marking['oe']
        rubric_cm = {
            'mode': 'paragraph',
            'max': cm['max'],
            'definition': cm['definition'],
            'paragraphLead': cm['paragraphLead'],
            'paragraphKinds': cm['paragraphKinds'],
            'bands': _bands(cm['bands']),
            'directions': cm['directions'],
        }
        if unit != '1' and (ask.cm_max, ask.oe_max) != (cm['max'], oe['max']):
            return 'the essay ceiling disagrees with the paragraph-marking maximum'
    else:
        marking = S.core_statement_marking('q4' if unit == '1' else part)
        cm, oe = marking['cm'], marking['oe']
        rubric_cm = {
            'mode': 'core-statement',
            'max': cm['max'],
            # Q4 prints no CM definition of its own; its "Here, in question 4 of
            # the DBQ, the examiner will be looking to award 5 marks each to
            # four Core Statements ..." is what the CM is, there.
            'definition': (cm.get('definition')
                           or next(g for g in marking['schemeGuidance'] if g.startswith('Here, in question 4'))),
            'statementLead': cm['statementLead'],
            'statementKinds': cm['statementKinds'],
            'procedureLead': cm['procedureLead'],
            'procedure': cm['procedure'],
            'perStatement': cm['perStatement'],
            'incomplete': cm['incomplete'],
            'directions': cm['directions'],
        }
        if unit != '1' and (ask.cm_max, ask.oe_max) != (cm['max'], oe['max']):
            return "the part's ceiling disagrees with the Core Statement maxima"
    total = cm['max'] + (oe['max'] if oe else 0)
    printed = P.marks.get(key)
    if ask.total != total or (printed is not None and printed != total):
        return 'the paper, the scheme and the CM + OE maxima disagree'
    if ask.note is not None and not ask.note_caps and not NOTE_CAP.search(ask.note):
        # A NOTE that prints no ceiling ("NOTE: How important was ...? Consider
        # this when awarding CM and OE.", 2014 Higher) is a direction, as Q4's
        # elements without a ceiling are.
        rubric_cm['directions'] = [ask.note, *rubric_cm['directions']]
    elif ask.note is not None:
        if not ask.note_caps or not all(0 < top < cm['max'] for _when, top in ask.note_caps):
            return "the question's NOTE prints no CM ceiling below the maximum"
        rubric_cm['elementRule'] = {'note': ask.note,
                                    'caps': [{'when': when, 'max': top} for when, top in ask.note_caps]}
    elif marking.get('elementRule'):
        # Ordinary Q4's own NOTE with a one-element ceiling (2015).
        rubric_cm['elementRule'] = marking['elementRule']
    elif marking.get('note'):
        # Q4's own NOTE (2017 Higher Later Modern), read as an essay's is.
        caps = [(' '.join(w.split()), int(t)) for w, t in NOTE_CAP.findall(marking['note'])]
        if not caps or not all(0 < top < cm['max'] for _when, top in caps):
            return "the question's NOTE prints no CM ceiling below the maximum"
        rubric_cm['elementRule'] = {'note': marking['note'],
                                    'caps': [{'when': when, 'max': top} for when, top in caps]}
    elif marking.get('elements'):
        # Q4's own elements block (2018, 2019 Higher). With a ceiling it is the
        # question's element rule, as an essay's NOTE is; without one it is a
        # direction the examiner marks by.
        caps = marking['elementCaps']
        if caps:
            if not all(0 < top < cm['max'] for _when, top in caps):
                return "the question's NOTE prints no CM ceiling below the maximum"
            rubric_cm['elementRule'] = {'note': marking['elements'],
                                        'caps': [{'when': when, 'max': top} for when, top in caps]}
        else:
            rubric_cm['directions'] = [marking['elements'], *rubric_cm['directions']]
    guidance = [g for g in marking['schemeGuidance'] if g != rubric_cm['definition']]
    rubric = {'system': 'history-essay', 'schemeGuidance': guidance, 'cm': rubric_cm}
    if oe:
        rubric_oe = {'max': oe['max']}
        for name in ('definition', 'lead'):
            if name in oe:
                rubric_oe[name] = oe[name]
        rubric_oe['bands'] = _bands(oe['bands'])
        if 'directionsLead' in oe:
            rubric_oe['directionsLead'] = oe['directionsLead']
        rubric_oe['directions'] = oe['directions']
        rubric['oe'] = rubric_oe
    rubric['schemePages'] = sorted(set(marking['pages']) | ({ask.page} if ask.page else set()))
    rubric['markingGuideNote'] = ESSAY_GUIDE[rubric_cm['mode'], bool(oe)]
    if part in ('B', 'C'):
        # One card for the printed choice: the instruction the paper prints
        # over it, and its four alternatives each on its own line, as printed.
        instruction = P.instructions.get(unit)
        items = _alternatives(question)
        if not instruction or not items:
            return 'the printed choice and its instruction could not be read whole'
        question = '\n'.join([instruction, *items])
    card = {
        'id': card_id(year, level, field, key, P.sitting),
        'subjectId': 'history',
        'kind': 'rubric',
        'level': LEVEL_WORD[level],
        'year': year,
        'section': section,
        'topicId': topic_id,
        'conceptId': concept_for(P.asks[key]),
        'questionRef': ref,
        'questionText': question,
        'totalMarks': total,
        'rubric': rubric,
        'notes': (f'{FIELDS[field]} field of study. The scheme prints '
                  f'{ask.evidence[:60]!r} for this ask and no model answer.'),
    }
    stem = (f'Case study: {P.case_title}' if unit == '1' and P.case_title
            else P.topic_titles.get(unit.rsplit(' ', 1)[0] if part else unit))
    if stem and len(stem) >= 20:
        card['stem'] = stem
    return card


# A part the scheme prices only by its split, printing no answer: 2021
# Ordinary Later Modern Q3(b) is exactly "One opinion = 5M / Explanation = 5M
# / Max = 10M". Each priced component is a claimable row in the scheme's own
# words, and the row says the scheme prints no answer for it.
PRICED_COMPONENT = re.compile(r'([A-Z][A-Za-z \u2019\'-]{1,40}?)\s*=\s*(\d{1,3})M\b')
TARIFF_CEILING = re.compile(r'\bMax\.?\s*=\s*(\d{1,3})M\b')
NO_PRINTED_ANSWER = 'The scheme prints no answer here: any correct one earns the marks.'
TARIFF_WORDING = re.compile(r'^(?:ONE|TWO|THREE|[Oo]ne valid|[Tt]wo valid|[Aa]ny valid|Any (?:ONE|TWO|THREE))\b(?![^.]*\.\s*\S)')
# The same pricing in the schemes' other words, swept across every History card
# (2026-11-04): a verdict left open either way ("Yes or No", "Reasonable
# advice? Yes or No"), with or without its unprinted reason ("Yes or No with
# ONE valid explanation", "Yes or No? Any ONE valid reason"); a bare reason
# or explanation ("one reason", "a valid reason", "explanation", "Brief
# explanation of the event"); and a price that restates its ask ("Any
# reasonable description of extent of Pale", "Brief and clear definition of
# the Enlightenment", "One argument by Faulkner from doc A", "Any two valid
# countries of destination (3M + 3M)"). A row that prints its verdict ("Yes.
# Any ONE valid reason") prints part of its answer, so it is not one of these.
OPEN_TARIFF_WORDING = re.compile(
    r'^(?:(?:Reasonable advice\? )?Yes (?:or|OR) [Nn]o'
    r'(?:\? Any ONE valid reason| with ONE valid (?:reason|explanation))?'
    r'|(?:[Oo]ne |[Aa] valid )?reason|(?:Brief )?explanation(?: of the event)?'
    r'|Any reasonable description of [^.]+|Brief and clear definition of [^.]+'
    r'|One argument by [^.]+ from doc [A-E]|Any two valid [^.(]+\(3M \+ 3M\))$')


# A row that runs one document's point straight into the next, unstopped
# ("... no mention of religious groups/leaders in document A Document B
# states ...", 2023 Ordinary deferred Q2(b)), gives each document's point its
# own line, as a stance does (SessionScreen keeps History's line breaks), so
# the two never read as one sentence. Only the whitespace changes. A document
# named mid-sentence ("in Document B", "than Document A", "Document A and
# Document B") is not a new point and stays on its line.
DOCUMENT_RUN_ON = re.compile(r'(\S+) (?=(?:Document|Doc\.?) [A-E]\b)')
RUN_ON_CONNECTIVES = frozenset(
    'in of and or from that with whereas while both as by to than the then but '
    'between also unlike like for on at nor either neither see about into within '
    'where which what how when whether is are was were be does do did says said '
    'say shows show states state if a an this its his her their compared contrast '
    'contrasting same similar against regarding re versus vs - – — / &'.split())


# A row whose statements the scheme prints one to a line with no stop between
# them, and with no document label for document_lines to break on, so the
# reader joins them into one sentence ("... the security apparatus of the
# state Catholics were not part ...", 2011 Higher Q3(a)). Each statement keeps
# its own line, as printed: the words are each line's opening as the scheme
# prints it, and only the whitespace changes.
PRINTED_LINE_STARTS = {
    'hist-2011-hl-lm-s1-q3a': ('Catholics were not part', 'The intervening events'),
}


def printed_lines(card):
    """Put each printed line PRINTED_LINE_STARTS names back on its own line."""
    for start in PRINTED_LINE_STARTS.get(card['id'], ()):
        hits = [row for row in card['rows'] if f' {start}' in row['verbatim']]
        assert len(hits) == 1 and hits[0]['verbatim'].count(f' {start}') == 1, (card['id'], start)
        hits[0]['verbatim'] = hits[0]['verbatim'].replace(f' {start}', f'\n{start}')


def note_unprinted(row):
    """Say, in the bank's fixed words, that a row prices an answer its scheme
    does not print ("ONE valid reason", "Yes or No"). An any-N group ("Any
    TWO" over its printed options) prints its answers; only a plain row can
    lack one."""
    if (row['kind'] != 'anyN'
            and (TARIFF_WORDING.match(row['verbatim'])
                 or OPEN_TARIFF_WORDING.match(row['verbatim']))
            and NO_PRINTED_ANSWER not in (row.get('contextNote') or '')):
        row['contextNote'] = ' — '.join(
            x for x in (row.get('contextNote'), NO_PRINTED_ANSWER) if x)


def document_lines(text):
    """The row text with each run-on document point on its own line."""
    def brk(m):
        prev = m.group(1)
        if prev in ('A', 'B', 'C', 'D', 'E'):
            return f'{prev}\n'
        if prev[-1] in '.:;?!,' or prev.lower().strip('“‘(') in RUN_ON_CONNECTIVES:
            return m.group(0)
        return f'{prev}\n'
    return DOCUMENT_RUN_ON.sub(brk, text)


def unit_source_pages(P, unit):
    """The pages a Part A unit's questions are read from: its own page, and the
    page its stem sends the student to ("The picture marked Y on page 15
    shows ...", 2013-2014 Ordinary), where the picture is printed."""
    pages = [P.unit_pages[unit]]
    m = re.search(r'\bon page (\d+)\b', P.stems.get(unit) or '')
    if m and int(m.group(1)) not in pages:
        pages.append(int(m.group(1)))
    return pages


# A documents part's scheme entry that restates the task and answers nothing:
# "Yes or No?", "Primary or secondary?", "Which is more sympathetic to bardic
# poets, A or B?", "Compare role of poet as set out in Document A with role of
# poet as set out in Document B" (2010-2011 Ordinary).
DIRECTION_ONLY = re.compile(r'^(?:[A-Z][^.?]{0,100}\?(?: One reason only required| [A-Z][^?]{0,100}\.?)?|Compare\b[^.?]{0,120})$')


def scale_marks(notes):
    """Every mark a printed band grid allows, "Excellent = 9-10 mks ... Weak = 0-2 mk"."""
    bands = [(int(a), int(b or a)) for a, b in
             re.findall(r'=\s*(\d+)(?:\s*-\s*(\d+))?\s*mks?\b', ' '.join(notes))]
    return sorted({m for a, b in bands for m in range(a, b + 1)})


# The heads a documents answer is printed under, one per element its scale
# marks: "Document B ..." after the Document A points (2010 Higher Q2(a)), "As a
# poet:" / "As a colonist:" (2011 Higher Q3(b)).
ELEMENT_HEADS = (re.compile(r'\s(?=Document B\b)'), re.compile(r'\s(?=As an? [a-z]+:)'))
PER_ITEM_PRICES = (re.compile(r'(\d+)\s*M\s*\+\s*(\d+)\s*M\b'), re.compile(r'\((\d+)\s*\+\s*(\d+)\)'))


def step_at_printed_scale(row, ask):
    """A ten-mark documents part answered in one row, stepped at the scale its
    scheme prints, or None where the scheme prints no scale for it.

    Claimed whole, a student with half the answer earned nothing. The steps
    are the scheme's own:
    - a scale per element, "Each document to be marked as follows: Excellent
      = 5 mks ... Weak = 0-1 mk" / "Mark each 0-5 according to quality" (2010-
      2013 Higher): a row per element, each stepped on that scale, where the
      answer is printed element by element; otherwise one row stepped at
      every total the elements' scales can make;
    - a scale for the whole answer, "Mark on a sliding scale out of 10:
      Excellent = 9-10 mks ... Weak = 0-2 mks": one row stepped at every mark;
    - a price per item, "Reference to both documents = 5M + 5M Max = 10M",
      "(5 + 5)": one row stepped at each price.
    Nothing is inferred: a part whose scheme prints none of these (a one-word
    comprehension answer, "Three points to support answer Max = 10M") stays
    as it is."""
    total = ask.total
    text = row['verbatim']
    marks = scale_marks(ask.notes)
    notes = ' '.join(ask.notes)

    def stepped(i, verbatim, top, steps):
        out = {'id': f'r-{i}', 'kind': 'criterion', 'verbatim': verbatim, 'marks': top,
               'permittedMarks': steps}
        if row.get('contextNote') and i == 1:
            out['contextNote'] = row['contextNote']
        return out

    if marks and marks == list(range(0, marks[-1] + 1)) and marks[-1] < total and total % marks[-1] == 0:
        k = total // marks[-1]
        for head in ELEMENT_HEADS:
            parts = head.split(text)
            if len(parts) >= k and len(parts) - k <= 1:
                elements = parts[-k:]
                if len(parts) > k:
                    elements[0] = f'{parts[0]} {elements[0]}'
                return [stepped(i, element, marks[-1], marks) for i, element in enumerate(elements, start=1)]
        return [stepped(1, text, total, list(range(0, total + 1)))]
    if marks == list(range(0, total + 1)):
        return [stepped(1, text, total, marks)]
    for prices in PER_ITEM_PRICES:
        m = prices.search(notes)
        if m and int(m.group(1)) + int(m.group(2)) == total:
            return [stepped(1, text, total, [0, int(m.group(1)), total])]
    return None


def derive_unpriced_parts(P, S):
    """Price a documents part the scheme answers but prints no marks for.

    2011 Higher Early Modern Q3(b) answers Spenser "as a poet" and "as a
    colonist", "Mark each 0-5 according to quality", and prints no total; the
    paper prices Q3 at (20) and the scheme prices Q3(a) at "max 10M". The part
    takes what the paper's question total leaves, as an unanswered part does
    (unanswered_card): only when it is the question's one unpriced part and
    every other part is priced. Returns what was derived, for the report."""
    out = []
    for q in sorted({a.key[1] for a in S.asks if a.key[0] == '1' and a.key[2]}):
        parts = [a for a in S.asks if a.key[0] == '1' and a.key[1] == q and a.key[2]]
        unpriced = [a for a in parts if a.total is None]
        printed = P.marks.get(('1', q, None, None))
        if len(unpriced) != 1 or printed is None:
            continue
        siblings = sum(a.total for a in parts if a.total is not None)
        if not 0 < printed - siblings <= printed:
            continue
        ask = unpriced[0]
        ask.total = printed - siblings
        ask.notation = f'{ask.total}M'
        ask.derived = (printed, siblings)
        out.append(f'Section 1 Q{q}({ask.key[2]}): paper {printed} - scheme {siblings} '
                   f'= {ask.total} for the part the scheme answers unpriced')
    return out


def split_card(P, year, level, field, key, ask, section, topic_id, ref):
    """A part the scheme prices component by component, answering each: one
    row per component at its printed marks (hist_scheme
    `_answered_split`). A component answered under its own line keeps that
    line, price and all, as the row's note."""
    question = P.asks[key]
    rows = []
    for i, (label, point, note) in enumerate(ask.points, start=1):
        row = {'id': f'r-{i}', 'kind': 'point', 'verbatim': point,
               'marks': ask.components[i - 1][1]}
        steps = ask.steps.get(i - 1)
        if steps:
            # A component marked on its own printed scale (2012 Ordinary Q3(a)).
            row['kind'] = 'criterion'
            row['permittedMarks'] = steps
        if note:
            row['contextNote'] = note
        note_unprinted(row)
        rows.append(row)
    card = {
        'id': card_id(year, level, field, key, P.sitting),
        'subjectId': 'history',
        'level': LEVEL_WORD[level],
        'year': year,
        'section': section,
        'topicId': topic_id,
        'conceptId': concept_for(question),
        'questionRef': ref,
        'questionText': question,
        'tariffModel': {'kind': 'fixed'},
        'totalMarks': ask.total,
        'rows': rows,
        'notes': (f'{FIELDS[field]} field of study. The scheme prints '
                  f'{ask.notation!r} for this ask: each component at its '
                  f'printed marks.'),
    }
    unit = key[0]
    stem = f'Case study: {P.case_title}' if unit == '1' and P.case_title else P.stems.get(unit)
    if stem and len(stem) >= 20:
        card['stem'] = stem
    if unit == '1':
        card['sourceMaterial'] = source_material(
            P, year, level, field, '1', P.document_pages, 'The documents', 'OFFICIAL DOCUMENTS')
    else:
        # A Part A answer priced component by component (2016 Ordinary A4).
        card['sourceMaterial'] = source_material(
            P, year, level, field, unit, unit_source_pages(P, unit), 'The extract', 'OFFICIAL EXTRACT')
    return card


# Printed asks the scheme prints no answer for at all, keyed (year, level,
# field, key): the note shown under the row, saying what the scheme prints
# instead. Every printed ask gets a card (Alex, 2026-10-28): its one row is
# UNPRINTED_ANSWER, worth what the paper's printed question total leaves once
# the scheme's own prices for the question's other parts are taken off.
UNPRINTED_ANSWER = 'The scheme prints no answer for this part.'
SCHEME_UNANSWERED = {
    (2015, 'ol', 'em', ('1', 3, 'a', None)): (
        'Document A describes Hugh O’Neill’s preparations. The only answer printed under (a) '
        'describes the King’s proclamation in document B, which the paper asks about in (b).'),
}


def document_scale(card, scheme):
    """Keep the scale following an early documents answer, including any one-document ceiling."""
    uid = card['id']
    if uid == 'hist-2015-ol-em-s1-q3b':
        # The proclamation is B in the paper. Keep the scheme's conflicting letter in its
        # own words and flag it at the answer, including the scale on the last line.
        row, last = card['rows'][0], card['rows'][-1]
        row['contextNote'] = 'The paper calls the proclamation document B. The scheme calls it document A and prints this answer under (a).'
        source = ' '.join(scheme.raw.split())
        start = source.index('Mark quality of answer', source.index(last['verbatim']))
        last['contextNote'] = scale_lines(source[start:source.index('Max = 10M', start)].strip())
    elif re.fullmatch(r'hist-(?:2010-(?:hl|ol)-em-s1-q[23][ab]|2011-hl-em-s1-q3a|'
                      r'2011-ol-em-s1-q(?:2[ab]|3a))', uid):
        row, = card['rows']
        source = ' '.join(scheme.raw.split())
        # The same two-word opening can also occur in another question.
        scale, = re.findall(re.escape(row['verbatim']) + r' ((?:Comment on each document\. )?'
                            r'Mark (?:each|quality) [^=]+?Excellent = [^=]+?Very good = [^=]+?'
                            r'Good = [^=]+?Fair = [^=]+?Weak = 0-[12] mk'
                            r'(?: Answer referring to one document only = 5M max)?) 10M', source)
        row['contextNote'] = scale_lines(scale)


def scale_lines(scale):
    return re.sub(r' (?=Excellent =|Very good =|Good =|Fair =|Weak =|Answer referring to|'
                  r'Answer to be marked)', '\n', scale)


def unanswered_card(P, S, year, level, field, key, section, ref, note):
    """A card for a printed ask the scheme leaves unanswered, or the reason it cannot be made."""
    question_total = P.marks.get(('1', key[1], None, None)) if key[0] == '1' else None
    siblings = [a.total for a in S.asks if a.key[0] == key[0] and a.key[1] == key[1] and a.key != key]
    if question_total is None or not siblings or any(t is None for t in siblings):
        return 'the part an unanswered ask leaves cannot be priced from the paper'
    marks = question_total - sum(siblings)
    if marks <= 0:
        return 'the part an unanswered ask leaves cannot be priced from the paper'
    topic_section, topic = P.case_study
    question = P.asks[key]
    card = {
        'id': card_id(year, level, field, key, P.sitting),
        'subjectId': 'history',
        'level': LEVEL_WORD[level],
        'year': year,
        'section': section,
        'topicId': topic_for(field, topic_section, topic),
        'conceptId': concept_for(question),
        'questionRef': ref,
        'questionText': question,
        'tariffModel': {'kind': 'fixed'},
        'totalMarks': marks,
        'rows': [{'id': 'r-1', 'kind': 'criterion', 'verbatim': UNPRINTED_ANSWER,
                  'marks': marks, 'unprinted': True, 'contextNote': note}],
        'notes': (f'{FIELDS[field]} field of study. The paper prices question {key[1]} '
                  f'at ({question_total}) and the scheme prices its other part at '
                  f'{sum(siblings)}M, so this part is worth {marks}; the scheme prints no '
                  f'answer for it.'),
    }
    if P.case_title:
        card['stem'] = f'Case study: {P.case_title}'
    card['sourceMaterial'] = source_material(
        P, year, level, field, '1', P.document_pages, 'The documents', 'OFFICIAL DOCUMENTS')
    return card


def tariff_only_card(P, year, level, field, key, ask, section, topic_id, ref):
    """A point card for a part priced by its split alone, or the reason it cannot be made."""
    evidence = ask.evidence
    ceiling = TARIFF_CEILING.search(evidence)
    parts = [(name.strip(), int(m)) for name, m in PRICED_COMPONENT.findall(evidence)
             if not name.strip().lower().startswith('max')]
    if not ceiling or not parts or sum(m for _n, m in parts) != int(ceiling.group(1)):
        return "the part's printed split does not add up to its ceiling"
    question = P.asks[key]
    card = {
        'id': card_id(year, level, field, key, P.sitting),
        'subjectId': 'history',
        'level': LEVEL_WORD[level],
        'year': year,
        'section': section,
        'topicId': topic_id,
        'conceptId': concept_for(question),
        'questionRef': ref,
        'questionText': question,
        'tariffModel': {'kind': 'fixed'},
        'totalMarks': int(ceiling.group(1)),
        'rows': [{'id': f'r-{i}', 'kind': 'criterion', 'verbatim': name, 'marks': marks,
                  'contextNote': NO_PRINTED_ANSWER}
                 for i, (name, marks) in enumerate(parts, start=1)],
        'notes': (f'{FIELDS[field]} field of study. The scheme prints '
                  f'{evidence!r} for this ask: a price for each component and no answer.'),
    }
    if P.case_title:
        card['stem'] = f'Case study: {P.case_title}'
    card['sourceMaterial'] = source_material(
        P, year, level, field, '1', P.document_pages, 'The documents', 'OFFICIAL DOCUMENTS')
    return card


def build():
    cards = []
    exclusions = []
    refused = collections.Counter()
    examples = collections.defaultdict(list)
    title_pairs = []
    title_variants = []
    tariff_checks = {'agree': 0, 'disagree': []}
    extra_topic_checks = []

    def refuse(reason, ref):
        refused[reason] += 1
        examples[reason].append(ref)

    for year, level, field, sitting in sittings_to_card():
        if True:
            if True:
                P = HistPaper(year, level, field, sitting)
                S = HistScheme(year, level, field, sitting)
                derived = derive_unpriced_parts(P, S)
                for d in derived:
                    tariff_checks.setdefault('derived', []).append(f'{year} {level} {field} {d}')

                # --- Law 4, join one: the topic title, on both documents.
                scheme_titles = [(u, bag(t))
                                 for u, t in S.topic_titles.items()
                                 if (year, level, field, u) not in SCHEME_TITLE_MISPRINTS]
                for unit, title in sorted(P.topic_titles.items()):
                    misprint = SCHEME_TITLE_MISPRINTS.get((year, level, field, unit))
                    if misprint:
                        printed, word = misprint
                        own_text = ' '.join(v for k, v in P.asks.items()
                                    if k[0] == unit or k[0].startswith(f'{unit} '))
                        scheme_asks = [a for a in S.asks
                                       if a.key[0] == unit or a.key[0].startswith(f'{unit} ')]
                        answers = ' '.join([p for a in scheme_asks for _l, p, _n in a.points]
                                           + [a.note or '' for a in scheme_asks])
                        if S.topic_titles.get(unit) != printed or word not in own_text or word not in answers:
                            refuse('a recorded scheme title misprint no longer reads as recorded',
                                   f'{year} {level} {field} {unit}')
                        continue
                    cue = bag(title)
                    ranked = sorted(((score(cue, sb), u)
                                     for u, sb in scheme_titles),
                                    key=lambda t: t[0], reverse=True)
                    best, best_unit = ranked[0] if ranked else (0.0, None)
                    own = next((s for s, u in ranked if u == unit), 0.0)
                    where = f'{year} {level} {field} {unit}'
                    if best_unit != unit or own < TITLE_FLOOR:
                        refuse('the scheme topic title matches another topic '
                               'better than its own',
                               f'{where} (own {own:.2f}, best {best:.2f})')
                        continue
                    title_pairs.append((where, own))
                    if (re.sub(r'[^a-z0-9]+', '', title.lower())
                            != re.sub(r'[^a-z0-9]+', '',
                                      S.topic_titles[unit].lower())):
                        title_variants.append(
                            f'{where}: paper {title!r}, '
                            f'scheme {S.topic_titles[unit]!r}')

                # --- the extra Part A files under the DBQ's own topic.
                if 'Extra A' in {k[0] for k in P.asks}:
                    extra_topic_checks.append(
                        (f'{year} {level} {field}', P.case_study))

                # --- Law 4, join two: the tariff, unit by unit.
                for unit, printed in sorted(P.unit_marks.items()):
                    section, topic, part = unit_parts(unit)
                    if part == 'A':
                        priced = sum(a.total or 0 for a in S.asks
                                     if a.key[0] == unit and a.total)
                    else:
                        ask = S.by_key.get((unit, None, None, None))
                        priced = ask.total if ask else None
                    if priced == printed:
                        tariff_checks['agree'] += 1
                    else:
                        tariff_checks['disagree'].append(
                            f'{year} {level} {field} {unit}: paper {printed}, '
                            f'scheme {priced}')
                for q, printed in sorted(
                        (k[1], v) for k, v in P.marks.items() if k[0] == '1'):
                    priced = sum(a.total or 0 for a in S.asks
                                 if a.key[0] == '1' and a.key[1] == q)
                    unanswered = [k for k in SCHEME_UNANSWERED
                                  if k[:3] == (year, level, field) and k[3][0] == '1' and k[3][1] == q]
                    if priced == printed:
                        tariff_checks['agree'] += 1
                    elif unanswered and priced < printed:
                        # The scheme leaves a part unanswered and unpriced; the
                        # part takes what the paper's total leaves (unanswered_card).
                        tariff_checks.setdefault('derived', []).append(
                            f'{year} {level} {field} Section 1 Q{q}: paper {printed}, scheme {priced} '
                            f'+ {printed - priced} for unanswered {", ".join(str(k[3]) for k in unanswered)}')
                    else:
                        tariff_checks['disagree'].append(
                            f'{year} {level} {field} Section 1 Q{q}: '
                            f'paper {printed}, scheme {priced}')
                for key, printed in sorted(
                        ((k, v) for k, v in P.marks.items()
                         if k[0] != '1' and k[1] is not None),
                        key=lambda kv: str(kv[0])):
                    ask = S.by_key.get(key)
                    priced = ask.total if ask else None
                    if priced == printed:
                        tariff_checks['agree'] += 1
                    else:
                        tariff_checks['disagree'].append(
                            f'{year} {level} {field} {key}: paper {printed}, '
                            f'scheme {priced}')

                # --- one card, or one exclusion, per printed ask.
                for key in sorted(P.asks, key=lambda k: tuple(str(x) for x in k)):
                    ref = question_ref(year, level, field, key, sitting)
                    unit = key[0]
                    section, topic, part = unit_parts(unit)
                    ask = S.by_key.get(key)
                    if ask is None and (year, level, field, key) in SCHEME_UNANSWERED:
                        made = unanswered_card(P, S, year, level, field, key, section, ref,
                                               SCHEME_UNANSWERED[(year, level, field, key)])
                        if isinstance(made, str):
                            refuse(made, ref)
                        else:
                            cards.append(made)
                        continue
                    if ask is None:
                        refuse('the scheme prices no ask at this address', ref)
                        continue

                    # The card's `section` is the paper's own section; the
                    # TOPIC it files under is a separate question. Section 1
                    # prints its case study's topic under its head, and the
                    # extra Part A of 2023-2025 Ordinary restores the topic the
                    # documents question took out of Sections 2 and 3 — so both
                    # take their topic from the documents question, while only
                    # the extra unit belongs to that topic's own section.
                    if unit in ('1', 'Extra A'):
                        if not P.case_study:
                            refuse('the ask sits under no syllabus topic', ref)
                            continue
                        topic_section, topic = P.case_study
                        section = '1' if unit == '1' else topic_section
                    else:
                        topic_section = section
                    if section is None or topic is None:
                        refuse('the ask sits under no syllabus topic', ref)
                        continue
                    topic_id = topic_for(field, topic_section, topic)
                    if not topic_id:
                        refuse('the ask sits under no syllabus topic', ref)
                        continue

                    if ask.kind == 'banded' and ((year, level, field) in ESSAY_PAPERS
                                                 or sitting == DEFERRED):
                        # An essay is priced whole on its unit; a lettered
                        # documents part priced by its split alone is not.
                        if key[2]:
                            made = tariff_only_card(P, year, level, field, key, ask,
                                                    section, topic_id, ref)
                        else:
                            made = essay_card(P, S, year, level, field, key, ask,
                                              section, topic_id, ref)
                        if isinstance(made, str):
                            refuse(made, ref)
                        else:
                            cards.append(made)
                        continue
                    if ask.kind == 'banded':
                        exclusions.append({
                            'ref': ref,
                            'reason': ('the scheme prints a marking ceiling '
                                       'for this ask and no answer content'),
                            'schemeEvidence': ask.evidence,
                        })
                        continue

                    if ask.kind == 'split':
                        cards.append(split_card(P, year, level, field, key, ask,
                                                section, topic_id, ref))
                        continue

                    points = [(lab, p, n) for lab, p, n in ask.points
                              if not GRID_WORDS.search(p)]
                    if len(points) != len(ask.points):
                        refuse('a marking point carried band-grid wording', ref)
                        continue
                    if not points:
                        refuse('the scheme states no marking points for this '
                               'ask', ref)
                        continue
                    if ask.total is None:
                        refuse('the scheme prints no tariff for this ask', ref)
                        continue

                    question = P.asks[key]
                    open_list = bool(OPEN_LIST.search(' '.join(ask.notes)))
                    rows = []
                    single = len(points) == 1
                    for i, (label, point, note) in enumerate(points, start=1):
                        row = {
                            'id': f'r-{i}', 'kind': 'point',
                            'verbatim': point,
                            # A one-line answer carries the ask's own printed
                            # marks. A listed answer does not: the scheme
                            # prices the ask and divides nothing.
                            'marks': ask.total if single else None,
                        }
                        if open_list and not single:
                            row['openList'] = True
                        notes = [x for x in (label, note) if x]
                        if notes:
                            row['contextNote'] = ' — '.join(notes)
                        rows.append(row)

                    grid_marks = scale_marks(ask.notes)
                    # A grid printed per element ("Each document to be marked as
                    # follows:" / "Excellent = 5 mks ... Weak = 0-1 mk 10M") covers
                    # the part's whole tariff, every mark of it, element by element.
                    if (grid_marks and grid_marks == list(range(0, grid_marks[-1] + 1))
                            and ask.total and ask.total % grid_marks[-1] == 0):
                        grid_marks = list(range(0, ask.total + 1))
                    if (single and key[0] == '1' and key[2] and DIRECTION_ONLY.match(rows[0]['verbatim'])
                            and grid_marks == list(range(0, (ask.total or 0) + 1))):
                        # The scheme restates the task and marks it on its band
                        # grid, printing no answer: "Yes or No?" / "Mark quality
                        # of answer on its merits." / "Excellent = 9-10 mks ...
                        # Weak = 0-2 mk 10M" (2010-2011 Ordinary). The row is
                        # the printed direction, stepped at every mark the grid
                        # prints.
                        rows[0] = {'id': 'r-1', 'kind': 'criterion', 'verbatim': rows[0]['verbatim'],
                                   'marks': ask.total, 'permittedMarks': grid_marks,
                                   'contextNote': NO_PRINTED_ANSWER}
                    elif (single and key[0] == '1' and key[2] and rows[0]['kind'] == 'point'
                            and (ask.total or 0) >= 10):
                        stepped = step_at_printed_scale(rows[0], ask)
                        if stepped:
                            rows[:] = stepped
                    if ask.stance and rows[0]['verbatim'].startswith(ask.stance + ' '):
                        # The verdict printed unstopped over its first reason
                        # ("Document A or B or both" / "Document A states ...")
                        # keeps its own line, so the two never read as one
                        # sentence (hist_scheme._stance).
                        rows[0]['verbatim'] = f"{ask.stance}\n{rows[0]['verbatim'][len(ask.stance) + 1:]}"
                    partials = [(alt, n) for alt, n in getattr(ask, 'partials', [])
                                if 0 < n < (ask.total or 0)]
                    if single and len(partials) == 1:
                        # The scheme's lower-priced alternative ("Germanic cross
                        # = 4M" under "Swastika 8M") is a step on the one row,
                        # as a printed partial ("ribbons = 3m") already is.
                        alt, n = partials[0]
                        rows[0] = {'id': 'r-1', 'kind': 'criterion', 'verbatim': rows[0]['verbatim'],
                                   'marks': ask.total, 'permittedMarks': [0, n, ask.total],
                                   'contextNote': ' — '.join(x for x in (rows[0].get('contextNote'),
                                                                         *(ask.partial_lines or [f'{alt} = {n}M'])) if x)}
                    card = {
                        'id': card_id(year, level, field, key, P.sitting),
                        'subjectId': 'history',
                        'level': LEVEL_WORD[level],
                        'year': year,
                        'section': section,
                        'topicId': topic_id,
                        'conceptId': concept_for(question),
                        'questionRef': ref,
                        'questionText': question,
                        'tariffModel': ({'kind': 'fixed'} if single
                                        else {'kind': 'questionTotal'}),
                        'totalMarks': ask.total,
                        'rows': rows,
                        'notes': (
                            f'{FIELDS[field]} field of study. The scheme '
                            f'prints {ask.notation!r} for this ask'
                            + ('.' if single else
                               ' and divides it between no marking point, so '
                               'the rows carry no marks of their own.')),
                    }
                    if getattr(ask, 'derived', None):
                        printed, siblings = ask.derived
                        card['notes'] = (
                            f'{FIELDS[field]} field of study. The paper prices question {key[1]} '
                            f'at ({printed}) and the scheme prices its other part at {siblings}M, '
                            f'so this part is worth {ask.total}; the scheme prints its answer '
                            f'and no marks for it'
                            + ('.' if single else
                               ', and divides it between no marking point, so '
                               'the rows carry no marks of their own.'))
                    stem = P.stems.get(unit)
                    if unit == '1' and P.case_title:
                        stem = f'Case study: {P.case_title}'
                    if stem and len(stem) >= 20:
                        card['stem'] = stem
                    if unit in P.tables:
                        # A unit set on a printed chart: the stem is its
                        # instruction alone, and the chart itself, cropped
                        # from the page (hist_figures), stands beside it.
                        card['questionFigureKey'] = figure_key(year, level, field, unit)
                        card['questionFigureIncludesPrompt'] = False
                    pages = (P.document_pages if unit == '1'
                             else unit_source_pages(P, unit))
                    card['sourceMaterial'] = source_material(
                        P, year, level, field, unit, pages,
                        'The documents' if unit == '1' else 'The extract',
                        'OFFICIAL DOCUMENTS' if unit == '1'
                        else 'OFFICIAL EXTRACT')
                    # The marks the SEC prints inside a Part A line ("Sods
                    # (3M) and saplings (3M)") are rows, not one claim
                    # (hist_rows.py).
                    card = step_counted(split_priced(card))
                    # A row that is the scheme pricing an answer it does not
                    # print ("ONE valid reason", "ONE decision of the Synod of
                    # Thurles") says so, in the bank's fixed words
                    # (note_unprinted), and a run-on document point keeps its
                    # own line (document_lines).
                    for row in card['rows']:
                        note_unprinted(row)
                        if row['kind'] != 'anyN':
                            row['verbatim'] = document_lines(row['verbatim'])
                    printed_lines(card)
                    document_scale(card, S)
                    cards.append(card)
    return (cards, exclusions, refused, examples, title_pairs, tariff_checks,
            extra_topic_checks, title_variants)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--report', action='store_true')
    ap.add_argument('--exclusions', action='store_true',
                    help='rewrite exclusions/history.json from the schemes')
    ap.add_argument('--all', action='store_true')
    args = ap.parse_args()
    (cards, exclusions, refused, examples, title_pairs, tariffs,
     extras, title_variants) = build()

    if args.exclusions:
        os.makedirs(os.path.dirname(EXCLUSIONS), exist_ok=True)
        with open(EXCLUSIONS, 'w', encoding='utf-8') as fh:
            json.dump(exclusions, fh, ensure_ascii=False, indent=1)
            fh.write('\n')
        print(f'{len(exclusions)} exclusion(s) written to {EXCLUSIONS}',
              file=sys.stderr)
        return 0

    if args.report:
        from paper_census import census_subject
        census = census_subject('history')
        total = sum(p['leafCount'] for p in census['papers'])
        accounted = len(cards) + len(exclusions)
        print(f'{len(cards)} card(s) + {len(exclusions)} exclusion(s) = '
              f'{accounted} of {total} paper asks '
              f'({100 * accounted / total:.1f}%)')
        points = [c for c in cards if c.get('kind') != 'rubric']
        rows = sum(len(c['rows']) for c in points)
        fixed = sum(1 for c in points if c['tariffModel']['kind'] == 'fixed')
        print(f'{rows} marking rows; {fixed} fixed-tariff card(s), '
              f'{len(points) - fixed} questionTotal; '
              f'{len(cards) - len(points)} essay rubric card(s)')
        worst = min(title_pairs, key=lambda t: t[1]) if title_pairs else None
        print(f'topic-title pairing: {len(title_pairs)} pairs, weakest '
              f'{worst[0]} at {worst[1]:.2f}' if worst else 'no pairs')
        print(f'topic titles printed differently on the two documents: '
              f'{len(title_variants)}')
        for v in title_variants[:40 if args.all else 4]:
            print(f'   VARIANT {v}')
        print(f'paper/scheme tariff agreement: {tariffs["agree"]} agree, '
              f'{len(tariffs["disagree"])} disagree')
        for d in tariffs['disagree'][:20]:
            print(f'   DISAGREE {d}')
        for d in tariffs.get('derived', []):
            print(f'   DERIVED {d}')
        print(f'extra Part A units: {len(extras)}, each filed under its '
              f"paper's own documents-question topic")
        for where, case in extras:
            print(f'   {where}: Section {case[0]} Topic {case[1]}')
        by_topic = collections.Counter(c['topicId'] for c in cards)
        for tid, n in sorted(by_topic.items()):
            print(f'   {tid:16} {n}')
        for reason, n in refused.most_common():
            print(f'   {n:4} REFUSED  {reason}')
            for e in examples[reason][:200 if args.all else 3]:
                print(f'             {e}')
        return 0

    json.dump(cards, sys.stdout, ensure_ascii=False, indent=1)
    return 0


if __name__ == '__main__':
    sys.exit(main())

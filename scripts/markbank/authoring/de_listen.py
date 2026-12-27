#!/usr/bin/env python3
"""German listening: the Listening Comprehension Test as Mark Bank cards.

    python3 scripts/markbank/authoring/de_listen.py 2026 hl     # read one sitting

A German sitting is two booklets, and the listening one is answered from the
SEC's own recording (data/germanAudio.json, one file a year for both levels,
pinned by size, duration and hash). Each printed listening ask is a card:

  * its QUESTION is the booklet's English column (de_paper.aural_ask_lines),
    with a tick-box ask's printed choices kept as its choices;
  * its MARKING ROWS are the scheme's, read here, paired with the paper on the
    printed address both state (part, question, roman) — the census's key;
  * its SOURCE is the booklet page it is printed on, resolved by build-deck.mjs
    as the sitting's "Aural Paper", and its audio the year's recording.

WHY A READER OF ITS OWN
-----------------------
de_scheme.py reads the reading comprehensions, whose schemes number their
answers under a reprinted question. The listening scheme prints shapes the
reading one never does, and every one of them is a tariff:

  * the phone note: "Anruf von: (Alexander) K – A – I – S – E – R (2 marks)
    All or nothing", "Grund des Anrufs:" over a priced answer, "AND", and
    "(Any two: 2 x 1 mark)" over a lettered list — fields of a form, each
    priced on its own line;
  * a priced answer ahead of a menu: "(a) Event: biggest sailing event in the
    world (1)" then "(Any other two: 2 x 1 mark)" over (b)-(e);
  * an answer priced in components: "21st (1) to 29th (1) June (2 marks)";
  * an answer marked down letter by letter: "Deduct 1 mark for each
    incorrect/missing letter:" over "Name: S – T – E – I – N – E – R (4 marks)";
  * a rate printed only on the head: "1. (8 marks: 6, 2 marks)" over two
    unnumbered answers.

Every row's words are the scheme's; the only words this writes are the row
headings the bank already uses ("The answers the scheme accepts in full") and
the language note. Rows that do not add up to the printed tariff are refused
with the reason, never rounded.
"""
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
sys.path.insert(0, HERE)

from de_paper import DePaper                                     # noqa: E402
from de_scheme import (DeScheme, UNIT_LISTEN, LISTEN_PART, TRANSCRIPT,   # noqa: E402
                       PART_NAMES, read_rate, head_total, UNIT_LV, UNIT_AG, UNIT_AT,
                       UNIT_SP, _number)

AUDIO = os.path.join(ROOT, 'data', 'germanAudio.json')
MAX_OPTIONS = 16

Q_HEAD = re.compile(r'^(\d{1,2})\s*\.\s*(\(?\s*\d{1,3}\s*marks?\b.*)$', re.I)
Q_ROMAN_HEAD = re.compile(r'^(\d{1,2})\s*\.\s*(\(\s*i\s*\)\s*\(\s*\d{1,3}\s*marks?\b.*)$', re.I)
R_HEAD = re.compile(r'^\(\s*(i{1,3}|iv|vi{0,3}|v)\s*\)\s*(.*)$', re.I)
ROMANS = ('i', 'ii', 'iii', 'iv', 'v', 'vi')
PAGE = re.compile(r'^(?:##\s*Page\s*\d+\s*$|\d{1,3}\s*$)')

# An examiner's instruction, never an answer. One ending in a colon governs
# the row beneath it ("All or nothing:", "Deduct 1 mark for each
# incorrect/missing letter:").
NOTE = re.compile(
    r'^\(?\s*(?:Where answers|Answers in|Deduct\b|Allow\b|Accept\b|N\.?\s?B\b|'
    r'Note\b|Any (?:two|three|four); no marks|No marks for\b|Evidence|Penalise|Do not\b|'
    r'Ignore\b|All or nothing\b|\[?All or nothing\]?)', re.I)
ALL_OR_NOTHING = re.compile(r'^\[?\s*All or nothing\s*\]?\s*:?.*$', re.I)
# A priced alternative printed under an answer: "allow: in summer (1 mark only)".
ALLOW_ONLY = re.compile(r'^allow:?\s*(.+?)\s*\((\d)\s*marks?\s*only\)\s*$', re.I)
DEDUCT_EACH = re.compile(r'\bDeduct\s+(\d)\s+marks?\s+for\s+each\b', re.I)
CONNECTOR = re.compile(r'^(?:AND|PLUS|UND)\s*:?$', re.I)
TICK = re.compile(r'^Tick\b|^\(?Tick\b', re.I)
TICK_LINE = re.compile(r'Tick\s*\(✓\)\s*the correct (?:box|answer)\.?\s*(?:Tick one box only\.?)?\s*', re.I)

# A form field or a named half of an ask, with or without its answer on the
# line: "Anruf von: …", "Grund des Anrufs:", "Der Anrufer:", "How many
# countries: 185 (1)", "Day: Saturday/20th January (3 marks)". At most four
# words, the first capitalised, no digit.
# (2011 Higher heads a field "Der/die Anrufer/in:".)
LABEL = re.compile(r'^([A-ZÄÖÜ][A-Za-zÄÖÜäöüß’\'/]*(?:\s+[A-Za-zÄÖÜäöüß’\'/]+){0,3})\s*:\s*(.*)$')
LABEL_ALONE = re.compile(r'^(Der Anrufer|Die Anruferin|Problem|Grund des Anrufs|'
                         r'Why|What|How|Where|When|Who)\s*[?:]?\s*$')

# A list marker at the head of an answer line.
# (2010 and 2014 print the bullet as an "x": "x erhält innerhalb einer Stunde
# einen Rückruf. (2)".)
# (Or a number: "x 5 49 83 16", 2010 Ordinary.)
MARKER = re.compile(r'^(?:\(\s*([a-z])\s*\)|([•▪◦\-–*]|x(?=\s+[a-zäöü\d]))|(\d{1,2})\s*\.(?!\d))\s*(.*)$')
# A price at the end of an answer: "(2 marks)", "(1)", "(2 marks)" followed by
# an examiner's remark ("All or nothing", "– all or nothing", "(Are healthier
# = 0)", "[All or nothing]") that is kept as the row's note.
PRICE = re.compile(r'\(\s*(\d{1,2})\s*(?:marks?)?\s*\)')
TRAIL = re.compile(r'^(.*?)\s*\(\s*(\d{1,2})\s*(?:marks?)?\s*\)\s*'
                   r'((?:[–\-]\s*)?(?:\[?\s*All or nothing\s*\]?|\(\s*All or nothing\s*\)|\(.*=\s*0\s*\)|'
                   r'\([^()]*=\s*[1-9]\s*(?:marks?)?\)|'
                   r'N\.?\s?B\b.*|Allow\b.*|\(.*\b(?:only|needed|required)\)))?\s*$', re.I)
BRACKET_NOTE = re.compile(r'\s*\[\s*All or nothing\s*\]\s*', re.I)
ENDS_PRICED = re.compile(r'\(\s*\d{1,2}\s*(?:marks?)?\s*\)\s*\.?$', re.I)


# ----------------------------------------------------------------- tariffs --
def _term(seg):
    """What one printed term of a split is worth: "2 x 2 marks" 4, "3, 1" 4,
    "1 + 3x1 marks" 4, "4 marks (1, 1 mark, 2 marks)" 4."""
    s = ' '.join((seg or '').split()).strip(' :;,.()')
    m = re.match(r'^(\d{1,3})\s*marks?\s*(?:[(:.]|$)', s, re.I)
    if m:
        return int(m.group(1))
    # "= 3 (1 + (2x1)" (2011 Higher): the total, then its split in brackets.
    # (Or "= 6 marks: 3, 3 marks", 2010 Ordinary: the total, then its split
    # after a colon.)
    m = re.match(r'^=\s*(\d{1,3})\s*(?:marks?)?\s*[(:]', s, re.I)
    if m:
        return int(m.group(1))
    # "12 marks 6, 6 marks" (2013 Ordinary): the total, then its split.
    m = re.match(r'^(\d{1,3})\s*marks?\s+(\d{1,2}(?:\s*,\s*\d{1,2})+)\s*marks?$', s, re.I)
    if m and sum(int(n) for n in re.findall(r'\d{1,2}', m.group(2))) == int(m.group(1)):
        return int(m.group(1))
    s = re.sub(r'^Any\s+(?:other\s+)?\w+\s*:?\s*', '', s, flags=re.I)
    total = 0
    found = False
    for part in re.split(r'[+,]', s):
        t = re.search(r'(\d{1,2})\s*[x×]\s*(\d{1,2})', part)
        if t:
            total += int(t.group(1)) * int(t.group(2))
            found = True
            continue
        n = re.search(r'\d{1,3}', part)
        if n:
            total += int(n.group(0))
            found = True
    return total if found else None


def _steps(seg):
    """The per-answer marks one printed rate names, in printed order, or None.
    "(Any two: 2 x 2 marks)" [2, 2]; "Any TWO details: 4 marks: 3, 1" [3, 1];
    "Any two (2 x 1 mark):" [1, 1]; "6, 2 marks" [6, 2]."""
    s = ' '.join((seg or '').split()).strip()
    s = s.rstrip(':').strip()
    while s.startswith('(') and s.endswith(')') and s.count('(') == s.count(')'):
        s = s[1:-1].strip()
    s = re.sub(r'^(Any\s+(?:other\s+)?\w+(?:\s+details?)?)\s*\((.*)\)\s*:?$', r'\1: \2', s, flags=re.I)
    s = re.sub(r'^Any\s+other\s+', 'Any ', s, flags=re.I)
    # "Any one other detail: 2 marks" (deferred 2022 Higher) after an answer
    # the ask requires: "other" counts nothing.
    s = re.sub(r'^(Any\s+\w+)\s+other\s+(?=\w+\s*:)', r'\1 ', s, flags=re.I)
    # "Any one reaction: 3 marks" (2021 Ordinary): the noun names what is
    # counted, as "details" does.
    s = re.sub(r'^(Any\s+\w+)\s+(?!details?\b|examples?\b|points?\b|of\b)[A-Za-z]+(?=\s*:)', r'\1', s, flags=re.I)
    got, _cnt = read_rate(s)
    if got is not None:
        return got
    # "Any THREE of the following details: 1 mark each" (2010 Ordinary).
    each = re.fullmatch(r'Any\s+(\w+)\b[^:]*:\s*(\d{1,2})\s*marks?\s+each', s, re.I)
    if each and _number(each.group(1)):
        return [int(each.group(2))] * _number(each.group(1))
    m = re.match(r'^(?:\d{1,3}\s*marks?\s*[:.;]?\s*)?(\d{1,2}(?:\s*,\s*\d{1,2})+)\s*(?:marks?)?$', s, re.I)
    if m:
        return [int(n) for n in re.findall(r'\d{1,2}', m.group(1))]
    return None


def rate_line(s):
    """(steps, remark) where the line is a rate, else (None, None). The SEC
    sets a remark beside the rate — "(Any two: 2 x 2 marks) Allow apt German
    quotation.", "(Any two: 2 x 1 mark) (Plurals needed)" — kept as a note."""
    s = ' '.join(s.split())
    if not re.search(r'\bmarks?\b|\bAny\b|[x×]\s*\d', s, re.I):
        return None, None
    # "Either one of the following details: 3 marks: 2, 1" (2017 Ordinary):
    # one answer at 3, each pricing its own parts 2 and 1.
    either = re.fullmatch(r'Either one of the following details:\s*(\d{1,2})\s*marks?:\s*[\d,\s]+', s, re.I)
    if either:
        return [int(either.group(1))], None
    got = _steps(s)
    if got is not None:
        return got, None
    # "Any one: 6 marks: 4, 2" (2013-2014 Ordinary): ONE answer, its own
    # components priced 4 and 2 ("During the breaks (4) use the Internet.
    # (2)"). The split is inside the answer, not a count of answers.
    one = re.fullmatch(r'\(?Any\s+one\b[^:()]*:\s*(\d{1,2})\s*marks?\s*[:;]\s*(\d{1,2}(?:\s*,\s*\d{1,2})+)\)?', s, re.I)
    if one and sum(int(n) for n in re.findall(r'\d{1,2}', one.group(2))) == int(one.group(1)):
        return [int(one.group(1))], None
    inner = s[1:-1].strip() if s.startswith('(') and s.endswith(')') else s
    # "(Any two. Allow apt German quotation: 2 x 2 marks)" (2023 Higher): the
    # remark sits between the claim count and its rate.
    m = re.match(r'^(Any\s+\w+)\s*\.\s*(.+?)\s*:\s*(\d.*\bmarks?)$', inner, re.I)
    if m:
        got = _steps(f'{m.group(1)}: {m.group(3)}')
        if got is not None:
            return got, m.group(2).strip() + '.'
    m = re.match(r'^(.*?\bmarks?)\s*\.\s+(\S.*?)\.?$', inner, re.I)
    if m:
        got = _steps(m.group(1))
        if got is not None:
            return got, m.group(2).strip() + '.'
    # (Or with a full stop after the bracket: "(Any two: 2x2 marks). Accept
    # apt German quotation:", 2013 Higher.)
    m = re.match(r'^(\((?:[^()]|\([^()]*\))*\)|Any\b[^()]*?\bmarks?\)?:?)\.?\s+(\S.*)$', s, re.I)
    if m:
        got = _steps(m.group(1))
        if got is not None:
            remark = m.group(2).strip()
            return got, (remark[:-1] + '.' if remark.endswith(':') else remark)
    # "(Any two: 2 x 3 marks: allow apt German quotation):" (2015 Higher):
    # the remark after a colon, inside the bracket.
    bare = s.rstrip(':').strip()
    bare = bare[1:-1].strip() if bare.startswith('(') and bare.endswith(')') else bare
    m = re.match(r'^(Any\b.*?\bmarks?)\s*:\s*(allow\b.*?)\.?$', bare, re.I)
    if m:
        got = _steps(m.group(1))
        if got is not None:
            return got, m.group(2)[0].upper() + m.group(2)[1:] + '.'
    return None, None


def clause_split(clause, romans):
    """({roman: total}, {roman: default steps}) from a question head's clause.

    "(7 marks: (i) 2 x 2 marks; (ii) 3 x 1 mark)" names its romans; "(6 marks:
    1 x 4 marks; 2 marks)" splits in printed order. Either is only believed
    where it accounts for every roman the paper prints.
    """
    s = clause or ''
    m = re.match(r'^\s*\(?\s*\d{1,3}\s*marks?\s*[:.;]?\s*', s, re.I)
    body = (s[m.end():] if m else s).strip()
    body = re.sub(r'\)\s*$', '', body)
    totals, steps = {}, {}
    if romans and not re.search(r'\(\s*(?:i{1,3}|iv|v)\s*\)', body, re.I):
        # The deferred 2022 scheme splits "(7 marks: (a) 1 mark (b) 6 marks)"
        # over the paper's "(i)" and "(ii)": its letters, in order, are those.
        letters = re.findall(r'\(\s*([a-h])\s*\)', body)
        if len(letters) == len(romans):
            for letter, roman in zip(letters, romans):
                body = body.replace(f'({letter})', f'({roman})', 1)
    parts = re.split(r'\(\s*(i{1,3}|iv|vi{0,3}|v)\s*\)', body, flags=re.I)
    if (len(parts) >= 3 and romans and romans[0] == 'i' and parts[1].lower() == 'ii'
            and parts[0].strip(' ,;:')):
        # "(6 marks: 1+1 mark, (ii) 2 x 2 marks)" (2023 Higher L1 Q2): the
        # split prints (ii)'s marker and not (i)'s; what comes before it
        # prices (i).
        parts = ['', 'i', parts[0]] + parts[1:]
    if len(parts) >= 3:
        for roman, seg in zip(parts[1::2], parts[2::2]):
            seg = seg.split(';')[0]
            totals[roman.lower()] = _term(seg)
            steps[roman.lower()] = _steps(seg)
    elif romans and body:
        segs = [x for x in body.split(';') if x.strip()]
        if len(segs) == len(romans):
            for roman, seg in zip(romans, segs):
                totals[roman] = _term(seg)
                steps[roman] = _steps(seg)
    if romans and (set(totals) != set(romans) or None in totals.values()):
        return {}, {}
    return totals, steps


# ------------------------------------------------------------ the scheme --
class Leaf:
    __slots__ = ('part', 'q', 'roman', 'total', 'lines', 'default', 'rule', 'line',
                 'q_total', 'q_split', 'asides')

    def __init__(self, **kw):
        for k in self.__slots__:
            setattr(self, k, kw.get(k))


def scheme_leaves(S, keys):
    """{(part, q, roman): Leaf} for the census keys, from the scheme's lines."""
    lines = S.lines
    start = next((i for i, l in enumerate(lines) if UNIT_LISTEN.match(l.strip())), None)
    if start is None:
        return {}, {}
    part = None
    questions = {}          # (part, q) -> [clause, [lines], line_no]
    rules = {}              # part -> [the part's own language rule lines]
    # "Award marks under 1(ii) and 2(ii) only if correct option is given."
    # (2010, 2011 Higher), printed under the part's head: (part, q, roman) ->
    # the line, for the asks it names.
    only_if = {}
    # The rule the scheme prints once under the test's own head, before any
    # part: "Where all answers are in German: Award half marks." (2010, 2011
    # Ordinary). A part that prints no rule of its own is under it.
    whole_test = []
    cur = None
    for i in range(start + 1, len(lines)):
        s = lines[i].strip()
        # The listening test ends at its transcript, or where the scheme
        # prints it first (2021 Ordinary) at the written paper's first unit.
        if TRANSCRIPT.match(s) or any(rx.match(s) for rx in (UNIT_LV, UNIT_AG, UNIT_AT, UNIT_SP)) \
                or re.match(r'^Teil\s+(?:Eins|Zwei|Drei|Vier)\b', s):
            # (the deferred 2022 transcript is headed "Teil Eins")
            break
        m = LISTEN_PART.match(s)
        if m:
            part = PART_NAMES[m.group(1).lower()]
            rules[part] = []
            inline = re.search(r'\((Answers? in [^)]*half marks)\)', s, re.I)
            if inline:
                rules[part].append(inline.group(1))
            cur = None
            continue
        if part is None:
            if s and not PAGE.match(s) and re.search(r'answers?\b.*\bin\b.*half marks', s, re.I):
                whole_test.append(s)
            continue
        m = Q_HEAD.match(s)
        if m:
            cur = (part, int(m.group(1)))
            questions[cur] = [m.group(2), [], i]
            continue
        # "3. (i) (6 marks: 3 x 2 marks)" (2018 Higher): the question's head
        # and its first roman's on one line; the question prints no total of
        # its own, and "(i)" opens its block with its rate.
        m = Q_ROMAN_HEAD.match(s)
        if m:
            cur = (part, int(m.group(1)))
            questions[cur] = ['', [m.group(2)], i]
            continue
        if cur is None:
            if s and not PAGE.match(s) and re.search(r'answers?\b.*\bin\b|half marks', s, re.I):
                rules[part].append(s)
            m = re.fullmatch(r'Award marks under (.+?) only if correct option is given\.?', s, re.I)
            if m:
                for q_, r_ in re.findall(r'(\d)\s*\(\s*(i{1,3}|iv|v)\s*\)', m.group(1)):
                    only_if[(part, int(q_), r_)] = s
            continue
        questions[cur][1].append(s)
    out = {}
    by_q = {}
    for p, q, r in keys:
        by_q.setdefault((p, q), []).append(r)
    for (p, q), romans in by_q.items():
        entry = questions.get((p, q))
        if entry is None:
            continue
        clause, block, line_no = entry
        romans = [r for r in romans if r]
        rule = ' '.join(rules.get(p, []) or whole_test)
        # The question head's own aside, "(5 marks: 1+2+2) (Accept apt German
        # quotation)" (2010, 2011 Higher): the scheme's, for the whole question.
        asides = re.findall(r'\((?:Accept|Allow)\b[^()]*\)', clause or '', re.I)
        if not romans:
            out[(p, q, None)] = Leaf(part=p, q=q, roman=None, total=head_total(clause),
                                     lines=block, default=_steps(clause), rule=rule,
                                     line=line_no + 1, asides=list(asides))
            continue
        totals, defaults = clause_split(clause, romans)
        heads = []
        want = list(romans)
        for i, s in enumerate(block):
            m = R_HEAD.match(s)
            if want and m and m.group(1).lower() == want[0]:
                heads.append((i, want.pop(0), m.group(2)))
        if not heads and len(romans) > 1 and romans[0] == 'i':
            # The scheme prints no "(i)" over the first ask (2024 Higher L1
            # Q1: "Wladimir Kaminer is an author. Give details …" straight
            # under the head): the first ask runs from the head to "(ii)".
            want = list(romans[1:])
            for i, s in enumerate(block):
                m = R_HEAD.match(s)
                if want and m and m.group(1).lower() == want[0]:
                    heads.append((i, want.pop(0), m.group(2)))
            if heads and not want:
                end = heads[0][0]
                # A tariff line just above "(ii)" prices (ii), not (i).
                if end > 0 and re.match(r'^\(\s*\d{1,3}\s*marks?\s*:', block[end - 1].strip(), re.I):
                    end -= 1
                heads.insert(0, (-1, 'i', ''))
                block = list(block)
            else:
                heads = []
        for n, (i, roman, rest) in enumerate(heads):
            end = heads[n + 1][0] if n + 1 < len(heads) else len(block)
            if i < 0 and end > 0 and re.match(r'^\(\s*\d{1,3}\s*marks?\s*:', block[end - 1].strip(), re.I):
                end -= 1
            body = ([rest] if rest.strip() else []) + block[i + 1:end]
            total = totals.get(roman)
            if total is None and not clause and body and head_total(body[0]) is not None:
                total = head_total(body[0])      # the roman's own "(6 marks: …)"
            out[(p, q, roman)] = Leaf(part=p, q=q, roman=roman, total=total,
                                      lines=body, default=defaults.get(roman), rule=rule,
                                      line=line_no + 2 + i, q_total=head_total(clause),
                                      q_split=_steps(clause),
                                      asides=([only_if[(p, q, roman)]] if (p, q, roman) in only_if else [])
                                      + list(asides))
    return out, rules


# ------------------------------------------------------------- the rows ----
def _words(text):
    return {w for w in re.findall(r"[a-zäöüß']+", (text or '').lower()) if len(w) > 2}


def _is_cue(line, asked):
    if TICK.match(line):
        return True
    # A reprinted question closes on its place in the text or its own
    # question mark, whatever language the paper's rendering was read in.
    if not MARKER.match(line) and re.search(
            r'\((?:lines?|Zeile[n]?|Par\.|Abschnitt|Einleitung)[^)]*\)\s*\??$|\?$', line.strip()):
        return True
    w = _words(line)
    return bool(w) and len(w & asked) / len(w) >= 0.6


def _components(text):
    """[(words, marks)] where one answer prices its own components — "21st (1)
    to 29th (1) June (2 marks)" — else None."""
    pieces = []
    pos = 0
    for m in PRICE.finditer(text):
        words = text[pos:m.start()].strip()
        if not words:
            return None
        pieces.append((words, int(m.group(1))))
        pos = m.end()
    rest = text[pos:].strip()
    if len(pieces) >= 2 and rest in ('.', ';'):
        rest = ''                          # "… in the Walachei (1)." (2016)
    if len(pieces) >= 2 and re.fullmatch(r'\([^()\d]*\)', rest):
        # "120 (3) million (1) (Euro)" (2018 Ordinary): the unit the answer
        # may name, in brackets after the last price, belongs to the last part.
        pieces[-1] = (f'{pieces[-1][0]} {rest}', pieces[-1][1])
        rest = ''
    if len(pieces) < 2 or rest:
        return None
    return pieces


def _nb_partial(note, whole):
    """The "N.B: X: n marks" alternative of a components answer, worth less
    than the whole answer, or None."""
    m = PARTIAL_NOTE.match(note.strip())
    m = m if m and m.group(1) else None
    return m if m and int(m.group(2)) < whole else None


def _own_price(text):
    """(answer, price) for an answer that prints its own price, else None."""
    tm = TRAIL.match(' '.join(text.split()))
    if tm and tm.group(1).strip() and not tm.group(3):
        return tm.group(1).strip(), int(tm.group(2))
    return None


BRACKETED_LABEL = re.compile(r'\(([A-ZÄÖÜ][A-Za-zÄÖÜäöüß’\']*)\s*:\s*(any\s+\w+\s*:\s*[^()]+)\)', re.I)
COMPONENTS_NB = re.compile(r'^(.*\(\s*\d{1,2}\s*(?:marks?)?\s*\))\s+(N\.?\s?B\b.*)$', re.I)
OR_LINE = re.compile(r'^OR$')


PAIRED_RATE = re.compile(r'^\(\s*\d{1,2}\s*marks?:\s*(\w+):\s*\((\d),\s*(\d)\)\s*\+\s*(\w+):\s*\((\d),\s*(\d)\)\s*\)$', re.I)


def _paired_lists(body):
    """(items, notes) for an ask priced on two halves of every answer, else
    None. 2015 Higher L4 Q2(ii) "Name two household chores that men like to
    do and give the percentages" prices "(4 marks: chores: (1,1) +
    Percentages: (1,1))" over "(a) Shopping – 77%" …: two chores at 1 each,
    and each one's percentage at 1 — two lists, the first the chores alone,
    the second the chore with its percentage."""
    at = next((k for k, x in enumerate(body) if PAIRED_RATE.match(' '.join(x.split()))), None)
    if at is None:
        return _paired_table(body)
    m = PAIRED_RATE.match(' '.join(body[at].split()))
    pairs = []
    for x in body[at + 1:]:
        mk = MARKER.match(' '.join(x.split()))
        if mk is None and not pairs:
            continue
        both = re.match(r'^(.+?)\s+[–-]\s+(\S.*)$', mk.group(4)) if mk else None
        if not both:
            return None
        pairs.append((both.group(1), mk.group(4)))
    if len(pairs) < 2:
        return None
    opt = lambda t: {'kind': 'option', 'text': t, 'notes': [], 'marked': True, 'width': len(t)}  # noqa: E731
    first = {'kind': 'group', 'steps': [int(m.group(2)), int(m.group(3))], 'label': m.group(1).capitalize(),
             'notes': [], 'rated': True, 'options': [opt(a) for a, _b in pairs]}
    second = {'kind': 'group', 'steps': [int(m.group(5)), int(m.group(6))], 'label': m.group(4).capitalize(),
              'notes': [], 'rated': True, 'options': [opt(b) for _a, b in pairs]}
    line = ' '.join(body[at].split())
    return [first, second], [line[1:-1] if line.startswith('(') and line.endswith(')') else line]


PAIRED_EACH = re.compile(
    r'^(\d{1,2}) marks? each for any (\w+) correct (.+?) AND (\d{1,2}) marks? each for the '
    r'correctly corresponding (\w+)\.?$')
PAIRED_ROW = re.compile(r'^(.+?)\s+(\d{1,3}\s*%)$')


def _paired_table(body):
    """The same two lists, as 2015 Ordinary L4 Q2(ii) prints them: "4 marks
    each for any TWO correct household chores AND" / "1 mark each for the
    correctly corresponding percentages." over a two-column table, "Household
    chore Percentage" / "Go shopping 77%" / …. The chores are the first
    list, each row whole (the chore with its percentage) the second."""
    lines = [' '.join(x.split()) for x in body if x.strip()]
    for k in range(len(lines) - 1):
        m = PAIRED_EACH.match(f'{lines[k]} {lines[k + 1]}')
        if m:
            break
    else:
        return None
    n = {'one': 1, 'two': 2, 'three': 3}.get(m.group(2).lower())
    rows = [PAIRED_ROW.match(x) for x in lines[k + 3:]]
    if n is None or not rows or None in rows or len(rows) < n:
        return None
    opt = lambda t: {'kind': 'option', 'text': t, 'notes': [], 'marked': True, 'width': len(t)}  # noqa: E731
    first = {'kind': 'group', 'steps': [int(m.group(1))] * n, 'label': m.group(3).capitalize(),
             'notes': [], 'rated': True, 'options': [opt(r.group(1)) for r in rows]}
    second = {'kind': 'group', 'steps': [int(m.group(4))] * n, 'label': m.group(5).capitalize(),
              'notes': [], 'rated': True, 'options': [opt(r.group(0)) for r in rows]}
    return [first, second], [f'{lines[k]} {lines[k + 1]}']


def _or_answers(body):
    """Answers parted by "OR" under one rate, each restating that rate's price.

    2019 Ordinary L2 Q1 prints "Any ONE detail: 3 marks" over "His name is not
    on the list (3)" / "OR" / "He thinks … no record of his" / "name on the
    list (3)" / "OR" / "There is no record of his registration/application
    (3)". Each answer is one of the rate's, so each is read as a listed answer
    with the restated price taken off — never as a priced answer of its own,
    which would price the ask three times over.
    """
    if not any(OR_LINE.match(x.strip()) for x in body):
        return body
    at = next((i for i, x in enumerate(body) if rate_line(' '.join(x.split()))[0] is not None), None)
    if at is None:
        return body
    steps = rate_line(' '.join(body[at].split()))[0]
    if len(set(steps)) != 1:
        return body
    chunks, cur = [], []
    for x in body[at + 1:]:
        if OR_LINE.match(x.strip()):
            chunks.append(cur)
            cur = []
        else:
            cur.append(' '.join(x.split()))
    chunks.append(cur)
    out = []
    for c in chunks:
        m = re.fullmatch(r'(.+?)\s*\(\s*(\d{1,2})\s*(?:marks?)?\s*\)', ' '.join(c))
        if not c or not m or int(m.group(2)) != steps[0] or MARKER.match(c[0]):
            return body
        out.append(f'• {m.group(1)}')
    return body[:at + 1] + out


FORM_FIELD_TAIL = re.compile(
    r'(?<=\S)\s+(?:(?:Rufnummer|Rückruf|Kontaktnummer|Anruf von|Grund des Anrufs|Der Anrufer|Die Anruferin)'
    r'\b[:\s_]*|[A-Z][a-z]+:\s*_{3,}\s*'
    r'|Céatadán\s*/\s*Percentage(?:\s*%)*\s*)$')     # … or "Date: ______" (2017), the % boxes (2015)


def _self_priced(it):
    """A rate whose answers are all required and each prints its own price,
    as points: "(1+ 2 marks)" over "(a) She wants to do something nice with
    Max. (1)" and "(b) She wants to have dinner/ meal (1) in (their) favourite
    restaurant. (1)" (2018 Higher L3 Q4) is a point at 1 and an answer whose
    two components pay 1 each — not a menu paying 1 for the first claim and 2
    for the second, whichever they are."""
    steps = it.get('steps') or []
    # "(Four marks: 2 + (1+1)" over two answers (2011 Higher L1 Q5): the
    # bracket is ONE answer's split, so the rate names two answers, 2 and 2.
    grouped = _grouped_terms(it.get('rate') or '')
    if (it['kind'] == 'group' and grouped and len(grouped) == len(it['options']) != len(steps)
            and sum(grouped) == sum(steps)):
        steps = grouped
    if (it['kind'] != 'group' or not steps or len(set(steps)) == 1 and steps == it['steps']
            or len(it['options']) != len(steps)):
        return [it]
    out = []
    for opt, step in zip(it['options'], steps):
        text = ' '.join(opt['text'].split())
        comps = _components(text)
        own = _own_price(text)
        once = re.findall(r'\(\s*(\d{1,2})\s*\)', text)
        if comps and sum(m for _w, m in comps) == step:
            out.append({'kind': 'parts', 'text': text, 'marks': step, 'parts': comps,
                        'label': it['label'], 'notes': list(opt['notes'])})
        elif own and own[1] == step:
            out.append({'kind': 'point', 'text': own[0], 'marks': step,
                        'label': it['label'], 'notes': list(opt['notes'])})
        elif steps is not it['steps'] and len(once) == 1 and int(once[0]) == step:
            # Its one price printed mid-answer: "employers/ companies/
            # interviewers (2) can see/ view them". Shown as printed.
            out.append({'kind': 'point', 'text': text, 'marks': step,
                        'label': it['label'], 'notes': list(opt['notes'])})
        else:
            return [it]
    out[0]['notes'] = list(it['notes']) + out[0]['notes']
    return out


def _grouped_terms(rate):
    """The top-level terms of a rate whose brackets group one answer's split:
    "(Four marks: 2 + (1+1)" -> [2, 2]; else None."""
    m = re.search(r':\s*(\d.*?)\)?\s*$', rate or '')
    if not m or '(' not in m.group(1):
        return None
    terms, depth, cur = [], 0, ''
    for ch in m.group(1):
        if ch == '(':
            depth += 1
        elif ch == ')':
            depth -= 1
        if ch == '+' and depth == 0:
            terms.append(cur)
            cur = ''
        else:
            cur += ch
    terms.append(cur)
    out = []
    for t in terms:
        nums = re.findall(r'\d{1,2}', t)
        if not nums:
            return None
        out.append(sum(int(n) for n in nums))
    return out if len(out) > 1 else None


def _one_of(items, got, total):
    """(items, got) with an "(Any one: 1 mark)" list folded into the rate above.

    2019 Higher L1 Q1(i) prints "(Any five: 5 x 1 mark)" over five answers and
    then "(Any one: 1 mark)" over two more — "lasts 9 months", "lasts 3 months
    longer" — for an ask worth five. The five are any five of the seven with
    the last two counting once: one pick, paid once (optionOf).
    """
    groups = [n for n, x in enumerate(items) if x['kind'] == 'group']
    if len(items) != 2 or groups != [0, 1]:
        return items, got
    a, b = items
    if not (a.get('rated') and b.get('rated') and a['label'] is None and b['label'] is None
            and len(set(a['steps'])) == 1 and b['steps'] == a['steps'][:1]
            and len(a['options']) == len(a['steps']) and len(b['options']) >= 2
            and sum(a['steps']) == total and re.match(r'^\(?\s*Any one\b', b.get('rate', ''), re.I)):
        return items, got
    merged = dict(a)
    merged['options'] = a['options'] + b['options']
    merged['one_of'] = (len(a['options']), len(merged['options']), ' '.join(b['rate'].split()))
    merged['notes'] = a['notes'] + b['notes']
    return [merged], total


MUST_HAVE = re.compile(
    r'\(?Must have point \([a-h]\) \(\d{1,2} marks?\) \+ any other \w+ points? '
    r'\(\d{1,2} x \d{1,2} marks?\)\)?', re.I)


def leaf_rows(leaf, asked_text):
    """(rows, notes) for one leaf, or a str naming why it cannot be carded."""
    asked = _words(asked_text)
    body = [s for s in leaf.lines if s.strip() and not PAGE.match(s.strip())]
    # The question with the ask's tariff after it on its line: "How many
    # times has he given blood? (3 marks)" (2016 Higher). The tariff is the
    # head's, not an answer.
    if body:
        tail = re.fullmatch(r'(.*\?)\s*\(\s*\d{1,2}\s*marks?\s*\)', body[0].strip())
        if tail and _is_cue(tail.group(1), _words(asked_text)):
            body = [tail.group(1)] + body[1:]
        # … or the ask's rate after it: "Two indications to support choice
        # (Any two: 2+2 marks)" (2011 Higher). The question, then its rate.
        rated = re.fullmatch(r'(.*?\S)\s*(\((?:Any|Two|Three|Four)\b[^()]*\))', body[0].strip(), re.I)
        if rated and rate_line(rated.group(2))[0] is not None and _is_cue(rated.group(1), _words(asked_text)):
            body = [rated.group(1), rated.group(2)] + body[1:]
    # The reprinted question opens the block.
    k = 0
    # A question the scheme begins on its head line ("2. (6 marks) Write down
    # three examples …") goes on in lower case on the first line of the block.
    if body and re.match(r'^[a-zäöü]', body[0].strip()) and not PRICE.search(body[0]) \
            and not MARKER.match(body[0].strip()):
        k = 1
    while (k < len(body) and _is_cue(body[k], asked) and not PRICE.search(body[k])
           # (Never the first of a numbered list: "1. It is a multicultural
           # radio station." under "“Funkhaus Europa” is a new radio
           # station." shares most of its words, 2010 Higher.)
           and not (re.match(r'^1\.\s+\S', body[k].strip()) and k + 1 < len(body)
                    and re.match(r'^2\.\s+\S', body[k + 1].strip()))):
        k += 1
    # An aside the scheme opens on the question's last line and closes on the
    # next: "… a very high opinion of herself. (Accept in" / "translation.)"
    # (2010 Higher). Read as an answer, "translation.)" was offered at six.
    aside = None
    if 0 < k < len(body):
        prev, nxt = body[k - 1].strip(), body[k].strip()
        if (prev.count('(') > prev.count(')') and nxt.count(')') > nxt.count('(')
                and not PRICE.search(nxt) and not MARKER.match(nxt)):
            aside = f"{prev[prev.rindex('('):]} {nxt}"
            k += 1
    # The answer to a choice question is one of the options the paper prints,
    # so it reads as the question's own words: "(c) a mother and son" with no
    # price beside it (2012 Higher). The last line is never the question.
    if 0 < k == len(body) and re.match(r'^\(\s*[a-d]\s*\)\s+\S', body[k - 1].strip()):
        k -= 1
    # The scheme's own instruction where the paper prints another: "Give
    # details." beside the paper's "Mention three events." (2013 Ordinary).
    if (k > 0 and k < len(body) - 1 and re.fullmatch(r'(?:Give|Mention|Name)\s+[\w\s]{1,30}\.', body[k].strip())
            and rate_line(' '.join(body[k + 1].split()))[0] is not None):
        k += 1
    body = body[k:]
    # The ask's own tariff restated above its question ("(ii) (6 marks: 3 x 2
    # marks)" then the question, deferred 2022) is its head, not a rate over
    # answers: the question beneath it is read as the question.
    # (Or the very rate the block prints again under its question: "(Any two:
    # 2 x 2 marks)" / "What solution does the man offer? …" / "(Any two: 2 x 2
    # marks)", 2011 Higher.)
    again = (k == 0 and len(body) > 2 and rate_line(' '.join(body[0].split()))[0] is not None
             and _is_cue(body[1], asked)
             and any(' '.join(x.split()) == ' '.join(body[0].split()) for x in body[2:5]))
    # (Or the ask's rate alone above its question: "(Any three: 3x1 marks)" /
    # "In reaction to this, what does the woman say to the man? Give three
    # details." (2010 Higher).)
    rate_first = (k == 0 and len(body) > 2 and re.match(r'^\(\s*Any\b', body[0].strip(), re.I)
                  and rate_line(' '.join(body[0].split()))[0] is not None
                  and not MARKER.match(body[1].strip()) and re.search(r'[?]', body[1])
                  and MARKER.match(body[2].strip()))
    # (Or the roman's bare tariff, "2 marks", over its question and the rate
    # "2 marks:" (2010 Ordinary L4 Q1(i)).)
    if k == 0 and len(body) > 1 and (again or rate_first
                                     or re.match(r'^\(\s*\d{1,3}\s*marks?\s*[:)]', body[0].strip())
                                     or re.fullmatch(r'\d{1,2}\s*marks?', body[0].strip())) \
            and _is_cue(body[1], asked):
        k2 = 1
        while k2 < len(body) and _is_cue(body[k2], asked) and not PRICE.search(body[k2]):
            k2 += 1
        # (The rate above its question still prices the answers under it.)
        body = ([body[0]] if rate_first and not again else []) + body[k2:]
    # A tariff summary over a priced answer and the list beside it — "(2 + (2
    # x 1) marks)" — states the whole field; each half prints its own.
    body = [x for x in body if not re.fullmatch(
        r'\(\s*\d{1,2}\s*\+\s*\(\s*\d\s*x\s*\d\s*\)\s*marks?\s*\)', x.strip(), re.I)]
    items = []              # [{'kind', 'text', 'marks', 'label', 'notes', 'parts', 'group'}]
    general = list(leaf.asides or []) + ([aside] if aside else [])
    # The same summary in words, with what it requires — "(Must have point (a)
    # (2 marks) + any other two points (2 x 1 mark)" (2020 Higher): each half
    # prints its own price below it, so the line is carried as the scheme's
    # note, never read as a third rate.
    must = [x for x in body if MUST_HAVE.fullmatch(' '.join(x.split()))]
    if must:
        body = [x for x in body if x not in must]
        general.extend(' '.join(x.split()).removeprefix('(') for x in must)
    body = _or_answers(body)
    # (Read over the whole block: the paired rate names the question's own
    # words, "chores", "Percentages", and the cue reader takes it for a cue.)
    paired = _paired_lists([x for x in leaf.lines if x.strip() and not PAGE.match(x.strip())])
    if paired:
        # The rate's own total prices the ask: "(4 marks: chores: (1,1) +
        # Percentages: (1,1))", where the head's clause read only its first
        # half ("(ii) chores 2 x 1 mark; percentages 2 x 1 mark").
        own = sum(sum(g['steps']) for g in paired[0])
        lead = re.match(r'^(\d{1,2})\s*marks?:', paired[1][0])
        if leaf.total != own and lead is not None and int(lead.group(1)) == own:
            leaf.total = own
        return paired
    pending = []
    label = None
    group = None
    last = None
    field_price = None

    def close():
        nonlocal group
        if group is not None and group['options']:
            items.append(group)
        elif group is not None:
            general.extend(group['notes'])
        group = None

    last_note = None
    for raw in body:
        s = ' '.join(raw.split())
        # "(1: all or nothing)" (2012 Higher) is the price and its remark.
        s = re.sub(r'\(\s*(\d{1,2})\s*:\s*all or nothing\s*\)$', r'(\1) All or nothing', s, flags=re.I)
        # … or the remark before its price: "… 8300425 (all or nothing) (1)" (2011).
        s = re.sub(r'\s*\(\s*all or nothing\s*\)\s*\((\d{1,2})\)$', r' (\1) All or nothing', s, flags=re.I)
        # "Any two; accept apt German quotation." (2012 Higher): the count the
        # head already prices, and the scheme's remark.
        m = re.fullmatch(r'Any\s+\w+\s*;\s*(accept\b.*)', s, re.I)
        if m:
            s = m.group(1)[0].upper() + m.group(1)[1:]
        # "Any three; 3x1" (2012 Higher): the rate, a semicolon for a colon.
        s = re.sub(r'^(Any\s+\w+)\s*;\s*(\d\s*[x×]\s*\d)$', r'(\1: \2 marks)', s, flags=re.I)
        if CONNECTOR.match(s):
            last = last_note = None
            continue
        if s == 'OR' and group is not None and group['steps'] and group['options']:
            last = last_note = None          # between two lettered alternatives
            continue
        # "(impressed)" between "Two details to support choice (Any two: 2+2
        # marks)" and the list (2010 Higher): the option chosen in (i),
        # heading the details that support it. Never an answer.
        if (re.fullmatch(r'\([a-zäöüß][a-zäöüß -]{2,30}\)', s) and group is not None
                and group.get('rated') and not group['options'] and group['label'] is None):
            group['label'] = s[1:-1]
            continue
        # "(i) 1 mark:" under "(i) What is special about the programme …?"
        # (2010 Ordinary): the ask's own marker over its rate.
        if leaf.roman:
            s = re.sub(rf'^\(\s*{leaf.roman}\s*\)\s+(?=\d{{1,2}}\s*marks?\s*:?$)', '', s)
        # "AND (Any two: 2 x 1 mark)": the connector and the rate on one line.
        s = re.sub(r'^(?:AND|PLUS)\s+(?=\()', '', s)
        # A named half's rate inside one bracket, "(Axel: any one: 2 marks)"
        # (deferred 2022 Higher), is "Axel:" over its own rate.
        named = BRACKETED_LABEL.fullmatch(s)
        if named and rate_line(named.group(2))[0] is not None:
            s = f'{named.group(1)}: ({named.group(2)})'

        # A note runs on until a rate, a marker or a priced line opens.
        if (last_note is not None and not MARKER.match(s) and rate_line(s)[0] is None
                and not PRICE.search(s) and not LABEL.match(s)):
            holder, at = last_note
            holder[at] = f'{holder[at]} {s}'
            continue
        last_note = None
        steps, remark = rate_line(s)
        if (steps is not None and len(steps) == 1 and re.fullmatch(r'\(\s*\d{1,2}\s*marks?\s*\)', s, re.I)
                and group is not None and group['steps'] is None and len(group['options']) == 1):
            # The answer's own price, wrapped onto a line of its own:
            # "Wasserrohr gebrochen // … alles voller Wasser" / "(2 marks)".
            opt = group['options'][0]
            group = None
            last = {'kind': 'point', 'text': opt['text'], 'marks': steps[0], 'label': label,
                    'notes': list(pending)}
            pending = []
            items.append(last)
            continue
        if (steps is not None and not MARKER.match(s) and group is not None and group.get('rated')
                and group['options'] and all(_own_price(o['text']) for o in group['options'])
                and sum(_own_price(o['text'])[1] for o in group['options']) + sum(steps)
                == sum(group['steps'])):
            # "(Four marks: 2 + 2)" over "• eight (small) gold bars … (2)" and
            # then "(Any one other detail: 2 marks)" (deferred 2022 L4 Q3(ii)):
            # the first rate states the whole ask, the answer priced under it
            # is required, and the second rate prices the rest.
            for o in group['options']:
                text_, price = _own_price(o['text'])
                items.append({'kind': 'point', 'text': text_, 'marks': price,
                              'label': group['label'], 'notes': list(group['notes'])})
            group = None
        if steps is not None and not MARKER.match(s):
            close()
            group = {'kind': 'group', 'steps': steps, 'options': [], 'label': label,
                     'notes': ([remark] if remark else []) + pending, 'rated': True,
                     'rate': s}
            pending = []
            last = None
            continue
        if NOTE.match(s) and not MARKER.match(s):
            if s.endswith(':') or (ALL_OR_NOTHING.match(s) and len(s) < 40):
                pending.append(s.rstrip(':').strip())
                continue
            holder = (last['notes'] if last is not None
                      else group['notes'] if group is not None else general)
            holder.append(s)
            last_note = (holder, len(holder) - 1)
            continue
        m = LABEL_ALONE.match(s)
        if m:
            close()
            label = m.group(1)
            last = None
            continue
        # A field heading in capitals with its price, its answer unpriced
        # below it: "NAME (4 marks)" / "• (4 marks: Deduct 1 mark for each
        # incorrect/missing letter)" / "SCHUSTER" (2011 Ordinary).
        m = re.fullmatch(r'([A-ZÄÖÜ][A-ZÄÖÜ ]{2,30})\s*\((\d{1,2})\s*marks?\)', s)
        if m:
            close()
            label, field_price = m.group(1).strip(), int(m.group(2))
            last = None
            continue
        m = re.fullmatch(r'(?:[•▪◦\-–*]\s*)?\((\d{1,2})\s*marks?\s*:\s*(.+)\)', s)
        if m and field_price is not None and int(m.group(1)) == field_price:
            pending.append(m.group(2).strip())
            continue
        if field_price is not None and not PRICE.search(s) and not NOTE.match(s):
            text_ = MARKER.match(s).group(4).strip() if MARKER.match(s) else s
            last = {'kind': 'point', 'text': text_, 'marks': field_price, 'label': label,
                    'notes': pending}
            pending = []
            field_price = None
            items.append(last)
            continue
        # A lead-in over the list a rate has just opened: "(Any three: 2+2+1
        # marks)" / "Pupils learn" / "1. about film history" (2012 Higher).
        nxt = body[body.index(raw) + 1] if body.index(raw) + 1 < len(body) else ''
        if (group is not None and group.get('rated') and not group['options'] and not MARKER.match(s)
                and not PRICE.search(s) and len(s.split()) <= 4 and not re.search(r'[.?!:)]$', s)
                and re.match(r'^1\.\s+[a-z]', nxt.strip())):
            group['label'] = s
            continue
        # A longer field heading of its own, "Im Falle einer Verspätung wird
        # die Anruferin:" (2013 Higher), over the answer it heads.
        m = re.fullmatch(r'([A-ZÄÖÜ][\wäöüß’\']*(?:\s+[\wäöüß’\']+){4,8})\s*:', s)
        if m and not MARKER.match(s) and not PRICE.search(s):
            close()
            label = m.group(1)
            last = None
            continue
        marker = MARKER.match(s)
        text = s
        if marker:
            text = marker.group(4).strip()
            if marker.group(1) and re.fullmatch(r'\(\s*\d{1,2}\s*marks?\s*\)', text, re.I):
                # The answer is the letter itself: "(d) (2 marks)" for a
                # choice printed "(a) … (d)" in the question (2021 Ordinary).
                text = f'({marker.group(1)}) {text}'
                marker = None
        else:
            m = LABEL.match(s)
            if m and not re.search(r'\d', m.group(1)) and not re.match(r'^Any\b', m.group(1), re.I):
                rest = m.group(2).strip()
                got, _r = rate_line(rest) if rest else (None, None)
                # "Problem: (1 + (2 x 1) mark)" (2018 Higher) states the
                # half's whole tariff over a priced answer and the rate below.
                summary = (re.match(r'^\(?\s*\d{1,3}\s*marks?\b', rest, re.I)
                           or re.fullmatch(r'\(\s*\d{1,2}\s*\+\s*\(\s*\d\s*x\s*\d\s*\)\s*marks?\s*\)',
                                           rest, re.I))
                if got is None and not summary and re.fullmatch(r'\((?!\s*\d)[^()]*\)', rest):
                    # "Das Problem: (Answer in English/Irish: half marks)": a
                    # heading with its remark, which governs the rows under it.
                    close()
                    label = m.group(1)
                    pending.append(rest.strip('()'))
                    last = None
                    continue
                if got is not None and not summary:
                    # "Where: (Any two: 2 x 2 marks)" — the half's own list.
                    close()
                    label = m.group(1)
                    group = {'kind': 'group', 'steps': got, 'options': [], 'label': label,
                             'notes': ([_r] if _r else []) + pending}
                    pending = []
                    last = None
                    continue
                if not rest or got is not None or summary:
                    close()
                    label = m.group(1)
                    last = None
                    continue
                close()
                label = m.group(1)
                text = rest
                # A field opens here: the line is its own answer, never the
                # second line of the list above it ("… zurück" / "Anrufer:
                # erhält … einen Rückruf (2 marks)", 2021 Higher).
                last = None
        # An unmarked line under a marked answer is that answer's second line,
        # and a bracket alone ("(Two details)") is a remark on it.
        # A wrapped line follows a full one (the scheme's lines run to some
        # 75-90 characters); a short line under a short one is an answer of
        # its own — "jumper/sweater/pullover hoodie = 0" / "pants/trousers".
        # (Never after an answer that has closed on its own price: "…
        # (zurückfliegen) (1)" / "Sollte/ will morgen … (fliegen) (1)." is two
        # answers, 2014 Higher.)
        if (not marker and last is not None and last['kind'] == 'option'
                and not (ENDS_PRICED.search(last['text']) and ENDS_PRICED.search(text))
                and (re.fullmatch(r'\(.*\)', text) or last['width'] >= 60
                     or (last['marked'] and re.match(r'^[a-zäöü(…./]', text)))):
            last['text'] = f"{last['text']} {text}"
            last['width'] = len(s)
            continue
        if (not marker and last is not None and last['kind'] == 'point'
                and re.fullmatch(r'\(.*\)', text)):
            last['notes'].append(text)
            continue
        # Under a rate, a marked line is one of its answers even where it
        # prices itself: "(Two marks: 1 + 1 mark)" over "(a) … (1)", "(Any two:
        # 2 x 2 marks)" over "(f) coffee comes mainly (1) from Brazil and
        # Vietnam (1)".
        if marker and group is not None and group['steps'] is not None:
            opt = {'kind': 'option', 'text': text, 'notes': [], 'marked': True, 'width': len(s)}
            group['options'].append(opt)
            last = opt
            continue
        text = BRACKET_NOTE.sub(' ', text).strip() if BRACKET_NOTE.search(text) else text
        if BRACKET_NOTE.search(s):
            pending.append('All or nothing')
        comps = _components(text)
        nb = COMPONENTS_NB.match(text) if comps is None else None
        if nb and _components(nb.group(1)) and PARTIAL_NOTE.match(nb.group(2)):
            # "When: 5th (2) of August (2) N.B: Next month: 2 marks" (2020
            # Ordinary): an answer pricing its own components, and the
            # alternative the scheme pays in its place printed after it.
            text = nb.group(1)
            comps = _components(text)
            pending = pending + [nb.group(2)]
        # A price with the sentence's full stop after it: "… (fliegen) (1)."
        tm = TRAIL.match(text) or TRAIL.match(re.sub(r'(\(\s*\d{1,2}\s*\))\s*\.$', r'\1', text))
        if comps:
            close()
            last = {'kind': 'parts', 'text': text, 'marks': sum(m for _w, m in comps),
                    'parts': comps, 'label': label, 'notes': pending}
            pending = []
            items.append(last)
            continue
        if tm and tm.group(1).strip():
            if group is not None and group['options']:
                close()
            last = {'kind': 'point', 'text': tm.group(1).strip(), 'marks': int(tm.group(2)),
                    'label': label, 'notes': pending + ([tm.group(3).strip(' –-')] if tm.group(3) else [])}
            pending = []
            items.append(last)
            continue
        if group is None:
            group = {'kind': 'group', 'steps': None, 'options': [], 'label': label,
                     'notes': list(pending)}
            pending = []
        opt = {'kind': 'option', 'text': text, 'notes': [], 'marked': bool(marker), 'width': len(s)}
        group['options'].append(opt)
        last = opt
    close()
    if pending:
        general.extend(pending)
    # An answer wrapped onto a second line carries its price there: "• Name
    # nicht auf der Prüfungsliste // … seinen Namen" / "auf die Liste zu
    # setzen// (2 marks)". Under no rate, it is a priced answer of its own.
    for n, it in enumerate(items):
        if it['kind'] == 'group' and it['steps'] is None and len(it['options']) == 1:
            joined = ' '.join(it['options'][0]['text'].split())
            comps = _components(joined)
            if comps:
                # … or prices its components there: "She says she will ring/
                # contact his parents (2) if she catches him talking again.//
                # if he" / "continues to talk (1)" (2013 Higher).
                items[n] = {'kind': 'parts', 'text': joined, 'marks': sum(m for _w, m in comps),
                            'parts': comps, 'label': it['label'], 'notes': it['notes']}
                continue
            tm = TRAIL.match(joined)
            if tm and tm.group(1).strip():
                items[n] = {'kind': 'point', 'text': tm.group(1).strip(), 'marks': int(tm.group(2)),
                            'label': it['label'],
                            'notes': it['notes'] + ([tm.group(3).strip(' –-')] if tm.group(3) else [])}
    # A list whose every answer prices itself at the rate's own value, in
    # order, is those answers each at its price: "(Two marks: 1 + 1 mark)" over
    # "(a) (Christmas music) can affect mental health (1)" and "(b) … (1)".
    for n, it in enumerate(items):
        if it['kind'] != 'group' or not it['steps'] or len(it['options']) != len(it['steps']):
            continue
        priced = [TRAIL.match(' '.join(o['text'].split())) for o in it['options']]
        if all(tm and tm.group(1).strip() and not tm.group(3) for tm in priced) and \
                [int(tm.group(2)) for tm in priced] == list(it['steps']):
            items[n:n + 1] = [{'kind': 'point', 'text': tm.group(1).strip(), 'marks': int(tm.group(2)),
                               'label': it['label'], 'notes': list(it['notes']) if k == 0 else []}
                              for k, tm in enumerate(priced)]
    # A list the block printed no rate for takes the head's: "1. (8 marks: 6, 2
    # marks)" over "jumper/…" and "pants/trousers".
    for it in items:
        if it['kind'] == 'group' and it['steps'] is None:
            fixed = sum(x['marks'] for x in items if x['kind'] in ('point', 'parts'))
            if leaf.default and sum(leaf.default) + fixed == (leaf.total or 0):
                it['steps'] = list(leaf.default)
            elif len(it['options']) == 1 and leaf.total is not None and leaf.total > fixed:
                it['steps'] = [leaf.total - fixed]
            else:
                return 'the scheme prints answers with no rate this reads for them'
    got = sum(x['marks'] for x in items if x['kind'] in ('point', 'parts')) + \
        sum(sum(x['steps']) for x in items if x['kind'] == 'group')
    if not items:
        return 'the scheme prints no answers this reads for the ask'
    items = [x for it in items for x in _self_priced(it)]
    if leaf.total is not None and got != leaf.total:
        items, got = _one_of(items, got, leaf.total)
    if leaf.total is None:
        # The head prints its split only as a list of answer prices — "3. 6
        # marks: 2, 2, 2 marks" over "(i)" with two answers priced "(2)" each
        # and "(ii)" with one (2022 Ordinary L1 Q3). Where every row of the
        # roman prices itself, its total is those printed prices; cards()
        # then checks that the romans' prices, in order, are the head's list.
        if leaf.q_split and all(x['kind'] == 'point' for x in items):
            leaf.total = got
            return items, general
        # A head printing its total alone ("4. (7 marks)") over romans that
        # each print their own rate ("(Any four: 4 x 1 mark)", "(Any three:
        # 3 x 1 mark)", deferred 2022 L4 Q4): each roman is worth its own
        # printed rate; cards() checks the romans add to the head's total.
        if leaf.q_total is not None and all(x['kind'] in ('point', 'parts') or x.get('rated')
                                            for x in items):
            leaf.total = got
            return items, general
        return 'the scheme prints no total this reads for the ask'
    if got != leaf.total:
        return f'the scheme prices this ask {leaf.total} and its own rows add to {got}'
    for n_, it in enumerate(items):
        # One answer pricing its own two halves under a rate that counts two:
        # "2 marks: 1,1" over "Sent job application / sent photos (1)/
        # hasn’t heard anything (1)" (2010 Ordinary L2 Q1). Both halves are
        # the answer, each at its printed mark.
        if it['kind'] == 'group' and len(it['options']) == 1 < len(it['steps']):
            text_ = it['options'][0]['text']
            comps = _components(text_)
            if comps and [m for _w, m in comps] == it['steps']:
                items[n_] = {'kind': 'parts', 'text': text_, 'marks': sum(it['steps']),
                             'parts': [(re.sub(r'^/\s*', '', w).strip(), m) for w, m in comps],
                             'label': it['label'],
                             'notes': list(it['notes']) + list(it['options'][0]['notes'])}
    for it in items:
        if it['kind'] == 'group' and len(it['options']) < len(it['steps']):
            return 'the scheme prices more answers than it states'
    for it in items:
        # "Till: Sport/P.E. (2) Daniela: Biology (2)" (2010 Ordinary): two
        # named halves on one line. The first name read as the line's label
        # left "Daniela: Biology" named and "Sport/P.E." not; both keep their
        # names, as printed.
        if (it['kind'] == 'parts' and it.get('label') and len(it['parts']) > 1
                and all(re.match(r'^[A-ZÄÖÜ][a-zäöüß]+:\s', w) for w, _m in it['parts'][1:])
                and not re.match(r'^[A-ZÄÖÜ][a-zäöüß]+:\s', it['parts'][0][0])):
            it['parts'][0] = (f"{it['label']}: {it['parts'][0][0]}", it['parts'][0][1])
            it['text'] = f"{it['label']}: {it['text']}"
            it['label'] = None
    return items, general


# A priced alternative the scheme prints beside an answer: "N.B. Crime: 1
# mark" under it, "… N.B. She got a (new/another) dress: 1 mark" or "(Allow:
# cheap = 1 mark)" inside it. Paid in place of the answer, never beside it.
# "… = 1 mark only" (2024 Ordinary) is the same alternative.
PARTIAL_NOTE = re.compile(r'^(?:N\.?\s?B\.?:?\s*(.+?)\s*[:=]\s*([1-9])\s*marks?(?:\s+only)?\.?'
                          r'|\((?!.*\bN\.?B)(.+?)\s*=\s*([1-9])\s*(?:marks?)?(?:\s+only)?\))$', re.I)
# A third form carries the condition it is paid on: "doesn't have his phone
# number (No contact details for him = 2 marks if points 4-6 not given)" (2020
# Higher). It may pay as much as the answer it stands in for.
PARTIAL_INLINE = re.compile(
    # "… N.B. She got a (new/another) dress: 1 mark"; never across a second
    # "N.B." ("… N.B. Fully correct web address must be given N.B.
    # Website/online: 2 marks", 2021 Ordinary), and with the condition it is
    # paid on where one follows ("NB: He repeats the word 'help' = 2 marks if
    # no other marks are awarded", 2026 Higher).
    r'\s+(?:N\.?\s?B\.?:?\s*(?P<a1>(?:(?!N\.?\s?B\b).)+?)(?:\s*[:=]|(?<=”))\s*(?P<n1>[1-9])\s*marks?'
    r'(?:\s+only)?(?:\s+(?P<c1>if\b[^()]*?))?'
    r'|\(Allow:?\s*(?P<a2>.+?)\s*[:=]\s*(?P<n2>[1-9])\s*marks?\)'
    # "(Allow: Triathlon if other answers are not given (2))" (2022 Ordinary).
    r'|\(Allow:?\s*(?P<a4>[^()]+?)\s+(?P<c4>if\b[^()]*?)\s*\((?P<n4>[1-9])\)\)'
    # "doesn't have his phone number (No contact details for him = 2 marks if
    # points 4-6 not given)" (2020 Higher). A conditional alternative may pay
    # as much as the answer it stands in for.
    r'|\((?!Allow)(?P<a3>[^()]+?)\s*=\s*(?P<n3>[1-9])\s*marks?\s+(?P<c3>if\b[^()]*)\)'
    # "Be able to speak clearly/ well. (Speak German well/ clearly: 2 marks
    # only)" (2010 Higher): the cheaper answer in a bracket of its own.
    r'|\((?!Allow)(?P<a5>[^():]+?)\s*:\s*(?P<n5>[1-9])\s*marks?\s+only\))\.?\s*$', re.I)


ALLOW_UNPRICED_NOTE = re.compile(r'\(Allow:?\s*[“"]([^“”"]+)[”"]\s+(if\b[^()]*?)\)', re.I)
# The same allowance with its condition first: "N.B. Where none of 1 – 3
# above are given, allow a global statement of regret once only e.g. She says
# “Es tut mir leid / she is sorry // she apologises" (2011 Higher).
NB_WHERE_NONE = re.compile(r'N\.?\s?B\.?:?\s*(Where none of (\d{1,2})\s*[-–]\s*\d{1,2} above (?:are|is) given),'
                           r'\s*allow\s+(.+?)\s*$', re.I)
ALLOW_PRICED_NOTE = re.compile(r'\(Allow:?\s*“([^”]+)”\s*for\s+(\w+)\s+marks?\s+(if\b[^()]*?)\)', re.I)
# The same, as an N.B.: "(NB: From all over the world: 1 mark if only answer
# given)" (2013 Higher).
NB_PRICED_NOTE = re.compile(r'\(N\.?\s?B\.?:?\s*([^():]+?)\s*:\s*(\w+)\s+marks?\s+(if\b[^()]*?)\)', re.I)
NUMBER_WORDS = {'one': 1, 'two': 2, 'three': 3, 'four': 4, 'five': 5, 'six': 6}


def _number_word(word):
    """2 for "2" or "two", else None."""
    return int(word) if word.isdigit() else NUMBER_WORDS.get(word.lower())


def _inline(m):
    """(alternative, marks, condition or None) of a PARTIAL_INLINE match."""
    for n in '12345':
        if m.group(f'a{n}'):
            return (m.group(f'a{n}'), m.group(f'n{n}'), m.groupdict().get(f'c{n}'))
    raise AssertionError(m)


# A condition that makes an alternative an answer paid ALONE: "if only answer
# given" (2013, 2021 Higher), "if it is the only answer given" (2020 Higher),
# "if other answers are not given" (2022 Ordinary), "if no other marks are
# awarded" (2026 Higher). Conditions that exclude named points ("if points 5-8
# not given") leave the other answers claimable and stay a menu option.
ALONE_CONDITION = re.compile(r'\bonly answer\b|\bother answers are not given\b|\bno other marks are awarded\b', re.I)
ALLOWED_ON = re.compile(r'The scheme allows “(?P<alt>.+?)”[^“]*?(?:“[^”]*”[^“]*?)?'
                        r'only on the condition it prints: “(?P<cond>[^”]+)”\.')
WHOLE_ANSWER = re.compile(r'The scheme prints this answer as “(?P<printed>.+?)” and, after it, “(?P<nb>.+?)”: '
                          r'“(?P<alt>.+?)” is a whole answer on its own, claimed in place of the answer above, '
                          r'never beside any part of it\.')


def _alone_routes(rows):
    """An answer the scheme pays only ALONE, made a route of its own.

    "(Allow “everything” for two marks if only answer given)" (2021 Higher)
    and "N.B.: On Tuesday: 2 marks only" (2016 Ordinary) were options of the
    list they stand beside (optionOf), and nothing stopped a student claiming
    them beside the list's other answers. Route a is the list; route b the
    alternative at its price, its condition quoted word for word; a claim on
    one locks the other (coordinator ruling, 14 Nov; menu route locks, #363).
    A route b worth less than the list is `alone`: it may fall short of the
    tariff (types/markBank.ts)."""
    out = []
    for row in rows:
        g = row.get('group') or {}
        note = row.get('contextNote') or ''
        hit = None
        if row['kind'] == 'anyN' and g.get('optionOf') and not row.get('route'):
            for m in ALLOWED_ON.finditer(note):
                if ALONE_CONDITION.search(m.group('cond')) and m.group('alt') in g['options']:
                    hit = m
                    break
            if hit is None:
                m = WHOLE_ANSWER.search(note)
                if m and m.group('alt') in g['options']:
                    hit = m
        if hit is None:
            out.append(row)
            continue
        alt = hit.group('alt')
        j = g['options'].index(alt)
        if g['optionOf'][j] is None:
            out.append(row)
            continue
        price = g['optionMarks'][j]
        keep = [k for k in range(len(g['options'])) if k != j]
        group = {k: v for k, v in g.items() if k not in ('options', 'optionMarks', 'optionOf')}
        group['options'] = [g['options'][k] for k in keep]
        marks = [g['optionMarks'][k] for k in keep]
        parents = [g['optionOf'][k] for k in keep]
        parents = [p if p is None or p < j else p - 1 for p in parents]
        if any(p is not None for p in parents) or any(m_ != g['perOption'] for m_ in marks):
            group['optionMarks'], group['optionOf'] = marks, parents
        route_a = {**row, 'group': group, 'route': 'a'}
        rest = ' '.join(note.replace(hit.group(0), ' ').split())
        if rest:
            route_a['contextNote'] = rest
        else:
            route_a.pop('contextNote', None)
        steps = g.get('perOptionSteps')
        worth_a = sum(steps[:g['claimMax']]) if steps else g['claimMax'] * g['perOption']
        if 'cond' in hit.groupdict():
            said = (f'The scheme allows “{alt}” for {price} mark{"s" if price != 1 else ""}, '
                    f'only on the condition it prints: “{hit.group("cond")}”. It is a route of its own: '
                    f'claimed alone, never beside the answers above.')
        else:
            said = (f'The scheme prints this answer as “{hit.group("printed")}” and, after it, '
                    f'“{hit.group("nb")}”: “{alt}” is a whole answer on its own, a route of its own, '
                    f'never claimed beside any part of the answer above.')
        route_b = {'id': f'{row["id"]}-b', 'kind': 'point', 'verbatim': alt, 'marks': price,
                   'route': 'b', **({'alone': True} if price < worth_a else {}), 'contextNote': said}
        out += [route_a, route_b]
    return out


# "He learns about problems. N.B. Problem = 1 mark only" (2015 Ordinary), "…
# N.B. : Mother had no job = 1 mark only" (2016), "… N. B: For 4 days = 2
# marks only." (2012), "… during break. N.B. If “during break” is missing: 2
# marks only" (2014): a cheaper answer printed after a full one, in a menu
# paid in falling steps.
LADDER_NB = re.compile(r'\s+(?P<nb>N\.?\s?B\.?\s*:?\s*(?P<body>(?:(?!N\.?\s?B\b).)+?)\s*[:=]\s*'
                       r'(?P<n>[1-9])\s*marks?\s+only)\.?$')
# "Allow global “he asks himself questions” = 1 mark" (2015 Ordinary), under
# the list it is a further answer of.
ALLOW_GLOBAL = re.compile(r'Allow global “(?P<alt>[^”]+)” = (?P<n>[1-9]) marks?')


def _ladder_partials(row):
    """A menu paid in falling steps ("3, 2") whose scheme prices one answer
    lower: that answer becomes an option at its own printed price, and the
    menu pays by the ladder (types/markBank.ladderGroupMarks, #366): the
    claimed answers, sorted by their price, take the steps in falling order,
    each the lesser of its step and its price. The N.B. leaves the option's
    label and is quoted word for word in the row note (coordinator ruling,
    14 Nov). An answer printed beside the one it stands for is paid in its
    place (optionOf); an answer the scheme allows "global"ly is one of its
    own."""
    g = row['group']
    top = max(g['perOptionSteps'])
    options = list(g['options'])
    marks = [top] * len(options)
    parents = [None] * len(options)
    said = []
    for k, o in enumerate(list(options)):
        m = LADDER_NB.search(o)
        if not m or int(m.group('n')) >= top:
            continue
        label = o[:m.start()].strip()
        body = m.group('body').strip(' :')
        missing = re.fullmatch(r'If “(.+?)” is missing', body)
        if missing:
            # The answer without the words it names: "They deliver/bring
            # coffee to the staff room/teachers", the scheme's own line cut
            # where those words begin.
            cut = label.rstrip(' .')
            if not cut.endswith(missing.group(1)):
                continue
            alt = cut[:-len(missing.group(1))].strip(' ,')
        else:
            alt = body
        n = int(m.group('n'))
        options[k] = label
        options.append(alt)
        marks.append(n)
        parents.append(k)
        said.append(f'The scheme prints “{m.group("nb")}” after “{label}”: “{alt}” is paid '
                    f'{n} mark{"s" if n != 1 else ""}, in place of that answer, never beside it.')
    note = row.get('contextNote') or ''
    glob = ALLOW_GLOBAL.search(note)
    if glob and int(glob.group('n')) < top:
        options.append(glob.group('alt'))
        marks.append(int(glob.group('n')))
        parents.append(None)
        note = ' '.join((note[:glob.start()] + note[glob.end():]).split())
        n = int(glob.group('n'))
        said.append(f'The scheme prints “{glob.group(0)}”: “{glob.group("alt")}” is one of these '
                    f'answers, paid {n} mark{"s" if n != 1 else ""}.')
    if not said:
        return row
    group = {**g, 'options': options, 'optionMarks': marks}
    if any(p is not None for p in parents):
        group['optionOf'] = parents
    return {**row, 'group': group, 'contextNote': ' '.join(x for x in [note] + said if x)}


def _partials(rows):
    """Each priced alternative made claimable through optionOf, as the
    Spanish deck's partials are: an answer and its alternative are one pick,
    paid once at the better of the two claimed."""
    out = []
    for row in rows:
        note = row.get('contextNote') or ''
        if row['kind'] == 'point':
            # "N.B. Because of Frozen II = 1 mark only N.B. Frozen II was
            # filmed / made there = 0 marks" (2024 Ordinary): two notes.
            parts = [x for x in re.split(r'(?:(?<=[.)”])|(?<=\bonly))\s+(?=N\.?\s?B\b)', note)]
            parts = [y for x in parts for y in re.split(r'(?<=[)”.])\s+(?=\()', x)]
            hit = next((PARTIAL_NOTE.match(x.strip()) for x in parts if PARTIAL_NOTE.match(x.strip())), None)
            alt, n = ((hit.group(1), hit.group(2)) if hit and hit.group(1) else
                      (hit.group(3), hit.group(4)) if hit else (None, None))
            inline = PARTIAL_INLINE.search(row['verbatim']) if not hit else None
            if inline and _inline(inline)[2] is None and int(_inline(inline)[1]) < row['marks']:
                # The alternative printed on the answer's own line: "She feels
                # at home. N.B. She likes it: 1 mark" (2021 Ordinary).
                hit = inline
                alt, n, _cond = _inline(inline)
                row = {**row, 'verbatim': row['verbatim'][:inline.start()].strip()}
                parts = [note] if note else []
            if hit and int(n) < row['marks']:
                keep = ' '.join(x for x in parts if not PARTIAL_NOTE.match(x.strip()))
                if keep and not re.search(r'[.!?)”]$', keep):
                    keep += '.'           # "… made there = 0 marks" ends a note
                said = (f'The scheme allows “{alt}” for {n} '
                        f'mark{"s" if n != "1" else ""}, in place of the answer above, never beside it.')
                row = {'id': row['id'], 'kind': 'anyN', 'verbatim': 'The answers the scheme accepts in full',
                       'marks': None,
                       'group': {'claimMax': 1, 'perOption': row['marks'],
                                 'options': [row['verbatim'], alt],
                                 'optionMarks': [row['marks'], int(n)],
                                 'optionOf': [None, 0]},
                       'contextNote': ' '.join(x for x in (keep, said) if x)}
        elif row['kind'] == 'anyN' and row['group'].get('perOptionSteps') and not row['group'].get('optionMarks'):
            row = _ladder_partials(row)
        elif row['kind'] == 'anyN' and not row['group'].get('perOptionSteps') and not row['group'].get('optionMarks'):
            g = row['group']
            options, marks, parents, said = [], [], [], []
            for o in g['options']:
                m = PARTIAL_INLINE.search(o)
                options.append(o[:m.start()].strip() if m else o)
                marks.append(g['perOption'])
                parents.append(None)
                if m:
                    alt, n, cond = _inline(m)
                    if int(n) < g['perOption'] or (cond and int(n) <= g['perOption']):
                        said.append((alt, n, len(options) - 1, cond))
            # A priced alternative printed under the whole list, with the
            # condition it is paid on: "(Allow “everything” for two marks if
            # only answer given)" (2021 Higher). It is claimed beside the last
            # answer printed above it, as an "alone" alternative is.
            whole = (ALLOW_PRICED_NOTE.search(note) or NB_PRICED_NOTE.search(note)) if options else None
            if whole and _number_word(whole.group(2)) is not None:
                n_ = _number_word(whole.group(2))
                if n_ <= g['perOption']:
                    said.append((whole.group(1), str(n_), len(options) - 1, whole.group(3)))
                    row = {**row, 'contextNote': ' '.join(
                        (note[:whole.start()] + note[whole.end():]).split())}
            # An answer the scheme ALLOWS under the list, on a condition and
            # with no price of its own: "(Allow “everyone” if it is the only
            # answer given)" (2020 Higher), "(Allow: “Give tents to people in
            # need” if points 5-8 not given)" (2023 Higher). "Allow X" accepts X
            # for a point, so it earns what the list pays an answer
            # (coordinator ruling, 13 Nov), claimed in place of the point it
            # names, else of the last answer above it.
            loose = (ALLOW_UNPRICED_NOTE.search(row.get('contextNote') or '')
                     if options and not said else None)
            loose_alt = None
            if loose:
                named = re.search(r'\bpoints?\s+(\d{1,2})', loose.group(2))
                of = (int(named.group(1)) - 1 if named and int(named.group(1)) <= len(options)
                      else max(k for k, o in enumerate(options)
                               if not o.startswith('(Allow') or k == 0))
                loose_alt = loose.group(1)
                said.append((loose.group(1), str(g['perOption']), of, loose.group(2)))
                row = {**row, 'contextNote': ' '.join(
                    (row['contextNote'][:loose.start()] + row['contextNote'][loose.end():]).split())}
            where = (NB_WHERE_NONE.search(row.get('contextNote') or '')
                     if options and not said else None)
            if where and int(where.group(2)) <= len(options):
                # Claimed in place of the first of the points it excludes.
                # (The row note closes the scheme's open line with a stop the
                # scheme does not print; the answer is its own words.)
                loose_alt = re.sub(r'(?<=\w)\.$', '', where.group(3))
                said.append((loose_alt, str(g['perOption']), int(where.group(2)) - 1, where.group(1)))
                row = {**row, 'contextNote': ' '.join(row['contextNote'][:where.start()].split())}
            if said:
                for alt, n, of, _cond in said:
                    options.append(alt)
                    marks.append(int(n))
                    parents.append(of)
                row = dict(row)
                row['group'] = {**g, 'options': options, 'optionMarks': marks, 'optionOf': parents}
                # The condition is quoted word for word (coordinator ruling,
                # 13 Nov): the claim cap cannot enforce it, the student must.
                text = ' '.join(
                    (f'The scheme allows “{alt}”, paid as one answer of this list ({n} '
                     f'mark{"s" if n != "1" else ""})' if loose_alt is not None and alt == loose_alt else
                     f'The scheme allows “{alt}” for {n} mark{"s" if n != "1" else ""}')
                    + (', in place of the answer it is given for, never beside it'
                       if re.match(r'In points? \(', alt) else      # "In points (a) – (d) …" (2013)
                       f', in place of “{options[of]}”, never beside it')
                    + (f', and only on the condition it prints: “{cond}”.' if cond else '.')
                    for alt, n, of, cond in said)
                row['contextNote'] = ' '.join(x for x in (row.get('contextNote'), text) if x)
        out.append(row)
    return out


def mark_rows(items, language_note, general=()):
    """The card's MarkRows from the read items. What the scheme prints for the
    whole ask ("Any three; no marks for tone of voice …") rides on the first
    row, after the language note."""
    rows = []
    for n, it in enumerate(items, start=1):
        notes = []
        if it.get('label') and it['kind'] != 'group':
            notes.append(f'The scheme heads this answer “{it["label"]}”.')
        notes += [x if re.search(r'[.!?)]$', x) else f'{x}.' for x in it['notes'] if x]
        if it['kind'] == 'point':
            deduct = next((DEDUCT_EACH.search(x) for x in it['notes'] if DEDUCT_EACH.search(x)), None)
            if deduct:
                row = {'id': f'r-{n}', 'kind': 'criterion', 'verbatim': it['text'],
                       'marks': it['marks'],
                       'permittedMarks': list(range(it['marks'] + 1))}
            else:
                row = {'id': f'r-{n}', 'kind': 'point', 'verbatim': it['text'],
                       'marks': it['marks']}
        elif it['kind'] == 'parts' and any(ALLOW_ONLY.match(x) for x in it['notes']):
            # A components answer with a priced alternative printed under it:
            # "21st (1) to 29th (1) June (2 marks)" / "allow: in summer (1 mark
            # only)" (2025 Ordinary L4 Q1(i)). Parts must add to their row, so
            # the alternative cannot be one; instead each component is an
            # answer of a menu at its own printed price, and the alternative a
            # partial of the component it stands in for — the dearest, the
            # month — paid once at the better of the two (optionOf). Both dates
            # pay 2, "in summer" alone 1, the whole never more than the ask.
            allow = next(ALLOW_ONLY.match(x) for x in it['notes'] if ALLOW_ONLY.match(x))
            comps = it['parts']
            of = max(range(len(comps)), key=lambda k: (comps[k][1], k))
            assert int(allow.group(2)) <= comps[of][1], it
            notes = [x for x in notes if not ALLOW_ONLY.match(x.rstrip('.'))]
            notes.append(f'The scheme prints this answer as “{it["text"]}” and, under it, '
                         f'“{allow.group(0)}”: “{allow.group(1)}” is paid in place of '
                         f'“{comps[of][0]}”, never beside it.')
            marks = [m for _w, m in comps] + [int(allow.group(2))]
            row = {'id': f'r-{n}', 'kind': 'anyN',
                   'verbatim': 'The answers the scheme accepts in full', 'marks': None,
                   'group': {'claimMax': len(comps), 'perOption': max(marks),
                             'options': [w for w, _m in comps] + [allow.group(1)],
                             'optionMarks': marks,
                             'optionOf': [None] * len(comps) + [of]}}
        elif it['kind'] == 'parts' and any(_nb_partial(x, it['marks']) for x in it['notes']):
            # The same, with the alternative printed after the answer: "When:
            # 5th (2) of August (2) N.B: Next month: 2 marks" (2020 Ordinary
            # L1 Q5(i)). "Next month" stands in for the month, as "in summer"
            # does above.
            nb_note = next(x for x in it['notes'] if _nb_partial(x, it['marks']))
            alt = _nb_partial(nb_note, it['marks'])
            comps = it['parts']
            of = max(range(len(comps)), key=lambda k: (comps[k][1], k))
            assert int(alt.group(2)) <= comps[of][1], it
            notes = [x for x in notes if not _nb_partial(x, it['marks'])]
            if re.search(r'\bonly\b', nb_note, re.I):
                # "Two (2) days (2)" / "N.B.: On Tuesday: 2 marks only" (2016
                # Ordinary L4 Q1(ii)): not a stand-in for one component but a
                # whole answer the scheme pays less. It is claimed alone.
                notes.append(f'The scheme prints this answer as “{it["text"]}” and, after it, '
                             f'“{nb_note}”: “{alt.group(1)}” is a whole answer on its own, '
                             f'claimed in place of the answer above, never beside any part of it.')
            else:
                notes.append(f'The scheme prints this answer as “{it["text"]}” and, after it, '
                             f'“{nb_note}”: “{alt.group(1)}” is paid in place of '
                             f'“{comps[of][0]}”, never beside it.')
            marks = [m for _w, m in comps] + [int(alt.group(2))]
            row = {'id': f'r-{n}', 'kind': 'anyN',
                   'verbatim': 'The answers the scheme accepts in full', 'marks': None,
                   'group': {'claimMax': len(comps), 'perOption': max(marks),
                             'options': [w for w, _m in comps] + [alt.group(1)],
                             'optionMarks': marks,
                             'optionOf': [None] * len(comps) + [of]}}
        elif it['kind'] == 'parts':
            row = {'id': f'r-{n}', 'kind': 'criterion', 'verbatim': it['text'],
                   'marks': it['marks'], 'permittedMarks': list(range(it['marks'] + 1)),
                   'parts': [{'id': f'p{i}', 'verbatim': w, 'marks': m,
                              'permittedMarks': list(range(m + 1))}
                             for i, (w, m) in enumerate(it['parts'], start=1)]}
        else:
            steps = it['steps']
            # A note printed under one answer was dropped. A PRICED one ("N.B.
            # Website/online: 2 marks", "(Allow: meet new people/friends = 1
            # mark)") is that answer's alternative: it is carried on the answer
            # and claimed (_partials). Any other ("N.B. Allow points (a), (b)
            # and (e) from Q.3 …", "(Allow other apt responses)") speaks to the
            # whole list and rides on the row.
            options = [' '.join(' '.join([o['text']] + [x for x in o['notes'] if PARTIAL_INLINE.search(f' {x}')]).split())
                       for o in it['options']]
            notes += [x if re.search(r'[.!?)]$', x) else f'{x}.' for o in it['options']
                      for x in o['notes'] if not PARTIAL_INLINE.search(f' {x}')]
            if len(steps) == 1 and len(options) == 1:
                row = {'id': f'r-{n}', 'kind': 'point', 'verbatim': options[0],
                       'marks': steps[0]}
            else:
                trimmed = len(options) - MAX_OPTIONS
                group = {'claimMax': len(steps), 'perOption': steps[0],
                         'options': options[:MAX_OPTIONS]}
                if len(set(steps)) > 1:
                    group['perOptionSteps'] = steps
                if len(steps) == len(options) and trimmed <= 0:
                    notes.append('The scheme pays every one of these; none is optional.')
                if trimmed > 0:
                    notes.append(f'The scheme lists {trimmed} further accepted answer(s) for this '
                                 f'ask, in the order it prints them; a valid answer of your own counts.')
                if it.get('one_of'):
                    # "(Any one: 1 mark)" folded into the rate above it: its
                    # answers are one pick, paid once (see _one_of).
                    start, end, rate = it['one_of']
                    assert trimmed <= 0 and len(set(steps)) == 1, it
                    group['optionMarks'] = [steps[0]] * len(options)
                    group['optionOf'] = [None] * (start + 1) + [start] * (end - start - 1)
                    named = ' and '.join(f'“{o}”' for o in options[start:end])
                    notes.append(f'The scheme prints “{rate}” over {named}: one of them is '
                                 f'paid, never more.')
                row = {'id': f'r-{n}', 'kind': 'anyN',
                       'verbatim': (f'{it["label"]}: the answers the scheme accepts' if it.get('label')
                                    else 'The answers the scheme accepts in full'),
                       'marks': None, 'group': group,
                       **({'openList': True} if trimmed > 0 else {})}
        if n == 1:
            head = [language_note] if language_note else []
            head += [f'For the whole question the scheme prints: “{" ".join(g.split())}”'
                     + ('' if re.search(r'[.!?]$', g.strip()) else '.') for g in general]
            notes = head + notes
        if notes:
            row['contextNote'] = ' '.join(notes)
        rows.append(row)
    return _alone_routes(_partials(rows))


# ------------------------------------------------------------- the paper ---
def _norm(text):
    return ' '.join(re.sub(r"[^\w€%]+", ' ', (text or '').lower()).split())


def question_text(lines, answers=()):
    """(text, choices) from the booklet's English lines.

    A wrapped line joins the one above it; a bullet opens a line of its own.
    A tick-box ask's printed choices are found from the scheme's answer, which
    is one of them: the line it is printed on, and the lines set at the same
    indent either side of it ("True" / "False"; "a boyfriend and girlfriend" …
    "two students"). The question's own lines are set at another indent, by a
    point or more, in every booklet.
    """
    if not lines:
        return '', None
    choices = None
    tick = next((n for n, (t, _x) in enumerate(lines) if TICK.match(t.strip())), None)
    if tick is not None:
        said = [_norm(a) for a in answers if _norm(a)]
        anchor = next((n for n in range(tick + 1, len(lines))
                       if _norm(lines[n][0]) and any(
                           _norm(lines[n][0]) == a or _norm(lines[n][0]) in a.split(' (')[0]
                           or a == _norm(lines[n][0]).rstrip('.') for a in said)), None)
        if anchor is None:
            # The scheme's words for a choice can differ by a bracket ("170
            # million (Euro)" for "170 million Euro"): match without it.
            bare = [_norm(re.sub(r'\([^)]*\)', ' ', a)) for a in answers]
            anchor = next((n for n in range(tick + 1, len(lines))
                           if _norm(lines[n][0]) in bare
                           or _norm(re.sub(r'\([^)]*\)', ' ', lines[n][0])) in bare), None)
        if anchor is not None and lines[anchor][1] is not None:
            # A choice sits within two points of the choice beside it (2026
            # Higher sets "afraid" at 354 and "bored" at 355); the question
            # above them is set further in or out, or ends as a question or
            # a lead-in does ("running group?", "At the end of the
            # conversation,", "The phone call is to:").
            sentence = lines[anchor][0].strip().endswith('.')

            def near(a, b):
                t = lines[b][0].strip()
                return (lines[b][1] is not None and abs(lines[b][1] - lines[a][1]) <= 2.5
                        and not re.search(r'[?:,]$', t) and not TICK.match(t)
                        # a bare choice ("False") under a sentence that ends
                        # with a full stop: the sentence is the statement
                        and (sentence or not t.endswith('.'))
                        # a lead-in breaks off on its article or preposition
                        # ("The telephone call is to a")
                        and not re.search(r'\b(?:a|an|the|to|is|are|of|between|for|says)$', t, re.I))
            lo = hi = anchor
            while lo - 1 > tick and near(lo, lo - 1):
                lo -= 1
            while hi + 1 < len(lines) and near(hi, hi + 1):
                hi += 1
            if hi > lo:
                choices = []
                for t, _x in lines[lo:hi + 1]:
                    t = ' '.join(t.split())
                    # A choice the booklet wraps onto a second line: "he
                    # should discuss this with her" / "and his father".
                    if choices and re.match(r'^(?:and|or|und|oder)\b', t):
                        choices[-1] = f'{choices[-1]} {t}'
                    else:
                        choices.append(t)
                lines = lines[:lo] + lines[hi + 1:]
    # An answer field the booklet rules across both its columns, "Till
    # ______ Daniela ______" (2010 Ordinary): the English column holds only
    # its second half, a name and a rule. It is the answer space, not the ask.
    while lines and re.fullmatch(r'[A-ZÄÖÜ][\w’\'-]*\s*_{3,}', ' '.join(lines[-1][0].split())):
        lines = lines[:-1]
    paras = []
    for text, _x in lines:
        t = ' '.join(text.split())
        if not t:
            continue
        if paras and not t.startswith('•') and (
                not re.search(r'[.?!:]$', paras[-1])
                or (not paras[-1].startswith('•') and not paras[-1].endswith(':'))):
            paras[-1] = f'{paras[-1]} {t}'
        else:
            paras.append(t)
    return '\n'.join(paras), choices


def language_of(rule, asked):
    """The language an answer must be in, from the scheme's part rule and the
    ask's own instruction ("Write down in German")."""
    if re.search(r'\bin German\b', asked or '', re.I):
        return 'German'
    if re.search(r'answers are in English', rule or '', re.I):
        return 'German'
    return 'English or Irish'


def language_note(language, rule):
    quoted = f' The scheme reads: “{rule}”' if rule else ''
    if language == 'German':
        return f'Answer this one in German.{quoted}'
    return f'Answer in English or Irish.{quoted}'


TAGS = os.path.join(ROOT, 'scripts', 'paper-trail', 'topic-tags', 'tags', 'german.json')
AURAL_FILEID = {'hl': 'LC011ALPA00{}.pdf', 'ol': 'LC011GLPA00{}.pdf'}
PART_TITLE = {1: 'First Part', 2: 'Second Part', 3: 'Third Part', 4: 'Fourth Part'}
LEVEL_TITLE = {'hl': 'Higher', 'ol': 'Ordinary'}
LEVEL_WORD = {'hl': 'higher', 'ol': 'ordinary'}


def aural_fileid(year, level, sitting=None):
    fileid = AURAL_FILEID[level].format('BV' if year >= 2019 else 'EV')
    return fileid.replace('.pdf', '-deferred.pdf') if sitting else fileid


def atlas_tags(year, level, sitting=None):
    """{n: tag} for the sitting's listening booklet in the Topic Atlas, whose
    questions are the booklet's four parts ("1" to "4")."""
    with open(TAGS, encoding='utf-8') as fh:
        papers = json.load(fh)
    fileid = aural_fileid(year, level, sitting)
    for p in papers:
        if (p['year'] == year and p['level'] == LEVEL_WORD[level] and p['lang'] == 'ev'
                and p['fileid'] == fileid):
            return {q['n']: q for q in p['q']}
    return {}


def recording(year, sitting=None):
    with open(AUDIO, encoding='utf-8') as fh:
        return next(r for r in json.load(fh) if r['year'] == year and r.get('sitting') == sitting)


def cards(year, level, refuse, card_id, question_ref, concept_for, sitting=None):
    """Every listening card of one sitting; refuse(reason, ref, evidence) for
    an ask that cannot be carded, which then stays open in the census. A
    deferred sitting's cards are "de-2022-hl-deferred-…", cited "… — Deferred
    sitting", on the deferred booklets and recording."""
    P = DePaper(year, level, 'german', sitting)
    S = DeScheme(year, level, 'german', sitting)
    asks, heads, labels = P.aural_ask_lines()
    keys = [(p, i, r) for p, i, r, _t in P.aural_asks()]
    leaves, _rules = scheme_leaves(S, keys)
    tags = atlas_tags(year, level, sitting)
    rec = recording(year, sitting)
    fileid = aural_fileid(year, level, sitting)
    if sitting:
        _id, _ref = card_id, question_ref
        card_id = lambda *a: _id(*a).replace(f'de-{year}-{level}-', f'de-{year}-{level}-deferred-', 1)  # noqa: E731
        question_ref = lambda *a: f'{_ref(*a)} — Deferred sitting'  # noqa: E731
    assert fileid in rec['paperFileids'], (year, level, fileid)
    out = []
    # Romans priced only by the head's list of answer prices: read each, and
    # card them only where their printed prices, in order, are that list.
    derived = {}
    for key, leaf in leaves.items():
        if key[2] and leaf.total is None and (leaf.q_split or leaf.q_total is not None):
            lines_, _pg = asks.get(key, ([], None))
            got_ = leaf_rows(leaf, ' '.join(t for t, _x in lines_))
            derived.setdefault(key[:2], []).append((key[2], got_))
    bad_q = set()
    for qkey, romans in derived.items():
        flat = []
        for roman, got_ in sorted(romans, key=lambda r: ROMANS.index(r[0])):
            if isinstance(got_, str):
                flat = None
                break
            flat += [x['marks'] if x['kind'] in ('point', 'parts') else m
                     for x in got_[0] for m in ([x.get('marks')] if x['kind'] in ('point', 'parts') else x['steps'])]
        leaf0 = leaves[(qkey[0], qkey[1], romans[0][0])]
        romans_in_q = [k for k in keys if k[:2] == qkey and k[2]]
        alone = len(leaf0.q_split or []) <= 1
        if (flat is None or (not alone and flat != list(leaf0.q_split)) or sum(flat) != leaf0.q_total
                or len(romans) != len(romans_in_q)):
            bad_q.add(qkey)
            for roman, _g in romans:
                leaves[(qkey[0], qkey[1], roman)].total = None
    for part, q, roman in keys:
        unit = f'L{part}'
        ref = question_ref(year, level, unit, q, None, roman)
        lines, page = asks.get((part, q, roman), ([], None))
        leaf = leaves.get((part, q, roman))
        if not lines:
            refuse('the listening booklet prints no English ask this reads', ref,
                   f'{year} {level.upper()} listening booklet, part {part} Q{q}')
            continue
        if leaf is None:
            refuse('the scheme prints no block for this listening ask', ref,
                   f'{year} {level.upper()} scheme, listening part {part} Q{q}')
            continue
        if (part, q) in bad_q:
            refuse('the head prints its split as a list of prices the romans\' own rows do not '
                   'match', ref, f'{year} {level.upper()} scheme, listening part {part} Q{q}')
            continue
        printed = ' '.join(t for t, _x in lines)
        got = leaf_rows(leaf, printed)
        if isinstance(got, str):
            refuse(got, ref, f'{year} {level.upper()} scheme, listening part {part} Q{q}'
                             f'{f"({roman})" if roman else ""}')
            continue
        items, general = got
        said = ([it['text'] for it in items if it['kind'] == 'point']
                + [o['text'] for it in items if it['kind'] == 'group' for o in it['options']])
        text, choices = question_text(lines, said)
        # The note form's own field, set on the row of the ask that names it:
        # "• the caller's phone number Rufnummer ______" (2017), "… phone
        # number Rückruf" (2021 Higher).
        text = '\n'.join(FORM_FIELD_TAIL.sub('', line) for line in text.split('\n'))
        tag = tags.get(str(part))
        if tag is None:
            refuse('the Topic Atlas holds no question for this listening part', ref,
                   f'{year} {level.upper()} {fileid}: no Atlas question {part}')
            continue
        # Part II Q1 asks for a note in German. Q2 expressly allows
        # translation. Keep any part rule without applying Q1's instruction.
        if level == 'hl' and part == 2 and q == 2:
            direction = f'Second Part — “{leaf.rule}”' if leaf.rule else ''
        elif re.search(r'\bin German (?:airports|cities)\b', printed, re.I):
            direction = 'Answer in English.' + (f' The scheme reads: “{leaf.rule}”' if leaf.rule else '')
        else:
            direction = language_note(language_of(leaf.rule, printed), leaf.rule)
        rows = mark_rows(items, direction, general)
        # The paper asks for a number of answers the scheme does not pay:
        # "Mention three events." over "Any two: 12 marks: 6, 6" (2013
        # Ordinary). The scheme's count is what the card claims; say so.
        asked_n = re.search(r'\b(?:Mention|Give|Name|Write down)\s+(one|two|three|four|five)\b', text, re.I)
        menus = [r for r in rows if r['kind'] == 'anyN']
        if (asked_n and len(rows) == 1 and len(menus) == 1
                and NUMBER_WORDS[asked_n.group(1).lower()] != menus[0]['group']['claimMax']):
            n_ = menus[0]['group']['claimMax']
            menus[0]['contextNote'] = ' '.join(x for x in (
                menus[0].get('contextNote'),
                f'The paper asks for {asked_n.group(1).lower()}; the scheme pays any '
                f'{[k for k, v in NUMBER_WORDS.items() if v == n_][0]}.') if x)
        head_lines, _hp = heads.get(part, ([], page))
        # The part's own heading ("Second Part") is the source's title; the
        # stem is what the booklet says is played, how often, and in what
        # language to answer.
        stem = ' '.join(' '.join(head_lines[1:]).split())
        if labels.get((part, q)):
            stem = f'{stem} {labels[(part, q)]}'
        terms = ' + '.join(
            str(it['marks']) if it['kind'] in ('point', 'parts')
            else ' + '.join(map(str, it['steps'])) for it in items)
        card = {
            'id': card_id(year, level, unit, q, None, roman),
            'subjectId': 'german',
            'level': LEVEL_WORD[level],
            'year': year,
            'section': unit,
            'topicId': tag['primary'],
            'conceptId': concept_for(TICK_LINE.sub('', text)),
            'questionRef': ref,
            'questionText': text,
            'tariffModel': {'kind': 'fixed'},
            'totalMarks': leaf.total,
            'rows': rows,
            'notes': (f'The scheme prices this ask {leaf.total} marks ({terms}); the listening '
                      f'booklet prints it on page {page}.'),
            'stem': stem,
            'sourceMaterial': {
                'kind': 'source-text',
                'label': 'LISTENING COMPREHENSION TEST',
                'title': f'{PART_TITLE[part]} — Question {q}'
                         + (f'({roman})' if roman else ''),
                'pages': [page],
                # Resolved by build-deck.mjs from Paper Trail's index: the
                # listening booklet is its own SEC document.
                'sourceLabel': 'Aural Paper',
                'attribution': (f'SEC German {year} {LEVEL_TITLE[level]} Level '
                                f'{"deferred " if sitting else ""}Listening '
                                f'Comprehension Test — © State Examinations Commission.'),
                'presentationNote': ('The question page of the listening booklet. '
                                     'Play the recording, then answer.'),
            },
            'audioMaterial': {**rec['source'], 'label': f'{PART_TITLE[part]} · listening'},
        }
        if card['id'] == 'de-2011-hl-l3-3-ii':
            # Scheme p. 6 repeats the question above the two one-mark answers.
            group = rows[0]['group']
            prompt, first, second = group['options']
            assert prompt == text and group['claimMax'] == 2
            group['options'] = [first, second]
        if choices:
            card['questionChoices'] = choices
        out.append(card)
    return out


def main():
    year, level = int(sys.argv[1]), sys.argv[2]
    P = DePaper(year, level, 'german')
    S = DeScheme(year, level, 'german')
    asks, heads, labels = P.aural_ask_lines()
    keys = [(p, i, r) for p, i, r, _t in P.aural_asks()]
    leaves, rules = scheme_leaves(S, keys)
    ok = 0
    for key in keys:
        lines, page = asks.get(key, ([], None))
        printed = ' '.join(t for t, _x in lines)
        leaf = leaves.get(key)
        got = leaf_rows(leaf, printed) if leaf else None
        said = ([it['text'] for it in got[0] if it['kind'] == 'point']
                + [o['text'] for it in got[0] if it['kind'] == 'group' for o in it['options']]
                if isinstance(got, tuple) else [])
        text, choices = question_text(lines, said)
        # The note form's own field, set on the row of the ask that names it:
        # "• the caller's phone number Rufnummer ______" (2017), "… phone
        # number Rückruf" (2021 Higher).
        text = '\n'.join(FORM_FIELD_TAIL.sub('', line) for line in text.split('\n'))
        print(f'== L{key[0]} Q{key[1]}{f"({key[2]})" if key[2] else ""} p{page}: {text[:100]!r}'
              + (f' CHOICES {choices}' if choices else ''))
        if leaf is None:
            print('   REFUSED: no scheme block')
            continue
        if isinstance(got, str):
            print(f'   REFUSED: {got} (total {leaf.total}, default {leaf.default})')
            for l in leaf.lines[:14]:
                print('      |', l)
            continue
        ok += 1
        items, general = got
        lang = language_of(leaf.rule, text)
        for row in mark_rows(items, language_note(lang, leaf.rule), general):
            g = row.get('group')
            print(f"   {row['kind']:9} {row.get('marks')} {row['verbatim'][:90]!r}"
                  + (f" steps={g.get('perOptionSteps') or [g['perOption']] * g['claimMax']} opts={len(g['options'])}" if g else '')
                  + (f" parts={[(p['verbatim'], p['marks']) for p in row['parts']]}" if row.get('parts') else ''))
            if row.get('contextNote'):
                print(f"             note: {row['contextNote'][:160]}")
            if g:
                for o in g['options']:
                    print(f'               - {o[:100]}')
    print(f'{year} {level}: {ok}/{len(keys)} read')


if __name__ == '__main__':
    main()

"""Lift the paper's printed words into every retold Leaving Cert Mathematics ask and stem of one year (24 Dec 2026).

    python3 scripts/markbank/authoring/lift_maths_wording_asks_20261224.py 2013 --show    # old and new, card by card
    python3 scripts/markbank/authoring/lift_maths_wording_asks_20261224.py 2013 --write   # generators, ledgers, deck, record
    python3 scripts/markbank/authoring/lift_maths_wording_asks_20261224.py 2013 --check   # every listed card as recorded
    python3 scripts/markbank/authoring/lift_maths_wording_asks_20261224.py 2013 --write-more   # add cards a later rule finds

Alex, 23 December 2026: "We cannot write questions in our own words." maths_wording_measure_20261223.py
puts every sentence of a card's stem and ask in a class: printed, words (its words printed in that order,
its symbols not read letter for letter), short, retold, or the app's own label ("Part (b)(i):"). A card
is changed here when a sentence of its ask or its stem is retold or a label, or says "the original"
diagram or table where the paper does not.

The ask (the card's question text) is lifted from the text layer by position and font, through the
same reader and glyph repairs as lift_maths_stems_20261129.py (#445) and lift_maths_wording_20261223.py
(batch 1): for a part, the letter's lead-in where it asks something ("Use your graph to estimate the
following:"), then the part's own printed words; a card of several parts takes each part's words with
the paper's own labels, (i), (ii). The setup printed before a part's first ask goes to the stem, by
#445's rule, which is then rebuilt against the new ask (a piece the ask carries is left out of the stem).
A sentence of the old text whose words are the paper's, in order, is kept as it stood: the reader
cannot set a drawn root sign or a stacked fraction, and the old sentence gives the symbols the picture
shows. Tables, labels inside diagrams and answer spaces are left to the printed question picture, which
every card of these years carries; an answer line inside a sentence is written ____.

Every lifted sentence is checked against the paper (each one printed on the card's pages) and against
a second reading of the rendered pages made by eye (reviews/maths-wording-20261224-readings.json, the
same format as batch 1's). Every place the words appear is kept in step: the sittings' generators
(prompt and stem), their ledgers and the authored deck (by running the generators), the corrections
file, the picture's alt text and descriptions, and the record reviews/maths-wording-<year>-20261224.json.
"""
import ast
import collections
import glob
import json
import os
import re
import subprocess
import sys
import unicodedata

AUTH = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(AUTH)))
sys.path.insert(0, AUTH)
import lift_maths_wording_20261223 as W  # noqa: E402  (its reader patches: letters printed twice, editions)
import maths_wording_measure_20261223 as M  # noqa: E402

L = W.L
STAMP = '24 Dec 2026'
YEAR = next((int(a) for a in sys.argv[1:] if a.isdigit()), 2013)
RECORD = os.path.join(AUTH, 'reviews', f'maths-wording-{YEAR}-20261224.json')
READINGS = [os.path.join(AUTH, 'reviews', n) for n in ('maths-wording-20261223-readings.json',
                                                        'maths-wording-20261224-readings.json')]
GENERATORS = os.path.join(AUTH, 'maths')
BAD = {'retold', 'label'}

# Printed matter inside a question that is not running text: rows and headings of tables and forms
# find_tables does not see as a grid. Each pattern is a whole printed line, checked on the page.
EXCLUDE = {
    ('LC003BLP100EV', 2013): [r'^Number Natural numbers', r'^Flight Mon Tues Wed Thur Fri'],      # FL P1 Q2, Q8
    ('LC003BLP130EV', 2013): [r'^Number Natural numbers', r'^Flight Mon Tues Wed Thur Fri'],      # FL P1 (Project) Q2, Q9
    ('LC003BLP200EV', 2013): [r'^Is in blood group', r'^Has blood which is rhesus negative$', r'^Not in blood group O$',
                              r'^Starters$', r'^Melon$', r'^Soup$', r'^Goats cheese salad$', r'^Smoked salmon$'],  # Q2, Q3's menu
    ('LC003ALP200EV', 2013): [r'^A line with a slope of 2\.$', r'^A line which intersects the y-axis at',
                              r'^A line which makes equal intercepts on the axes\.$',
                              r'^A line which makes an angle of 150° with the positive sense of the x-axis\.$',
                              r'^Two lines which are perpendicular to each other\.$',      # HL P2 Q3(a)'s table
                              r'^In-flight spend \(euro\)$'],                               # Q7(f)'s table heading
}
EXCLUDE[('LC003BLP230EV', 2013)] = EXCLUDE[('LC003BLP200EV', 2013)]
EXCLUDE[('LC003ALP230EV', 2013)] = EXCLUDE[('LC003ALP200EV', 2013)]
for _k, _v in EXCLUDE.items():
    L.EXCLUDE[_k] = list(L.EXCLUDE.get(_k, [])) + _v


# --- The cards ----------------------------------------------------------------------------------
def load_cards():
    out, span = [], collections.defaultdict(set)
    for path in sorted(glob.glob(os.path.join(L.REVIEWS, f'{YEAR}-*.json'))):
        with open(path, encoding='utf-8') as f:
            d = json.load(f)
        for c in d['cards']:
            out.append(dict(id=c['id'], ledger=os.path.relpath(path, ROOT), year=d['year'], level=d['level'],
                            paper=d['paperFileid'], sourcePages=c['sourcePages'],
                            printedParts=c.get('printedParts'), stem=c.get('stem'), qt=c.get('questionText')))
            span[M.qnum(c['id'])] |= set(c['sourcePages'])
    for r in out:
        r['question'] = sorted(span[M.qnum(r['id'])])
    return out


R = load_cards()
BY_ID = {r['id']: r for r in R}
PINNED, BEFORE = {}, {}
if os.path.exists(RECORD):
    with open(RECORD, encoding='utf-8') as _f:
        for _e in json.load(_f)['cards']:
            PINNED[_e['id']] = (_e['stemAfter'], _e['askAfter'])
            BEFORE[_e['id']] = (_e['stemBefore'], _e['askBefore'])
with open(os.path.join(ROOT, 'scripts/markbank/authored/maths.json'), encoding='utf-8') as _f:
    AUTHORED = {c['id']: c for c in json.load(_f)}


def before(r):
    """The card as it stood before this lift: (stem, ask)."""
    return BEFORE.get(r['id'], (r['stem'], r['qt']))


def classes(r, stem, ask):
    hs = M.hay(r['paper'].removesuffix('.pdf'), r['year'], r['question'])
    return {f: M.classify(t, hs) if t else [] for f, t in (('stem', stem), ('ask', ask))}


# Lines too short for the measure to judge ("short": under three words it can compare), each read on the
# page, 26 Dec 2026. The measure cannot tell a short retelling from notation, so the first run of this
# lift (24 Dec) left them; a line the paper does not print is changed like a retold one (--write-more).
# Each goes into the record with what the page shows.
SHORT_LINES = {
    'Given |XY| = 2 cm, find |X′Y′|.': ('retold',
        'LC003BLP200EV and LC003BLP230EV page 11 print "(b) (i) The length | XY | = 2cm. Find the length | X′Y′ |."'),
    'Given |Z′Y′| = 8 cm, find |ZY|.': ('retold',
        'LC003BLP200EV and LC003BLP230EV page 11 print "(ii) The length | Z′Y′| = 8cm. Find the length | ZY |."'),
    'Find k.': ('retold',
        'LC003ALP200EV and LC003ALP230EV page 18 print "|YP | = 4, | PZ | = 8 and |PX | = k. Find the value of k."'),
    'Prove that |∠ABQ| + |∠BCR| + |∠CAP| = 90°.': ('printed',
        'LC003GLP200EV and LC003GLP230EV page 11 print these words; the text layer reads the diagram\'s label Q '
        'into the line ("Prove that Q | ∠ABQ | ...").'),
    'y = −¼(2x − 7);': ('printed',
        'LC003ALP200EV and LC003ALP230EV page 6: the table of six lines prints "k  y = −1/4 (2x − 7)", the '
        'fraction stacked; the card sets the table row by row.'),
    'and Mrs.': ('printed',
        'LC003BLP100EV page 10 and LC003BLP130EV page 12: "Mr. and Mrs. Murphy", cut after "Mr." by the '
        'measure\'s sentence splitter.'),
    'Find tan 35°.': ('printed',
        'LC003BLP200EV and LC003BLP230EV page 16 print "(a) (i) Find tan 35°."; the text layer draws each line '
        'in overlapping pieces and doubles a letter at a join ("tan335°").'),
}


def bad(cls):
    return any(k in BAD or (k == 'short' and SHORT_LINES.get(s, ('',))[0] == 'retold') or M.ORIGINAL.search(s)
               for s, k in cls)


# --- The lift -----------------------------------------------------------------------------------
def piece(recs):
    return L.Piece(recs).text if recs else ''


def label(addr, i):
    """The paper's own label for one of a card's several parts: (b), (ii), (b)(i)."""
    lets = {a[1] for a in addr}
    q, let, rom = addr[i]
    if len(lets) > 1:
        return f'({let})' + (f'({rom})' if rom else '')
    return f'({rom})' if rom else (f'({let})' if let else '')


def tidy(t):
    """Answer lines as ____; spaces collapsed; the line break after a displayed formula kept (#445)."""
    t = unicodedata.normalize('NFC', t or '')   # the text layer's U+0387 is the decimal point, U+00B7
    t = re.sub(r'_{3,}', '____', t)
    t = re.sub(r'____\s+(?=[.,;:?])', '____', t)
    # spacing the text layer's joins get wrong, measured on the 2013 papers: a function name set against its
    # angle ("tan" 375.5-390.2, "56" from 391.9, a thin space), a word against a function's name
    # ("functionC(x)"), a subscript against the next word (the span " and" starts inside "l₁"), a
    # coefficient set apart from its variable ("4" to 205.7, "y" from 207.1), and a sign before a number
    # after a word or a relation ("for − 2 ≤ x", "x = − 4/3")
    t = re.sub(r'\b(sin|cos|tan)(?=\d)', r'\1 ', t)
    t = re.sub(r'(?<=[a-z]{3})(?=[A-Z]\()', ' ', t)
    t = re.sub(r'(?<=[₀-₉])(?=[a-z]{2,}\b)', ' ', t)
    t = re.sub(r'(?<=\d) (?=[xyz] [−+=])', '', t)
    t = re.sub(r'(\b(?:for|at|and|is|of)|[=,≤<≥>]) − (?=[\dπ])', r'\1 −', t)
    return '\n'.join(' '.join(x.split()) for x in t.split('\n') if x.strip())


# --- Mending the reader's drops, by position ----------------------------------------------------
# The reader drops a line it takes for a diagram's label or a table cell. Three such lines belong to the
# part's own sentence, and each is put back where it is printed, only when the part's last line leaves the
# sentence open: the end of the sentence on the next line (inside a diagram's grid, FL P2 Q6(a): "show
# the" / "line l₁."), an answer line on the same line ("... return flight is" / "____."), and a formula
# displayed under a lead-in that ends in ':' or ';' (FL P1 Q8(b): "Solve the simultaneous equations;").
MENDED = collections.defaultdict(list)   # (fileid, year, q, letter, roman) -> the lines put back
_MENDED_PAPERS = set()
_seg_for = L.seg_for


def seg_for(fid, year):
    S = _seg_for(fid, year)
    if (fid, year) not in _MENDED_PAPERS:
        _MENDED_PAPERS.add((fid, year))
        for q, s in S.items():
            for d in s['dropped']:
                let, rom, rec = d[0], d[1], tuple(d[2:])
                tgt = (s['parts'].get((let, rom)) if rom else s['letters'].get(let)) if let else None
                if not tgt or rec[0] != tgt[-1][0]:
                    continue
                last, t = tgt[-1], rec[3].strip()
                pt, dy = last[3].rstrip(), rec[1] - last[1]
                is_disp = len(last) > 8 and last[8] == 'display'
                if not re.search(r'[.?!:;]$', pt) and abs(dy) <= 2 and rec[2] > last[2] and re.fullmatch(r'_{3,}\s*[.?]?', t):
                    pass
                elif not re.search(r'[.?!:;]$', pt) and not is_disp and 0 < dy <= 18 and rec[2] <= 150 and re.search(r'[A-Za-z]{2,}', t):
                    pass
                elif (re.search(r'[:;]$', pt) or is_disp) and 0 < dy <= 24 and rec[2] >= 150 and '=' in t \
                        and not re.search(r'[A-Za-z]{4,}', t):
                    rec = rec[:8] + ('display',)
                else:
                    continue
                tgt.append(rec)
                MENDED[(fid, year, q, let, rom)].append(t)
    return S


L.seg_for = seg_for


def cut_untold(text):
    """Leave out each sentence the text layer cannot give: a glyph it does not resolve, or a tall bracket set
    from a stack of pieces (a function defined in two pieces). The picture shows it; the record lists it."""
    keep, cut = [], []
    for x in M.sentences(text or ''):
        if re.search(r'[\ue000-\uf8ff]', x) or x.count('{') != x.count('}'):
            cut.append(x)
        else:
            keep.append(x)
    return ' '.join(keep) or None, cut


def next_page(s, let, own):
    """The words a part sends to the next page ("The effect ... of each of the hormones is described on the
    next page", 2013 HL P2 Q2(b)): the reader files the left column there with the question's shared lines,
    as it has no label of its own. Only for a part that says so, and only the lines of the page after its own."""
    recs = s['letters'].get(let, [])
    if 'on the next page' not in own or not recs:
        return ''
    pg = recs[-1][0] + 1
    return piece([x for x in s['shared'] if x[0] == pg])


def new_ask(r):
    """The card's ask in the paper's words: see the module's note."""
    fid = r['paper'].removesuffix('.pdf')
    L.CUR[0] = (fid, r['year'])
    addr = L.addresses(r)
    s = L.seg_for(fid, r['year'])[addr[0][0]]
    multi = len(addr) > 1
    out, led = [], set()
    for i, (q, let, rom) in enumerate(addr):
        tag = (label(addr, i) + ' ') if multi else ''
        if let is None and rom is None:
            own = piece(s['open'])
        elif rom is None:
            own = piece(s['letters'].get(let, []))
            own = ' '.join(x for x in (own, next_page(s, let, own)) if x)
        else:
            lead = piece(s['letters'].get(let, [])) if let else ''
            la = L.split_setup(lead)[1] if lead else ''
            if la and let not in led:
                led.add(let)
                out.append(la)
            own = piece(s['parts'].get((let, rom), []))
            if la:
                out.append(tag + own)
                continue
        # the first part's setup goes to the stem (#445); a later part's stays with it, in order
        ask = L.split_setup(own)[1] if i == 0 else own
        out.append(tag + (ask or own))
    return tidy(' '.join(x for x in out if x.strip()))


def skel(t):
    """A sentence's letters, figures and stops in order: what a retelling changes and a symbol does not."""
    return re.sub(r'[^A-Za-z0-9.,;:?!]', '', t)


def same_letters(new, old):
    """The old sentence differs from the lifted one only in its symbols and spacing (∛264·3 for the reader's
    √(³ 264·3)), or it carries on where the text layer gives out with a formula alone, every letter in it a
    single variable (the parametric equations of 2013 HL P1 Q7(b), set in the Symbol font). M.words alone
    passes "Find h, the height of the balloon." for the printed "Find the height, h, of the balloon.", and
    "Explain your answer to (d)(i)." for the printed "Explain your answer."; this does not."""
    a, b = skel(new), skel(old)
    if a == b:
        return True
    if new.rstrip()[-1:] in '.?!:;' or not b.startswith(a):
        return False
    rest = re.findall(r'[A-Za-z]+', old[len(new.rstrip()):])
    # a stop alone is not a formula: the paper prints "Sample space" and "Mutually exclusive events" bare
    return bool(rest) and all(len(w) == 1 for w in rest)


def keep_old(new, old_cls):
    """The new text, each sentence whose words are those of a sentence of the old text that the paper
    prints (class printed or words) put back as the old text had it: its symbols as the picture shows them."""
    pool = [(M.words(s), s) for s, k in old_cls if k in ('printed', 'words') and M.words(s)]
    out, kept = [], []
    for s in M.sentences(new):
        hit = next((o for w, o in pool if w == M.words(s) and same_letters(s, o)), None)
        out.append(hit or s)
        if hit:
            kept.append(hit)
    return ' '.join(out), kept


def printed(cls):
    return all(k == 'printed' for s, k in cls)


def plan():
    out = {}
    for r in R:
        old_stem, old_ask = before(r)
        cls = classes(r, old_stem, old_ask)
        bad_s, bad_a = bad(cls['stem']), bad(cls['ask'])
        if not (bad_s or bad_a):
            continue
        reps, kept = set(), []
        ask = old_ask
        # a card in the lift takes the paper's words in both fields unless the old field is printed as it
        # stands: its words only near the paper's ("Line l₂ is ..." for "The line l₂ is ...") repeat the
        # other field once that is lifted
        if not printed(cls['ask']):
            ask, k = keep_old(tidy(W.unit_spaces(r, new_ask(r), reps)), cls['ask'])   # tidy again: a variable is no unit
            kept += k
        lifted, rs, glyph, pages = L.new_stem(dict(r, qt=ask))
        reps |= set(rs)
        lifted, cut = cut_untold(tidy(W.unit_spaces(r, tidy(lifted), reps)) or None)
        stem = old_stem
        repeats = stem and any(L.squash(x) and L.squash(x) in L.squash(ask) for x in L.sentences(stem))
        if not printed(cls['stem']) or ask != old_ask or repeats:
            stem, k = keep_old(lifted, cls['stem']) if lifted else (None, [])
            kept += k
        else:
            cut = []
        q = L.addresses(r)[0][0]
        mended = [t for a in L.addresses(r) for t in MENDED.get((r['paper'].removesuffix('.pdf'), r['year'], q, a[1], a[2]), [])]
        if (stem or None, ask) == (old_stem or None, old_ask):
            continue   # the paper's words already (2013 HL P1 Project Q5 prints "original" itself)
        if mended:
            reps.add('line put back by position')
        out[r['id']] = dict(oldStem=old_stem, oldAsk=old_ask, stem=stem or None, ask=ask,
                            retold=[f for f, b in (('stem', bad_s), ('ask', bad_a)) if b],
                            classes={f: [[s, k] for s, k in v] for f, v in cls.items() if v},
                            kept=kept, cut=cut, mended=mended, repairs=sorted(reps), glyph=glyph, pages=pages)
    return out


# --- The checks ---------------------------------------------------------------------------------
QUESTIONS = sorted({W.qkey(r) for r in R})


def readings():
    jobs = {}
    for path in READINGS:
        if os.path.exists(path):
            with open(path, encoding='utf-8') as f:
                jobs.update({j['job']: j for j in json.load(f)['jobs']})
    out = {}
    for k in QUESTIONS:
        name = f'{k[0]}-q{k[1]}'
        if name in jobs:
            out[k] = jobs[name]
        elif name in W.SAME_AS and W.SAME_AS[name] in jobs:
            other = W.SAME_AS[name]
            ok = re.match(r'(.*)-q(\d+[ab]?)$', other).groups()
            assert W.question_text(k) == W.question_text(ok), (name, other)
            out[k] = jobs[other]
    # a project paper that reprints a common question word for word is checked against that one reading
    for k in QUESTIONS:
        if k in out:
            continue
        for ok in QUESTIONS:
            if ok in out and ok != k and W.question_text(k) == W.question_text(ok):
                out[k] = out[ok]
                TWINS[f'{k[0]}-q{k[1]}'] = f'{ok[0]}-q{ok[1]}'
                break
    return out


TWINS = {}


LABELS = r'(?:(?<=\s)|^)\((?:[a-h]|i{1,3}|iv|vi{0,3}|ix|x)\)(?:\((?:i{1,3}|iv|vi{0,3}|ix|x)\))?(?=\s)'


# Differences between a lift and its second reading settled from the paper: the lifted sentence, and what
# the paper shows. Each goes into the record.
SETTLED = {
    'The blood in each group is further classed as either rhesus positive (+) or rhesus negative (₋).':
        'LC003BLP200EV page 4 (and LC003BLP230EV, which reprints the question): the text layer sets the sign in '
        '"rhesus negative (₋)" as U+208B SUBSCRIPT MINUS in LucidaSansUnicode, at the size and baseline of the '
        'words round it, in the sentence and in the table; the reading wrote a hyphen. The printed character stays.',
    '4 | 3 = 43':
        'LC003BLP200EV page 7 (and LC003BLP230EV): "Key:   4 | 3 = 43" is printed in the text layer under the '
        'stem-and-leaf plot, in the body font, at 12pt; the reading left it with the plot. The key is printed '
        'words of the question and stays.',
}


# Asks that end as the paper ends them, with no stop: the terms 2013 HL P2 Q1(a) lists under "Explain each
# of the following terms:" (LC003ALP200EV and LC003ALP230EV page 3: "Sample space", "Mutually exclusive
# events" bare, "(iii) Independent events." with its stop).
BARE = {'Explain each of the following terms: Sample space',
        'Explain each of the following terms: Mutually exclusive events'}


def unread(text, job, kept):
    """The sentences of a lifted text the second reading does not have (a sentence kept from the old
    text is not a lift)."""
    whole = L._norm((job.get('opening', '') + ' ' + ' '.join(p['text'] for p in job['parts'])).translate(W.FOLD))
    whole = whole.replace('____', '')
    out = []
    for s in L._sentences(text or ''):
        if s in kept or s in SETTLED:
            continue
        # the reading writes each part's words under its label, and leaves out bullets and answer lines
        bits = [b for b in re.split(LABELS + r'|▪', s) if b and b.strip()]
        if any(L._norm(b.translate(W.FOLD)).replace('____', '').strip() not in whole for b in bits):
            out.append(s)
    return out


def checks(P):
    problems = collections.defaultdict(list)
    jobs = readings()
    by_key = collections.defaultdict(set)
    for cid, p in P.items():
        r = BY_ID[cid]
        hs = M.hay(r['paper'].removesuffix('.pdf'), r['year'], r['question'])
        for f in ('stem', 'ask'):
            new = p[f] or ''
            if f == 'ask' and not new.strip():
                problems[cid].append('no ask')
            if new == (p['oldStem'] if f == 'stem' else p['oldAsk']):
                continue
            # every sentence lifted is on the card's pages: letter for letter, or its words in that order
            # where the reader set a symbol the text layer does not (a subscript, ℝ, a prime)
            for s, k in M.classify(new, hs):
                if s in p['kept'] or k in ('printed', 'words'):
                    continue
                # a list the paper prints under one lead-in, by its labels or bullets: each item on its own
                bits = [b for b in re.split(LABELS + r'|▪', s) if b and b.strip()]
                if all(any(' ' + ' '.join(M.words(b)) + ' ' in w for _, w in hs) for b in bits):
                    continue
                problems[cid].append(f'{f} {k}: {s}')
            if M.ORIGINAL.search(new) and not any(M.ORIGINAL.search(s) and k == 'printed' for s, k in M.classify(new, hs)):
                problems[cid].append(f'{f} says "original"')
            if re.search(r'[\ue000-\uf8ff]', new):
                problems[cid].append(f'{f}: an unread private-use glyph')
        # a single part's sentence must close; a list of parts the paper prints without stops may not
        if p['ask'] and len(L.addresses(r)) == 1 and not re.search(r'[.?!:;)”"]$|____$', p['ask']) \
                and p['ask'] not in BARE:
            problems[cid].append('the ask stops mid-sentence: ' + p['ask'][-60:])
        job = jobs.get(W.qkey(r))
        if job is None:
            problems[cid].append('no second reading')
        else:
            for f in ('stem', 'ask'):
                if p[f] != (p['oldStem'] if f == 'stem' else p['oldAsk']):
                    for s in unread(p[f], job, p['kept']):
                        problems[cid].append(f'second reading differs ({f}): {s}')
        key = AUTHORED[cid].get('questionFigureKey')
        if key:
            by_key[key].add((p['stem'], p['ask']))
    for key, v in by_key.items():
        if len(v) > 1:
            for cid, p in P.items():
                if AUTHORED[cid].get('questionFigureKey') == key:
                    problems[cid].append('cards sharing a picture differ')
    return dict(problems)


# --- Writing: generators, ledgers, deck, corrections, picture text, record ---------------------------
# A generator's A() call is found by running the generator with the paper's A, C and D recording what
# each call passes and from which line, so a prompt built in a loop or from a shared variable is read as
# Python reads it, not guessed from the source.
RECORDER = r'''
import json, os, runpy, sys
path = os.path.abspath(sys.argv[1])
sys.argv = [path]   # a generator given an argument writes its quotes to it
sys.path.insert(0, os.path.dirname(path))
import review_lib
out = {}
import inspect
def recording(make):
    sig = inspect.signature(make)
    def rec(self, *a, **kw):
        got = sig.bind(self, *a, **kw).arguments
        fr = sys._getframe(1)
        while fr is not None and not (fr.f_code.co_name == '<module>' and os.path.abspath(fr.f_code.co_filename) == path):
            fr = fr.f_back
        out.setdefault(got['suffix'], []).append([fr.f_lineno, got['prompt'], got.get('stem')])
        return make(self, *a, **kw)   # the card is still made, so the generator's own code after it runs
    return rec
for k in ('A', 'C', 'D'):
    setattr(review_lib.Paper, k, recording(getattr(review_lib.Paper, k)))
for k in ('check', 'review', 'apply'):
    setattr(review_lib.Paper, k, lambda self, *a, **kw: None)
failed = None
try:
    runpy.run_path(path, run_name='__main__')
except SystemExit:
    pass
except Exception:   # the generator's own totals checks need the real cards; they run after its last call
    tb = sys.exc_info()[2]
    while tb.tb_next is not None and os.path.abspath(tb.tb_frame.f_code.co_filename) != path:
        tb = tb.tb_next
    failed = tb.tb_lineno
print(json.dumps({'calls': out, 'failedAt': failed}, ensure_ascii=False))
'''


def record_calls(path):
    run = subprocess.run([sys.executable, '-c', RECORDER, path], cwd=ROOT, capture_output=True, text=True)
    assert run.returncode == 0, (path, run.stderr[-1500:])
    got = json.loads(run.stdout.strip().splitlines()[-1])
    out = got['calls']
    if got['failedAt'] is not None:   # only a check after the last call may fail
        assert all(v[-1][0] < got['failedAt'] for v in out.values()), (path, got['failedAt'])
        assert '\n'.join(open(path, encoding='utf-8').read().split('\n')[got['failedAt'] - 1:]).lstrip().startswith('assert'), path
    for suffix, recs in out.items():
        assert len(recs) == 1, (path, suffix, 'made twice')
    return {s: dict(line=v[0][0], prompt=v[0][1], stem=v[0][2]) for s, v in out.items()}


def rewrite_fields(path, prefix, items):
    """items: {suffix: {'prompt': new, 'stem': new}}, the fields that change. Each A() call takes its
    card's new words as a literal; a call made in a loop takes one literal when every route it makes
    that is still in the deck gets the same words, else a {route: words}.get(route, old) lookup.
    Returns the new source and the variables no call uses any more (removed)."""
    with open(path, encoding='utf-8') as f:
        src = f.read()
    tree = ast.parse(src)
    def maker(n):   # the generator's own A(), or the paper's p.A / p.C / p.D called directly
        if isinstance(n.func, ast.Name) and n.func.id in ('A', 'C', 'D'):
            return n.func.id
        if isinstance(n.func, ast.Attribute) and n.func.attr in ('A', 'C', 'D') and isinstance(n.func.value, ast.Name):
            return 'p.' + n.func.attr
    calls = [n for n in ast.walk(tree) if isinstance(n, ast.Call) and maker(n)]
    index = {}
    for fn in tree.body:
        if isinstance(fn, ast.FunctionDef) and fn.name in ('A', 'C', 'D'):
            names = [a.arg for a in fn.args.args]
            index[fn.name] = {'prompt': names.index('prompt'), 'stem': names.index('stem')}
    rec = record_calls(path)
    routes = collections.defaultdict(dict)
    for suffix, v in rec.items():
        hit = [n for n in calls if n.lineno <= v['line'] <= n.end_lineno]
        assert len(hit) == 1, (path, suffix, v['line'], len(hit))
        routes[hit[0]][suffix] = v
    for suffix, fields in items.items():
        assert suffix in rec, (path, suffix, 'no call makes it')
    spans, retired = [], {}
    for node, rs in routes.items():
        listed = {s: items[s] for s in rs if s in items}
        if not listed:
            continue
        at = index.get(maker(node), {'prompt': 7, 'stem': 8})   # Paper.A/C/D, less self
        for field in ('prompt', 'stem'):
            moving = {s: v[field] for s, v in listed.items() if field in v}
            if not moving:
                continue
            kw = [k for k in node.keywords if k.arg == field]
            expr = kw[0].value if kw else (node.args[at[field]] if len(node.args) > at[field] else None)
            others = [s for s in rs if s not in moving and prefix + s in BY_ID]
            if len(set(moving.values())) == 1 and not others:
                text = repr(next(iter(moving.values())))
                for s in rs:   # a retired route the same call makes takes the same printed words
                    if s not in moving:
                        retired.setdefault(s, {})[field] = text and next(iter(moving.values()))
            else:
                old = ast.get_source_segment(src, expr) if expr is not None else 'None'
                text = '{%s}.get(%s, %s)' % (', '.join('%r: %r' % kv for kv in sorted(moving.items())),
                                             ast.get_source_segment(src, node.args[0]), old)
            if expr is not None:
                spans.append((expr.lineno, expr.col_offset, expr.end_lineno, expr.end_col_offset, text))
            else:
                last = max(list(node.args) + [k.value for k in node.keywords], key=lambda n: (n.end_lineno, n.end_col_offset))
                spans.append((last.end_lineno, last.end_col_offset, last.end_lineno, last.end_col_offset,
                              f',{field}=' + text))
    lines = src.encode('utf-8').split(b'\n')
    for l0, c0, l1, c1, text in sorted(spans, reverse=True):
        head, tail = lines[l0 - 1][:c0], lines[l1 - 1][c1:]
        lines[l0 - 1:l1] = [head + text.encode('utf-8') + tail]
    out = b'\n'.join(lines).decode('utf-8')
    tree = ast.parse(out)
    used = {n.id for n in ast.walk(tree) if isinstance(n, ast.Name) and isinstance(n.ctx, ast.Load)}
    removed, drop = [], []
    for stmt in tree.body:
        if (isinstance(stmt, ast.Assign) and len(stmt.targets) == 1 and isinstance(stmt.targets[0], ast.Name)
                and stmt.targets[0].id not in used and isinstance(stmt.value, (ast.Constant, ast.BinOp))
                and stmt.targets[0].id.islower()):
            removed.append(stmt.targets[0].id)
            drop.append((stmt.lineno, stmt.end_lineno))
    if drop:
        lines = out.split('\n')
        for l0, l1 in sorted(drop, reverse=True):
            del lines[l0 - 1:l1]
        out = '\n'.join(lines)
        ast.parse(out)
    return out, removed, rec, retired


def apply(P):
    authored_rel = 'scripts/markbank/authored/maths.json'
    authored, _ = L._load(authored_rel)
    before_auth = {c['id']: c for c in authored}
    for cid, p in P.items():
        assert (before_auth[cid].get('stem'), before_auth[cid]['questionText']) == (p['oldStem'], p['oldAsk']), cid
    ledgers_before = {rel: L._load(rel)[0] for rel in sorted({BY_ID[c]['ledger'] for c in P})}

    def want(c, cid):
        c = dict(c)
        L._set_stem(c, P[cid]['stem'])
        c['questionText'] = P[cid]['ask']
        return c

    # 1. The generators: each card's prompt and stem, checked by running the generator in record mode
    # before and after; then a real run rewrites the ledger and the authored deck.
    by_gen = collections.defaultdict(dict)
    for cid, p in P.items():
        path, suffix = W.generator_for(cid)
        assert path, (cid, 'no generator')
        f = {}
        if p['ask'] != p['oldAsk']:
            f['prompt'] = p['ask']
        if (p['stem'] or None) != (p['oldStem'] or None):
            f['stem'] = p['stem']
        by_gen[path][suffix] = f
    removed = {}
    for path, items in sorted(by_gen.items()):
        prefix = next(c[:-len(s)] for c in P for s in items if c.endswith('-q' + s) and W.generator_for(c)[0] == path)
        out, gone, rec, retired = rewrite_fields(path, prefix, items)
        assert not set(retired) & set(items) and not any(prefix + s in BY_ID for s in retired), path
        with open(path, encoding='utf-8') as f:
            old_src = f.read()
        with open(path, 'w', encoding='utf-8') as f:
            f.write(out)
        now = record_calls(path)
        assert set(now) == set(rec), path
        for s, v in rec.items():
            exp = dict(v, **items.get(s, {}), **retired.get(s, {}))
            assert (now[s]['prompt'], now[s]['stem'] or None) == (exp['prompt'], exp['stem'] or None), (path, s)
        removed[os.path.relpath(path, ROOT)] = gone
        try:
            W.run_generator(path)
        except AssertionError:
            with open(path, 'w', encoding='utf-8') as f:
                f.write(old_src)
            raise
    # Nothing but the listed stems and asks may have moved in the ledgers or the authored deck.
    authored, _ = L._load(authored_rel)
    after_auth = {c['id']: c for c in authored}
    assert set(after_auth) == set(before_auth)
    for cid, c in after_auth.items():
        assert c == (want(before_auth[cid], cid) if cid in P else before_auth[cid]), cid
    for rel, data in ledgers_before.items():
        now = L._load(rel)[0]
        data = dict(data, cards=[want(c, c['id']) if c['id'] in P else c for c in data['cards']])
        assert now == data, (rel, [k for k in set(now) | set(data) if now.get(k) != data.get(k)])

    # 2. The corrections file records each change (a batch 1 entry keeps its reason and gains this one).
    corrections, raw_c = L._load('scripts/markbank/card-corrections.json')
    for cid, p in P.items():
        r = BY_ID[cid]
        pages = ', '.join(str(n) for n in (p['pages'] or r['sourcePages']))
        fields = [f for f, o, n in (('question text', p['oldAsk'], p['ask']), ('stem', p['oldStem'], p['stem']))
                  if (o or None) != (n or None)]
        reason = (f'{STAMP}: the {" and the ".join(fields)} retold the question in the app\'s words. Restored word for '
                  f'word from the paper ({r["paper"]}, page {pages}): the part\'s printed words'
                  + (' and the setup printed before it' if 'stem' in fields else '')
                  + ', lifted from the text layer by lift_maths_wording_asks_20261224.py'
                  + (' with glyphs repaired by font and position' if p['glyph'] else '')
                  + ' and checked against a second reading of the rendered page; tables and diagrams are in the '
                    'printed question picture. Rule of 23 Dec 2026: no question in our own words. Ids, marks and '
                    'rows unchanged.')
        e = corrections['maths'].setdefault(cid, {'reason': '', 'set': {}})
        assert set(e) <= {'reason', 'set'} and set(e['set']) <= {'stem'}, cid
        e['reason'] = (e['reason'] + ' ' if e['reason'] else '') + reason
        if 'stem' in fields or 'stem' in e['set']:
            e['set']['stem'] = p['stem']
        if 'question text' in fields:
            e['set']['questionText'] = p['ask']
    L._save('scripts/markbank/card-corrections.json', corrections, 1, raw_c)

    # 3. The question picture's alt text, its description in the catalogue and the overrides: the
    # printed stem, then the printed ask, as #445 wrote them.
    figures, raw_f = L._load('components/MarkBank/figures.json')
    overrides, raw_o = L._load('scripts/markbank/authoring/maths_qfig_overrides.json')
    catalogue_rel = 'scripts/markbank/authored/maths-question-figures-catalogue.json'
    with open(os.path.join(ROOT, catalogue_rel), encoding='utf-8') as f:
        catalogue = f.read()
    done, odd = {}, []
    for cid, p in P.items():
        text = (p['stem'] + ' ' if p['stem'] else '') + p['ask']
        old = (p['oldStem'] + ' ' if p['oldStem'] else '') + p['oldAsk']
        if cid in overrides:
            if overrides[cid].get('description') != old:
                odd.append((cid, 'overrides', overrides[cid].get('description')))
            overrides[cid]['description'] = text
        key = before_auth[cid].get('questionFigureKey')
        if not key:
            continue
        if key in done:
            assert done[key] == text, (key, cid)
            continue
        done[key] = text
        assert figures[key]['alt'].startswith(L.PREFIX + (p['oldStem'] + ' ' if p['oldStem'] else '')), (cid, key)
        if figures[key]['alt'] != L.PREFIX + old:
            odd.append((cid, 'alt', figures[key]['alt']))
        n = catalogue.count(f'"file": "{key}.png"')
        if n:
            assert n == 1, key
            at = catalogue.index(f'"file": "{key}.png"')
            start = catalogue.index('"description": ', at)
            end = catalogue.index('\n', start)
            value = catalogue[start + len('"description": '):end]
            trail = ',' if value.endswith(',') else ''
            assert json.loads(value.rstrip(',')) == figures[key]['alt'], key
            catalogue = (catalogue[:start] + '"description": '
                         + json.dumps(L.PREFIX + text, ensure_ascii='\\u' not in value) + trail + catalogue[end:])
        figures[key]['alt'] = L.PREFIX + text
    json.loads(catalogue)
    L._save('components/MarkBank/figures.json', figures, 1, raw_f)
    L._save('scripts/markbank/authoring/maths_qfig_overrides.json', overrides, 2, raw_o)
    with open(os.path.join(ROOT, catalogue_rel), 'w', encoding='utf-8') as f:
        f.write(catalogue)
    write_record(P, removed, odd)


ADDED = '2026-12-26'   # --write-more: the day cards were added to a written record (SHORT_LINES)


def write_record(P, removed, odd):
    jobs = readings()
    cards = []
    for cid in sorted(P):
        r, p = BY_ID[cid], P[cid]
        cards.append({'id': cid, 'year': r['year'], 'level': r['level'], 'questionRef': ', '.join(r['printedParts']),
                      'paperFile': r['paper'], 'paperPages': p['pages'] or r['sourcePages'],
                      'retold': p['retold'], 'stemBefore': p['oldStem'], 'stemAfter': p['stem'],
                      'askBefore': p['oldAsk'], 'askAfter': p['ask'], 'glyphRepaired': p['glyph'],
                      'repairs': [x for x in p['repairs'] if x != 'order'],
                      'secondReading': 'agrees' if W.qkey(r) in jobs else None,
                      **({'keptFromOld': p['kept']} if p['kept'] else {}),
                      **({'cutAsUnprintable': p['cut']} if p['cut'] else {}),
                      **({'linesPutBack': p['mended']} if p['mended'] else {})})
    odd = [{'id': c, 'where': w, 'was': t} for c, w, t in odd]
    removed = {k: v for k, v in removed.items() if v}
    added = {}
    if PINNED:   # --write-more: the cards already written stay as they were, the new ones join them
        with open(RECORD, encoding='utf-8') as f:
            old = json.load(f)
        assert not set(P) & {e['id'] for e in old['cards']}
        cards = sorted(old['cards'] + cards, key=lambda e: e['id'])
        odd = old['pictureTextNotInTheUsualForm'] + odd
        for k, v in old['generatorVariablesRemoved'].items():
            removed[k] = v + [x for x in removed.get(k, []) if x not in v]
        added = dict(old.get('added', {}), **{ADDED: sorted(P)})
    record = {
        'date': '2026-12-24',
        'rule': 'No question in our own words (23 Dec 2026): a retold question carries the printed words of the '
                'paper, lifted by program, never typed.',
        'script': 'scripts/markbank/authoring/lift_maths_wording_asks_20261224.py',
        'readings': [os.path.relpath(x, ROOT) for x in READINGS],
        'counts': {'changed': len(cards),
                   'askChanged': sum(e['askBefore'] != e['askAfter'] for e in cards),
                   'stemChanged': sum((e['stemBefore'] or None) != (e['stemAfter'] or None) for e in cards),
                   'noStemAfter': sum(1 for e in cards if not e['stemAfter']),
                   'glyphRepaired': sum(e['glyphRepaired'] for e in cards),
                   'secondReadingAgrees': sum(e['secondReading'] == 'agrees' for e in cards)},
        'settledFromThePaper': SETTLED,
        'printedWithoutAStop': sorted(BARE),
        'projectQuestionsReadOnce': {k: v for k, v in sorted(TWINS.items())},
        'shortLinesReadOnThePage': {k: {'class': v[0], 'page': v[1]} for k, v in SHORT_LINES.items()},
        'pictureTextNotInTheUsualForm': odd,
        'generatorVariablesRemoved': dict(sorted(removed.items())),
        **({'added': added} if added else {}),
        'cards': cards}
    with open(RECORD, 'w', encoding='utf-8') as f:
        f.write(json.dumps(record, indent=1, ensure_ascii=False) + '\n')


def main():
    P = plan()
    problems = checks(P)
    n = collections.Counter((p['stem'] != p['oldStem'], p['ask'] != p['oldAsk']) for p in P.values())
    print(f'{YEAR}: {len(P)} cards retold; changed (stem, ask): {dict(n)}; problems on {len(problems)}')
    if '--show' in sys.argv:
        only = [a for a in sys.argv[1:] if a.startswith('maths-')]
        for cid, p in P.items():
            if only and not any(cid.startswith(o) for o in only):
                continue
            if '--problems' in sys.argv and cid not in problems:
                continue
            print('==', cid[6:], BY_ID[cid]['printedParts'], p['retold'])
            for f, o in (('stem', 'oldStem'), ('ask', 'oldAsk')):
                if p[f] != p[o]:
                    print(f'   {f} was: {p[o]}\n   {f} now: {p[f]}')
            for x in problems.get(cid, []):
                print('   !!', x)
        return
    if '--check' in sys.argv:
        assert PINNED, 'no record to check against'
        assert set(P) == set(PINNED), sorted(set(P) ^ set(PINNED))
        for cid, p in P.items():
            assert ((BY_ID[cid]['stem'] or None), BY_ID[cid]['qt']) == (p['stem'], p['ask']) == PINNED[cid], cid
        print('every listed card carries what its paper prints')
        return
    for cid, why in problems.items():
        print('PROBLEM', cid, '|', ' | '.join(why))
    if '--write' in sys.argv:
        assert not problems, sorted(problems)
        assert not PINNED, 'already written; use --check'
        apply(P)
        print('written')
    if '--write-more' in sys.argv:
        # cards a later rule finds (SHORT_LINES): the written ones must carry what the record gives
        assert not problems, sorted(problems)
        new = {c: p for c, p in P.items() if c not in PINNED}
        assert PINNED and new and set(PINNED) <= set(P), 'nothing to add'
        for cid in PINNED:
            assert ((BY_ID[cid]['stem'] or None), BY_ID[cid]['qt']) == (P[cid]['stem'], P[cid]['ask']) == PINNED[cid], cid
        global STAMP
        STAMP = '26 Dec 2026'
        apply(new)
        print('written', len(new), 'more')


if __name__ == '__main__':
    main()

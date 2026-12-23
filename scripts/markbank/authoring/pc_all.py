#!/usr/bin/env python3
"""Physics and Chemistry (LC023): card one sitting, or check it.

    python3 scripts/markbank/authoring/pc_all.py 2026 hl            # check: report, write nothing
    python3 scripts/markbank/authoring/pc_all.py 2026 hl --units    # every unit with its numbered answer lines
    python3 scripts/markbank/authoring/pc_all.py 2026 hl --write    # replace this sitting's cards

Cards are drafted by pc_cards (the scheme's own cells price the rows) and the
sitting's ledger, pc_<year>_<level>.py, settles every unit the cells do not:
its LEDGER maps a printed address ("Q2(c)(i)") to the rows the scheme prints
there, each a SLICE of one of that unit's answer lines (named by its number in
--units, or by words only that line holds), with the marks the scheme's cell
gives it. Nothing in a ledger is a question or an answer: the words are always
the scheme's or the paper's own.

Refuses (exit 1, writes nothing) when any census leaf of the sitting has no
card, any unit with answers has no rows, a card's question cannot be found in
the paper, or a letter's cards do not add up to the total the paper prints.
"""
import argparse
import importlib
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import pc_cards as PCC  # noqa: E402
import pc_topics as PT  # noqa: E402
import paper_census as CEN  # noqa: E402

ROOT = PCC.PS.ROOT
SUBJECT = 'physics-and-chemistry'
AUTHORED = os.path.join(ROOT, 'scripts', 'markbank', 'authored', f'{SUBJECT}.json')
POINTS_AT = re.compile(r'\b(?:shown|diagram|figure|graph|table|below|above|right|left|circuit|following|labelled [A-Z]\b|'
                       r'list|equation:|structure[s]? [A-Z]\b|compounds? [A-Z]\b|[A-Z] and [A-Z]\b)', re.I)
RUBRIC = re.compile(r'^(?:Answer|Any)\b')
# Mirrors isContentFreeRow in types/markBank.ts: a line that names how marks are
# earned but no answer ("any correct example").
CONTENT_FREE = re.compile(r'^(named piece of apparatus( used)?|control named( and setup described)?|safety precaution '
                          r'described|correct (sketch|matching result)|correct position(?! of )|suitable (time|temperature|'
                          r'volume)|left for a (suitable )?time|any correct|the description earns|description how|'
                          r'matching result)')
# A mark total the older papers print after a group of asks: "(6)", "(12)".
SUBTOTAL = re.compile(r'\(\s*(\d{1,3})\s*\)')
# The words an older paper opens an ask with: a sentence starting with one is asked, never a lead-in.
ASKS = re.compile(r'^(?:Account|Arrange|Balance|Calculate|Classify|Compare|Complete|Construct|Convert|Copy|Deduce|'
                  r'Define|Describe|Determine|Distinguish|Does|Draw|Estimate|Explain|Express|Find|Give|How|Identify|'
                  r'In your|Indicate|Is|Justify|Label|List|Mark|Match|Name|Outline|Plot|Predict|Read|Show|Sketch|State|'
                  r'Suggest|Use|Using|What|When|Where|Which|Who|Why|Write)\b')
# An ask whose words only point back at the ask before it: "Explain your answer.", "Give a reason for your answer.",
# "Justify your answers.", "Explain." (Sitting._per_ask keeps it on that ask's card).
EXPLAINS = re.compile(r'^(?:(?:Explain|Justify|Give (?:a|one) reasons? for)\s+(?:your|this|the)\s+answers?'
                      r'(?:\s+in each case)?|Explain)\s*[.?]?$')


class _Draft(PCC.Draft):
    """PCC.Draft, also noting the answer lines each priced row was read from (`src`, [(row, [Answer])]), so that
    Sitting._split can lay an older letter's rows on the asks the scheme printed them under. It prices nothing
    differently."""

    def __init__(self, *args, **kwargs):
        self.src = []
        super().__init__(*args, **kwargs)
        # A row cut from a drafted row (PCC._route_markers) was read from that row's lines.
        lines = {id(r): a for r, a in self.src}
        self.src += [(new, lines[id(old)]) for new, old in self.derived if id(old) in lines]

    def _resolve(self, pending, cell, ordered=None, closing=None):
        before = {u.key: len(self.rows.get(u.key, [])) for u, _ in pending}
        super()._resolve(pending, cell, ordered, closing)
        for k, n in before.items():
            for row in self.rows.get(k, [])[n:]:
                self.src.append((row, [a for u, a in pending if u.key == k]))


SENTENCES = re.compile(r'(?<=[.?!])\s+(?=[A-Z‘“"])')


def _sentences(t):
    """A part's sentences, an ask printed straight after an equation, a table or a colon with no full stop between
    counted as a sentence of its own: "C₃H₆ + H₂ → C₃H₈ ΔH = –124.7 kJ mol⁻¹ Is this addition reaction exothermic or
    endothermic?" (2021 Ordinary Q11(d)), "Time (s) 1 2 3 4 12 Draw a graph ..." (Q5(b)). For the cards of a split."""
    out = []
    for x in SENTENCES.split(t):
        prev = 0
        for m in re.finditer(r'(?<=[\d⁰-⁹₀-₉¹²³₍₎⁽⁾)\]:])\s+(?=[A-Z])', x):
            if ASKS.match(x[m.end():]):
                out.append(x[prev:m.start()].strip())
                prev = m.end()
        out.append(x[prev:].strip())
    return [o for o in out if o]


ASK_WORD = PCC.ASK_WORD


def _lead_phrase(t, colon=False):
    """An unfinished lead-in a part's words complete: it asks, and ends on a word or a comma (or, before a part
    printed in lower case, a colon: "Identify, in methane (CH₄), the type of:" over "(i) intramolecular bonding
    present,", 2026 HL Q7(j)), never a sentence's close or an equation."""
    return bool(t) and not re.search(r'[.?!;]$' if colon else r'[.?!:;]$', t) and not re.search(r'[→⇌=]', t) \
        and bool(ASK_WORD.search(t))


def _dangling(t):
    """A lead-in phrase left over above a complete question: opens on an ask's word, eight words at most."""
    return _lead_phrase(t) and bool(ASKS.match(t)) and len(t.split()) <= 8


def _opening(text):
    """A part's opening statements, before its first ask (a question, or a sentence opening on an ask's word)."""
    out = []
    for sent in SENTENCES.split(text):
        if sent.rstrip().endswith('?') or ASKS.match(sent):
            break
        out.append(sent)
    return ' '.join(out)


def ledger_for(year, level, deferred=False):
    name = f'pc_{year}_{level}{"_deferred" if deferred else ""}'
    try:
        return importlib.import_module(name)
    except ModuleNotFoundError:
        return None


def census_leaves(year, level, deferred=False):
    # A deferred sitting is its own paper: never checked against June's census.
    files = [PCC.PS.paper_path(year, level, deferred)] if deferred else None
    parts, texts, _ = CEN.census_merged(SUBJECT, year, level, files=files)
    return CEN.leaves_of(parts), texts


def _line(u, sel):
    """The unit's answer line named by number or by words only it holds."""
    lines = [a for a in u.answers if not a.note]
    if isinstance(sel, int):
        return lines[sel].text
    hits = [a.text for a in lines if sel in a.text]
    if len(hits) != 1:
        raise ValueError(f'{u.label}: "{sel}" is in {len(hits)} answer lines')
    return hits[0]


def _piece(text, opts):
    if 'piece' in opts:
        parts = [p.strip() for p in re.split(r'\s*' + re.escape(opts.get('sep', '//')) + r'\s*', text)]
        return parts[opts['piece'] - 1]
    return text


def _table_cells(scheme, u, page, boxes, formula=False, glyphs=None):
    """Lift table cells with their printed headers; coordinates never supply answer text."""
    if scheme is None or page not in u.pages:
        raise ValueError(f'{u.label}: table cells must be on this unit\'s scheme page')
    pg = scheme.doc[page - 1]
    texts = []
    for box in boxes:
        rect = PCC.PS.fitz.Rect(box)
        if rect.is_empty or not pg.rect.contains(rect):
            raise ValueError(f'{u.label}: invalid table cell rectangle {box}')
        text = PCC.PS.region_text(pg, box, inside=True, glyphs=glyphs or scheme.glyphs, single_line=formula).strip()
        if not text:
            raise ValueError(f'{u.label}: empty table cell rectangle {box}')
        texts.append(text)
    return (' ' if formula else ' — ').join(texts)


def ledger_rows(u, spec, units=None, scheme=None):
    """Rows for a unit from its ledger entry (see the module docstring). In a split card (Sitting._ledger_split) a
    row's opts may name another unit whose lines it reads, {'unit': 'Q12(b)(iii)'}: a roman printed inline in the
    part's sentence, its rows merged into the part (`units`: those units by label)."""
    rows = []
    home = u
    for item in spec['rows']:
        kind = item[0]
        opts = item[-1] if isinstance(item[-1], dict) else {}
        u = home
        if opts.get('unit'):
            if not units or opts['unit'] not in units:
                raise ValueError(f'{home.label}: a row reads unit {opts["unit"]!r}, not merged into this part')
            u = units[opts['unit']]
        if kind in ('pt', 'crit'):
            sel, marks = item[1], item[2]
            if isinstance(sel, (list, tuple)):
                text = ' '.join(_line(u, x) for x in sel)
            else:
                text = _line(u, sel)
            r = {'kind': 'point' if kind == 'pt' else 'criterion', 'text': _piece(text, opts), 'marks': marks}
            if isinstance(sel, (list, tuple)) and any(isinstance(x, int) and isinstance(y, int) and y != x + 1
                                                      for x, y in zip(sel, sel[1:])):
                # (R5) Lines set side by side that the scheme does not print together: a heading and the answer of its
                # second route ("element:" and "(composed only of) atoms with same number of protons ...", 2022
                # Ordinary Q8(a)). The row is the scheme's lines as read; Sitting._rows adds it to the .md's block.
                r['joined'] = True
            if 'route' in opts:
                r['route'] = opts['route']
            if 'note' in opts:
                r['notes'] = [opts['note'] if not isinstance(opts['note'], int) else
                              [a for a in u.answers if a.note][opts['note']].text]
            rows.append(r)
        elif kind == 'any':
            sels, claim, steps = item[1], item[2], item[3]

            def one(x):
                if isinstance(x, dict) and 'cells' in x:
                    return _table_cells(scheme, u, x['page'], x['cells'])
                if isinstance(x, dict) and 'region' in x:
                    source = units[x['unit']] if x.get('unit') else u
                    return _table_cells(scheme, source, x['page'], x['region'], formula=True, glyphs=x.get('glyphs'))
                # (F8) An option may be a line of another part of the same letter, {'unit': 'Q12(b)', 'line': 3}: one
                # closing ("first correct…9, second correct…3") prices answers the scheme prints under two parts,
                # "State (i) one physical property of CO₂," (a further ask of Q12(b)) and "(ii) one chemical property
                # of CO₂." (2017 Ordinary p28). Split cards only (`units` holds the letter's parts).
                if isinstance(x, dict):
                    if not units or x['unit'] not in units or units[x['unit']].key[:2] != home.key[:2]:
                        raise ValueError(f'{home.label}: an option reads unit {x["unit"]!r}, not a part of this letter')
                    # (R7: its lines may be several, joined: a "describe and explain" pair, 2015 Higher Q6(a).)
                    if isinstance(x['line'], (list, tuple)):
                        return ' '.join(_line(units[x['unit']], y) for y in x['line'])
                    return _line(units[x['unit']], x['line'])
                return ' '.join(_line(u, y) for y in x) if isinstance(x, (list, tuple)) else _line(u, x)
            lines = [one(x) for x in sels]
            # (The scheme's margin closing glued to a line, "... tasteless, etc  any one" (S4), is no option's words.)
            lines = [re.sub(r'\s+any\s+(?:one|two|three|four)\s*$', '', t) for t in lines]
            table_options = (all(isinstance(x, dict) and 'cells' in x for x in sels)
                             or any(isinstance(x, dict) and 'region' in x for x in sels))
            if table_options:
                # Commas or alternatives inside a table cell stay in that option.
                opt_list = lines
            elif opts.get('sep'):
                opt_list = []
                for t in lines:
                    opt_list += [o.strip(' /') for o in re.split(r'\s*' + re.escape(opts['sep']) + r'\s*', PCC.strip_any(t))
                                 if o.strip(' /')]
            else:
                opt_list = PCC.options_of(lines)
            r = {'kind': 'anyN', 'options': opt_list, 'claim': claim, 'steps': steps, 'lines': lines}
            if table_options:
                r['joined'] = True
            if any(isinstance(x, (list, tuple)) and any(isinstance(p, int) and isinstance(q, int) and q != p + 1
                                                        for p, q in zip(x, x[1:])) for x in sels):
                # (R7) An option joining lines the scheme does not print together (2015 Ordinary Q3: the rays' line and
                # the image's, its closing between them): the .md's reader block holds it, as for a 'pt' row.
                r['joined'] = True
            if 'route' in opts:
                r['route'] = opts['route']
            if 'note' in opts:
                # (R7: a menu takes a note as a point row does, shown with the scheme's answers.)
                r['notes'] = [opts['note'] if not isinstance(opts['note'], int) else
                              [a for a in u.answers if a.note][opts['note']].text]
            rows.append(r)
        elif kind in ('cells', 'region'):
            # A completed table: select its printed row/column headers and
            # answer cell by PDF rectangles. Each cell remains a scored row;
            # the ledger supplies coordinates, never replacement answer text.
            page, boxes, marks = item[1:4]
            r = {'kind': 'point', 'text': _table_cells(scheme, u, page, boxes, formula=kind == 'region', glyphs=opts.get('glyphs')), 'marks': marks, 'joined': True}
            if 'route' in opts:
                r['route'] = opts['route']
            if 'note' in opts:
                r['notes'] = [opts['note']]
            rows.append(r)
        elif kind == 'rp':
            # The answer printed INSIDE the scheme's reprint (a completed equation set over the paper's own).
            r = {'kind': 'point', 'text': _piece(u.reprint[item[1]][1], opts), 'marks': item[2]}
            if 'route' in opts:
                r['route'] = opts['route']
            if 'note' in opts:
                r['notes'] = [opts['note']]
            rows.append(r)
        elif kind == 'rpwords':
            # Words the scheme fills into its reprint of a "copy and complete" statement: a menu, the
            # first correct word earning STEPS[0] (named as (reprint line, word number from 1)).
            # (D9) ... or several words as one option, (reprint line, first word, last word): "lone pairs", "bond pairs"
            # (2021 Ordinary Q12(b)).
            words = []
            for ref in item[1]:
                li, wi, wj = ref if len(ref) == 3 else (ref[0], ref[1], ref[1])
                w = ' '.join(u.reprint[li][1].split()[wi - 1:wj]).strip('“”".,;:')
                words.append(w)
            rows.append({'kind': 'anyN', 'options': words, 'claim': item[2], 'steps': item[3], 'lines': words})
        elif kind == 'ask':
            # The scheme answers with a DRAWING and prints no words: the row restates the ask and the
            # answer is the scheme's print, shown as a solution figure (spec 'solution').
            r = {'kind': 'ask', 'marks': item[1]}
            if 'note' in opts:
                r['notes'] = [opts['note']]
            rows.append(r)
        elif kind == 'unprinted':
            rows.append({'kind': 'unprinted', 'marks': item[1], 'note': item[2]})
        else:
            raise ValueError(f'{u.label}: unknown ledger row kind {kind!r}')
        if 'permittedMarks' in opts:
            # 2013 Higher Q9(e), scheme p23, explicitly prices the acid-only
            # answer and the volume/significant-figure deductions. Keep these
            # source-defined awards selectable; do not infer them elsewhere.
            if not (scheme and scheme.year == 2013 and scheme.level == 'hl'
                    and not scheme.deferred and home.label == 'Q9(e)' and kind in ('pt', 'crit')):
                raise ValueError(f'{home.label}: explicit partial awards require the reviewed 2013 Higher Q9(e) source')
            permitted = opts['permittedMarks']
            cap = rows[-1].get('marks')
            if (not isinstance(permitted, list) or not permitted
                    or any(type(n) is not int for n in permitted)
                    or permitted != sorted(set(permitted)) or permitted[0] != 0
                    or permitted[-1] != cap):
                raise ValueError(f'{home.label}: partial awards must be sorted, unique and include 0 and {cap}')
            rows[-1]['permittedMarks'] = permitted
    return rows


# Ledger keys a jointly priced letter keeps its one card with (any other key on the letter or a part settles the
# parts one by one): 'words' sets a part's words on the joint card, or on the letter all of them (see _words).
JOINT_KEYS = {'drop', 'topic', 'note', 'picture', 'words', 'groups'}


class Sitting:
    def __init__(self, year, level, deferred=False):
        self.year, self.level, self.deferred = year, level, deferred
        self.mod = ledger_for(year, level, deferred)
        self.ledger = getattr(self.mod, 'LEDGER', {}) if self.mod else {}
        # GLYPHS (optional): {font: {glyph id: character}} for glyphs the scheme's subset font maps wrong, each looked
        # at on the page (2017 Higher's CambriaMath gives "Kr" and "Rb" as "KK" and "RR": {1870: '𝑟', 1854: '𝑏'}).
        # LETTERS (optional, 2010-2022): {question: {scheme letter: paper letter}} where the scheme letters a question's
        # asks other than the paper does (2016 Ordinary Q9: the scheme's "(b) Define pH." is printed in the paper's
        # Q9(a), and its "(c)" is the paper's Q9(b)): read from the scheme, each marker takes the paper's letter.
        self.draft = _Draft(year, level, deferred, ledger=self.ledger, glyphs=getattr(self.mod, 'GLYPHS', None),
                            letters=getattr(self.mod, 'LETTERS', None))
        d = self.draft
        # (A joint card's whole stem, each piece lifted, is a joint key too outside the live years: 2019 Ordinary
        # Q6(d)(i)-(ii), whose lead-ins carry the table's ask before them.)
        # (... and, R5, a question figure, its labels decoded: "the test-tube labelled X" in the joint (ii)-(iii), 2021
        # Ordinary Q12(a).)
        joint_keys = JOINT_KEYS | ({'stem', 'qfigure'} if self.year <= 2022 else set())
        by_label = {u.key: u.label for u in d.units}
        for parent, j in list(d.joint.items()):
            # (D7) Romans one cell prices together under a letter that asks things of its own, its own lines priced
            # apart: the joint is filed at its first roman, "2021 OL Q6(b)(i)–(ii)" (the letter's underlined terms and
            # fraction are the letter's card; "What is the composition of (i) an alpha-particle, (ii) a beta-particle?"
            # priced "first correct ..6, second correct….3" is the romans'). Filed at the letter, the joint took the
            # letter's place and its own asks were lost. Not where the letter's words are the joint's (2023 Higher
            # Q7(a), in its own joint) or a ledger settles the romans one by one.
            if parent in j['units'] or parent[2] is not None or len(j['units']) < 2 \
                    or any(k[2] is None or k[3] is not None for k in j['units']):
                continue
            own = d.rows.get(parent) or any(x in self.ledger.get(by_label.get(parent), {}) for x in ('rows', 'split'))
            # (... and, outside 2023, where the letter's other romans are carded apart: "(iv) Describe a test to verify
            # that the gas collected is oxygen. (v) Give one commercial use for oxygen gas." priced "first correct…9,
            # second correct...6" after (i)-(iii) each priced alone (2019 Ordinary Q12(b)): filed at the letter, the
            # card was named "Q12(b)" for two of its five romans.)
            partial = self.year <= 2022 and any(x.key[:2] == parent[:2] and x.key[2] in PCC.PS.ROMANS and x.key[3] is None
                                                and x.key not in j['units'] for x in d.units)
            first = j['units'][0]
            if not (own or partial) or first in d.joint or self.year in PCC.PP.LIVE_YEARS:
                continue
            d.joint[first] = dict(j, span=j['units'][-1][2])
            del d.joint[parent]
            for k in j['units']:
                d.in_joint[k] = first
        for parent, j in list(d.joint.items()):
            labels = [x.label for x in d.units if x.key in j['units'] or x.key == parent]
            if any(l in self.ledger and set(self.ledger[l]) - joint_keys for l in labels):
                del d.joint[parent]
                for k in [k for k, v in d.in_joint.items() if v == parent] + j['units']:
                    d.in_joint.pop(k, None)
                    if not any(x.key == k and x.label in self.ledger for x in d.units):
                        d.problems[k] = 'a jointly priced part: its ledger must settle every part'
        for u in d.units:
            if u.label in self.ledger and not (u.key in d.joint and not set(self.ledger[u.label]) - joint_keys):
                spec = self.ledger[u.label]
                d.problems.pop(u.key, None)
                if spec.get('skip'):
                    # Not an ask: a fragment of a reprint or figure the reader filed as an answer line.
                    d.rows.pop(u.key, None)
                    d.in_joint[u.key] = None
                    continue
                if 'rows' in spec:
                    d.rows[u.key] = ledger_rows(u, spec, scheme=d.scheme)
        self.problems = []
        self.cards = []
        self.md_extra = []    # row texts a ledger cut from a line (pieces), for the provenance gate
        self.figures = {}     # figure key -> catalogue entry
        self.where = {}       # reprint text -> the paper token it was lifted from
        self.at = {}          # unit key -> the paper token its ask was lifted from (its own reprint or ledger question)
        self.merged_words = {}  # letter key -> roman units whose rows (and words) its card carries
        self.split = {}       # census leaf -> the paper's subtotals, for a letter carded one card per subtotal
        self.unsplit = {}     # unit label -> why its printed subtotals were not made cards of their own
        self.leaves, self.leaf_texts = census_leaves(year, level, deferred)
        self._merge_into_leaves()
        self._merge_inline_romans()
        self._merge_answered_last()
        self._cards()

    def _merge_inline_romans(self):
        """Parts asked INSIDE their letter's sentence ("Write the chemical formulae for: (i) copper(I) oxide
        and (ii) iron(III) oxide.") have no words of their own: a card for one of them would show its sibling's
        question too (CARD-STANDARD 11). They are one card at the letter, each part's answer a row with its
        marks; a card citing the letter covers its parts in the ledger."""
        d = self.draft
        for L in d.units:
            q, a, r, s = L.key
            if a is None or r is not None or not re.search(r'\(i\)', ' '.join(t for _, t in L.reprint)):
                continue
            kids = [u for u in d.units if u.key[:2] == (q, a) and u.key[2] is not None]
            if not kids or any(u.reprint or u.label in self.ledger or u.key not in d.rows for u in kids):
                continue
            if L.label in self.ledger or d.joint.get(L.key):
                continue
            d.rows[L.key] = d.rows.get(L.key, []) + [row for u in kids for row in d.rows.pop(u.key)]
            d.problems.pop(L.key, None)
            for u in kids:
                d.in_joint[u.key] = L.key

    def _merge_answered_last(self):
        """(D14) The scheme answers all of a letter's romans under its LAST, priced by one tariff that counts them:
        "What is (i) the mass, (ii) the weight, of Ingenuity on the surface of Mars?  2×3" with "1.80 (kg) …3" and
        "1.80 × 3.72 = 6.696 or 6.7 kg (N) …3" under (ii) (2022 Higher p6, Q1(b)); "(i) H₂O (ii) NH₃?  5, 1" over
        "first correct …5, second correct …1" (Q7(d)). (i) prints nothing of its own, so a card for (ii) answered (i)
        too. The romans are one card at the letter, each asked in its own words under its marker, the rows as the
        scheme prices them. Only where every earlier roman has no answer line and no tariff, and the last roman's
        tariff counts as many items as there are romans. Older layout, outside the live sittings."""
        d = self.draft
        if d.scheme.era != 'A' or self.year in PCC.PP.LIVE_YEARS or self.year > 2022:
            return
        for L in d.units:
            q, a, r, s = L.key
            # (The letter's ledger may give its words, stem, figures or topic: 'question' holding every roman's words.)
            if a is None or r is not None or set(self.ledger.get(L.label, {})) - {
                    'question', 'stem', 'lead', 'picture', 'qfigure', 'solution', 'topic', 'note'} \
                    or d.joint.get(L.key) or L.key in d.rows:
                continue
            kids = [u for u in d.units if u.key[:2] == (q, a) and u.key[2] is not None]
            if len(kids) < 2 or any(u.key[3] is not None or u.label in self.ledger for u in kids):
                continue
            last = kids[-1]
            if any(u.answers or u.tariffs or u.key in d.rows or u.key in d.problems for u in kids[:-1]) \
                    or last.key not in d.rows or len(last.tariffs) != 1 or last.further:
                continue
            items = sum(int(m.group(1)) if m.group(2) else 1 for m in
                        re.finditer(r'(\d{1,2})(\s*[×x]\s*\d{1,2})?', re.split(r'\s+or\s+', last.tariffs[0])[0]))
            if items != len(kids):
                continue
            d.rows[L.key] = d.rows.pop(last.key)
            d.problems.pop(L.key, None)
            for u in kids:
                d.in_joint[u.key] = L.key
                self.merged_words.setdefault(L.key, []).append(u)

    def _merge_into_leaves(self):
        """One card per printed ask as the census counts it. Where the scheme
        prices romans the paper prints INLINE in its letter ("How many (i)
        protons and (ii) electrons ...?", which the census holds as Q7(a)), the
        romans' rows are that letter's card's rows, in order."""
        d = self.draft
        leaf3 = {tuple(k[-3:]) for k in self.leaves}
        anc = {(q, a, None) for q, a, r in leaf3 if r} | {(q, None, None) for q, a, r in leaf3}
        for u in d.units:
            q, a, r, s = u.key
            if r is None or (q, a, r) in leaf3 or (q, a, r) in anc or u.label in self.ledger:
                continue
            if (q, a, None) in leaf3 and u.key in d.rows and not (u.key in d.in_joint and u.further
                                                                     and self.year not in PCC.PP.LIVE_YEARS):
                # (A part in a joint keeps the rows of its own further asks for their cards, _further.)
                parent = next((x for x in d.units if x.key == (q, a, None, None)), None)
                if parent is None:
                    continue
                d.rows[parent.key] = d.rows.get(parent.key, []) + d.rows.pop(u.key)
                d.problems.pop(parent.key, None)
                d.in_joint[u.key] = parent.key
                if u.reprint:
                    # Its own printed words go on the letter's card, under its marker.
                    self.merged_words.setdefault(parent.key, []).append(u)

    def lift(self, text, after):
        hit = self.draft.paper.lift(text, after=after)
        if not hit or hit[1] < 0.85:
            return None, after
        self.where[text] = hit[2]
        return hit[0], hit[3]

    def _cards(self):
        d = self.draft
        by_key = {u.key: u for u in d.units}
        after = 0
        lifted = {}
        lead_at = {}    # unit key -> the paper token its lead-in was lifted from
        for u in d.units:
            text = ' '.join(t for _, t in u.reprint)
            if text and not RUBRIC.match(text):
                got, pos = self.lift(text, after)
                if got:
                    lifted[u.key] = got
                    # (R7, 2010-2017: a reprint of one or two words, "F" from a bold answer read as a reprint (2013
                    # Higher Q7(i), scheme p19), matched far ahead, at Q10(f)'s "(f)", and every ask after it was then
                    # looked for past that point and not found. Such a match never moves the place the next lift
                    # starts from.)
                    if not (self.year <= 2017 and len(PCC.PP.tokens(text)) < 3):
                        after = pos
                    self.at[u.key] = self.where[text]
                else:
                    lifted[u.key] = None
            lead = d.lead.get(u.key)
            if lead:
                got, _ = self.lift(' '.join(lead), max(0, after - 400))
                lifted[('lead',) + u.key] = got
                if got:
                    lead_at[u.key] = self.where[' '.join(lead)]
            # Lead-ins printed above an earlier part of the letter that head this one too (PCC._spread_leadins),
            # each lifted where it is printed.
            more = [self.draft.paper.lift(t, after=lead_at[k]) for k, t in d.lead_more.get(u.key, []) if k in lead_at]
            lifted[('more',) + u.key] = [h[0] for h in more if h and h[1] >= 0.85]
        closing = {} if self.year in PCC.PP.LIVE_YEARS else self._closing(lifted)
        for u in d.units:
            rows = d.rows.get(u.key)
            if u.key in d.problems:
                self.problems.append(f'{u.label}: {d.problems[u.key]}')
                continue
            spec = self.ledger.get(u.label, {})
            further_only = False
            if u.key in d.in_joint and d.in_joint[u.key] != u.key:
                # (A letter whose own lines share the cell with its parts is in its own joint, and is its card:
                # "Define (i) an acid, (ii) a base." priced by one closing line, 2023 HL Q7(a).)
                # (... and a part in a joint whose own further ask is priced apart is carded for that ask: _further.)
                if not (rows and u.further and d.in_joint[u.key] is not None and d.scheme.era == 'A'
                        and self.year not in PCC.PP.LIVE_YEARS):
                    continue
                further_only = True
            if rows is None:
                if u.key in d.joint or spec.get('split'):
                    rows = []
                elif any(not a.note for a in u.answers):
                    self.problems.append(f'{u.label}: answer lines but no rows')
                    continue
                else:
                    continue
            q, a, r, s = u.key
            # The ask's own words, and every lead-in above it: the letter's, the roman's.
            ask = lifted.get(u.key)
            if spec.get('question'):
                got = self.draft.paper.lift(spec['question'])
                if not got or got[1] < 0.95:
                    self.problems.append(f'{u.label}: the ledger\'s question is not the paper\'s words')
                    continue
                ask = got[0]
                self.at[u.key] = got[2]
            if u.reprint and not ask and not (d.joint.get(u.key) and spec.get('words')) and not spec.get('split') \
                    and not further_only:
                # (D8: a jointly priced letter whose ledger gives its words whole is asked in them, below, whatever its
                # reprint lifts: 2021 OL Q7(c), its reprint "How many (i) protons, (ii) neutrons are there in B 5" set
                # without the nuclide's mass number.)
                self.problems.append(f'{u.label}: its reprint is not found in the paper')
                continue
            stems = []
            # (Each ancestor once: a letterless question's "letter" is the question itself, 2024 OL Q10.)
            for k in dict.fromkeys([(q, None, None, None), (q, a, None, None), (q, a, r, None)]):
                if k == u.key or k not in by_key:
                    continue
                if lifted.get(('lead',) + k):
                    stems.append(lifted[('lead',) + k])
                words = lifted.get(k)
                if words and d.scheme.era == 'A' and any(not x.note for x in by_key[k].answers):
                    # An older question or letter that is itself an ask, its own answers printed under it, leads
                    # its romans in with its opening statements only, never its asks (2015 OL Q8: "In the periodic
                    # table ... Define the underlined terms. ... Why do ... have the same electron configuration?"
                    # above "(i) ... state the charge on each lithium ion").
                    words = _opening(words)
                if words:
                    stems.append(words)
            for words in lifted.get(('more',) + u.key, []):
                if words not in stems:
                    stems.append(words)
            if lifted.get(('lead',) + u.key):
                stems.append(lifted[('lead',) + u.key])
            for words in spec.get('lead', []):
                # A lead-in the reader filed among the answers above: lifted from the paper.
                got = self.draft.paper.lift(words)
                if not got or got[1] < 0.95:
                    self.problems.append(f'{u.label}: the ledger\'s lead-in is not the paper\'s words')
                    break
                if got[0] not in stems or self.year in PCC.PP.LIVE_YEARS:
                    # (Never twice: three live cards print a ledger's lead-in twice, 2026 OL Q5(a)(iv), 2025 HL
                    # Q11(a)(iv), 2025 OL Q10(c)(iii); they keep it until re-carded, LIVE_YEARS.)
                    stems.append(got[0])
            if 'stem' in spec:
                # The ledger gives the part's whole stem, each piece lifted from the paper: where the reader's lead-ins
                # are wrong (2024 OL Q12(a), whose scheme page is set in overlapping strips) or carry a formula the
                # paper's text layer garbles ("g=GM r²" for g = GM/r², 2024 OL Q2(c), shown as a crop instead).
                stems = []
                for words in spec['stem']:
                    got = self.draft.paper.lift(words)
                    if not got or got[1] < 0.95:
                        self.problems.append(f'{u.label}: the ledger\'s stem is not the paper\'s words')
                        break
                    stems.append(got[0])
            if not ask and not d.joint.get(u.key) and not spec.get('split') and not further_only:
                # A part printed inline in its lead-in ("(i) protons and (ii) electrons"): the lead-in is the ask.
                if stems:
                    ask = stems.pop()
                else:
                    self.problems.append(f'{u.label}: no words to ask')
                    continue
            # A part that completes its lead-in's sentence ("Define" / "(i) velocity,"; "Explain why graphite is" /
            # "(i) a good electrical conductor,") is asked in the lead-in's words and its own, as printed.
            # Only a lead-in phrase is glued on (it asks: "Calculate", "What term is used to describe the gas that"),
            # never an equation, a list or a sentence that ends in a colon ("K Mg Zn Fe Ni Pb", 2024 HL Q10;
            # "... in the following table:", 2023 OL), and never onto a complete short question ("Define pOH.",
            # 2023 HL Q12(d)(v)). A ledger's 'glue': False keeps an ask apart from its stem (2024 HL Q7(j), whose
            # nuclide the paper's text layer loses with the full stop after it).
            # (The live 2025 and 2026 sittings keep the rules they were carded with, LIVE_YEARS: the nine cards this
            # would change are listed in the reader report of 10 Dec 2026.)
            live = self.year in PCC.PP.LIVE_YEARS
            # (A part that ends on a comma is a fragment however it opens: "(iv) Calculate how many" over "(a) Faradays
            # of electricity are transferred,", 2024 HL Q10(c).)
            # (... and a short ask is complete only if it opens on an ask's word, "Define pOH."; "(i) Q₁, (ii) Q₂?"
            # under "What type of charge, positive or negative, is" is not, 2021 HL Q1(m).)
            fragment = re.match(r'^[a-z]', ask or '') \
                or (len(ask or '') < 25 and (live or not re.search(r'[.?!]$', ask or '') or not ASKS.match(ask))) \
                or (not live and re.search(r',$', ask or ''))
            if ask and stems and not d.joint.get(u.key) and fragment and spec.get('glue', True):
                last = stems[-1]
                tail = re.split(r'(?<=[.?!:])\s+', last)
                t = tail[-1].strip() if tail else ''
                # (A list or an equation printed without a stop before the ask's words stays in the stem: "CaO Al₂O₃
                # SO₂ HCl NH₃ CH₄" before "Identify from the list" / "(i) an acidic oxide,", 2024 HL Q7(l); "C₃H₈ +
                # 5O₂ → 3CO₂ + 4H₂O ΔH = –2,219 kJ mol⁻¹" before "When 5 moles of propane are completely burned,
                # calculate", 2022 OL.)
                cut = None if live else next((m.start() for m in re.finditer(r'(?<=\s)(?=[A-Z][a-z])', t)
                                              if ASKS.match(t[m.start():])), None)
                if tail and (not re.search(r'[.?!]$', t) if live else
                             _lead_phrase(t[cut or 0:], colon=bool(re.match(r'^[a-z]', ask)))):
                    if cut:
                        tail = tail[:-1] + [t[:cut].strip(), t[cut:]]
                    ask = tail[-1].strip() + ' ' + ask
                    rest = ' '.join(tail[:-1]).strip()
                    if rest:
                        stems[-1] = rest
                    else:
                        stems.pop()
                    if not live:
                        # (An earlier lead-in's own dangling ask is not this part's either: "... from zero to 6 m s⁻¹ in
                        # 8 s. Calculate" above (ii)'s carried "A force of 5,025 N applied by the tractor engine caused
                        # this acceleration. Calculate" over "(iii) the mass of the tractor", 2023 OL Q2(b).)
                        for i in range(len(stems) - 1, -1, -1):
                            tl = re.split(r'(?<=[.?!:])\s+', stems[i])
                            if _dangling(tl[-1].strip()):
                                stems[i] = ' '.join(tl[:-1]).strip()
                        stems = [x for x in stems if x]
            elif ask and stems and re.match(r'^[A-Z]', ask):
                # ... and a dangling lead-in phrase ("Define", "Define, according to Brønsted-Lowry theory,")
                # belongs to those parts only, never to a full question, in whichever stem it ends (2023 HL Q12(d)(vi):
                # the letter's "Define, according to ..." above the lead-in of (vi)).
                for i in range(len(stems) - 1, -1, -1):
                    tail = re.split(r'(?<=[.?!:])\s+', stems[i])
                    if (len(tail[-1].split()) <= 6 and not re.search(r'[.?!:]$', tail[-1].strip()) and
                            i == len(stems) - 1) if live else _dangling(tail[-1].strip()):
                        stems[i] = ' '.join(tail[:-1]).strip()
                stems = [x for x in stems if x]
            if closing.get(u.key) and ask and not d.joint.get(u.key):
                ask = f'{ask.rstrip()} {closing[u.key]}'
            for kid in self.merged_words.get(u.key, []):
                words = lifted.get(kid.key)
                # (A letter with no words of its own, in its own joint, is asked by the joint below.)
                if words and ask and PCC.PP.fold(words).strip() not in PCC.PP.fold(ask):
                    ask = f'{ask}\n({kid.key[2]}) {words}'
            joint = d.joint.get(u.key)
            if joint and joint.get('span') and not ask and not u.reprint and stems and re.search(r'\(i\)', stems[-1]) \
                    and self.year <= 2022:
                # (E11) A joint filed at its first roman (D7) whose romans print no words of their own, asked inline in
                # the lead-in above them: "State the size of the bond angle found in (i) BF₃, (ii) CH₄." over "(i): 120",
                # "(ii): 109.5" and "first correct…6, second correct…3" (2019 Ordinary Q12(c), scheme p26). The lead-in
                # is the ask.
                ask = stems.pop()
            if joint:
                # The parts one cell priced: each asked in its own printed words, under its marker.
                asks = []
                for k in joint['units']:
                    words = lifted.get(k)
                    cut = next((f[0] for f in by_key[k].further if f[2]), None) if k in by_key else None
                    if cut is not None and words and self.year not in PCC.PP.LIVE_YEARS and d.rows.get(k):
                        # (A part whose further ask is carded apart, _further: the joint asks its words up to that
                        # ask, an untariffed ask the joint's closing prices included: "What is the difference in the
                        # length of liquid between the two fixed points?", 2022 Ordinary Q4(c).)
                        hit = self.draft.paper.lift(' '.join(t for _, t in by_key[k].reprint[:cut]),
                                                    after=max(0, self.at.get(k, 0) - 5))
                        if hit and hit[1] >= 0.85:
                            words = hit[0]
                    part = self.ledger.get(by_key[k].label, {}) if k in by_key else {}
                    # (E11) A joint filed at its first roman (D7) takes that roman's own 'words' as its part's words where
                    # they open on its marker ("(i) the charge on one of the rods is doubled", 2019 Ordinary Q6(d)(i), whose
                    # scheme rewords the paper); otherwise a holder's 'words' are the card's whole words, below.
                    own_part = k == u.key and joint.get('span') and re.match(r'^\(\s*[ivx]+\s*\)', part.get('words') or '')
                    if part.get('words') and (k != u.key or own_part):
                        words = self._words(by_key[k], part['words'])
                        if words and re.match(r'^\(', words):
                            asks.append(words)
                            continue
                    inline = self.year not in PCC.PP.LIVE_YEARS and ask and all(
                        k2[2] and k2 in by_key and not by_key[k2].reprint and not lifted.get(k2)
                        and re.search(rf'\({k2[2]}\)', ask) for k2 in joint['units'] if k2 != u.key)
                    if not words and inline:
                        # (Parts asked INSIDE the letter's own sentence, none with words of its own: "What is (i) the
                        # shape of, (ii) the value of bond angle in, an ammonia (NH₃) molecule?" (2015 HL Q7(h)). The
                        # letter's words ask them. Where any part has words, they all need their own, as before.)
                        continue
                    if not words:
                        self.problems.append(f'{u.label}: part {k} of a jointly priced letter has no words')
                        break
                    asks.append(f'({k[2]}) {words}' if k[2] else words)
                else:
                    if not asks:
                        asks = [ask]
                    if ask and ask not in stems and u.key not in joint['units'] and asks != [ask]:
                        # (A letter in its own joint asks its words first, below: never its stem too.)
                        stems.append(ask)
                    ask = '\n'.join(asks)
                    for k in joint['units']:
                        if k != u.key and lifted.get(('lead',) + k):
                            ask = ask.replace(f'({k[2]}) ', f'{lifted[("lead",) + k]}\n({k[2]}) ', 1)
                    if spec.get('words') and not (joint.get('span') and re.match(r'^\(\s*[ivx]+\s*\)', spec['words'])):
                        # The letter's ledger gives the joint card's words whole, as the paper prints them.
                        ask = self._words(u, spec['words'])
                        stems = [x for x in stems if x != lifted.get(u.key)]
                if any(p.startswith(f'{u.label}: part') for p in self.problems):
                    continue
                drop = set(spec.get('drop', []))
                card_rows = [{'id': f'r{i}', 'kind': 'point', 'verbatim': r['text'], 'marks': None,
                              **({'contextNote': '; '.join(r['notes'])} if r.get('notes') else {})}
                             for i, r in enumerate([x for x in joint['rows'] if x['text'] not in drop], 1)]
                card_rows[0]['contextNote'] = (
                    f'The scheme prices these parts together with one cell, {joint["cell"]}, and prints no mark '
                    f'beside each part or line: the card is scored on its total, {joint["total"]}.'
                    + (' ' + card_rows[0]['contextNote'] if card_rows[0].get('contextNote') else ''))
                total = joint['total']
            else:
                card_rows, total = self._rows(u, rows)
                if card_rows is None:
                    continue
            for x in card_rows:
                if x.get('verbatim') == '__ASK__':
                    x['verbatim'] = ask
            answer_words = ' '.join(x.get('verbatim', '') for x in card_rows)
            topic = spec.get('topic') or PT.topic_for(q, ask, ' '.join(stems), answer_words, self.year, self.level)
            cid = PCC.card_id(self.year, self.level, u.key, self.deferred)
            ref = PCC.ref_of(self.year, self.level, u.key, self.deferred)
            if joint and joint.get('span'):
                # A joint filed at its first roman names the romans it holds (D7): "-i-ii", "(i)–(ii)".
                cid, ref = f'{cid}-{joint["span"]}', f'{ref}–({joint["span"]})'
            elif getattr(u, 'span', None) and not joint:
                # (E7) A roman whose own line prints the romans after it, one tariff over them all ("(i) X, (ii) Y. State
                # and explain what is observed in each case.  4×3", 2019 Higher Q11(b)): one card for the span, asked
                # under its first marker as printed.
                cid, ref = f'{cid}-{u.span}', f'{ref}–({u.span})'
                if ask and f'({r})' not in ask:
                    ask = f'({r}) {ask}'
            card = {
                'id': cid, 'subjectId': SUBJECT, 'topicId': topic, 'conceptId': cid[len('pc-'):],
                'section': 'I' if q <= 6 else 'II',
                'questionRef': ref,
                **({'stem': ' '.join(stems)} if stems else {}),
                'questionText': ask,
                'tariffModel': {'kind': 'questionTotal' if joint else 'fixed'}, 'totalMarks': total, 'rows': card_rows,
                'year': self.year, 'level': PCC.LEVEL_WORD[self.level],
            }
            if spec.get('note'):
                card['notes'] = spec['note']
            for which in ('solution', 'qfigure'):
                if spec.get(which):
                    self._figure(card, spec, which)
            page = self._page_of(u)
            if page is None and joint:
                # A jointly priced letter with no words of its own: the page its first part is printed on.
                first = next((x for x in d.units if x.key == joint['units'][0]), None)
                page = self._page_of(first) if first else None
            if page and spec.get('picture') is not False and (POINTS_AT.search(ask + ' ' + ' '.join(stems))
                                                             or spec.get('picture')):
                card['sourceMaterial'] = {
                    'kind': 'source-illustration', 'label': 'OFFICIAL QUESTION PAGE', 'title': 'Official question page',
                    'pages': [page],
                    'attribution': f'SEC Physics and Chemistry {self.year} {PCC.LEVEL_WORD[self.level].title()} Level '
                                   'examination paper — © State Examinations Commission.',
                    'presentationNote': 'Open the exact examination page to use its published chart, table, '
                                        'photograph or diagram.'}
            card['_ctx'] = (q, a, ask, ' '.join(stems), answer_words, bool(spec.get('topic')))
            # An older part printing several subtotals: a card per ask where the scheme agrees (_split); a part the
            # ledger splits ('split', _ledger_split); a joint part's own further asks (_further).
            if spec.get('split') == 'asks':
                # The ledger asks the reader to cut the part at its asks (_split, force): the words lifted from the
                # scheme's reprint of each ask, the rows from each ask's own lines, each paying its own tariff. Keys
                # for one card go in 'groups'; only 'picture' and 'topic' may stand for all of them.
                if set(spec) - {'split', 'groups', 'picture', 'topic'}:
                    self.problems.append(f'{u.label}: a split by ask takes its cards\' keys in \'groups\'')
                    continue
                pieces = self._split(u, rows, card, stems, force=True)
                if pieces and 'picture' in spec:
                    for c in pieces:
                        if not spec['picture']:
                            c.pop('sourceMaterial', None)
                        elif 'sourceMaterial' not in c and card.get('sourceMaterial'):
                            c['sourceMaterial'] = card['sourceMaterial']
                if not pieces:
                    self.problems.append(f'{u.label}: the ledger splits it by ask, but {self.unsplit.pop(u.label, "no")}')
                    continue
                if spec.get('groups') or spec.get('topic'):
                    self._groups(u, pieces, spec.get('groups') or [{}] * len(pieces), spec.get('topic'))
                self.cards += pieces
                continue
            if spec.get('split'):
                self.cards += self._ledger_split(u, card, stems, spec['split'], spec.get('topic'), spec.get('shared'))
                continue
            if further_only:
                if (q, a, r) not in {tuple(x[-3:]) for x in self.leaves} and (q, a, None) in \
                        {tuple(x[-3:]) for x in self.leaves}:
                    # (The paper's census holds the letter whole, its romans inline: the further ask is the letter's,
                    # "2022 OL Q4(c) — Calculate the length of the liquid ...", id -2.)
                    card['id'] = PCC.card_id(self.year, self.level, (q, a, None, None), self.deferred)
                    card['conceptId'] = card['id'][len('pc-'):]
                    card['questionRef'] = PCC.ref_of(self.year, self.level, (q, a, None, None), self.deferred)
                pieces = self._further(u, rows, card, stems)
                if spec.get('groups') and pieces:
                    # (A part in a joint: its 'groups' dress the cards of its further asks, in order.)
                    self._groups(u, pieces, spec['groups'])
                self.cards += pieces
                continue
            pieces = self._split(u, rows, card, stems) if not joint and not set(spec) - {'groups', 'topic'} else None
            if spec.get('groups') or (pieces and spec.get('topic')):
                self._groups(u, pieces, spec.get('groups') or [{}] * len(pieces), spec.get('topic'))
            self.cards += pieces or [card]
        # Each ask's topic, read with the rest of its printed letter as context.
        letters = {}
        for c in self.cards:
            q, a = c['_ctx'][:2]
            letters.setdefault((q, a), []).append(' '.join(c['_ctx'][2:5]))
        for c in self.cards:
            q, a, ask, stem, answer, fixed = c.pop('_ctx')
            if not fixed:
                ctx = ' '.join(letters[(q, a)]) if a else ''
                c['topicId'] = PT.topic_for(q, ask, stem, answer, self.year, self.level, context=ctx)
        self._inline_openings()

    # (R5) The words a run of romans' shared closing opens on: a joining word ("(i) the mass, (ii) the weight, of
    # Ingenuity on the surface of Mars?") or a verb's auxiliary ("(i) neutrons, (ii) electrons, does a Ti²⁺ ion have?").
    # (F2: "according to": "What is (i) an acid, (ii) a base, according to the Brønsted-Lowry theory?", 2016 OL Q9(a).)
    CLOSE_OPEN = re.compile(r'^(?:when|where|in|of|for|from|on|at|to|with|and|as|during|after|before|between|showing|'
                            r'using|by|according|does|do|did|is|are|was|were|has|have|had)\b')
    MARKER = r'\(\s*(?:i|ii|iii|iv|v|vi|vii|viii|ix|x)\s*\)'

    def _inline_openings(self):
        """(R5, ruling of 11 Dec 2026 (2)) Romans printed inside one sentence ("Define (i) atomic number, (ii) atomic
        mass, (iii) relative atomic mass.", 2021 Higher Q12(b); "Give the S.I. unit of (i) mass, (ii) weight.", 2021
        Ordinary Q2(a)) are a card each, and each card reads as a whole question: the sentence's opening, then the
        roman's own words, then the closing words the run shares, all lifted from the paper ("How many neutrons, does a
        Ti²⁺ ion have?" for "How many (i) neutrons, (ii) electrons, does a Ti²⁺ ion have?", 2021 Higher Q7(a)).

        A later roman's card carries the opening as the unfinished end of its stem ("Define" over "atomic mass,"): the
        opening is joined to the card's words, ahead of them (a card is not whole without it, and "weight." alone is
        no question). The run's first card, lifted whole ("Define (i) atomic number,"), drops its marker so that the
        run's cards read alike, where another card of its question opens on the same words. A card whose words hold
        more than one marker (a joint) is left as it is; so is a stem ending on a full sentence. 2010-2022 only."""
        if self.year > 2022 or self.year in PCC.PP.LIVE_YEARS:
            return
        mark = self.MARKER
        # A sentence break before a capital only: "Give the S.I. unit of" is one phrase.
        breaks = re.compile(r'(?<=[.?!:])\s+(?=[A-Z‘“"])')
        # An opening is one phrase of the paper's: never a marker or a printed mark inside it ("(12) From these
        # products, identify (i) an acidic product, For one of these products:", a 2010 Ordinary draft's stem).
        foreign = re.compile(rf'{mark}|\(\s*\d{{1,3}}\s*\)')
        ids = {}
        for k in [tuple(x[-3:]) for x in self.leaves] + [u.key[:3] for u in self.draft.units]:
            ids.setdefault(PCC.card_id(self.year, self.level, k + (None,), self.deferred), k)

        def letter(c):
            cid = c['id']
            # (Its own address, or the part it is numbered under (-2), the first roman of a span (-i-ii), or the letter
            # a ledger's 'roman' files it in where the census holds the letter whole (2021 Higher Q7(a)(ii)).)
            k = ids.get(cid) or ids.get(re.sub(r'-\d+$', '', cid)) or \
                ids.get(re.sub(r'-[ivx]+-[ivx]+(?:-\d+)?$', '', cid)) or ids.get(re.sub(r'-[ivx]+$', '', cid))
            return k[:2] if k else None

        def name(words):
            return re.sub(r'[\s,.;:?]+$', '', ' '.join(SENTENCES.split(words)[0].split()[:8]))

        def retext(c, new, stem=None):
            old = c['questionText']
            for r in c['rows']:
                if r.get('ask') and r.get('verbatim') == old:
                    r['verbatim'] = new
            ref = c['questionRef']
            if ' — ' in ref and ref.endswith(f' — {name(old)}'):
                c['questionRef'] = ref[:-len(name(old))] + name(new)
            if stem is not None:
                if stem:
                    c['stem'] = stem
                else:
                    c.pop('stem', None)
            c['questionText'] = new

        def unfinished(opening, lower, label=False):
            # An opening asks ("Define", "What is meant by"), or, before words in lower case, ends on a joining word
            # ("Study Figure 12 and", 2019 Higher Q6(c); "Refer to the Brønsted‐Lowry theory to", 2018 Higher Q12(b)).
            # (F) Before a roman that is only a name or formula, it may end on a colon: "What is the conjugate base of
            # each of the following species: (i) H₃O⁺, (ii) HCO₃⁻?" (2017 Higher Q7(h)).
            if foreign.search(opening):
                return False
            return _lead_phrase(opening, colon=lower or label) or (
                lower and not re.search(r'[.?!:;→⇌=]', opening)
                and bool(re.search(r'\b(?:and|to|of|in|for|with|by|on|at|from|between|that|the)$', opening)))

        runs = {}       # (letter, opening) -> cards asked on that opening, the cards joined to it
        for c in self.cards:
            words, stem = c['questionText'] or '', (c.get('stem') or '').strip()
            L = letter(c)
            if not stem or L is None or '\n' in words or len(re.findall(mark, words)) > 1:
                continue
            own = re.sub(rf'^{mark}\s*', '', words).strip()
            opening = breaks.split(stem)[-1].strip()
            lower = bool(re.match(r'^[a-z]', own))
            # The card's words carry on the opening's sentence: lower case, after a marker, or a label or name
            # ("B.", "pH."); never a fresh ask ("Calculate the ...").
            goes_on = lower or words != own or (len(own.split()) <= 3 and not ASKS.match(own))
            label = not lower and len(own.split()) <= 3 and not ASKS.match(own)
            if own and goes_on and not unfinished(opening, lower, label):
                # (An equation printed with no stop before the opening stays in the stem: "... 5Na₂O (s) + K₂O (s) +
                # N₂ (g) Calculate" over "the total volume, at s.t.p., ...", 2018 Higher Q12(a)(iii).)
                cut = [m.start() for m in re.finditer(r'(?<=\s)(?=[A-Z][a-z])', opening)
                       if ASKS.match(opening[m.start():]) and unfinished(opening[m.start():], lower, label)]
                if cut:
                    opening = opening[cut[-1]:]
            if not own or not goes_on or not unfinished(opening, lower, label):
                continue
            rest = stem[:stem.rfind(opening)].strip()
            retext(c, f'{opening} {own}', rest)
            runs.setdefault((L, opening), []).append(c)
        for c in self.cards:
            words = c['questionText'] or ''
            L = letter(c)
            m = re.match(rf'^(.*?)({mark})\s+(.+)$', words, re.S)
            if L is None or not m or len(re.findall(mark, words)) != 1:
                continue
            before = ' '.join(m.group(1).split())
            opening = breaks.split(before)[-1].strip() if before else ''
            low3 = bool(re.match(r'^[a-z]', m.group(3)))
            lab3 = not low3 and len(m.group(3).split()) <= 3 and not ASKS.match(m.group(3))
            if not opening or not unfinished(opening, low3, lab3):
                continue
            # Its run: another card of its letter asked on the same opening (joined above, or lifted so).
            if not any(x is not c and letter(x) == L and x['questionText'].startswith(f'{opening} ')
                       for x in self.cards):
                continue
            retext(c, f'{before} {" ".join(m.group(3).split())}')
            runs.setdefault((L, opening), []).append(c)
        # The closing words a run shares: printed once, after its last roman ("(i) the mass, (ii) the weight, of
        # Ingenuity on the surface of Mars?"). The run is the cards of the letter asked on the opening, in printed
        # order, at least one of them joined or unmarked above; its sentence ends at the first card that does not end
        # on a comma, whose words after their first comma are the closing, where they open on a joining word.
        for (L, opening), touched in runs.items():
            pending = []
            for c in self.cards:
                if letter(c) != L or not c['questionText'].startswith(f'{opening} '):
                    continue
                words = c['questionText']
                if words.endswith(','):
                    pending.append(c)
                    continue
                own = words[len(opening):].strip()
                head, sep, tail = own.partition(', ')
                # (F7) ... or where each roman is only a question word, "Explain (i) how, and (ii) why, electronegativity
                # values across the second period are influenced by atomic radius." (2017 Higher Q8(c)).
                wh = r'(?:how|why|what|where|when|which)'
                whs = re.fullmatch(wh, head) is not None and all(
                    re.fullmatch(wh + r',(?:\s+and)?', x['questionText'][len(opening):].strip()) for x in pending)
                if pending and any(x is t for x in pending + [c] for t in touched) and sep \
                        and re.fullmatch(r'[^.?!]*[.?!]', tail) and len(head.split()) <= 8 \
                        and (self.CLOSE_OPEN.match(tail) or whs):
                    for x in pending:
                        retext(x, f'{x["questionText"]} {tail}')
                pending = []
            if len(pending) >= 2 and any(x is t for x in pending for t in touched):
                # (F8) ... or where the run's last card ends on a comma because the paper ends the sentence on a
                # nuclide the text layer cannot hold ("How many (i) protons, (ii) neutrons, are there in an atom of
                # potassium, ³⁹₁₉K?", 2017 Ordinary Q7(e)): its words after the first comma are the closing.
                c = pending[-1]
                head, sep, tail = c['questionText'][len(opening):].strip().partition(', ')
                if sep and re.fullmatch(r'[^.?!]*,', tail) and len(head.split()) <= 8 and self.CLOSE_OPEN.match(tail):
                    for x in pending[:-1]:
                        retext(x, f'{x["questionText"]} {tail}')

    def _closing(self, lifted):
        """Closing words a run of romans shares, printed once after the last of them: "State whether a change occurs
        in (iv) its speed, (v) its frequency, (vi) its wavelength, when a light wave undergoes refraction." (2023 HL
        Q4(a)); "Define (i) oxidation, (ii) reduction, in terms of electron transfer." (Q10(a)). Every roman of the run
        but the last is printed in lower case and ends on a comma; the last runs on past its first comma into the
        closing words, which the earlier romans need too (A9). {unit key: the closing words, as lifted with the last}.
        Outside the live sittings."""
        out = {}
        romans = [u for u in self.draft.units if u.key[2] is not None and u.key[3] is None]
        # The romans complete their lead-in as names ("its speed,", "oxidation,"), never as asks of their own: "(iii)
        # state its molecular shape, (iv) sketch its shape, showing the position of the atoms." (2010 OL Q9(b)) prints
        # (iv)'s own words after its comma. The closing words open on a joining word, or follow romans that end on
        # one ("(v) the shape of, (vi) the bond angle in, a molecule of gaseous XH₂."), and stop at their sentence's
        # end ("(ii) wavelength, of a light wave." then "Calculate ...", 2019 HL Q6(c)).
        prep = r'(?:when|where|in|of|for|from|on|at|to|with|and|as|during|after|before|between|showing|using|by)'
        run = []
        for u in romans + [None]:
            words = (lifted.get(u.key) or '').strip() if u is not None else ''
            if run and (u is None or u.key[:2] != run[0].key[:2]):
                run = []
            own = re.match(r'^[a-z]', words) and not ASK_WORD.match(words)
            if u is not None and own and words.endswith(',') and len(words.split()) <= 8:
                run.append(u)
                continue
            if run and u is not None and own and not words.endswith(',') and not u.further and not u.repeated:
                head, sep, tail = words.partition(', ')
                tail = re.match(r'^[^.?!]*[.?!]', tail)
                tail = tail.group(0) if tail else ''
                ends = all(re.search(rf'\b{prep},$', (lifted.get(v.key) or '').strip()) for v in run)
                if sep and tail and len(head.split()) <= 8 and (re.match(rf'^{prep}\b', tail) or ends):
                    for v in run:
                        out[v.key] = tail
            run = []
        return out

    def _split(self, u, rows, card, stems, force=False):
        """The older papers print several separately priced asks inside one part, each group closed by its own
        subtotal ("(a) ... Give an example of a thermometric property. (6) What are the two reference temperatures
        used to establish the Celsius scale? Describe how each of these reference temperatures can be achieved in
        the laboratory. (12) The lower reference point on the Kelvin scale is absolute zero. Explain the underlined
        term. (6)", 2010 Higher paper p4). The SEC prices each group apart, so each is a card of its own (R7;
        decision of 10 Dec 2026): ids pc-2010-hl-q4-a, -2, -3 ..., refs "2010 HL Q4(a) — <the ask's first
        words>" (reconcile reads the letter, so coverage stays one census leaf per letter).

        The scheme reprints each ask above its own answers with its tariff at the margin (pc_scheme's further
        asks; "6", then "2×3" and "2×3", then "6"), so a card is made only where everything printed agrees:
        every ask has one tariff, the tariffs add up group by group to the paper's subtotals (the census's, read
        from the paper) in order, every row was read from the answer lines under one ask and each ask's rows pay
        its tariff, and the paper prints each subtotal after its group's last ask and no other words between the
        asks than a figure's labels. Anything else is refused and the part stays one card, as before (named in
        `unsplit`): a total is never divided, and no row is laid on an ask by guessing. Each card asks its own
        group's words, lifted from the paper; the part's opening statements before its first ask ("A thermometric
        property, two reference temperatures and a scale are required to measure temperature.") are every
        group's stem. A part its ledger settles is not split. Older era only (2010-2023)."""
        d = self.draft
        if d.scheme.era != 'A' or not u.further or u.key[3] is not None:
            return None
        leaf = next((x for x in self.leaves if tuple(x[-3:]) == u.key[:3]), None)
        text = self.leaf_texts.get(leaf) if leaf else None
        subs = [int(x) for x in SUBTOTAL.findall(' '.join(text) if isinstance(text, list) else text or '')]
        if len(subs) < 2 and not force:
            return None
        # (force: a ledger's 'split': 'asks' for a part whose asks each print a tariff but the paper prints one mark,
        # or none of its own, after them: 2022 Ordinary Q8(b)(iii) "Would you expect HBr to be soluble in water?
        # Explain your answer." "3", "3". Its marks are its tariffs' sum, or the letter's printed later.)
        tariff_sum = sum(PCC.tariff_total([t]) or 0 for t in u.tariffs)
        if force and (len(subs) < 2 and (not subs or subs == [tariff_sum])):
            subs = [tariff_sum] if subs else []

        def refuse(why):
            self.unsplit[u.label] = why
            return None

        # The asks as the scheme reprints them, each with its tariff.
        starts = [0] + [f[0] for f in u.further]
        ends = starts[1:] + [len(u.reprint)]
        if u.lead_tariff or u.tariffs[1:] != [f[2] for f in u.further] or len(u.tariffs) != len(starts):
            return refuse(f'the scheme prints {len(u.tariffs)} tariffs for {len(starts)} asks')
        want = [PCC.tariff_total([t]) for t in u.tariffs]
        if None in want:
            return refuse(f'a tariff that does not read ({" + ".join(u.tariffs)})')
        groups, acc = [[]], 0
        for k, w in enumerate(want):
            groups[-1].append(k)
            acc += w
            if len(groups) <= len(subs) and acc == subs[len(groups) - 1]:
                groups.append([])
                acc = 0
        if force and not subs:
            groups.append([])
        if groups[-1] or len(groups) - 1 != max(len(subs), 1 if force and not subs else 0):
            if not force:
                return refuse(f'tariffs {" + ".join(u.tariffs)} against the paper\'s subtotals '
                              f'{" + ".join(map(str, subs))}')
            # (force: a mark the leaf prints that its tariffs do not reach is the letter's, printed after its last
            # ask, "(30)" after 2022 Ordinary Q2(b)(iv): checked below, where the paper prints it.)
            groups, subs = [list(range(len(want))), []], []
        groups.pop()
        # Each answer line under the ask it follows (pc_scheme marks the last line before a further ask, `brk`).
        seg_of, k, lines = {}, 0, [0]
        for a in u.answers:
            seg_of[id(a)] = k
            lines[-1] += 1
            if a.brk:
                k += 1
                lines.append(0)
        while lines and not lines[-1]:
            lines.pop()
        if len(lines) != len(starts) or not all(lines):
            return refuse(f'answer lines under {len(lines)} of its {len(starts)} asks')
        src = {id(r): s for r, s in d.src}
        per = [[] for _ in starts]
        for r in rows:
            ks = {seg_of.get(id(a)) for a in src.get(id(r), [])}
            if len(ks) != 1 or None in ks:
                return refuse(f'a row read across two asks, or from lines not this part\'s '
                              f'("{r.get("text", "")[:40]}")')
            per[ks.pop()].append(r)
        for k, w in enumerate(want):
            if PCC.rows_total(per[k]) != w:
                return refuse(f'ask {k + 1}\'s rows pay {PCC.rows_total(per[k])} against its tariff {u.tariffs[k]}')
        # Each ask's words in the paper, in order. Between two asks the paper may print only a figure's labels or
        # caption ("Figure 13", "12 V": short, no sentence) and, after a group's last ask, its subtotal (beside the
        # ask's last line or on it: "in the following reaction: (9)" over "PbO + H₂ → Pb + H₂O", 2010 Ordinary
        # p10). Paper words the scheme does not reprint, or a subtotal anywhere else, refuse the split.
        P = d.paper
        after = self.where.get(' '.join(t for _, t in u.reprint))
        if after is None:
            return refuse('its words are not found in the paper')
        hits = []
        for k in range(len(starts)):
            hit = P.lift(' '.join(t for _, t in u.reprint[starts[k]:ends[k]]), after=after)
            if not hit or hit[1] < 0.85:
                return refuse(f'ask {k + 1}\'s words are not found in the paper')
            hits.append(hit)
            after = hit[3]

        def mark(t):
            return P.toks[t].isdigit() and re.search(rf'\(\s*{P.toks[t]}\s*\)', P.segs[P.owner[t]].text)

        def label(t):
            # ... never a sentence, a list or an equation ("PbO + H₂ → Pb + H₂O" is the ask's own).
            seg = P.segs[P.owner[t]].text.strip()
            return len(PCC.PP.tokens(seg)) <= 4 and not re.search(r'[.?!;:]$|[,→⇌=+]', seg)
        found = []
        for k, hit in enumerate(hits):
            found += [(k, int(P.toks[t])) for t in range(hit[2], hit[3] + 1) if mark(t)]
            t = hit[3] + 1
            while t < (hits[k + 1][2] if k + 1 < len(hits) else len(P.toks)):
                if mark(t):
                    found.append((k, int(P.toks[t])))
                elif not label(t):
                    if k + 1 < len(hits):
                        return refuse(f'paper words between asks {k + 1} and {k + 2} that the scheme does not '
                                      f'reprint ("{P.segs[P.owner[t]].text[:40]}")')
                    break
                if k + 1 == len(hits) and found and found[-1][0] == k:
                    break
                t += 1
        if force and not subs and all(k == len(hits) - 1 for k, _ in found):
            pass        # (no mark among the asks; one after the last is the letter's, printed later)
        elif found != [(g[-1], s) for g, s in zip(groups, subs)]:
            return refuse(f'the paper prints {" + ".join(f"({s}) after ask {k + 1}" for k, s in found)}; the '
                          f'tariffs group the asks {" + ".join(str([k + 1 for k in g]) for g in groups)}')
        # The part's opening statements, before its first ask: every card's stem.
        sents = _sentences(hits[0][0])
        n = 0
        while n < len(sents) - 1 and not sents[n].endswith('?') and not ASKS.match(sents[n]):
            n += 1
        lead = ' '.join(sents[:n])
        blocks = [' '.join(sents[n:])] + [h[0] for h in hits[1:]]
        pages = [P.page_of(h[2]) for h in hits]
        made = self._per_ask(u, card, stems, lead, blocks, [per[k] for k in range(len(starts))], want, pages, groups)
        if force and made is not None and len(made) == 1 and self._explained == len(starts) - 1:
            # (The ledger's cut by ask, where every ask after the first only explains the one before it: the part is
            # one card, as printed.)
            return [card]
        if made is None or len(made) < 2:
            return None
        if subs:
            self.split[leaf] = subs
        return made

    def _per_ask(self, u, card, stems, lead, blocks, per, want, pages, groups=None):
        """The cards of a part split by its printed marks. Ruling of 10 Dec 2026 (coordinator, D19, "B"): one card per
        ask the paper prints and the scheme prices with its own tariff (R7, "split where the scheme gives separate
        marks for things a student answers separately"; CARD-STANDARD 5: two asks marked 3 each are two cards), never
        straddling a printed subtotal, each card's total its ask's own tariff and its words that ask's alone; the
        statements printed before an ask (the part's opening, or a later ask's own: "Consider the nuclear reaction:
        ..." above the second reaction's three asks, 2021 Higher Q6(d)) are its stem and the stem of the asks after it
        until another ask prints its own. Where an ask of a group has no words of its own beyond statements, or two
        cards would be named by the same first words, that group is one card on its subtotal ("A", the decision of
        the morning), and where that fails too the part stays one card. `blocks`: each ask's printed words; `per`:
        its rows; `want`: its tariff; `groups`: the asks of each subtotal (one group of all asks if None).

        An ask whose words only point back at the ask before it ("Explain your answer.", "Give a reason for your
        answer.", "Justify your answer.", "Explain.") is not a card of its own: it stays on the card of the ask it
        explains, its rows that card's own priced rows and its tariff added to that card's total (ruling of 11 Dec 2026,
        coordinator), unless the paper prints a subtotal between them (then it is the first ask of the next group, a
        card of its own with the ask it explains in its stem). `self._explained` counts the asks so kept."""
        groups = groups or [list(range(len(blocks)))]
        P = self.draft.paper
        self._explained = 0

        ctx, plan, last = lead, [], None
        for g in groups:
            # (Across the part's groups: "Figure 9 shows a galvanometer connected across the ends of a coil of wire."
            # is needed by the last ask of 2012 Ordinary Q5(b), past a "(6)". The cost: "F is the electrostatic force
            # ..." also heads the capacitor asks after the Coulomb asks of 2017 Higher Q6(d).)
            asks = []
            for k in g:
                sents = _sentences(blocks[k])
                m = 0
                while m < len(sents) and not sents[m].endswith('?') and not ASKS.match(sents[m]):
                    m += 1
                if m and k:
                    ctx = ' '.join(sents[:m])
                own = ' '.join(sents[m:]) if k else blocks[k]
                if k and EXPLAINS.match(own) and asks:
                    # (An ask that only points back at the one before it, with no subtotal between them, is that ask's:
                    # "Would you expect HBr to be soluble in water? Explain your answer." is one card, "3" + "3".)
                    ks, words, c = asks[-1]
                    asks[-1] = (ks + [k], f'{words} {own}', c)
                    self._explained += 1
                    continue
                if k and EXPLAINS.match(own) and last:
                    # (... past a subtotal it is a card of its own: the ask it explains leads it in, as printed.)
                    asks.append(([k], own, ' '.join(x for x in (ctx, last) if x)))
                    continue
                asks.append(([k], own, ctx))
                last = own
            if all(a for _, a, _ in asks):
                plan.append(('B', g, asks))
            else:
                plan.append(('A', g, [(g, ' '.join([blocks[0]] * (g[0] == 0) + [blocks[k] for k in g if k]), lead)]))

        def first_words(x):
            return re.sub(r'[\s,.;:?]+$', '', ' '.join(SENTENCES.split(x)[0].split()[:8]))
        names = []
        for kind, g, asks in plan:
            for k, a, c in asks:
                w = first_words(a)
                if w in names and kind == 'B' and c:
                    # (Two asks printed in the same words, "What type of nuclear reaction is involved?" of each reaction,
                    # 2021 Higher Q6(d): the later is named by the statement it is asked of.)
                    # (... up to its colon: "Consider the nuclear reaction", the nuclides after it are lost in the
                    # text layer.)
                    w = first_words(SENTENCES.split(c)[-1].split(':')[0])
                names.append(w)
        if len(set(names)) != len(names):
            if all(kind == 'A' for kind, _, _ in plan):
                self.unsplit[u.label] = 'two groups open with the same words'
                return None
            # The whole part by its subtotals ("A").
            plan = [('A', g, [(g, ' '.join([blocks[0]] * (g[0] == 0) + [blocks[k] for k in g if k]), lead)])
                    for g in groups]
            self._explained = 0
            names = [first_words(a) for _, _, ((_, a, _),) in plan]
            if len(set(names)) != len(names):
                self.unsplit[u.label] = 'two groups open with the same words'
                return None
        q, a = u.key[:2]
        pieces, j = [], 0
        for kind, g, asks in plan:
            for ks, words, c in asks:
                card_rows, total = self._rows(u, [r for x in ks for r in per[x]])
                if card_rows is None or total != sum(want[x] for x in ks):
                    self.unsplit[u.label] = f'card {j + 1} pays {total} against its tariffs {sum(want[x] for x in ks)}'
                    return None
                stem = ' '.join(stems + ([c] if c else []))
                pieces.append(self._piece(card, j, names[j], words, stem, card_rows, total,
                                          sorted({pages[x] for x in ks})))
                pieces[-1]['_ctx'] = (q, a, words, stem, ' '.join(x.get('verbatim', '') for x in card_rows), False)
                j += 1
        return pieces

    def _piece(self, card, j, words, question, stem, card_rows, total, pages):
        """Card j of a split part (ids plain, -2, -3 ...; refs "<the part> — <its first words>"), built on the part's
        card: its own words, stem, rows and total; the part's page and its own where the part shows one."""
        cid = card['id'] + (f'-{j + 1}' if j else '')
        c = {}
        for key, v in card.items():
            if key == 'questionText' and stem:
                c['stem'] = stem
            if key not in ('stem', 'sourceMaterial', '_ctx', 'figureKey', 'questionFigureKey', 'labelKey',
                           'questionFigureIncludesPrompt', 'notes'):
                c[key] = v
        ref = card['questionRef']
        c.update({'id': cid, 'conceptId': cid[len('pc-'):], 'questionRef': f'{ref} — {words}',
                  'questionText': question, 'totalMarks': total, 'rows': card_rows})
        if 'sourceMaterial' in card:
            # A later card may need the part's figure without naming it ("When the switch was then moved to position C
            # ...", 2013 Higher Q6(c)): each card keeps the part's page, and its own.
            c['sourceMaterial'] = {**card['sourceMaterial'], 'pages': sorted(set(card['sourceMaterial']['pages']) |
                                                                            set(pages))}
        return c

    def _groups(self, u, pieces, groups, topic=None):
        """A ledger's 'groups': keys for each card of the part's automatic split, in order ([{'topic': ...}, {},
        {'qfigure': {...}}]): 'topic', 'note', 'picture', 'qfigure', 'solution', 'stem' (each piece lifted)."""
        if not pieces or len(pieces) != len(groups):
            self.problems.append(f'{u.label}: the ledger names {len(groups)} groups; the split made '
                                 f'{len(pieces or [])} cards')
            return
        for c, g in zip(pieces, groups):
            self._dress(u, c, {**({'topic': topic} if topic else {}), **g})

    def _dress(self, u, c, g):
        """One split card's own ledger keys (see _groups)."""
        if g.get('stem') is not None:
            stem = []
            for words in g['stem']:
                got = None
                if g.get('_at') is not None and self.year <= 2022:
                    # (E10, outside 2023) A stem piece is looked for just before the card's own words first, then
                    # further back, then anywhere: "Predict" over "(ii) the bond angle, in a BF₃ molecule." was lifted
                    # from "... can be used to predict the type of bond ..." above it (2021 Higher Q12(c)).
                    P = self.draft.paper
                    n = len(PCC.PP.tokens(words))
                    for back in (n + 10, n + 40, n + 100, n + 200, n + 400):
                        hit = P.lift(words, after=max(0, g['_at'] - back))
                        if hit and hit[1] >= 0.95 and hit[2] <= g['_at']:
                            got = hit
                            break
                got = got or self.draft.paper.lift(words)
                if not got or got[1] < 0.95:
                    self.problems.append(f'{u.label}: the ledger\'s stem is not the paper\'s words')
                    return
                stem.append(got[0])
            c.pop('stem', None)
            ordered = {}
            for key, v in c.items():
                if key == 'questionText' and stem:
                    ordered['stem'] = ' '.join(stem)
                ordered[key] = v
            c.clear()
            c.update(ordered)
        if g.get('note'):
            c['notes'] = g['note']
        if g.get('picture') is False:
            c.pop('sourceMaterial', None)
        elif g.get('picture') and 'sourceMaterial' not in c and g.get('_page'):
            c['sourceMaterial'] = self._material([g['_page']])
        for which in ('solution', 'qfigure'):
            if g.get(which):
                self._figure(c, g, which)
        if g.get('topic'):
            c['topicId'] = g['topic']
            c['_ctx'] = c['_ctx'][:5] + (True,)

    def _material(self, pages):
        return {'kind': 'source-illustration', 'label': 'OFFICIAL QUESTION PAGE', 'title': 'Official question page',
                'pages': pages,
                'attribution': f'SEC Physics and Chemistry {self.year} {PCC.LEVEL_WORD[self.level].title()} Level '
                               'examination paper — © State Examinations Commission.',
                'presentationNote': 'Open the exact examination page to use its published chart, table, '
                                    'photograph or diagram.'}

    def _ledger_split(self, u, card, stems, groups, topic=None, shared=None):
        """(D19) A ledger's 'split': one card per separately priced ask the reader could not cut on its own (2022
        Ordinary Q9(b)(ii): "a base." then "What is meant by a weak acid?", "Identify two acids ...", "What
        information does the pH value ...?" and "Calculate the pH ...", each with its own tariff). Each group gives
        'question' (the paper's words for that ask alone, lifted at 95%+) and 'rows' (from the unit's own lines, as
        any ledger row), and may give 'stem', 'note', 'picture', 'qfigure', 'solution', 'topic'. Checked: each card's
        total is the next run of the scheme's printed tariffs for the unit (in order, every tariff used once) or,
        where that tariff does not read ('by_mark': True), the mark the paper prints straight after the card's words; no card's words
        straddle a mark the paper prints ("(21)"), and no two cards open with the same words. Ids plain,
        -2, -3 ...; refs "<the part> — <its first words>" (as _split). Ruling (B) of 10 Dec 2026: one ask, one card.

        A row may read the lines of a roman printed inline in the part's sentence, its rows merged into the part
        ({'unit': 'Q12(b)(iii)'} in the row's opts: "Define (i) atomic number, (ii) atomic mass, (iii) relative atomic
        mass." stays one card, the calculation after it its own, 2021 Higher Q12(b)); those romans' tariffs follow the
        part's own in the run, in printed order. A group's 'roman': 'ii' files its card at that roman of the part,
        where the paper prints the romans the scheme reprints without their numbers (id -ii, ref "... Q8(c)(ii)",
        2021 Ordinary Q8(c))."""
        d, P = self.draft, self.draft.paper
        merged = {x.label: x for x in d.units if x.key != u.key and d.in_joint.get(x.key) == u.key}
        named = {o['unit'] for g in groups for item in g.get('rows', [])
                 for o in [item[-1] if isinstance(item[-1], dict) else {}] if o.get('unit')}
        if named - set(merged):
            self.problems.append(f'{u.label}: the ledger\'s split reads {", ".join(sorted(named - set(merged)))}, '
                                 f'not a part merged into it')
            return []
        tariffs = ([u.lead_tariff] if u.lead_tariff else []) + u.tariffs
        for x in d.units:
            if x.label in named:
                tariffs += ([x.lead_tariff] if x.lead_tariff else []) + x.tariffs
        for t in (shared or {}):
            # (A ledger's 'shared': {tariff: why}: a tariff the scheme prints over this part's ask AND parts carded
            # elsewhere, each of which prints its own: "3×6, 3" beside "Figure 12 shows a beam of visible light ..." over
            # the colours ("6", printed again beside that ask) and the joint (i)-(ii) with its detection ("first two
            # correct 2×6, third correct …3"), 2018 Ordinary Q6(c). It is left out of this part's run; the letter's
            # cards are still checked against the paper's printed total.)
            if t not in tariffs or not shared[t]:
                self.problems.append(f'{u.label}: the ledger\'s shared tariff {t!r} is not one of the part\'s, or has no why')
                return []
            tariffs.remove(t)
        if not tariffs or None in [PCC.tariff_total([t]) for t in tariffs]:
            self.problems.append(f'{u.label}: the ledger splits a part whose printed tariffs do not read '
                                 f'({" + ".join(tariffs)})')
            return []
        # (E15, ruling of 11 Dec 2026 (2)) A count-by-price tariff "N×M" is N items at M: the run takes it whole, or
        # item by item where each of N cards filed at its own roman ('roman') takes one ("How many (i) neutrons, (ii)
        # electrons, does a Ti²⁺ ion have?  2×3", 2021 Higher Q7(a); "Give the SI unit of (i) mass,  6" then "(ii)
        # weight.  6", 2021 Ordinary Q2(a), each its own). Checked after the run.
        want, owner = [], []
        for n, t in enumerate(tariffs):
            m = re.fullmatch(r'\s*(\d)\s*[×x]\s*(\d{1,2})\s*', t)
            k = int(m.group(1)) if m and self.year <= 2022 else 1
            want += [int(m.group(2))] * k if k > 1 else [PCC.tariff_total([t])]
            owner += [n] * (k if k > 1 else 1)
        took = {}       # item -> card

        def mark(t):
            return P.toks[t].isdigit() and re.search(rf'(?:^|\s)\(\s*{P.toks[t]}\s*\)', P.segs[P.owner[t]].text)
        pieces, ti, names = [], 0, []
        by_mark = False
        q, a = u.key[:2]
        for j, g in enumerate(groups):
            # (E10) Each card's words are looked for from where the part's own words are printed, then anywhere: lifted
            # from the start of the paper, "B." was found in "N.B." on page 1 (2019 Ordinary Q8(iv)) and "the current
            # flowing through B." in (ii)'s words about A (2018 Higher Q6(b)(iv)).
            got = P.lift(g.get('question', ''), after=max(0, self.at.get(u.key, 0) - 5)) if u.key in self.at else None
            if not got or got[1] < 0.95:
                got = P.lift(g.get('question', ''))
            if not got or got[1] < 0.95:
                self.problems.append(f'{u.label}: split card {j + 1}\'s question is not the paper\'s words')
                return []
            if any(mark(t) for t in range(got[2] + 1, got[3])):
                self.problems.append(f'{u.label}: split card {j + 1}\'s words hold a mark the paper prints inside them')
                return []
            card_rows, total = self._rows(u, ledger_rows(u, g, {**{x.label: x for x in d.units if x.key[:2] == u.key[:2]},
                                                                **merged}, scheme=d.scheme) if g.get('rows') else [])
            if card_rows is None:
                return []
            acc, first = 0, ti
            while ti < len(want) and acc < total and not g.get('by_mark'):
                acc += want[ti]
                took[ti] = j
                ti += 1
            if acc != total or not total:
                # ... or the mark the paper prints straight after its words, where the scheme's tariff for it does not
                # read ("Explain the underlined terms. (12)" over a tariff glued into the reprint, "2×3 and 5, 1 or 6",
                # 2022 Ordinary Q8(a)): the paper's own figure for the ask.
                for x in range(first, ti):
                    took.pop(x, None)
                ti = first
                t = got[3] + 1
                while t < len(P.toks) and t <= got[3] + 8 and not mark(t) and P._is_short(P.owner[t]):
                    t += 1
                if not (t < len(P.toks) and mark(t) and int(P.toks[t]) == total):
                    self.problems.append(f'{u.label}: split card {j + 1} pays {total}, not the next of the scheme\'s '
                                         f'tariffs ({" + ".join(tariffs[owner[first]:] if first < len(owner) else []) or "none left"}) '
                                         f'nor the paper\'s mark after its words')
                    return []
                by_mark = True
            for x in card_rows:
                if x.get('verbatim') == '__ASK__':
                    x['verbatim'] = got[0]
            # (R7: a name another card of the split already has is read further, four words at a time: two asks opening
            # "Calculate the change in length of the liquid ..." in 2015 Ordinary Q4(b).)
            k, nm = 8, None
            while nm is None or (nm in names and k <= len(got[0].split())):
                nm = re.sub(r'[\s,.;:?]+$', '', ' '.join(SENTENCES.split(got[0])[0].split()[:k]))
                if nm in names:
                    nm = re.sub(r'[\s,.;:?]+$', '', ' '.join(got[0].split()[:k + 4]))
                k += 4
            names.append(nm)
            stem = ' '.join(stems)
            # (The part's own cards are numbered among themselves: plain, -2 ...; a card filed elsewhere, 'roman' or
            # 'at', takes no number of the part's.)
            own = sum(1 for x in groups[:j] if not x.get('roman') and not x.get('at'))
            c = self._piece(card, own, names[-1], got[0], stem, card_rows, total, [P.page_of(got[2])])
            if g.get('roman'):
                key = (q, a, g['roman'], None)
                c['id'] = PCC.card_id(self.year, self.level, key, self.deferred)
                c['conceptId'] = c['id'][len('pc-'):]
                c['questionRef'] = PCC.ref_of(self.year, self.level, key, self.deferred)
                if g.get('span'):
                    # (R7) 'span': 'iii' files one card over the romans from 'roman' to it, as the reader's joints
                    # are filed ("-i-iii", "(i)–(iii)"): one closing pricing answers the scheme prints under three
                    # romans, "first two correct describe and explain pairs ... 2 × 6, ...3 for remainder" (2015 Higher
                    # Q6(a)).
                    c['id'] += '-' + g['span']
                    c['conceptId'] = c['id'][len('pc-'):]
                    c['questionRef'] += f'–({g["span"]})'
            elif g.get('at'):
                # (E2) A group's 'at': 'Q2' files its card at the question (or letter) the part belongs to, where the
                # ask is that question's own, not the part's: 2018 Ordinary Q2 prints "What is meant by (i) potential
                # energy, (ii) kinetic energy?", "State the law of conservation of energy." and the platform's potential
                # energy before the romans the census counts, "Calculate (i) the kinetic energy ... (ii) the speed ...",
                # and the scheme reads the two runs of romans into two units. Ids: the address's own, then -2, -3 ...
                # in printed order past every id already made; ref "2018 OL Q2 — <its first words>".
                m = re.fullmatch(r'Q(\d+)(?:\(([a-r])\))?', g['at'])
                key = (int(m.group(1)), m.group(2), None, None) if m else None
                if key is None or key[0] != q or (key[1] is not None and key[1] != a):
                    self.problems.append(f'{u.label}: split card {j + 1}\'s \'at\' {g["at"]!r} is not this part\'s '
                                         f'question or letter')
                    return []
                base = PCC.card_id(self.year, self.level, key, self.deferred)
                used = {x['id'] for x in self.cards} | {x['id'] for x in pieces}
                cid, n = base, 1
                while cid in used:
                    n += 1
                    cid = f'{base}-{n}'
                c['id'], c['conceptId'] = cid, cid[len('pc-'):]
                c['questionRef'] = f'{PCC.ref_of(self.year, self.level, key, self.deferred)} — {names[-1]}'
            c['_ctx'] = (q, a, got[0], stem, ' '.join(x.get('verbatim', '') for x in card_rows), False)
            self._dress(u, c, {**({'topic': topic} if topic else {}), **g, '_page': P.page_of(got[2]),
                               '_at': got[2]})
            pieces.append(c)
        if len({c['id'] for c in pieces}) != len(pieces):
            self.problems.append(f'{u.label}: two split cards have the same id')
            return []
        own = [c for c, g in zip(pieces, groups) if not g.get('roman') and not g.get('at')]
        if len(own) == 1 and own[0]['id'] == card['id'] and self.year <= 2022:
            # (The part's only card of its own, the others filed at the question, letter or a roman: named by the part
            # alone, "2018 OL Q2(i)".)
            own[0]['questionRef'] = card['questionRef']
        if ti != len(want) and not by_mark:
            self.problems.append(f'{u.label}: the split cards pay {sum(want[:ti])} of the scheme\'s tariffs '
                                 f'{" + ".join(tariffs)}')
            return []
        for n in range(len(tariffs)):
            cards = [took.get(x) for x in range(len(owner)) if owner[x] == n]
            if len(cards) > 1 and len(set(cards)) > 1 and (
                    len(set(cards)) != len(cards) or None in cards
                    or any(not groups[c].get('roman') or sum(1 for v in took.values() if v == c) != 1 for c in cards)):
                self.problems.append(f'{u.label}: the split lays the tariff {tariffs[n]} on cards that are not one roman '
                                     f'each, one item each')
                return []
        if len(set(names)) != len(names):
            self.problems.append(f'{u.label}: two split cards open with the same words')
            return []
        return pieces

    def _further(self, u, rows, card, stems):
        """A part one closing prices with its sibling (a joint card) whose further asks the scheme prices apart:
        "(ii) a beta-particle?" in the joint "6, 3", then "How can a stream of moving alpha-particles be deflected?
        6" (2021 Ordinary p16). Each further ask is a card of its own (ids -2, -3 ..., the joint holding the part's
        first ask), its words lifted from the paper, its rows read from the lines under it, paying its tariff."""
        d, P = self.draft, self.draft.paper
        # The further asks with tariffs of their own are carded; one with none is priced by the joint's closing, its
        # lines the joint's ("What is the difference ...?" under "first correct …9, second correct …9, third correct
        # …6", 2022 Ordinary Q4(c)), and goes with the ask before it.
        priced = [i for i, f in enumerate(u.further) if f[2]]
        if not priced or priced != list(range(priced[0], len(u.further))):
            self.problems.append(f'{u.label}: a further ask of a jointly priced part without a tariff of its own')
            return []
        starts = [u.further[i][0] for i in priced]
        ends = starts[1:] + [len(u.reprint)]
        tariffs = [u.further[i][2] for i in priced]
        seg_of, k = {}, 0
        for x in u.answers:
            seg_of[id(x)] = k
            if x.brk:
                k += 1
        src = {id(r): s for r, s in d.src}
        per = [[] for _ in starts]
        for r in rows:
            ks = {seg_of.get(id(x)) for x in src.get(id(r), [])}
            if len(ks) != 1 or None in ks or ks.pop() - 1 < priced[0]:
                self.problems.append(f'{u.label}: a further ask\'s row read across two asks, or the joint\'s')
                return []
            per[next(iter({seg_of.get(id(x)) for x in src.get(id(r), [])})) - 1 - priced[0]].append(r)
        pieces, after = [], self.at.get(u.key, 0)
        q, a = u.key[:2]
        for i, (s0, s1) in enumerate(zip(starts, ends)):
            hit = P.lift(' '.join(t for _, t in u.reprint[s0:s1]), after=after)
            if not hit or hit[1] < 0.85:
                self.problems.append(f'{u.label}: a further ask\'s words are not found in the paper')
                return []
            after = hit[3]
            card_rows, total = self._rows(u, per[i])
            if card_rows is None or total != PCC.tariff_total([tariffs[i]]):
                self.problems.append(f'{u.label}: a further ask pays {total} against its tariff {tariffs[i]}')
                return []
            words = re.sub(r'[\s,.;:?]+$', '', ' '.join(SENTENCES.split(hit[0])[0].split()[:8]))
            # The statements the part prints before this ask are its data ("A student noted that the length of the
            # liquid ... was 2.0 cm in an ice-water mixture and 10.2 cm in the steam above boiling water.", 2022 OL Q4(c)).
            before = P.lift(' '.join(t for _, t in u.reprint[:s0]), after=max(0, self.at.get(u.key, 0) - 5))
            data = [x for x in SENTENCES.split(before[0])[1:] if not x.endswith('?') and not ASKS.match(x)] \
                if before and before[1] >= 0.85 else []
            stem = ' '.join(stems + data)
            c = self._piece(card, i + 1, words, hit[0], stem, card_rows, total, [P.page_of(hit[2])])
            c['_ctx'] = (q, a, hit[0], stem, ' '.join(x.get('verbatim', '') for x in card_rows), False)
            pieces.append(c)
        return pieces

    def _words(self, u, words):
        """A ledger's 'words' for a jointly priced part or letter, lifted from the paper (95%+), a printed marker
        they open with kept ("(i) State the principle of conservation of energy. Define (ii) work, (iii) potential
        energy.", 2024 OL Q2(a), whose (ii) the scheme prints among the answers). None, with a PROBLEM, if not the
        paper's."""
        m = re.match(r'^\(\s*(?:[ivx]+|[a-r])\s*\)\s*', words)
        got = self.draft.paper.lift(words[m.end():] if m else words)
        if not got or got[1] < 0.95:
            self.problems.append(f'{u.label}: the ledger\'s words are not the paper\'s')
            return None
        return (m.group(0) if m else '') + got[0]

    def _figure(self, card, spec, which):
        """Crop a region of the scheme (a solution) or the paper (the question's own figure) to a PNG,
        catalogued with the alt text the ledger wrote after the crop was opened and looked at."""
        import hashlib
        import fitz
        f = spec[which]
        solution = which == 'solution'
        path = PCC.PS.scheme_path(self.year, self.level, self.deferred) if solution else \
            PCC.PS.paper_path(self.year, self.level, self.deferred)
        doc = fitz.open(path)
        key = f'physics-and-chemistry-{card["id"][3:]}-{"scheme" if solution else "paper"}'
        rel = f'/exam-figures/physics-and-chemistry/markbank/{key}.png'
        out = os.path.join(ROOT, 'public', rel.lstrip('/'))
        os.makedirs(os.path.dirname(out), exist_ok=True)
        page = doc[f['page'] - 1]
        rect = fitz.Rect(*f['rect'])
        # A figure can sit beside a neighbouring ask's marks while its own label
        # extends into the same margin (2010 HL Figure 16). Reviewed small holes
        # remove only that intrusion, as the printed-question cutter does.
        for bounds in f.get('holes', []):
            hole = fitz.Rect(*bounds)
            if not rect.contains(hole) or hole.is_empty or hole.width * hole.height >= rect.width * rect.height * 0.25:
                raise ValueError(f'{key}: a crop hole must be inside the crop and below one quarter of it')
            page.draw_rect(hole, color=None, fill=(1, 1, 1), overlay=True)
        page.get_pixmap(dpi=144, clip=rect).save(out)
        md5 = hashlib.md5(open(out, 'rb').read()).hexdigest()
        level = PCC.LEVEL_WORD[self.level].title()
        self.figures[key] = {
            'src': rel, 'md5': md5, 'alt': f['alt'], 'lettersVisible': [l[0] for l in f.get('labels', [])],
            'labelMeanings': [], 'questionRef': card['questionRef'], 'year': self.year,
            'level': PCC.LEVEL_WORD[self.level],
            'attribution': f'SEC Leaving Certificate Physics and Chemistry {self.year} {level} Level '
                           f'{"marking scheme" if solution else "examination paper"} — © State Examinations Commission',
            'sourceDocument': os.path.basename(os.path.realpath(path)), 'sourcePage': f['page'],
            'sourceRect': [round(v) for v in f['rect']], **({'solution': True} if solution else {})}
        if solution:
            card['figureKey'] = key
        else:
            card['questionFigureKey'] = key
            # The app reads a question figure as the printed ask and hides the card's typed words unless told it is
            # not (SessionScreen: questionFigure.includesPrompt !== false). These crops are the paper's figures, so
            # the words stay; 'prompt': True marks a crop that does print the whole ask. (10 Dec 2026: 2026 HL
            # Q4(b)(iv) and 14 other live cards showed a figure and no question.)
            card['questionFigureIncludesPrompt'] = bool(f.get('prompt'))
            if f.get('labels'):
                card['labelKey'] = [{'letter': a, 'meaning': b, 'askedInThisQuestion': c} for a, b, c in f['labels']]

    def _page_of(self, u):
        """The paper page the card's own words were lifted from (in paper order, so a part worded like an
        earlier one, "Identify A and B.", is found on its own page)."""
        text = ' '.join(t for _, t in u.reprint)
        if u.key in self.at and self.year not in PCC.PP.LIVE_YEARS:
            # Keyed by the unit, not its words: two parts printing the same words ("Calculate", 2023 OL Q3(a)(i) and
            # Q6(c)(iv)) each get their own page, and a part asked in a ledger's 'question' gets the page it is on.
            return self.draft.paper.page_of(self.at[u.key])
        if text in self.where:
            return self.draft.paper.page_of(self.where[text])
        hit = self.draft.paper.lift(text) if text else None
        return self.draft.paper.page_of(hit[2]) if hit and hit[1] >= 0.85 else None

    def _rows(self, u, rows):
        out = []
        total = 0
        routes = {}
        for i, r in enumerate(rows, 1):
            note = '; '.join(r.get('notes') or []) or None
            if r['kind'] == 'anyN':
                steps = r['steps']
                opts = [o for o in r['options'] if o]
                if self.year <= 2022:
                    # (E16) A bare "etc" closing the scheme's list is no option ("radio, television, photo flash,
                    # voltage detector, etc", 2018 Ordinary Q6(d)); nor is a separator left on an option's end.
                    opts = [re.sub(r'\s*/{1,2}\s*$', '', o) for o in opts if not re.fullmatch(r'\W*etc\W*', o, re.I)]
                if len(opts) < r['claim']:
                    self.problems.append(f'{u.label}: menu with {len(opts)} options for {r["claim"]} marks')
                    return None, 0
                if r.get('joined') and self.year <= 2022:
                    self.md_extra.extend(opts)
                group = {'claimMax': r['claim'], 'perOption': max(steps), 'options': opts}
                if len(set(steps)) > 1:
                    group['perOptionSteps'] = steps
                row = {'id': f'r{i}', 'kind': 'anyN', 'verbatim': ' / '.join(opts), 'marks': None, 'group': group}
                worth = sum(steps)
            elif r['kind'] == 'ask':
                row = {'id': f'r{i}', 'kind': 'criterion', 'verbatim': '__ASK__', 'marks': r['marks'], 'ask': True}
                worth = r['marks']
            elif r['kind'] == 'unprinted':
                row = {'id': f'r{i}', 'kind': 'criterion', 'verbatim': 'The scheme prints no answer for this part.',
                       'marks': r['marks'], 'contextNote': r['note'], 'unprinted': True}
                worth = r['marks']
            else:
                text = r['text'].strip()
                if self.year <= 2022 and not r.get('route'):
                    # (E16) A row ending on the scheme's separator, "/" or "//", with nothing after it on the card
                    # (2019 Higher Q12(d)(ii)): the separator is dropped, the words kept as printed.
                    text = re.sub(r'\s*/{1,2}\s*$', '', text)
                if not text:
                    self.problems.append(f'{u.label}: an empty row')
                    return None, 0
                if self.year <= 2017 and re.search(r'\s⁼\s', text):
                    # (A stacked fraction's "=" set level with the bars reads as raised type, "(19.6 × 0.18)/1 ⁼ (25 ×
                    # M₂)/1" (2016 Ordinary Q10(h), scheme p23): it is the equation's equals sign. The .md's reader
                    # block holds the line so read.)
                    text = re.sub(r'(?<=\s)⁼(?=\s)', '=', text)
                    self.md_extra.append(text)
                row = {'id': f'r{i}', 'kind': r['kind'], 'verbatim': text, 'marks': r['marks']}
                worth = r['marks']
                if r.get('joined') and self.year <= 2022:
                    self.md_extra.append(text)
                if CONTENT_FREE.match(text.lower()):
                    eg = re.search(r'\be\.?g\.?,?\s+(.+)$', text)
                    if eg and not CONTENT_FREE.match(eg.group(1).lower()):
                        # "any correct use e.g. magnification": the example is the answer the scheme prints.
                        row['verbatim'] = eg.group(1).strip()
                        note = (note + ' ' if note else '') + f'The scheme\'s line reads "{text}".'
                    elif i == len(rows):
                        row = {'id': f'r{i}', 'kind': 'criterion', 'verbatim': 'The scheme prints no answer for this part.',
                               'marks': r['marks'], 'unprinted': True}
                        note = (note + ' ' if note else '') + f'The scheme prints only "{text}" for this part.'
                    else:
                        self.problems.append(f'{u.label}: "{text}" names no answer and is not the last row')
                        return None, 0
            if note:
                row['contextNote'] = note
            if 'permittedMarks' in r:
                row.update(kind='criterion', permittedMarks=r['permittedMarks'])
            if r.get('route'):
                row['route'] = r['route']
                routes[r['route']] = routes.get(r['route'], 0) + worth
            else:
                total += worth
            out.append(row)
        # A card shows at most six required rows (MAX_ROWS, test/markBankDeck "structural caps"). Where the scheme's
        # alternative routes take a card past six (2023 HL Q5(b)(i): Ohm's law in five forms, two halves each), the
        # LAST routes' rows are joined, one row per route: the scheme's own lines side by side, the marks their printed
        # sum, the split said in a note. The first route keeps its split. Nothing is dropped or divided.
        if len(out) > 6 and routes and all(r['kind'] != 'anyN' for r in out):
            order = list(dict.fromkeys(r['route'] for r in out if r.get('route')))
            # This pending sitting still has seven rows after its alternative
            # is joined. Its first route also keeps all printed component marks.
            join_order = order if self.year == 2013 and self.level == 'hl' and u.label == 'Q9(e)' else order[1:]
            for name in reversed(join_order):
                if len(out) <= 6:
                    break
                grp = [r for r in out if r.get('route') == name]
                if len(grp) < 2 or any(r['marks'] is None or r.get('ask') or r.get('unprinted') for r in grp):
                    continue
                text = ' '.join(r['verbatim'] for r in grp)
                notes = [r['contextNote'] for r in grp if r.get('contextNote')]
                joined = {'id': grp[0]['id'], 'kind': grp[0]['kind'], 'verbatim': text,
                          'marks': sum(r['marks'] for r in grp), 'route': name,
                          'contextNote': ' '.join(notes + [f'The scheme prices this answer in parts: '
                                                           f'{" + ".join(str(r["marks"]) for r in grp)}.'])}
                if self.year <= 2013:
                    # The existing criterion-parts controls preserve every
                    # printed award when alternative routes exceed six rows.
                    # Gate to this pending batch; shipped sittings stay exact.
                    awards = {0}
                    for part in grp:
                        awards = {n + a for n in awards for a in part.get('permittedMarks', [0, part['marks']])}
                    joined.update(kind='criterion', permittedMarks=sorted(awards),
                                  parts=[{'id': f'p{j}', 'verbatim': part['verbatim'],
                                          'marks': part['marks'],
                                          'permittedMarks': part.get('permittedMarks', [0, part['marks']])}
                                         for j, part in enumerate(grp, 1)])
                at = out.index(grp[0])
                out = [r for r in out if r not in grp]
                out.insert(at, joined)
                self.md_extra.append(text)
            for i, r in enumerate(out, 1):
                r['id'] = f'r{i}'
        if routes:
            vals = set(routes.values())
            if len(vals) != 1:
                self.problems.append(f'{u.label}: routes pay {routes}')
                return None, 0
            total += vals.pop()
        return out, total

    def check_census(self):
        leaves, texts = self.leaves, self.leaf_texts
        keys = set()
        for c in self.cards:
            m = re.match(r'^\d{4} (?:HL|OL) Q(\d+)((?:\([^)]+\))*)(?:–\(([ivx]+)\))?', c['questionRef'])
            toks = re.findall(r'\(([^)]+)\)', m.group(2))
            keys.add((int(m.group(1)),) + tuple(toks))
            if m.group(3) and toks and toks[-1] in PCC.PS.ROMANS:
                # A joint card of romans filed at the first of them (D7): "2021 OL Q6(b)(i)–(ii)" covers both.
                for r in PCC.PS.ROMANS[PCC.PS.ROMANS.index(toks[-1]) + 1:PCC.PS.ROMANS.index(m.group(3)) + 1]:
                    keys.add((int(m.group(1)),) + tuple(toks[:-1]) + (r,))
        missing = []
        for leaf in leaves:
            q, letter, roman = leaf[-3], leaf[-2], leaf[-1]
            want = tuple(x for x in (letter, roman) if x)
            if not any(k[0] == q and (k[1:1 + len(want)] == want or want[:len(k) - 1] == k[1:]) for k in keys):
                missing.append('Q' + str(q) + ''.join(f'({x})' for x in want))
        # Printed letter totals: "(27)" at the end of a letter's last part.
        totals = {}
        if self.draft.scheme.era == 'A' and self.year not in PCC.PP.LIVE_YEARS and self.year <= 2022:
            # (D13, D4) The older papers print a mark after each group of asks, wherever the group ends: inside a
            # leaf ("Explain the underlined terms. (12) State the number of (i) protons ... (18)", 2022 Ordinary
            # Q8(a)), in the letter's own words above its romans ("State Ohm's law. (6)", 2021 Higher Q6(b); "(9)"
            # after the principle of conservation of momentum, 2021 Ordinary Q6(a)), or followed by a figure's labels
            # ("(18) A O2 B Figure 23", 2022 Ordinary Q12(a)). Every mark standing apart in the letter's own text and
            # its leaves' texts is added (paper.TRAILING_MARK_SUBJECTS gives a part the words
            # and marks printed after its first sentence). The 2023 sitting, carded under the check below, keeps it.
            # (... or after a list of the paper's terms, "... lone pairs NH3 bond pairs v-shaped (21)", 2021 Ordinary
            # Q12(b): a mark is a bracketed number standing apart, never "53(5)".)
            mark = re.compile(r'(?:(?<=\s)|^)\((\d{1,3})\)(?=\s|$)')
            leafset = set(leaves)
            for key, t in texts.items():
                q, a = key[-3], key[-2]
                if key not in leafset and (key[-1] is not None or not any(x[-3:-1] == (q, a) for x in leaves)):
                    continue
                t = ' '.join(t) if isinstance(t, list) else (t or '')
                if key not in leafset:
                    # (A letter's own words stop where its inline romans start: "Define (i) potential energy, (ii) work.
                    # (6)" is (i)'s and (ii)'s text too, 2016 Higher Q6(a).)
                    cut = re.split(r'\(\s*i\s*\)', t)
                    if self.year <= 2017 and len(cut) > 1 and (q, a, 'i') in {tuple(x[-3:]) for x in leaves}:
                        # (... cut only at the "(i)" whose words are the leaf (i)'s: a first run of romans inside one
                        # sentence, "Define (i) velocity, (ii) acceleration. (12)", before the run the census counts,
                        # "Calculate (i) the acceleration of the walrus ...", keeps its "(12)" (2013 Ordinary Q2(a)).)
                        own = texts.get(next(x for x in leaves if tuple(x[-3:]) == (q, a, 'i')))
                        own = ' '.join(own) if isinstance(own, list) else (own or '')
                        head = ' '.join(own.split()[:3])
                        at = [m.start() for m in re.finditer(r'\(\s*i\s*\)\s*', t)
                              if head and t[m.end():].startswith(head)]
                        t = t[:at[0]] if at else t
                    else:
                        t = cut[0]
                got = [int(x.group(1)) for x in mark.finditer(t)]
                if got:
                    totals[(q, a)] = totals.get((q, a), 0) + sum(got)
            # (E1) A question with no letters whose romans come after asks of its own: the census keeps those asks in
            # the question's stem, never as a text of its own, so their marks were not seen ("State the law of
            # conservation of energy. Define work and state its S.I. unit of measurement. (18)" and "(27)" above
            # "Calculate (i) the mass of the arrow ...", 2019 Ordinary Q2; Q8's "(24)"; 2018 Ordinary Q2's "(18)" and
            # "(9)"). The stem's marks are added, its words read up to where the last roman's printed words after
            # its own sentence begin (paper.TRAILING_MARK_SUBJECTS files those in the stem and in that roman's text
            # both), and cut at an inline "(i)" only where the roman (i)'s own words follow it.
            for q in sorted({x[-3] for x in leaves if x[-2] is None and x[-1] is not None}):
                if any(k[-3] == q and k[-2] is None and k[-1] is None for k in texts):
                    continue
                stem = self._stem(q)
                if not stem:
                    continue
                for leaf in [x for x in leaves if x[-3] == q]:
                    lt = texts.get(leaf)
                    lt = ' '.join(lt) if isinstance(lt, list) else (lt or '')
                    trail = re.split(r'(?<=[.?!])\s+', lt, maxsplit=1)
                    if len(trail) == 2 and len(trail[1].split()) >= 6:
                        at = stem.find(' '.join(trail[1].split()[:6]))
                        if at > 0:
                            stem = stem[:at]
                        elif self.year <= 2017:
                            # (... or any later sentence of the leaf's, a printed mark before it left out: the stem holds
                            # "Explain why the bale of hay may not land ... (12)" but not "(18) What energy conversion
                            # ...?", the sentence before it in 2014 Ordinary Q2(v)'s text.)
                            for sent in re.split(r'(?<=[.?!])\s+', trail[1]):
                                sent = re.sub(r'^\(\s*\d{1,3}\s*\)\s*', '', sent)
                                at = stem.find(' '.join(sent.split()[:6])) if len(sent.split()) >= 6 else -1
                                if at > 0:
                                    stem = stem[:at]
                                    break
                    if leaf[-1] == 'i' and lt:
                        m = re.search(r'\(\s*i\s*\)\s*' + re.escape(' '.join(lt.split()[:3])), stem)
                        if m:
                            stem = stem[:m.start()]
                got = [int(x.group(1)) for x in mark.finditer(stem)]
                if got:
                    totals[(q, None)] = totals.get((q, None), 0) + sum(got)
            leaves_for_end = []
        else:
            leaves_for_end = leaves
        for leaf in leaves_for_end:
            t = ' '.join(texts.get(leaf, []) if isinstance(texts.get(leaf), list) else [texts.get(leaf) or ''])
            live = self.year in PCC.PP.LIVE_YEARS
            # The total at the leaf's end, a figure's labels after it or not ("How was A rinsed before filling it
            # with the HCl? (36) A B", 2023 OL Q10(a); three short words at most, outside the live sittings).
            m = re.search(r'\((\d{1,3})\)\s*$' if live else r'(?<=[.?!])\s*\((\d{1,3})\)(?:\s+[\w°]{1,10}){0,3}\s*$|'
                          r'\((\d{1,3})\)\s*$', t)
            # ... and in the later layout a subtotal printed after an ask's closing stop with the next group's words
            # after it, in the same leaf: 2024 HL Q9(b) prints "(15)" after (vi), "(18)" after (x) and "(15)" after
            # (xi)(c), the lead-ins of (vii) and (xi) read into (vi)'s and (x)'s leaves (a check of the end alone held
            # the letter to 15). Not for the live 2025 and 2026 sittings, carded under the end-only check.
            inner = [] if live or self.draft.scheme.era != 'B' else \
                [int(x.group(1)) for x in re.finditer(r'(?<=[.?!])\s*\((\d{1,3})\)(?=\s+\S)', t)
                 if not m or x.start() < m.start()]
            if m or inner:
                # The older papers print a subtotal after each group of asks in a letter ((6), (12), (6)): add them
                # (every one a leaf prints, where its groups were carded apart, _split).
                totals[(leaf[-3], leaf[-2])] = totals.get((leaf[-3], leaf[-2]), 0) + (
                    sum(self.split[leaf]) if leaf in self.split else int(m.group(1) or m.group(2)) if m else 0) + (
                    0 if leaf in self.split else sum(inner))
        sums = {}
        letters = {(leaf[-3], leaf[-2]) for leaf in leaves}
        for c in self.cards:
            m = re.match(r'^\d{4} (?:HL|OL) Q(\d+)(?:\(([a-r])\))?', c['questionRef'])
            q, a = int(m.group(1)), m.group(2)
            if a and (q, a) not in letters and (q, None) in letters:
                a = None        # a letterless question's roman (i), "2024 OL Q10(i)"
            sums[(q, a)] = sums.get((q, a), 0) + c['totalMarks']
        # A ledger's TOTALS names a letter whose printed total the scheme's own tariffs do not reach (the cards follow
        # the scheme; a total is never made up): {'Q10(a)': 'why'}. Reported as NOTED, not TOTAL.
        noted = getattr(self.mod, 'TOTALS', {}) if self.mod else {}
        self.noted = {}
        bad_totals = []
        for (q, a), v in totals.items():
            if sums.get((q, a)) == v:
                continue
            label = f'Q{q}' + (f'({a})' if a else '')
            if label in noted:
                self.noted[label] = f'cards {sums.get((q, a))} vs printed {v}: {noted[label]}'
            else:
                bad_totals.append(f'Q{q}({a}): cards {sums.get((q, a))} vs printed {v}')
        return leaves, missing, bad_totals

    def _stem(self, q):
        """The words the paper prints above a question's parts, as the census reads them (paper.Paper.stem)."""
        files = [PCC.PS.paper_path(self.year, self.level, self.deferred)] if self.deferred else None
        return CEN.PP.Paper(SUBJECT, self.year, self.level, files=files).stem(q) or ''

    def write(self):
        cards = json.load(open(AUTHORED, encoding='utf-8')) if os.path.exists(AUTHORED) else []
        prefix = f'pc-{self.year}-{self.level}{"-deferred" if self.deferred else ""}-'
        keep = [c for c in cards if not (c['id'].startswith(prefix) and
                                         (self.deferred or not c['id'][len(prefix):].startswith('deferred-')))]
        keep += self.cards
        keep.sort(key=lambda c: (-c['year'], c['level'], c['id']))
        man_path = os.path.join(ROOT, 'components', 'MarkBank', f'figures-{SUBJECT}.json')
        man = json.load(open(man_path, encoding='utf-8')) if os.path.exists(man_path) else {}
        stem = f'physics-and-chemistry-{self.year}-{self.level}{"-deferred" if self.deferred else ""}-'
        man = {k: v for k, v in man.items() if not (k.startswith(stem) and
                                                    (self.deferred or not k[len(stem):].startswith('deferred-')))}
        man.update(self.figures)
        with open(man_path, 'w', encoding='utf-8') as fh:
            json.dump(dict(sorted(man.items())), fh, ensure_ascii=False, indent=1)
            fh.write('\n')
        with open(AUTHORED, 'w', encoding='utf-8') as fh:
            json.dump(keep, fh, ensure_ascii=False, indent=1)
            fh.write('\n')


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('year', type=int)
    ap.add_argument('level')
    ap.add_argument('--deferred', action='store_true')
    ap.add_argument('--units', action='store_true')
    ap.add_argument('--write', action='store_true')
    ap.add_argument('--force', action='store_true', help='write despite problems (local trial builds only)')
    args = ap.parse_args()
    s = Sitting(args.year, args.level, args.deferred)
    if args.units:
        for u in s.draft.units:
            mark = 'REFUSED ' + s.draft.problems[u.key] if u.key in s.draft.problems else (
                'ok' if u.key in s.draft.rows else '')
            print(f'{u.label:14} {mark}')
            k = 0
            for a in u.answers:
                if a.note:
                    print(f'      N  {a.text[:100]}')
                else:
                    print(f'   {k:3d}  {a.text[:100]}  || {a.cell or ""}')
                    k += 1
    leaves, missing, bad_totals = s.check_census()
    marks = sum(c['totalMarks'] for c in s.cards)
    print(f'{args.year} {args.level}: {len(s.cards)} cards, {marks} marks; census {len(leaves)} leaves, '
          f'{len(leaves) - len(missing)} covered')
    for p in s.problems:
        print('  PROBLEM', p)
    for m in missing:
        print('  UNCOVERED', m)
    for b in bad_totals:
        print('  TOTAL', b)
    for label, why in getattr(s, 'noted', {}).items():
        print(f'  NOTED {label}: {why}')
    for label, why in s.unsplit.items():
        print(f'  UNSPLIT {label}: {why} (one card for its printed subtotals)')
    if args.write:
        if (s.problems or missing or bad_totals) and not args.force:
            print('refused: nothing written')
            sys.exit(1)
        s.write()
        import subprocess
        pdf = PCC.PS.scheme_path(args.year, args.level, args.deferred)
        md = PCC.PS.md_path(args.year, args.level, args.deferred)
        subprocess.run([sys.executable, os.path.join(ROOT, 'scripts', 'markbank', 'extract-scheme.py'), pdf, '-o', md],
                       check=True, stdout=subprocess.DEVNULL)
        PCC.PS.append_md(s.draft.scheme, list(dict.fromkeys(s.md_extra)))
        print(f'wrote {len(s.cards)} cards to {os.path.relpath(AUTHORED, ROOT)} and {os.path.relpath(md, ROOT)}')


if __name__ == '__main__':
    main()


# Where one syllabus topic sits under several exam-topic headings, the words of each heading.
HEADING_VOCAB = {
    'c-acids-and-bases': r'acid|\bbase|alkali|\bph\b|indicator|titrat|neutralis|volumetric|burette|pipette|molar|'
                         r'concentration|standard solution|br.nsted|\bsalt',
    'c-atomic-theory': r'\batom|electron configuration|energy level|orbital|sublevel|isotope|relative atomic mass|'
                       r'mass spectrometer|emission spectrum|flame test|bohr|proton|neutron|nucleus|ionisation energy|'
                       r'quantum',
    'c-bonding-and-molecular-theory': r'\bbond|ionic|covalent|polar|intermolecular|van der waals|lattice|shape|'
                                      r'electronegativity|dot and cross|allotrope|graphite|diamond|crystal|valency',
    'c-chemical-equations': r'equation|balance|\bmoles?\b|molar mass|relative molecular mass|percentage by mass|'
                            r'empirical formula|s\.t\.p|formula',
    'c-chlorides': r'chloride|hydrochloric|chlorine',
    'c-electrochemistry-and-the-activity-series': r'electroly|electrode|anode|cathode|activity series|'
                                                  r'electrochemical series|faraday|electroplat|displace|liberate',
    'c-hydrides': r'hydride|ammonia',
    'c-organic-chemistry': r'organic|hydrocarbon|alkane|alkene|alkyne|benzene|aromatic|homologous|isomer|'
                           r'functional group|alcohol|carboxylic|ester|polymer|cracking',
    'c-oxidation-and-reduction': r'oxidi[sz]|reduc|redox|oxidation number',
    'c-oxides': r'oxide',
    'c-the-elements': r'periodic table|\bgroup\b|\bperiod\b|alkali metal|halogen|noble gas|transition metal|'
                      r'\belements?\b|non-metal',
    'c-thermochemistry': r'heat of|exothermic|endothermic|enthalpy|δh|∆h|calorimeter|combustion|fuel|kj',
    'p-acceleration': r'accelerat|velocity-time|v = u \+ at|s = ut',
    'p-force-mass-momentum': r'\bforce|newton.s|momentum|inertia|f = ma|collision',
    'p-gravitation': r'gravitation|universal|\borbit|satellite|\bmoon|\bplanet',
    'p-pressure-moments-gravity': r'weight|pressure|moment|centre of gravity|density|equilibrium',
    'p-speed-displacement-velocity': r'speed|displacement|velocity|distance',
    'p-conductors-insulators-and-electric-fields': r'electric field|charge|electroscope|conductor|insulator',
    'p-current-electricity': r'current|resist|ohm|circuit|fuse|potential difference|voltage',
    'p-electromagnetic-induction-ac-dc-transformers': r'induc|transformer|alternating|a\.c\.|generator|dynamo',
    'p-light-waves-and-particles': r'wave|light|photo|interference|diffraction|spectrum|colour|electromagnetic',
    'p-radioactivity': r'radioactiv|alpha|beta|gamma|half-life|nucle|fission|fusion|isotope',
    'p-reflection-and-mirrors': r'reflect|mirror',
    'p-refraction-and-lenses': r'refract|lens|critical angle|snell',
    'p-work-energy-power': r'work|energy|power|joule|watt',
}


# Asks whose heading was decided by READING the part (CARD-STANDARD 9: the crosswalk and the words gave a
# heading the part does not ask about), each with what it asks. 11 Dec 2026, from the StudyClix parity check.
FILING_READ = {
    # Read each 2012/2013 ask, 15 Dec 2026: choose its own operation or
    # concept, including where the surrounding question concerns a compound.
    'pc-2012-hl-q2-iv': ('p-work-energy-power', 'calculates power during braking'),
    'pc-2012-hl-q7-e': ('c-chemical-equations', 'converts gas volume at STP to a number of molecules'),
    'pc-2012-hl-q7-l': ('c-chemical-equations', 'calculates percentage composition from a formula'),
    'pc-2012-hl-q8-c-5': ('c-bonding-and-molecular-theory', 'explains the molecular dipole of ammonia'),
    'pc-2012-hl-q10-b': ('c-electrochemistry-and-the-activity-series', 'compares metal reactivities with water'),
    'pc-2012-hl-q10-c': ('c-oxidation-and-reduction', 'defines oxidation by electron transfer'),
    'pc-2012-hl-q10-d-3': ('c-electrochemistry-and-the-activity-series', 'writes the two electrode reactions in electrolysis'),
    'pc-2012-hl-q10-d-i': ('c-electrochemistry-and-the-activity-series', 'calculates charge passed during electrolysis'),
    'pc-2012-hl-q10-d-ii': ('c-electrochemistry-and-the-activity-series', 'calculates magnesium deposited during electrolysis'),
    'pc-2012-hl-q12-c-2': ('c-oxides', 'explains the amphoteric character of aluminium oxide'),
    'pc-2012-hl-q12-c-i': ('c-chemical-equations', 'calculates amount of aluminium oxide in a reaction'),
    'pc-2012-hl-q12-c-iii': ('c-chemical-equations', 'calculates product mass using reaction stoichiometry'),
    'pc-2012-ol-q2-iv': ('p-force-mass-momentum', 'calculates the net accelerating force'),
    'pc-2012-ol-q7-f': ('c-chemical-equations', 'calculates percentage composition from a formula'),
    'pc-2012-ol-q7-k': ('c-electrochemistry-and-the-activity-series', 'orders metals by increasing activity'),
    'pc-2012-ol-q7-l': ('c-oxides', 'gives an example of an amphoteric oxide'),
    'pc-2012-ol-q8-c': ('c-bonding-and-molecular-theory', 'identifies the most electronegative element'),
    'pc-2012-ol-q8-c-2': ('c-bonding-and-molecular-theory', 'explains why argon has no electronegativity value'),
    'pc-2012-ol-q12-a-2': ('c-the-elements', 'describes magnesium at room temperature'),
    'pc-2012-ol-q12-a-3': ('c-the-elements', 'describes bromine at room temperature'),
    'pc-2012-ol-q12-a-4': ('c-the-elements', 'gives a use of magnesium'),
    'pc-2012-ol-q12-b-v': ('c-the-elements', 'describes the test for oxygen'),
    'pc-2012-ol-q12-b-vi': ('c-the-elements', 'gives a commercial use of oxygen'),
    'pc-2013-hl-q5-c': ('p-current-electricity', 'calculates shower current from electrical power and voltage'),
    'pc-2013-hl-q8-a': ('c-bonding-and-molecular-theory', 'draws electron transfer forming an ionic bond'),
    'pc-2013-hl-q8-a-2': ('c-bonding-and-molecular-theory', 'describes the arrangement of ions in an ionic crystal'),
    'pc-2013-hl-q10-e': ('c-electrochemistry-and-the-activity-series', 'observes the joined zinc and copper electrodes in acid'),
    'pc-2013-hl-q10-f-i': ('c-oxidation-and-reduction', 'defines oxidation by electron transfer'),
    'pc-2013-hl-q12-b-3': ('c-electrochemistry-and-the-activity-series', 'writes the cathode reaction in electrolysis'),
    'pc-2013-hl-q12-d': ('c-thermochemistry', 'states Hess law'),
    'pc-2013-hl-q12-d-3': ('c-oxides', 'compares the environmental effects of exhaust gases and their converted products'),
    'pc-2013-ol-q1-a': ('p-speed-displacement-velocity', 'calculates distance from constant speed and time'),
    'pc-2013-ol-q1-b': ('p-force-mass-momentum', 'calculates force from mass and acceleration'),
    'pc-2013-ol-q7-c': ('c-bonding-and-molecular-theory', 'compares electronegativity values'),
    'pc-2013-ol-q7-d': ('c-electrochemistry-and-the-activity-series', 'identifies a low-activity metal found free in nature'),
    'pc-2013-ol-q7-e': ('c-bonding-and-molecular-theory', 'identifies a molecule with a dipole moment'),
    'pc-2013-ol-q7-f': ('c-chemical-equations', 'calculates atom count from mass and the Avogadro constant'),
    'pc-2013-ol-q7-g': ('c-chemical-equations', 'calculates percentage composition from a formula'),
    'pc-2013-ol-q7-k': ('c-thermochemistry', 'states Hess law'),
    'pc-2013-ol-q7-n': ('c-organic-chemistry', 'gives a use of ethanoic acid'),
    'pc-2013-ol-q8-a-2': ('c-the-elements', 'gives the molecular formula of elemental chlorine, not a chloride'),
    'pc-2013-ol-q8-a-3': ('c-bonding-and-molecular-theory', 'draws the electron arrangement of covalently bonded chlorine'),
    'pc-2013-ol-q11-c-2': ('c-thermochemistry', 'calculates energy released on combustion'),
    'pc-2013-ol-q12-a': ('c-organic-chemistry', 'describes ethanol at room temperature'),
    'pc-2013-ol-q12-a-2': ('c-the-elements', 'describes sodium at room temperature'),
    # Read against the 2013/2012 papers: organic structures and preparation are
    # not filed under Chemical Equations merely because their ask says formula.
    'pc-2013-hl-q11-d': ('c-organic-chemistry', 'reagents and reaction for preparing ethyne'),
    'pc-2013-hl-q7-l': ('c-organic-chemistry', 'water connection on a Liebig condenser used in preparation'),
    'pc-2013-hl-q7-n': ('c-organic-chemistry', 'ultraviolet initiation of methane chlorination'),
    'pc-2013-hl-q7-o': ('c-organic-chemistry', 'molecular structure of the ester methyl ethanoate'),
    'pc-2013-ol-q7-o': ('c-organic-chemistry', 'chemical formula of benzene'),
    'pc-2012-hl-q11-i': ('c-organic-chemistry', 'name and structural formula of ethyl ethanoate'),
    'pc-2012-hl-q7-n': ('c-organic-chemistry', 'methane substitution with chlorine in sunlight'),
    'pc-2012-ol-q11-iv': ('c-organic-chemistry', 'structural formula of butane'),
    'pc-2023-hl-q7-k': ('c-electrochemistry-and-the-activity-series',
                        'orders metals by how readily they give up electrons: the activity series'),
    'pc-2024-hl-q7-m': ('c-electrochemistry-and-the-activity-series', 'what rusting (corrosion) needs'),
    'pc-2024-hl-q7-i': ('c-thermochemistry', "states Hess's law"),
    # Read 12 Dec 2026 against the StudyClix headings for 2016/2017 Higher.
    'pc-2017-hl-q7-l': ('c-thermochemistry', 'calculates a heat of solution from the energy released'),
    'pc-2016-hl-q5-b-vi-2': ('p-electromagnetic-induction-ac-dc-transformers',
                             'why electricity is transmitted at high voltage (as the shipped transmission asks)'),
    'pc-2016-hl-q2-a-i': ('p-acceleration', 'defines mass (as 2023 OL Q2(a)(i))'),
    'pc-2016-hl-q2-c-i': ('p-acceleration', "a car's velocity after it accelerates from P to Q"),
    'pc-2016-hl-q2-c-ii': ('p-acceleration', "the car's velocity-time graph through acceleration and braking"),
    # Read 14 Dec 2026 against the StudyClix headings for 2014/2015 Higher.
    'pc-2015-hl-q3-c-2': ('p-light-waves-and-particles',
                          'where infrared radiation lies beyond the red end of the spectrum'),
    'pc-2015-hl-q3-c-3': ('p-light-waves-and-particles', 'how infrared radiation is detected'),
}


# Independently settled own-ask readings under CARD-STANDARD section 9.
# r2: matching independent readings; r3: an eligible third reader settled a difference.
FILING_SETTLED = {
    'pc-2012-hl-q1-a': (('p-speed-displacement-velocity',), 'r2', 'Defines displacement as directed distance.'),
    'pc-2012-hl-q1-d': (('p-reflection-and-mirrors',), 'r2', 'Explains lateral inversion of an image.'),
    'pc-2012-hl-q1-h': (('p-heat',), 'r2', 'Identifies properties used to measure temperature.'),
    'pc-2012-hl-q1-i': (('p-heat',), 'r2', 'Interprets thermometric property values on the Celsius scale.'),
    'pc-2012-hl-q1-j': (('p-heat',), 'r2', 'States kinetic theory assumptions for gases.'),
    'pc-2012-hl-q10-a': (('c-electrochemistry-and-the-activity-series',), 'r2', "Explains magnesium's reactivity and natural occurrence."),
    'pc-2012-hl-q10-b': (('c-electrochemistry-and-the-activity-series',), 'r2', "Compares metals' reactivities with water."),
    'pc-2012-hl-q10-c': (('c-oxidation-and-reduction',), 'r2', 'Defines oxidation by electron loss.'),
    'pc-2012-hl-q10-c-2': (('c-oxidation-and-reduction',), 'r2', 'Identifies the species reduced during magnesium extraction.'),
    'pc-2012-hl-q10-c-3': (('c-oxidation-and-reduction',), 'r2', 'Defines reduction by electron gain.'),
    'pc-2012-hl-q10-c-4': (('c-oxidation-and-reduction',), 'r2', 'Identifies the reducing agent.'),
    'pc-2012-hl-q10-c-5': (('c-electrochemistry-and-the-activity-series',), 'r2', "Explains sacrificial protection using magnesium's greater reactivity."),
    'pc-2012-hl-q10-d': (('c-electrochemistry-and-the-activity-series',), 'r2', 'Defines electrolysis as electrically driven chemical change.'),
    'pc-2012-hl-q10-d-2': (('c-electrochemistry-and-the-activity-series',), 'r2', "States Faraday's first law of electrolysis."),
    'pc-2012-hl-q10-d-3': (('c-electrochemistry-and-the-activity-series',), 'r2', 'Writes the electrode reactions in magnesium chloride electrolysis.'),
    'pc-2012-hl-q10-d-4': (('c-electrochemistry-and-the-activity-series',), 'r3', 'Molten salt must conduct during electrolysis.'),
    'pc-2012-hl-q10-d-i': (('p-current-electricity',), 'r3', 'Charge follows directly from current and time.'),
    'pc-2012-hl-q10-d-ii': (('c-electrochemistry-and-the-activity-series',), 'r2', "Uses Faraday's law to calculate deposited magnesium."),
    'pc-2012-hl-q12-a': (('c-atomic-theory',), 'r2', 'Identifies an atomic orbital from its shape.'),
    'pc-2012-hl-q12-a-2': (('c-atomic-theory',), 'r2', "Writes phosphorus's electron configuration."),
    'pc-2012-hl-q12-a-3': (('c-atomic-theory',), 'r2', 'Counts occupied atomic orbitals.'),
    'pc-2012-hl-q12-a-i': (('c-atomic-theory',), 'r2', 'Defines an atomic energy level.'),
    'pc-2012-hl-q12-a-ii': (('c-atomic-theory',), 'r2', 'Defines an atomic orbital.'),
    'pc-2012-hl-q12-b': (('c-acids-and-bases',), 'r2', 'Distinguishes strong and weak proton donors.'),
    'pc-2012-hl-q12-b-2': (('c-acids-and-bases',), 'r2', 'Identifies conjugate partners and a proton acceptor.'),
    'pc-2012-hl-q12-b-i': (('c-acids-and-bases',), 'r2', 'Defines a Brønsted-Lowry acid.'),
    'pc-2012-hl-q12-b-ii': (('c-acids-and-bases',), 'r2', 'Defines a conjugate acid-base pair.'),
    'pc-2012-hl-q12-c': (('c-chemical-equations',), 'r2', 'Defines the mole and amount of substance.'),
    'pc-2012-hl-q12-c-2': (('c-acids-and-bases',), 'r3', 'Amphoteric means acting as either acid or base.'),
    'pc-2012-hl-q12-c-i': (('c-chemical-equations',), 'r2', 'Converts aluminium oxide mass into moles.'),
    'pc-2012-hl-q12-c-ii': (('c-chemical-equations',), 'r2', 'Uses reaction stoichiometry to find water moles.'),
    'pc-2012-hl-q12-c-iii': (('c-chemical-equations',), 'r2', 'Calculates product mass using reaction stoichiometry.'),
    'pc-2012-hl-q12-d': (('c-thermochemistry',), 'r2', 'Defines the molar heat of combustion.'),
    'pc-2012-hl-q12-d-2': (('c-thermochemistry',), 'r2', "Combines reaction enthalpies using Hess's law."),
    'pc-2012-hl-q12-d-3': (('c-organic-chemistry',), 'r2', 'Names the displayed aromatic hydrocarbon.'),
    'pc-2012-hl-q2': (('p-work-energy-power',), 'r2', 'Defines kinetic energy.'),
    'pc-2012-hl-q2-2': (('p-work-energy-power',), 'r2', 'Defines power as the rate of doing work.'),
    'pc-2012-hl-q2-3': (('p-force-mass-momentum',), 'r2', "States Newton's second law."),
    'pc-2012-hl-q2-4': (('p-force-mass-momentum',), 'r2', 'Derives the newton from force, mass and acceleration.'),
    'pc-2012-hl-q2-5': (('p-force-mass-momentum',), 'r3', 'Apparatus tests how applied force determines acceleration.'),
    'pc-2012-hl-q2-6': (('p-force-mass-momentum',), 'r3', 'Measurements establish the proportionality in Newton’s second law.'),
    'pc-2012-hl-q2-7': (('p-work-energy-power',), 'r2', 'Identifies energy conversions during braking.'),
    'pc-2012-hl-q2-iii': (('p-force-mass-momentum',), 'r2', "Calculates braking force using Newton's second law."),
    'pc-2012-hl-q2-iv': (('p-work-energy-power',), 'r2', 'Calculates braking power from work and elapsed time.'),
    'pc-2012-hl-q4': (('p-heat',), 'r2', 'States the gas pressure-volume relationship at constant temperature.'),
    'pc-2012-hl-q4-2': (('p-heat',), 'r2', "Describes an experiment verifying Boyle's gas law."),
    'pc-2012-hl-q4-3': (('p-heat',), 'r2', 'Distinguishes real and ideal gas behaviour.'),
    'pc-2012-hl-q4-4': (('p-heat',), 'r2', 'Explains conditions for ideal gas behaviour.'),
    'pc-2012-hl-q4-5': (('p-heat',), 'r2', 'Interprets absolute zero using gas volume and temperature.'),
    'pc-2012-hl-q4-i': (('p-heat',), 'r2', 'Applies the ideal gas equation to measured gas data.'),
    'pc-2012-hl-q4-ii': (('p-heat',), 'r2', "Uses Boyle's gas law to deduce pressure."),
    'pc-2012-hl-q4-iii': (('p-heat',), 'r2', 'Identifies absolute zero on a temperature graph.'),
    'pc-2012-hl-q6-a': (('p-gravitation',), 'r2', "States Newton's inverse-square law of gravitation."),
    'pc-2012-hl-q6-a-2': (('p-gravitation',), 'r2', 'Measures gravitational acceleration experimentally.'),
    'pc-2012-hl-q6-a-3': (('p-gravitation',), 'r2', 'Calculates gravitational attraction between two masses.'),
    'pc-2012-hl-q6-a-4': (('p-force-mass-momentum',), 'r3', 'Friction resists the small attraction between stationary spheres.'),
    'pc-2012-hl-q7-a-i': (('c-atomic-theory',), 'r2', 'Counts neutrons from mass and atomic numbers.'),
    'pc-2012-hl-q7-a-ii': (('c-atomic-theory',), 'r2', 'Counts electrons in a charged ion.'),
    'pc-2012-hl-q7-b': (('c-atomic-theory',), 'r2', 'Defines first ionisation energy.'),
    'pc-2012-hl-q7-c': (('c-bonding-and-molecular-theory',), 'r2', "Relates diamond's hardness to its covalent network."),
    'pc-2012-hl-q7-d': (('c-atomic-theory',), 'r2', 'Interprets electronic energy levels and transition frequency.'),
    'pc-2012-hl-q7-e': (('c-chemical-equations',), 'r2', 'Converts gas volume into moles and molecules.'),
    'pc-2012-hl-q7-f': (('c-thermochemistry',), 'r2', 'Distinguishes heat release from heat absorption.'),
    'pc-2012-hl-q7-g': (('c-bonding-and-molecular-theory',), 'r3', 'Ionic mobility explains conductivity in solution versus solid.'),
    'pc-2012-hl-q7-h': (('c-acids-and-bases',), 'r2', 'Calculates the pH of a strong base.'),
    'pc-2012-hl-q7-i': (('c-chemical-equations',), 'r2', 'Writes the balanced sodium-water reaction equation.'),
    'pc-2012-hl-q7-j': (('c-oxides',), 'r2', 'Identifies uses of sulfur dioxide and hydrogen peroxide.'),
    'pc-2012-hl-q7-k': (('c-chemical-equations',), 'r2', 'Balances atoms in the supplied chemical equation.'),
    'pc-2012-hl-q7-l': (('c-chemical-equations',), 'r2', 'Calculates percentage composition from relative formula mass.'),
    'pc-2012-hl-q7-m': (('c-organic-chemistry',), 'r2', 'Draws a structural isomer of an alkane.'),
    'pc-2012-hl-q7-n': (('c-organic-chemistry',), 'r2', 'Writes the photochemical substitution reaction of methane with chlorine.'),
    'pc-2012-hl-q7-o': (('c-organic-chemistry',), 'r2', 'Draws the carbonyl functional group.'),
    'pc-2012-hl-q8-b-3': (('c-the-elements',), 'r2', 'Identifies a characteristic property of transition metals.'),
    'pc-2012-ol-q1-a': (('p-gravitation',), 'r3', 'Weight follows from mass and gravitational acceleration.'),
    'pc-2012-ol-q1-b': (('p-work-energy-power',), 'r2', 'Calculates mechanical work from force and displacement.'),
    'pc-2012-ol-q1-c': (('p-heat',), 'r2', 'Converts Celsius temperature to kelvin.'),
    'pc-2012-ol-q1-d': (('p-heat',), 'r2', 'Identifies a thermometric property.'),
    'pc-2012-ol-q1-e': (('p-refraction-and-lenses',), 'r2', 'Identifies total internal reflection inside a prism.'),
    'pc-2012-ol-q1-f': (('p-reflection-and-mirrors',), 'r2', 'Identifies a use of a concave mirror.'),
    'pc-2012-ol-q1-g': (('p-reflection-and-mirrors',), 'r2', 'Completes the law of reflection.'),
    'pc-2012-ol-q1-h': (('p-conductors-insulators-and-electric-fields',), 'r2', 'Draws the electric field of a positive charge.'),
    'pc-2012-ol-q1-i': (('p-conductors-insulators-and-electric-fields',), 'r2', "Identifies charge separation in Coulomb's law."),
    'pc-2012-ol-q1-j': (('p-current-electricity',), 'r2', 'Calculates the equivalent resistance of series resistors.'),
    'pc-2012-ol-q1-k': (('p-current-electricity',), 'r2', 'Calculates electrical energy consumption in kilowatt-hours.'),
    'pc-2012-ol-q1-l': (('p-current-electricity',), 'r3', 'Higher voltage reduces resistive transmission losses.'),
    'pc-2012-ol-q1-m': (('p-electromagnetic-induction-ac-dc-transformers',), 'r2', 'Identifies a device that uses a transformer.'),
    'pc-2012-ol-q1-n': (('p-radioactivity',), 'r2', 'Applies successive radioactive half-lives.'),
    'pc-2012-ol-q1-o': (('p-radioactivity',), 'r2', 'States mass-energy equivalence.'),
    'pc-2012-ol-q10-i': (('c-acids-and-bases',), 'r2', 'Identifies an acid-base titration.'),
    'pc-2012-ol-q10-ii': (('c-acids-and-bases',), 'r2', 'Identifies the apparatus used for an acid-base titration.'),
    'pc-2012-ol-q10-iii': (('c-acids-and-bases',), 'r2', 'Describes correct pipette use in an acid-base titration.'),
    'pc-2012-ol-q10-iv': (('c-acids-and-bases',), 'r2', "Explains an indicator's role in detecting neutralisation."),
    'pc-2012-ol-q10-v': (('c-acids-and-bases',), 'r2', 'Identifies safety precautions for an acid-base titration.'),
    'pc-2012-ol-q10-vi': (('c-chemical-equations',), 'r2', 'Completes the balanced neutralisation reaction equation.'),
    'pc-2012-ol-q10-vii': (('c-acids-and-bases',), 'r3', 'Neutralisation volumes determine the sodium hydroxide concentration.'),
    'pc-2012-ol-q10-viii': (('c-acids-and-bases',), 'r2', 'Explains improving the accuracy of an acid-base titration.'),
    'pc-2012-ol-q11-ix': (('c-thermochemistry',), 'r2', 'Converts reaction enthalpy into molar heat of combustion.'),
    'pc-2012-ol-q11-vii': (('c-thermochemistry',), 'r2', 'Identifies an exothermic reaction from its enthalpy change.'),
    'pc-2012-ol-q11-viii': (('c-thermochemistry',), 'r2', 'Defines the heat of combustion.'),
    'pc-2012-ol-q11-x': (('c-oxides',), 'r2', 'Identifies chemical tests for carbon dioxide.'),
    'pc-2012-ol-q12-a': (('c-chemical-equations',), 'r2', 'Defines the mole as an amount of substance.'),
    'pc-2012-ol-q12-a-2': (('c-the-elements',), 'r2', "Describes magnesium's physical appearance."),
    'pc-2012-ol-q12-a-3': (('c-the-elements',), 'r2', "Describes bromine's physical appearance."),
    'pc-2012-ol-q12-a-4': (('c-the-elements',), 'r2', 'Identifies a use of elemental magnesium.'),
    'pc-2012-ol-q12-a-i': (('c-chemical-equations',), 'r2', 'Converts magnesium mass into moles.'),
    'pc-2012-ol-q12-a-ii': (('c-chemical-equations',), 'r2', 'Calculates product mass using reaction stoichiometry.'),
    'pc-2012-ol-q12-b-i': (('c-oxides',), 'r2', 'Identifies the formula of hydrogen peroxide.'),
    'pc-2012-ol-q12-b-ii': (('c-oxides',), 'r2', "Describes hydrogen peroxide's appearance."),
    'pc-2012-ol-q12-b-iii': (('c-the-elements',), 'r3', 'Identify manganese dioxide in the laboratory preparation of oxygen.'),
    'pc-2012-ol-q12-b-iv': (('c-the-elements',), 'r3', 'Identify the catalyst’s role in oxygen preparation.'),
    'pc-2012-ol-q12-b-v': (('c-the-elements',), 'r2', 'Describes the identification test for oxygen.'),
    'pc-2012-ol-q12-b-vi': (('c-the-elements',), 'r2', 'Identifies a commercial use of oxygen.'),
    'pc-2012-ol-q12-c': (('c-bonding-and-molecular-theory',), 'r2', 'Defines a nonbonding electron pair.'),
    'pc-2012-ol-q12-c-2': (('c-bonding-and-molecular-theory',), 'r2', "Shows water's bonding and lone electron pairs."),
    'pc-2012-ol-q12-c-3': (('c-bonding-and-molecular-theory',), 'r2', 'Relates electron pairs to molecular shapes.'),
    'pc-2012-ol-q2': (('p-gravitation',), 'r2', 'Describes experimental measurement of gravitational acceleration.'),
    'pc-2012-ol-q2-2': (('p-gravitation',), 'r2', 'Improves accuracy when measuring gravitational acceleration.'),
    'pc-2012-ol-q2-3': (('p-force-mass-momentum',), 'r2', "Applies Newton's first law to constant velocity."),
    'pc-2012-ol-q2-i': (('p-acceleration',), 'r2', 'Defines acceleration as velocity change per unit time.'),
    'pc-2012-ol-q2-iii': (('p-acceleration',), 'r2', 'Calculates acceleration from velocity change and time.'),
    'pc-2012-ol-q2-iv': (('p-force-mass-momentum',), 'r2', 'Calculates net force from mass and acceleration.'),
    'pc-2012-ol-q6-b': (('p-light-waves-and-particles',), 'r2', 'Identifies radiations in the electromagnetic spectrum.'),
    'pc-2012-ol-q6-b-2': (('p-conductors-insulators-and-electric-fields',), 'r2', 'Describes electrostatic charging by induction.'),
    'pc-2012-ol-q6-b-3': (('p-light-waves-and-particles',), 'r2', 'Identifies the photoelectric effect.'),
    'pc-2012-ol-q6-b-4': (('p-light-waves-and-particles',), 'r2', 'Explains electron emission under ultraviolet illumination.'),
    'pc-2012-ol-q6-c': (('p-capacitor-and-capacitance',), 'r2', 'Shows opposite charges on capacitor plates.'),
    'pc-2012-ol-q6-c-2': (('p-capacitor-and-capacitance',), 'r2', 'Identifies factors determining capacitance.'),
    'pc-2012-ol-q6-c-3': (('p-capacitor-and-capacitance',), 'r2', 'Identifies an application of capacitors.'),
    'pc-2012-ol-q6-c-i': (('p-capacitor-and-capacitance',), 'r2', 'Calculates effective series capacitance.'),
    'pc-2012-ol-q6-c-ii': (('p-capacitor-and-capacitance',), 'r2', 'Calculates effective parallel capacitance.'),
    'pc-2012-ol-q6-d': (('p-radioactivity',), 'r2', 'States properties of alpha radiation.'),
    'pc-2012-ol-q6-d-2': (('p-radioactivity',), 'r2', 'Identifies beta and gamma nuclear radiation.'),
    'pc-2012-ol-q6-d-3': (('p-radioactivity',), 'r2', 'Identifies applications of nuclear radiation.'),
    'pc-2012-ol-q7-b': (('c-atomic-theory',), 'r2', "States a proton's properties."),
    'pc-2012-ol-q7-c': (('c-atomic-theory',), 'r2', 'Calculates neutron number from isotope notation.'),
    'pc-2012-ol-q7-d': (('c-atomic-theory',), 'r2', 'Identifies emission during an electronic energy transition.'),
    'pc-2012-ol-q7-e': (('c-the-elements',), 'r3', 'Allotropes are physical forms of one element.'),
    'pc-2012-ol-q7-f': (('c-chemical-equations',), 'r2', 'Calculates percentage composition from relative formula mass.'),
    'pc-2012-ol-q7-h': (('c-electrochemistry-and-the-activity-series',), 'r2', 'Describes electrolysis of acidified water.'),
    'pc-2012-ol-q7-i': (('c-chemical-equations',), 'r2', 'Completes and balances the carbonate-acid reaction.'),
    'pc-2012-ol-q7-j': (('c-acids-and-bases',), 'r2', 'Calculates the pH of nitric acid.'),
    'pc-2012-ol-q7-k': (('c-electrochemistry-and-the-activity-series',), 'r2', 'Orders metals by activity.'),
    'pc-2012-ol-q7-l': (('c-oxides',), 'r2', 'Identifies an oxide with amphoteric properties.'),
    'pc-2012-ol-q7-m': (('c-chemical-equations',), 'r2', "Converts moles into molecule count using Avogadro's constant."),
    'pc-2012-ol-q7-n': (('c-organic-chemistry',), 'r2', 'Identifies a member of the alkene homologous series.'),
    'pc-2012-ol-q7-o': (('c-organic-chemistry',), 'r2', 'Identifies benzene from its aromatic structure.'),
    'pc-2012-ol-q8-a': (('c-atomic-theory',), 'r2', 'Defines an atomic orbital.'),
    'pc-2012-ol-q8-a-2': (('c-atomic-theory',), 'r2', "Writes sodium's electron configuration."),
    'pc-2012-ol-q8-a-i': (('c-atomic-theory',), 'r2', 'Draws the shape of an s orbital.'),
    'pc-2012-ol-q8-a-ii': (('c-atomic-theory',), 'r2', 'Draws the shape of a p orbital.'),
    'pc-2012-ol-q8-c': (('c-bonding-and-molecular-theory',), 'r2', 'Identifies the greatest electronegativity in the periodic table.'),
    'pc-2012-ol-q8-c-2': (('c-bonding-and-molecular-theory',), 'r2', 'Explains why nonbonding argon lacks an electronegativity value.'),
    'pc-2012-ol-q9-b': (('c-oxidation-and-reduction',), 'r2', 'Defines oxidation and reduction by electron transfer.'),
    'pc-2012-ol-q9-b-2': (('c-chemical-equations',), 'r2', "Writes and balances magnesium's reaction with oxygen."),
    'pc-2012-ol-q9-b-3': (('c-chemical-equations',), 'r2', 'Completes the copper oxide-hydrogen reaction equation.'),
    'pc-2012-ol-q9-b-i': (('c-oxidation-and-reduction',), 'r2', 'Identifies the oxidised substance.'),
    'pc-2012-ol-q9-b-ii': (('c-oxidation-and-reduction',), 'r2', 'Identifies the reduced substance.'),
    'pc-2012-ol-q9-b-ii-2': (('c-oxidation-and-reduction',), 'r3', 'Copper oxide turns reddish brown when reduced to copper.'),
    'pc-2013-hl-q1-h': (('p-heat',), 'r2', "States Boyle's gas law."),
    'pc-2013-hl-q1-i': (('p-heat',), 'r2', 'Defines and exemplifies a thermometric property.'),
    'pc-2013-hl-q10-a': (('c-electrochemistry-and-the-activity-series',), 'r2', 'Orders metals by electrochemical reactivity.'),
    'pc-2013-hl-q10-a-2': (('c-electrochemistry-and-the-activity-series',), 'r2', 'Connects low metal reactivity with occurrence free in nature.'),
    'pc-2013-hl-q10-b-2': (('c-the-elements',), 'r2', 'Identifies transition metals.'),
    'pc-2013-hl-q10-b-3': (('c-the-elements',), 'r2', 'States characteristic properties of transition metals.'),
    'pc-2013-hl-q10-c': (('c-electrochemistry-and-the-activity-series',), 'r3', 'Protective oxide prevents further corrosion of aluminium.'),
    'pc-2013-hl-q10-c-2': (('c-electrochemistry-and-the-activity-series',), 'r2', 'Explains galvanising and sacrificial protection.'),
    'pc-2013-hl-q10-d': (('c-chemical-equations',), 'r2', 'Writes and balances the sodium-water reaction.'),
    'pc-2013-hl-q10-e': (('c-electrochemistry-and-the-activity-series',), 'r2', 'Describes observations from a zinc-copper electrochemical cell.'),
    'pc-2013-hl-q10-e-2': (('c-electrochemistry-and-the-activity-series',), 'r2', 'Explains simple-cell observations using relative metal reactivity.'),
    'pc-2013-hl-q10-f': (('c-oxidation-and-reduction',), 'r2', 'Identifies reducing agents in the displayed reactions.'),
    'pc-2013-hl-q10-f-i': (('c-oxidation-and-reduction',), 'r2', 'Defines oxidation by electron loss.'),
    'pc-2013-hl-q10-f-ii': (('c-oxidation-and-reduction',), 'r2', 'Defines reduction by electron gain.'),
    'pc-2013-hl-q12-b': (('c-electrochemistry-and-the-activity-series',), 'r2', 'Identifies the cathode in water electrolysis.'),
    'pc-2013-hl-q12-b-2': (('c-electrochemistry-and-the-activity-series',), 'r2', 'Identifies the gas produced at the cathode.'),
    'pc-2013-hl-q12-b-3': (('c-electrochemistry-and-the-activity-series',), 'r2', 'Writes the cathodic half-reaction for water electrolysis.'),
    'pc-2013-hl-q12-b-4': (('c-electrochemistry-and-the-activity-series',), 'r2', "Uses Faraday's law to calculate electrolytic gas yield."),
    'pc-2013-hl-q12-c': (('c-the-elements',), 'r3', 'The question tests aluminium’s reaction with alkali.'),
    'pc-2013-hl-q12-c-i-iii': (('c-chemical-equations',), 'r2', 'Calculates reactant moles, product mass and molecule count stoichiometrically.'),
    'pc-2013-hl-q12-d': (('c-thermochemistry',), 'r2', "States Hess's law of reaction enthalpy."),
    'pc-2013-hl-q12-d-2': (('c-thermochemistry',), 'r2', 'Calculates reaction enthalpy from heats of formation.'),
    'pc-2013-hl-q12-d-3': (('c-oxides',), 'r2', 'Compares harmful properties of gaseous oxides.'),
    'pc-2013-hl-q2-a-ii': (('p-work-energy-power',), 'r2', 'Defines potential energy.'),
    'pc-2013-hl-q2-b': (('p-work-energy-power',), 'r2', 'States conservation of energy.'),
    'pc-2013-hl-q2-c-i': (('p-work-energy-power',), 'r2', 'Identifies energy conversions during falling.'),
    'pc-2013-hl-q2-c-ii': (('p-work-energy-power',), 'r2', 'Identifies energy conversions during impact.'),
    'pc-2013-hl-q2-c-iii': (('p-work-energy-power',), 'r2', 'Identifies energy conversions during upward motion.'),
    'pc-2013-hl-q2-e-iv': (('p-acceleration',), 'r2', 'Calculates maximum height under constant gravitational acceleration.'),
    'pc-2013-hl-q3-a': (('p-reflection-and-mirrors',), 'r2', 'States the laws of reflection.'),
    'pc-2013-hl-q3-b': (('p-reflection-and-mirrors',), 'r2', 'Distinguishes real and virtual image formation.'),
    'pc-2013-hl-q3-c': (('p-reflection-and-mirrors',), 'r2', 'Constructs the ray diagram for a convex mirror.'),
    'pc-2013-hl-q3-d-i-vi': (('p-reflection-and-mirrors',), 'r2', 'Measures convex-mirror focal length using image positions and parallax.'),
    'pc-2013-hl-q3-e': (('p-reflection-and-mirrors',), 'r2', 'Compares convex and plane mirrors for driving.'),
    'pc-2013-hl-q3-f-i': (('p-reflection-and-mirrors',), 'r2', 'Calculates image distance using the mirror equation.'),
    'pc-2013-hl-q3-f-ii': (('p-reflection-and-mirrors',), 'r2', 'Calculates mirror magnification.'),
    'pc-2013-hl-q4-a': (('p-heat',), 'r2', 'States assumptions of the kinetic theory of gases.'),
    'pc-2013-hl-q4-a-2': (('p-heat',), 'r2', 'Defines an ideal gas.'),
    'pc-2013-hl-q4-a-3': (('p-heat',), 'r2', 'Compares real and ideal gas behaviour.'),
    'pc-2013-hl-q4-a-4': (('p-heat',), 'r2', 'Demonstrates Brownian motion as evidence of molecular motion.'),
    'pc-2013-hl-q4-b': (('p-heat',), 'r2', "Graphs the gas volume-temperature relationship in Charles's law."),
    'pc-2013-hl-q4-b-2': (('p-heat',), 'r2', "Relates absolute zero to Charles's gas law."),
    'pc-2013-hl-q4-c': (('p-heat',), 'r2', "Uses Charles's law to calculate gas temperature."),
    'pc-2013-hl-q4-c-2': (('p-heat',), 'r2', 'Uses the ideal gas equation to calculate gas amount.'),
    'pc-2013-hl-q4-c-3': (('p-heat',), 'r2', 'Calculates atmospheric pressure using the gas laws.'),
    'pc-2013-hl-q5-c': (('p-current-electricity',), 'r2', 'Calculates electrical current from power and voltage.'),
    'pc-2013-hl-q6-a': (('p-gravitation',), 'r3', 'Weight is the gravitational force on a mass.'),
    'pc-2013-hl-q6-a-2': (('p-gravitation',), 'r3', 'The apple’s weight depends on gravitational acceleration.'),
    'pc-2013-hl-q6-a-3': (('p-gravitation',), 'r2', 'Measures gravitational acceleration experimentally.'),
    'pc-2013-hl-q6-a-4': (('p-gravitation',), 'r2', "States Newton's universal law of gravitation."),
    'pc-2013-hl-q6-a-5': (('p-gravitation',), 'r2', 'Calculates gravitational attraction between the earth and an apple.'),
    'pc-2013-hl-q7-a': (('c-atomic-theory',), 'r2', 'Identifies metal ions from characteristic atomic emission colours.'),
    'pc-2013-hl-q7-b': (('c-atomic-theory',), 'r2', 'Defines relative atomic mass using isotopes or carbon-12.'),
    'pc-2013-hl-q7-c': (('c-atomic-theory',), 'r2', 'Interprets electron quantum numbers.'),
    'pc-2013-hl-q7-d': (('c-atomic-theory',), 'r2', 'Explains periodic ionisation-energy and atomic-radius trends.'),
    'pc-2013-hl-q7-e': (('c-bonding-and-molecular-theory',), 'r2', 'Explains electrical conduction using metallic bonding.'),
    'pc-2013-hl-q7-f': (('c-bonding-and-molecular-theory',), 'r2', 'Identifies molecular dipole moments from bonding and shape.'),
    'pc-2013-hl-q7-g': (('c-chemical-equations',), 'r2', 'Calculates percentage composition from relative formula mass.'),
    'pc-2013-hl-q7-h': (('c-bonding-and-molecular-theory',), 'r2', 'Defines valency in terms of bonding capacity.'),
    'pc-2013-hl-q7-i-i': (('c-acids-and-bases',), 'r2', 'Identifies a conjugate acid by adding a proton.'),
    'pc-2013-hl-q7-i-ii': (('c-acids-and-bases',), 'r2', 'Identifies a conjugate base by removing a proton.'),
    'pc-2013-hl-q7-j': (('c-oxides',), 'r2', 'Identifies basic and amphoteric oxides.'),
    'pc-2013-hl-q7-k': (('c-thermochemistry',), 'r2', 'Defines the molar heat of solution.'),
    'pc-2013-hl-q7-l': (('c-organic-chemistry',), 'r2', 'Connects cooling water correctly to a distillation condenser.'),
    'pc-2013-hl-q7-m': (('c-organic-chemistry',), 'r2', 'Defines an organic functional group.'),
    'pc-2013-hl-q7-n': (('c-organic-chemistry',), 'r2', 'Explains photochemical initiation of methane chlorination.'),
    'pc-2013-hl-q7-o': (('c-organic-chemistry',), 'r2', 'Draws the molecular structure of an ester.'),
    'pc-2013-hl-q8-a': (('c-bonding-and-molecular-theory',), 'r2', 'Shows electron transfer forming an ionic compound.'),
    'pc-2013-hl-q8-a-2': (('c-bonding-and-molecular-theory',), 'r2', "Describes sodium chloride's ionic lattice."),
    'pc-2013-hl-q8-b': (('c-bonding-and-molecular-theory',), 'r2', 'Uses electronegativity difference to classify a bond.'),
    'pc-2013-hl-q8-b-2': (('c-bonding-and-molecular-theory',), 'r2', 'Uses electron-pair repulsion to predict molecular shape.'),
    'pc-2013-hl-q8-b-3': (('c-bonding-and-molecular-theory',), 'r2', 'States the bond angle of water.'),
    'pc-2013-hl-q8-b-4': (('c-bonding-and-molecular-theory',), 'r2', 'Identifies intermolecular bonding in ice.'),
    'pc-2013-hl-q8-b-5': (('c-bonding-and-molecular-theory',), 'r2', 'Explains hydrogen bonding between water molecules.'),
    'pc-2013-hl-q8-c-i': (('c-bonding-and-molecular-theory',), 'r2', 'Explains ionic crystal solubility in polar water.'),
    'pc-2013-hl-q8-c-ii': (('c-bonding-and-molecular-theory',), 'r3', 'Mobile ions explain conductivity of dissolved salt.'),
    'pc-2013-hl-q8-d': (('c-bonding-and-molecular-theory',), 'r2', "Classifies diamond's covalent crystal structure."),
    'pc-2013-hl-q8-d-2': (('c-bonding-and-molecular-theory',), 'r2', "Identifies particles occupying diamond's lattice points."),
    'pc-2013-hl-q8-d-3': (('c-bonding-and-molecular-theory',), 'r2', "Relates diamond's hardness to its covalent network."),
    'pc-2013-ol-q1-a': (('p-speed-displacement-velocity',), 'r2', 'Calculates distance from constant speed and time.'),
    'pc-2013-ol-q1-b': (('p-force-mass-momentum',), 'r2', "Calculates force using Newton's second law."),
    'pc-2013-ol-q1-c': (('p-gravitation',), 'r2', 'Identifies the universal gravitational constant.'),
    'pc-2013-ol-q1-d': (('p-heat',), 'r2', "States Boyle's gas pressure-volume law."),
    'pc-2013-ol-q1-e': (('p-refraction-and-lenses',), 'r2', 'Draws refraction through a converging lens.'),
    'pc-2013-ol-q1-f': (('p-light-waves-and-particles',), 'r2', 'Identifies dispersion into component colours.'),
    'pc-2013-ol-q1-g': (('p-light-waves-and-particles',), 'r2', 'Identifies the photoelectric effect.'),
    'pc-2013-ol-q1-h': (('p-capacitor-and-capacitance',), 'r2', 'Identifies how to increase capacitance.'),
    'pc-2013-ol-q1-i': (('p-current-electricity',), 'r3', 'Current in a coil produces magnetism.'),
    'pc-2013-ol-q1-j': (('p-current-electricity',), 'r2', 'Calculates current from electrical power and voltage.'),
    'pc-2013-ol-q1-k': (('p-current-electricity',), 'r2', 'Calculates electrical energy use in kilowatt-hours.'),
    'pc-2013-ol-q1-l': (('p-current-electricity',), 'r3', 'A current in a magnetic field experiences force.'),
    'pc-2013-ol-q1-m': (('p-capacitor-and-capacitance',), 'r2', 'Adds parallel capacitances.'),
    'pc-2013-ol-q1-n': (('p-radioactivity',), 'r2', 'Identifies shielding for nuclear radiation.'),
    'pc-2013-ol-q1-o': (('p-radioactivity',), 'r2', 'Describes nuclei combining in nuclear fusion.'),
    'pc-2013-ol-q11-c': (('c-thermochemistry',), 'r2', 'Defines the heat of combustion.'),
    'pc-2013-ol-q11-c-2': (('c-thermochemistry',), 'r2', 'Calculates heat release from molar combustion enthalpy.'),
    'pc-2013-ol-q11-d': (('c-oxides',), 'r2', 'Describes a chemical test for carbon dioxide.'),
    'pc-2013-ol-q12-a': (('c-organic-chemistry',), 'r2', "Describes ethanol's physical appearance."),
    'pc-2013-ol-q12-a-2': (('c-the-elements',), 'r2', "Describes sodium's physical appearance."),
    'pc-2013-ol-q12-a-i': (('c-chemical-equations',), 'r2', 'Converts ethanol mass into moles.'),
    'pc-2013-ol-q12-a-ii': (('c-chemical-equations',), 'r2', 'Calculates sodium mass using reaction stoichiometry.'),
    'pc-2013-ol-q12-a-iii': (('c-chemical-equations',), 'r2', "Calculates hydrogen yield from the reaction's mole ratio."),
    'pc-2013-ol-q12-b': (('c-atomic-theory',), 'r2', 'Completes properties of the three subatomic particles.'),
    'pc-2013-ol-q12-b-2': (('c-atomic-theory',), 'r2', 'Counts protons and neutrons from atomic and mass numbers.'),
    'pc-2013-ol-q12-b-3': (('c-atomic-theory',), 'r2', "Writes fluorine's electron configuration."),
    'pc-2013-ol-q12-c': (('c-electrochemistry-and-the-activity-series',), 'r2', 'Defines the electrochemical series.'),
    'pc-2013-ol-q12-c-2': (('c-electrochemistry-and-the-activity-series',), 'r2', 'Compares metal reactivities with water.'),
    'pc-2013-ol-q12-c-3': (('c-electrochemistry-and-the-activity-series',), 'r2', 'Identifies a metal below copper in the activity series.'),
    'pc-2013-ol-q2-a-2': (('p-acceleration',), 'r2', 'Defines acceleration.'),
    'pc-2013-ol-q2-a-i': (('p-acceleration',), 'r2', 'Calculates acceleration from velocity change and time.'),
    'pc-2013-ol-q2-a-iii': (('p-acceleration',), 'r2', 'Calculates travel time under constant acceleration.'),
    'pc-2013-ol-q2-b-4': (('p-force-mass-momentum',), 'r2', 'Shows the forces balancing on a stationary person.'),
    'pc-2013-ol-q2-b-i': (('p-gravitation',), 'r3', 'Calculate gravitational force from the student’s mass.'),
    'pc-2013-ol-q6-b': (('p-heat',), 'r2', 'States assumptions of the kinetic theory of gases.'),
    'pc-2013-ol-q6-b-2': (('p-heat',), 'r2', 'Describes experimental demonstration of Brownian motion.'),
    'pc-2013-ol-q6-b-3': (('p-heat',), 'r2', 'Interprets Brownian motion as evidence for molecular motion.'),
    'pc-2013-ol-q6-c': (('p-light-waves-and-particles',), 'r2', 'Defines wavelength in a light-wave experiment.'),
    'pc-2013-ol-q6-c-2': (('p-light-waves-and-particles',), 'r2', 'Identifies a monochromatic light source.'),
    'pc-2013-ol-q6-c-3': (('p-light-waves-and-particles',), 'r2', 'Identifies measurements for determining wavelength by interference.'),
    'pc-2013-ol-q6-c-4': (('p-light-waves-and-particles',), 'r2', 'Shows wave superposition producing interference.'),
    'pc-2013-ol-q6-d': (('p-radioactivity',), 'r2', 'Defines radioactivity and half-life.'),
    'pc-2013-ol-q6-d-2': (('p-radioactivity',), 'r2', 'States a property of alpha radiation.'),
    'pc-2013-ol-q6-d-3': (('p-radioactivity',), 'r2', 'Calculates the fraction remaining after two half-lives.'),
    'pc-2013-ol-q6-d-4': (('p-radioactivity',), 'r2', 'States precautions for handling radioactive sources.'),
    'pc-2013-ol-q7-a': (('c-atomic-theory',), 'r2', 'States the maximum electron occupancy of an orbital.'),
    'pc-2013-ol-q7-b': (('c-atomic-theory',), 'r2', 'Defines isotopes through proton and neutron numbers.'),
    'pc-2013-ol-q7-c': (('c-bonding-and-molecular-theory',), 'r2', "Compares elements' electronegativities."),
    'pc-2013-ol-q7-d': (('c-electrochemistry-and-the-activity-series',), 'r2', 'Identifies a low-reactivity metal occurring free in nature.'),
    'pc-2013-ol-q7-e': (('c-bonding-and-molecular-theory',), 'r2', 'Identifies a molecule with a dipole moment.'),
    'pc-2013-ol-q7-f': (('c-chemical-equations',), 'r2', "Converts elemental mass into atoms using Avogadro's constant."),
    'pc-2013-ol-q7-g': (('c-chemical-equations',), 'r2', 'Calculates percentage composition from relative formula mass.'),
    'pc-2013-ol-q7-i': (('c-acids-and-bases',), 'r2', 'Calculates the pH of hydrochloric acid.'),
    'pc-2013-ol-q7-j': (('c-thermochemistry',), 'r2', 'Defines an endothermic reaction.'),
    'pc-2013-ol-q7-k': (('c-thermochemistry',), 'r2', "States Hess's law."),
    'pc-2013-ol-q7-l': (('c-chemical-equations',), 'r2', 'Completes and balances the magnesium carbonate-acid reaction.'),
    'pc-2013-ol-q7-n': (('c-organic-chemistry',), 'r2', 'Identifies uses of ethanoic acid.'),
    'pc-2013-ol-q7-o': (('c-organic-chemistry',), 'r2', "States benzene's molecular formula."),
    'pc-2013-ol-q8-a': (('c-atomic-theory',), 'r2', 'Shows electron shells in a chlorine atom.'),
    'pc-2013-ol-q8-a-3': (('c-bonding-and-molecular-theory',), 'r2', 'Shows electron sharing in a chlorine molecule.'),
    'pc-2013-ol-q8-a-4': (('c-bonding-and-molecular-theory',), 'r2', 'States the shape of a diatomic molecule.'),
    'pc-2013-ol-q8-a-5': (('c-bonding-and-molecular-theory',), 'r2', "Relates chlorine's gaseous state to weak intermolecular forces."),
    'pc-2013-ol-q8-b': (('c-bonding-and-molecular-theory',), 'r3', 'Electron transfer forms ions.'),
    'pc-2013-ol-q8-b-2': (('c-bonding-and-molecular-theory',), 'r3', 'Identify the cation in an ionic crystal.'),
    'pc-2013-ol-q8-b-3': (('c-atomic-theory',), 'r3', 'Occupied electron shells explain the difference in ionic radii.'),
    'pc-2013-ol-q8-b-4': (('c-bonding-and-molecular-theory',), 'r2', 'Identifies ionic bonding in sodium chloride.'),
    'pc-2013-ol-q8-b-5': (('c-bonding-and-molecular-theory',), 'r2', 'States characteristic properties of ionic substances.'),
    'pc-2013-ol-q9-a': (('c-oxidation-and-reduction',), 'r2', 'Defines oxidation and reduction by electron transfer.'),
    'pc-2013-ol-q9-a-2': (('c-electrochemistry-and-the-activity-series',), 'r2', 'Selects suitable electrodes for water electrolysis.'),
    'pc-2013-ol-q9-a-3': (('c-electrochemistry-and-the-activity-series',), 'r2', 'Identifies products of water electrolysis.'),
    'pc-2013-ol-q9-a-4': (('c-the-elements',), 'r3', 'Gas tests distinguish elemental hydrogen from oxygen.'),
}


def write_filing():
    """scripts/atlas-model/filings/physics-and-chemistry.json from the shipped deck: headings for each own ask.

    The heading list is the Topic Atlas's own 28 exam-topic headings for this subject (data/examTopics/
    physics-and-chemistry.json, "P | Heat", "C | Acids and Bases"...), the list the Atlas already shows
    (PLAN section 5, M2: the Atlas's exam-topic headings where they exist). Each card's syllabus topic is
    carried to a heading by the subject's own crosswalk (physics-and-chemistry-local-crosswalk.json):
      x  - the topic belongs to one heading;
      xa - to several, narrowed to one by the headings the Atlas lists for the card's printed question;
      r1 - a topic no heading's crosswalk names (sound, the Doppler effect, circular motion, simple harmonic
           motion, the electron, particle physics): the heading in GAP, which the Atlas question lists.
    """
    base = os.path.join(ROOT, 'data', 'examTopics')
    taxonomy = json.load(open(os.path.join(base, f'{SUBJECT}.json'), encoding='utf-8'))
    cw = json.load(open(os.path.join(base, f'{SUBJECT}-local-crosswalk.json'), encoding='utf-8'))
    topics = [t['id'] for t in taxonomy['levels']['common']['topics']]
    label = {t['id']: t['label'] for t in taxonomy['levels']['common']['topics']}
    holds = {}
    for heading, nodes in cw['curriculumCrosswalk'].items():
        for n in nodes:
            holds.setdefault(n, []).append(heading)
    listed = {}
    for m in cw['localQuestionMappings']:
        if m['lang'] == 'ev':
            listed[(m['year'], m['level'], m['n'])] = set(m['topicIds'])
    H = 'physics-and-chemistry-common-'
    gap = {'4': H + 'p-light-waves-and-particles', '3-2': H + 'p-light-waves-and-particles',
           '0-11': H + 'p-force-mass-momentum', '0-12': H + 'p-force-mass-momentum',
           '7-0': H + 'p-light-waves-and-particles', '7-9': H + 'p-radioactivity'}
    cards = json.load(open(AUTHORED, encoding='utf-8'))
    shipped = set()
    for level in ('higher', 'ordinary'):
        deck = os.path.join(ROOT, 'components', 'MarkBank', 'cards', SUBJECT, f'{level}.ts')
        if os.path.exists(deck):
            shipped |= set(re.findall(r'\bid: "(pc-[^"]+)"', open(deck, encoding='utf-8').read()))
    settled = FILING_SETTLED
    card_ids = {c['id'] for c in cards}
    for cid, (headings, how, reason) in settled.items():
        if cid not in card_ids or cid not in shipped:
            raise ValueError(f'Independent filing has no shipped card: {cid}')
        if (how not in ('r2', 'r3') or not 1 <= len(headings) <= 2
                or len(set(headings)) != len(headings)
                or any(H + heading not in topics for heading in headings)
                or not isinstance(reason, str) or not 1 <= len(reason.split()) <= 12):
            raise ValueError(f'Invalid independent filing: {cid}')
    asks = {}
    for c in sorted((c for c in cards if c['id'] in shipped), key=lambda c: c['id']):
        node = c['topicId']
        if c['id'] in settled:
            headings, how, _reason = settled[c['id']]
            asks[c['id']] = [[H + heading for heading in headings], how]
            continue
        if c['id'] in FILING_READ:
            asks[c['id']] = [[H + FILING_READ[c['id']][0]], 'r1']
            continue
        q = re.match(r'^\d{4} (?:HL|OL) Q(\d+)', c['questionRef']).group(1)
        atlas = listed.get((c['year'], c['level'], q), set())
        cands = holds.get(node, [])
        if len(cands) == 1:
            asks[c['id']] = [cands, 'x']
            continue
        if not cands:
            key = node[len(SUBJECT) + 1:]
            cands = [gap.get(key) or gap.get(key.split('-')[0])]
            asks[c['id']] = [cands, 'xa' if cands[0] in atlas else 'r1']
            continue
        # Several headings hold the topic: the ask's own words choose among them, the Atlas listing breaking ties.
        text = ' '.join([c['questionText']] * 3 + [c.get('stem', '')] + [
            r.get('verbatim', '') for r in c['rows']])
        def score(h):
            v = HEADING_VOCAB.get(h[len(H):])
            return (len(re.findall(v, text, re.I)) if v else 0, h in atlas)
        pick = max(cands, key=score)
        asks[c['id']] = [[pick], 'xa' if pick in atlas else 'r1']
    filing = {'v': 1, 'subject': SUBJECT,
              'headingSource': 'Topic Atlas exam-topic headings (the 28 the Atlas lists for this subject)',
              'groups': [{'id': f'{SUBJECT}-physics', 'level': 'common', 'label': 'Section I: Physics',
                          'topics': [t for t in topics if label[t].startswith('P |')]},
                         {'id': f'{SUBJECT}-chemistry', 'level': 'common', 'label': 'Section II: Chemistry',
                          'topics': [t for t in topics if label[t].startswith('C |')]}],
              'asks': asks}
    path = os.path.join(ROOT, 'scripts', 'atlas-model', 'filings', f'{SUBJECT}.json')
    with open(path, 'w', encoding='utf-8') as fh:
        json.dump(filing, fh, ensure_ascii=False, separators=(',', ':'))
        fh.write('\n')
    return path

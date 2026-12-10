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


def ledger_rows(u, spec):
    """Rows for a unit from its ledger entry (see the module docstring)."""
    rows = []
    for item in spec['rows']:
        kind = item[0]
        opts = item[-1] if isinstance(item[-1], dict) else {}
        if kind in ('pt', 'crit'):
            sel, marks = item[1], item[2]
            if isinstance(sel, (list, tuple)):
                text = ' '.join(_line(u, x) for x in sel)
            else:
                text = _line(u, sel)
            r = {'kind': 'point' if kind == 'pt' else 'criterion', 'text': _piece(text, opts), 'marks': marks}
            if 'route' in opts:
                r['route'] = opts['route']
            if 'note' in opts:
                r['notes'] = [opts['note'] if not isinstance(opts['note'], int) else
                              [a for a in u.answers if a.note][opts['note']].text]
            rows.append(r)
        elif kind == 'any':
            sels, claim, steps = item[1], item[2], item[3]
            lines = [' '.join(_line(u, y) for y in x) if isinstance(x, (list, tuple)) else _line(u, x) for x in sels]
            if opts.get('sep'):
                opt_list = []
                for t in lines:
                    opt_list += [o.strip(' /') for o in re.split(r'\s*' + re.escape(opts['sep']) + r'\s*', PCC.strip_any(t))
                                 if o.strip(' /')]
            else:
                opt_list = PCC.options_of(lines)
            r = {'kind': 'anyN', 'options': opt_list, 'claim': claim, 'steps': steps, 'lines': lines}
            if 'route' in opts:
                r['route'] = opts['route']
            rows.append(r)
        elif kind == 'rp':
            # The answer printed INSIDE the scheme's reprint (a completed equation set over the paper's own).
            r = {'kind': 'point', 'text': _piece(u.reprint[item[1]][1], opts), 'marks': item[2]}
            if 'note' in opts:
                r['notes'] = [opts['note']]
            rows.append(r)
        elif kind == 'rpwords':
            # Words the scheme fills into its reprint of a "copy and complete" statement: a menu, the
            # first correct word earning STEPS[0] (named as (reprint line, word number from 1)).
            words = []
            for li, wi in item[1]:
                w = u.reprint[li][1].split()[wi - 1].strip('“”".,;:')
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
    return rows


# Ledger keys a jointly priced letter keeps its one card with (any other key on the letter or a part settles the
# parts one by one): 'words' sets a part's words on the joint card, or on the letter all of them (see _words).
JOINT_KEYS = {'drop', 'topic', 'note', 'picture', 'words'}


class Sitting:
    def __init__(self, year, level, deferred=False):
        self.year, self.level, self.deferred = year, level, deferred
        self.mod = ledger_for(year, level, deferred)
        self.ledger = getattr(self.mod, 'LEDGER', {}) if self.mod else {}
        # GLYPHS (optional): {font: {glyph id: character}} for glyphs the scheme's subset font maps wrong, each looked
        # at on the page (2017 Higher's CambriaMath gives "Kr" and "Rb" as "KK" and "RR": {1870: '𝑟', 1854: '𝑏'}).
        self.draft = _Draft(year, level, deferred, ledger=self.ledger, glyphs=getattr(self.mod, 'GLYPHS', None))
        d = self.draft
        for parent, j in list(d.joint.items()):
            labels = [x.label for x in d.units if x.key in j['units'] or x.key == parent]
            if any(l in self.ledger and set(self.ledger[l]) - JOINT_KEYS for l in labels):
                del d.joint[parent]
                for k in [k for k, v in d.in_joint.items() if v == parent] + j['units']:
                    d.in_joint.pop(k, None)
                    if not any(x.key == k and x.label in self.ledger for x in d.units):
                        d.problems[k] = 'a jointly priced part: its ledger must settle every part'
        for u in d.units:
            if u.label in self.ledger and not (u.key in d.joint and not set(self.ledger[u.label]) - JOINT_KEYS):
                spec = self.ledger[u.label]
                d.problems.pop(u.key, None)
                if spec.get('skip'):
                    # Not an ask: a fragment of a reprint or figure the reader filed as an answer line.
                    d.rows.pop(u.key, None)
                    d.in_joint[u.key] = None
                    continue
                if 'rows' in spec:
                    d.rows[u.key] = ledger_rows(u, spec)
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
            if (q, a, None) in leaf3 and u.key in d.rows:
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
            if u.key in d.in_joint and d.in_joint[u.key] != u.key:
                # (A letter whose own lines share the cell with its parts is in its own joint, and is its card:
                # "Define (i) an acid, (ii) a base." priced by one closing line, 2023 HL Q7(a).)
                continue
            if rows is None:
                if u.key in d.joint:
                    rows = []
                elif any(not a.note for a in u.answers):
                    self.problems.append(f'{u.label}: answer lines but no rows')
                    continue
                else:
                    continue
            spec = self.ledger.get(u.label, {})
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
            if u.reprint and not ask:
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
            if not ask and not d.joint.get(u.key):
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
            if joint:
                # The parts one cell priced: each asked in its own printed words, under its marker.
                asks = []
                for k in joint['units']:
                    words = lifted.get(k)
                    part = self.ledger.get(by_key[k].label, {}) if k in by_key else {}
                    if part.get('words') and k != u.key:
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
                    if spec.get('words'):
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
            card = {
                'id': cid, 'subjectId': SUBJECT, 'topicId': topic, 'conceptId': cid[len('pc-'):],
                'section': 'I' if q <= 6 else 'II',
                'questionRef': PCC.ref_of(self.year, self.level, u.key, self.deferred),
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
            # An older part printing several subtotals: a card per subtotal where the scheme agrees (_split).
            pieces = self._split(u, rows, card, stems) if not joint and not spec else None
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

    def _split(self, u, rows, card, stems):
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
        if len(subs) < 2:
            return None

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
        if groups[-1] or len(groups) - 1 != len(subs):
            return refuse(f'tariffs {" + ".join(u.tariffs)} against the paper\'s subtotals '
                          f'{" + ".join(map(str, subs))}')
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
        if found != [(g[-1], s) for g, s in zip(groups, subs)]:
            return refuse(f'the paper prints {" + ".join(f"({s}) after ask {k + 1}" for k, s in found)}; the '
                          f'tariffs group the asks {" + ".join(str([k + 1 for k in g]) for g in groups)}')
        # The part's opening statements, before its first ask: every group's stem.
        sentences = re.compile(r'(?<=[.?!])\s+(?=[A-Z‘“"])')
        sents = sentences.split(hits[0][0])
        n = 0
        while n < len(sents) - 1 and not sents[n].endswith('?') and not ASKS.match(sents[n]):
            n += 1
        lead = ' '.join(sents[:n])
        asks = [' '.join([' '.join(sents[n:])] * (g[0] == 0) + [hits[k][0] for k in g if k]) for g in groups]
        # The ref names each group by its first words as printed: its first sentence, eight words at most.
        words = [re.sub(r'[\s,.;:?]+$', '', ' '.join(sentences.split(x)[0].split()[:8])) for x in asks]
        if len(set(words)) != len(words):
            return refuse('two groups open with the same words')
        stem = ' '.join(stems + ([lead] if lead else []))
        q, a = u.key[:2]
        pieces = []
        for j, g in enumerate(groups):
            card_rows, total = self._rows(u, [r for k in g for r in per[k]])
            if card_rows is None or total != subs[j]:
                return refuse(f'group {j + 1} pays {total} against ({subs[j]})')
            cid = card['id'] + (f'-{j + 1}' if j else '')
            c = {}
            for key, v in card.items():
                if key == 'questionText' and stem:
                    c['stem'] = stem
                if key not in ('stem', 'sourceMaterial', '_ctx'):
                    c[key] = v
            c.update({'id': cid, 'conceptId': cid[len('pc-'):], 'questionRef': f'{card["questionRef"]} — {words[j]}',
                      'questionText': asks[j], 'totalMarks': total, 'rows': card_rows})
            if 'sourceMaterial' in card:
                # A later group may need the part's figure without naming it ("When the switch was then moved to
                # position C ...", 2013 Higher Q6(c)): each card keeps the part's page, and its own.
                pages = sorted(set(card['sourceMaterial']['pages']) | {P.page_of(hits[k][2]) for k in g})
                c['sourceMaterial'] = {**card['sourceMaterial'], 'pages': pages}
            c['_ctx'] = (q, a, asks[j], stem, ' '.join(x.get('verbatim', '') for x in card_rows), False)
            pieces.append(c)
        self.split[leaf] = subs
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
        doc[f['page'] - 1].get_pixmap(dpi=144, clip=fitz.Rect(*f['rect'])).save(out)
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
                if len(opts) < r['claim']:
                    self.problems.append(f'{u.label}: menu with {len(opts)} options for {r["claim"]} marks')
                    return None, 0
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
                if not text:
                    self.problems.append(f'{u.label}: an empty row')
                    return None, 0
                row = {'id': f'r{i}', 'kind': r['kind'], 'verbatim': text, 'marks': r['marks']}
                worth = r['marks']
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
            if r.get('route'):
                row['route'] = r['route']
                routes[r['route']] = routes.get(r['route'], 0) + worth
            else:
                total += worth
            out.append(row)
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
            m = re.match(r'^\d{4} (?:HL|OL) Q(\d+)((?:\([^)]+\))*)', c['questionRef'])
            toks = re.findall(r'\(([^)]+)\)', m.group(2))
            keys.add((int(m.group(1)),) + tuple(toks))
        missing = []
        for leaf in leaves:
            q, letter, roman = leaf[-3], leaf[-2], leaf[-1]
            want = tuple(x for x in (letter, roman) if x)
            if not any(k[0] == q and (k[1:1 + len(want)] == want or want[:len(k) - 1] == k[1:]) for k in keys):
                missing.append('Q' + str(q) + ''.join(f'({x})' for x in want))
        # Printed letter totals: "(27)" at the end of a letter's last part.
        totals = {}
        for leaf in leaves:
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
        PCC.PS.append_md(s.draft.scheme, s.md_extra)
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


def write_filing():
    """scripts/atlas-model/filings/physics-and-chemistry.json from the shipped deck: one heading per ask.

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
    asks = {}
    for c in sorted((c for c in cards if c['id'] in shipped), key=lambda c: c['id']):
        node = c['topicId']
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

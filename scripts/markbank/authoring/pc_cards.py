#!/usr/bin/env python3
"""Physics and Chemistry (LC023): one sitting's Mark Bank cards, drafted from the scheme and the paper.

    python3 scripts/markbank/authoring/pc_cards.py 2026 hl            # report
    python3 scripts/markbank/authoring/pc_cards.py 2026 hl --units    # every unit as read

The scheme (pc_scheme) says what each printed address asks and what it pays;
the paper (pc_paper) supplies the ask's own words. A unit's answer lines become
the card's rows by the scheme's own mark cells, read in the ways the SEC prints
them (measured on the 2024-2026 and 2010-2023 schemes):

  * a cell prices the run of answer lines above it, back to the previous cell:
    "[4+2]" under two lines pays them 4 and 2 in order; "[6]" under one line
    pays it 6; "[2]" beside each of three lines pays each 2;
  * a run may cross sibling addresses: "Cu₂O" under (i) and "Fe₂O₃ [4+2]"
    under (ii) pay (i) 4 and (ii) 2;
  * "[any 2] [4+2]" (or "[any 2 correct]" in the line) makes the run a menu:
    any two of the lines, the first 4 and the second 2 (group.perOptionSteps);
  * the older era prices each line at its end ("…3"), and closes a list of
    accepted answers with "first correct …4, second correct …2" (a menu again).

Anything else is not guessed: the unit is reported with its reason, and the
sitting's ledger (pc_<year>_<level>.py) says what the scheme means there, in
the scheme's own words. A card is never written for a unit the reader cannot
price (never guess a tariff).
"""
import argparse
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import pc_scheme as PS  # noqa: E402
import pc_paper as PP  # noqa: E402

LEVEL_WORD = {'hl': 'higher', 'ol': 'ordinary'}
LEVEL_TOKEN = {'hl': 'HL', 'ol': 'OL'}
WORDS = {'one': 1, 'two': 2, 'three': 3, 'four': 4, 'five': 5, 'six': 6}
ANY_INLINE = re.compile(r'\[\s*any\s+(\d|one|two|three|four|five|six)(?:\s+correct)?\s*\]', re.I)


def addends(cell):
    """[4, 2] for "[4+2]"; [3, 3, 3] for "[3 × 3]"; [2, 2, 2] for "[2×2 + 2]"; None if unreadable."""
    m = re.search(r'[\[(]\s*(\d{1,2}(?:\s*[+×x]\s*\d{1,2})*)\s*[\])]\s*$', cell.strip())
    if not m:
        m = re.fullmatch(r'\s*' + PS.DOTS + r'\s*\(?\s*(\d{1,2})\s*\)?\s*', cell)
        if not m:
            # The older era's "…2×6": two items at 6.
            m = re.fullmatch(r'\s*' + PS.DOTS + r'\s*(\d{1,2})\s*[×x]\s*(\d{1,2})\s*', cell)
            return [int(m.group(2))] * int(m.group(1)) if m else None
        return [int(m.group(1))] if m else None
    out = []
    for term in re.split(r'\s*\+\s*', m.group(1)):
        mm = re.fullmatch(r'(\d{1,2})(?:\s*[×x]\s*(\d{1,2}))?', term.strip())
        if not mm:
            return None
        if mm.group(2):
            # "3 × 3" is three items at 3; "2×2" two at 2.
            out += [int(mm.group(2))] * int(mm.group(1))
        else:
            out.append(int(mm.group(1)))
    return out


def tariff_total(tariffs):
    """The marks era A tariffs print, added over the unit's asks: "2×3" 6, "4, 2" 6, "6 or 2×3" 6 (each side
    of "or" must agree). None when there are none, or one cannot be read or its sides disagree."""
    if not tariffs:
        return None
    total = 0
    for t in tariffs:
        sides = set()
        for side in re.split(r'\s+or\s+', t.strip()):
            side = side.strip().rstrip(',')        # "4×3, or 2×6" (pc_scheme.TARIFF_A)
            s = 0
            for term in re.split(r'\s*,\s*', side):
                m = re.fullmatch(r'(\d{1,2})(?:\s*[×x]\s*(\d{1,2}))?', term.strip())
                if not m:
                    return None
                s += int(m.group(1)) * (int(m.group(2)) if m.group(2) else 1)
            sides.add(s)
        if len(sides) != 1:
            return None
        total += sides.pop()
    return total


def rows_total(rows):
    """What drafted rows pay: every row off a route, plus ONE route (None when the routes pay differently)."""
    common, routes = 0, {}
    for r in rows:
        w = sum(r['steps']) if r['kind'] == 'anyN' else (r.get('marks') or 0)
        if r.get('route'):
            routes[r['route']] = routes.get(r['route'], 0) + w
        else:
            common += w
    if routes and len(set(routes.values())) > 1:
        return None
    return common + (next(iter(routes.values())) if routes else 0)


def menu_of(cell, texts):
    """N when the cell or a line says "any N" (a menu), else None."""
    for t in [cell or ''] + list(texts):
        m = re.search(r'\bany\s+(\d|one|two|three|four|five|six)\b', t, re.I)
        if m:
            v = m.group(1).lower()
            return int(v) if v.isdigit() else WORDS[v]
    return None


def strip_any(text):
    return ANY_INLINE.sub('', text).strip()


def _without(items, drop):
    """items with one of each of drop taken out, in order (a part's own tariffs, its further asks' taken away)."""
    out, drop = list(items), list(drop)
    for d in drop:
        if d in out:
            out.remove(d)
    return out


def card_id(year, level, key, deferred=False):
    q, a, r, s = key
    parts = [f'q{q}'] + [x for x in (a, r, s) if x]
    return f'pc-{year}-{level}{"-deferred" if deferred else ""}-' + '-'.join(parts)


def ref_of(year, level, key, deferred=False):
    q, a, r, s = key
    return f'{year} {LEVEL_TOKEN[level]} Q{q}' + ''.join(f'({x})' for x in (a, r, s) if x) + \
        (' — Deferred sitting' if deferred else '')


# The words an ask is made with, anywhere in a lead-in: "Calculate", "When 15 moles ... react ..., calculate".
ASK_WORD = re.compile(r'\b(?:account|arrange|balance|calculate|classify|compare|complete|construct|convert|copy|'
                      r'deduce|define|describe|determine|distinguish|draw|estimate|explain|express|find|give|how|'
                      r'identify|indicate|justify|label|list|mark|match|name|outline|plot|predict|read|show|sketch|'
                      r'state|suggest|use|using|what|when|where|which|who|why|write)\b', re.I)
ANYCELL_ONLY = re.compile(r'[\[(]\s*any\s+(?:\d|one|two|three|four|five|six)(?:\s+correct)?\s*[\])]', re.I)
NUMBER_WORD = re.compile(r'\b(two|three|four|five|six)\b', re.I)
RUBRIC = re.compile(r'^(?:Answer|Any)\b', re.I)


def options_of(lines):
    """A menu's options, cut at the scheme's own separators ("//" between items;
    a single line of "/" items when no "//" is printed)."""
    opts = []
    for t in lines:
        t = strip_any(t)
        parts = [o.strip(' /') for o in re.split(r'\s*//\s*', t)]
        opts += [o for o in parts if o]
    return opts


class Draft:
    """One sitting: units read, rows priced where the cells say how, refusals named."""

    def __init__(self, year, level, deferred=False, ledger=None, glyphs=None, letters=None):
        self.year, self.level, self.deferred = year, level, deferred
        self.ledger = ledger or {}
        self.scheme = PS.Scheme(year, level, deferred, glyphs=glyphs, letters=letters)
        self.paper = PP.Paper(year, level, deferred)
        self.units = self.scheme.units
        self.rows = {}        # unit key -> [row dict]
        self.problems = {}    # unit key -> reason
        self.lead = {}        # unit key -> [lead-in text carried from the unit before]
        self.lead_more = {}   # unit key -> [lead-in printed above an EARLIER part of its letter that heads it too]
        self.joint = {}       # letter key -> one card for parts one cell prices together
        self.in_joint = {}    # unit key -> its joint letter key
        if self.scheme.era == 'B':
            self._answers_in_reprint_type()
        self._carry_leadins()
        if year not in PP.LIVE_YEARS:
            self._spread_leadins()
        if self.scheme.era == 'A':
            self._mark_routes()
        self.derived = []     # [(new row, the row it was cut from)] (_route_markers)
        self._price()
        if self.scheme.era == 'A':
            self._route_markers()
            self._criteria()
            self._check_tariffs()
            self._check_further()
            self._check_debris()
            again = [u for u in self.units if u.repeated]
            if again:
                self._refuse(again, 'its roman is printed twice under this letter (a second run of romans): the '
                                    'two asks were read as one')
                for parent, j in list(self.joint.items()):
                    if any(k in {u.key for u in again} for k in j['units']):
                        del self.joint[parent]
                        for k in j['units']:
                            self.in_joint.pop(k, None)
        # A jointly priced letter whose marker opens straight into its first
        # roman ("(a) (i) What is meant by ...") has no unit of its own.
        keys = [u.key for u in self.units]
        for parent, j in self.joint.items():
            if parent not in keys:
                at = keys.index(j['units'][0])
                self.units.insert(at, PS.Unit(parent))
                keys.insert(at, parent)

    # ------------------------------------------------------------- lead-ins --
    def _carry_leadins(self):
        """A line in the reprint's type printed after a unit's answers is the
        NEXT part's lead-in ("The Moon is Earth's only natural satellite." before
        (iii)) when the paper prints it; otherwise it is an answer after all."""
        for n, u in enumerate(self.units):
            tail = []
            while u.answers and u.answers[-1].reprint_like:
                tail.insert(0, u.answers.pop())
            if not tail:
                for a in u.answers:
                    a.reprint_like = False
                continue
            text = ' '.join(a.text for a in tail)
            hit = self.paper.lift(text) if len(PP.tokens(text)) >= 4 else None
            nxt = self.units[n + 1] if n + 1 < len(self.units) else None
            if not hit and self.scheme.era == 'A' and nxt is not None and nxt.key[:2] == u.key[:2] \
                    and re.fullmatch(r'[A-Z][a-z]+:?', text) and ASK_WORD.fullmatch(text.rstrip(':')) \
                    and re.match(r'^[a-z]', self.question_words(nxt)):
                # (S7) A lone ask word the scheme sets on a line of its own after a part's answers ("Calculate" under
                # (i)'s "series …6", then "(ii) the effective resistance of this combination of resistors", 2023
                # Ordinary p13; "State" over "(v) the shape of,", 2023 Higher p33) is too short to find alone, and read
                # as an answer line it ran into the next part's cell (a false joint card). It is the next part's
                # lead-in where the paper prints it with that part's words.
                hit = self.paper.lift(text + ' ' + self.question_words(nxt))
            if hit and hit[1] >= 0.85 and n + 1 < len(self.units):
                self.lead.setdefault(self.units[n + 1].key, []).extend(a.text for a in tail)
            else:
                for a in tail:
                    a.reprint_like = False
                u.answers += tail
            for a in u.answers:
                a.reprint_like = False

    def _spread_leadins(self):
        """A lead-in printed once above several parts heads each of them, not only the first (_carry_leadins): its
        statements ("Figure 4 shows how an architect incorporated an access ramp ...", above 2023 HL Q2(a)(v)) are
        given for every later roman of its letter, and an unfinished ask it ends on ("Calculate", "When 15 moles of
        methane react completely according to the equation above, calculate", 2023 OL Q5(b), Q11(b)) for the run of
        romans after it that complete it, their words opening in lower case. Each is lifted from the paper where it
        is printed (pc_all), ahead of the part's own lead-in. (Not for the live 2025 and 2026 sittings, LIVE_YEARS.)"""
        sentences = re.compile(r'(?<=[.?!:])\s+')
        for n, u in enumerate(self.units):
            lead = self.lead.get(u.key)
            if not lead or u.key[2] is None or u.key[3] is not None:
                continue
            text = ' '.join(lead).strip()
            sents = sentences.split(text)
            # (Unfinished only where it asks: a table's or an equation's lines after "The following data were
            # collected:" are statements, 2024 OL Q5(a).)
            unfinished = not re.search(r'[.?!:]$', sents[-1].strip()) and bool(ASK_WORD.search(sents[-1])) \
                and not re.search(r'[→⇌=]', sents[-1])
            context = ' '.join(sents[:-1] if unfinished else sents).strip()
            run = unfinished
            for v in self.units[n + 1:]:
                if v.key[:2] != u.key[:2]:
                    break
                if v.key[2] is None or v.key[3] is not None:
                    continue
                # (A part with a lead-in of its own ends the run: "Find" above (i) and (ii), then "Describe" above
                # (iii) and (iv), 2021 HL Q6(b).)
                run = run and v.key not in self.lead and re.match(r'^[a-z]', self.question_words(v).strip()) is not None
                words = text if run else context
                if words:
                    self.lead_more.setdefault(v.key, []).append((u.key, words))

    def _answers_in_reprint_type(self):
        """Era B: an answer set in the reprint's regular type reads as a further line of the question ("State one
        characteristic of metallic bonding." over "delocalized electrons / malleability / ductility / lustre,/high
        thermal conductivity ..etc..", 2024 Ordinary Q7(e); "State two properties of this type of bonding." over
        "low melting point/ low boiling point / ...", Q8(b)(ii)). The paper prints no such line: a unit's last
        reprint lines that the paper does not hold, under a reprint it does, are its first answer lines. A unit
        whose ledger reads an answer inside the reprint ('rp', 2026 Higher Q12(b)(i) "13kg = 13000g [2]") keeps
        the reprint as the ledger names it."""
        for u in self.units:
            spec = self.ledger.get(u.label, {})
            if len(u.reprint) < 2 or any(r[0] in ('rp', 'rpwords') for r in spec.get('rows', [])):
                continue
            full = self.paper.lift(self.question_words(u))
            if full and full[1] >= 0.85:
                continue
            for k in range(1, len(u.reprint)):
                hit = self.paper.lift(' '.join(t for _, t in u.reprint[:-k]))
                if not hit or hit[1] < 0.85:
                    continue
                tail = u.reprint[-k:]
                if all(not h or h[1] < 0.5 for h in (self.paper.lift(t) for _, t in tail)):
                    u.answers[:0] = [PS.Answer(t, None, p) for p, t in tail]
                    del u.reprint[-k:]
                break

    def question_words(self, u):
        return ' '.join(t for _, t in u.reprint)

    def _mark_routes(self):
        """Era A: an "or or" line ("or" at the left margin and again at the right, 2023 Higher p7) or a lone
        "or" (2016 Higher p11) between two complete answers to one ask makes each side a ROUTE: a student
        takes one and is paid for that side only ("2×3 or 6" beside the reprint). Each side's rows carry
        its letter (A, B, C ...); pc_all checks every route pays the same. Only one run of routes per unit
        is read: where a further ask of the same part (pc_scheme) follows, or a second run opens, the "or"
        lines are left as answers and the unit is refused as before."""
        sep = re.compile(r'(?:or\s*)+', re.I)
        for u in self.units:
            ors = [i for i, a in enumerate(u.answers) if not a.note and not a.cell and sep.fullmatch(a.text.strip())]
            if not ors:
                continue
            lo, hi = 0, len(u.answers)
            for i, a in enumerate(u.answers):
                if a.brk:
                    if i < ors[0]:
                        lo = i + 1
                    elif i > ors[-1]:
                        hi = i + 1
                        break
            if any(a.brk for a in u.answers[ors[0]:ors[-1]]):
                continue
            k = 0
            for i in range(lo, hi):
                a = u.answers[i]
                if i in ors:
                    k += 1
                    a.or_sep = True
                else:
                    a.route = 'ABCDEFGH'[k]

    # -------------------------------------------------------------- pricing --
    def _price(self):
        pending = []          # [(unit, Answer)] since the last cell
        parent = None
        for u in self.units:
            par = u.key[:2]
            if par != parent and pending:
                self._resolve(pending, None)
                pending = []
            parent = par
            if u.table:
                # (A table's cells are no run of lines: priced nowhere, and never into the next part's cell.)
                self._resolve(pending, None)
                pending = []
                self._refuse([u], 'the scheme answers in a drawn table, its cells read as lines: settle it in the '
                                  'ledger (\'ask\' with a \'solution\' crop of the table)')
                continue
            # (E13, older era outside 2023) Unpriced lines after a unit's last closing, nothing priced after them in the
            # unit, are the scheme's remark on its marking, never answers: "Take order of question if candidate does
            # not indicate which properties are associated with which type of mirror" under "first line correct …5,
            # second line correct …1" (2019 Ordinary p10, Q3). Read as lines, they ran into (i)'s cell.
            last = max((i for i, a in enumerate(u.answers) if a.cell or a.ordered), default=None)
            remark = set(range(last + 1, len(u.answers))) if self.scheme.era == 'A' and self.year <= 2022 \
                and last is not None and (u.answers[last].ordered or re.match(r'^\s*(?:first|1st)\b.*\bcorrect',
                                                                             u.answers[last].text, re.I)) \
                and all(not a.note and a.text for a in u.answers[last + 1:]) \
                and not any(f[1] is not None and f[1] > last for f in u.further) else set()
            # (F8 ... but lines after a further ask printed after the closing answer that ask: "State (i) one physical
            # property of CO₂," then "dense, colourless, ... etc  any one" after (b)'s "first correct…9, second
            # correct…3", 2017 Ordinary Q12(b) p28.)
            for i, a in enumerate(u.answers):
                if i in remark:
                    a.note = True
                if getattr(a, 'or_sep', False):
                    # Between two routes (_mark_routes): nothing priced runs across it.
                    self._resolve(pending, None)
                    pending = []
                    continue
                if a.note:
                    target = pending[-1][1] if pending else None
                    if target is not None:
                        target.__dict__.setdefault('notes', []).append(a.text)
                    elif self.rows.get(u.key):
                        self.rows[u.key][-1].setdefault('notes', [])
                        self.rows[u.key][-1]['notes'] = (self.rows[u.key][-1]['notes'] or []) + [a.text]
                    else:
                        u.__dict__.setdefault('notes', []).append(a.text)
                    if a.cell:
                        self._resolve(pending, a.cell)
                        pending = []
                    continue
                if self.scheme.era == 'A' and not a.cell and re.fullmatch(r'(?:and\s+)*and', a.text.strip(), re.I):
                    # (S15) "and and" between two answers both required (the two laws of reflection, 2023 Ordinary
                    # p9), as "or or" stands between routes: a joining line, never an answer of its own.
                    continue
                if a.ordered:
                    self._resolve(pending, None, ordered=a.ordered, closing=a.text)
                    pending = []
                    continue
                cell = a.cell
                if cell and ANYCELL_ONLY.fullmatch(cell.strip()):
                    # "[any two]" alone prices nothing: it makes this unit's lines a menu.
                    a.text = (a.text + ' ' + cell.strip()).strip()
                    cell = None
                if a.text:
                    pending.append((u, a))
                if cell:
                    self._resolve(pending, cell)
                    pending = []
        if pending:
            self._resolve(pending, None)

    def _slots(self, u, lines):
        """(slots, is_menu): how many marks of a cell this unit's lines take."""
        k = menu_of(None, lines)
        if k:
            return k, True
        if len(lines) == 1 and len(options_of(lines)) >= 2:
            m = NUMBER_WORD.search(self.question_words(u))
            if m:
                return WORDS[m.group(1).lower()], True
        return len(lines), False

    def _assign(self, u, lines, take, is_menu, notes=None, cut=False):
        if is_menu:
            row = {'kind': 'anyN', 'options': options_of(lines), 'claim': len(take), 'steps': take, 'lines': lines}
            if (cut or len(row['options']) < len(take)) and '//' not in ' '.join(lines):
                # A menu printed as ONE run of items cut by "/" or "," with no "//" ("image is behind the mirror
                # /virtual /erect /magnified any 3[6 + 2 + 1]", 2024 Higher p9; "coil of wire, metal (iron core),
                # source of EMF any 2[4 + 2]", 2024 Ordinary): the items are the options, as the scheme cuts them.
                # A line opening in lower case under one that does not end on "/" goes on in it ("... / straight
                # line" over "motion / collisions occur ...", 2024 Ordinary Q1(f)).
                runs = []
                for t in lines:
                    if runs and re.match(r'^[a-z(]', t.strip()) and not runs[-1].rstrip().endswith('/'):
                        runs[-1] += ' ' + t.strip()
                    else:
                        runs.append(t.strip())
                for sep in (r'\s*/\s*', r',\s+'):
                    items = [re.sub(r'\s*\.{0,2}\s*\betc\b\.*$', '', o.strip(' /,')).strip(' /,')
                             for t in runs for o in re.split(sep, strip_any(t))]
                    items = [o for o in items if o]
                    if len(items) >= max(len(take), 2 if cut else 1):
                        row['options'] = items
                        break
            if len(row['options']) < len(take):
                return False
            self.rows[u.key] = self.rows.get(u.key, []) + [row]
            return True
        self.rows[u.key] = self.rows.get(u.key, []) + [
            {'kind': 'point', 'text': strip_any(t), 'marks': m, 'notes': nt} for t, m, nt in
            zip(lines, take, notes or [None] * len(lines))]
        return True

    def _resolve(self, pending, cell, ordered=None, closing=None):
        """Price the pending lines by `cell` (or the ordered closing), then put each new row on the route
        its lines were printed under (era A, _mark_routes)."""
        if not pending:
            return
        before = {u.key: len(self.rows.get(u.key, [])) for u, _ in pending}
        route = {}
        for u, a in pending:
            route.setdefault(u.key, getattr(a, 'route', None))
        self._resolve_lines(pending, cell, ordered, closing)
        for k, n in before.items():
            if route.get(k) and k in self.rows:
                for row in self.rows[k][n:]:
                    row['route'] = route[k]

    def _resolve_lines(self, pending, cell, ordered=None, closing=None):
        if not pending:
            return
        units = []
        for u, _ in pending:
            if u not in units:
                units.append(u)
        texts = [a.text for _, a in pending]
        if ordered:
            # Era A: a list of accepted answers closed by "first correct …4, second correct …2".
            if len(units) > 1 and len({u.key[:2] for u in units}) == 1 and closing:
                # The list answers several parts of one letter ("Define (i) an acid, (ii) a base." over
                # "proton donor" / "proton acceptor", "first correct …6, second …3", 2023 Higher p35): the
                # parts are one card at their letter, scored on the closing line's total (never divided).
                return self._joint(units, pending, closing, sum(ordered))
            if len(units) != 1:
                return self._refuse(units, f'ordered list across {len(units)} addresses')
            # A list of accepted answers wrapped across lines ("large number of particles ..., in constant" /
            # "motion, in rapid motion, ...", 2013 Ordinary p12): a line running to the right margin whose next
            # line opens in lower case goes on in that line; each other line is an item of its own.
            merged = []
            for i, (_, a) in enumerate(pending):
                prev = pending[i - 1][1] if i else None
                # (... and a line that stops on a word no item ends on, "(homologous series) is a group of organic
                # compounds with" over "same chemical properties or same functional group / ...", 2011 Higher p25.)
                unfinished = merged and '//' not in merged[-1] and re.search(
                    r'\b(?:with|of|to|and|or|the|a|an|in|for|by|from|that|than|as)$', merged[-1].strip())
                if merged and prev.bbox and prev.page == a.page and (prev.bbox[2] >= 0.8 * self.scheme.width
                                                                     or unfinished) \
                        and re.match(r'^[a-z(]', a.text):
                    merged[-1] += ' ' + a.text
                else:
                    merged.append(a.text)
            texts = merged
            if len(options_of(texts)) < len(ordered):
                # A single line of accepted answers cut at its own separators: "/" where no "//" is printed,
                # else "," ("same size as object, same distance behind mirror ..., laterally inverted",
                # "first correct…5 second correct…1", 2010 Higher p4).
                for sep in (r'\s+/\s+', r',\s+'):
                    cut = [o.strip(' /,') for t in texts for o in re.split(sep, strip_any(t))]
                    cut = [o for o in cut if o and not re.fullmatch(r'etc\.?', o)]
                    if len(cut) >= len(ordered):
                        texts = [' // '.join(cut)]
                        break
            alts = [t for t in texts if t.rstrip().endswith('//')]
            rest = texts[len(alts):]
            # (Working, each an equation: a list of accepted answers set one per line with "//" between them is a
            # menu, "sensitive / ... //", "small heat capacity //" ... "robust, etc", 2021 Higher Q1(h).)
            if len(alts) >= 2 and texts[:len(alts)] == alts and rest and len(rest) + 1 == len(ordered) \
                    and not any(t.rstrip().endswith('//') for t in rest) and all(re.search(r'[=→]', t) for t in alts):
                # Methods printed as alternatives, each line closed by "//", over the answer they all reach, priced by
                # one closing: "s = ut + ½at² / ... //", "s = ½(u + v) t / ... //", "v² = u² + 2as / ... //" over
                # "(⇒ s =) 24 m", "first correct …6, second …3" (2023 Ordinary p7, Q2(b)(ii)). A student takes ONE
                # method: each is a route, a menu of that method and the answer at the closing's steps (as one
                # menu, two methods could be claimed together).
                before = len(self.rows.get(units[0].key, []))
                for n, t in enumerate(alts):
                    if not self._assign(units[0], [t.rstrip().rstrip('/').rstrip()] + rest, ordered, True):
                        self.rows[units[0].key] = self.rows.get(units[0].key, [])[:before]
                        return self._refuse(units, f'ordered list with fewer options than its {len(ordered)} steps')
                    self.rows[units[0].key][-1]['route'] = 'ABCDEFGHI'[n]
                return
            if not self._assign(units[0], texts, ordered, True):
                return self._refuse(units, f'ordered list with fewer options than its {len(ordered)} steps')
            return
        if cell is None:
            return self._refuse(units, 'answer lines with no mark cell after them')
        adds = addends(cell)
        if adds is None:
            return self._refuse(units, f'unreadable cell {cell!r}')
        if any(t.strip().upper() == 'OR' for t in texts):
            return self._refuse(units, 'alternative answers printed either side of OR')
        n_any = menu_of(cell, [])
        if n_any:
            # A closing in words ("Any one method [6]", "etc any one use[6]": pc_scheme's GLUED_MENU and ANY_LINE)
            # over a list of "/" alternatives with no "//": any one of the items, as the scheme cuts them.
            cut = n_any == 1 and not cell.strip().startswith(('[', '(')) and '//' not in ' '.join(texts)
            if len(units) == 1 and n_any == len(adds) and self._assign(units[0], texts, adds, True, cut=cut):
                return
            return self._refuse(units, f'menu "any {n_any}" against {cell!r} over {len(texts)} lines')
        per = []
        for u in units:
            lines = [a.text for uu, a in pending if uu is u]
            notes = [a.__dict__.get('notes') for uu, a in pending if uu is u]
            k, is_menu = self._slots(u, lines)
            per.append([u, lines, k, is_menu, notes])
        if sum(p[2] for p in per) != len(adds):
            # A wrapped line: a line opening lower case under one that does not
            # end an item ("…greater than that of the individual" / "waves").
            for p in per:
                while not p[3] and sum(q[2] for q in per) > len(adds) and len(p[1]) > 1:
                    joins = [i for i in range(1, len(p[1])) if re.match(r'^[a-z(]', p[1][i])
                             and not re.search(r'(?:/|//|;)\s*$', p[1][i - 1]) and '/' not in p[1][i]]
                    if not joins:
                        break
                    i = joins[-1]
                    p[1][i - 1:i + 1] = [p[1][i - 1] + ' ' + p[1][i]]
                    p[4][i - 1:i + 1] = [(p[4][i - 1] or []) + (p[4][i] or []) or None]
                    p[2] = len(p[1])
        if len(per) == 1 and len(per[0][1]) == 1 and not per[0][3] and len(adds) > 1:
            halves = [h.strip() for h in re.split(r'\s*//\s*', per[0][1][0]) if h.strip()]
            if len(halves) == len(adds):
                per[0][1] = halves
                per[0][4] = [None] * len(halves)
                per[0][2] = len(halves)
        if sum(p[2] for p in per) == len(adds):
            i = 0
            for u, lines, k, is_menu, notes in per:
                take = adds[i:i + k]
                i += k
                if not self._assign(u, lines, take, is_menu, notes):
                    return self._refuse(units, f'menu with fewer options than marks in {u.label}')
            return
        if len(adds) == 1 and len(units) == 1:
            u = units[0]
            self.rows[u.key] = self.rows.get(u.key, []) + [
                {'kind': 'point', 'text': ' '.join(texts), 'marks': adds[0], 'lines': texts, 'joined': len(texts) > 1}]
            return
        if len(units) == 1 and len(texts) == 1 and len(adds) > 1 and '//' not in texts[0]:
            # One line of "/" alternatives against a cell of several addends, where the ask names how many ("State
            # two properties of this type of bonding." over "low melting point/ low boiling point / low solubility
            # (in water)..etc", "[4+2]", 2024 Ordinary Q8(b)(ii)): a menu of the items, as the scheme cuts them.
            m = NUMBER_WORD.search(self.question_words(units[0]))
            if m and WORDS[m.group(1).lower()] == len(adds) and self._assign(units[0], texts, adds, True):
                return
        if len(units) > 1 and len({u.key[:2] for u in units}) == 1:
            # ONE cell priced several parts and its marks cannot be laid on their
            # lines one to one: the parts are one card at their letter, scored on
            # the cell's total with the scheme's lines shown unpriced (CARD-STANDARD
            # tariff clarification, 20 Nov 2026: never divide a total the SEC did not).
            return self._joint(units, pending, cell, sum(adds))
        return self._refuse(units, f'{len(texts)} lines against {cell!r}')

    def _joint(self, units, pending, cell, total):
        """One card at the letter for parts one cell (or one closing line) prices together."""
        parent = units[0].key[:2] + (None, None)
        jrows = []
        last = None
        for u, a in pending:
            t = strip_any(a.text)
            prev = jrows[-1] if jrows else None
            # (... and, outside the live sittings, a line opening in lower case under one that ran to the right
            # margin, "/" or not: "... (images are) same size as" over "object / image distances from mirror equal,
            # etc.", 2023 OL Q3(b)(iv).)
            margin = self.year not in PP.LIVE_YEARS and last is not None and last.bbox and a.bbox \
                and last.page == a.page and last.bbox[2] >= 0.8 * self.scheme.width
            # (... never across a further ask's start, nor after a line closed by "etc", outside 2023: "ultraviolet" (ii)'s
            # answer, then "infrared: using a (sensitive) thermometer, ..., etc" and "ultraviolet: by fluorescence, ..."
            # the detection's, 2018 Ordinary Q6(c), scheme p13.)
            after_brk = self.year <= 2022 and last is not None and (last.brk or re.search(r'\betc\.?$', prev['text'] if prev else ''))
            # (F3, 2010-2017) ... nor under a short line: the line above stopped well short of the margin, so this one
            # is a new answer, an alternative the scheme sets on a line of its own with no "/" ("negative charges or
            # electrons released from metal (causing less divergence ...)" under "... negatively" / "charged)", 2016
            # Ordinary Q6(d)(vi), scheme p17).
            short = self.year <= 2017 and last is not None and last.bbox and a.bbox and last.page == a.page \
                and last.bbox[2] < 0.6 * self.scheme.width
            if prev and prev['unit'] == u.key and re.match(r'^[a-z(]', t) and not after_brk and not short and \
                    not re.search(r'(?:/|//|;)\s*$', prev['text']) and ('/' not in t or margin):
                prev['text'] += ' ' + t        # a wrapped line
                last = a
                continue
            last = a
            jrows.append({'kind': 'point', 'text': t, 'marks': None, 'unit': u.key,
                          'notes': a.__dict__.get('notes')})
        if self.year <= 2017:
            # (F12) A joint row ending on the scheme's separator, "height / volume / length //" over "(ii) pressure"
            # (2016 Higher Q1(h)): the separator is dropped, the words kept as printed (as Sitting._rows does).
            for r in jrows:
                r['text'] = re.sub(r'\s*/{1,2}\s*$', '', r['text']) or r['text']
        here = [k for k in self.joint if k[:2] == parent[:2]]
        if here and self.scheme.era == 'A' and self.year <= 2022 and self.year not in PP.LIVE_YEARS \
                and not {u.key for u in units} & {k for h in here for k in self.joint[h]['units']} \
                and all(k[2] in PS.ROMANS and k[3] is None
                        for k in [k for h in here for k in self.joint[h]['units']] + [u.key for u in units]):
            # (E14, older era outside 2023) A second closing pricing other romans of the same letter is a joint of its
            # own: 2022 Ordinary Q12(a) prices (i)-(ii) "first correct…9, second correct...3, third correct …3" and
            # (iii)-(v) "first correct …9, second correct…6, third correct…3", the paper printing "(15)" between them.
            # One card for both straddled the paper's mark. Each joint is filed at its first roman, naming its span
            # ("(i)–(ii)", "(iii)–(v)", D7).
            if parent in self.joint:
                old = self.joint.pop(parent)
                self.joint[old['units'][0]] = dict(old, span=old['units'][-1][2])
                for k in old['units']:
                    self.in_joint[k] = old['units'][0]
            first = units[0].key
            self.joint[first] = {'units': [u.key for u in units], 'cell': cell, 'total': total, 'rows': jrows,
                                 'span': units[-1].key[2]}
            for u in units:
                self.rows.pop(u.key, None)
                self.problems.pop(u.key, None)
                self.in_joint[u.key] = first
            return
        if parent in self.joint:
            # A second cell pricing several parts of the same letter: one card for the letter still.
            j = self.joint[parent]
            j['units'] += [u.key for u in units if u.key not in j['units']]
            j['cell'] += ' and ' + cell
            j['total'] += total
            j['rows'] += jrows
        else:
            self.joint[parent] = {'units': [u.key for u in units], 'cell': cell, 'total': total, 'rows': jrows}
        for u in units:
            self.rows.pop(u.key, None)
            self.problems.pop(u.key, None)
            self.in_joint[u.key] = parent

    MARKED = re.compile(r'^([¹²³⁴⁵⁶⁷⁸⁹])\s*(\S.*)$')

    def _route_markers(self):
        """Era A: the older schemes print a definition's accepted wordings side by side, half by half, each wording
        marked with a raised number: "¹when no external force acts ..., (total) momentum before (a collision) equals
        // ²... (total) momentum remains or is // ³... m₁u₁ + m₂u₂ =  …3" over "¹momentum after // ²constant //
        ³m₁v₁ + m₂v₂ or (m₁ + m₂)v  …3" (2023 Higher p5, Q1(c)). The number pairs the halves: each is a ROUTE, its
        halves paid as the cells print them (3 + 3 for every route), and a student takes one. A wording whose number
        no other half carries ("³colourless or decolourises" under "¹red ... to // ²pink or purple to", Q11(a)(iv))
        ends every route and stays a row of its own. Only where every route has a piece in every marked half (and
        nothing else is printed in those halves) are the rows cut; anything else is left as drafted."""
        def pieces(r):
            if r['kind'] != 'point' or not r.get('text'):
                return None
            parts = [x.strip() for x in re.split(r'\s*//\s*', r['text']) if x.strip()]
            got = [self.MARKED.match(x) for x in parts]
            return [(m.group(1), m.group(2).strip()) for m in got] if all(got) else None
        for u in self.units:
            rows = self.rows.get(u.key)
            if not rows:
                continue
            i, out, changed = 0, [], False
            while i < len(rows):
                if pieces(rows[i]) is None or len(pieces(rows[i])) < 2:
                    out.append(rows[i])
                    i += 1
                    continue
                j = i
                while j < len(rows) and pieces(rows[j]) is not None and rows[j].get('route') == rows[i].get('route'):
                    j += 1
                group = rows[i:j]
                cut = [dict(pieces(r)) for r in group]
                if any(len(c) != len(pieces(r)) for c, r in zip(cut, group)):
                    out += group
                    i = j
                    continue
                routes = sorted({k for c in cut if len(c) >= 2 for k in c}, key=lambda k: int(PP.fold(k)))
                main = [n for n, c in enumerate(cut) if set(c) == set(routes)]
                common = [n for n, c in enumerate(cut) if len(c) == 1 and not set(c) & set(routes)]
                if len(main) < 2 or len(main) + len(common) != len(group):
                    out += group
                    i = j
                    continue
                base = group[0].get('route') or ''
                for k in routes:
                    for n in main:
                        # (Named by the printed number: A, B, C ...; inside an "or or" route A, A1, A2 ...)
                        new = {**group[n], 'text': cut[n][k],
                               'route': f'{base}{PP.fold(k)}' if base else 'ABCDEFGHI'[int(PP.fold(k)) - 1]}
                        out.append(new)
                        self.derived.append((new, group[n]))
                for n in common:
                    new = {**group[n], 'text': next(iter(cut[n].values()))}
                    new.pop('route', None) if not base else None
                    out.append(new)
                    self.derived.append((new, group[n]))
                changed = True
                i = j
            if changed:
                self.rows[u.key] = out

    # (... "reactants and products correct" whole; "iron balanced" over "carbon and oxygen balanced", 2012 Higher p18.)
    CRITERION = (r'(?:formulae correct|correct formulae|formulae of (?:reactants and )?products|correct products|'
                 r'correct reactants(?: and products)?|'
                 r'(?:reactants and )?products correct|one correct product|balancing|'
                 r'(?:[a-z]{3,}(?: and [a-z]{3,})? )?(?:correctly )?balanced)')

    def _criteria(self):
        """Era A: an equation's marks are given for what it gets right, printed after it: "H₂O₂ → H₂O + ½O₂ or 2H₂O₂ →
        2H₂O + O₂ formulae correct …3" over "balanced …3" (2023 Ordinary p25, Q12(a)(ii)). The words after the equation
        are the criterion, not the answer: the row is the equation, a note names the criterion, and a line that is a
        criterion alone ("balanced") is a criterion row (S15). Rows are changed in place."""
        crit = re.compile(rf'^{self.CRITERION}$', re.I)
        tail = re.compile(rf'^(.*[→⇌=].*?)\s+({self.CRITERION})$', re.I)
        for u in self.units:
            for r in self.rows.get(u.key, []):
                if r['kind'] != 'point' or not r.get('text'):
                    continue
                if crit.match(r['text'].strip()):
                    r['kind'] = 'criterion'
                    continue
                m = tail.match(r['text'].strip())
                if m:
                    r['text'] = m.group(1).strip()
                    r['notes'] = (r.get('notes') or []) + [f'The scheme gives these marks for "{m.group(2)}".']

    def _check_debris(self):
        """Era A: a row that opens on lone raised or lowered characters is the stray pieces of a formula the text
        layer could not set on one line ("₂ ₂ mv₂ mv₂" over "1/2 ⁼ mgh", 2013 Higher Q2(e)(iv); "₋ ₋ I ₋ ₋", 2015
        Higher Q10(e)), never an answer: the part is refused for its ledger rather than carded with it."""
        debris = re.compile(r'^\s*[₀-₉⁰-⁹¹²³⁺⁻₊₋ₓ]+(?:\s|$)')
        # (... and a joint card's rows that are a drawn structure's letters, "H", "H H", "C C" (2011 Higher Q11(c),
        # the structures of methane and ethene): three or more rows of capitals alone.)
        letters = re.compile(r'^(?:[A-Z][a-z]?\s+)*[A-Z][a-z]?$')
        # (... and a row holding a mark closing the reader could not read, its dot leader before the price: "first 3
        # correct... 3×8, second three correct 3×1" over the matching table's answers (2014 Ordinary Q6(b), p13): read
        # since D6 as words priced by the next line's cell, it made a 6-mark card of a 33-mark part.)
        closing = re.compile(r'\bcorrect\b\s*' + PS.DOTS + r'\s*\d', re.I)
        for u in self.units:
            for r in self.rows.get(u.key, []):
                texts = r['options'] if r['kind'] == 'anyN' else [r.get('text', '')]
                if any(debris.match(t) for t in texts):
                    self._refuse([u], f'a row is the stray pieces of a formula ("{texts[0][:30]}")')
                    break
                if any(closing.search(t) for t in texts):
                    self._refuse([u], f'a row holds a mark closing the reader cannot read ("{texts[0][:40]}")')
                    break
        for parent, j in list(self.joint.items()):
            if any(debris.match(r['text']) for r in j['rows']) \
                    or sum(1 for r in j['rows'] if letters.match(r['text'].strip())) >= 3:
                del self.joint[parent]
                for k in j['units']:
                    self.in_joint.pop(k, None)
                self._refuse([u for u in self.units if u.key in j['units']],
                             'a row is the stray pieces of a formula')

    def _check_further(self):
        """Era A: a further ask the scheme prints after a part's answers (pc_scheme) belongs to that part only
        where the PAPER prints it before the part's mark total. Where a total stands between them ("(iii) the
        electrical energy used by this circuit in 30 seconds. (21)", then "The phone's battery can be recharged
        ... Explain the operation of a transformer. (15)", 2010 Higher paper p4), the ask opens a new group the
        paper gives no address, and the unit is refused for its ledger rather than carded with it. Only a
        ROMAN's further asks are checked: a letter of these papers prints several asks each with its own total
        ("(a) ... Give an example of a thermometric property. (6) What are the two reference temperatures ...?
        (12)", 2010 Higher p4), all of them the letter's."""
        total = re.compile(r'\(\s*\d{1,3}\s*\)\s*$')
        for u in self.units:
            if not u.further or u.key in self.problems or u.key[2] is None:
                continue
            own = ' '.join(t for _, t in u.reprint[:u.further[0][0]])
            hit = self.paper.lift(own) if len(PP.tokens(own)) >= 2 else None
            if not hit or hit[1] < 0.85:
                continue
            for start, _, _ in u.further:
                nxt = [t for _, t in u.reprint[start:]]
                more = self.paper.lift(' '.join(nxt[:2]), after=hit[3]) if nxt else None
                if not more or more[1] < 0.85 or more[2] <= hit[3]:
                    continue
                segs = range(self.paper.owner[hit[3]], self.paper.owner[more[2]] + 1)
                printed = [self.paper.segs[i].text for i in segs if total.search(self.paper.segs[i].text)]
                q, a, r, _ = u.key
                if printed and self.scheme.era == 'A' and self.year <= 2022 and a is not None \
                        and not any(v.key[:2] == (q, a) and v.key[2] in PS.ROMANS and v.key[3] is None
                                    and PS.ROMANS.index(v.key[2]) > PS.ROMANS.index(r) for v in self.units) \
                        and self.scheme._census_holds((q, a, r), ' '.join(nxt)):
                    # (E12, older era outside 2023) ... except after the letter's LAST roman, where the paper's census
                    # files the asks printed after its total in that roman's own words: "Copy, complete and balance
                    # the following equation: HCl + Mg → ..." after "(ii) 2KI + Cl₂ → 2KCl + I₂ (18)" (2019 Ordinary
                    # Q9(b), paper p8). An unnumbered ask after the last roman is carded with it (ruling of 10 Dec).
                    continue
                if printed:
                    self._refuse([u], f'a further ask printed after this part\'s total '
                                      f'{total.search(printed[0]).group(0).strip()} in the paper has no address')
                    break

    def _check_tariffs(self):
        """Era A prints each ask's tariff beside its reprint ("2×3", "4, 2", "2×3 or 6"): a unit's drafted rows
        must pay exactly that (routes counted once, a menu at the sum of its steps), and a joint card the
        sum of its parts' tariffs. Any other total means the lines were read wrong; the unit is refused for
        its ledger rather than carded."""
        for i, u in enumerate(self.units):
            tariffs = ([u.lead_tariff] if u.lead_tariff else []) + u.tariffs
            if u.key in self.in_joint and u.further and u.tariffs and self.year not in PP.LIVE_YEARS:
                # (A part one closing prices with its sibling, its own further ask priced apart: "(ii) a beta-particle?
                # 6, 3" in the joint, then "How can a stream of moving alpha-particles be deflected?  6" (2021 Ordinary
                # p16). Its own rows are the further asks' with tariffs of their own.)
                tariffs = [f[2] for f in u.further if f[2]]
            want = tariff_total(tariffs)
            if want is None or u.key not in self.rows:
                continue
            got = rows_total(self.rows[u.key])
            if got == want:
                continue
            # One tariff may price this part with the romans after it that print none of their own ("Identify
            # (i) the conjugate acid,  2×3" over "(ii) the conjugate base", 2023 Higher p21; "State whether a
            # change occurs in  3×3" over (iv), (v), (vi), p13): their rows are added in until the sum is met.
            total = got
            for v in self.units[i + 1:]:
                if total is None or total >= want or v.key[:2] != u.key[:2] or v.key[2] is None \
                        or v.tariffs or v.lead_tariff or v.key not in self.rows:
                    break
                more = rows_total(self.rows[v.key])
                total = None if more is None else total + more
            if total != want:
                self._refuse([u], f'rows pay {got if got is not None else "unequal routes"} against the printed '
                                  f'tariff {" + ".join(tariffs)}')
        by_key = {u.key: u for u in self.units}
        for parent, j in list(self.joint.items()):
            parts = [by_key[k] for k in j['units'] if k in by_key]
            # (A part's further asks priced apart, their rows its own, are not the joint's: their tariffs are left out.
            # Never the joint's own letter's: 2019 Higher Q6(d)'s stray nuclide line ran into (i)'s first cell.)
            own = {p.key: (_without(p.tariffs, [f[2] for f in p.further if f[2]])
                           if p.further and p.key != parent and self.rows.get(p.key) and self.year not in
                           PP.LIVE_YEARS else p.tariffs) for p in parts}
            want = tariff_total([t for p in parts for t in own[p.key]]) if all(own[p.key] for p in parts) else None
            if want is not None and want != j['total']:
                del self.joint[parent]
                for p in parts:
                    self.in_joint.pop(p.key, None)
                self._refuse(parts, f'one cell pays {j["total"]} for parts whose printed tariffs total {want}')

    def _refuse(self, units, why):
        for u in units:
            self.problems[u.key] = why
            self.rows.pop(u.key, None)

    def report(self, units=False):
        n_ok = n_bad = 0
        for u in self.units:
            if u.key in self.problems:
                n_bad += 1
                print(f'  REFUSED {u.label:14} {self.problems[u.key]}')
                if units:
                    for a in u.answers:
                        print(f'        | {a.text[:90]} || {a.cell or ""}')
            elif u.key in self.rows:
                n_ok += 1
                if units:
                    print(f'  ok      {u.label:14} ' + '; '.join(
                        f"{r.get('text', '/'.join(r.get('options', [])))[:40]}={r.get('marks', r.get('steps'))}"
                        for r in self.rows[u.key]))
            elif u.answers or u.tariff:
                n_bad += 1
                print(f'  NOROWS  {u.label:14} tariff={u.tariff} answers={len(u.answers)}')
        print(f'{self.year} {self.level}: {n_ok} priced, {n_bad} refused, era {self.scheme.era}')


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('year', type=int)
    ap.add_argument('level')
    ap.add_argument('--deferred', action='store_true')
    ap.add_argument('--units', action='store_true')
    args = ap.parse_args()
    Draft(args.year, args.level, args.deferred).report(args.units)


if __name__ == '__main__':
    main()

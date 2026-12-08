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
        m = re.fullmatch(r'\s*(?:…|\.{2,4})\s*\(?\s*(\d{1,2})\s*\)?\s*', cell)
        if not m:
            # The older era's "…2×6": two items at 6.
            m = re.fullmatch(r'\s*(?:…|\.{2,4})\s*(\d{1,2})\s*[×x]\s*(\d{1,2})\s*', cell)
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


def card_id(year, level, key, deferred=False):
    q, a, r, s = key
    parts = [f'q{q}'] + [x for x in (a, r, s) if x]
    return f'pc-{year}-{level}{"-deferred" if deferred else ""}-' + '-'.join(parts)


def ref_of(year, level, key, deferred=False):
    q, a, r, s = key
    return f'{year} {LEVEL_TOKEN[level]} Q{q}' + ''.join(f'({x})' for x in (a, r, s) if x) + \
        (' — Deferred sitting' if deferred else '')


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

    def __init__(self, year, level, deferred=False, ledger=None):
        self.year, self.level, self.deferred = year, level, deferred
        self.ledger = ledger or {}
        self.scheme = PS.Scheme(year, level, deferred)
        self.paper = PP.Paper(year, level, deferred)
        self.units = self.scheme.units
        self.rows = {}        # unit key -> [row dict]
        self.problems = {}    # unit key -> reason
        self.lead = {}        # unit key -> [lead-in text carried from the unit before]
        self.joint = {}       # letter key -> one card for parts one cell prices together
        self.in_joint = {}    # unit key -> its joint letter key
        self._carry_leadins()
        self._price()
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
            if hit and hit[1] >= 0.85 and n + 1 < len(self.units):
                self.lead.setdefault(self.units[n + 1].key, []).extend(a.text for a in tail)
            else:
                for a in tail:
                    a.reprint_like = False
                u.answers += tail
            for a in u.answers:
                a.reprint_like = False

    def question_words(self, u):
        return ' '.join(t for _, t in u.reprint)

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
            for a in u.answers:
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

    def _assign(self, u, lines, take, is_menu, notes=None):
        if is_menu:
            row = {'kind': 'anyN', 'options': options_of(lines), 'claim': len(take), 'steps': take, 'lines': lines}
            if len(row['options']) < len(take):
                return False
            self.rows[u.key] = self.rows.get(u.key, []) + [row]
            return True
        self.rows[u.key] = self.rows.get(u.key, []) + [
            {'kind': 'point', 'text': strip_any(t), 'marks': m, 'notes': nt} for t, m, nt in
            zip(lines, take, notes or [None] * len(lines))]
        return True

    def _resolve(self, pending, cell, ordered=None, closing=None):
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
            if len(units) == 1 and n_any == len(adds) and self._assign(units[0], texts, adds, True):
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
        for u, a in pending:
            t = strip_any(a.text)
            prev = jrows[-1] if jrows else None
            if prev and prev['unit'] == u.key and re.match(r'^[a-z(]', t) and \
                    not re.search(r'(?:/|//|;)\s*$', prev['text']) and '/' not in t:
                prev['text'] += ' ' + t        # a wrapped line
                continue
            jrows.append({'kind': 'point', 'text': t, 'marks': None, 'unit': u.key,
                          'notes': a.__dict__.get('notes')})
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

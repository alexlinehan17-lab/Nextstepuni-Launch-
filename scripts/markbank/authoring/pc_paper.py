#!/usr/bin/env python3
"""Physics and Chemistry (LC023): the question paper's own words for an ask.

Every LC023 scheme reprints the question it prices, so the scheme tells us
WHICH words a card asks; the words themselves are lifted from the PAPER
(lift-never-write-exam-content). Paper.lift(reprint) finds the reprint's word
sequence in the paper's text layer and returns the paper's own printed lines
for that span: the paper's spelling, the paper's line ends, its raised and
lowered type rebuilt by phys_review_lib. Figure labels, mark cells ("(27)",
"(11 × 6)") and page furniture are never part of a lift, because the reprint
does not hold them. The share of the reprint's words found in order is the
pairing's evidence (Law 4: pair by wording, never by part key alone).
"""
import difflib
import os
import re
import sys
import unicodedata

import fitz

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import pc_scheme as PS  # noqa: E402

SUP = dict(zip('⁰¹²³⁴⁵⁶⁷⁸⁹⁺⁻⁼⁽⁾ⁿⁱ', '0123456789+-=()ni'))
SUB = dict(zip('₀₁₂₃₄₅₆₇₈₉₊₋₌₍₎ₐₑₒₓₕₖₗₘₙₚₛₜ', '0123456789+-=()aeoxhklmnpst'))
MARKS_ONLY = re.compile(r'^\(\s*\d{1,3}(?:\s*[×x]\s*\d{1,2})?\s*\)$')
LIVE_YEARS = {2025, 2026}
CAPTION = re.compile(r'^Figure\s+\d+[a-z]?$')
FURNITURE = re.compile(r'^(?:Leaving Certificate Examination|Physics and Chemistry|page \d+ of \d+|\d{4}\s*\.?\s*M\d+'
                       r'|\d{4}L023|SECTION I|SECTION II|Do not hand this up|This document will not)', re.I)


def fold(text):
    t = ''.join(SUP.get(c, SUB.get(c, c)) for c in text)
    t = unicodedata.normalize('NFKD', t)
    t = t.replace('’', "'").replace('‘', "'").replace('–', '-').replace('—', '-').replace('−', '-')
    return t.lower()


def tokens(text):
    # (A rewording such as the scheme's "SI" for the paper's "S.I." is settled in the sitting's ledger with
    # 'question': folding full stops here would shift the token-to-text mapping _text cuts by.)
    # A number is a token apart from the letters after it: the scheme glues a unit to its number where the paper
    # spaces it ("8.620g" for "8.620 g", 2024 Higher Q6(c); "13.2cm³" for "13.2 cm3", Q9(b)), and one token "620g"
    # against "620" "g" cut the lift short ("the balance reads 8.") or lost it. A formula stays one token from its
    # first letter ("Na₂CO₃", "H₂SO₄"), as both papers print it.
    return re.findall(r'[0-9]+|[a-z][a-z0-9]*', fold(text))


class Paper:
    def __init__(self, year, level, deferred=False):
        self.path = PS.paper_path(year, level, deferred)
        # The 2025 and 2026 sittings are live, carded before glyph labels were left out of a lift (one card, 2025
        # Ordinary Q9(b)(ii), shows "the inert ‐ + electrodes."): they keep them until they are re-carded.
        self.glyph_labels = year not in LIVE_YEARS
        self.year = year
        self.doc = fitz.open(self.path)
        self.segs = []      # (page, seg) in reading order
        for pno in range(self.doc.page_count):
            page = self.doc[pno]
            # (A line the 2011 papers set in chunks is read as one line: PS._join_chunks. Older papers only; the
            # 2024 Ordinary scheme sets its last page so too, and the newer layout is not read this way.)
            segs = [s for s in PS.page_segments(page, pno + 1, chunks=year <= 2023) if not FURNITURE.match(s.text)]
            if year <= 2023:
                segs = self._fractions(page, segs)
            for r in PS.rows_of(segs):
                for s in r.segs:
                    self.segs.append(s)
        # The token stream: every token with the index of its segment.
        self.toks, self.owner = [], []
        for i, s in enumerate(self.segs):
            for t in tokens(s.text):
                self.toks.append(t)
                self.owner.append(i)

    @staticmethod
    def _fractions(page, segs):
        """An older paper's stacked fraction, its numerator a short segment set just above the line it belongs to:
        "Temperature T on the Kelvin scale is defined by the expression" over "PT" over "T = 273.16(" "Pₜₚ)" (2023
        Higher paper p4) lifted as "T = 273.16( Pₜₚ)", the numerator lost. The run of segments under the numerator
        is read again by pc_scheme.region_text (the page's own glyphs, its fraction bars); where that builds a
        fraction and gives one line, the line replaces the run and the numerator. Anything else is left as read."""
        out = list(segs)
        for n in sorted(segs, key=lambda s: (s.base, s.x0)):
            if n not in out or len(n.text.strip()) > 8:
                continue
            cx = (n.x0 + n.x1) / 2
            below = [d for d in out if d is not n and d.page == n.page and 4 < d.base - n.base < 12
                     and d.x0 - 2 <= cx <= d.x1 + 2]
            if not below:
                continue
            d = below[0]
            run = [d]
            row = sorted((x for x in out if x is not n and x.page == n.page and abs(x.base - d.base) < 1),
                         key=lambda x: x.x0)
            i = row.index(d)
            for j in range(i - 1, -1, -1):
                if run[0].x0 - row[j].x1 > 8:
                    break
                run.insert(0, row[j])
            for j in range(i + 1, len(row)):
                if row[j].x0 - run[-1].x1 > 8:
                    break
                run.append(row[j])
            st = {}
            got = PS.region_text(page, (min(x.x0 for x in run) - 1, n.y0 - 1, max(x.x1 for x in run) + 1,
                                        max(x.y1 for x in run) + 1), lines=True, inside=True, stats=st)
            if not st.get('fracs') or len(got) != 1 or not got[0]['text']:
                continue
            out = [x for x in out if x is not n and x not in run]
            out.append(PS.Seg(**{**run[0].__dict__, 'x1': max(x.x1 for x in run), 'y0': n.y0,
                                 'text': got[0]['text']}))
        return out

    def lift(self, reprint, page_hint=None, after=0):
        """(text, score, first_token, segs) for the paper's span matching `reprint`, or None.

        `after` is a token index the match must not start before (asks are in
        paper order), so a phrase repeated in two questions resolves to the right one."""
        want = tokens(reprint)
        if not want:
            return None
        best = None
        n = len(want)
        # Candidate windows: every place the first or second rarest word occurs.
        # Rarest words first, ties in the reprint's own order: never the order of a Python set, so the lift
        # does not depend on the hash seed (it did: 2026 OL drafted 147 or 148 cards from run to run).
        anchors = sorted(set(want), key=lambda w: (self.toks.count(w), want.index(w)))[:3]
        starts = set()
        for a in anchors:
            off = want.index(a)
            for i, t in enumerate(self.toks):
                if t == a and i - off >= max(0, after - 5):
                    starts.add(self._window(i, off + 3, n - off + 9))
        for idx in sorted(starts):
            window = [self.toks[k] for k in idx]
            sm = difflib.SequenceMatcher(None, want, window, autojunk=False)
            matched = sum(b.size for b in sm.get_matching_blocks())
            blocks_ = [b for b in sm.get_matching_blocks() if b.size]
            # Words found with paper words BETWEEN them are a different sentence
            # ("Identify compound F." is not "Identify a suitable catalyst for
            # ... compound F"): the span the match covers counts against it.
            span = n
            if blocks_:
                # Paper words in a segment none of whose words the reprint holds (a figure's labels set
                # between the lines of the ask, 2025 HL Q1(e)) are not part of the span.
                lo_, hi_ = idx[blocks_[0].b], idx[blocks_[-1].b + blocks_[-1].size - 1] + 1
                hitset = {idx[b.b + k] for b in blocks_ for k in range(b.size)}
                segs_hit = {self.owner[k] for k in hitset}
                span = sum(1 for k in range(lo_, hi_) if self.owner[k] in segs_hit)
            score = matched / max(n, span - 3)
            if best is None or score > best[0] + 1e-9:
                if not blocks_:
                    continue
                best = (score, lo_, hi_ - 1, hitset)
        if best is None:
            return None
        score, lo, hi, hit = best
        return self._text(lo, hi, hit), score, lo, hi

    def _window(self, i, back, ahead):
        """The token indices a match around token i is looked for in: from `back` tokens before it to `ahead` tokens
        from it, a figure's labels set between the ask's lines not counted (a short segment, four tokens at most,
        standing 40 points or more off the column of token i's line): "H₂ / Ni", "dilute H₂SO₄", "X", "C₂H₂", "Y"
        between "Classify the reactions resulting" and "in the products X and Y as" (2024 Higher paper p13) pushed
        the ask's last words out of reach, and "Ionisation Energy (kJ mol⁻¹)", an axis title set on its side,
        between "Identify element X if it occurs in" and "period 3 of the periodic table." (p10) pushed its first
        words. The labels stay in the window (_text leaves out a segment the match does not hit); where there are
        none, the window is the plain run of tokens it always was."""
        x = self.segs[self.owner[i]].x0

        def label(k):
            seg = self.owner[k]
            return self._is_short(seg) and abs(self.segs[seg].x0 - x) >= 40
        lo, count = i, 0
        while lo > 0 and count < back:
            lo -= 1
            if not label(lo):
                count += 1
        hi, count = i, 0
        while hi < len(self.toks) and count < ahead:
            if not label(hi):
                count += 1
            hi += 1
        return tuple(range(lo, hi))

    def _is_short(self, seg):
        """A segment a figure's label could be: four tokens at most, or set on its side (taller than three lines)."""
        if not hasattr(self, '_short'):
            self._short = [len(tokens(s.text)) <= 4 or s.y1 - s.y0 > 3 * s.size for s in self.segs]
        return self._short[seg]

    def _label_of(self, seg, first):
        """Whether segment `seg` is a figure's label beside the ask that starts at segment `first` (_window)."""
        return self._is_short(seg) and abs(self.segs[seg].x0 - self.segs[first].x0) >= 40

    def _text(self, lo, hi, hit=None):
        """The paper's own text from token lo to token hi, segment by segment.

        A segment between the two none of whose words the reprint holds is a
        figure label or a table cell set on the same line ("p (Pa)"), and is
        left out."""
        first, last = self.owner[lo], self.owner[hi]
        seg_hits = {}
        for k in (hit or ()):
            seg_hits[self.owner[k]] = seg_hits.get(self.owner[k], 0) + 1
        # Token offsets inside the first and last segment.
        lo_in = lo - self.owner.index(first)
        hi_in = hi - self.owner.index(last)
        out = []
        for i in range(first, last + 1):
            s = self.segs[i]
            t = s.text
            if MARKS_ONLY.match(t.strip()):
                continue
            if hit is not None and first < i < last and not seg_hits.get(i) and tokens(t):
                continue
            if hit is not None and first < i < last and not tokens(t) and self.glyph_labels and not any(
                    self.segs[j].page == s.page and abs(self.segs[j].base - s.base) <= 2.6 for j in seg_hits):
                # ... nor is a figure's glyph label set on no line of the ask, words or none: the battery's "‐" and
                # "+" between "the inert" and "electrodes." (2025 Ordinary paper p11), the arrows "↿⇂" of an orbital
                # box (2023 Higher). An equation's own signs stand on its line, among its terms, and stay.
                continue
            if hit is not None and first < i < last and tokens(t) and self._label_of(i, first) and out \
                    and tokens(out[-1])[-len(tokens(t)):] == tokens(t):
                # A figure's label the match took for the word it repeats at the end of the line before it: "mains"
                # beside "The primary coil is connected to a 230 V mains" (2024 Higher paper p6) read "230 V mains
                # mains supply". (A table's cells are labels too, and stay: only an echo is dropped.)
                continue
            if i == first or i == last:
                # (F6, F10: a vulgar fraction is a word's too, "½mv²", "½H₂ + ½Cl₂ → HCl" (2016 and 2017 Higher): left
                # out of the runs, it shifted the token-to-text map and the lift lost the "½" it opens on. Outside the
                # live sittings.)
                word = r'[A-Za-z0-9\u00b2\u00b3\u00b9À-ɏͰ-Ͽ⁰-₟]+' if self.year in LIVE_YEARS \
                    else r'[A-Za-z0-9\u00b2\u00b3\u00b9\u00bc-\u00beÀ-ɏͰ-Ͽ⁰-₟\u2150-\u215e]+'
                spans = [m.span() for m in re.finditer(word, t)]
                # Map tokens to character spans by folding each run.
                runs = []
                for a, b in spans:
                    k = len(tokens(t[a:b]))
                    runs += [(a, b)] * max(k, 1) if k else []
                if not runs:
                    continue
                a = runs[lo_in][0] if i == first and lo_in < len(runs) else 0
                if i == first and 0 < a and t[a - 1] == '[' and ']' in t[a:] and self.year <= 2022:
                    # (E16) The bracket a lift opens on is the paper's: "[acceleration due to gravity, g = 9.8 m s–2]"
                    # (2018 Ordinary Q2), "[N = 14; O = 16; Ag = 108]" (Q12(a)) were lifted from their first word,
                    # their stems ending in a stray "]".
                    a -= 1
                b = runs[hi_in][1] if i == last and hi_in < len(runs) else len(t)
                # Keep closing punctuation that follows the last word.
                if i == last:
                    if not re.search(r'[A-Za-z0-9]', t[b:]) and not MARKS_ONLY.match(t[b:].strip()):
                        b = len(t)        # a closing symbol ("t and θ.") is still the ask's
                    else:
                        m = re.match(r'[^\sA-Za-z0-9(]*', t[b:])
                        b += len(m.group(0)) if m else 0
                        if t[b:b + 1] == ')' and '(' in t[a:b]:
                            b += 1
                t = t[a:b]
                # A part marker at the start of the first segment is not the ask's words.
                t = re.sub(r'^\s*\(\s*(?:[a-r]|i{1,3}|iv|vi{0,3}|ix|x)\s*\)\s*', '', t) if i == first else t
            out.append(t.strip())
        out = [x for x in out if x]
        if self.glyph_labels:
            # A figure's caption at either end of a lift is the figure's, not the ask's ("Figure 11a" before "Figure
            # 11a above shows a trolley A ...", 2023 Ordinary paper p6; "... answer the questions that follow." then
            # "Figure 16", 2023 Higher). (Not for the live sittings, LIVE_YEARS.)
            while len(out) > 1 and CAPTION.match(out[0]):
                out.pop(0)
            while len(out) > 1 and CAPTION.match(out[-1]):
                out.pop()
        text = ' '.join(out)
        text = re.sub(r'\s+([,.;:?])', r'\1', text)
        return re.sub(r'\s+', ' ', text).strip()

    def page_of(self, tok):
        return self.segs[self.owner[tok]].page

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
    return re.findall(r'[a-z0-9]+', fold(text))


class Paper:
    def __init__(self, year, level, deferred=False):
        self.path = PS.paper_path(year, level, deferred)
        self.doc = fitz.open(self.path)
        self.segs = []      # (page, seg) in reading order
        for pno in range(self.doc.page_count):
            page = self.doc[pno]
            segs = [s for s in PS.page_segments(page, pno + 1) if not FURNITURE.match(s.text)]
            for r in PS.rows_of(segs):
                for s in r.segs:
                    self.segs.append(s)
        # The token stream: every token with the index of its segment.
        self.toks, self.owner = [], []
        for i, s in enumerate(self.segs):
            for t in tokens(s.text):
                self.toks.append(t)
                self.owner.append(i)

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
                    starts.add(max(0, i - off - 3))
        for st in sorted(starts):
            window = self.toks[st:st + n + 12]
            sm = difflib.SequenceMatcher(None, want, window, autojunk=False)
            matched = sum(b.size for b in sm.get_matching_blocks())
            blocks_ = [b for b in sm.get_matching_blocks() if b.size]
            # Words found with paper words BETWEEN them are a different sentence
            # ("Identify compound F." is not "Identify a suitable catalyst for
            # ... compound F"): the span the match covers counts against it.
            span = (blocks_[-1].b + blocks_[-1].size - blocks_[0].b) if blocks_ else n
            if blocks_:
                # Paper words in a segment none of whose words the reprint holds (a figure's labels set
                # between the lines of the ask, 2025 HL Q1(e)) are not part of the span.
                lo_, hi_ = st + blocks_[0].b, st + blocks_[-1].b + blocks_[-1].size
                hitset = {st + b.b + k for b in blocks_ for k in range(b.size)}
                segs_hit = {self.owner[k] for k in hitset}
                span = sum(1 for k in range(lo_, hi_) if self.owner[k] in segs_hit)
            score = matched / max(n, span - 3)
            if best is None or score > best[0] + 1e-9:
                blocks = [b for b in sm.get_matching_blocks() if b.size]
                if not blocks:
                    continue
                lo = st + blocks[0].b
                hi = st + blocks[-1].b + blocks[-1].size - 1
                hit = {st + b.b + k for b in blocks for k in range(b.size)}
                best = (score, lo, hi, hit)
        if best is None:
            return None
        score, lo, hi, hit = best
        return self._text(lo, hi, hit), score, lo, hi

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
            if i == first or i == last:
                spans = [m.span() for m in re.finditer(r'[A-Za-z0-9\u00b2\u00b3\u00b9À-ɏͰ-Ͽ⁰-₟]+', t)]
                # Map tokens to character spans by folding each run.
                runs = []
                for a, b in spans:
                    k = len(tokens(t[a:b]))
                    runs += [(a, b)] * max(k, 1) if k else []
                if not runs:
                    continue
                a = runs[lo_in][0] if i == first and lo_in < len(runs) else 0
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
        text = ' '.join(x for x in out if x)
        text = re.sub(r'\s+([,.;:?])', r'\1', text)
        return re.sub(r'\s+', ' ', text).strip()

    def page_of(self, tok):
        return self.segs[self.owner[tok]].page

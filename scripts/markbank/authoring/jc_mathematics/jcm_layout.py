"""Where a marked unit's question sits on the paper, what of it is shown, and its printed words.

A unit's question is cut as horizontal bands of the page, stacked into one picture:

    stem      the question's own lead-in (below the "Question N" row, above "(a)")
    context   a line set at the stem's margin between two letters ("A family of 5 are
              travelling together.", OL 2026 Q7), which governs every letter after it
    lead-in   a letter's text above its first roman, when the unit prices romans
    part      each priced part, from its marker to the next marker

Inside each band the blank working space is taken out: an answer box (a black-ruled frame
holding the grey grid, or an empty frame) is dropped. A box with something printed in it (a
template such as "x² − 7x + 12 = (x − 3)(   )", the answer slots "a = ... b = ...", tick
boxes, a formula "A = πr²") or a large drawing (the circle of a pie chart) is shown whole: a
strip of it read as a cut-off picture (desk, 15 Dec 2026, 2025 OL Q4(b)). A bare label
("Calculations:") does not count. A sitting override can keep a whole box the student must
draw on ("On the grid below, draw ...").
"""
from __future__ import annotations

import os
import re
import sys

import fitz

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from jcm_paper import Paper, Line  # noqa: E402
import mathtext as M  # noqa: E402

STEM_X = 66            # lines starting left of this sit at the stem / letter-marker margin
LABEL_ONLY = re.compile(r'^(Reason|Calculations|Workings?)(,? if needed)?\s*:?\s*$')
HEADER = re.compile(r'^(Question\s+\d+|\(Suggested maximum time)')
CLIP_X = (48, 550)
WIDE_X1 = 572


def _prose_denominator(text):
    """A stacked "fraction" whose denominator is prose: several words ("€2·49/((i) Work out the)",
    a price over the line under its table) or a word ending a sentence ("1/students.", a key's box
    over the line below). A word fraction stays one word: "opposite/adjacent" (OL 2026 p22)."""
    for d in re.findall(r'/(\([^()]*(?:\([^()]*\)[^()]*)*\)|\S+)', text):
        if len(re.findall(r'[A-Za-z]{3,}', d)) >= 2 or re.fullmatch(r'[a-z]{3,}\.', d):
            return True
    return False


def _inside(rect, line):
    return rect.contains(fitz.Rect(line.x0 + 0.5, line.y0 + 0.5, line.x1 - 0.5, line.y1 - 0.5))


class Layout:
    def __init__(self, paper: Paper, keep_boxes=(), drop_lines=(), contexts=(), carry_figures=(), keep_areas=()):
        """keep_boxes: [(page, y)] boxes kept whole (y anywhere inside the box).
        drop_lines: [(page, text prefix)] printed lines that are not part of the question.
        contexts: [(q, letter, roman, text prefix)] a lead-in printed inside a part's span (roman None:
                  a letter with no romans, whose answer box the reader does not see), after
        its work space, that the later romans of the same letter need ("This triangle forms the ends of
        a triangular-based prism ...", HL 2026 p19, after Q10(b)(i)'s box): it is cut from that roman
        and shown with every later roman of the letter; cut from a letter's last roman, it is shown with
        the letters after it.
        carry_figures: [(q, letter)] the drawing printed in a letter's span (under (a)'s instruction)
        that the stem names ("The diagram below shows a curved shape ABC", HL 2023 Q12) is also shown
        with the later letters of a card that does not hold that letter; the letter keeps it too."""
        self.P = paper
        self.carry_figures = list(carry_figures)
        # keep_areas: [(page, x0, y0, x1, y1)] a frame the box reader does not see (a light-grey answer box
        # with a printed fraction bar, HL 2023 Q8(c)(i), OL 2023 Q8(c)), shown whole like a figure
        self.keep_areas = list(keep_areas)
        self.keep_boxes = list(keep_boxes)
        self.drop_lines = list(drop_lines)
        self.contexts = list(contexts)
        self._pieces = {}
        self._frac = {}
        self._groups = {}
        for q in paper.questions():
            self._pieces[q] = self._question_pieces(q)

    # ---------------------------------------------------------------- pieces
    def _question_pieces(self, q):
        P = self.P
        qm = P.marker('Q', q)
        end = P.question_end(q)
        ms = [mk for mk in P.markers if mk.q == q]
        out = {'stem': [], 'lead': {}, 'part': {}, 'context': []}   # context: [(after_letter, segs)]
        first = next((mk for mk in ms if mk.kind != 'Q'), None)
        out['stem'] = P.span(qm, first or end)
        for mk in ms:
            if mk.kind == 'Q':
                continue
            nxt = P.next_marker(mk)
            if nxt is not None and nxt.q != q:
                nxt = end
            if mk.kind == 'L':
                romans = P.romans_of(q, mk.letter)
                segs = P.span(mk, nxt)
                if romans:
                    out['lead'][mk.letter] = segs
                else:
                    out['part'][(mk.letter, None)] = segs
            else:
                out['part'][(mk.letter, mk.roman)] = P.span(mk, nxt)
        # stem-margin lines after a part's last answer box open a context for the letters after it
        letters = P.letters_of(q)
        for key, segs in list(out['part'].items()):
            cut = self._context_cut(segs)
            if cut is None:
                continue
            k, y = cut
            keep = segs[:k] + ([(segs[k][0], segs[k][1], y - 3)] if y - 3 > segs[k][1] + 1 else [])
            ctx = [(segs[k][0], y - 2, segs[k][2])] + segs[k + 1:]
            out['part'][key] = keep
            out['context'].append((key[0], ctx))
        out['rcontext'] = []                                   # [((letter, roman), segs)], declared per sitting
        for cq, a, r, prefix in self.contexts:
            if cq != q:
                continue
            segs = out['part'][(a, r)]
            hit = next(((k, l.y0) for k, (p, y0, y1) in enumerate(segs) for l in P.lines[p]
                        if y0 <= l.y0 and l.y1 <= y1 + 1 and l.text.strip().startswith(prefix)), None)
            if hit is None:
                raise SystemExit(f'declared context {prefix!r} not printed in Q{q}({a})({r})')
            k, y = hit
            out['part'][(a, r)] = segs[:k] + ([(segs[k][0], segs[k][1], y - 3)] if y - 3 > segs[k][1] + 1 else [])
            ctx = [(segs[k][0], y - 2, segs[k][2])] + segs[k + 1:]
            if r is None or r == P.romans_of(q, a)[-1]:
                # after a letter with no romans (HL 2025 Q6(a)), or after a letter's last roman (OL 2022 Q11(a)(ii),
                # whose "Answer:" box the reader does not see): a context for the letters after it
                out['context'].append((a, ctx))
            else:
                out['rcontext'].append(((a, r), ctx))
        out['carry'] = []                                      # [(letter, segs)]: its drawing, shown again
        for cq, a in self.carry_figures:
            if cq != q:
                continue
            segs = out['part'].get((a, None)) or out['lead'].get(a)
            found = [(p, g.y0 + 12, g.y1 - 12) for p, y0, y1 in segs for g in self._figure_groups(p)
                     if y0 - 2 <= g.y0 + 12 and g.y1 - 12 <= y1 + 2]     # the groups carry a 12pt reach
            if not found:
                raise SystemExit(f'declared carried figure not printed in Q{q}({a})')
            out['carry'].append((a, [(p, y0 - 2, y1 + 2) for p, y0, y1 in found]))
        out['letters'] = letters
        return out

    def _context_cut(self, segs):
        """Where a part's span stops being that part: the first line at the stem margin after
        the part's first answer box, on its page or a later one ("A family of 5 are travelling
        together." opens OL 2026 p15, after Q7(a)(ii)'s box on p14)."""
        seen_box = False
        for k, (p, y0, y1) in enumerate(segs):
            boxes = [b for b in self.P.boxes.get(p, []) if b.rect.y0 >= y0 - 2 and b.rect.y1 <= y1 + 2]
            after = min(b.rect.y0 for b in boxes) if boxes else (y0 if seen_box else None)
            seen_box = seen_box or bool(boxes)
            if after is None:
                continue
            stray = [l for l in self.P.lines[p] if l.y0 > after and y0 <= l.y0 and l.y1 <= y1 + 1
                     and l.x0 < STEM_X and not re.match(r'^\(', l.text)
                     and not any(_inside(b.rect, l) for b in boxes)]
            if stray:
                return k, min(l.y0 for l in stray)
        return None

    def pieces(self, parts):
        """[(role, label, segs)] for a unit covering `parts` [(q, letter, roman)], in print order."""
        q = parts[0][0]
        Q = self._pieces[q]
        out = []
        if Q['stem']:
            out.append(('stem', f'Q{q}', Q['stem']))
        letters = []
        for _, a, r in parts:
            if a and a not in letters:
                letters.append(a)
        for a in letters:
            for after, ctx in Q['carry']:
                if after not in letters and Q['letters'].index(after) < Q['letters'].index(a) \
                        and not any(o[2] is ctx for o in out):
                    out.append(('context', f'drawing of ({after})', ctx))
            for after, ctx in Q['context']:
                if Q['letters'].index(after) < Q['letters'].index(a):
                    if not any(o[2] is ctx for o in out):
                        out.append(('context', f'after ({after})', ctx))
            if a in Q['lead']:
                out.append(('lead', f'({a})', Q['lead'][a]))
            for _, aa, r in parts:
                if aa == a:
                    for (ca, cr), ctx in Q['rcontext']:
                        romans = self.P.romans_of(q, a)
                        if ca == a and r in romans and romans.index(cr) < romans.index(r) \
                                and not any(o[2] is ctx for o in out):
                            out.append(('context', f'after ({ca})({cr})', ctx))
                    out.append(('part', f'({a})' + (f'({r})' if r else ''), Q['part'][(a, r)]))
        if not letters:                                  # a question printed with no parts
            out = [('part', f'Q{q}', Q['stem'])]
        return out

    # ---------------------------------------------------------------- what is shown
    def _kept_whole(self, box):
        if any(box.page == p and box.rect.y0 - 2 <= y <= box.rect.y1 + 2 for p, y in self.keep_boxes):
            return True
        if any(not LABEL_ONLY.match(l.text) and not self._dropped(l) for l in box.texts):
            return True
        return any(it.height >= 30 for it in box.items)

    def _dropped(self, line):
        return (HEADER.match(line.text)
                or any(line.page == p and line.text.startswith(t) for p, t in self.drop_lines))

    def elements(self, p, y0, y1):
        """Printed things shown in a band: [(fitz.Rect, Line|None)]."""
        P = self.P
        boxes = P.boxes.get(p, [])
        out = []
        for b in boxes:
            if b.rect.y1 < y0 or b.rect.y0 > y1:
                continue
            if self._kept_whole(b):
                out.append((fitz.Rect(b.rect), None))
            else:
                for l in b.texts:
                    if not LABEL_ONLY.match(l.text) and not self._dropped(l):
                        out.append((fitz.Rect(l.x0, l.y0, l.x1, l.y1), l))
                for it in b.items:
                    out.append((fitz.Rect(it), None))
        for l in P.lines[p]:
            if l.y1 < y0 or l.y0 > y1 or self._dropped(l):
                continue
            if l.text.strip() == '.':
                continue    # a stray full stop typeset by a box's corner (OL 2024 p14, under Q8(c)(ii)'s box)
            if any(_inside(b.rect, l) for b in boxes):
                continue
            out.append((fitz.Rect(l.x0, l.y0, l.x1, l.y1), l))
        for f in P.figures.get(p, []):
            if f.y1 < y0 or f.y0 > y1 or f.y0 >= 772:
                continue
            out.append((fitz.Rect(f), None))
        for pp, ax0, ay0, ax1, ay1 in self.keep_areas:
            if pp == p and ay1 >= y0 and ay0 <= y1:
                out.append((fitz.Rect(ax0, ay0, ax1, ay1), None))
        return [(r & fitz.Rect(0, y0, 600, y1), l) for r, l in out if (r & fitz.Rect(0, y0, 600, y1)).height >= 0]

    def _short_of_dropped(self, p, bottom, end):
        """A band's lower margin stops above a dropped line or an unshown box just under its content
        (HL 2024 p11: the footer sits 2.7pt under Q7(b)'s box, and a 4pt margin showed the tops of its
        letters; HL 2024 p20: a blank box starts 1pt under Q13(a)(b)'s last line)."""
        for l in self.P.lines[p]:
            if bottom - 0.5 <= l.y0 < end and self._dropped(l):
                end = l.y0 - 0.5
        for b in self.P.boxes.get(p, []):
            if bottom - 0.5 <= b.rect.y0 < end:
                end = max(bottom, b.rect.y0 - 2)    # clear of the frame's stroke
        return end

    def _clear_of_boxes(self, p, start, top):
        """A band's upper margin starts below an unshown box that ends just above its content."""
        for b in self.P.boxes.get(p, []):
            if start < b.rect.y1 <= top + 0.5:
                start = min(top, b.rect.y1 + 2)
        return start

    def bands(self, segs, gap=14):
        """The shown sub-bands [(page, y0, y1, None)] of a list of segments, plus, for a figure that
        starts in a segment and runs past its end (OL 2026 Q11's candle sits beside both the stem and
        (a)(i)), the rest of that figure alone: (page, y0, y1, (x0, x1))."""
        out = []
        for p, y0, y1 in segs:
            els = sorted(self.elements(p, y0, y1), key=lambda e: e[0].y0)
            cur = None
            for r, _ in els:
                if cur and r.y0 <= cur[1] + gap:
                    cur[1] = max(cur[1], r.y1)
                else:
                    if cur:
                        out.append((p, self._clear_of_boxes(p, max(y0, cur[0] - 4), cur[0]), self._short_of_dropped(p, cur[1], min(y1, cur[1] + 4)), None))
                    cur = [r.y0, r.y1]
            if cur:
                out.append((p, self._clear_of_boxes(p, max(y0, cur[0] - 4), cur[0]), self._short_of_dropped(p, cur[1], min(y1, cur[1] + 4)), None))
            straddle = [f for f in self.P.figures.get(p, []) if y0 <= f.y0 < y1 - 4 and f.y1 > y1 + 4]
            # the continuation starts where this segment's last band stopped, so no strip is shown twice
            # (HL 2023 Q13(c): the stem's band runs to its end through "Image" on the poster)
            shown = out[-1][2] if out and out[-1][0] == p and out[-1][3] is None and out[-1][2] > y1 - 3 else y1 - 3
            if straddle:
                x0, x1 = min(f.x0 for f in straddle), max(f.x1 for f in straddle)
                end = max(f.y1 for f in straddle)
                # drawings touching it below the band's end ("0·5 m" and its arrow beside HL 2023 Q13's poster)
                grow = True
                while grow:
                    grow = False
                    for f in self.P.figures.get(p, []):
                        if f.y1 > y1 and f.y0 < end and f.x0 <= x1 + 8 and f.x1 >= x0 - 8 \
                                and (f.x0 < x0 or f.x1 > x1):
                            x0, x1, end, grow = min(x0, f.x0), max(x1, f.x1), max(end, f.y1), True
                # the figure's own labels just under it ("4 cm" below the candle)
                labels = [l for l in self.P.lines[p] if l.x0 >= x0 - 6 and l.x1 <= x1 + 6 and end - 2 <= l.y0 <= end + 16]
                end = max([end] + [l.y1 for l in labels])
                out.append((p, shown, end + 4, (x0 - 6, x1 + 6)))
        return [b for b in out if b[2] - b[1] > 4]

    def unit_bands(self, parts):
        """Every band of a unit, in print order; a figure's continuation is dropped where a full
        band of the same unit already shows that stretch of the page."""
        bands = [b for _, _, segs in self.pieces(parts) for b in self.bands(segs)]
        full = merge_bands(sorted((b for b in bands if b[3] is None), key=lambda b: (b[0], b[1])))
        return [b for b in bands if b[3] is None or not any(
            f[0] == b[0] and f[1] <= b[1] + 4 and f[2] >= b[2] - 4 for f in full)]

    # ---------------------------------------------------------------- printed words
    def _with_fractions(self, p):
        """The page's lines with each stacked fraction read back into its row (mathtext.fractions):
        "3/(x + 1) − 4/x", not "3 / x + 1 − 4 / x"."""
        if p not in self._frac:
            rows = M.fractions(self.P.doc[p - 1], cut=600, fix=self.P.fix[p])
            lines = list(self.P.lines[p])
            for x0, top, bottom, text in rows:
                if re.search(r'/[:;]', text):
                    continue    # a prose line read over a ratio's colons is no fraction (HL 2025 Q7(c), p15)
                if _prose_denominator(text):
                    continue    # a table's or key's rule read as a bar over the words below it (OL 2024 pp4, 13)
                lines = [l for l in lines if not (top - 1 <= (l.y0 + l.y1) / 2 <= bottom + 1 and l.x0 >= x0 - 2)]
                lines.append(Line(p, x0, top, x0 + 5 * len(text), bottom, text.strip()))
            lines.sort(key=lambda l: (round(l.y0), l.x0))
            self._frac[p] = lines
        return self._frac[p]

    def _figure_groups(self, p, reach=12):
        """Figures and tables on page p as merged rectangles, widened by `reach` for their titles."""
        if p not in self._groups:
            rects = [fitz.Rect(f) for f in self.P.figures.get(p, []) if f.width > 2 or f.height > 2]
            rects += [fitz.Rect(b.rect) for b in self.P.boxes.get(p, []) if self._kept_whole(b)]
            merged = True
            while merged:
                merged = False
                for i in range(len(rects)):
                    for j in range(i + 1, len(rects)):
                        a, b = rects[i], rects[j]
                        if fitz.Rect(a.x0 - 6, a.y0 - 6, a.x1 + 6, a.y1 + 6).intersects(b):
                            rects[i] = a | b
                            del rects[j]
                            merged = True
                            break
                    if merged:
                        break
            self._groups[p] = [fitz.Rect(r.x0 - reach, r.y0 - reach, r.x1 + reach, r.y1 + reach)
                               for r in rects if r.height >= 20 and r.width >= 20]
        return self._groups[p]

    def prose(self, segs):
        """The question's words in a set of segments, lifted from the text layer.

        Kept: lines at the stem, letter or roman text margins and bullets, and display lines
        (an equation set on its own row). Left out: words inside a figure or table, and
        everything printed inside an answer box."""
        P = self.P
        words = []
        margins = (57, 85, 113, 142)
        for p, y0, y1 in segs:
            groups = self._figure_groups(p)
            boxes = P.boxes.get(p, [])
            cand = []
            for l in self._with_fractions(p):
                if not y0 <= (l.y0 + l.y1) / 2 <= y1 or self._dropped(l):
                    continue
                if any(_inside(b.rect, l) for b in boxes):
                    continue
                if re.match(r'^\(([a-h]|i{1,3}|iv|vi{0,3})\)\s*$', l.text):
                    continue                                    # a marker alone on its row
                cand.append(l)
            tight = self._figure_groups(p, reach=0)
            wide = self._figure_groups(p, reach=20)
            centre = lambda l: fitz.Point((l.x0 + l.x1) / 2, (l.y0 + l.y1) / 2)
            # a figure's or table's own words (labels, cells, axis titles) stay in the picture;
            # a long line of prose that happens to sit beside a drawing is still the question
            cand = [l for l in cand if l.x1 - l.x0 > 200 or not any(
                g.contains(centre(l)) for g in (wide if min(abs(l.x0 - m) for m in margins) > 4 else tight))]
            at_margin = [l for l in cand if min(abs(l.x0 - m) for m in margins) <= 4]
            keep = []
            for l in cand:
                if l in at_margin or any(abs(l.y0 - m.y0) < 3 for m in at_margin):
                    keep.append(l)                              # on a margin, or on its row (a tick row's options)
                elif l.x1 - l.x0 >= 30:
                    keep.append(l)                              # a display line: an equation on its own row
            keep.sort(key=lambda l: (round(l.y0 / 3), l.x0))
            for l in keep:
                # every leading marker: a fraction row keeps both "(c) (i)" (HL 2024 Q13(c)(i), p21)
                words.append(re.sub(r'^(?:\(([a-h]|i{1,3}|iv|vi{0,3})\)\s+)+', '', l.text))
        text = ' '.join(words)
        return re.sub(r'\s+', ' ', text).strip()


INK = 160          # a pixel darker than this is print; a line's light anti-aliased fringe is not
PAPER_INK = 200    # on a question page even a fringe counts: a band ends clear of the next part's print


def settle(page, clip, zoom=2.0, edges=('top', 'bottom', 'left', 'right'), cols=None, stubs=(), reach=8, dark=INK):
    """No picture is cut through its own print (desk rule, 15 Dec 2026): a table or drawing ends on
    white paper with its last line whole. An edge is cut when the pixel line just inside it and the
    one just outside share ink. Such an edge moves a pixel at a time to the nearer clear line: out
    when the print is the picture's own (a drawing's top stroke, a numerator above its line), in when
    it is mostly the neighbour's (2023 OL Q9(c) ends where (d)'s numerator reaches up; a scheme row
    whose neighbour prints onto the rule between them starts past that rule), out on a tie. `cols`
    limits the check to a figure's x-range; `stubs` are page x-ranges of a table's column rules,
    which rightly run on past a row's top and bottom. Returns the clip, unchanged when no edge was
    cut, and stops the build when an edge cannot be cleared within `reach` points."""
    m = fitz.Matrix(zoom, zoom)
    ir = (clip * m).irect
    grown = fitz.Rect(clip.x0 - reach, clip.y0 - reach, clip.x1 + reach, clip.y1 + reach) & page.rect
    pm = page.get_pixmap(matrix=m, clip=grown, colorspace=fitz.csGRAY, alpha=False)
    buf, stride, ox, oy = pm.samples, pm.stride, pm.x, pm.y

    def ink(x, y):
        x, y = x - ox, y - oy
        return 0 <= x < pm.width and 0 <= y < pm.height and buf[y * stride + x] < dark

    c0, c1 = (int(cols[0] * zoom), int(cols[1] * zoom)) if cols else (ir.x0, ir.x1)
    skip = set()
    for a, b in stubs:
        skip.update(range(int(a * zoom) - 2, int(b * zoom) + 3))
    xs = [x for x in range(max(c0, ir.x0), min(c1, ir.x1)) if x not in skip]
    ys = list(range(ir.y0, ir.y1))

    def cut(edge, at):
        inner = {'top': at, 'bottom': at - 1, 'left': at, 'right': at - 1}[edge]
        outer = {'top': at - 1, 'bottom': at, 'left': at - 1, 'right': at}[edge]
        if edge in ('top', 'bottom'):
            inside, outside = [ink(x, inner) for x in xs], [ink(x, outer) for x in xs]
        else:
            inside, outside = [ink(inner, y) for y in ys], [ink(outer, y) for y in ys]
        if not any(i and o for i, o in zip(inside, outside)):
            return False
        # an edge lying along a rule's own outer side keeps the rule whole: past it only the
        # rule's anti-aliased fringe and a corner pixel show. That rule is split only when it
        # carries on outside as well (2023 HL scheme, whose right border is the crop's edge)
        if sum(inside) >= 0.8 * len(inside):
            return sum(outside) >= 0.5 * len(outside)
        return True

    at = {'top': ir.y0, 'bottom': ir.y1, 'left': ir.x0, 'right': ir.x1}
    out = {'top': -1, 'bottom': 1, 'left': -1, 'right': 1}
    moved = {}
    limit = int(reach * zoom)

    def clear(edge, step):
        k = at[edge]
        for n in range(limit + 1):
            if not cut(edge, k):
                return n, k
            k += step
        return None, None

    for edge in edges:
        if not cut(edge, at[edge]):
            continue
        n_out, k_out = clear(edge, out[edge])
        n_in, k_in = clear(edge, -out[edge])
        if n_out is None and n_in is None:
            raise SystemExit(f'p{page.number + 1} {tuple(round(v, 1) for v in clip)}: print runs off the {edge} edge')
        moved[edge] = (k_out if n_in is None or (n_out is not None and n_out <= n_in) else k_in) / zoom
    if not moved:
        return clip
    r = fitz.Rect(clip)
    r.y0, r.y1 = moved.get('top', r.y0), moved.get('bottom', r.y1)
    r.x0, r.x1 = moved.get('left', r.x0), moved.get('right', r.x1)
    return r


def merge_bands(bands):
    """Join bands that touch on the same page (a stem running straight into its first part),
    so the picture shows no false cut; a figure's continuation is kept apart (it is clipped)."""
    out = []
    for b in bands:
        if out and b[3] is None and out[-1][3] is None and b[0] == out[-1][0] and b[1] <= out[-1][2] + 6:
            out[-1] = (b[0], out[-1][1], max(out[-1][2], b[2]), None)
        elif out and b[3] is not None and out[-1][3] is None and b[0] == out[-1][0] and b[2] <= out[-1][2] + 1:
            continue                        # the figure's rest is already inside the band before it
        else:
            out.append(b)
    return out


def render(doc, bands, out_png, zoom=2.0, gap_px=18, wide=()):
    """Stack bands of `doc` into one PNG; a cut between non-touching bands leaves a white gap.
    A band with an x-range shows only that range (the rest stays white), at its own place.
    `wide`: pages whose print runs past CLIP_X's right edge ("0·5 m" beside HL 2023 Q13's poster), shown to WIDE_X1."""
    bands = merge_bands(bands)
    pix = []
    for i, (p, y0, y1, xr) in enumerate(bands):
        page = doc[p - 1]
        clip = fitz.Rect(CLIP_X[0], y0, WIDE_X1 if p in wide else CLIP_X[1], y1)
        # a figure's continuation joins the band above it, so neither side of that join is an edge
        joined_above = xr is not None and i > 0
        joined_below = i + 1 < len(bands) and bands[i + 1][3] is not None
        edges = [e for e, off in (('top', joined_above), ('bottom', joined_below)) if not off]
        clip = settle(page, clip, zoom, edges + ([] if xr else ['left', 'right']), cols=xr, dark=PAPER_INK)
        pm = page.get_pixmap(matrix=fitz.Matrix(zoom, zoom), clip=clip, alpha=False)
        if xr is not None:
            ox, oy = pm.x, pm.y                 # a clipped pixmap keeps the page's coordinates
            k0, k1 = ox + int((xr[0] - CLIP_X[0]) * zoom), ox + int((xr[1] - CLIP_X[0]) * zoom)
            for strip in (fitz.IRect(ox, oy, k0, oy + pm.height), fitz.IRect(k1, oy, ox + pm.width, oy + pm.height)):
                if strip.width > 0:
                    pm.set_rect(strip, (255, 255, 255))
        pix.append((pm, xr is not None))
    width = max(px.width for px, _ in pix)
    height = sum(px.height for px, _ in pix) + gap_px * (len(pix) - 1)
    canvas = fitz.Pixmap(fitz.csRGB, fitz.IRect(0, 0, width, height), False)
    canvas.set_rect(canvas.irect, (255, 255, 255))
    y = 0
    for i, (px, cont) in enumerate(pix):
        if cont and i:
            y -= gap_px                     # a figure's continuation joins the band above without a gap
        px.set_origin(0, y)
        canvas.copy(px, px.irect)
        y += px.height + gap_px
    canvas.save(out_png)
    return width, height

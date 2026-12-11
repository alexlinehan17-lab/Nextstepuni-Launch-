#!/usr/bin/env python3
"""The Hebrew Studies marking scheme: one marking grid per part, per sitting.

    python3 scripts/markbank/authoring/heb_scheme.py 2019 hl

The SEC published a scheme for five of the twelve sittings on disk (2010, 2014,
2018 and 2019 Higher, 2015 Ordinary; see the lane's sec-search-20261208.json).
None of them answers a question. Each prints ONE general grid for the whole
paper: part (a), part (b) in its three usual formats, and part (c). So a card
carries its own sitting's grid for its part, lifted word for word, and nothing
from any other sitting's scheme (R4: a sitting with no scheme gets the fixed
line, never a borrowed grid).

What each sitting prints, read on the scheme pages (8 Dec 2026):

  part (a)   2010/2014/2018/2019 HL: three points, 8, 8 and 9 marks, "marks to
             the degree in which these points are developed".
             2015 OL: marks in proportion to how much of the passage is
             translated (25% translated earns 6 of 25), so ONE row of 25.
  part (b)   "Write a brief note on…": two points, 13 and 12.
             "Parse and translate…": 2018/2019 HL price each of the three words
             4 for translating and 4 for parsing, plus 1 for a longer word with
             a possessive or pronoun attached (12 + 12 + 1). 2010/2014 HL and
             2015 OL print only "equal marks are given to translating and
             parsing": half of 25 is not a whole mark, so the 25 stays whole.
             "Give a suitable title…": 15 for grammar, 10 for appropriateness.
             "Write a short note on…": the brief-note grid, 13 and 12 (Alex's
             ruling, 10 Dec 2026).
             Any other (b) ("Comment on the importance of the term…", "Explain
             briefly why…", "Write an explanatory note…"): the scheme prints no
             split of its own for it, so it takes the brief-note grid, 13 and 12
             (Alex's ruling, 11 Dec 2026: "Split"). Parsing and title questions
             keep their own grids.
  part (c)   HL: four points at 10 and 10 for quotation or reference.
             2015 OL: "either 3 points (13+13+14) or four solid points
             (10+10+10+10)" and 10 for quotation or reference, so the points
             are one row of 40 beside the 10.
"""
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import paper as PP                                              # noqa: E402

ROOT = PP.ROOT
SUBJECT = 'hebrew-studies'
SCHEMES = ('2010-hl', '2014-hl', '2015-ol', '2018-hl', '2019-hl')


def has_scheme(year, level):
    return f'{year}-{level}' in SCHEMES


class Scheme:
    def __init__(self, year, level):
        self.year, self.level = year, level
        path = os.path.join(ROOT, 'examiner-reports', SUBJECT, 'schemes', f'{year}-{level}.md')
        self.text, self.pages = self._flatten(open(path, encoding='utf-8').read())

    @staticmethod
    def _flatten(md):
        """The scheme as one line, and the page each character sits on.

        Page breaks are kept as U+0000 so a lifted sentence that crosses one
        is cut there: the build compares letters and digits only, and the page
        number printed between the halves ("a longer 3 word") would otherwise
        stop the sentence tracing."""
        text, owner, page = [], [], 0
        for line in md.split('\n'):
            m = re.match(r'^##\s*Page\s*(\d+)\s*$', line)
            s = line.strip()
            if m or re.fullmatch(r'\d{1,2}', s):
                if m:
                    page = int(m.group(1))
                text.append('\x00')
                owner.append(page)
                continue
            if not s:
                continue
            text.append(s + ' ')
            owner.extend([page] * (len(s) + 1))
        return ''.join(text), owner

    def lift(self, pattern):
        """(lines, pages): the one sentence the pattern finds, as printed.

        The pattern is a selector over the scheme's own words; what is
        returned is the scheme's text, cut at any page break it crosses."""
        flat = self.text.replace('\x00', ' ')
        # Any run of whitespace is a space: 2018 HL sets non-breaking and
        # double spaces between its words, which the build ignores too.
        pattern = pattern.replace(' ', r'\s+')
        hits = [m for m in re.finditer(pattern, flat)]
        if len(hits) != 1:
            raise LookupError(f'{self.year} {self.level}: {len(hits)} matches for {pattern!r}')
        a, b = hits[0].span()
        raw = self.text[a:b]
        pieces = [re.sub(r'\s+', ' ', p).strip() for p in raw.split('\x00')]
        pieces = [p for p in pieces if p]
        pages = sorted({self.pages[i] for i in range(a, b) if self.pages[i]})
        return pieces, pages


# ---------------------------------------------------------------------------
# The grid for one part. Each criterion is (id, label, max marks); every line
# is lifted from the sitting's own scheme. Labels are the card's own names for
# the grid's rows ("Point 1"); the marks are the scheme's.

def _points(n_marks):
    return [(f'point-{i + 1}', f'Point {i + 1}', m) for i, m in enumerate(n_marks)]


def b_format(text):
    """Which of the scheme's three part (b) formats the paper's ask is, by the
    scheme's own opening words, or None."""
    t = text.strip()
    if t.startswith('Write a brief note on'):
        return 'note'
    # "Write a short note on…" is marked on the brief-note grid too (Alex, 10 Dec
    # 2026, relayed by the control desk: "split"). 2018 HL Section D Q1(b) and
    # 2019 HL Section C Q1(b) are the two asks so worded on a sitting with a scheme.
    if t.startswith('Write a short note on'):
        return 'short-note'
    if t.startswith('Parse and translate'):
        return 'parse'
    if re.match(r'(?:Suggest|Give) a suitable title\b', t):
        return 'title'
    return None


def grid(S, letter, ask_text):
    """{'lines': [...], 'pages': [...], 'criteria': [(id, label, max)], 'kind': str}."""
    lines, pages = [], set()

    def take(pattern):
        got, pg = S.lift(pattern)
        lines.extend(got)
        pages.update(pg)

    y, lv = S.year, S.level
    if letter == 'a':
        if (y, lv) == (2015, 'ol'):
            take(r'Part \(a\) 25 marks')
            take(r'This part examines the candidate’s knowledge of the main points of the text, either as a simple translation or as a summary\.')
            take(r'The candidate is generally required to translate part or all of the passage\.')
            take(r'Marks are award proportionate to the quality and quantity of the amount translated .*?\(25% of the 25 marks allocated\)\.')
            return {'lines': lines, 'pages': sorted(pages), 'kind': 'a-translation',
                    'criteria': [('part-a', 'Part (a)', 25)]}
        if y == 2010:
            take(r'Part \(a\) 25 marks Three points \(8,8,9\)')
            take(r'The examiners look for any three substantial and well developed points and awards marks to the degree in which these points are developed\.')
            take(r'The three points made by the student are allocated 8, 8 and 9 giving a total of 25\.')
        else:
            take(r'Part \(a\) 25 marks \(i\.e\. Three Points ― 8, 8, 9\)')
            take(r'Examiners look for any three substantial and well developed points and awards marks to the degree in which these points are developed\.')
        return {'lines': lines, 'pages': sorted(pages), 'kind': 'a-points', 'criteria': _points([8, 8, 9])}

    if letter == 'b':
        fmt = b_format(ask_text)
        take(r'Part \(b\) 25 marks')
        # Every (b) that is not parsing or a title takes the brief-note grid: the
        # scheme's own "Write a brief note on…", the "Write a short note on…"
        # asks (Alex, 10 Dec 2026: "split") and the nine others the scheme prints
        # no split for (Alex, 11 Dec 2026: "Split"): 2010 HL C1(b), C2(b), D1(b);
        # 2014 HL A1(b); 2015 OL A2(b), C1(b); 2018 HL A1(b), A2(b), D2(b).
        if fmt in ('note', 'short-note', None):
            if (y, lv) == (2015, 'ol'):
                take(r'1\. Write a brief note on…\. Two substantial points which are developed are expected here \(13, 12 Marks\)\.')
            elif y == 2010:
                take(r'Write a brief note on…\. What is expected here are two substantial points which are developed \(13,12\)\.')
            else:
                take(r'1\. Write a brief note on…\. What is expected here are two substantial points which are developed \(13, 12 marks\)\.')
            take(r'Marks are awarded for two relevant and well developed points\.')
            kind = {'note': 'b-note', 'short-note': 'b-short-note', None: 'b-other'}[fmt]
            return {'lines': lines, 'pages': sorted(pages), 'kind': kind, 'criteria': _points([13, 12])}
        if fmt == 'parse':
            if y in (2018, 2019):
                take(r'2\. Parse and translate….*?attached to a noun or verb\.')
                crit = [(f'translate-{i}', f'Translation, word {i}', 4) for i in (1, 2, 3)] \
                    + [(f'parse-{i}', f'Parsing, word {i}', 4) for i in (1, 2, 3)] \
                    + [('longer-word', 'A longer word with a possessive or pronoun attached', 1)]
                return {'lines': lines, 'pages': sorted(pages), 'kind': 'b-parse-split', 'criteria': crit}
            take(r'(?:2\. )?Parse and translate….equal marks are given to translating and parsing\.')
            return {'lines': lines, 'pages': sorted(pages), 'kind': 'b-parse-whole',
                    'criteria': [('translate-parse', 'Translating and parsing', 25)]}
        if fmt == 'title':
            if y == 2010:
                take(r'Give a suitable title…this too fulfils aim \(i\) of the syllabus\.')
                take(r'15 marks are awarded for correct grammar and 10 for appropriateness to the passage\.')
            else:
                take(r'3\. Give a suitable title…this too fulfils the first aim of the syllabus\.')
                take(r'15 marks are awarded for correct grammar and 10 marks for appropriateness to the passage\.')
            if y != 2010:       # 2010 runs this sentence on ("…expected and the student may…")
                take(r'Square script is expected\.')
            return {'lines': lines, 'pages': sorted(pages), 'kind': 'b-title',
                    'criteria': [('grammar', 'Correct grammar', 15), ('appropriateness', 'Appropriateness to the passage', 10)]}
        raise ValueError(f'{y} {lv}: unknown part (b) format {fmt!r}')

    # part (c)
    if (y, lv) == (2015, 'ol'):
        take(r'Part \(c\) 50 marks')
        take(r'The candidate is expected to discuss three \(or four\) main points\.')
        take(r'Examiners look either for 3 points \(13\+13\+14\) or for four solid points \(10\+10\+10\+10\)\.')
        take(r'The final 10 marks are awarded for quotation or reference\.')
        take(r'It is essential that candidates should include Biblical/Mishnaic or historical references\.')
        return {'lines': lines, 'pages': sorted(pages), 'kind': 'c-routes',
                'criteria': [('points', 'Points', 40), ('quotation', 'Quotation or reference', 10)]}
    if y == 2010:
        take(r'Part \(c\) 50 marks \(10,10,10,10,10\)')
        take(r'The examiners look for four solid points which are allocated 10 marks each\.')
        take(r'Each point is expected to be individual and substantial\.')
        take(r'The final 10 marks are awarded for quotation or reference\.')
        take(r'\(It may be that a candidate develops three points particularly well: the marking scheme can take cognisance of this\)\.')
        take(r'It is essential that students include biblical/Mishnaic or historical references\.')
    else:
        take(r'Part \(c\) 50 marks \((?:i\.e\. )?10, 10, 10, 10, 10\)')
        take(r'Examiners look for four solid points which are allocated 10 marks each\.')
        take(r'Each point is expected to be individual and substantial\.')
        take(r'The final 10 marks are awarded for quotation or reference\.')
        take(r'The marking can take cognisance of a candidate who develops three points particularly well\.')
        take(r'It is essential that candidates should include Biblical/Mishnaic or historical references\.')
    return {'lines': lines, 'pages': sorted(pages), 'kind': 'c-points',
            'criteria': _points([10, 10, 10, 10]) + [('quotation', 'Quotation or reference', 10)]}


if __name__ == '__main__':
    import heb_paper as H
    y, lv = int(sys.argv[1]), sys.argv[2]
    S = Scheme(y, lv)
    for a in H.HebPaper(y, lv).asks():
        g = grid(S, a.letter, a.text)
        print(a.ref, g['kind'], g['pages'], [c[2] for c in g['criteria']])
        for line in g['lines']:
            print('     ', line[:120])

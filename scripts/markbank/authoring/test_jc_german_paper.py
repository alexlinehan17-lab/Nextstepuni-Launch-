"""The Junior Cycle German paper reader (jc_german_paper.py) against the printed papers.

2024 Q14 prints its part letter "(c)" in bold and the words after it plain, at the indent of the text, so the reader
takes a bold letter that opens a line as a part label (Line.lead_bold) as it takes a bold line. Pinned here: 2024 keeps
Q14(c), and 2025 and 2026 read exactly as before the change. The papers are not in the repository (gitignored), so
each year is skipped where its paper is not on this machine.

    python3 -m unittest scripts/markbank/authoring/test_jc_german_paper.py
"""
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import jc_german_paper as P  # noqa: E402

# Asks per section, read off the printed papers (A Listening, B Reading, C Writing).
ASKS = {2022: {'A': 30, 'B': 18, 'C': 19}, 2023: {'A': 31, 'B': 20, 'C': 23}, 2024: {'A': 41, 'B': 21, 'C': 16}, 2025: {'A': 31, 'B': 25, 'C': 23}, 2026: {'A': 32, 'B': 27, 'C': 22}}


class JuniorGermanPaper(unittest.TestCase):
    def summary(self, year):
        if not os.path.exists(P.paper_path(year)):
            self.skipTest(f'{year} paper not on this machine')
        return P.summary(year)

    def test_asks_per_section(self):
        for year, want in ASKS.items():
            with self.subTest(year=year):
                s = self.summary(year)
                got = {k: sum(1 for leaf in s['leaves'] if leaf['section'] == k) for k in s['sections']}
                self.assertEqual(got, want)
                self.assertEqual(s['total'], 360)

    def test_bold_letter_before_plain_words_is_a_part(self):
        s = self.summary(2024)
        q14 = next(q for q in s['questions'] if q['n'] == 14)
        self.assertEqual(q14['parts'], ['a', 'b', 'c'])
        c = next(leaf for leaf in s['leaves'] if leaf['q'] == 14 and leaf['label'] == 'c')
        self.assertTrue(c['text'].startswith('Why are friends compared to stars?'), c['text'])


if __name__ == '__main__':
    unittest.main()

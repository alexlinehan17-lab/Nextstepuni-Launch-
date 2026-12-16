"""Junior Cycle Graphics: the census walker in paper_census.py and the cards script's refusals."""
import copy
import json
import os
import tempfile
import unittest

import jc_graphics_cards as C
from paper_census import census_jc_graphics

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))


class JcGraphicsCensusTest(unittest.TestCase):
    def test_2026_census_is_the_paper_checked_by_eye(self):
        keys, texts, papers, total = census_jc_graphics('jc-graphics', 2026, 'common')
        self.assertEqual(total, 280)
        self.assertEqual(len(keys), 33)
        self.assertEqual(sorted({q for q, _, _ in keys}), [1, 2, 3, 4, 5])
        self.assertEqual(sorted(r for q, l, r in keys if (q, l) == (3, 'e')), ['i', 'ii', 'iii', 'iv'])
        self.assertTrue(all(texts[k].strip() for k in keys))
        self.assertTrue(papers[0].endswith('2026-cl-paper.pdf'))

    def test_2026_build_matches_the_authored_deck(self):
        _, cards, refusals = C.build(2026)
        self.assertEqual(refusals, [])
        self.assertEqual(len(cards), 28)
        self.assertEqual(sum(c['totalMarks'] for c in cards), 280)
        deck = json.load(open(os.path.join(ROOT, 'scripts/markbank/authored/jc-graphics.json')))
        self.assertEqual([c for c in deck if c['year'] == 2026], sorted(cards, key=lambda c: c['id']))

    def test_2025_census_is_the_paper_checked_by_eye(self):
        keys, texts, papers, total = census_jc_graphics('jc-graphics', 2025, 'common')
        self.assertEqual(total, 280)
        self.assertEqual(len(keys), 34)
        self.assertEqual(sorted(r for q, l, r in keys if (q, l) == (3, 'f')), ['i', 'ii', 'iii', 'iv'])
        self.assertEqual(sorted(r for q, l, r in keys if (q, l) == (5, 'e')), ['i', 'ii', 'iii'])
        self.assertTrue(all(texts[k].strip() for k in keys))
        self.assertTrue(papers[0].endswith('2025-cl-paper.pdf'))

    def test_2025_build_matches_the_authored_deck(self):
        _, cards, refusals = C.build(2025)
        self.assertEqual(refusals, [])
        self.assertEqual(len(cards), 26)
        self.assertEqual(sum(c['totalMarks'] for c in cards), 280)
        deck = json.load(open(os.path.join(ROOT, 'scripts/markbank/authored/jc-graphics.json')))
        self.assertEqual([c for c in deck if c['year'] == 2025], sorted(cards, key=lambda c: c['id']))

    def test_2024_census_is_the_paper_checked_by_eye(self):
        keys, texts, papers, total = census_jc_graphics('jc-graphics', 2024, 'common')
        self.assertEqual(total, 280)
        self.assertEqual(len(keys), 32)
        self.assertEqual(sorted(r for q, l, r in keys if (q, l) == (1, 'b')), ['i', 'ii', 'iii'])
        self.assertEqual(sorted(r for q, l, r in keys if (q, l) == (3, 'e')), ['i', 'ii', 'iii', 'iv'])
        # "(d) (i)" printed on one line: the letter and its first roman are both read.
        self.assertEqual(sorted(r for q, l, r in keys if (q, l) == (4, 'd')), ['i', 'ii'])
        # A small raised "o" after a figure is the degree sign.
        self.assertEqual(texts[(1, 'b', 'ii')], 'There are 360° in a full circle.')
        self.assertIn('30°', texts[(5, 'c', None)])
        self.assertTrue(all(texts[k].strip() for k in keys))
        self.assertTrue(papers[0].endswith('2024-cl-paper.pdf'))

    def test_2024_build_matches_the_authored_deck(self):
        _, cards, refusals = C.build(2024)
        self.assertEqual(refusals, [])
        self.assertEqual(len(cards), 26)
        self.assertEqual(sum(c['totalMarks'] for c in cards), 280)
        deck = json.load(open(os.path.join(ROOT, 'scripts/markbank/authored/jc-graphics.json')))
        self.assertEqual([c for c in deck if c['year'] == 2024], sorted(cards, key=lambda c: c['id']))

    def test_2022_census_is_the_paper_checked_by_eye(self):
        keys, texts, papers, total = census_jc_graphics('jc-graphics', 2022, 'common')
        self.assertEqual(total, 280)
        self.assertEqual(len(keys), 33)
        self.assertEqual(sorted(r for q, l, r in keys if (q, l) == (2, 'b')), ['i', 'ii', 'iii'])
        self.assertEqual(sorted(r for q, l, r in keys if (q, l) == (3, 'e')), ['i', 'ii', 'iii', 'iv'])
        self.assertEqual(sorted(r for q, l, r in keys if (q, l) == (6, 'd')), ['i', 'ii'])
        self.assertTrue(all(texts[k].strip() for k in keys))
        self.assertTrue(papers[0].endswith('2022-cl-paper.pdf'))

    def test_2022_build_matches_the_authored_deck(self):
        _, cards, refusals = C.build(2022)
        self.assertEqual(refusals, [])
        self.assertEqual(len(cards), 25)
        self.assertEqual(sum(c['totalMarks'] for c in cards), 280)
        deck = json.load(open(os.path.join(ROOT, 'scripts/markbank/authored/jc-graphics.json')))
        self.assertEqual([c for c in deck if c['year'] == 2022], sorted(cards, key=lambda c: c['id']))

    def test_2023_census_is_the_paper_checked_by_eye(self):
        keys, texts, papers, total = census_jc_graphics('jc-graphics', 2023, 'common')
        self.assertEqual(total, 280)
        self.assertEqual(len(keys), 28)
        self.assertEqual(sorted(r for q, l, r in keys if (q, l) == (1, 'b')), ['i', 'ii'])
        self.assertEqual(sorted(r for q, l, r in keys if (q, l) == (3, 'd')), ['i', 'ii', 'iii', 'iv'])
        self.assertEqual(sorted(r for q, l, r in keys if (q, l) == (5, 'd')), ['i', 'ii'])
        # The 2023 paper sets "tti" as one ligature glyph ("sitting"); it is read as the three letters.
        self.assertIn('sitting', texts[(1, 'd', None)])
        self.assertTrue(all(texts[k].strip() for k in keys))
        self.assertTrue(papers[0].endswith('2023-cl-paper.pdf'))

    def test_2023_build_matches_the_authored_deck(self):
        _, cards, refusals = C.build(2023)
        self.assertEqual(refusals, [])
        self.assertEqual(len(cards), 22)
        self.assertEqual(sum(c['totalMarks'] for c in cards), 280)
        deck = json.load(open(os.path.join(ROOT, 'scripts/markbank/authored/jc-graphics.json')))
        self.assertEqual([c for c in deck if c['year'] == 2023], sorted(cards, key=lambda c: c['id']))

    def test_a_tick_the_picture_does_not_name_is_refused(self):
        sit = json.load(open(os.path.join(C.SITTINGS, '2025.json')))
        for tamper in ('says', 'alt'):
            bad = copy.deepcopy(sit)
            card = next(c for c in bad['cards'] if c['q'] == 1 and c['parts'] == ['b-iii'])
            if tamper == 'says':
                card['tick']['says'] = 'False'
            else:
                card['answerPicture']['alt'] = card['answerPicture']['alt'].replace(': True.', ': False.')
            with tempfile.TemporaryDirectory() as tmp:
                with open(os.path.join(tmp, '2025.json'), 'w') as f:
                    json.dump(bad, f)
                saved, C.SITTINGS = C.SITTINGS, tmp
                try:
                    _, _, refusals = C.build(2025)
                finally:
                    C.SITTINGS = saved
            self.assertTrue(refusals, tamper)

    def test_a_mark_or_a_word_not_printed_is_refused(self):
        sit = json.load(open(os.path.join(C.SITTINGS, '2026.json')))
        for tamper in ('marks', 'words'):
            bad = copy.deepcopy(sit)
            card = next(c for c in bad['cards'] if c['q'] == 2 and c['parts'] == ['c'])
            if tamper == 'marks':
                card['rows'][0]['marks'] += 1
            else:
                card['text'][0] += ' Draw it twice.'
            with tempfile.TemporaryDirectory() as tmp:
                with open(os.path.join(tmp, '2026.json'), 'w') as f:
                    json.dump(bad, f)
                saved, C.SITTINGS = C.SITTINGS, tmp
                try:
                    _, _, refusals = C.build(2026)
                finally:
                    C.SITTINGS = saved
            self.assertTrue(refusals, tamper)


if __name__ == '__main__':
    unittest.main()

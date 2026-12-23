"""Junior Cycle Engineering: the census walker in paper_census.py and the cards script's refusals."""
import copy
import json
import os
import tempfile
import unittest

import jc_engineering_cards as C
from paper_census import census_jc_engineering

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))


def build_tampered(year, tamper):
    sit = json.load(open(os.path.join(C.SITTINGS, f'{year}.json')))
    bad = copy.deepcopy(sit)
    tamper(bad)
    with tempfile.TemporaryDirectory() as tmp:
        with open(os.path.join(tmp, f'{year}.json'), 'w') as f:
            json.dump(bad, f)
        saved, C.SITTINGS = C.SITTINGS, tmp
        try:
            return C.build(year)[2]
        finally:
            C.SITTINGS = saved


def card(sit, q, parts):
    return next(c for c in sit['cards'] if c['q'] == q and c['parts'] == parts)


class JcEngineeringCensusTest(unittest.TestCase):
    def test_2026_census_is_the_paper_checked_by_eye(self):
        keys, texts, papers, total = census_jc_engineering('jc-engineering', 2026, 'common')
        self.assertEqual(total, 120)
        self.assertEqual(len(keys), 59)
        self.assertEqual(sorted({q for q, _, _ in keys}), [1, 2, 3, 4])
        self.assertEqual(sorted(r for q, l, r in keys if (q, l) == (2, 'e')), ['i', 'ii', 'iii', 'iv', 'v'])
        self.assertEqual(sorted(r or '' for q, l, r in keys if (q, l) == (3, 'f')), [''])
        self.assertTrue(all(texts[k].strip() for k in keys))
        self.assertTrue(papers[0].endswith('2026-cl-paper.pdf'))

    def test_2026_build_matches_the_authored_deck(self):
        _, cards, refusals = C.build(2026)
        self.assertEqual(refusals, [])
        self.assertEqual(len(cards), 57)
        self.assertEqual(sum(c['totalMarks'] for c in cards), 120)
        deck = json.load(open(os.path.join(ROOT, 'scripts/markbank/authored/jc-engineering.json')))
        self.assertEqual([c for c in deck if c['year'] == 2026], sorted(cards, key=lambda c: c['id']))

    # 2026 Q1(b)(i) and Q1(e)(i): the options print in one row and the scheme rings one of them.
    def test_a_ring_the_scheme_does_not_print_is_refused(self):
        def says(sit):
            card(sit, 1, ['b-i', 'b-ii'])['tick']['says'] = ['Acrylic']
        def answer(sit):
            card(sit, 1, ['e-i'])['rows'][0]['verbatim'] = '5.0 mm'
        for tamper in (says, answer):
            self.assertTrue(build_tampered(2026, tamper), tamper.__name__)

    # 2026 Q2(f)(i) and (iv): two ticked boxes on one scheme page, read as two grids.
    def test_two_ticked_boxes_on_one_page_are_read_apart(self):
        def swapped(sit):
            card(sit, 2, ['f-i'])['tick']['grid'] = '11b'
        self.assertTrue(build_tampered(2026, swapped))

    def test_a_table_is_its_printed_rows_and_heads(self):
        def row_moved(sit):
            text = card(sit, 4, ['b-iii'])['text']
            text.insert(1, text.pop())
        def head(sit):  # the grid, the rings and the picture's description agree on a head the paper never prints
            g = sit['tickGrids']['17']
            g['cols'] = {'Outlet' if k == 'Output' else k: v for k, v in g['cols'].items()}
            c = card(sit, 4, ['b-iii'])
            c['tick']['says'] = ['Outlet' if s == 'Output' else s for s in c['tick']['says']]
            c['answerPicture']['alt'] = c['answerPicture']['alt'].replace(': Output.', ': Outlet.')
        def alt(sit):
            c = card(sit, 4, ['b-iii'])
            c['answerPicture']['alt'] = c['answerPicture']['alt'].replace('headlight: Output.', 'headlight: Input.')
        self.assertEqual([r.split(': ', 1)[1] for r in build_tampered(2026, row_moved)],
                         ["a tick table's rows must be the question's last lines, one row each"])
        self.assertIn('column head not in the paper: Outlet', [r.split(': ', 1)[1] for r in build_tampered(2026, head)])
        self.assertTrue(build_tampered(2026, alt))
        # Each row names the answer the scheme rings or writes against its line (desk, 17 Dec 2026): an answer the
        # scheme does not give is refused, whichever table form.
        def ringed(sit):
            card(sit, 4, ['b-iii'])['rows'][0]['verbatim'] = 'Front headlight — Input'
        def written(sit):
            rows = card(sit, 3, ['a'])['rows']
            rows[0]['verbatim'], rows[2]['verbatim'] = (rows[0]['verbatim'].replace('Sensor', 'LED'),
                                                        rows[2]['verbatim'].replace('LED', 'Sensor'))
        for tamper in (ringed, written):
            self.assertTrue(any('the table rows answer' in r for r in build_tampered(2026, tamper)), tamper.__name__)
        _, cards, _ = C.build(2026)
        table = next(c for c in cards if c['id'].endswith('q4-b-iii'))
        self.assertEqual(table['partChoices'], [{'part': str(i), 'options': ['Input', 'Output']} for i in (1, 2, 3)])
        self.assertEqual(table['questionText'].split('\n')[:3], ['Front headlight', 'Input', 'Output'])
        self.assertEqual([r['verbatim'] for r in table['rows']],
                         ['Front headlight — Output', 'Push-button ignition — Input', 'Anti-theft alarm — Output'])
        terms = next(c for c in cards if c['id'].endswith('q3-a'))
        self.assertEqual([r['verbatim'].split(' — ')[1] for r in terms['rows']], ['Sensor', 'SD Card', 'LED', 'Visual Display Unit'])
        self.assertEqual([p['options'] for p in terms['partChoices']], [['LED', 'Sensor', 'Visual Display Unit', 'SD Card']] * 4)

    # 2026 Q3(a): the scheme writes a term against each description; the words are read from its table.
    def test_a_word_the_scheme_does_not_write_is_refused(self):
        def says(sit):
            card(sit, 3, ['a'])['tick']['says'] = ['Sensor', 'LED', 'SD Card', 'Visual Display Unit']
        self.assertTrue(build_tampered(2026, says))

    def test_a_mark_a_word_or_a_part_not_printed_is_refused(self):
        def marks(sit):
            card(sit, 2, ['e-v'])['rows'][0]['marks'] += 1
        def words(sit):
            card(sit, 2, ['e-v'])['text'][0] += ' Draw it twice.'
        def part(sit):
            card(sit, 3, ['f'])['parts'] = ['f-i']
        def dropped(sit):
            sit['cards'] = [c for c in sit['cards'] if c['parts'] != ['g-ii'] or c['q'] != 3]
        for tamper in (marks, words, part, dropped):
            self.assertTrue(build_tampered(2026, tamper), tamper.__name__)

    def test_2025_census_is_the_paper_checked_by_eye(self):
        keys, texts, papers, total = census_jc_engineering('jc-engineering', 2025, 'common')
        self.assertEqual(total, 120)
        self.assertEqual(len(keys), 53)
        self.assertEqual(sorted({q for q, _, _ in keys}), [1, 2, 3, 4])
        self.assertEqual(sorted(r or '' for q, l, r in keys if (q, l) == (3, 'g')), ['i', 'ii', 'iii', 'iv'])
        self.assertTrue(all(texts[k].strip() for k in keys))
        self.assertTrue(papers[0].endswith('2025-cl-paper.pdf'))

    # 2022-2024 set the romans in plain type, not bold: before the reader knew, it read 2024 as 34 parts.
    def test_2024_census_is_the_paper_checked_by_eye(self):
        keys, texts, papers, total = census_jc_engineering('jc-engineering', 2024, 'common')
        self.assertEqual(total, 120)
        self.assertEqual(len(keys), 52)
        self.assertEqual([sum(1 for k in keys if k[0] == q) for q in (1, 2, 3, 4)], [13, 14, 13, 12])
        for q, letter in ((1, 'e'), (2, 'c'), (3, 'a'), (3, 'b'), (4, 'c')):
            self.assertEqual(sorted(r for k, l, r in keys if (k, l) == (q, letter)), ['i', 'ii', 'iii', 'iv'])
        self.assertEqual([r for k, l, r in keys if (k, l) == (2, 'a')], [None])
        self.assertTrue(all(texts[k].strip() for k in keys))
        self.assertTrue(papers[0].endswith('2024-cl-paper.pdf'))

    def test_2025_build_matches_the_authored_deck(self):
        _, cards, refusals = C.build(2025)
        self.assertEqual(refusals, [])
        self.assertEqual(len(cards), 51)
        self.assertEqual([sum(c['totalMarks'] for c in cards if c['section'] == f'Q{q}') for q in (1, 2, 3, 4)],
                         [29, 29, 35, 27])
        deck = json.load(open(os.path.join(ROOT, 'scripts/markbank/authored/jc-engineering.json')))
        self.assertEqual([c for c in deck if c['year'] == 2025], sorted(cards, key=lambda c: c['id']))
        joined = next(c for c in cards if c['id'].endswith('q2-e-i-ii'))
        self.assertEqual(joined['partChoices'][0], {'part': 'e-i', 'options': ['Acrylic', 'Polyethylene', 'Bakelite']})
        terms = next(c for c in cards if c['id'].endswith('2025-cl-q3-a'))
        self.assertEqual([r['verbatim'].split(' — ')[1] for r in terms['rows']],
                         ['Transparency', 'Hardness', 'Elasticity', 'Toughness'])

    # 2025: the answer a tick, a ring or a written word names is read from the scheme page; a moved one is refused.
    # Q2(e)(i) is a tick on a joined card that also holds (ii), so its options come as part choices.
    def test_2025_an_answer_the_scheme_does_not_mark_is_refused(self):
        def tick(sit):
            card(sit, 1, ['c-iii'])['tick']['says'] = ['tick', None, None]
        def joined(sit):
            card(sit, 2, ['e-i', 'e-ii'])['tick']['says'] = [None, None, 'tick']
        def ring(sit):
            card(sit, 3, ['c-i'])['tick']['says'] = ['Lead']
        def words(sit):
            card(sit, 3, ['a'])['tick']['says'] = ['Hardness', 'Transparency', 'Elasticity', 'Toughness']
        for tamper in (tick, joined, ring, words):
            self.assertTrue(build_tampered(2025, tamper), tamper.__name__)

    # 2025 pages 6 and 13 print captions left of the usual picture column: the sitting names where it starts.
    def test_2025_captions_left_of_the_usual_column_are_read(self):
        def no_column(sit):
            del sit['columnX']
        self.assertTrue(any('not in the paper' in r for r in build_tampered(2025, no_column)))

    def test_2024_build_matches_the_authored_deck(self):
        _, cards, refusals = C.build(2024)
        self.assertEqual(refusals, [])
        self.assertEqual(len(cards), 48)
        self.assertEqual([sum(c['totalMarks'] for c in cards if c['section'] == f'Q{q}') for q in (1, 2, 3, 4)],
                         [29, 32, 31, 28])
        deck = json.load(open(os.path.join(ROOT, 'scripts/markbank/authored/jc-engineering.json')))
        self.assertEqual([c for c in deck if c['year'] == 2024], sorted(cards, key=lambda c: c['id']))
        hawk = next(c for c in cards if c['id'].endswith('2024-cl-q2-a'))
        self.assertEqual([r['verbatim'].split(' — ')[1] for r in hawk['rows']], ['Input', 'Output', 'Process'])
        energy = next(c for c in cards if c['id'].endswith('2024-cl-q4-a-i'))
        self.assertEqual([r['verbatim'].split(' — ')[1] for r in energy['rows']],
                         ['1) Wind Turbines', '3) Solar Panels', '2) Battery operated devices'])

    # 2024 Q2(a) and Q4(a)(i): the answer each row names is the word the scheme writes in its cell; a swapped one is refused.
    def test_2024_a_word_the_scheme_does_not_write_is_refused(self):
        def hawk(sit):
            card(sit, 2, ['a'])['tick']['says'] = ['Input', 'Process', 'Output']
        def energy(sit):
            card(sit, 4, ['a-i'])['tick']['says'] = ['1) Wind Turbines', '2) Battery operated devices', '3) Solar Panels']
        for tamper in (hawk, energy):
            self.assertTrue(build_tampered(2024, tamper), tamper.__name__)


    # 2023 sets Q3(c)'s romans on the same line as the ask beside them, (iii) and (iv) after (i) and (ii): before the
    # reader split those lines it read 2023 as 50 parts. The same rule finds 2022 Q3(e)(ii) and (iii).
    def test_2023_census_is_the_paper_checked_by_eye(self):
        keys, texts, papers, total = census_jc_engineering('jc-engineering', 2023, 'common')
        self.assertEqual(total, 120)
        self.assertEqual(len(keys), 55)
        self.assertEqual([sum(1 for k in keys if k[0] == q) for q in (1, 2, 3, 4)], [12, 15, 10, 18])
        self.assertEqual(sorted(r for k, l, r in keys if (k, l) == (3, 'c')), ['i', 'ii', 'iii', 'iv', 'v', 'vi'])
        self.assertTrue(all(texts[k].strip() for k in keys))
        self.assertTrue(papers[0].endswith('2023-cl-paper.pdf'))
        keys, _, _, total = census_jc_engineering('jc-engineering', 2022, 'common')
        self.assertEqual((len(keys), total), (46, 120))
        self.assertEqual(sorted(r for k, l, r in keys if (k, l) == (3, 'e')), ['i', 'ii', 'iii'])

    def test_2023_build_matches_the_authored_deck(self):
        _, cards, refusals = C.build(2023)
        self.assertEqual(refusals, [])
        self.assertEqual(len(cards), 51)
        self.assertEqual([sum(c['totalMarks'] for c in cards if c['section'] == f'Q{q}') for q in (1, 2, 3, 4)],
                         [30, 35, 25, 30])
        deck = json.load(open(os.path.join(ROOT, 'scripts/markbank/authored/jc-engineering.json')))
        self.assertEqual([c for c in deck if c['year'] == 2023], sorted(cards, key=lambda c: c['id']))
        terms = next(c for c in cards if c['id'].endswith('2023-cl-q3-a'))
        self.assertEqual([r['verbatim'].split(' — ')[1] for r in terms['rows']],
                         ['Hybrid vehicle', 'Cargo', 'Carbon footprint', 'Solar power'])

    # 2023's scheme ticks in blue (0, 102, 255), not black: the reader takes a pixel dark in any channel, so a moved
    # tick, a moved ring or a swapped word is refused there as on the black-ticked years.
    def test_2023_an_answer_the_scheme_does_not_mark_is_refused(self):
        def tick(sit):
            card(sit, 1, ['e-i'])['tick']['says'] = ['tick', None, None]
        def joined(sit):
            card(sit, 4, ['e-iii', 'e-iv'])['tick']['says'] = [None, 'tick', None]
        def ring(sit):
            card(sit, 4, ['d-iii'])['tick']['says'] = ['Copper and tin']
        def words(sit):
            card(sit, 3, ['a'])['tick']['says'] = ['Cargo', 'Hybrid vehicle', 'Carbon footprint', 'Solar power']
        for tamper in (tick, joined, ring, words):
            self.assertTrue(build_tampered(2023, tamper), tamper.__name__)

    # 2022: four questions, every part answered; Q2(e) prints five numerals, the most of any part.
    def test_2022_census_is_the_paper_checked_by_eye(self):
        keys, texts, papers, total = census_jc_engineering('jc-engineering', 2022, 'common')
        self.assertEqual((len(keys), total), (46, 120))
        self.assertEqual([sum(1 for k in keys if k[0] == q) for q in (1, 2, 3, 4)], [9, 16, 12, 9])
        self.assertEqual(sorted(r for k, l, r in keys if (k, l) == (2, 'e')), ['i', 'ii', 'iii', 'iv', 'v'])
        self.assertTrue(all(texts[k].strip() for k in keys))
        self.assertTrue(papers[0].endswith('2022-cl-paper.pdf'))

    def test_2022_build_matches_the_authored_deck(self):
        _, cards, refusals = C.build(2022)
        self.assertEqual(refusals, [])
        self.assertEqual(len(cards), 45)
        self.assertEqual([sum(c['totalMarks'] for c in cards if c['section'] == f'Q{q}') for q in (1, 2, 3, 4)],
                         [25, 32, 37, 26])
        deck = json.load(open(os.path.join(ROOT, 'scripts/markbank/authored/jc-engineering.json')))
        self.assertEqual([c for c in deck if c['year'] == 2022], sorted(cards, key=lambda c: c['id']))
        parts = next(c for c in cards if c['id'].endswith('2022-cl-q3-e-i'))
        self.assertEqual([r['verbatim'].split(' — ')[1] for r in parts['rows']], ['6', '1', '2', '4', '3', '5'])
        terms = next(c for c in cards if c['id'].endswith('2022-cl-q4-a'))
        self.assertEqual([r['verbatim'].split(' — ')[1] for r in terms['rows']], ['Lamination', 'Bearing', 'Washer'])

    # 2022: a moved ring or a swapped number or word is refused, as on the other years.
    def test_2022_an_answer_the_scheme_does_not_mark_is_refused(self):
        def ring(sit):
            card(sit, 2, ['c-i'])['tick']['says'] = ['Lead']
        def metal(sit):
            card(sit, 2, ['d-i'])['tick']['says'] = ['Ferrous metal']
        def numbers(sit):
            card(sit, 3, ['e-i'])['tick']['says'] = ['1', '6', '2', '4', '3', '5']
        def words(sit):
            card(sit, 4, ['a'])['tick']['says'] = ['Bearing', 'Lamination', 'Washer']
        for tamper in (ring, metal, numbers, words):
            self.assertTrue(build_tampered(2022, tamper), tamper.__name__)

if __name__ == '__main__':
    unittest.main()

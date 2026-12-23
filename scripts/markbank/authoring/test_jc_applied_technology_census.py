"""Junior Cycle Applied Technology: the census walker in paper_census.py and the cards script's refusals."""
import copy
import json
import os
import tempfile
import unittest

import jc_applied_technology_cards as C
from paper_census import census_jc_applied_technology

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


class JcAppliedTechnologyCensusTest(unittest.TestCase):
    def test_2026_census_is_the_paper_checked_by_eye(self):
        keys, texts, papers, total = census_jc_applied_technology('jc-applied-technology', 2026, 'common')
        self.assertEqual(total, 120)
        self.assertEqual(len(keys), 53)
        self.assertEqual([sum(1 for k in keys if k[0] == q) for q in (1, 2, 3, 4)], [16, 17, 11, 9])
        self.assertEqual(sorted(r for q, l, r in keys if (q, l) == (2, 'b')), ['i', 'ii', 'iii', 'iv', 'v', 'vi'])
        self.assertTrue(papers[0].endswith('2026-cl-paper.pdf'))

    def test_2026_build_matches_the_authored_deck(self):
        _, cards, refusals = C.build(2026)
        self.assertEqual(refusals, [])
        self.assertEqual(len(cards), 51)
        self.assertEqual([sum(c['totalMarks'] for c in cards if c['section'] == f'Q{q}') for q in (1, 2, 3, 4)],
                         [39, 37, 24, 20])
        deck = json.load(open(os.path.join(ROOT, 'scripts/markbank/authored/jc-applied-technology.json')))
        self.assertEqual([c for c in deck if c['year'] == 2026], sorted(cards, key=lambda c: c['id']))

    # 2026 Q1(a)(ii): the scheme ticks True or False against each statement; the reader counts the red ink per box.
    def test_a_tick_the_scheme_does_not_make_is_refused(self):
        def says(sit):
            card(sit, 1, ['a-ii'])['tick']['says'] = ['True', 'True', 'False']
        self.assertTrue(build_tampered(2026, says))

    # Pages 6, 11, 13, 17 and 18 print picture labels beside the question: the sitting names where the column starts.
    def test_labels_left_of_the_question_column_are_read(self):
        def no_column(sit):
            del sit['columnX']
        self.assertTrue(any('not in the paper' in r for r in build_tampered(2026, no_column)))

    # 2026 Q4(b)(i) names the parts A and B of its picture: each meaning comes from the scheme.
    def test_a_label_meaning_the_scheme_does_not_give_is_refused(self):
        def meaning(sit):
            card(sit, 4, ['b-i'])['labels']['labelKey'][0]['meaning'] = 'Sprocket'
        self.assertTrue(any('label meaning' in r for r in build_tampered(2026, meaning)))

    def test_a_mark_a_word_a_part_or_a_placeholder_topic_is_refused(self):
        def marks(sit):
            card(sit, 2, ['b-iii'])['rows'][0]['marks'] += 1
        def words(sit):
            card(sit, 2, ['b-iii'])['text'][0] += ' Draw it twice.'
        def part(sit):
            card(sit, 3, ['b-i', 'b-ii'])['parts'] = ['b-i']
        def dropped(sit):
            sit['cards'] = [c for c in sit['cards'] if c['parts'] != ['c-v'] or c['q'] != 3]
        def placeholder(sit):
            card(sit, 4, ['a-i'])['topic'] = 'jc-applied-technology-0-0'
        for tamper in (marks, words, part, dropped, placeholder):
            self.assertTrue(build_tampered(2026, tamper), tamper.__name__)

    def test_2025_census_is_the_paper_checked_by_eye(self):
        keys, texts, papers, total = census_jc_applied_technology('jc-applied-technology', 2025, 'common')
        self.assertEqual(total, 120)
        self.assertEqual(len(keys), 45)
        self.assertEqual([sum(1 for k in keys if k[0] == q) for q in (1, 2, 3)], [15, 19, 11])
        self.assertEqual(sorted(r for q, l, r in keys if (q, l) == (2, 'c')), ['i', 'ii', 'iii', 'iv', 'v'])
        self.assertTrue(papers[0].endswith('2025-cl-paper.pdf'))

    def test_2025_build_matches_the_authored_deck(self):
        _, cards, refusals = C.build(2025)
        self.assertEqual(refusals, [])
        self.assertEqual(len(cards), 45)
        self.assertEqual([sum(c['totalMarks'] for c in cards if c['section'] == f'Q{q}') for q in (1, 2, 3)],
                         [44, 49, 27])
        deck = json.load(open(os.path.join(ROOT, 'scripts/markbank/authored/jc-applied-technology.json')))
        self.assertEqual([c for c in deck if c['year'] == 2025], sorted(cards, key=lambda c: c['id']))

    # 2025 Q2(c)(i): the scheme ticks DPDT of the three printed switches.
    def test_a_choice_the_scheme_does_not_tick_is_refused(self):
        def says(sit):
            card(sit, 2, ['c-i'])['tick']['says'] = ['Tick', None, None]
        self.assertTrue(build_tampered(2025, says))

    # A blank of a fill-in table names the paper's column heading, then the scheme's answer (desk, 22 Dec 2026):
    # 2026 Q1(d)(ii)'s "Band 3 — RED". A heading the paper does not print, or a whole table row, is refused.
    def test_a_blank_names_a_printed_heading_and_the_schemes_answer(self):
        def heading(sit):
            card(sit, 1, ['d-ii'])['rows'][0]['verbatim'] = 'Colour 3 — RED'
        def whole_row(sit):
            card(sit, 1, ['d-ii'])['rows'][0]['verbatim'] = 'Red Red RED'
        for tamper in (heading, whole_row):
            self.assertTrue(any('column heading' in r for r in build_tampered(2026, tamper)), tamper.__name__)


    def test_2024_census_is_the_paper_checked_by_eye(self):
        keys, texts, papers, total = census_jc_applied_technology('jc-applied-technology', 2024, 'common')
        self.assertEqual(total, 120)
        self.assertEqual(len(keys), 42)
        self.assertEqual([sum(1 for k in keys if k[0] == q) for q in (1, 2, 3, 4)], [16, 10, 8, 8])
        self.assertEqual(sorted(r for q, l, r in keys if (q, l) == (2, 'b')), ['i', 'ii', 'iii', 'iv'])
        self.assertTrue(papers[0].endswith('2024-cl-paper.pdf'))

    def test_2024_build_matches_the_authored_deck(self):
        _, cards, refusals = C.build(2024)
        self.assertEqual(refusals, [])
        self.assertEqual(len(cards), 42)
        self.assertEqual([sum(c['totalMarks'] for c in cards if c['section'] == f'Q{q}') for q in (1, 2, 3, 4)],
                         [45, 30, 22, 23])
        deck = json.load(open(os.path.join(ROOT, 'scripts/markbank/authored/jc-applied-technology.json')))
        self.assertEqual([c for c in deck if c['year'] == 2024], sorted(cards, key=lambda c: c['id']))

    # 2024 pages 4 and 8 set a picture's caption ("Level crossing barrier", "Grooves") level with the ask's lines,
    # further left than the usual column: without the sitting's column the stem reads as not in the paper.
    def test_2024_captions_level_with_the_ask_are_split_off(self):
        def no_column(sit):
            sit['columnX'] = {}
        refused = build_tampered(2024, no_column)
        self.assertTrue(any('q1-b-i' in r and 'not in the paper' in r for r in refused))
        self.assertTrue(any('q1-g-ii' in r and 'not in the paper' in r for r in refused))

    # 2024 Q1(g)(i): the scheme ticks Deciduous or Evergreen against each tree.
    def test_2024_a_tree_the_scheme_does_not_tick_is_refused(self):
        def says(sit):
            card(sit, 1, ['g-i'])['tick']['says'][0] = 'Evergreen'
        self.assertTrue(build_tampered(2024, says))

    def test_2023_census_is_the_paper_checked_by_eye(self):
        keys, texts, papers, total = census_jc_applied_technology('jc-applied-technology', 2023, 'common')
        self.assertEqual(total, 120)
        self.assertEqual(len(keys), 44)
        self.assertEqual([sum(1 for k in keys if k[0] == q) for q in (1, 2, 3)], [19, 16, 9])
        self.assertEqual(sorted(r for q, l, r in keys if (q, l) == (1, 'd')), ['i', 'ii', 'iii', 'iv', 'v'])
        self.assertTrue(papers[0].endswith('2023-cl-paper.pdf'))

    def test_2023_build_matches_the_authored_deck(self):
        _, cards, refusals = C.build(2023)
        self.assertEqual(refusals, [])
        self.assertEqual(len(cards), 42)
        self.assertEqual([sum(c['totalMarks'] for c in cards if c['section'] == f'Q{q}') for q in (1, 2, 3)],
                         [45, 45, 30])
        deck = json.load(open(os.path.join(ROOT, 'scripts/markbank/authored/jc-applied-technology.json')))
        self.assertEqual([c for c in deck if c['year'] == 2023], sorted(cards, key=lambda c: c['id']))

    # 2023 pages 11 and 15 set a picture's label ("Development", "Parallel linkage") level with the ask's lines: without
    # the sitting's column the ask reads as not in the paper.
    def test_2023_labels_level_with_the_ask_are_split_off(self):
        def no_column(sit):
            sit['columnX'] = {}
        refused = build_tampered(2023, no_column)
        self.assertTrue(any('q2-d-i' in r and 'not in the paper' in r for r in refused))
        self.assertTrue(any('q3-b-i' in r and 'not in the paper' in r for r in refused))

    # 2023 Q1(d)(ii): the scheme ticks the Long Leg as the anode.
    def test_2023_a_leg_the_scheme_does_not_tick_is_refused(self):
        def says(sit):
            card(sit, 1, ['d-ii'])['tick']['says'][0] = 'Short Leg'
        self.assertTrue(any('q1-d-ii' in r for r in build_tampered(2023, says)))

    # 2023 Q3(b)(i): the scheme prints "correctly named function linked to example" with no "Function:" before it.
    def test_2023_a_heading_the_scheme_does_not_print_is_refused(self):
        def heading(sit):
            card(sit, 3, ['b-i'])['rows'][1]['verbatim'] = 'Function: correctly named function linked to example'
        self.assertTrue(any('q3-b-i' in r and 'not in the scheme' in r for r in build_tampered(2023, heading)))

    # 2022 prints Q2(e)'s letter in plain type (page 11): the reader takes a plain letter at the margin when it is the next
    # letter of its question, so Q2 runs (a) to (h).
    def test_2022_census_is_the_paper_checked_by_eye(self):
        keys, texts, papers, total = census_jc_applied_technology('jc-applied-technology', 2022, 'common')
        self.assertEqual(total, 120)
        self.assertEqual(len(keys), 45)
        self.assertEqual([sum(1 for k in keys if k[0] == q) for q in (1, 2, 3)], [10, 22, 13])
        self.assertEqual(sorted({l for q, l, r in keys if q == 2}), list('abcdefgh'))
        self.assertEqual(sorted(r for q, l, r in keys if (q, l) == (2, 'e')), ['i', 'ii', 'iii', 'iv'])
        self.assertTrue(papers[0].endswith('2022-cl-paper.pdf'))

    def test_2022_build_matches_the_authored_deck(self):
        _, cards, refusals = C.build(2022)
        self.assertEqual(refusals, [])
        self.assertEqual(len(cards), 29)
        self.assertEqual([sum(c['totalMarks'] for c in cards if c['section'] == f'Q{q}') for q in (1, 2, 3)],
                         [33, 57, 30])
        deck = json.load(open(os.path.join(ROOT, 'scripts/markbank/authored/jc-applied-technology.json')))
        self.assertEqual([c for c in deck if c['year'] == 2022], sorted(cards, key=lambda c: c['id']))

    # 2022 pages 8, 10 and 14 set a picture's labels level with the ask's lines: without the sitting's column the ask
    # reads as not in the paper.
    def test_2022_labels_level_with_the_ask_are_split_off(self):
        def no_column(sit):
            sit['columnX'] = {}
        refused = build_tampered(2022, no_column)
        for part in ('q2-b-i', 'q2-d-i-ii', 'q2-h-i'):
            self.assertTrue(any(part in r and 'not in the paper' in r for r in refused), part)

    # 2022 Q1(a)(i): the scheme ticks True, False, False, True.
    def test_2022_a_statement_the_scheme_does_not_tick_is_refused(self):
        def says(sit):
            card(sit, 1, ['a-i'])['tick']['says'][1] = 'True'
        self.assertTrue(any('q1-a-i' in r for r in build_tampered(2022, says)))

    # 2022 Q2(c): the rings add to 7, the page's box to 8. The card takes the box, and the box totals make Q2's 57: a
    # card that took the rings would leave the question a mark short.
    def test_2022_a_page_whose_rings_miss_its_box_takes_the_box(self):
        def rings(sit):
            card(sit, 2, ['c-i', 'c-ii', 'c-iii'])['rows'][0]['marks'] = 7
        self.assertIn('Q2: cards total 56, scheme 57', build_tampered(2022, rings))

    # 2022 Q2(b)(i) names Logic Gates A, B and C: a heading the paper does not print is refused.
    def test_2022_a_blank_names_the_printed_gate(self):
        def heading(sit):
            card(sit, 2, ['b-i'])['rows'][0]['verbatim'] = 'Gate Z — OR'
        self.assertTrue(any('q2-b-i' in r and 'column heading' in r for r in build_tampered(2022, heading)))

if __name__ == '__main__':
    unittest.main()

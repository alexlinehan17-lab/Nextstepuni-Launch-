"""Junior Cycle Wood Technology: the census walker in paper_census.py and the cards script's refusals."""
import copy
import json
import os
import tempfile
import unittest

import jc_wood_technology_cards as C
from paper_census import census_jc_wood_technology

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


class JcWoodTechnologyCensusTest(unittest.TestCase):
    def test_2026_census_is_the_paper_checked_by_eye(self):
        keys, texts, papers, total = census_jc_wood_technology('jc-wood-technology', 2026, 'common')
        self.assertEqual(total, 120)
        self.assertEqual(len(keys), 36)
        self.assertEqual(sorted({q for q, _, _ in keys}), [1, 2, 3, 4])
        self.assertEqual(sorted(r for q, l, r in keys if (q, l) == (4, 'd')), ['i', 'ii', 'iii', 'iv'])
        self.assertTrue(all(texts[k].strip() for k in keys))
        self.assertTrue(papers[0].endswith('2026-cl-paper.pdf'))

    def test_2026_build_matches_the_authored_deck(self):
        _, cards, refusals = C.build(2026)
        self.assertEqual(refusals, [])
        self.assertEqual(len(cards), 36)
        self.assertEqual(sum(c['totalMarks'] for c in cards), 120)
        deck = json.load(open(os.path.join(ROOT, 'scripts/markbank/authored/jc-wood-technology.json')))
        self.assertEqual([c for c in deck if c['year'] == 2026], sorted(cards, key=lambda c: c['id']))

    def test_2025_census_is_the_paper_checked_by_eye(self):
        keys, texts, papers, total = census_jc_wood_technology('jc-wood-technology', 2025, 'common')
        self.assertEqual(total, 120)
        self.assertEqual(len(keys), 35)
        self.assertEqual(sorted(r for q, l, r in keys if (q, l) == (4, 'd')), ['i', 'ii', 'iii'])
        self.assertTrue(all(texts[k].strip() for k in keys))
        self.assertTrue(papers[0].endswith('2025-cl-paper.pdf'))

    def test_2025_build_matches_the_authored_deck(self):
        _, cards, refusals = C.build(2025)
        self.assertEqual(refusals, [])
        self.assertEqual(len(cards), 35)
        self.assertEqual(sum(c['totalMarks'] for c in cards), 120)
        deck = json.load(open(os.path.join(ROOT, 'scripts/markbank/authored/jc-wood-technology.json')))
        self.assertEqual([c for c in deck if c['year'] == 2025], sorted(cards, key=lambda c: c['id']))

    # 2022 sets a roman's words at x 121, past the 2023-2026 ask column: the words on a marker's own row fix the column
    # its later lines are read at, so Q2(b)(i) to Q3(c)(iii) keep their asks.
    def test_2022_census_is_the_paper_checked_by_eye(self):
        keys, texts, papers, total = census_jc_wood_technology('jc-wood-technology', 2022, 'common')
        self.assertEqual(total, 120)
        self.assertEqual(len(keys), 32)
        self.assertEqual(sorted({q for q, _, _ in keys}), [1, 2, 3, 4])
        self.assertEqual(sorted(r for q, l, r in keys if (q, l) == (1, 'd')), ['i', 'ii', 'iii'])
        self.assertTrue(all(texts[k].strip() for k in keys))
        self.assertIn('Complete the elevation.', texts[(2, 'b', 'i')])
        self.assertIn('place in a leaf.', texts[(3, 'c', 'iii')])
        self.assertTrue(papers[0].endswith('2022-cl-paper.pdf'))

    def test_2022_build_matches_the_authored_deck(self):
        _, cards, refusals = C.build(2022)
        self.assertEqual(refusals, [])
        self.assertEqual(len(cards), 31)
        self.assertEqual(sum(c['totalMarks'] for c in cards), 120)
        deck = json.load(open(os.path.join(ROOT, 'scripts/markbank/authored/jc-wood-technology.json')))
        self.assertEqual([c for c in deck if c['year'] == 2022], sorted(cards, key=lambda c: c['id']))

    # 2022 Q1(c)(ii) asks the function of the saw's part A, which the scheme never names: its key says where the arrow
    # points, and is let through only as a listed unnamed letter on the part that asks about it.
    def test_an_unnamed_letter_is_let_through_only_where_listed(self):
        def unlisted(sit):
            card(sit, 1, ['c-ii'])['labels'].pop('unnamed')
        def not_asked(sit):
            card(sit, 1, ['c-ii'])['labels']['labelKey'][0]['askedInThisQuestion'] = False
        for tamper in (unlisted, not_asked):
            self.assertTrue(build_tampered(2022, tamper), tamper.__name__)

    def test_2023_census_is_the_paper_checked_by_eye(self):
        keys, texts, papers, total = census_jc_wood_technology('jc-wood-technology', 2023, 'common')
        self.assertEqual(total, 120)
        self.assertEqual(len(keys), 31)
        self.assertEqual(sorted({q for q, _, _ in keys}), [1, 2, 3, 4])
        self.assertEqual(sorted(r for q, l, r in keys if (q, l) == (3, 'c')), ['i', 'ii', 'iii', 'iv'])
        self.assertTrue(all(texts[k].strip() for k in keys))
        self.assertTrue(papers[0].endswith('2023-cl-paper.pdf'))

    def test_2023_build_matches_the_authored_deck(self):
        _, cards, refusals = C.build(2023)
        self.assertEqual(refusals, [])
        self.assertEqual(len(cards), 31)
        self.assertEqual(sum(c['totalMarks'] for c in cards), 120)
        deck = json.load(open(os.path.join(ROOT, 'scripts/markbank/authored/jc-wood-technology.json')))
        self.assertEqual([c for c in deck if c['year'] == 2023], sorted(cards, key=lambda c: c['id']))

    # 2023 scheme page 9 prints two ticked pictures, Q3(a)'s ticked box and Q3(c)(iv)'s table: each is read from its
    # own named grid, and Q3(a)'s ticked name is its first button with the reason after it.
    def test_two_ticked_pictures_on_one_page_are_read_apart(self):
        def choice(sit):
            card(sit, 3, ['a'])['tick']['says'] = [None, 'tick']
        def answer(sit):
            c = card(sit, 3, ['a'])
            c['rows'][0], c['rows'][1] = c['rows'][1], c['rows'][0]
        def table(sit):
            card(sit, 3, ['c-iv'])['tick']['says'][3] = 'True'
        for tamper in (choice, answer, table):
            self.assertTrue(build_tampered(2023, tamper), tamper.__name__)

    def test_2024_census_is_the_paper_checked_by_eye(self):
        keys, texts, papers, total = census_jc_wood_technology('jc-wood-technology', 2024, 'common')
        self.assertEqual(total, 120)
        self.assertEqual(len(keys), 31)
        self.assertEqual(sorted({q for q, _, _ in keys}), [1, 2, 3, 4, 5])
        self.assertEqual(sorted(r for q, l, r in keys if (q, l) == (5, 'a')), ['i', 'ii', 'iii'])
        self.assertTrue(all(texts[k].strip() for k in keys))
        self.assertTrue(papers[0].endswith('2024-cl-paper.pdf'))

    def test_2024_build_matches_the_authored_deck(self):
        _, cards, refusals = C.build(2024)
        self.assertEqual(refusals, [])
        self.assertEqual(len(cards), 30)  # Q3(d) and (e) on one card (desk, 16 Dec 2026)
        self.assertEqual(sum(c['totalMarks'] for c in cards), 120)
        deck = json.load(open(os.path.join(ROOT, 'scripts/markbank/authored/jc-wood-technology.json')))
        self.assertEqual([c for c in deck if c['year'] == 2024], sorted(cards, key=lambda c: c['id']))

    # 2024 Q5(a)(iii): the answer space's label "Defect name:" sits level with the ask's broken lines, so the paper is
    # also read without such labels; a word the paper does not print is still refused.
    def test_an_ask_broken_by_an_answer_label_is_read_but_not_widened(self):
        def words(sit):
            card(sit, 5, ['a-iii'])['text'][0] += ' Name it twice.'
        def label(sit):
            card(sit, 5, ['a-iii'])['text'][0] = 'Defect name: ' + card(sit, 5, ['a-iii'])['text'][0]
        for tamper in (words, label):
            self.assertTrue(build_tampered(2024, tamper), tamper.__name__)

    # 2025 Q2(a) and Q1(b): the scheme answers only in its picture, a tick in a box and letters against a list.
    def test_an_answer_the_scheme_gives_only_in_its_picture_is_read_from_it(self):
        def ticked(sit):
            card(sit, 2, ['a'])['answerPicture']['alt'] = 'The scheme ticks Broken edge. A: Waney edge.'
        def tick_label(sit):
            c = card(sit, 2, ['a'])
            c['answerPicture']['alt'] = 'The scheme ticks Waney edge. A: Broken edge.'
            c['labels']['labelKey'][0]['meaning'] = 'Broken edge'
        def letters(sit):
            c = card(sit, 1, ['b'])
            c['answerPicture']['alt'] = c['answerPicture']['alt'].replace('A: Seed. B: Radicle.', 'A: Radicle. B: Seed.')
            for k in c['labels']['labelKey']:
                k['meaning'] = {'A': 'Radicle', 'B': 'Seed'}.get(k['letter'], k['meaning'])
        for tamper in (ticked, tick_label, letters):
            self.assertTrue(build_tampered(2025, tamper), tamper.__name__)

    def test_a_tick_the_scheme_does_not_print_is_refused(self):
        def says(sit):
            card(sit, 2, ['d-i'])['tick']['says'][0] = 'True'
        def alt(sit):
            c = card(sit, 2, ['d-i'])
            c['answerPicture']['alt'] = c['answerPicture']['alt'].replace('plastic: False.', 'plastic: True.')
        for tamper in (says, alt):
            self.assertTrue(build_tampered(2026, tamper), tamper.__name__)

    def test_a_tick_table_is_its_printed_rows_and_heads(self):
        def row_moved(sit):
            text = card(sit, 2, ['d-i'])['text']
            text.insert(1, text.pop())
        def head(sit):  # the grid, the ticks and the picture's description agree on a head the paper never prints
            sit['tickGrids']['8']['cols'] = {'Untrue' if k == 'False' else k: v for k, v in sit['tickGrids']['8']['cols'].items()}
            c = card(sit, 2, ['d-i'])
            c['tick']['says'] = ['Untrue' if s == 'False' else s for s in c['tick']['says']]
            c['answerPicture']['alt'] = c['answerPicture']['alt'].replace(': False.', ': Untrue.')
            for r in c['rows']:
                r['verbatim'] = r['verbatim'].replace(' — False', ' — Untrue')
        self.assertEqual([r.split(': ', 1)[1] for r in build_tampered(2026, row_moved)],
                         ["a tick table's rows must be the question's last lines, each naming the column the scheme ticks"])
        self.assertEqual([r.split(': ', 1)[1] for r in build_tampered(2026, head)], ['column head not in the paper: Untrue'])
        sit, cards, refusals = C.build(2026)
        table = next(c for c in cards if c['id'].endswith('q2-d-i'))
        self.assertEqual(table['partChoices'], [{'part': str(i), 'options': ['True', 'False']} for i in (1, 2, 3)])
        self.assertEqual(table['questionText'].split('\n')[:3], ['Acrylic is a thermosetting plastic', 'True', 'False'])
        self.assertTrue(table['stem'].endswith('whether each of the following statements is true or false.'))

    # Refile batch 5 (desk, 23 Dec 2026): a tick the scheme prints only in its picture is named in the card's marking
    # rows ("Broad leaves — Hardwoods"; a ticked box's one row "Rotary cut"), read off the picture's own pixels, and
    # traces by woodTechnologyScheme.mjs. A row naming an option that is not among the part's printed choices, a row
    # naming the option the scheme does not tick, and a card of this kind without the scheme's picture are refused.
    def test_a_tick_answer_names_the_ticked_option_and_carries_the_schemes_picture(self):
        def table_unprinted(sit):  # a head neither printed nor ticked, though the picture's description is made to agree
            c = card(sit, 1, ['a-i'])
            c['rows'][1]['verbatim'] = 'Broad leaves — Untrue'
            c['answerPicture']['alt'] = c['answerPicture']['alt'].replace('Broad leaves: Hardwoods.', 'Broad leaves: Untrue.')
        def table_untrue(sit):  # the other printed head, which the scheme does not tick
            card(sit, 1, ['a-i'])['rows'][1]['verbatim'] = 'Broad leaves — Softwoods'
        def table_asked(sit):  # the old form: the row repeats the table's line and names no answer
            c = card(sit, 1, ['a-i'])
            c['rows'][1] = {'kind': 'criterion', 'verbatim': 'Broad leaves', 'marks': 1, 'ask': True}
        def table_no_picture(sit):
            del card(sit, 1, ['a-i'])['answerPicture']
        for tamper in (table_unprinted, table_untrue, table_asked, table_no_picture):
            self.assertTrue(build_tampered(2026, tamper), tamper.__name__)
        def box_unprinted(sit):
            card(sit, 4, ['a-ii'])['rows'][0]['verbatim'] = 'Crown cut'
        def box_untrue(sit):
            card(sit, 4, ['a-ii'])['rows'][0]['verbatim'] = 'Flat slicing'
        def box_asked(sit):
            card(sit, 4, ['a-ii'])['rows'][0] = {'kind': 'criterion', 'verbatim': 'Identify the cutting method shown using a tick (✓).',
                                                 'marks': 1, 'ask': True}
        def box_no_picture(sit):
            del card(sit, 4, ['a-ii'])['answerPicture']
        def box_description(sit):  # the picture's description names the other line
            card(sit, 4, ['a-ii'])['answerPicture']['alt'] = 'The scheme ticks Flat slicing.'
        for tamper in (box_unprinted, box_untrue, box_asked, box_no_picture, box_description):
            self.assertTrue(build_tampered(2022, tamper), tamper.__name__)
        _, cards, _ = C.build(2026)
        table = next(c for c in cards if c['id'].endswith('q1-a-i'))
        self.assertEqual([r['verbatim'] for r in table['rows']],
                         ['Generally slow growing — Hardwoods', 'Broad leaves — Hardwoods', 'Seeds are found in pine cones — Softwoods'])
        self.assertTrue(all(r['kind'] == 'point' and r['marks'] == 1 and not r.get('ask') for r in table['rows']))
        _, cards, _ = C.build(2022)
        box = next(c for c in cards if c['id'].endswith('q4-a-ii'))
        self.assertEqual([(r['kind'], r['verbatim'], r['marks']) for r in box['rows']], [('point', 'Rotary cut', 1)])

    def test_a_sketch_note_needs_a_part_that_asks_for_notes_and_sketches(self):
        def no_sketch(sit):
            card(sit, 2, ['a'])['sketchNote'] = {'noun': 'step'}
        def wrong_noun(sit):
            card(sit, 3, ['b'])['sketchNote'] = {'noun': 'characteristic'}
        for tamper in (no_sketch, wrong_noun):
            self.assertTrue(build_tampered(2026, tamper), tamper.__name__)

    def test_a_mark_a_word_or_a_label_not_printed_is_refused(self):
        def marks(sit):
            card(sit, 3, ['d'])['rows'][0]['marks'] += 1
        def words(sit):
            card(sit, 3, ['d'])['text'][0] += ' Draw it twice.'
        def label(sit):
            card(sit, 1, ['b-i'])['labels']['labelKey'][1]['meaning'] = 'Pith'
        for tamper in (marks, words, label):
            self.assertTrue(build_tampered(2026, tamper), tamper.__name__)


if __name__ == '__main__':
    unittest.main()

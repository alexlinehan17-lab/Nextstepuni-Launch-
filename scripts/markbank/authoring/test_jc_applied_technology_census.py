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


if __name__ == '__main__':
    unittest.main()

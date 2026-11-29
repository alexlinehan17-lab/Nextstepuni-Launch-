"""Link Modules' deferred sittings are their own papers in the ledger.

The census reads each deferred booklet (census_lcvp_deferred) and keys it
'Deferred'; the reconciler routes a card to it only when its id says
"lcvp-<year>-cl-deferred-" AND its citation ends " — Deferred sitting".
Before, the census read June alone and the reconciler stripped the suffix, so
lcvp-2023-cl-deferred-a1 was counted as covering June's Section A Q1 (Codex's
reproduction, REVIEW/2026-11-29-lcvp-source-counts/ledger-repair-review).
"""
import os
import unittest
from unittest.mock import patch

import paper_census as pc
import reconcile as R

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
DEFERRED = [os.path.join(ROOT, 'paper-trail-corpus', 'deferredexams', str(y), 'LC462CLP000EV.pdf') for y in (2022, 2023)]


def paper(name, labels):
    return {'year': 2023, 'level': 'cl', 'paper': name, 'flags': [],
            'leaves': [{'key': list(k), 'label': R.key_label(k), 'text': ''} for k in labels]}


A1, A2 = ('A', 1, None, None), ('A', 2, None, None)
JUNE = paper(None, [A1, A2])
DEFERRED_PAPER = paper('Deferred', [A1, A2])


def reconcile(cards, *papers):
    census = {'subject': 'lcvp', 'mode': 'sections', 'papers': list(papers)}
    with patch('reconcile.shipped_cards', return_value=cards), patch('reconcile.load_exclusions', return_value=[]):
        return R.reconcile_subject('lcvp', census)


def by_paper(result):
    return {p['paper']: (p['covered'], p['open']) for p in result['papers']}


class LcvpDeferredRoutingTest(unittest.TestCase):
    deferred_a1 = ('lcvp-2023-cl-deferred-a1', '2023 CL Section A Q1 — Deferred sitting')
    june_a1 = ('lcvp-2023-cl-a1', '2023 CL Section A Q1')

    def test_a_deferred_card_never_covers_june(self):
        result = reconcile([self.deferred_a1], JUNE)
        self.assertEqual(result['covered'], 0)
        self.assertEqual([o['id'] for o in result['orphans']], ['lcvp-2023-cl-deferred-a1'])

    def test_a_deferred_card_covers_only_its_own_paper(self):
        result = reconcile([self.deferred_a1], JUNE, DEFERRED_PAPER)
        self.assertEqual(result['covered'], 1)
        self.assertEqual(by_paper(result), {None: (0, ['Section A Q1', 'Section A Q2']),
                                            'Deferred': (1, ['Section A Q2'])})

    def test_a_june_card_never_covers_the_deferred_paper(self):
        result = reconcile([self.june_a1], JUNE, DEFERRED_PAPER)
        self.assertEqual(by_paper(result), {None: (1, ['Section A Q2']),
                                            'Deferred': (0, ['Section A Q1', 'Section A Q2'])})

    def test_id_and_citation_must_agree_on_the_sitting(self):
        result = reconcile([('lcvp-2023-cl-deferred-a1', '2023 CL Section A Q1'),
                            ('lcvp-2023-cl-a1', '2023 CL Section A Q1 — Deferred sitting')], JUNE, DEFERRED_PAPER)
        self.assertEqual(result['covered'], 0)
        self.assertEqual(sorted(u['id'] for u in result['unparsed']), ['lcvp-2023-cl-a1', 'lcvp-2023-cl-deferred-a1'])


@unittest.skipUnless(all(os.path.exists(p) for p in DEFERRED), 'deferred LCVP booklets not in paper-trail-corpus')
class LcvpDeferredCensusTest(unittest.TestCase):
    def test_each_deferred_booklet_is_read_by_june_walker_and_keyed_deferred(self):
        papers = pc.census_lcvp_deferred()
        self.assertEqual([(p['year'], p['level'], p['paper'], p['leafCount']) for p in papers],
                         [(2022, 'cl', 'Deferred', 47), (2023, 'cl', 'Deferred', 43)])
        self.assertEqual([p['flags'] for p in papers], [[], []])
        labels = {p['year']: [leaf['label'] for leaf in p['leaves']] for p in papers}
        # 2022 prints Section B Q1 as four terms to explain, (i)-(iv); 2023 prints one Section B Q1.
        self.assertEqual(labels[2022][8:12], [f'Section B Q1({r})' for r in ('i', 'ii', 'iii', 'iv')])
        self.assertEqual(labels[2023][8], 'Section B Q1')
        self.assertEqual(sum(label.startswith('Section A') for label in labels[2022]), 8)
        self.assertEqual(sum(label.startswith('Section C') for label in labels[2023]), 29)

    def test_a_missing_booklet_is_an_unread_paper_not_an_empty_one(self):
        with patch('paper_census.os.path.exists', return_value=False):
            papers = pc.census_lcvp_deferred()
        self.assertEqual([(p['year'], p['paper'], 'error' in p, 'leaves' in p) for p in papers],
                         [(2022, 'Deferred', True, False), (2023, 'Deferred', True, False)])


if __name__ == '__main__':
    unittest.main()

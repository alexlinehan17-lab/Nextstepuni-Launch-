"""The edge check on a split table: only the table's own rules may cross the cut side, never print."""
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import jc_german_edges as E  # noqa: E402

# 2023 Q12, page 13: Viktoria's table on the left, Joshua's on the right, the line they share at x 304.6 to 305.0
# (points). Each half keeps that line as its own side and stops there.
W, H = 595.22, 842.0
TOP, BOTTOM = 112 / H, 305.6 / H


class SplitTable(unittest.TestCase):
    def page(self):
        path = os.path.join(E.PAPERS, '2023-cl-paper.pdf')
        if not os.path.exists(path):
            self.skipTest('2023 paper not on this machine')
        import fitz
        return fitz.open(path)[12]

    def test_the_cut_between_the_two_tables_is_clean_on_its_split_side(self):
        for side, r in (('left', [304.5 / W, TOP, 544 / W, BOTTOM]), ('right', [52 / W, TOP, 305.1 / W, BOTTOM])):
            with self.subTest(side=side):
                self.assertGreater(E.edge_ink(self.page(), r)[side], 0)        # the shared line and the rules
                self.assertEqual(E.edge_ink(self.page(), r, side)[side], 0)  # and nothing else

    def test_a_cut_through_print_is_still_print_on_its_split_side(self):
        for x in (330, 360):
            with self.subTest(x=x):
                r = [x / W, TOP, 544 / W, BOTTOM]
                self.assertGreater(E.edge_ink(self.page(), r, 'left')['left'], 0)

    def test_a_split_box_matches_its_deck_region_within_rounding(self):
        splits = {(2023, 13, (0.512, 0.133, 0.914, 0.363)): 'left'}
        self.assertEqual(E.split_of(splits, 2023, {'p': 13, 'r': [0.511, 0.133, 0.914, 0.363]}), 'left')
        self.assertIsNone(E.split_of(splits, 2023, {'p': 13, 'r': [0.55, 0.133, 0.914, 0.363]}))
        self.assertIsNone(E.split_of(splits, 2022, {'p': 13, 'r': [0.512, 0.133, 0.914, 0.363]}))


if __name__ == '__main__':
    unittest.main()

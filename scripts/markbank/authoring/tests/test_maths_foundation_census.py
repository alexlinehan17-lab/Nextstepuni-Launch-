"""Mathematics Foundation booklets are read by where a bold marker opens a printed line."""
from pathlib import Path
from types import SimpleNamespace
import json
import os
import sys
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import maths_foundation_census as census

ROOT = Path(__file__).resolve().parents[4]
FIXTURE = Path(__file__).resolve().parent / 'fixtures' / 'maths-foundation-census.json'

try:
    import fitz  # noqa: F401
    HAVE_FITZ = True
except ImportError:
    HAVE_FITZ = False


def page(*lines, height=842):
    """A page whose lines are (y, [(x, text, bold), ...]); every glyph is 5 wide."""
    out = []
    for y, words in lines:
        spans = []
        for x, text, bold in words:
            chars = [{'c': c, 'origin': (x + 5 * i, y), 'bbox': (x + 5 * i, y - 10, x + 5 * i + 5, y)}
                     for i, c in enumerate(text)]
            spans.append({'font': 'Times-Bold' if bold else 'Times-Roman', 'flags': 0, 'chars': chars})
        out.append({'dir': (1, 0), 'spans': spans})
    return SimpleNamespace(rect=SimpleNamespace(height=height),
                           get_text=lambda _: {'blocks': [{'lines': out}]})


def read(*pages):
    with patch.dict(sys.modules, {'fitz': SimpleNamespace(open=lambda _: list(pages))}):
        return census.read_booklet('booklet.pdf')


class MarkerRuleTest(unittest.TestCase):
    def test_a_marker_opens_its_line_and_is_bold(self):
        parts, texts, pages = read(page(
            (100, [(40, 'Question', True), (90, '7', True), (300, '(40', True), (330, 'marks)', True)]),
            (130, [(40, '(a)', True), (70, 'Weigh', False), (110, 'the', False), (130, 'apples.', False)]),
            # A table heading: bold, but words are printed to its left.
            (160, [(200, 'Mass', True), (230, '(g)', True)]),
            # A reference back to a part: not bold where it opens nothing.
            (190, [(40, '(b)', True), (70, 'Test', False), (100, 'your', False), (130, 'answer', False),
                   (170, 'in', False), (185, '(a)', True), (205, 'above.', False)]),
            # A regular-weight "(c)" at the margin is wording, not a marker.
            (220, [(40, '(c)', False), (70, 'is', False), (85, 'one', False), (105, 'option.', False)]),
        ))
        self.assertEqual(parts, {(7, 'a', None), (7, 'b', None)})
        self.assertIn('in (a) above.', texts[(7, 'b', None)])
        self.assertEqual(pages[(7, 'a', None)], 1)

    def test_the_letter_i_sits_in_the_column_of_the_h_before_it(self):
        parts, _, _ = read(page(
            (100, [(40, 'Question', True), (90, '8', True)]),
            (130, [(40, '(a)', True), (70, '(i)', True), (100, 'Find', False), (130, 'x.', False)]),
            (160, [(70, '(ii)', True), (100, 'Find', False), (130, 'y.', False)]),
            (190, [(40, '(h)', True), (70, 'Draw', False), (100, 'it.', False)]),
            (220, [(40, '(i)', True), (70, 'Name', False), (100, 'it.', False)]),
        ))
        self.assertEqual(parts, {(8, 'a', None), (8, 'a', 'i'), (8, 'a', 'ii'), (8, 'h', None), (8, 'i', None)})

    def test_printed_alternatives_keep_their_names_and_the_umbrella_head_is_no_ask(self):
        first = page(
            (100, [(40, 'Question', True), (90, '8', True)]),
            (120, [(40, 'Answer', False), (80, 'either', False), (115, '8A', False), (130, 'or', False),
                   (145, '8B.', False)]),
            (150, [(40, 'Question', True), (90, '8A', True)]),
            (180, [(40, '(a)', True), (70, 'Construct', False), (120, 'it.', False)]),
        )
        second = page(
            (100, [(40, 'OR', True)]),
            (130, [(40, 'Question', True), (90, '8B', True)]),
            (160, [(40, '(a)', True), (70, 'Prove', False), (100, 'it.', False)]),
            (190, [(40, 'Question', True), (90, '9', True)]),
            (220, [(40, 'Solve', False), (70, 'the', False), (90, 'equation.', False)]),
        )
        parts, _, pages = read(first, second)
        self.assertEqual(parts, {('8A', 'a', None), ('8B', 'a', None), (9, None, None)})
        self.assertEqual(pages[('8B', 'a', None)], 2)

    def test_the_foot_keeps_a_part_and_drops_the_furniture(self):
        parts, texts, _ = read(page(
            (100, [(40, 'Question', True), (90, '6', True)]),
            (130, [(40, '(c)', True), (70, '(iii)', True), (100, 'Find', False), (130, 'p.', False)]),
            (790, [(70, '(iv)', True), (100, 'Find', False), (130, 'q.', False)]),
            (820, [(40, 'Leaving', False), (80, 'Certificate', False), (140, '2010', False)]),
        ))
        self.assertEqual(parts, {(6, 'c', None), (6, 'c', 'iii'), (6, 'c', 'iv')})
        self.assertEqual(texts[(6, 'c', 'iv')], 'Find q.')


def key_name(key):
    q, letter, roman = key
    return f'Q{q}' + (f'({letter})' if letter else '') + (f'({roman})' if roman else '')


class PrintedBookletsTest(unittest.TestCase):
    """Every Foundation booklet still reads as the parts looked at on its printed pages (14 Dec 2026).

    Needs PyMuPDF and the paper archive, so it runs on a lane machine, not in CI. Rewrite the pinned reading only
    after looking at the pages that moved: MATHS_FOUNDATION_CENSUS_WRITE=1.
    """

    def booklets(self):
        reviews = sorted((ROOT / 'scripts' / 'markbank' / 'mathematics' / 'reviews').glob('*-foundation-*.json'))
        for path in reviews:
            review = json.loads(path.read_text(encoding='utf-8'))
            if review.get('sitting') == 'deferred':
                continue
            yield path.stem, ROOT / 'paper-trail-corpus' / 'exampapers' / str(review['year']) / review['paperFileid']

    @unittest.skipUnless(HAVE_FITZ, 'PyMuPDF is not installed')
    def test_every_booklet_reads_as_pinned(self):
        booklets = list(self.booklets())
        if not all(pdf.exists() for _, pdf in booklets):
            self.skipTest('the paper archive is not linked into this tree')
        read_now = {}
        for name, pdf in booklets:
            parts, _, pages = census.read_booklet(str(pdf))
            ordered = sorted(parts, key=lambda k: (pages[k], str(k[0]).zfill(3), k[1] or '',
                                                   census.ROMANS.index(k[2]) if k[2] else -1))
            read_now[name] = {'paper': pdf.name, 'parts': [f'{key_name(k)} p{pages[k]}' for k in ordered]}
        if os.environ.get('MATHS_FOUNDATION_CENSUS_WRITE'):
            FIXTURE.write_text(json.dumps(read_now, indent=1) + '\n', encoding='utf-8')
        pinned = json.loads(FIXTURE.read_text(encoding='utf-8'))
        self.assertEqual(sorted(read_now), sorted(pinned))
        for name in read_now:
            self.assertEqual(read_now[name], pinned[name], name)
        # 1,652 markers, of which 1,343 are asks (a letter with romans beneath it is not an ask of its own).
        names = [{p.split(' ')[0] for p in b['parts']} for b in pinned.values()]
        self.assertEqual(sum(len(n) for n in names), 1652)
        self.assertEqual(sum(1 for n in names for p in n if not any(o.startswith(p + '(') for o in n)), 1343)

    @unittest.skipUnless(HAVE_FITZ, 'PyMuPDF is not installed')
    def test_the_cases_the_block_reader_mis_keyed(self):
        pinned = json.loads(FIXTURE.read_text(encoding='utf-8'))
        parts = {name: {p.split(' ')[0] for p in b['parts']} for name, b in pinned.items()}
        # A head lost in a table's text: Question 9 has its own parts, and "Number of posts (x)" is no part.
        self.assertLessEqual({'Q9(a)(i)', 'Q9(a)(iv)', 'Q9(b)(iii)', 'Q10(f)(ii)', 'Q10(h)'}, parts['2013-foundation-p1-project'])
        self.assertFalse({'Q10(x)', 'Q10(ii)', 'Q8(a)(iv)'} & parts['2013-foundation-p1-project'])
        # Printed alternatives are two questions, not one.
        self.assertLessEqual({'Q6A(a)', 'Q6A(c)', 'Q6B(a)', 'Q6B(e)'}, parts['2012-foundation-p2-project'])
        self.assertFalse({'Q6(a)', 'Q6(e)'} & parts['2012-foundation-p2-project'])
        # The letter (i) after (h).
        self.assertIn('Q8(i)', parts['2012-foundation-p1-project'])
        # "Mass (g)" is a table heading.
        self.assertEqual({p for p in parts['2019-foundation-single'] if p.startswith('Q7')}, {'Q7(a)', 'Q7(b)', 'Q7(c)'})


if __name__ == '__main__':
    unittest.main()

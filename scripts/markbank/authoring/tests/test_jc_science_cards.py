"""Junior Cycle Science cards: citations for joined parts, a unit mark printed as a symbol alone, and a sideways
table whose text order cannot pair an item with its entry."""
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import jc_science_cards as j  # noqa: E402


class QuestionRefTest(unittest.TestCase):
    def test_parts_in_a_row_read_as_a_range(self):
        self.assertEqual(j.question_ref(2024, 13, ['a', 'b', 'c']), '2024 CL Q13(a)–(c)')
        self.assertEqual(j.question_ref(2024, 13, ['f-ii', 'f-iii']), '2024 CL Q13(f)(ii)–(iii)')

    def test_parts_joined_across_a_gap_are_listed(self):
        # 2024 Q13(e) asks about the hypothesis the student wrote in (a): one card, two parts, not (a) to (e).
        self.assertEqual(j.question_ref(2024, 13, ['a', 'e']), '2024 CL Q13(a), (e)')

    def test_sub_parts_of_two_letters_keep_their_groups(self):
        self.assertEqual(j.question_ref(2025, 5, ['a-i', 'a-ii', 'a-iii', 'b-i', 'b-ii']),
                         '2025 CL Q5(a)(i)–(iii), (b)(i)–(ii)')


class FoundTest(unittest.TestCase):
    FORMS = [j.norm('(c) 23 // Ω 1+1'), j.RAW + '(c) 23 // Ω 1+1\nresistance 20 kΩ']

    def test_a_unit_printed_alone_is_found_as_printed(self):
        self.assertTrue(j.found('Ω', self.FORMS))

    def test_a_symbol_the_scheme_does_not_print_is_refused(self):
        self.assertFalse(j.found('Ω', self.FORMS))   # Greek capital omega, not the ohm sign printed
        self.assertFalse(j.found('°', self.FORMS))

    def test_a_symbol_inside_a_longer_unit_does_not_count(self):
        self.assertFalse(j.found('Ω', [j.RAW + 'resistance 20 kΩ']))

    def test_ordinary_lines_still_need_the_normalised_text(self):
        self.assertTrue(j.found('23', self.FORMS))
        self.assertFalse(j.found('24', self.FORMS))


PAPERS = Path(__file__).resolve().parents[4] / 'examiner-reports' / 'jc-science'


@unittest.skipUnless((PAPERS / 'schemes' / '2024-cl.pdf').exists(), 'the 2024 paper and scheme are kept on this Mac')
class AcrossTableTest(unittest.TestCase):
    """2024 Q11(b): the scheme prints Arrow 1 2 3 over Force Tension Friction Weight, one cell per text line, and
    the paper's word list runs Weight, Friction, Tension: only the cells' places pair an arrow with its force."""

    def test_each_arrow_reads_the_force_beneath_it(self):
        got = [j.across_answer(j.scheme_pdf(2024), 13, 'Arrow', 'Force', c) for c in '123']
        self.assertEqual(got, ['Tension', 'Friction', 'Weight'])

    def test_a_cell_the_table_does_not_print_is_refused(self):
        self.assertIsNone(j.across_answer(j.scheme_pdf(2024), 13, 'Arrow', 'Force', '4'))
        self.assertIsNone(j.across_answer(j.scheme_pdf(2024), 13, 'Arrows', 'Force', '1'))

    def test_the_paper_prints_the_same_cells(self):
        self.assertEqual(j.across_answer(j.paper_path(2024), 13, 'Arrow', None, '2'), '2')

    def test_a_short_statement_reads_its_own_tick(self):
        # 2024 Q2(a): "Oil" and "Sun" are shorter than the five letters a partial line must have to match
        cols = {'page': 7, 'columns': ['Renewable', 'Non-renewable']}
        got = [j.tick_answer(2024, cols, s) for s in ('Water', 'Coal', 'Oil', 'Wind', 'Sun')]
        self.assertEqual(got, ['Renewable', 'Non-renewable', 'Non-renewable', 'Renewable', 'Renewable'])

    def test_the_wingdings_2_tick_is_read(self):
        # 2022 Q10(a): this page prints its ticks in Wingdings 2, not the Wingdings tick of 2022 page 7
        cols = {'page': 9, 'columns': ['True', 'False']}
        rows = ('The blood in vessel C is deoxygenated.', 'The organs found at location A are part of the respiratory system.',
                'Carbon dioxide leaves the blood at location B.', 'Vessel D is a vein.')
        self.assertEqual([j.tick_answer(2022, cols, s) for s in rows], ['False', 'True', 'False', 'True'])


@unittest.skipUnless((PAPERS / 'schemes' / '2019-cl.pdf').exists(), 'the 2019 paper and scheme are kept on this Mac')
class Scheme2019Test(unittest.TestCase):
    """2019 prints answers the later schemes do not: a column of numbers with no statement beside it, a tick
    table whose heading wraps onto two lines, and drawings with a neighbour's print to white out."""

    def test_a_column_of_answers_reads_top_to_bottom(self):
        # Q3(a) water cycle order and Q4(a) atoms in each molecule: the scheme's column, in the paper's row order
        self.assertEqual(j.column_answers(2019, {'page': 6, 'box': [95, 558, 120, 668]}), ['2', '3', '1', '4'])
        self.assertEqual(j.column_answers(2019, {'page': 7, 'box': [95, 88, 118, 163]}), ['1', '4', '4'])

    def test_a_heading_on_two_lines_names_its_column(self):
        # Q5(c): "Not genetically / controlled" wraps; its tick must not be read as "Genetically controlled"
        cols = {'page': 7, 'columns': ['Genetically controlled', 'Not genetically controlled']}
        self.assertEqual([j.tick_answer(2019, cols, s) for s in ('Eye colour', 'How to cycle a bike')],
                         ['Genetically controlled', 'Not genetically controlled'])

    def test_an_erase_whites_out_its_own_place_on_a_clipped_cut(self):
        # Q16(a): the stray "th" of the left column's "Earth". A clipped pixmap keeps its place on the page, so an
        # erase measured from the cut's own corner lands off the picture and whites out nothing
        import fitz
        spec = {'p': 16, 'box': [229, 86, 494, 225], 'erase': [[228, 186, 235, 202]]}
        clip = fitz.Rect(*spec['box']) * fitz.Matrix(200 / 72, 200 / 72)
        area = fitz.Rect(*spec['erase'][0]) * fitz.Matrix(200 / 72, 200 / 72)
        area = (area & clip).irect - (clip.irect.x0, clip.irect.y0, clip.irect.x0, clip.irect.y0)

        def ink(png):
            pix = fitz.Pixmap(png)
            return sum(1 for x in range(area.x0, area.x1) for y in range(area.y0, area.y1)
                       if min(pix.pixel(x, y)[:3]) < 200)
        self.assertGreater(ink(j.cut(j.scheme_pdf(2019), {**spec, 'erase': []})), 0)
        self.assertEqual(ink(j.cut(j.scheme_pdf(2019), spec)), 0)


if __name__ == '__main__':
    unittest.main()


class RouteTest(unittest.TestCase):
    ROWS = [{'marks': 3, 'route': 'pooter'}, {'marks': 3, 'route': 'pooter'},
            {'marks': 3, 'route': 'net'}, {'marks': 3, 'route': 'net'}, {'marks': 3}]

    def test_a_card_counts_one_route(self):
        # 2023 Q6: circle ONE piece of equipment and describe its use, 2(3), then (b) on no route.
        self.assertEqual(j.card_total(self.ROWS), 9)

    def test_routes_paying_different_totals_are_refused(self):
        with self.assertRaises(ValueError):
            j.card_total(self.ROWS[:3])

    def test_a_route_row_keeps_its_route(self):
        row = j.make_row({'kind': 'point', 'verbatim': 'Net — Sweep or swing or draw through grass or air or water',
                          'marks': 3, 'route': 'net'}, set())
        self.assertEqual(row['route'], 'net')

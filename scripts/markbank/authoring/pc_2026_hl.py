"""Physics and Chemistry 2026 Higher Level: the units the scheme's cells do not settle on their own.

Read against the scheme (LC023ALP000EV, 25 pages) and the paper (16 pages), each region rendered and looked at
on 8 December 2026. Every row is a line, or a piece of a line, the scheme prints; every mark is the scheme's cell.
"""
LEDGER = {
    # "OR": two complete answers, each paid the cell [4+2] on its own.
    'Q2(c)(i)': {'rows': [('pt', 0, 4, {'route': 'law-in-words'}), ('pt', 1, 2, {'route': 'law-in-words'}),
                          ('pt', 3, 6, {'route': 'equation'})]},
    # Q6(b)(iii)-(vii): (iii) is priced [3] on its own line; (iv)-(vii) share [4+4+2+2], one line each.
    # The lines between are (iv)'s lead-in and the nuclear equation, which the card shows as print.
    'Q6(b)(iii)': {'rows': [('pt', 0, 3)]},
    'Q6(b)(iv)': {'rows': [('pt', 0, 4)],
                  'lead': ['The nuclear equation below represents the beta decay of another isotope of thallium, Tl–208.'],
                  'picture': True},
    'Q6(b)(v)': {'rows': [('pt', 0, 4)], 'picture': True},
    'Q6(b)(vi)': {'rows': [('pt', 0, 2)], 'picture': True},
    'Q6(b)(vii)': {'rows': [('pt', 0, 2)], 'picture': True},
    # [5+2+2] over three lines; line 0 is the diagram's labels read across, line 3 carries a stray bracket.
    'Q6(d)(v)': {'rows': [('pt', 1, 5), ('pt', 2, 2), ('pt', 3, 2, {'piece': 1, 'sep': '['})]},
    # The nuclide in Q7(a)'s reprint, read as a line of its own.
    'Q7': {'skip': 'part of the Q7(a) reprint'},
    # The scheme completes the paper's equation inside its reprint: [2×2 + 2].
    'Q7(m)': {'rows': [('rp', 1, 6, {'note': 'The scheme prices this equation "[2×2 + 2]".'})], 'picture': True,
              'question': 'Copy, complete and balance the following chemical equation:'},
    # Two drawn structures, [4+2]; the scheme prints no words.
    'Q7(q)': {'rows': [('ask', 6, {'note': 'The scheme draws the two structures and prices them [4+2].'})],
              'solution': {'page': 15, 'rect': (60, 252, 500, 320),
                           'alt': 'The marking scheme draws two structural formulas of C4H10, every atom and bond shown: '
                                  'a straight chain of four carbon atoms, and a chain of three carbon atoms with a '
                                  'fourth carbon atom bonded to the middle one.'}},
    # The stem's equation (read as a line) and the average: [4+2] over two lines.
    'Q9(c)': {'skip': 'the stem\'s equation, shown as print on the parts'},
    'Q9(c)(i)': {'rows': [('pt', 0, 4), ('pt', 1, 2)], 'picture': True},
    'Q10(b)(v)': {'rows': [('pt', 0, 6, {'note': 'The scheme prices this equation "[3×1+3]".'})]},
    'Q11(a)(i)': {'rows': [('pt', 0, 3), ('any', [1], 2, [2, 2], {'sep': '/'})]},
    'Q11(b)(i)': {'rows': [('ask', 3, {'note': 'The scheme draws the structure and prices it [3].'})],
                  'solution': {'page': 20, 'rect': (100, 226, 300, 294),
                               'alt': 'The marking scheme draws the structural formula of bromobenzene: a benzene '
                                      'ring with a bromine atom (Br) bonded to one carbon.'}},
    'Q11(c)(ii)': {'rows': [('pt', 0, 6, {'note': 'The scheme prices this equation "[4 × 1 + 2]".'})]},
    'Q11(d)': {'skip': 'the labels of the question\'s reaction scheme, read across'},
    'Q11(d)(i)': {'rows': [('pt', 'nickel', 3)], 'picture': True},
    # The first step, "13kg = 13000g [2]", is set in the reprint's regular type.
    'Q12(b)(i)': {'rows': [('rp', 1, 2), ('pt', 0, 2)], 'question': 'Calculate the number of moles of Zn used.'},
}
LEDGER.update({
    # The nuclide ¹₁H is set as a stacked index and a letter the text layer cannot hold: shown as the scheme prints it.
    'Q1(r)': {'rows': [('ask', 6, {'note': 'The scheme names particle X in nuclide notation and prices it [4+2].'})],
              'solution': {'page': 6, 'rect': (80, 392, 300, 412),
                           'alt': 'The marking scheme\'s answer: the nuclide symbol for hydrogen-1, H with mass number 1 '
                                  'and atomic number 1, written beside a double solidus.'},
              'picture': True},
    # The quantum numbers in the reprint read as lines; the answer is the last line.
    'Q8(c)(v)': {'rows': [('pt', '3p', 3)]},
    # The graph's axis label read across the part's lines.
    'Q4(c)': {'drop': ['g p']},
})
LEDGER.update({
    'Q4(b)(iv)': {'qfigure': {'page': 5, 'rect': (420, 276, 545, 422),
                              'alt': 'A constant volume gas thermometer: a round glass bulb joined by a narrow tube, '
                                     'labelled C, to a U-tube holding a liquid whose open arm rises above it.',
                              'labels': [('C', 'the narrow tube joining the bulb to the U-tube', True)]}},
})
# Q11(c): the apparatus is drawn BESIDE the parts, so a cut of the printed page holds the other parts' lines
# (pictures/verify.py "neighbour"). Part (i) shows the drawing alone; (ii)-(v) do not ask about it.
LEDGER.update({
    'Q11(c)(i)': {'picture': False,
                  'qfigure': {'page': 13, 'rect': (350, 236, 546, 366),
                              'alt': 'Apparatus for preparing a gas: a dropping funnel of water above a conical flask '
                                     'holding lumps of a solid labelled Y; a delivery tube runs from the flask to an '
                                     'upturned gas jar standing in a trough of water.',
                              'labels': [('Y', 'the solid in the conical flask', True)]}},
})
for _r in ('ii', 'iii', 'iv', 'v'):
    LEDGER.setdefault(f'Q11(c)({_r})', {})['picture'] = False

# 8 Dec 2026: an independent reading of every card against the scheme and paper (ledger helper B) found these.
_PRICE = 'The scheme prices this line "(2 [multiplicative factor] + 1 [sign])".'
LEDGER.update({
    # Each of the three Hess's-law lines carries its own price inside the line; the last line is [3]. Was one row of 3.
    'Q12(d)(ii)': {'rows': [('pt', 0, 3, {'piece': 1, 'sep': '(2', 'note': _PRICE}),
                            ('pt', 1, 3, {'piece': 1, 'sep': '(2', 'note': _PRICE}),
                            ('pt', 2, 3, {'piece': 1, 'sep': '(2', 'note': _PRICE}),
                            ('pt', 3, 3)]},
    'Q8(c)(v)': {'rows': [('pt', '3p', 3)], 'question': 'Specify the orbital occupied by this electron.',
                 'lead': ['One of the electrons in a vanadium atom is described by the set of quantum numbers'],
                 'picture': True},
    'Q3(b)(ii)': {'rows': [('crit', 0, 3), ('crit', 3, 3), ('crit', 4, 6), ('crit', 5, 3)],
                  'solution': {'page': 9, 'rect': (85, 284, 452, 326),
                               'alt': 'The marking scheme\'s table of values: sin i 0.5, 0.64, 0.77, 0.87, 0.94, 0.98; '
                                      'sin r 0.34, 0.44, 0.54, 0.62, 0.67, 0.69.'}},
    'Q11(c)(v)': {'rows': [('unprinted', 3, 'The scheme prints only "correct structure" for this part.')],
                  'picture': False},
    'Q11(d)(v)': {'rows': [('unprinted', 6, 'The scheme prints only "correct structure" for this part.')]},
})
LEDGER['Q1(r)']['question'] = ('Identify particle X which is formed by the fusion of two helium–3 nuclei as shown by '
                               'the equation:')
LEDGER['Q7(q)']['solution']['rect'] = (60, 257, 500, 320)

# Source-reviewed live context repairs, 15 December 2026. Every text fragment
# is lifted from the original paper; IDs, published rows and marks are unchanged.
LEDGER.setdefault('Q10(b)(i)', {}).update({'stem': [], 'picture': False, 'topic': 'physics-and-chemistry-8-3'})
LEDGER.setdefault('Q10(b)(ii)', {}).update({'stem': [], 'picture': False, 'topic': 'physics-and-chemistry-8-3'})
LEDGER.setdefault('Q10(b)(iii)', {}).update({'stem': [], 'picture': False, 'topic': 'physics-and-chemistry-8-3'})
LEDGER.setdefault('Q10(b)(v)', {}).update({'rows': [['pt', 0, 6, {'note': 'The scheme prices this equation "[3×1+3]".'}]],
 'stem': ['The arrangement on the right can be used to purify ‘blister’ copper by electrolysis. '
          'This is a type of partially purified copper characterised by its blistered or bubbly '
          'surface due to the release of SO₂ gas.',
          'copper(II) sulfate dissociates in solution.'],
 'picture': True,
 'topic': 'physics-and-chemistry-8-3'})
LEDGER.setdefault('Q11(c)(iii)', {}).update({'stem': [], 'topic': 'physics-and-chemistry-8-4'})
LEDGER.setdefault('Q11(c)(iv)', {}).update({'stem': [], 'topic': 'physics-and-chemistry-8-4'})
LEDGER.setdefault('Q11(c)(v)', {}).update({'rows': [['unprinted', 3, 'The scheme prints only "correct structure" for this part.']],
 'stem': [],
 'topic': 'physics-and-chemistry-8-4'})
LEDGER.setdefault('Q11(d)(iv)', {}).update({'stem': ['Compounds B and C react together in the presence of sulfuric acid to form the ester G.',
          'A C₂H₂ B C₂H₅OH C HCOOH D',
          'C₆H₆'],
 'picture': True,
 'topic': 'physics-and-chemistry-8-4',
 'keepStem': True})
LEDGER.setdefault('Q11(d)(v)', {}).update({'rows': [['unprinted', 6, 'The scheme prints only "correct structure" for this part.']],
 'stem': ['Compounds B and C react together in the presence of sulfuric acid to form the ester G.',
          'A C₂H₂ B C₂H₅OH C HCOOH D',
          'C₆H₆'],
 'picture': True,
 'topic': 'physics-and-chemistry-8-4',
 'keepStem': True})
LEDGER.setdefault('Q12(d)(iii)', {}).update({'picture': False,
 'topic': 'physics-and-chemistry-8-5',
 'qfigure': {'page': 15,
             'rect': [111, 80, 532, 221],
             'holes': [[111, 161, 287.3, 178]],
             'alt': 'The paper gives three formation reactions and their enthalpies: carbon plus '
                    'oxygen to carbon dioxide, minus393.5 kilojoules per mole; hydrogen plus half '
                    'oxygen to liquid water, minus285.8; eight hydrogen plus seven carbon to '
                    'liquid heptane, minus223.9. It names heat of combustion of heptane and shows '
                    'liquid heptane plus eleven oxygen giving seven carbon dioxide and eight '
                    'liquid water. The preceding calculation instruction is omitted.'}})
LEDGER.setdefault('Q2(a)(i)', {}).update({'picture': False, 'topic': 'physics-and-chemistry-0-4'})
LEDGER.setdefault('Q3(b)(i)', {}).update({'picture': False, 'topic': 'physics-and-chemistry-5-2'})
LEDGER.setdefault('Q4(b)(iv)', {}).update({'qfigure': {'page': 5,
             'rect': [420, 276, 545, 422],
             'alt': 'A constant volume gas thermometer: a round glass bulb joined by a narrow '
                    'tube, labelled C, to a U-tube holding a liquid whose open arm rises above it.',
             'labels': [['C', 'the narrow tube joining the bulb to the U-tube', True]]},
 'stem': ['The growing understanding of the properties of matter led to the development of a wide '
          'range of measuring instruments, including the thermometer.',
          'A constant volume gas thermometer, as shown, can be used as a standard thermometer.'],
 'picture': True,
 'topic': 'physics-and-chemistry-1-2'})
LEDGER.setdefault('Q4(b)(v)', {}).update({'stem': ['The growing understanding of the properties of matter led to the development of a wide '
          'range of measuring instruments, including the thermometer.',
          'A constant volume gas thermometer, as shown, can be used as a standard thermometer.'],
 'picture': True,
 'topic': 'physics-and-chemistry-1-2'})
LEDGER.setdefault('Q6(b)(iii)', {}).update({'rows': [['pt', 0, 3]],
 'stem': ['The table shows the radioactive decay of a sample of Thallium–201 measured over a '
          '240-hour period. time (hours) 0 40 80 120 160 200 240 mass (mg) 2 1.37 0.94 0.64 0.44 '
          '0.25 0.21'],
 'picture': True,
 'topic': 'physics-and-chemistry-7-6'})
LEDGER.setdefault('Q6(b)(v)', {}).update({'rows': [['pt', 0, 4]],
 'stem': ['The nuclear equation below represents the beta decay of another isotope of thallium, '
          'Tl–208.'],
 'topic': 'physics-and-chemistry-7-6'})
LEDGER.setdefault('Q6(b)(vi)', {}).update({'rows': [['pt', 0, 2]],
 'stem': ['The nuclear equation below represents the beta decay of another isotope of thallium, '
          'Tl–208.'],
 'topic': 'physics-and-chemistry-7-6'})
LEDGER.setdefault('Q6(c)(iv)', {}).update({'stem': ['A 12 V battery is connected to four capacitors arranged as shown.'],
 'picture': True,
 'topic': 'physics-and-chemistry-6-7'})
LEDGER.setdefault('Q6(c)(v)', {}).update({'stem': ['A 12 V battery is connected to four capacitors arranged as shown.'],
 'picture': True,
 'topic': 'physics-and-chemistry-6-7'})
LEDGER.setdefault('Q6(d)(i)', {}).update({'picture': False, 'topic': 'physics-and-chemistry-5-5'})
LEDGER.setdefault('Q6(d)(v)', {}).update({'rows': [['pt', 1, 5], ['pt', 2, 2], ['pt', 3, 2, {'piece': 1, 'sep': '['}]],
 'stem': ['Monochromatic light falls on a pair of Young’s slits 0.015 mm apart producing an '
          'interference pattern on a screen as shown in the diagram below.'],
 'picture': True,
 'topic': 'physics-and-chemistry-5-5'})
LEDGER.setdefault('Q6(d)(vi)', {}).update({'stem': ['Monochromatic light falls on a pair of Young’s slits 0.015 mm apart producing an '
          'interference pattern on a screen as shown in the diagram below.'],
 'picture': True,
 'topic': 'physics-and-chemistry-5-5'})
LEDGER.setdefault('Q7(m)', {}).update({'rows': [['rp', 1, 6, {'note': 'The scheme prices this equation "[2×2 + 2]".'}]],
 'picture': False,
 'question': 'Copy, complete and balance the following chemical equation: HCl + Mg(OH)₂ →',
 'topic': 'physics-and-chemistry-8-5'})
LEDGER.setdefault('Q9(c)(ii)', {}).update({'stem': ['Propanoic acid (C₂H₅COOH) is a weak acid found in many everyday products, primarily as '
          'a preservative to prevent mould. A student carried out an investigation in a school '
          'laboratory to determine the concentration of propanoic acid in a solution of '
          'preservative by titration against a 0.2 M solution of sodium hydroxide (NaOH).',
          '25.0 cm³ of the diluted C₂H₅COOH solution was titrated against the 0.2 M NaOH solution. '
          'The titration reaction is described by the following balanced chemical equation: '
          'C₂H₅COOH + NaOH → C₂H₅COONa + H₂O One approximate and two accurate titrations were '
          'carried out. The results are shown in the table below. Approximate titration First '
          'accurate titration Second accurate titration 16.9 cm³ 16.7 cm³ 16.6 cm³'],
 'picture': True,
 'topic': 'physics-and-chemistry-8-2'})
LEDGER.setdefault('Q9(c)(iii)', {}).update({'stem': ['Propanoic acid (C₂H₅COOH) is a weak acid found in many everyday products, primarily as '
          'a preservative to prevent mould. A student carried out an investigation in a school '
          'laboratory to determine the concentration of propanoic acid in a solution of '
          'preservative by titration against a 0.2 M solution of sodium hydroxide (NaOH).',
          '25.0 cm³ of the diluted C₂H₅COOH solution was titrated against the 0.2 M NaOH solution. '
          'The titration reaction is described by the following balanced chemical equation: '
          'C₂H₅COOH + NaOH → C₂H₅COONa + H₂O One approximate and two accurate titrations were '
          'carried out. The results are shown in the table below. Approximate titration First '
          'accurate titration Second accurate titration 16.9 cm³ 16.7 cm³ 16.6 cm³'],
 'picture': True,
 'topic': 'physics-and-chemistry-8-2'})
LEDGER.setdefault('Q9(c)(iv)', {}).update({'stem': ['Propanoic acid (C₂H₅COOH) is a weak acid found in many everyday products, primarily as '
          'a preservative to prevent mould. A student carried out an investigation in a school '
          'laboratory to determine the concentration of propanoic acid in a solution of '
          'preservative by titration against a 0.2 M solution of sodium hydroxide (NaOH).',
          '25.0 cm³ of the diluted C₂H₅COOH solution was titrated against the 0.2 M NaOH solution. '
          'The titration reaction is described by the following balanced chemical equation: '
          'C₂H₅COOH + NaOH → C₂H₅COONa + H₂O One approximate and two accurate titrations were '
          'carried out. The results are shown in the table below. Approximate titration First '
          'accurate titration Second accurate titration 16.9 cm³ 16.7 cm³ 16.6 cm³'],
 'picture': True,
 'topic': 'physics-and-chemistry-8-2'})
LEDGER.setdefault('Q9(c)(v)', {}).update({'stem': ['Propanoic acid (C₂H₅COOH) is a weak acid found in many everyday products, primarily as '
          'a preservative to prevent mould. A student carried out an investigation in a school '
          'laboratory to determine the concentration of propanoic acid in a solution of '
          'preservative by titration against a 0.2 M solution of sodium hydroxide (NaOH).',
          'a 200 cm³ sample of C₂H₅COOH solution, in a beaker, could be diluted to exactly 1000 '
          'cm³.',
          '25.0 cm³ of the diluted C₂H₅COOH solution was titrated against the 0.2 M NaOH solution. '
          'The titration reaction is described by the following balanced chemical equation: '
          'C₂H₅COOH + NaOH → C₂H₅COONa + H₂O One approximate and two accurate titrations were '
          'carried out. The results are shown in the table below. Approximate titration First '
          'accurate titration Second accurate titration 16.9 cm³ 16.7 cm³ 16.6 cm³'],
 'picture': True,
 'topic': 'physics-and-chemistry-8-2'})

# Isolated reviewed source/scoring preview; never merge this preview branch.
LEDGER.setdefault('Q10(b)(i)', {}).update({'stem': [], 'picture': False, 'topic': 'physics-and-chemistry-8-3'})
LEDGER.setdefault('Q10(b)(ii)', {}).update({'stem': [], 'picture': False, 'topic': 'physics-and-chemistry-8-3'})
LEDGER.setdefault('Q10(b)(iii)', {}).update({'stem': [], 'picture': False, 'topic': 'physics-and-chemistry-8-3'})
LEDGER.setdefault('Q10(b)(v)', {}).update({'stem': ['The arrangement on the right can be used to purify ‘blister’ copper by electrolysis. '
          'This is a type of partially purified copper characterised by its blistered or bubbly '
          'surface due to the release of SO₂ gas.',
          'Identify the two ions formed when copper(II) sulfate dissociates in solution.'],
 'picture': True,
 'topic': 'physics-and-chemistry-8-3'})
LEDGER.setdefault('Q11(c)(iii)', {}).update({'stem': [], 'topic': 'physics-and-chemistry-8-4'})
LEDGER.setdefault('Q11(c)(iv)', {}).update({'stem': [], 'topic': 'physics-and-chemistry-8-4'})
LEDGER.setdefault('Q11(c)(v)', {}).update({'stem': [], 'topic': 'physics-and-chemistry-8-4'})
LEDGER.setdefault('Q11(d)(iv)', {}).update({'stem': ['Compounds B and C react together in the presence of sulfuric acid to form the ester G.',
          'A C₂H₂ B C₂H₅OH C HCOOH D',
          'C₆H₆'],
 'picture': True,
 'topic': 'physics-and-chemistry-8-4',
 'keepStem': True})
LEDGER.setdefault('Q11(d)(v)', {}).update({'stem': ['Compounds B and C react together in the presence of sulfuric acid to form the ester G.',
          'A C₂H₂ B C₂H₅OH C HCOOH D',
          'C₆H₆'],
 'picture': True,
 'topic': 'physics-and-chemistry-8-4',
 'keepStem': True})
LEDGER.setdefault('Q12(d)(iii)', {}).update({'picture': True, 'topic': 'physics-and-chemistry-8-5', 'qfigure': None, 'picturePage': 15})
LEDGER.setdefault('Q2(a)(i)', {}).update({'picture': False, 'topic': 'physics-and-chemistry-0-4'})
LEDGER.setdefault('Q3(b)(i)', {}).update({'picture': True, 'topic': 'physics-and-chemistry-5-2'})
LEDGER.setdefault('Q3(b)(iv)', {}).update({'stem': ['In an experiment to verify Snell’s law, the angle of incidence i and the angle of '
          'refraction r for a ray of light as it passes from air into glass was measured and the '
          'following data collected. i (degrees) 30 40 50 60 70 80 r (degrees) 20 26 33 38 42 44',
          'Draw a suitable graph to verify Snell’s law.']})
LEDGER.setdefault('Q4(b)(iv)', {}).update({'stem': ['The growing understanding of the properties of matter led to the development of a wide '
          'range of measuring instruments, including the thermometer.',
          'A constant volume gas thermometer, as shown, can be used as a standard thermometer.'],
 'picture': True,
 'topic': 'physics-and-chemistry-1-2'})
LEDGER.setdefault('Q4(b)(v)', {}).update({'stem': ['The growing understanding of the properties of matter led to the development of a wide '
          'range of measuring instruments, including the thermometer.',
          'A constant volume gas thermometer, as shown, can be used as a standard thermometer.'],
 'picture': True,
 'topic': 'physics-and-chemistry-1-2'})
LEDGER.setdefault('Q5(b)(v)', {}).update({'stem': ['A constant current was passed through a fixed mass of water, at room temperature, for '
          'varying lengths of time t. The temperature of the water θ was recorded after each time '
          'interval as shown in the table below. t (s) 0 10 20 40 60 80 100 θ (°C) 15.9 17.2 18.4 '
          '20.5 23.2 25.6 28.0',
          'Draw a graph, on graph paper, to show the relationship between t and θ.']})
LEDGER.setdefault('Q6(b)(iii)', {}).update({'stem': ['The table shows the radioactive decay of a sample of Thallium–201 measured over a '
          '240-hour period. time (hours) 0 40 80 120 160 200 240 mass (mg) 2 1.37 0.94 0.64 0.44 '
          '0.25 0.21',
          'Draw a graph, on graph paper, to represent this data.'],
 'picture': True,
 'topic': 'physics-and-chemistry-7-6'})
LEDGER.setdefault('Q6(b)(v)', {}).update({'stem': ['The nuclear equation below represents the beta decay of another isotope of thallium, '
          'Tl–208.'],
 'topic': 'physics-and-chemistry-7-6'})
LEDGER.setdefault('Q6(b)(vi)', {}).update({'stem': ['The nuclear equation below represents the beta decay of another isotope of thallium, '
          'Tl–208.'],
 'topic': 'physics-and-chemistry-7-6'})
LEDGER.setdefault('Q6(c)(iv)', {}).update({'stem': ['A 12 V battery is connected to four capacitors arranged as shown.'],
 'picture': True,
 'topic': 'physics-and-chemistry-6-7'})
LEDGER.setdefault('Q6(c)(v)', {}).update({'stem': ['A 12 V battery is connected to four capacitors arranged as shown.'],
 'picture': True,
 'topic': 'physics-and-chemistry-6-7'})
LEDGER.setdefault('Q6(d)(i)', {}).update({'picture': False, 'topic': 'physics-and-chemistry-5-5'})
LEDGER.setdefault('Q6(d)(v)', {}).update({'stem': ['Monochromatic light falls on a pair of Young’s slits 0.015 mm apart producing an '
          'interference pattern on a screen as shown in the diagram below.',
          'Calculate the wavelength of the light.'],
 'picture': True,
 'topic': 'physics-and-chemistry-5-5'})
LEDGER.setdefault('Q6(d)(vi)', {}).update({'stem': ['Monochromatic light falls on a pair of Young’s slits 0.015 mm apart producing an '
          'interference pattern on a screen as shown in the diagram below.'],
 'picture': True,
 'topic': 'physics-and-chemistry-5-5'})
LEDGER.setdefault('Q7(m)', {}).update({'picture': False,
 'question': 'Copy, complete and balance the following chemical equation: HCl + Mg(OH)₂ →',
 'topic': 'physics-and-chemistry-8-5'})
LEDGER.setdefault('Q9(c)(ii)', {}).update({'stem': ['Propanoic acid (C₂H₅COOH) is a weak acid found in many everyday products, primarily as '
          'a preservative to prevent mould. A student carried out an investigation in a school '
          'laboratory to determine the concentration of propanoic acid in a solution of '
          'preservative by titration against a 0.2 M solution of sodium hydroxide (NaOH).',
          '25.0 cm³ of the diluted C₂H₅COOH solution was titrated against the 0.2 M NaOH solution. '
          'The titration reaction is described by the following balanced chemical equation: '
          'C₂H₅COOH + NaOH → C₂H₅COONa + H₂O One approximate and two accurate titrations were '
          'carried out. The results are shown in the table below. Approximate titration First '
          'accurate titration Second accurate titration 16.9 cm³ 16.7 cm³ 16.6 cm³',
          'Calculate the average volume (titre) of NaOH needed to neutralise the C₂H₅COOH.'],
 'picture': True,
 'topic': 'physics-and-chemistry-8-2'})
LEDGER.setdefault('Q9(c)(iii)', {}).update({'stem': ['Propanoic acid (C₂H₅COOH) is a weak acid found in many everyday products, primarily as '
          'a preservative to prevent mould. A student carried out an investigation in a school '
          'laboratory to determine the concentration of propanoic acid in a solution of '
          'preservative by titration against a 0.2 M solution of sodium hydroxide (NaOH).',
          '25.0 cm³ of the diluted C₂H₅COOH solution was titrated against the 0.2 M NaOH solution. '
          'The titration reaction is described by the following balanced chemical equation: '
          'C₂H₅COOH + NaOH → C₂H₅COONa + H₂O One approximate and two accurate titrations were '
          'carried out. The results are shown in the table below. Approximate titration First '
          'accurate titration Second accurate titration 16.9 cm³ 16.7 cm³ 16.6 cm³'],
 'picture': True,
 'topic': 'physics-and-chemistry-8-2',
 'rows': [['pt',
           0,
           5,
           {'route': 'worked calculation',
            'note': 'The scheme prints 0.00333 × 16.65 ÷ 1000 and gives 0.1332 M. Both are '
                    'retained as printed.'}],
          ['pt', 1, 2, {'route': 'worked calculation'}],
          ['pt', 2, 2, {'note': 0, 'route': 'worked calculation'}],
          ['region',
           18,
           [[111.90036010742188, 355.00482177734375, 388.5219421386719, 368.98480224609375]],
           3,
           {'route': 'formula only', 'permittedMarks': [0, 3], 'alone': True}]]})
LEDGER.setdefault('Q9(c)(iv)', {}).update({'stem': ['Propanoic acid (C₂H₅COOH) is a weak acid found in many everyday products, primarily as '
          'a preservative to prevent mould. A student carried out an investigation in a school '
          'laboratory to determine the concentration of propanoic acid in a solution of '
          'preservative by titration against a 0.2 M solution of sodium hydroxide (NaOH).',
          '25.0 cm³ of the diluted C₂H₅COOH solution was titrated against the 0.2 M NaOH solution. '
          'The titration reaction is described by the following balanced chemical equation: '
          'C₂H₅COOH + NaOH → C₂H₅COONa + H₂O One approximate and two accurate titrations were '
          'carried out. The results are shown in the table below. Approximate titration First '
          'accurate titration Second accurate titration 16.9 cm³ 16.7 cm³ 16.6 cm³'],
 'picture': True,
 'topic': 'physics-and-chemistry-8-2'})
LEDGER.setdefault('Q9(c)(v)', {}).update({'stem': ['Propanoic acid (C₂H₅COOH) is a weak acid found in many everyday products, primarily as '
          'a preservative to prevent mould. A student carried out an investigation in a school '
          'laboratory to determine the concentration of propanoic acid in a solution of '
          'preservative by titration against a 0.2 M solution of sodium hydroxide (NaOH).',
          'Describe how a 200 cm³ sample of C₂H₅COOH solution, in a beaker, could be diluted to '
          'exactly 1000 cm³.',
          '25.0 cm³ of the diluted C₂H₅COOH solution was titrated against the 0.2 M NaOH solution. '
          'The titration reaction is described by the following balanced chemical equation: '
          'C₂H₅COOH + NaOH → C₂H₅COONa + H₂O One approximate and two accurate titrations were '
          'carried out. The results are shown in the table below. Approximate titration First '
          'accurate titration Second accurate titration 16.9 cm³ 16.7 cm³ 16.6 cm³'],
 'picture': True,
 'topic': 'physics-and-chemistry-8-2'})

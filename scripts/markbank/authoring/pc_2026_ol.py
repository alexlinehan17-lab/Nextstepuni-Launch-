"""Physics and Chemistry 2026 Ordinary Level: the units the scheme's cells do not settle on their own.

Read against the scheme (LC023GLP000EV, 22 pages) and the paper (16 pages), each region rendered and looked at
on 8 December 2026. Every row is a line, or a piece of a line, the scheme prints; every mark is the scheme's cell.

Lists of interchangeable answers ("Name two ...", a matching table) are menus: the SEC's own words for this item
type in the older Ordinary schemes are "first three correct ...3×7, second three correct ...3×2" (2017 Q5(d)),
so the first correct answer earns the first addend, whichever answer it is.
"""
ACC = 'The scheme prices this graph "[6 × 1]" for the six points, and "[max 3x1 if not on graph paper]".'
Q8A = 'The scheme prices (i) and (ii) with one cell, "[8+8+5+(5×1)]", printed after Z.'
Q9A = 'The scheme prices (i) to (iv) with one cell, "[9+9+9+3+3]", printed after (iv).'
STANDBY = 'For the remainder of each day (21 hours) the television is in standby mode.'
ETHENE = ('The diagram below shows the apparatus used to convert ethanol to an unsaturated hydrocarbon containing '
          'two carbon atoms.')
STEAM = 'Steam (H2O) reacts with magnesium (Mg) according to the following equation'

LEDGER = {
    # "Name two": six regions on one line, comma-separated, "[any two] [4+2]".
    'Q1(h)': {'rows': [('any', [0], 2, [4, 2], {'sep': ','})]},
    # The cell "[6]" sits on a row of its own below the answer.
    'Q1(k)': {'rows': [('pt', 0, 6, {'note': 0})]},
    'Q1(l)': {'rows': [('any', [0], 2, [4, 2], {'sep': ','})], 'topic': 'physics-and-chemistry-6-12'},
    # "State two types": both printed on one line, "[4+2]"; the wrapped note's second half is read as a line.
    'Q1(r)': {'rows': [('any', [0], 2, [4, 2], {'sep': ','})]},
    'Q2(b)(i)': {'rows': [('crit', 0, 5), ('crit', 1, 6, {'note': ACC}), ('crit', 2, 3)], 'picture': True},
    # "sloped /" carries a stray solidus at the end of its line.
    'Q2(b)(ii)': {'rows': [('pt', 0, 3, {'piece': 1, 'sep': '/'}), ('pt', 1, 3)]},
    # Line 0 is a fragment of the reprint ("Calculate the magnif") read with the stacked fraction.
    'Q3(c)(iii)': {'rows': [('pt', 1, 6), ('pt', 2, 3)],
                   'lead': ['A converging lens has focal length f of 2 cm. An object u is placed 6 cm in front of the lens.']},
    'Q4(b)(i)': {'rows': [('crit', 0, 6), ('crit', 1, 6, {'note': ACC}), ('crit', 2, 3)], 'picture': True},
    # The cell "[9+2+2]" is printed on the answer's own line.
    'Q4(b)(iii)': {'rows': [('pt', 0, 9), ('pt', 1, 2), ('pt', 2, 2, {'piece': 1, 'sep': '['})], 'picture': True},
    'Q4(b)(iv)': {'rows': [('any', [0, 1], 2, [1, 1])]},
    # "electrical to [2]" then "heat/light/sound/kinetic energy [any two] [2x5]": two of the four at 5 each.
    # Lines 2-5 are Q5(b)(ii), filed here by the reader (see the report: Q5(b) is read as Q5(a)(v)(b)).
    'Q5(a)(ii)': {'rows': [('pt', 0, 2), ('any', [1], 2, [5, 5], {'sep': '/'})]},
    # Lines 2-4 are (iv)'s lead-in and Q5(b)(iii), filed here by the reader.
    'Q5(a)(iii)': {'rows': [('pt', 0, 4), ('pt', 1, 2)], 'topic': 'physics-and-chemistry-6-12'},
    # Lines 2-5 are Q5(b)(iv), filed here by the reader.
    'Q5(a)(iv)': {'rows': [('pt', 0, 4), ('pt', 1, 2)], 'lead': [STANDBY], 'topic': 'physics-and-chemistry-6-12'},
    'Q5(a)(v)': {'lead': [STANDBY], 'topic': 'physics-and-chemistry-6-12'},
    'Q5(a)(i)': {'topic': 'physics-and-chemistry-6-13'},
    'Q6(b)(i)': {'topic': 'physics-and-chemistry-6-17'},
    'Q6(b)(iii)': {'qfigure': {'page': 7, 'rect': (262, 380, 525, 515),
                               'alt': 'A transformer: a square grey frame with a coil of wire wound round its left side, '
                                      'labelled primary coil, and a second coil round its right side, labelled secondary '
                                      'coil. An arrow labelled A points down at the top of the frame.',
                               'labels': [('A', 'the top of the square frame that both coils are wound on', True)]}},
    # The matching table's cell "[8+8+8+(5 × 1)]" sits under the table: the first three correct matches 8, the rest 1.
    'Q6(c)(i)': {'rows': [('any', [0, 1, 2, 3, 4, 5, 6, 7], 8, [8, 8, 8, 1, 1, 1, 1, 1])], 'picture': True},
    'Q6(c)(ii)': {'rows': [('pt', 0, 2), ('pt', 1, 2)]},
    'Q7(b)': {'rows': [('any', [0], 2, [4, 2], {'sep': '/'})]},
    # The scheme completes the paper's statement inside its reprint, the two answers in bold: "[4+2]".
    'Q7(c)': {'rows': [('rp', 1, 4, {'piece': 4, 'sep': ' '}), ('rp', 1, 2, {'piece': 2, 'sep': 'same'})],
              'question': 'Copy and complete the following statement: “Allotropes are different .......... forms of '
                          'the same ..........”'},
    'Q7(f)': {'topic': 'physics-and-chemistry-8-1'},
    # The reprint's data bracket is lifted only to "22." without this.
    'Q7(g)': {'question': 'Calculate the volume occupied by 2.5 moles of argon gas at s.t.p. '
                          '[molar volume at s.t.p. = 22.4 litres]'},
    # The scheme balances the paper's equation inside its reprint: "[4+2]".
    'Q7(l)': {'rows': [('rp', 1, 6, {'note': 'The scheme prices this equation "[4+2]".'})], 'picture': True,
              'question': 'Balance the following equation:'},
    # The structural formula to copy is printed on the paper.
    'Q7(q)': {'picture': True},
    'Q7(r)': {'topic': 'physics-and-chemistry-8-4'},
    # One cell, "[8+8+5+(5×1)]", welded onto Z's line, prices (i) and (ii): its addends fall 8+8+5 on (i)'s three
    # values and 5×1 on (ii)'s five. (iii) has its own cell.
    'Q8(a)(i)': {'rows': [('any', [0, 1, 2], 3, [8, 8, 5])], 'picture': True},
    'Q8(a)(ii)': {'rows': [('pt', 0, 1, {'note': Q8A}), ('pt', 1, 1), ('pt', 2, 1), ('pt', 3, 1),
                           ('pt', 4, 1, {'piece': 1, 'sep': '['})], 'picture': True},
    'Q8(a)(iii)': {'rows': [('pt', 0, 2)]},
    # "[2+2]" printed beside each of the two lines.
    'Q8(b)(ii)': {'rows': [('crit', 0, 4, {'note': 'The scheme prices this line "[2+2]".'}),
                           ('crit', 1, 4, {'note': 'The scheme prices this line "[2+2]".'})],
                  'topic': 'physics-and-chemistry-8-1'},
    # The second line of the ask was read as an answer line.
    'Q8(b)(iii)': {'rows': [('pt', 1, 6)], 'topic': 'physics-and-chemistry-8-1',
                   'question': 'What is the maximum number of chloride ions that can surround (as its nearest '
                               'neighbours) a lithium ion in the crystal?'},
    'Q8(b)(iv)': {'topic': 'physics-and-chemistry-8-1'},
    'Q8(b)(v)': {'topic': 'physics-and-chemistry-8-1'},
    # One cell after (iv), five addends over five answers in order; (ii)'s answer is the completed equation set in
    # the reprint.
    'Q9(a)(i)': {'rows': [('pt', 0, 9, {'note': Q9A})]},
    'Q9(a)(ii)': {'rows': [('rp', 1, 9, {'note': Q9A})], 'picture': True,
                  'question': 'Copy and complete the equation for the reaction:'},
    'Q9(a)(iii)': {'rows': [('pt', 0, 9, {'note': Q9A})], 'lead': [STEAM], 'picture': True},
    'Q9(a)(iv)': {'rows': [('pt', 0, 3, {'note': Q9A}), ('pt', 1, 3)], 'lead': [STEAM], 'picture': True},
    # Line 0 is the paper's equation, set in the reprint.
    'Q9(b)(iv)': {'rows': [('pt', 1, 3), ('pt', 2, 3)],
                  'question': 'Identify the two bases in the following reaction: H3PO4 + H2O ⇌ H2PO4– + H3O+'},
    # (v)'s cell is printed "`[3]" and read into its line; (vi) has its own "[6]".
    'Q9(b)(v)': {'rows': [('pt', 0, 3, {'piece': 1, 'sep': '`'})]},
    # "the equations" are (ii)'s and (iv)'s, printed on the page.
    'Q9(b)(vi)': {'rows': [('pt', [0, 1], 6, {'note': 0})], 'picture': True,
                  'lead': ['The two given reactions in part (b) show the amphoteric nature of water.']},
    'Q10(a)(iii)': {'rows': [('any', [0], 2, [6, 3], {'sep': '/'})]},
    # "//": the colours of one indicator either side; "[3 marks if correct colours reversed]".
    'Q10(c)(ii)': {'rows': [('pt', 0, 3, {'piece': 1, 'sep': '//', 'route': 'phenolphthalein'}),
                            ('pt', 1, 3, {'piece': 1, 'sep': '//', 'route': 'phenolphthalein', 'note': 0}),
                            ('pt', 0, 3, {'piece': 2, 'sep': '//', 'route': 'methyl-orange'}),
                            ('pt', 1, 3, {'piece': 2, 'sep': '//', 'route': 'methyl-orange', 'note': 0})]},
    'Q11(a)(v)': {'lead': [ETHENE]},
    # "Any two" is printed at the right of the three lines, then "[6+3]".
    'Q11(a)(vii)': {'rows': [('any', [0, 1, 2], 2, [6, 3])], 'lead': [ETHENE]},
    # (i)'s cell "[4+3+2]" is printed on its last line; (ii) has its own "[6+3]".
    'Q11(b)(i)': {'rows': [('pt', 0, 4), ('pt', 1, 3), ('pt', 2, 2, {'piece': 1, 'sep': '['})]},
    'Q11(b)(ii)': {'rows': [('pt', 0, 6), ('pt', 1, 3)]},
    'Q12(c)(iii)': {'topic': 'physics-and-chemistry-8-1'},
    'Q12(c)(iv)': {'topic': 'physics-and-chemistry-8-1'},
}

# Q5(b)(i): the scheme fills Coulomb's law into its reprint, the five filled words priced [7+2+2+2+2]
# (the reader read "(b)" as a sub-letter until 8 Dec; settled by the coordinator after the helper's report).
LEDGER['Q5(b)(i)'] = {'rows': [('rpwords', [(1, 4), (1, 12), (2, 4), (2, 8), (2, 11)], 5, [7, 2, 2, 2, 2])]}

# Source-reviewed live context repairs, 15 December 2026. Every text fragment
# is lifted from the original paper; IDs, published rows and marks are unchanged.
LEDGER.setdefault('Q10(a)(i)', {}).update({'stem': [], 'picture': False, 'topic': 'physics-and-chemistry-8-2'})
LEDGER.setdefault('Q12(a)(iv)', {}).update({'stem': [], 'picture': False, 'topic': 'physics-and-chemistry-8-5'})
LEDGER.setdefault('Q12(a)(v)', {}).update({'stem': [], 'picture': False, 'topic': 'physics-and-chemistry-8-2'})
LEDGER.setdefault('Q2(b)(v)', {}).update({'stem': [], 'picture': False, 'topic': 'physics-and-chemistry-0-2'})
LEDGER.setdefault('Q3(a)(i)', {}).update({'stem': [], 'picture': False, 'topic': 'physics-and-chemistry-5-2'})
LEDGER.setdefault('Q3(b)(ii)', {}).update({'stem': [], 'picture': False, 'topic': 'physics-and-chemistry-5-3'})
LEDGER.setdefault('Q3(c)(ii)', {}).update({'stem': ['A converging lens has focal length f of 2 cm. An object u is placed 6 cm in front of '
          'the lens.'],
 'picture': False,
 'topic': 'physics-and-chemistry-5-4'})
LEDGER.setdefault('Q3(c)(iii)', {}).update({'rows': [['pt', 1, 6], ['pt', 2, 3]],
 'stem': ['A converging lens has focal length f of 2 cm. An object u is placed 6 cm in front of '
          'the lens.'],
 'picture': False,
 'topic': 'physics-and-chemistry-5-4'})
LEDGER.setdefault('Q4(b)(iv)', {}).update({'rows': [['any', [0, 1], 2, [1, 1]]],
 'stem': ['Some laboratory thermometers contain the liquid metal mercury (Hg).'],
 'picture': False,
 'topic': 'physics-and-chemistry-1-2'})
LEDGER.setdefault('Q5(a)(iv)', {}).update({'rows': [['pt', 0, 4], ['pt', 1, 2]],
 'stem': ['A mains powered television is rated at 0.091 kW when in use and 0.0005 kW when in '
          'standby mode.',
          'For the remainder of each day (21 hours) the television is in standby mode.'],
 'picture': False})
LEDGER.setdefault('Q5(b)(i)', {}).update({'rows': [['rpwords', [[1, 4], [1, 12], [2, 4], [2, 8], [2, 11]], 5, [7, 2, 2, 2, 2]]],
 'stem': ['The following terms are used in expressing Coulomb’s law of electrical forces: distance '
          'inversely product square two'],
 'picture': False,
 'topic': 'physics-and-chemistry-6-8',
 'keepStem': True})
LEDGER.setdefault('Q5(b)(ii)', {}).update({'stem': ['The diagram shows the plates of a charged parallel-plate capacitor.'],
 'picture': True,
 'topic': 'physics-and-chemistry-6-7'})
LEDGER.setdefault('Q5(b)(iii)', {}).update({'stem': ['The diagram shows the plates of a charged parallel-plate capacitor.'],
 'picture': True,
 'topic': 'physics-and-chemistry-6-7'})
LEDGER.setdefault('Q5(b)(iv)', {}).update({'stem': [], 'picture': False, 'topic': 'physics-and-chemistry-6-7'})
LEDGER.setdefault('Q6(b)(v)', {}).update({'picture': False, 'topic': 'physics-and-chemistry-6-18'})
LEDGER.setdefault('Q6(c)(ii)', {}).update({'rows': [['pt', 0, 2], ['pt', 1, 2]],
 'stem': [],
 'picture': False,
 'topic': 'physics-and-chemistry-1-3'})
LEDGER.setdefault('Q6(d)(v)', {}).update({'stem': ['During the radioactive decay of plutonium-238 a stream of alpha-particles is emitted.'],
 'picture': False,
 'topic': 'physics-and-chemistry-7-6'})
LEDGER.setdefault('Q6(d)(vi)', {}).update({'stem': ['During the radioactive decay of plutonium-238 a stream of alpha-particles is emitted.'],
 'picture': False,
 'topic': 'physics-and-chemistry-7-6'})
LEDGER.setdefault('Q7(l)', {}).update({'rows': [['rp', 1, 6, {'note': 'The scheme prices this equation "[4+2]".'}]],
 'picture': False,
 'question': 'Balance the following equation: FeCl₂ + Cl₂ → FeCl₃',
 'topic': 'physics-and-chemistry-8-5'})
LEDGER.setdefault('Q8(a)(iii)', {}).update({'rows': [['pt', 0, 2]], 'stem': [], 'picture': False, 'topic': 'physics-and-chemistry-8-0'})
LEDGER.setdefault('Q8(a)(v)', {}).update({'stem': [], 'picture': False, 'topic': 'physics-and-chemistry-8-0'})
LEDGER.setdefault('Q8(b)(i)', {}).update({'stem': ['You should use the information found on pages 79, 80 and 81 of the Formulae and Tables '
          'booklet when answering this question.',
          'The type of bonding in a compound is related to the electronegativity values of the '
          'elements it contains.'],
 'picture': True,
 'topic': 'physics-and-chemistry-8-0'})
LEDGER.setdefault('Q8(b)(ii)', {}).update({'rows': [['crit', 0, 4, {'note': 'The scheme prices this line "[2+2]".'}],
          ['crit', 1, 4, {'note': 'The scheme prices this line "[2+2]".'}]],
 'stem': [],
 'picture': False})
LEDGER.setdefault('Q8(b)(iii)', {}).update({'rows': [['pt', 1, 6]],
 'stem': ['The arrangement of ions in a crystal of lithium chloride is shown.'],
 'picture': True})
LEDGER.setdefault('Q9(a)(iii)', {}).update({'rows': [['pt',
           0,
           9,
           {'note': 'The scheme prices (i) to (iv) with one cell, "[9+9+9+3+3]", printed after '
                    '(iv).'}]],
 'stem': ['Steam (H₂O) reacts with magnesium (Mg) according to the following equation H₂O + Mg → '
          'MgO + X'],
 'question': 'Identify substance X.',
 'topic': 'physics-and-chemistry-8-3',
 'glue': False,
 'keepStem': True})

# Isolated reviewed source/scoring preview; never merge this preview branch.
LEDGER.setdefault('Q1(a)', {}).update({'rows': [['pt', 0, 6, {'note': 0, 'permittedMarks': [0, 3, 6]}]]})
LEDGER.setdefault('Q1(b)', {}).update({'rows': [['pt', 0, 6, {'note': 0, 'permittedMarks': [0, 3, 6]}]]})
LEDGER.setdefault('Q1(c)', {}).update({'rows': [['pt', 0, 6, {'note': 0, 'permittedMarks': [0, 3, 6]}]]})
LEDGER.setdefault('Q1(d)', {}).update({'rows': [['pt', 0, 6, {'note': 0, 'permittedMarks': [0, 3, 6]}]]})
LEDGER.setdefault('Q1(e)', {}).update({'rows': [['pt', 0, 6, {'note': 0, 'permittedMarks': [0, 3, 6]}]]})
LEDGER.setdefault('Q1(f)', {}).update({'rows': [['pt', 0, 6, {'note': 0, 'permittedMarks': [0, 3, 6]}]]})
LEDGER.setdefault('Q1(g)', {}).update({'rows': [['pt', 0, 6, {'note': 0, 'permittedMarks': [0, 3, 6]}]]})
LEDGER.setdefault('Q1(i)', {}).update({'rows': [['pt', 0, 6, {'note': 0, 'permittedMarks': [0, 3, 6]}]]})
LEDGER.setdefault('Q1(j)', {}).update({'rows': [['pt', 0, 6, {'note': 0, 'permittedMarks': [0, 3, 6]}]]})
LEDGER.setdefault('Q1(k)', {}).update({'rows': [['pt', 0, 6, {'note': 0, 'permittedMarks': [0, 3, 6]}]]})
LEDGER.setdefault('Q1(m)', {}).update({'rows': [['pt', 0, 6, {'note': 0, 'permittedMarks': [0, 3, 6]}]]})
LEDGER.setdefault('Q1(n)', {}).update({'rows': [['pt', 0, 6, {'note': 0, 'permittedMarks': [0, 3, 6]}]]})
LEDGER.setdefault('Q1(o)', {}).update({'rows': [['pt', 0, 6, {'note': 0, 'permittedMarks': [0, 3, 6]}]]})
LEDGER.setdefault('Q1(q)', {}).update({'rows': [['pt', 0, 6, {'note': 0, 'permittedMarks': [0, 3, 6]}]]})
LEDGER.setdefault('Q1(r)', {}).update({'rows': [['any', [0], 2, [4, 2], {'sep': ',', 'route': 'named processes'}],
          ['region',
           6,
           [[453, 191, 523, 205], [55, 204.5, 120, 218.5]],
           3,
           {'route': 'partial answer', 'permittedMarks': [0, 3], 'alone': True}]]})
LEDGER.setdefault('Q10(a)(i)', {}).update({'stem': [], 'picture': False, 'topic': 'physics-and-chemistry-8-2'})
LEDGER.setdefault('Q10(c)(ii)', {}).update({'rows': [['pt', 0, 3, {'piece': 1, 'sep': '//', 'route': 'phenolphthalein'}],
          ['pt', 1, 3, {'piece': 1, 'sep': '//', 'route': 'phenolphthalein', 'note': 0}],
          ['pt', 0, 3, {'piece': 2, 'sep': '//', 'route': 'methyl-orange'}],
          ['pt', 1, 3, {'piece': 2, 'sep': '//', 'route': 'methyl-orange', 'note': 0}],
          ['region',
           17,
           [[373.73602294921875, 536.0234375, 540.087646484375, 550.00341796875]],
           3,
           {'route': 'colours reversed', 'permittedMarks': [0, 3], 'alone': True}]]})
LEDGER.setdefault('Q10(c)(iii)', {}).update({'rows': [['pt', 0, 3, {'route': 'worked calculation'}],
          ['pt', 1, 3, {'route': 'worked calculation'}],
          ['pt', 2, 3, {'note': 0, 'route': 'worked calculation'}],
          ['region',
           17,
           [[111.89920043945312, 617.7440185546875, 291.4927062988281, 631.7239990234375]],
           6,
           {'route': 'formula only', 'permittedMarks': [0, 6], 'alone': True}]]})
LEDGER.setdefault('Q11(a)(ii)', {}).update({'rows': [['pt', 0, 6, {'note': 0, 'permittedMarks': [0, 3, 6]}]]})
LEDGER.setdefault('Q11(b)(iv)', {}).update({'rows': [['pt', 0, 6, {'note': 0, 'permittedMarks': [0, 3, 6]}]]})
LEDGER.setdefault('Q12(a)(iv)', {}).update({'stem': [], 'picture': False, 'topic': 'physics-and-chemistry-8-5'})
LEDGER.setdefault('Q12(a)(v)', {}).update({'stem': [], 'picture': False, 'topic': 'physics-and-chemistry-8-2'})
LEDGER.setdefault('Q12(b)(ii)', {}).update({'rows': [['pt', 0, 6, {'note': 0, 'permittedMarks': [0, 3, 6]}]]})
LEDGER.setdefault('Q12(b)(iii)', {}).update({'rows': [['pt', 0, 6, {'note': 0, 'permittedMarks': [0, 3, 6]}]]})
LEDGER.setdefault('Q12(c)(iv)', {}).update({'rows': [['pt', 0, 6, {'note': 0, 'permittedMarks': [0, 3, 6]}]]})
LEDGER.setdefault('Q12(c)(v)', {}).update({'rows': [['pt', 0, 6, {'note': 0, 'permittedMarks': [0, 3, 6]}]]})
LEDGER.setdefault('Q2(a)(i)', {}).update({'rows': [['pt', 0, 5, {'note': 0, 'permittedMarks': [0, 3, 5]}]]})
LEDGER.setdefault('Q2(a)(iii)', {}).update({'rows': [['pt', 0, 6, {'note': 0, 'permittedMarks': [0, 3, 6]}]]})
LEDGER.setdefault('Q2(b)(v)', {}).update({'stem': [], 'picture': False, 'topic': 'physics-and-chemistry-0-2'})
LEDGER.setdefault('Q3(a)(i)', {}).update({'stem': [], 'picture': False, 'topic': 'physics-and-chemistry-5-2'})
LEDGER.setdefault('Q3(a)(ii)', {}).update({'rows': [['pt', 0, 3], ['pt', 1, 3], ['pt', 2, 3, {'note': 0, 'permittedMarks': [0, 2, 3]}]]})
LEDGER.setdefault('Q3(b)(ii)', {}).update({'stem': [], 'picture': False, 'topic': 'physics-and-chemistry-5-3'})
LEDGER.setdefault('Q3(c)(i)', {}).update({'rows': [['pt', 0, 3, {'route': 'drawn rays'}],
          ['pt', 1, 3, {'note': 0, 'route': 'drawn rays'}],
          ['region',
           8,
           [[408.0032653808594, 484.9542541503906, 542.6513671875, 498.9342346191406]],
           3,
           {'route': 'partial answer', 'permittedMarks': [0, 3], 'alone': True}]]})
LEDGER.setdefault('Q3(c)(ii)', {}).update({'stem': ['A converging lens has focal length f of 2 cm. An object u is placed 6 cm in front of '
          'the lens.'],
 'picture': False,
 'topic': 'physics-and-chemistry-5-4'})
LEDGER.setdefault('Q3(c)(iii)', {}).update({'stem': ['A converging lens has focal length f of 2 cm. An object u is placed 6 cm in front of '
          'the lens.'],
 'picture': False,
 'topic': 'physics-and-chemistry-5-4'})
LEDGER.setdefault('Q4(a)(iv)', {}).update({'rows': [['pt', 0, 2, {'route': 'written method'}],
          ['pt', 1, 2, {'note': 0, 'route': 'written method'}],
          ['region',
           9,
           [[111.90139770507812, 292.65936279296875, 419.545654296875, 306.63934326171875]],
           4,
           {'route': 'labelled diagram', 'permittedMarks': [0, 4]}]]})
LEDGER.setdefault('Q4(b)(iv)', {}).update({'stem': ['Some laboratory thermometers contain the liquid metal mercury (Hg).'],
 'picture': False,
 'topic': 'physics-and-chemistry-1-2'})
LEDGER.setdefault('Q5(a)(iv)', {}).update({'stem': ['A mains powered television is rated at 0.091 kW when in use and 0.0005 kW when in '
          'standby mode.',
          'Calculate the number of kilowatt hours (kW h) consumed by the television when used for '
          '3 hours each day.',
          'For the remainder of each day (21 hours) the television is in standby mode.'],
 'picture': False})
LEDGER.setdefault('Q5(b)(i)', {}).update({'stem': ['The following terms are used in expressing Coulomb’s law of electrical forces: distance '
          'inversely product square two'],
 'picture': True,
 'topic': 'physics-and-chemistry-6-8',
 'keepStem': True,
 'picturePage': 6})
LEDGER.setdefault('Q5(b)(ii)', {}).update({'stem': ['The diagram shows the plates of a charged parallel-plate capacitor.'],
 'picture': True,
 'topic': 'physics-and-chemistry-6-7'})
LEDGER.setdefault('Q5(b)(iii)', {}).update({'stem': ['The diagram shows the plates of a charged parallel-plate capacitor.'],
 'picture': True,
 'topic': 'physics-and-chemistry-6-7'})
LEDGER.setdefault('Q5(b)(iv)', {}).update({'stem': [], 'picture': False, 'topic': 'physics-and-chemistry-6-7'})
LEDGER.setdefault('Q6(b)(i)', {}).update({'rows': [['pt', 0, 6, {'note': 0, 'permittedMarks': [0, 3, 6]}]]})
LEDGER.setdefault('Q6(b)(ii)', {}).update({'rows': [['pt', 0, 6, {'note': 0, 'permittedMarks': [0, 3, 6]}]]})
LEDGER.setdefault('Q6(b)(v)', {}).update({'picture': False, 'topic': 'physics-and-chemistry-6-18'})
LEDGER.setdefault('Q6(c)(ii)', {}).update({'stem': [], 'picture': False, 'topic': 'physics-and-chemistry-1-3'})
LEDGER.setdefault('Q6(d)(i)', {}).update({'rows': [['pt', 0, 6, {'note': 0, 'permittedMarks': [0, 3, 6]}]]})
LEDGER.setdefault('Q6(d)(v)', {}).update({'stem': ['During the radioactive decay of plutonium-238 a stream of alpha-particles is emitted.'],
 'picture': False,
 'topic': 'physics-and-chemistry-7-6'})
LEDGER.setdefault('Q6(d)(vi)', {}).update({'stem': ['During the radioactive decay of plutonium-238 a stream of alpha-particles is emitted.'],
 'picture': False,
 'topic': 'physics-and-chemistry-7-6'})
LEDGER.setdefault('Q7(g)', {}).update({'rows': [['pt', 0, 6, {'note': 0, 'permittedMarks': [0, 3, 6]}]]})
LEDGER.setdefault('Q7(i)', {}).update({'rows': [['pt', 0, 6, {'note': 0, 'permittedMarks': [0, 3, 6]}]]})
LEDGER.setdefault('Q7(l)', {}).update({'picture': False,
 'question': 'Balance the following equation: FeCl₂ + Cl₂ → FeCl₃',
 'topic': 'physics-and-chemistry-8-5'})
LEDGER.setdefault('Q7(m)', {}).update({'rows': [['pt', 0, 4, {'route': 'worked calculation'}],
          ['pt', 1, 2, {'note': 0, 'route': 'worked calculation'}],
          ['region',
           13,
           [[409.2574462890625, 556.603759765625, 542.6043090820312, 570.583740234375]],
           3,
           {'route': 'partial answer', 'permittedMarks': [0, 3], 'alone': True}]]})
LEDGER.setdefault('Q7(o)', {}).update({'rows': [['pt', 0, 6, {'note': 0, 'permittedMarks': [0, 3, 6]}]]})
LEDGER.setdefault('Q7(p)', {}).update({'rows': [['pt', 0, 6, {'note': 0, 'permittedMarks': [0, 3, 6]}]]})
LEDGER.setdefault('Q7(r)', {}).update({'rows': [['pt', 0, 6, {'note': 0, 'permittedMarks': [0, 3, 6]}]]})
LEDGER.setdefault('Q8(a)(iii)', {}).update({'stem': [], 'picture': False, 'topic': 'physics-and-chemistry-8-0'})
LEDGER.setdefault('Q8(a)(v)', {}).update({'stem': [], 'picture': False, 'topic': 'physics-and-chemistry-8-0'})
LEDGER.setdefault('Q8(b)(i)', {}).update({'stem': ['You should use the information found on pages 79, 80 and 81 of the Formulae and Tables '
          'booklet when answering this question.',
          'The type of bonding in a compound is related to the electronegativity values of the '
          'elements it contains.'],
 'picture': True,
 'topic': 'physics-and-chemistry-8-0'})
LEDGER.setdefault('Q8(b)(ii)', {}).update({'stem': [], 'picture': False})
LEDGER.setdefault('Q8(b)(iii)', {}).update({'stem': ['The arrangement of ions in a crystal of lithium chloride is shown.'], 'picture': True})
LEDGER.setdefault('Q9(a)(iii)', {}).update({'stem': ['Steam (H₂O) reacts with magnesium (Mg) according to the following equation H₂O + Mg → '
          'MgO + X'],
 'question': 'Identify substance X.',
 'topic': 'physics-and-chemistry-8-3',
 'glue': False,
 'keepStem': True})
LEDGER.setdefault('Q9(b)(i)', {}).update({'rows': [['pt', 0, 6, {'note': 0, 'permittedMarks': [0, 3, 6]}]]})
LEDGER.setdefault('Q9(b)(vi)', {}).update({'rows': [['pt', [0, 1], 6, {'note': 0, 'permittedMarks': [0, 3, 6]}]]})

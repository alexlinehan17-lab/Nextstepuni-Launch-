"""Physics and Chemistry 2025 Ordinary Level: the units the scheme's cells do not settle on their own.

Read against the scheme (LC023GLP000EV, 24 pages) and the paper (16 pages), each region rendered and looked at
on 8 December 2026. Every row is a line, or a piece of a line, the scheme prints; every mark is the scheme's cell.

The page footer "Leaving Certificate, 2025" is read as an answer line after the last part on most scheme pages;
the rows below name only the answer lines. A cell printed after several parts is laid on their answers in order,
as the reader does for the other letters of this paper (Q2(b), Q3(a), Q3(b), Q4(a), Q9(a), Q10(a), Q12(a)).
A list of interchangeable answers ("State two ...", a matching table) is a menu: the first correct answer earns
the first addend, the SEC's own words for this item type in the older Ordinary schemes ("first three correct
...3×7, second three correct ...3×2", 2017 Q5(d)).
"""
Q2A = 'The scheme prices (i) to (iv) with one cell, "(8+8+4+2+2)", printed after (iv).'
Q6A = 'The scheme prices (i) to (vi) with one cell, "(9+8+8+2+2+2+2)", printed after (vi).'
G4 = 'The scheme prices the six points "(6 × 1)", and "(max 9 marks to be awarded if graph paper not used)".'
G6 = 'The scheme adds "(max 6 marks to be awarded if graph paper not used)".'
RES = 'The diagram shows a 5 Ω and a 10 Ω resistor in a circuit with a 12 V supply.'
PAINT = ('Paint can A of mass 9.0 kg slides towards paint can B of mass 6.0 kg. Both cans are moving in the same '
         'direction along a smooth floor. A has an initial velocity of 0.55 m s—1 and B has an initial velocity of '
         '0.35 m s—1. The velocity of A after the collision is 0.45 m s—1.')
AFTER = 'After the cans collide they continue to move in the same direction.'
PLATES = ('The image shows the path of positively charged alpha-particles, emitted by a radioactive substance, as they '
          'pass through a pair of oppositely charged plates.')
BROMINE = 'Analysis of a sample of bromine atoms concluded that 50.7% of the atoms were Br and the rest were Br.'
CELL9 = ('The image on the right shows an apparatus that can be used to carry out electrolysis of acidified water '
         'using inert electrodes.')
CEMENT = ('During the manufacture of cement, calcium carbonate (CaCO3) decomposes, when heated, to produce calcium '
          'oxide (CaO) according to the equation:')

LEDGER = {
    # The rubric lines read as answers.
    'Q1': {'skip': 'the question\'s rubric, "Answer eleven parts"'},
    'Q6': {'skip': 'the question\'s rubric, "Answer any two of the parts"'},
    'Q7': {'skip': 'the question\'s rubric, "Any eleven parts"'},
    'Q12': {'skip': 'the question\'s rubric, "Answer any two of parts"'},
    'Q1(g)': {'topic': 'physics-and-chemistry-5-2'},
    'Q1(k)': {'rows': [('pt', 0, 6, {'note': 0})]},
    # The scheme answers with a sketch and no words.
    'Q1(l)': {'rows': [('ask', 6, {'note': 'The scheme answers with a sketch, priced "(6)" and "[accept partial answer for 3]".'})],
              'solution': {'page': 6, 'rect': (80, 72, 150, 150),
                           'alt': 'The marking scheme\'s sketch: four straight parallel wavefronts reach a barrier with a '
                                  'narrow gap, and curved wavefronts spread out from the gap on the other side.'}},
    # One difference, its two halves joined by "/".
    'Q1(r)': {'rows': [('pt', [0, 1], 6, {'note': 0})]},
    # Line 0 of (i), "y", is a stray glyph of the stacked fraction s/t.
    'Q2(a)(i)': {'rows': [('pt', 1, 8, {'note': Q2A})]},
    'Q2(a)(ii)': {'rows': [('pt', 0, 8, {'note': Q2A})], 'topic': 'physics-and-chemistry-0-2'},
    'Q2(a)(iii)': {'rows': [('pt', 0, 4, {'note': Q2A})]},
    'Q2(a)(iv)': {'rows': [('pt', 0, 2, {'note': Q2A}), ('pt', 1, 2)]},
    # Three items, each printed for two methods either side of "//"; "[any two] (8+4)". Each line is one option.
    'Q2(c)(i)': {'rows': [('any', [0, 1, 2], 2, [8, 4], {'sep': ';'})]},
    'Q2(c)(ii)': {'rows': [('any', [0], 1, [6])], 'topic': 'physics-and-chemistry-0-4'},
    # "the underlined term" is seen only on the page.
    'Q3(b)(i)': {'picture': True},
    # The diagram is a concave mirror.
    'Q3(c)(i)': {'topic': 'physics-and-chemistry-5-1'},
    'Q3(c)(ii)': {'rows': [('pt', 0, 2)], 'picture': True, 'topic': 'physics-and-chemistry-5-1'},
    # Lines 3-11 are the scheme's sample graph's axis labels.
    'Q4(b)(i)': {'topic': 'physics-and-chemistry-1-2'},
    'Q4(b)(ii)': {'rows': [('crit', 0, 3), ('crit', 1, 6, {'note': G4}), ('crit', 2, 6)],
                  'topic': 'physics-and-chemistry-1-3'},
    'Q4(b)(iii)': {'rows': [('pt', 0, 9, {'note': 0})], 'topic': 'physics-and-chemistry-1-3'},
    # One "(any one)" list of "/" alternatives wrapped over three lines.
    'Q4(c)(i)': {'rows': [('pt', [0, 1, 2], 8, {'piece': 1, 'sep': '(any one)'})]},
    'Q4(c)(ii)': {'rows': [('pt', 0, 4)]},
    # "the charges" are seen only in the image.
    'Q5(a)(i)': {'picture': True},
    'Q5(a)(iii)': {'topic': 'physics-and-chemistry-6-4'},
    'Q5(a)(iv)': {'topic': 'physics-and-chemistry-6-4'},
    'Q5(b)(iii)': {'lead': [RES]},
    'Q5(b)(v)': {'lead': [RES]},
    'Q5(b)(vi)': {'lead': [RES]},
    'Q5(b)(vii)': {'rows': [('pt', 0, 6, {'note': 0})], 'lead': [RES]},
    # (ii)'s answer is one statement wrapped after its "/".
    'Q6(a)(i)': {'rows': [('pt', 0, 9, {'note': Q6A})]},
    'Q6(a)(ii)': {'rows': [('pt', [0, 1], 8, {'note': Q6A})]},
    'Q6(a)(iii)': {'rows': [('pt', 0, 8, {'note': Q6A})], 'picture': True},
    'Q6(a)(iv)': {'rows': [('pt', 0, 2, {'note': Q6A})], 'lead': [PAINT], 'picture': True},
    'Q6(a)(v)': {'rows': [('pt', 0, 2, {'note': Q6A})], 'picture': True},
    'Q6(a)(vi)': {'rows': [('pt', 0, 2, {'note': Q6A}), ('pt', 1, 2)], 'lead': [PAINT, AFTER], 'picture': True},
    'Q6(b)(i)': {'topic': 'physics-and-chemistry-6-12'},
    # "800" on line 0 is the sample graph's axis label; lines 4-10 are the rest of its labels.
    'Q6(b)(ii)': {'rows': [('crit', 0, 3, {'piece': 2, 'sep': '800'}), ('crit', 1, 6), ('crit', 3, 3, {'note': G6})]},
    'Q6(b)(iii)': {'rows': [('pt', 0, 6)], 'picture': True},
    'Q6(b)(iv)': {'rows': [('pt', 0, 6, {'note': 0})], 'picture': True},
    'Q6(c)(ii)': {'rows': [('any', [0], 1, [6], {'sep': '/'})]},
    'Q6(d)(ii)': {'rows': [('any', [0], 2, [3, 3], {'sep': ','})], 'picture': True},
    'Q6(d)(iv)': {'lead': [PLATES], 'picture': True},
    'Q6(d)(v)': {'rows': [('pt', 0, 6)], 'picture': True},
    'Q7(c)': {'rows': [('any', [0], 1, [6], {'sep': ','})], 'topic': 'physics-and-chemistry-8-0'},
    'Q7(d)': {'rows': [('any', [0], 1, [6], {'sep': ','})]},
    'Q7(f)': {'rows': [('any', [0], 1, [6], {'sep': ','})]},
    # The scheme reprints the list and strikes out aluminium, boron and sulfur; the two left are the answer.
    'Q7(g)': {'rows': [('pt', 0, 4, {'piece': 3, 'sep': ' '}),
                       ('pt', 0, 2, {'piece': 5, 'sep': ' ',
                                     'note': 'The scheme strikes out the other three and prices the two left "(4 + 2)".'})],
              'question': 'Select the two transition metals from the following list of elements: '
                          'aluminium boron chromium sulfur iron', 'topic': 'physics-and-chemistry-8-0'},
    'Q7(i)': {'rows': [('pt', 0, 6, {'note': 'The scheme prices this equation "(3+3)", for the two terms it sets in bold.'})],
              'picture': True},
    'Q7(k)': {'rows': [('ask', 6, {'note': 'The scheme draws the structure and prices it "(6)".'})],
              'solution': {'page': 13, 'rect': (82, 569, 152, 620),
                           'alt': 'The marking scheme draws the structural formula of propene: a chain of three carbon '
                                  'atoms with a double bond between the second and third, the first carbon bonded to '
                                  'three hydrogen atoms, the second to one and the third to two.'}},
    'Q7(m)': {'rows': [('pt', 0, 6, {'note': 0})]},
    'Q7(n)': {'topic': 'physics-and-chemistry-8-5'},
    # The structure to copy is printed on the paper; the scheme draws it with the C=O circled.
    'Q7(r)': {'rows': [('ask', 6, {'note': 'The scheme draws the structure with the group circled, priced "(6)".'})],
              'solution': {'page': 14, 'rect': (136, 323, 200, 374),
                           'alt': 'The marking scheme draws the structural formula of ethanal: a CH3 group bonded to a '
                                  'carbon atom that carries one hydrogen atom and a double-bonded oxygen atom, with a red '
                                  'ring drawn round the C=O. The end of the line of text above shows at its top left.'},
              'picture': True},
    # The two romans are printed inline in the letter's one sentence.
    'Q8(a)': {'question': 'What is meant by (i) the atomic number and (ii) the mass number of an atom of an element?'},
    'Q8(b)(ii)': {'topic': 'physics-and-chemistry-8-1'},
    'Q8(b)(iii)': {'rows': [('any', [0, 1], 2, [4, 2], {'sep': '/'})], 'topic': 'physics-and-chemistry-8-1'},
    'Q8(c)': {'skip': 'the stem\'s nuclide symbols, read as lines'},
    'Q8(c)(i)': {'rows': [('pt', 0, 6)]},
    # Lines 2-8 are the next lead-in and (iii)'s reprint, read with their nuclide symbols.
    'Q8(c)(ii)': {'rows': [('any', [0, 1], 2, [8, 4])], 'picture': True},
    'Q8(c)(iii)': {'rows': [('pt', 1, 6)], 'lead': [BROMINE], 'picture': True},
    # The calculation is a stacked fraction the reader splits into a note and a garbled line.
    'Q8(c)(iv)': {'rows': [('ask', 6, {'note': 'The scheme prints the calculation as a fraction, priced "(6)".'})],
                  'solution': {'page': 15, 'rect': (108, 531, 250, 559),
                               'alt': 'The marking scheme\'s calculation: 79 times 50.7 plus 81 times 49.3, all over 100, '
                                      'equals 79.986.'},
                  'lead': [BROMINE], 'picture': True},
    'Q9(b)(ii)': {'rows': [('any', [0], 1, [6], {'sep': '/'})]},
    'Q9(b)(iv)': {'lead': [CELL9], 'picture': True},
    'Q9(b)(v)': {'rows': [('pt', 0, 6), ('pt', 1, 6)], 'picture': True},
    'Q10(a)(i)': {'qfigure': {'page': 12, 'rect': (430, 66, 548, 324),
                              'alt': 'Two pieces of glassware: on the left, labelled A, a long thin upright glass tube with '
                                     'a bulb part-way down and a mark near its top; on the right, labelled B, a vessel with '
                                     'a wide flat base narrowing to a short neck.',
                              'labels': [('A', 'the long thin tube with a bulb part-way down, on the left', True),
                                         ('B', 'the wide-based vessel with a short neck, on the right', True)]}},
    'Q10(c)(ii)': {'rows': [('pt', 0, 6)]},
    # Line 0, "p y", is a stray from the stacked fractions; the last line carries the scheme's own bracket.
    'Q10(c)(iii)': {'rows': [('pt', 1, 3), ('pt', 2, 3),
                             ('pt', 3, 3, {'piece': 1, 'sep': '[',
                                           'note': 'The scheme adds "[award 4 marks for formula if not other marks awarded]".'})],
                    'lead': ['The volume of 0.18 M hydrochloric acid used in Titration 2 neutralised 25 cm3 of the '
                             'potassium hydroxide solution.']},
    'Q10(c)(iv)': {'rows': [('pt', 0, 6, {'note': 0})]},
    # "the underlined terms" are seen only on the page.
    'Q11(a)(i)': {'picture': True},
    'Q11(a)(iii)': {'rows': [('ask', 3, {'note': 'The scheme draws the structure and prices it "(3)".'})],
                    'solution': {'page': 19, 'rect': (108, 172, 165, 222),
                                 'alt': 'The marking scheme draws the structural formula of methane: one carbon atom '
                                        'bonded to four hydrogen atoms.'}},
    'Q11(c)(iii)': {'rows': [('pt', 0, 6)]},
    # The scheme reprints the table with each term in a third column; the D and F rows wrap, so their lines are
    # cut. The completed table is shown as the solution.
    'Q12(b)(i)': {'rows': [('any', [0, 1, 2, 3, 7, 8, 11], 7, [6, 5, 2, 2, 2, 2, 2])],
                  'solution': {'page': 20, 'rect': (70, 322, 525, 545),
                               'alt': 'The marking scheme\'s completed table: the seven descriptions, A to G, each with '
                                      'its matching term printed in a third column.'},
                  'picture': True, 'topic': 'physics-and-chemistry-8-0'},
    'Q12(b)(ii)': {'rows': [('ask', 6, {'note': 'The scheme draws the molecule and prices it "(6)".'})],
                   'solution': {'page': 20, 'rect': (108, 588, 182, 657),
                                'alt': 'The marking scheme draws a BF3 molecule: a boron atom at the centre bonded to '
                                       'three fluorine atoms spread evenly around it.'},
                   'topic': 'physics-and-chemistry-8-1'},
    'Q12(b)(iii)': {'rows': [('pt', 0, 6)], 'topic': 'physics-and-chemistry-8-1'},
    # Lines 1-5 of (i) are (ii)'s lead-in and the equation, then the data note.
    'Q12(c)(i)': {'rows': [('pt', 0, 6)]},
    'Q12(c)(ii)': {'rows': [('pt', 0, 6)], 'picture': True,
                   'lead': ['Concrete blocks are formed from the reaction between cement and other natural materials.',
                            CEMENT]},
    'Q12(c)(iv)': {'lead': [CEMENT], 'picture': True},
    'Q12(c)(v)': {'rows': [('pt', 0, 6)], 'lead': [CEMENT], 'picture': True},
}

# 8 Dec 2026 (coordinator): the reprinted "(Avogadro's constant = ...)" line is question data, not working; since
# the reader reads a bracketed line with "=" as working, the row is named.
LEDGER['Q7(h)'] = {**LEDGER.get('Q7(h)', {}), 'rows': [('pt', 1, 6, {'note': 0})]}

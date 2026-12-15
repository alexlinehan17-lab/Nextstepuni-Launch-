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

# Source-reviewed live context repairs, 15 December 2026. Every text fragment
# is lifted from the original paper; IDs, published rows and marks are unchanged.
LEDGER.setdefault('Q1(l)', {}).update({'rows': [['ask',
           6,
           {'note': 'The scheme answers with a sketch, priced "(6)" and "[accept partial answer '
                    'for 3]".'}]],
 'solution': {'page': 6,
              'rect': [80, 72, 150, 150],
              'alt': "The marking scheme's sketch: four straight parallel wavefronts reach a "
                     'barrier with a narrow gap, and curved wavefronts spread out from the gap on '
                     'the other side.'},
 'picture': False,
 'topic': 'physics-and-chemistry-5-5'})
LEDGER.setdefault('Q10(b)(iv)', {}).update({'stem': ['Exactly 25.0 cm³ of a solution of potassium hydroxide (KOH) was delivered by A into B '
          'in preparation for a titration. A',
          'burette was prepared and filled with a solution of hydrochloric acid (HCl).',
          'A white tile was placed under B and a few drops of another solution Z added.'],
 'picture': True,
 'topic': 'physics-and-chemistry-8-2'})
LEDGER.setdefault('Q10(b)(v)', {}).update({'stem': ['Exactly 25.0 cm³ of a solution of potassium hydroxide (KOH) was delivered by A into B '
          'in preparation for a titration. A',
          'burette was prepared and filled with a solution of hydrochloric acid (HCl).',
          'A white tile was placed under B and a few drops of another solution Z added.'],
 'picture': True,
 'topic': 'physics-and-chemistry-8-2'})
LEDGER.setdefault('Q10(c)(iii)', {}).update({'rows': [['pt', 1, 3],
          ['pt', 2, 3],
          ['pt',
           3,
           3,
           {'piece': 1,
            'sep': '[',
            'note': 'The scheme adds "[award 4 marks for formula if not other marks awarded]".'}]],
 'stem': ['Exactly 25.0 cm³ of a solution of potassium hydroxide (KOH) was delivered by A into B '
          'in preparation for a titration.',
          'The equation for the reaction between hydrochloric acid (HCl) and potassium hydroxide '
          '(KOH) is: HCl + KOH → KCl + H₂O A student recorded the following data from the burette '
          'containing the acid, HCl. Volume of HCl in burette Titration 1 Titration 2 at start 0.0 '
          'cm³ 19.7 cm³ at end 19.7 cm³ 39.1 cm³ The volume of 0.18 M hydrochloric acid used in '
          'Titration 2 neutralised 25 cm³ of the potassium hydroxide solution.'],
 'picture': True,
 'topic': 'physics-and-chemistry-8-2'})
LEDGER.setdefault('Q10(c)(iv)', {}).update({'rows': [['pt', 0, 6, {'note': 0}]],
 'stem': ['The equation for the reaction between hydrochloric acid (HCl) and potassium hydroxide '
          '(KOH) is: HCl + KOH → KCl + H₂O'],
 'picture': True,
 'topic': 'physics-and-chemistry-8-2'})
LEDGER.setdefault('Q12(a)(ii)', {}).update({'stem': [], 'picture': False, 'topic': 'physics-and-chemistry-8-5'})
LEDGER.setdefault('Q12(a)(iii)', {}).update({'stem': [], 'picture': False, 'topic': 'physics-and-chemistry-8-5'})
LEDGER.setdefault('Q12(a)(iv)', {}).update({'stem': [], 'picture': False, 'topic': 'physics-and-chemistry-8-5'})
LEDGER.setdefault('Q2(a)(iv)', {}).update({'rows': [['pt',
           0,
           2,
           {'note': 'The scheme prices (i) to (iv) with one cell, "(8+8+4+2+2)", printed after '
                    '(iv).'}],
          ['pt', 1, 2]],
 'stem': [],
 'picture': False,
 'topic': 'physics-and-chemistry-0-9',
 'qfigure': {'page': 3,
             'rect': [83, 97, 406, 151],
             'alt': 'The examination paper states that kinetic energy can be calculated using the '
                    'equation below and prints K.E. = one half m v squared, with a proper stacked '
                    'one-half fraction.'}})
LEDGER.setdefault('Q2(b)(i)', {}).update({'stem': ['an athlete of mass 68 kg taking part in a long jump.',
          'the athlete accelerates from a constant velocity of 6.1 m s⁻¹ to 7.3 m s⁻¹ in 2.0 '
          'seconds.'],
 'picture': False,
 'topic': 'physics-and-chemistry-0-2'})
LEDGER.setdefault('Q2(b)(ii)', {}).update({'stem': ['an athlete of mass 68 kg taking part in a long jump.',
          'the athlete accelerates from a constant velocity of 6.1 m s⁻¹ to 7.3 m s⁻¹ in 2.0 '
          'seconds.'],
 'picture': False,
 'topic': 'physics-and-chemistry-0-2'})
LEDGER.setdefault('Q2(b)(iii)', {}).update({'stem': ['an athlete of mass 68 kg taking part in a long jump.',
          'the athlete accelerates from a constant velocity of 6.1 m s⁻¹ to 7.3 m s⁻¹ in 2.0 '
          'seconds.'],
 'picture': False,
 'topic': 'physics-and-chemistry-0-9'})
LEDGER.setdefault('Q3(a)(i)', {}).update({'stem': ['plane mirror.'], 'picture': True, 'topic': 'physics-and-chemistry-5-0'})
LEDGER.setdefault('Q3(a)(ii)', {}).update({'stem': [], 'picture': False, 'topic': 'physics-and-chemistry-5-0'})
LEDGER.setdefault('Q5(a)(iv)', {}).update({'stem': ['The image shows a pair of point charges.',
          'The force between the two‐point charges is 0.40 N.'],
 'picture': False})
LEDGER.setdefault('Q5(b)(i)', {}).update({'stem': ["The following terms are used in stating Ohm's law: potential difference (voltage)",
          'constant conductor current'],
 'picture': True,
 'topic': 'physics-and-chemistry-6-11',
 'keepStem': True})
LEDGER.setdefault('Q5(b)(iv)', {}).update({'stem': [], 'picture': True, 'topic': 'physics-and-chemistry-6-11'})
LEDGER.setdefault('Q5(b)(v)', {}).update({'stem': ['The diagram shows a 5 Ω and a 10 Ω resistor in a circuit with a 12 V supply.'],
 'picture': True,
 'topic': 'physics-and-chemistry-6-11'})
LEDGER.setdefault('Q6(a)(v)', {}).update({'rows': [['pt',
           0,
           2,
           {'note': 'The scheme prices (i) to (vi) with one cell, "(9+8+8+2+2+2+2)", printed after '
                    '(vi).'}]],
 'stem': ['Paint can A of mass 9.0 kg slides towards paint can B of mass 6.0 kg. Both cans are '
          'moving in the same direction along a smooth floor. A has an initial velocity of 0.55 m '
          's⁻¹ and B has an initial velocity of 0.35 m s⁻¹. The velocity of A after the collision '
          'is 0.45 m s⁻¹.',
          'After the cans collide they continue to move in the same direction.'],
 'topic': 'physics-and-chemistry-0-3'})
LEDGER.setdefault('Q6(b)(iii)', {}).update({'rows': [['pt', 0, 6]],
 'stem': ['An air fryer uses the heating effect of an electric current to prepare a range of '
          'foods. The table below indicates the electrical energy converted over a six‐minute '
          'period by an air fryer. Time (minutes) 0 1 2 3 4 5 6 Energy (kJ) 0 150 300 450 600 750 '
          '900'],
 'topic': 'physics-and-chemistry-6-8'})
LEDGER.setdefault('Q6(b)(iv)', {}).update({'rows': [['pt', 0, 6, {'note': 0}]],
 'stem': ['An air fryer uses the heating effect of an electric current to prepare a range of '
          'foods. The table below indicates the electrical energy converted over a six‐minute '
          'period by an air fryer. Time (minutes) 0 1 2 3 4 5 6 Energy (kJ) 0 150 300 450 600 750 '
          '900'],
 'topic': 'physics-and-chemistry-6-8'})
LEDGER.setdefault('Q6(d)(iii)', {}).update({'stem': ['The image shows the path of positively charged alpha‐particles, emitted by a '
          'radioactive substance, as they pass through a pair of oppositely charged plates.'],
 'picture': False,
 'topic': 'physics-and-chemistry-7-6'})
LEDGER.setdefault('Q9(b)(ii)', {}).update({'rows': [['any', [0], 1, [6], {'sep': '/'}]],
 'stem': ['Both oxidation and reduction occur during the process of the electrolysis of acidified '
          'water.'],
 'question': 'Suggest a suitable material for use as the inert electrodes.',
 'picture': False,
 'topic': 'physics-and-chemistry-8-3'})
LEDGER.setdefault('Q9(b)(v)', {}).update({'rows': [['pt', 0, 6], ['pt', 1, 6]],
 'stem': ['Both oxidation and reduction occur during the process of the electrolysis of acidified '
          'water. The image on the right shows an apparatus that can be used to carry out '
          'electrolysis of acidified water using inert electrodes.'],
 'topic': 'physics-and-chemistry-8-3'})

# Isolated reviewed source/scoring preview; never merge this preview branch.
LEDGER.setdefault('Q1(a)', {}).update({'rows': [['pt', 0, 6, {'note': 0, 'permittedMarks': [0, 3, 6]}]]})
LEDGER.setdefault('Q1(b)', {}).update({'rows': [['pt', 0, 6, {'note': 0, 'permittedMarks': [0, 3, 6]}]]})
LEDGER.setdefault('Q1(d)', {}).update({'rows': [['pt', 0, 6, {'note': 0, 'permittedMarks': [0, 3, 6]}]]})
LEDGER.setdefault('Q1(e)', {}).update({'rows': [['pt', 0, 6, {'note': 0, 'permittedMarks': [0, 3, 6]}]]})
LEDGER.setdefault('Q1(f)', {}).update({'rows': [['pt', 0, 6, {'note': 0, 'permittedMarks': [0, 3, 6]}]]})
LEDGER.setdefault('Q1(g)', {}).update({'rows': [['pt', 0, 6, {'note': 0, 'permittedMarks': [0, 3, 6]}]]})
LEDGER.setdefault('Q1(h)', {}).update({'rows': [['pt', 0, 6, {'note': 0, 'permittedMarks': [0, 3, 6]}]]})
LEDGER.setdefault('Q1(i)', {}).update({'rows': [['pt', 0, 6, {'note': 0, 'permittedMarks': [0, 3, 6]}]]})
LEDGER.setdefault('Q1(j)', {}).update({'rows': [['pt', 0, 6, {'note': 0, 'permittedMarks': [0, 3, 6]}]]})
LEDGER.setdefault('Q1(k)', {}).update({'rows': [['pt', 0, 6, {'note': 0, 'permittedMarks': [0, 3, 6]}]]})
LEDGER.setdefault('Q1(l)', {}).update({'picture': False,
 'topic': 'physics-and-chemistry-5-5',
 'rows': [['ask',
           6,
           {'note': 'The scheme answers with a sketch, priced "(6)" and "[accept partial answer '
                    'for 3]".',
            'permittedMarks': [0, 3, 6]}]]})
LEDGER.setdefault('Q1(n)', {}).update({'rows': [['pt', 0, 6, {'note': 0, 'permittedMarks': [0, 3, 6]}]]})
LEDGER.setdefault('Q1(p)', {}).update({'rows': [['pt', 0, 6, {'note': 0, 'permittedMarks': [0, 3, 6]}]]})
LEDGER.setdefault('Q1(r)', {}).update({'rows': [['pt', [0, 1], 6, {'note': 0, 'permittedMarks': [0, 3, 6]}]]})
LEDGER.setdefault('Q10(b)(iv)', {}).update({'stem': ['Exactly 25.0 cm³ of a solution of potassium hydroxide (KOH) was delivered by A into B '
          'in preparation for a titration. A',
          'burette was prepared and filled with a solution of hydrochloric acid (HCl).',
          'A white tile was placed under B and a few drops of another solution Z added.'],
 'picture': True,
 'topic': 'physics-and-chemistry-8-2'})
LEDGER.setdefault('Q10(b)(v)', {}).update({'stem': ['Exactly 25.0 cm³ of a solution of potassium hydroxide (KOH) was delivered by A into B '
          'in preparation for a titration. A',
          'burette was prepared and filled with a solution of hydrochloric acid (HCl).',
          'A white tile was placed under B and a few drops of another solution Z added.'],
 'picture': True,
 'topic': 'physics-and-chemistry-8-2'})
LEDGER.setdefault('Q10(c)(iii)', {}).update({'stem': ['Exactly 25.0 cm³ of a solution of potassium hydroxide (KOH) was delivered by A into B '
          'in preparation for a titration.',
          'The equation for the reaction between hydrochloric acid (HCl) and potassium hydroxide '
          '(KOH) is: HCl + KOH → KCl + H₂O A student recorded the following data from the burette '
          'containing the acid, HCl. Volume of HCl in burette Titration 1 Titration 2 at start 0.0 '
          'cm³ 19.7 cm³ at end 19.7 cm³ 39.1 cm³ The volume of 0.18 M hydrochloric acid used in '
          'Titration 2 neutralised 25 cm³ of the potassium hydroxide solution.'],
 'picture': True,
 'topic': 'physics-and-chemistry-8-2',
 'rows': [['pt',
           1,
           3,
           {'route': 'worked calculation',
            'note': 'The paper assigns 0.18 M to hydrochloric acid, while the scheme places M with '
                    '19.4 and 0.18 with 25 in its substitution. The printed substitution and 0.23 '
                    'M result are retained here.'}],
          ['pt', 2, 3, {'route': 'worked calculation'}],
          ['pt',
           3,
           3,
           {'piece': 1,
            'sep': '[',
            'note': 'The scheme adds "[award 4 marks for formula if not other marks awarded]".',
            'route': 'worked calculation'}],
          ['region',
           18,
           [[198, 156, 484, 173]],
           4,
           {'route': 'formula only', 'alone': True, 'permittedMarks': [0, 4]}]]})
LEDGER.setdefault('Q10(c)(iv)', {}).update({'stem': ['The equation for the reaction between hydrochloric acid (HCl) and potassium hydroxide '
          '(KOH) is: HCl + KOH → KCl + H₂O'],
 'picture': False,
 'topic': 'physics-and-chemistry-8-2',
 'rows': [['pt', 0, 6, {'note': 0, 'permittedMarks': [0, 3, 6]}]]})
LEDGER.setdefault('Q11(b)(i)', {}).update({'rows': [['pt', 0, 6, {'note': 0, 'permittedMarks': [0, 3, 6]}]]})
LEDGER.setdefault('Q12(a)(ii)', {}).update({'stem': [], 'picture': False, 'topic': 'physics-and-chemistry-8-5'})
LEDGER.setdefault('Q12(a)(iii)', {}).update({'stem': [], 'picture': False, 'topic': 'physics-and-chemistry-8-5'})
LEDGER.setdefault('Q12(a)(iv)', {}).update({'stem': [], 'picture': False, 'topic': 'physics-and-chemistry-8-5'})
LEDGER.setdefault('Q12(b)(i)', {}).update({'rows': [['any',
           [0,
            1,
            2,
            {'page': 20,
             'region': [[88, 431, 104, 448],
                        [117, 423, 426, 439.3],
                        [117, 438.8, 171, 455],
                        [469, 423, 500, 440]]},
            7,
            {'page': 20,
             'region': [[89, 493, 104, 510],
                        [117, 485, 412, 501.3],
                        [117, 500.8, 184, 517],
                        [466, 485, 503, 502]]},
            11],
           7,
           [6, 5, 2, 2, 2, 2, 2]]]})
LEDGER.setdefault('Q2(a)(iv)', {}).update({'stem': [],
 'picture': False,
 'topic': 'physics-and-chemistry-0-9',
 'qfigure': {'page': 3,
             'rect': [83, 97, 406, 151],
             'alt': 'The examination paper states that kinetic energy can be calculated using the '
                    'equation below and prints K.E. = one half m v squared, with a proper stacked '
                    'one-half fraction.'}})
LEDGER.setdefault('Q2(b)(i)', {}).update({'stem': ['The diagram below shows an athlete of mass 68 kg taking part in a long jump.',
          "During the run towards the point labelled 'jump' the athlete accelerates from a "
          'constant velocity of 6.1 m s⁻¹ to 7.3 m s⁻¹ in 2.0 seconds.'],
 'picture': True,
 'topic': 'physics-and-chemistry-0-2',
 'picturePage': 3})
LEDGER.setdefault('Q2(b)(ii)', {}).update({'stem': ['The diagram below shows an athlete of mass 68 kg taking part in a long jump.',
          "During the run towards the point labelled 'jump' the athlete accelerates from a "
          'constant velocity of 6.1 m s⁻¹ to 7.3 m s⁻¹ in 2.0 seconds.'],
 'picture': True,
 'topic': 'physics-and-chemistry-0-2',
 'picturePage': 3})
LEDGER.setdefault('Q2(b)(iii)', {}).update({'stem': ['The diagram below shows an athlete of mass 68 kg taking part in a long jump.',
          "During the run towards the point labelled 'jump' the athlete accelerates from a "
          'constant velocity of 6.1 m s⁻¹ to 7.3 m s⁻¹ in 2.0 seconds.'],
 'picture': True,
 'topic': 'physics-and-chemistry-0-9',
 'picturePage': 3})
LEDGER.setdefault('Q2(c)(ii)', {}).update({'rows': [['any', [0], 1, [6], {'sep': '//', 'route': 'named precaution'}],
          ['region',
           7,
           [[407, 666.7, 543, 681]],
           3,
           {'route': 'partial answer', 'alone': True, 'permittedMarks': [0, 3]}]]})
LEDGER.setdefault('Q3(a)(i)', {}).update({'stem': ['plane mirror.'], 'picture': True, 'topic': 'physics-and-chemistry-5-0'})
LEDGER.setdefault('Q3(a)(ii)', {}).update({'stem': [], 'picture': False, 'topic': 'physics-and-chemistry-5-0'})
LEDGER.setdefault('Q4(b)(iii)', {}).update({'stem': ['The following data were recorded during an experiment to investigate the relationship '
          'between the pressure and the volume of the gas in an apparatus kept at 0 °C. Volume '
          '(Litres) 1.0 2.0 3.0 4.0 5.0 6.0 Pressure (kPa) 900 450 300 220 180 160',
          'Draw a graph, on graph paper, of pressure (y‐axis) against volume (x‐axis).'],
 'keepStem': True,
 'rows': [['pt', 0, 9, {'note': 0, 'permittedMarks': [0, 3, 9]}]]})
LEDGER.setdefault('Q5(a)(iv)', {}).update({'stem': ['The force between the two‐point charges is 0.40 N.'], 'picture': False})
LEDGER.setdefault('Q5(b)(i)', {}).update({'stem': ["The following terms are used in stating Ohm's law: potential difference (voltage)",
          'constant conductor current'],
 'picture': True,
 'topic': 'physics-and-chemistry-6-11',
 'keepStem': True})
LEDGER.setdefault('Q5(b)(iv)', {}).update({'stem': [], 'picture': True, 'topic': 'physics-and-chemistry-6-11'})
LEDGER.setdefault('Q5(b)(v)', {}).update({'stem': ['The diagram shows a 5 Ω and a 10 Ω resistor in a circuit with a 12 V supply.'],
 'picture': True,
 'topic': 'physics-and-chemistry-6-11',
 'rows': [['pt', 0, 6, {'note': 0, 'permittedMarks': [0, 3, 6]}]]})
LEDGER.setdefault('Q5(b)(vi)', {}).update({'rows': [['pt', 0, 6, {'note': 0, 'permittedMarks': [0, 3, 6]}]]})
LEDGER.setdefault('Q5(b)(vii)', {}).update({'rows': [['pt', 0, 6, {'note': 0, 'permittedMarks': [0, 3, 6]}]]})
LEDGER.setdefault('Q6(a)(v)', {}).update({'stem': ['Paint can A of mass 9.0 kg slides towards paint can B of mass 6.0 kg. Both cans are '
          'moving in the same direction along a smooth floor. A has an initial velocity of 0.55 m '
          's⁻¹ and B has an initial velocity of 0.35 m s⁻¹. The velocity of A after the collision '
          'is 0.45 m s⁻¹.',
          'After the cans collide they continue to move in the same direction.'],
 'topic': 'physics-and-chemistry-0-3'})
LEDGER.setdefault('Q6(b)(iii)', {}).update({'stem': ['An air fryer uses the heating effect of an electric current to prepare a range of '
          'foods. The table below indicates the electrical energy converted over a six‐minute '
          'period by an air fryer. Time (minutes) 0 1 2 3 4 5 6 Energy (kJ) 0 150 300 450 600 750 '
          '900'],
 'topic': 'physics-and-chemistry-6-8'})
LEDGER.setdefault('Q6(b)(iv)', {}).update({'stem': ['An air fryer uses the heating effect of an electric current to prepare a range of '
          'foods. The table below indicates the electrical energy converted over a six‐minute '
          'period by an air fryer. Time (minutes) 0 1 2 3 4 5 6 Energy (kJ) 0 150 300 450 600 750 '
          '900'],
 'topic': 'physics-and-chemistry-6-8',
 'rows': [['pt', 0, 6, {'note': 0, 'permittedMarks': [0, 3, 6]}]]})
LEDGER.setdefault('Q6(d)(iii)', {}).update({'stem': ['The image shows the path of positively charged alpha‐particles, emitted by a '
          'radioactive substance, as they pass through a pair of oppositely charged plates.'],
 'picture': True,
 'topic': 'physics-and-chemistry-7-6',
 'picturePage': 8})
LEDGER.setdefault('Q7(a)', {}).update({'rows': [['pt', 0, 6, {'note': 0, 'permittedMarks': [0, 3, 6]}]]})
LEDGER.setdefault('Q7(f)', {}).update({'rows': [['any', [0], 1, [6], {'sep': ',', 'route': 'named substance'}],
          ['region',
           13,
           [[395.7585754394531, 319.31988525390625, 542.8328857421875, 334.31988525390625]],
           3,
           {'route': 'partial answer', 'permittedMarks': [0, 3], 'alone': True}]]})
LEDGER.setdefault('Q7(h)', {}).update({'rows': [['pt', 1, 6, {'note': 0, 'permittedMarks': [0, 3, 6]}]]})
LEDGER.setdefault('Q7(j)', {}).update({'rows': [['pt', 0, 6, {'note': 0, 'permittedMarks': [0, 3, 6]}]]})
LEDGER.setdefault('Q7(k)', {}).update({'rows': [['ask',
           6,
           {'note': 'The scheme draws the structure and prices it "(6)". [accept partial answer '
                    'for 3]',
            'permittedMarks': [0, 3, 6]}]]})
LEDGER.setdefault('Q7(l)', {}).update({'rows': [['pt', 0, 6, {'note': 0, 'permittedMarks': [0, 3, 6]}]]})
LEDGER.setdefault('Q7(m)', {}).update({'rows': [['pt', 0, 6, {'note': 0, 'permittedMarks': [0, 3, 6]}]]})
LEDGER.setdefault('Q7(o)', {}).update({'rows': [['pt', 0, 6, {'note': 0, 'permittedMarks': [0, 3, 6]}]]})
LEDGER.setdefault('Q7(p)', {}).update({'rows': [['pt', 0, 6, {'note': 0, 'permittedMarks': [0, 3, 6]}]]})
LEDGER.setdefault('Q7(q)', {}).update({'rows': [['pt', 0, 6, {'note': 0, 'permittedMarks': [0, 3, 6]}]]})
LEDGER.setdefault('Q7(r)', {}).update({'rows': [['ask',
           6,
           {'note': 'The scheme draws the structure with the group circled, priced "(6)". [accept '
                    'partial answer for 3]',
            'permittedMarks': [0, 3, 6]}]]})
LEDGER.setdefault('Q9(b)(ii)', {}).update({'stem': ['Both oxidation and reduction occur during the process of the electrolysis of acidified '
          'water.'],
 'question': 'Suggest a suitable material for use as the inert electrodes.',
 'picture': False,
 'topic': 'physics-and-chemistry-8-3'})
LEDGER.setdefault('Q9(b)(v)', {}).update({'stem': ['Both oxidation and reduction occur during the process of the electrolysis of acidified '
          'water. The image on the right shows an apparatus that can be used to carry out '
          'electrolysis of acidified water using inert electrodes.'],
 'topic': 'physics-and-chemistry-8-3'})

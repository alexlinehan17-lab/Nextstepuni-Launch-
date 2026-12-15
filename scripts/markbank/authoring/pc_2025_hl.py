"""Physics and Chemistry 2025 Higher Level: the units the scheme's cells do not settle on their own.

Read against the scheme (2025-hl.pdf, 28 pages, marking pages 5 to 26) and the paper (16 pages), each region
rendered and looked at on 8 December 2026. Every row is a line, or a piece of a line, the scheme prints; every
mark is the scheme's cell. The scheme's page footer, "Leaving Certificate, 2025", is read as an answer line at
the foot of each page, so the last part on a page is settled here with its footer left out.
"""
LEDGER = {
    # Rubrics, and lines that are print of the question rather than answers.
    'Q1': {'skip': 'the rubric "Any eleven parts"'},
    'Q6': {'skip': 'the rubric "Answer any two of the parts"'},
    'Q7': {'skip': 'the rubric, and the mass number of the ion in Q7(a) read as a line'},
    'Q8(b)': {'skip': 'the list of hydrides in the stem, read as a line'},
    'Q11(a)': {'skip': 'the labels of the question\'s apparatus diagram, read across'},
    'Q12': {'skip': 'the rubric "Answer any three of parts"'},
    'Q12(b)': {'skip': 'the stem\'s equation, shown as print on the parts'},

    # Q1: page footers, and two parts the cells do not lay out.
    # The substitution after the formula is set as a stacked fraction the text layer garbles; the formula is kept.
    'Q1(d)': {'rows': [('pt', 0, 4, {'piece': 1, 'sep': ' / ',
                                     'note': 'The scheme also accepts the values substituted into the formula.'}),
                       ('pt', 1, 2)]},
    'Q1(f)': {'picture': True},
    # "State two ways": the two ways are a menu, [4+2].
    'Q1(j)': {'rows': [('any', [0], 2, [4, 2], {'sep': '/'})]},
    'Q1(k)': {'rows': [('pt', 0, 6)]},
    'Q1(r)': {'rows': [('pt', 0, 4), ('pt', 1, 2)]},

    # Q2(a): (5 + 2 + 2) over (i) and (ii); "/ formula (and notation)" continues the line above it.
    'Q2(a)(ii)': {'rows': [('pt', 0, 2), ('pt', [1, 2], 2)]},
    'Q2(c)(iii)': {'rows': [('pt', 0, 3)]},

    # Snell's law is printed in two columns, words / ratio, each row priced (3): two routes.
    'Q3(a)(i)': {'rows': [('pt', 0, 3, {'piece': 1, 'sep': ' / ', 'route': 'proportion'}),
                          ('pt', 1, 3, {'piece': 1, 'sep': ' / ', 'route': 'proportion'}),
                          ('pt', 0, 3, {'piece': 2, 'sep': ' / ', 'route': 'ratio'}),
                          ('pt', 1, 3, {'piece': 2, 'sep': ' / ', 'route': 'ratio',
                                        'note': 'The scheme sets the ratio over two rows, each priced (3).'})]},
    'Q3(b)(iii)': {'rows': [('pt', 0, 4), ('pt', 1, 2)]},
    'Q3(c)(ii)': {'rows': [('pt', 0, 5, {'note': 0}), ('pt', 1, 2), ('pt', 2, 2)]},

    # Q4(a)(i) and (ii) were read as one run; each has its own cell. The "[allow ...]" line is a stacked fraction
    # the text layer splits in two, so its meaning is given in words.
    'Q4(a)(i)': {'rows': [('pt', 0, 4, {'note': 'The scheme allows 4 marks for the law written as a proportion in '
                                                'symbols.'}),
                          ('pt', 1, 2)]},
    'Q4(a)(ii)': {'rows': [('any', [0, 1, 2], 2, [5, 4])]},
    # The two table rows are the scheme's values for the first criterion; they are shown in the scheme's crop.
    'Q4(a)(iii)': {'rows': [('crit', 2, 3), ('crit', 3, 3),
                            ('crit', 4, 6, {'note': 'The scheme prices the points "(6 × 1)".'}), ('crit', 5, 3)],
                   'picture': True,
                   'solution': {'page': 10, 'rect': (105, 290, 470, 461),
                                'alt': 'The marking scheme\'s table of values of 1/p and 1/V for the six readings, '
                                       'and its graph of p against 1/V: six points on a straight line through the '
                                       'origin. Beside the graph are the four criteria the scheme marks.'}},
    'Q4(b)(v)': {'rows': [('pt', 0, 4), ('pt', 1, 2)]},

    # Q5: Ohm's law is printed in two columns joined by "//"; the second row repeats itself across them.
    'Q5(a)(i)': {'rows': [('pt', 0, 4), ('pt', 1, 2, {'piece': 1, 'sep': '//'})]},
    'Q5(a)(ii)': {'qfigure': {'page': 6, 'rect': (205, 92, 385, 248),
                              'alt': 'The circuit for Q5(a): a battery, a meter labelled Y and a variable resistor '
                                     'labelled Z in series with a resistor R, and a meter labelled X connected '
                                     'across R.',
                              'labels': [('X', 'the circled meter drawn below the resistor R', True),
                                         ('Y', 'the circled meter at the top right of the circuit', True),
                                         ('Z', 'the component with an arrow through it, on the right of the circuit',
                                          False)]}},
    'Q5(a)(iii)': {'qfigure': {'page': 6, 'rect': (205, 92, 385, 248),
                               'alt': 'The circuit for Q5(a): a battery, a meter labelled Y and a variable resistor '
                                      'labelled Z in series with a resistor R, and a meter labelled X connected '
                                      'across R.',
                               'labels': [('Z', 'the component with an arrow through it, on the right of the circuit',
                                           True)]}},
    'Q5(a)(iv)': {'rows': [('crit', 0, 3), ('crit', 1, 6, {'note': 'The scheme prices the points "(6 × 1)".'}),
                           ('crit', 2, 3)],
                  'picture': True,
                  'solution': {'page': 12, 'rect': (85, 298, 326, 447),
                               'alt': 'The marking scheme\'s graph of V (volts) against R (ohms), from 0 to 12 ohms: '
                                      'a straight line of best fit through the origin, with one plotted point, at '
                                      '5 ohms, lying above the line.'}},
    'Q5(a)(viii)': {'rows': [('pt', 0, 2)]},
    'Q5(b)(v)': {'rows': [('pt', 0, 2), ('pt', 1, 2), ('pt', 2, 2)]},

    # Q6(a)(ii): the equation is in nuclide notation, read as three lines; the scheme's print is shown.
    'Q6(a)(ii)': {'rows': [('ask', 9, {'note': 'The scheme writes the nuclear equation, shown below, and prices it '
                                               '"(3×3)".'})],
                  'solution': {'page': 14, 'rect': (105, 161, 250, 184),
                               'alt': 'The marking scheme\'s equation: thulium-170 (mass number 170, atomic number '
                                      '69) gives ytterbium-170 (mass number 170, atomic number 70) plus an electron '
                                      '(mass number 0, charge -1).'}},
    'Q6(a)(iii)': {'rows': [('pt', 0, 3), ('pt', 1, 3)]},
    'Q6(b)(iii)': {'qfigure': {'page': 7, 'rect': (74, 352, 537, 445),
                               'alt': 'The strip of radiation types in Q6(b), in order of increasing wavelength: '
                                      'gamma, X-rays, ultraviolet, a narrow band labelled A, infrared, a narrow band '
                                      'labelled B, and radio (radar, TV, FM, AM).',
                               'labels': [('A', 'the narrow band between ultraviolet and infrared', True),
                                          ('B', 'the narrow band between infrared and radio', True)]}},
    # The underline is lost in the text; the paper's sentence is shown with it.
    'Q6(b)(v)': {'qfigure': {'page': 7, 'rect': (80, 536, 548, 558),
                             'alt': 'The paper\'s sentence before Q6(b)(v), with the word "photons" underlined.'}},
    # The formula and its substitution are stacked fractions the text layer breaks apart: shown as printed.
    'Q6(b)(vii)': {'rows': [('ask', 3, {'note': 'The scheme writes the formula and the values substituted into it, '
                                                'shown below, and prices them (3).'}),
                            ('pt', 3, 3)],
                   'solution': {'page': 14, 'rect': (105, 643, 215, 688),
                                'alt': 'The marking scheme\'s working: f equals c over lambda, f equals 2.997 × 10^8 '
                                       'over 2.54 × 10^-9, and f = 1.18 × 10^17 Hz.'}},
    'Q6(b)(viii)': {'rows': [('pt', 0, 3), ('pt', 1, 3)]},
    # "in coil B" closes the last factor, printed on a line of its own: the four factors are the menu.
    'Q6(c)(ii)': {'rows': [('any', [0], 2, [3, 3], {'sep': '/'})],
                  'note': 'The scheme prints the last factor over two lines: the number of turns is that of coil B.'},
    'Q6(d)(v)': {'rows': [('crit', 0, 3), ('crit', 1, 3), ('crit', 2, 3), ('crit', 3, 3)]},

    # Q7(a): the ion is set in nuclide notation the text layer cannot hold; the paper's line is shown.
    'Q7(a)': {'question': 'How many (i) electrons, (ii) neutrons, has the ion',
              'picture': True,
              'qfigure': {'page': 9, 'rect': (80, 128, 362, 154),
                          'alt': 'The paper\'s line for Q7(a), ending with the ion: Fe with mass number 56, atomic '
                                 'number 26 and charge 3+.'}},
    'Q7(i)': {'rows': [('any', [0], 2, [4, 2], {'sep': '/'})]},
    'Q7(j)': {'rows': [('any', [0], 2, [4, 2], {'sep': '/'})]},
    # Line 0 is a stray letter from the stacked fraction.
    'Q7(m)': {'rows': [('pt', 1, 4), ('pt', 2, 2)]},
    'Q7(n)': {'rows': [('pt', 0, 6)]},
    # The power of ten before the first "/" loses its raised sign in the text layer; the log forms are kept.
    'Q7(o)': {'rows': [('pt', 0, 4, {'piece': 2, 'sep': ' / ',
                                     'note': 'The scheme also accepts [H⁺] written as ten to the power of minus the '
                                             'pH.'}),
                       ('pt', 1, 2)]},
    # (4 + 2) over the two inline romans, one line each.
    'Q7(p)(i)': {'rows': [('pt', 0, 4)]},
    'Q7(p)(ii)': {'rows': [('pt', 0, 2)]},
    # The arrow's label is set above it and the arrow glyph is garbled in the text layer: shown as printed.
    'Q7(q)': {'rows': [('ask', 6, {'note': 'The scheme writes the balanced equation, shown below, and prices it '
                                           '"(4 × 1 + 2)".'})],
              'solution': {'page': 17, 'rect': (80, 189, 250, 212),
                           'alt': 'The marking scheme\'s equation: CH4 plus Cl2, with "uv light" written over the '
                                  'arrow, gives CH3Cl plus HCl.'}},
    'Q7(r)': {'rows': [('pt', 0, 6)]},

    # Q8(b)(i): the differences and the order, (2) and (4).
    'Q8(b)(i)': {'rows': [('pt', 0, 2), ('pt', 1, 4)], 'picture': True},
    # Two drawn dot and cross diagrams, (2 × 6); the scheme prints no words.
    'Q8(c)(i)': {'rows': [('ask', 12, {'note': 'The scheme draws the two diagrams and prices them "(2 × 6)".'})],
                 'solution': {'page': 18, 'rect': (100, 486, 300, 550),
                              'alt': 'The marking scheme\'s dot and cross diagrams: CH4, a carbon atom sharing one '
                                     'pair of electrons with each of four hydrogen atoms; and NH3, a nitrogen atom '
                                     'sharing one pair with each of three hydrogen atoms, with a lone pair above.'}},
    # The cell (5 + 2 + 2) is printed at the end of the third line.
    'Q8(c)(ii)': {'rows': [('pt', 0, 5), ('pt', 1, 2), ('pt', 2, 2, {'piece': 1, 'sep': '('})]},
    'Q8(c)(iii)': {'rows': [('pt', 0, 4), ('pt', 1, 2)]},
    'Q8(c)(iv)': {'rows': [('pt', [0, 1], 3)]},

    'Q9(a)(i)': {'picture': True},
    'Q9(b)(iii)': {'rows': [('pt', 0, 3)]},
    # Two methods either side of "//", each paid 8.
    'Q9(c)(i)': {'rows': [('pt', 0, 6, {'route': 'formula'}), ('pt', 1, 2, {'route': 'formula'}),
                          ('pt', 3, 3, {'route': 'moles'}), ('pt', 4, 3, {'route': 'moles'}),
                          ('pt', 5, 2, {'route': 'moles'})]},
    'Q9(c)(iv)': {'rows': [('pt', 0, 6), ('pt', 1, 2), ('pt', 2, 2, {'note': 0})]},

    # Q10(a)(ii): one order, (6×1), with the scheme's partial-credit note.
    'Q10(a)(ii)': {'rows': [('pt', 0, 6, {'note': 0})], 'picture': True},
    # One equation for whichever metal was chosen in (iii): four routes, each (4 × 1 + 2).
    'Q10(a)(iv)': {'rows': [('pt', 0, 6, {'piece': 1, 'sep': '/', 'route': 'sodium'}),
                            ('pt', 0, 6, {'piece': 2, 'sep': '/', 'route': 'magnesium'}),
                            ('pt', 0, 6, {'piece': 3, 'sep': '/', 'route': 'aluminium'}),
                            ('pt', 1, 6, {'route': 'zinc',
                                          'note': 'The scheme prices each equation "(4 × 1 + 2)".'})]},
    'Q10(b)(iii)': {'qfigure': {'page': 12, 'rect': (85, 222, 525, 390),
                                'alt': 'The two cells of Q10(b). Cell A: a zinc electrode in ZnSO4 and a magnesium '
                                       'electrode in a solution labelled X, joined through a galvanometer G. Cell B: '
                                       'a zinc electrode in ZnCl2 and a silver electrode in AgCl, joined through G.',
                                'labels': [('X', 'the solution around the magnesium electrode in cell A', True)]}},
    'Q10(b)(iv)': {'rows': [('pt', 0, 3)]},
    # The underline is lost in the text; the paper's sentence is shown with it (the page picture would be page 2).
    'Q10(c)(i)': {'qfigure': {'page': 12, 'rect': (80, 515, 545, 548),
                              'alt': 'The paper\'s sentence opening Q10(c), with the words "inert electrodes" '
                                     'underlined.'}},
    'Q10(c)(iii)': {'rows': [('pt', 0, 6, {'note': 'The scheme prices this equation "(3 × 1 + 3)".'})]},
    'Q10(c)(v)': {'lead': ['A current of 5 A flows through the molten electrolyte for 20 minutes.']},
    'Q10(c)(vi)': {'lead': ['A current of 5 A flows through the molten electrolyte for 20 minutes.']},
    'Q10(c)(vii)': {'rows': [('pt', 0, 3)],
                    'lead': ['A current of 5 A flows through the molten electrolyte for 20 minutes.']},

    # Q11: the scheme prints "b)" without its opening bracket, so Q11(b)'s lines are read into Q11(a)'s romans.
    # Each Q11(a) part keeps only its own lines here.
    'Q11(a)(i)': {'rows': [('pt', 0, 3), ('pt', 1, 3)],
                  'qfigure': {'page': 13, 'rect': (125, 105, 505, 232),
                              'alt': 'The apparatus of Q11(a): a test tube clamped over a Bunsen burner, with glass '
                                     'wool soaked in X at its closed end and a solid labelled Y heated in the middle; '
                                     'a delivery tube leads to an inverted tube of ethene collected over water.',
                              'labels': [('X', 'the liquid the glass wool at the closed end of the test tube is '
                                               'soaked in', True),
                                         ('Y', 'the solid heated in the middle of the test tube', True)]}},
    'Q11(a)(ii)': {'rows': [('pt', 0, 3)]},
    'Q11(a)(iii)': {'rows': [('pt', 0, 3)]},
    'Q11(a)(iv)': {'rows': [('pt', 0, 3), ('pt', 1, 3)],
                   'lead': ['The ethene collected is passed through a solution of acidified KMnO₄.']},
    'Q11(a)(v)': {'lead': ['The ethene collected is passed through a solution of acidified KMnO₄.']},
    'Q11(a)(vi)': {'rows': [('pt', 0, 6, {'note': 'The scheme prices this equation "(4 × 1 + 2)".'})]},
    'Q11(c)(ii)': {'rows': [('pt', 0, 6, {'note': 'The scheme prices this equation "(4 × 1 + 2)".'})]},
    'Q11(c)(iv)': {'rows': [('pt', 0, 3), ('pt', 1, 3)]},

    'Q12(b)(i)': {'rows': [('pt', 0, 3), ('pt', 1, 3), ('pt', 2, 3)], 'picture': True},
    'Q12(b)(ii)': {'picture': True},
    'Q12(b)(iii)': {'picture': True},
    'Q12(b)(iv)': {'rows': [('pt', 0, 2), ('pt', 1, 2)], 'picture': True},
    'Q12(c)(iii)': {'rows': [('pt', 0, 6, {'note': 'The scheme prices this equation "(4 × 1 + 2)".'})]},
    'Q12(c)(iv)': {'rows': [('pt', 0, 6, {'note': 'The scheme prices this equation "(4 × 1 + 2)".'})]},
    'Q12(d)(ii)': {'rows': [('pt', 0, 4, {'note': 'The scheme prices this equation "(3 × 1 + 1)".'})]},
    # The three data equations the reader filed as lines are the question's data; each step is priced
    # "(2 [multiplicative factor] + 1 [sign])", printed in the line, and the answer (3).
    'Q12(d)(iii)': {'question': 'Calculate the heat change for the reaction: 3C(s) + 4H2(g) → C3H8(g) from the '
                                'following data:',
                    'rows': [('pt', 2, 3, {'piece': 1, 'sep': '(',
                                           'note': 'The scheme prices this step "(2 [multiplicative factor] + 1 '
                                                   '[sign])".'}),
                             ('pt', 3, 3, {'piece': 1, 'sep': '(',
                                           'note': 'The scheme prices this step "(2 [multiplicative factor] + 1 '
                                                   '[sign])".'}),
                             ('pt', 4, 3, {'piece': 1, 'sep': '(',
                                           'note': 'The scheme prices this step "(2 [multiplicative factor] + 1 '
                                                   '[sign])".'}),
                             ('pt', 5, 3, {'piece': 1, 'sep': '('})],
                    'picture': True},
}

# The lead-in a part needs that the reader gave only to the part after it, lifted from the paper.
_LEADS = {
    'Q2(c)(ii)': 'An experiment was carried out to verify the principle of conservation of momentum. Body A of mass '
                 '310 g travelled 41 cm in 0.5 s before colliding with body B of mass 230 g, which was at rest. After '
                 'collision the two masses moved on together with a common constant velocity of 0.471 m s–1.',
    'Q3(a)(iv)': 'Diamonds are cut so as to ‘sparkle’. This is due to the phenomenon of total internal reflection '
                 'within the gemstone. The critical angle for diamond is 24.4°.',
    'Q4(a)(v)': 'An experiment to verify Boyle’s law was carried out using 0.15 moles of a gas at a temperature, T '
                'and the following data obtained.',
    'Q5(b)(iv)': 'A 2000 W electric kettle is connected to a 230 V supply.',
    'Q5(b)(v)': 'A 2000 W electric kettle is connected to a 230 V supply.',
    'Q6(c)(vii)': 'The Right-Hand Rule can be used to determine the direction of the current in a conductor as shown.',
    'Q9(b)(i)': 'A white solid MHCO₃, where M represents a metallic element, is a weak base that dissolves in water. '
                'This solution undergoes neutralisation when titrated against a standardised solution of '
                'hydrochloric acid (HCl).',
}
_LEADS.update({
    'Q5(a)(viii)': 'One of the data points is inconsistent with the other data points.',
    'Q6(a)(vi)': 'Cu–62 is a radioisotope used for medical imaging. It is injected into the bloodstream and a scan is '
                 'carried out to detect the gamma rays emitted.',
    'Q6(b)(vi)': 'Under certain conditions photons cause electrons to be released from the surface of a metal.',
})
_LEADS['Q2(c)(iii)'] = _LEADS['Q2(c)(ii)']
_LEADS['Q9(b)(ii)'] = _LEADS['Q9(b)(iii)'] = _LEADS['Q9(b)(i)']
for _k, _v in _LEADS.items():
    LEDGER.setdefault(_k, {}).setdefault('lead', []).append(_v)

# Topics the vocabulary files plainly wrong (by the ask's own words).
_TOPICS = {
    'Q1(b)': '0-8',       # work done
    'Q1(j)': '5-7',       # dispersion of light
    'Q1(l)': '6-10',      # conduction in metals
    'Q1(o)': '6-4',       # force between point charges
    'Q1(r)': '7-7',       # mass converted into energy
    'Q2(c)(i)': '0-9',    # kinetic energy
    'Q3(a)(i)': '5-2',    # Snell's law
    'Q3(c)(ii)': '5-4',   # ray diagram for a concave lens
    'Q4(b)(v)': '1-2',    # constant volume gas thermometer
    'Q5(b)(i)': '0-10',   # electrical power
    'Q6(b)(i)': '5-9', 'Q6(b)(ii)': '5-9', 'Q6(b)(iii)': '5-9',      # the electromagnetic spectrum
    'Q6(b)(v)': '7-2', 'Q6(b)(vi)': '7-2', 'Q6(b)(viii)': '7-2',     # photons, photoelectric effect
    'Q6(c)(i)': '6-16', 'Q6(c)(ii)': '6-16', 'Q6(c)(iii)': '6-16', 'Q6(c)(iv)': '6-16', 'Q6(c)(v)': '6-16',
    'Q6(c)(vi)': '6-16', 'Q6(c)(vii)': '6-16',                       # electromagnetic induction
    'Q8(c)(ii)': '8-1',   # shapes by electron pair repulsion
    'Q12(c)(iii)': '8-2',  # H3PO3 acting as an acid
    'Q12(d)(ii)': '8-5',  # heat of formation
    'Q12(d)(iii)': '8-5',  # heat change from heats of reaction
}
for _k, _v in _TOPICS.items():
    LEDGER.setdefault(_k, {})['topic'] = 'physics-and-chemistry-' + _v
LEDGER['Q10(a)(iv)']['picture'] = True

# Q11(b): the scheme prints its letter as "b)", without the opening bracket, so the reader files (b)'s lines under
# Q11(a)'s romans and Q11(b) has no units (a reader defect, reported 8 December 2026). These entries are inert until
# the reader opens Q11(b); then they settle it. Untested against the reader's lines.
_ABZ = {'page': 13, 'rect': (85, 436, 502, 476),
        'alt': 'The reaction scheme of Q11(b): ethene, by hydration, to a box labelled A; A, by oxidation, to a box '
               'labelled B; B, by a step labelled Z, to ethanoic acid.'}
_STRUCTURES = {'page': 24, 'rect': (110, 220, 370, 315),
               'alt': 'The marking scheme\'s structures, every atom and bond shown: ethanol, with its O–H group '
                      'circled; and ethanal, with its C=O group and the hydrogen on that carbon circled.'}
LEDGER.update({
    'Q11(b)': {'skip': 'the labels of the question\'s reaction scheme, read across'},
    # The letter's unpriced label lines run into (i)'s first cell, so (i)'s two lines are named here.
    'Q11(b)(i)': {'rows': [('pt', 0, 3), ('pt', 1, 3)],
                  'qfigure': {**_ABZ, 'labels': [('A', 'the box after the hydration arrow', True),
                                                 ('B', 'the box after the oxidation arrow', True),
                                                 ('Z', 'the arrow from B to ethanoic acid', False)]},
                  'picture': True},
    'Q11(b)(ii)': {'question': 'Draw the structures of molecules A and B, showing all the atoms and bonds.',
                   'rows': [('ask', 8, {'note': 'The scheme draws the two structures, shown below, and prices them '
                                                '"(2 × 4)".'})],
                   'solution': _STRUCTURES,
                   'qfigure': {**_ABZ, 'labels': [('A', 'the box after the hydration arrow', True),
                                                  ('B', 'the box after the oxidation arrow', True)]}},
    # The circled groups are on (ii)'s drawing, which is (ii)'s crop (one crop, one card): the criterion stands alone.
    'Q11(b)(iii)': {'rows': [('crit', 0, 4, {'note': 'The scheme circles the functional group on each structure '
                                                     'and prices them "(2 × 2)".'})],
                    'picture': True},
    'Q11(b)(iv)': {'qfigure': {**_ABZ, 'labels': [('Z', 'the arrow from B to ethanoic acid', True)]},
                   'picture': True},
})

# Two menus whose options wrap onto a second line mid-option ("left gaps (for" / "undiscovered elements )";
# "rinse with" / "deionised water"). A ledger 'any' row cannot yet join two lines, so these stay as the reader
# drafts them (each line one option, which is wrong) until it can; then:
#   'Q7(g)': {'rows': [('any', [[0, 1]], 2, [4, 2], {'sep': '/'})]},
#   'Q9(a)(iii)': {'rows': [('any', [[0, 1]], 2, [4, 2], {'sep': '/'})]},

# 'any' can now join two lines (8 Dec 2026, coordinator): the two wrapped menus.
LEDGER['Q7(g)'] = {**LEDGER.get('Q7(g)', {}), 'rows': [('any', [[0, 1]], 2, [4, 2], {'sep': '/'})]}
LEDGER['Q9(a)(iii)'] = {**LEDGER.get('Q9(a)(iii)', {}), 'rows': [('any', [[0, 1]], 2, [4, 2], {'sep': '/'})]}

# 9 Dec 2026 (coordinator): the long-distance transmission of electrical energy at high voltage and as
# alternating current is alternating current's topic (the reader filed it under potential difference); the
# Atlas's StudyClix heading for this part agrees (test/studyclixQuestionParity).
LEDGER['Q1(m)'] = {**LEDGER.get('Q1(m)', {}), 'topic': 'physics-and-chemistry-6-17'}

# Source-reviewed live context repairs, 15 December 2026. Every text fragment
# is lifted from the original paper; IDs, published rows and marks are unchanged.
LEDGER.setdefault('Q11(a)(iii)', {}).update({'rows': [['pt', 0, 3]], 'stem': [], 'picture': False, 'topic': 'physics-and-chemistry-8-4'})
LEDGER.setdefault('Q11(a)(iv)', {}).update({'rows': [['pt', 0, 3], ['pt', 1, 3]],
 'stem': ['The ethene collected is passed through a solution of acidified KMnO₄.'],
 'picture': False,
 'topic': 'physics-and-chemistry-8-4'})
LEDGER.setdefault('Q11(a)(v)', {}).update({'stem': ['The ethene collected is passed through a solution of acidified KMnO₄.'],
 'picture': False,
 'topic': 'physics-and-chemistry-8-4'})
LEDGER.setdefault('Q11(a)(vi)', {}).update({'rows': [['pt', 0, 6, {'note': 'The scheme prices this equation "(4 × 1 + 2)".'}]],
 'stem': [],
 'picture': False,
 'topic': 'physics-and-chemistry-8-4'})
LEDGER.setdefault('Q11(b)(ii)', {}).update({'rows': [['ask',
           8,
           {'note': 'The scheme draws the two structures, shown below, and prices them "(2 × '
                    '4)".'}]],
 'solution': {'page': 24,
              'rect': [110, 220, 370, 315],
              'alt': "The marking scheme's structures, every atom and bond shown: ethanol, with "
                     'its O–H group circled; and ethanal, with its C=O group and the hydrogen on '
                     'that carbon circled.'},
 'qfigure': {'page': 13,
             'rect': [85, 436, 502, 476],
             'alt': 'The reaction scheme of Q11(b): ethene, by hydration, to a box labelled A; A, '
                    'by oxidation, to a box labelled B; B, by a step labelled Z, to ethanoic acid.',
             'labels': [['A', 'the box after the hydration arrow', True],
                        ['B', 'the box after the oxidation arrow', True]]},
 'picture': True,
 'topic': 'physics-and-chemistry-8-4',
 'picturePage': 13})
LEDGER.setdefault('Q11(b)(iii)', {}).update({'rows': [['crit',
           0,
           4,
           {'note': 'The scheme circles the functional group on each structure and prices them "(2 '
                    '× 2)".'}]],
 'stem': ['The reaction scheme shows how ethene can be converted to ethanoic acid.',
          'the structures of molecules A and B, showing all the atoms and bonds.'],
 'topic': 'physics-and-chemistry-8-4'})
LEDGER.setdefault('Q12(c)(i)', {}).update({'stem': ['PCl₃ is one of the chlorides of phosphorous. PCl₃ reacts with water according to the '
          'equation: PCl₃ + 3H₂O → H₃PO₃ + 3X'],
 'question': 'Identify compound X?',
 'picture': True,
 'topic': 'physics-and-chemistry-8-5',
 'glue': False,
 'keepStem': True})
LEDGER.setdefault('Q4(a)(iv)', {}).update({'stem': ["An experiment to verify Boyle's law was carried out using 0.15 moles of a gas at a "
          'temperature, T and the following data obtained. V (× 10⁻³ m³) 1.81 2.01 2.58 3.61 4.48 '
          '5.16 P (× 10⁶ Pa) 0.20 0.18 0.14 0.10 0.08 0.07'],
 'picture': True,
 'topic': 'physics-and-chemistry-1-3'})
LEDGER.setdefault('Q4(a)(v)', {}).update({'stem': ["An experiment to verify Boyle's law was carried out using 0.15 moles of a gas at a "
          'temperature, T and the following data obtained. V (× 10⁻³ m³) 1.81 2.01 2.58 3.61 4.48 '
          '5.16 P (× 10⁶ Pa) 0.20 0.18 0.14 0.10 0.08 0.07'],
 'picture': True,
 'topic': 'physics-and-chemistry-1-3'})
LEDGER.setdefault('Q5(a)(i)', {}).update({'rows': [['pt', 0, 4], ['pt', 1, 2, {'piece': 1, 'sep': '//'}]],
 'stem': [],
 'picture': False,
 'topic': 'physics-and-chemistry-6-11'})
LEDGER.setdefault('Q5(a)(v)', {}).update({'stem': ['Using the circuit shown below, a constant current, I, was passed through different '
          'resistors with resistance R. The potential difference, V, across each resistor was '
          'measured and the data recorded. R (Ω) 0 3 5 6.5 8 10 12 V (Volts) 0 1.2 2.2 2.6 3.2 4.0 '
          '4.8'],
 'picture': True,
 'topic': 'physics-and-chemistry-6-11'})
LEDGER.setdefault('Q5(a)(vi)', {}).update({'stem': ['Using the circuit shown below, a constant current, I, was passed through different '
          'resistors with resistance R. The potential difference, V, across each resistor was '
          'measured and the data recorded. R (Ω) 0 3 5 6.5 8 10 12 V (Volts) 0 1.2 2.2 2.6 3.2 4.0 '
          '4.8'],
 'picture': True,
 'topic': 'physics-and-chemistry-6-11'})
LEDGER.setdefault('Q5(a)(vii)', {}).update({'stem': ['Using the circuit shown below, a constant current, I, was passed through different '
          'resistors with resistance R. The potential difference, V, across each resistor was '
          'measured and the data recorded. R (Ω) 0 3 5 6.5 8 10 12 V (Volts) 0 1.2 2.2 2.6 3.2 4.0 '
          '4.8',
          'One of the data points is inconsistent with the other data points.'],
 'picture': True,
 'topic': 'physics-and-chemistry-6-11'})
LEDGER.setdefault('Q5(a)(viii)', {}).update({'rows': [['pt', 0, 2]],
 'stem': ['Using the circuit shown below, a constant current, I, was passed through different '
          'resistors with resistance R. The potential difference, V, across each resistor was '
          'measured and the data recorded. R (Ω) 0 3 5 6.5 8 10 12 V (Volts) 0 1.2 2.2 2.6 3.2 4.0 '
          '4.8',
          'One of the data points is inconsistent with the other data points.'],
 'picture': True,
 'topic': 'physics-and-chemistry-6-11'})
LEDGER.setdefault('Q6(a)(v)', {}).update({'stem': ['Cu—62 is a radioisotope used for medical imaging. It is injected into the bloodstream '
          'and a scan is carried out to detect the gamma rays emitted.'],
 'picture': False,
 'topic': 'physics-and-chemistry-7-6'})
LEDGER.setdefault('Q6(a)(vi)', {}).update({'stem': ['Cu—62 is a radioisotope used for medical imaging. It is injected into the bloodstream '
          'and a scan is carried out to detect the gamma rays emitted.'],
 'picture': False,
 'topic': 'physics-and-chemistry-7-6'})
LEDGER.setdefault('Q6(b)(ii)', {}).update({'stem': [], 'picture': False})
LEDGER.setdefault('Q6(b)(v)', {}).update({'qfigure': {'page': 7,
             'rect': [80, 536, 548, 558],
             'alt': 'The paper\'s sentence before Q6(b)(v), with the word "photons" underlined.'},
 'picture': True,
 'picturePage': 7})
LEDGER.setdefault('Q6(b)(vi)', {}).update({'stem': ['Under certain conditions photons cause electrons to be released from the surface of a '
          'metal.'],
 'picture': False})
LEDGER.setdefault('Q6(b)(vii)', {}).update({'rows': [['ask',
           3,
           {'note': 'The scheme writes the formula and the values substituted into it, shown '
                    'below, and prices them (3).'}],
          ['pt', 3, 3]],
 'solution': {'page': 14,
              'rect': [105, 643, 215, 688],
              'alt': "The marking scheme's working: f equals c over lambda, f equals 2.997 × 10^8 "
                     'over 2.54 × 10^-9, and f = 1.18 × 10^17 Hz.'},
 'stem': [],
 'picture': False,
 'topic': 'physics-and-chemistry-3-0'})
LEDGER.setdefault('Q6(b)(viii)', {}).update({'rows': [['pt', 0, 3], ['pt', 1, 3]],
 'stem': ['a UV photon with a wavelength of 2.54 × 10⁻⁹ m.'],
 'picture': False})
LEDGER.setdefault('Q6(c)(i)', {}).update({'stem': [], 'picture': False})
LEDGER.setdefault('Q6(c)(vi)', {}).update({'stem': ['The Right-Hand Rule can be used to determine the direction of the current in a '
          'conductor as shown.'],
 'picture': True})
LEDGER.setdefault('Q6(c)(vii)', {}).update({'stem': ['The Right-Hand Rule can be used to determine the direction of the current in a '
          'conductor as shown.'],
 'picture': True})
LEDGER.setdefault('Q9(c)(iv)', {}).update({'rows': [['pt', 0, 6], ['pt', 1, 2], ['pt', 2, 2, {'note': 0}]],
 'stem': ['The MHCO₃ solution was prepared by dissolving 2.0 g of MHCO₃ in deionised water and '
          'making the solution up to 250 cm³. On average 19.2 cm³ of 0.104 M HCl solution was '
          'required to neutralise 25.0 cm³ portions of the MHCO₃ solution according to the '
          'following balanced equation: MHCO₃ + HCl → MCl + H₂O + CO₂'],
 'question': 'Identify the element M.',
 'picture': True,
 'topic': 'physics-and-chemistry-8-2',
 'glue': False,
 'keepStem': True})

# Isolated reviewed source/scoring preview; never merge this preview branch.
LEDGER.setdefault('Q10(a)(ii)', {}).update({'rows': [['pt', 0, 6, {'note': 0, 'permittedMarks': [0, 1, 2, 3, 4, 5, 6]}]]})
LEDGER.setdefault('Q11(a)(iii)', {}).update({'stem': [], 'picture': False, 'topic': 'physics-and-chemistry-8-4'})
LEDGER.setdefault('Q11(a)(iv)', {}).update({'stem': ['The ethene collected is passed through a solution of acidified KMnO₄.'],
 'picture': False,
 'topic': 'physics-and-chemistry-8-4'})
LEDGER.setdefault('Q11(a)(v)', {}).update({'stem': ['The ethene collected is passed through a solution of acidified KMnO₄.'],
 'picture': False,
 'topic': 'physics-and-chemistry-8-4'})
LEDGER.setdefault('Q11(a)(vi)', {}).update({'stem': [], 'picture': False, 'topic': 'physics-and-chemistry-8-4'})
LEDGER.setdefault('Q11(b)(i)', {}).update({'qfigure': {'page': 13,
             'rect': [83, 436, 504, 482],
             'alt': 'The reaction scheme of Q11(b): ethene, by hydration, to a box labelled A; A, '
                    'by oxidation, to a box labelled B; B, by a step labelled Z, to ethanoic acid.',
             'labels': [['A', 'the box after the hydration arrow', True],
                        ['B', 'the box after the oxidation arrow', True],
                        ['Z', 'the arrow from B to ethanoic acid', False]]}})
LEDGER.setdefault('Q11(b)(ii)', {}).update({'qfigure': {'page': 13,
             'rect': [83, 436, 504, 482],
             'alt': 'The reaction scheme of Q11(b): ethene, by hydration, to a box labelled A; A, '
                    'by oxidation, to a box labelled B; B, by a step labelled Z, to ethanoic acid.',
             'labels': [['A', 'the box after the hydration arrow', True],
                        ['B', 'the box after the oxidation arrow', True]]},
 'picture': True,
 'topic': 'physics-and-chemistry-8-4',
 'picturePage': 13})
LEDGER.setdefault('Q11(b)(iii)', {}).update({'stem': ['The reaction scheme shows how ethene can be converted to ethanoic acid.',
          'the structures of molecules A and B, showing all the atoms and bonds.'],
 'topic': 'physics-and-chemistry-8-4'})
LEDGER.setdefault('Q11(b)(iv)', {}).update({'qfigure': {'page': 13,
             'rect': [83, 436, 504, 482],
             'alt': 'The reaction scheme of Q11(b): ethene, by hydration, to a box labelled A; A, '
                    'by oxidation, to a box labelled B; B, by a step labelled Z, to ethanoic acid.',
             'labels': [['Z', 'the arrow from B to ethanoic acid', True]]}})
LEDGER.setdefault('Q12(c)(i)', {}).update({'stem': ['PCl₃ is one of the chlorides of phosphorous. PCl₃ reacts with water according to the '
          'equation: PCl₃ + 3H₂O → H₃PO₃ + 3X'],
 'question': 'Identify compound X?',
 'picture': True,
 'topic': 'physics-and-chemistry-8-5',
 'glue': False,
 'keepStem': True})
LEDGER.setdefault('Q4(a)(iv)', {}).update({'stem': ["An experiment to verify Boyle's law was carried out using 0.15 moles of a gas at a "
          'temperature, T and the following data obtained. V (× 10⁻³ m³) 1.81 2.01 2.58 3.61 4.48 '
          '5.16 P (× 10⁶ Pa) 0.20 0.18 0.14 0.10 0.08 0.07 Using the recorded data, draw a '
          'suitable graph on graph paper showing the relationship between the pressure and volume '
          'of a gas.'],
 'picture': True,
 'topic': 'physics-and-chemistry-1-3',
 'keepStem': True,
 'glue': False})
LEDGER.setdefault('Q4(a)(v)', {}).update({'stem': ["An experiment to verify Boyle's law was carried out using 0.15 moles of a gas at a "
          'temperature, T and the following data obtained. V (× 10⁻³ m³) 1.81 2.01 2.58 3.61 4.48 '
          '5.16 P (× 10⁶ Pa) 0.20 0.18 0.14 0.10 0.08 0.07 Using the recorded data, draw a '
          'suitable graph on graph paper showing the relationship between the pressure and volume '
          'of a gas.'],
 'picture': True,
 'topic': 'physics-and-chemistry-1-3',
 'keepStem': True,
 'glue': False})
LEDGER.setdefault('Q5(a)(i)', {}).update({'stem': [], 'picture': False, 'topic': 'physics-and-chemistry-6-11'})
LEDGER.setdefault('Q5(a)(v)', {}).update({'stem': ['Using the circuit shown below, a constant current, I, was passed through different '
          'resistors with resistance R. The potential difference, V, across each resistor was '
          'measured and the data recorded. R (Ω) 0 3 5 6.5 8 10 12 V (Volts) 0 1.2 2.2 2.6 3.2 4.0 '
          '4.8 Plot a graph, on graph paper, of R versus V.'],
 'picture': True,
 'topic': 'physics-and-chemistry-6-11',
 'keepStem': True,
 'glue': False})
LEDGER.setdefault('Q5(a)(vi)', {}).update({'stem': ['Using the circuit shown below, a constant current, I, was passed through different '
          'resistors with resistance R. The potential difference, V, across each resistor was '
          'measured and the data recorded. R (Ω) 0 3 5 6.5 8 10 12 V (Volts) 0 1.2 2.2 2.6 3.2 4.0 '
          '4.8 Plot a graph, on graph paper, of R versus V.'],
 'picture': True,
 'topic': 'physics-and-chemistry-6-11',
 'keepStem': True,
 'glue': False})
LEDGER.setdefault('Q5(a)(vii)', {}).update({'stem': ['Using the circuit shown below, a constant current, I, was passed through different '
          'resistors with resistance R. The potential difference, V, across each resistor was '
          'measured and the data recorded. R (Ω) 0 3 5 6.5 8 10 12 V (Volts) 0 1.2 2.2 2.6 3.2 4.0 '
          '4.8',
          'One of the data points is inconsistent with the other data points.'],
 'picture': True,
 'topic': 'physics-and-chemistry-6-11'})
LEDGER.setdefault('Q5(a)(viii)', {}).update({'stem': ['Using the circuit shown below, a constant current, I, was passed through different '
          'resistors with resistance R. The potential difference, V, across each resistor was '
          'measured and the data recorded. R (Ω) 0 3 5 6.5 8 10 12 V (Volts) 0 1.2 2.2 2.6 3.2 4.0 '
          '4.8',
          'One of the data points is inconsistent with the other data points.'],
 'picture': True,
 'topic': 'physics-and-chemistry-6-11'})
LEDGER.setdefault('Q6(a)(v)', {}).update({'stem': ['Cu—62 is a radioisotope used for medical imaging. It is injected into the bloodstream '
          'and a scan is carried out to detect the gamma rays emitted.'],
 'picture': False,
 'topic': 'physics-and-chemistry-7-6'})
LEDGER.setdefault('Q6(a)(vi)', {}).update({'stem': ['Cu—62 is a radioisotope used for medical imaging. It is injected into the bloodstream '
          'and a scan is carried out to detect the gamma rays emitted.'],
 'picture': False,
 'topic': 'physics-and-chemistry-7-6'})
LEDGER.setdefault('Q6(b)(ii)', {}).update({'stem': [], 'picture': False})
LEDGER.setdefault('Q6(b)(v)', {}).update({'picture': True, 'picturePage': 7, 'stem': [], 'glue': False})
LEDGER.setdefault('Q6(b)(vi)', {}).update({'stem': ['Under certain conditions photons cause electrons to be released from the surface of a '
          'metal.'],
 'picture': False})
LEDGER.setdefault('Q6(b)(vii)', {}).update({'stem': [], 'picture': False, 'topic': 'physics-and-chemistry-3-0'})
LEDGER.setdefault('Q6(b)(viii)', {}).update({'stem': ['a UV photon with a wavelength of 2.54 × 10⁻⁹ m.'], 'picture': False})
LEDGER.setdefault('Q6(c)(i)', {}).update({'stem': [], 'picture': False})
LEDGER.setdefault('Q6(c)(vi)', {}).update({'stem': ['The Right-Hand Rule can be used to determine the direction of the current in a '
          'conductor as shown.'],
 'picture': True})
LEDGER.setdefault('Q6(c)(vii)', {}).update({'stem': ['The Right-Hand Rule can be used to determine the direction of the current in a '
          'conductor as shown.'],
 'picture': True})
LEDGER.setdefault('Q9(c)(iv)', {}).update({'stem': ['The MHCO₃ solution was prepared by dissolving 2.0 g of MHCO₃ in deionised water and '
          'making the solution up to 250 cm³. On average 19.2 cm³ of 0.104 M HCl solution was '
          'required to neutralise 25.0 cm³ portions of the MHCO₃ solution according to the '
          'following balanced equation: MHCO₃ + HCl → MCl + H₂O + CO₂'],
 'question': 'Identify the element M.',
 'picture': True,
 'topic': 'physics-and-chemistry-8-2',
 'glue': False,
 'keepStem': True})

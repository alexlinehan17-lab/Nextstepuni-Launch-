"""Physics and Chemistry 2024 Higher Level: the units the scheme's cells do not settle on their own.

Read against the scheme (2024-hl.pdf, 34 pages, marking pages 5 to 32) and the paper (16 pages), each region
rendered and looked at on 8-9 December 2026. Every row is a line, or a piece of a line, the scheme prints; every
mark is the scheme's cell.

This scheme sets its formulas and fractions in Cambria Math, whose text layer repeats the first character of a run
for the rest of it ("1/40" reads "1/44", "sin 66" reads "sss66", "GMm" reads "GGG"). A line holding such a run is
never a row's text here: the ledger keeps the clean piece of the line, or shows the scheme's print as a solution
crop with an 'ask' row priced by the printed cell.

READER DEPENDENCIES (reported 9 December 2026; the entries below were written against a scratch copy of the reader
with both fixes, and are inert or harmless without them):
  * the scheme heads the later letters of Q6 and Q12 "6(b)", "6(c)", "6(d)", "12(b)", "12(c)(i)", "12 (d)" (the
    question number with no dot): the reader does not open those letters, so their parts are read into Q6(a)'s and
    Q12(a)'s romans;
  * Q1(h)'s answers are printed under "(i)" and "(ii)" at the roman column (p5, x 64) and letter (i) opens at the
    letter column (p6, x 36): the reader reads both "(i)"s as letter i.
Further reader defects this ledger cannot settle (reported 10 December 2026; the cards stand as described):
  * Q7(j): no card (a PROBLEM); see its entry below.
  * a menu's closing words glued to its last option ("magnified any 3[6 + 2 + 1]", Q3(b)(ii), Q4(a)(i)(a) and (b),
    Q5(a)(ii)) stay in that option: an 'any' row cannot cut them off;
  * the paper reads a figure's labels between an ask's words, so the lift loses "Identify element" (Q8(a)(v)) and
    "substitution reaction." (Q11(b)(vi)), and a 'question' cannot repair either (0.875, 0.905);
  * the scheme's glued units cut lifts short: Q6(c)'s stem ends "the balance reads 8." (8.620 g), Q12(b)(i)'s
    lead-in "The mass of water produced is 0." (0.315 g);
  * the paper's figure label "mains" is read into Q5(c)'s stem ("230 V mains mains supply"); the half in Q7(c)'s
    quantum numbers is read as "₂" (the paper's line is shown);
  * pc_all drops a lead-in's last line of six words or fewer (an equation, Q8(a)(ii); the list of metals, Q10(a)):
    the paper's line is shown;
  * the titre sentence above Q9(b)(xi) is read as an answer of (x) (its formulae are bold), so the stems of (xi)'s
    parts open on the roman's "Calculate".
The census (paper_census) reads the sub-letters of Q4(a)(i) and Q9(b)(xi) as letters: it files Q4(a)(ii)-(v) under
Q4(b) (so "Q4(b)(v)" is uncovered and Q4(b) is held to 30 + 36 = 66) and Q9(b)(xi)(c) as "Q9(c)".
"""
# Notes reused below.
_SUBST = 'The scheme also accepts the values substituted into the formula.'
_UNIT = '[no unit or incorrect unit (-1)]'

LEDGER = {
    # ---------------------------------------------------------------- Q1 --
    # "or": the law in words, or as a formula with correct notation; the cell [4+2] closes both. The formula is set
    # in the maths font the text layer garbles, so it is shown as printed and the words are one row of the cell.
    'Q1(a)': {'rows': [('pt', [0, 1, 2], 6, {'note': 'The scheme prices the law [4+2]. It also accepts the law as a '
                                                     'formula with correct notation, shown below.'})],
              'solution': {'page': 5, 'rect': (60, 140, 160, 187),
                           'alt': 'The marking scheme\'s alternative: F is proportional to G M m over d squared, '
                                  'followed by the words "correct notation".'}},
    # The paper sets "1.5 m", "1.2 m s-1"; the scheme glues the units ("1.5m"), so its reprint is not found.
    'Q1(c)': {'question': 'The diagram on the right shows a golf ball at rest on a horizontal surface 1.5 m from a '
                          'hole. A golfer hits the ball so that it moves horizontally with an initial velocity of '
                          '1.2 m s-1. The ball decelerates at 0.4 m s-2 as it travels to the hole. Calculate the '
                          'velocity of the ball when it reaches the edge of the hole.'},
    # "State two other properties", "any 2 [4+2]": a menu.
    'Q1(e)': {'rows': [('any', [0], 2, [4, 2], {'sep': '/'})]},
    # The substitution after the formula is a maths-font fraction the text layer garbles; the formula is kept.
    'Q1(g)': {'question': 'In order to probe muscle tissue in the human body ultrasound waves with a wavelength of '
                          '0.4 mm and a speed of 1580 m s-1 are used. Calculate the frequency of this ultrasound '
                          'wave.',
              'rows': [('pt', 1, 4, {'piece': 1, 'sep': ' / ', 'note': _SUBST}), ('pt', 2, 2, {'note': 0})]},
    # The formula in symbols (R1, R2, R3) is garbled; the substituted form after "/" is clean.
    'Q1(m)': {'rows': [('pt', 0, 4, {'piece': 2, 'sep': ' / ',
                                     'note': 'The scheme also accepts the formula for resistors in parallel written '
                                             'in symbols.'}),
                       ('pt', 1, 2)]},
    'Q1(n)': {'rows': [('any', [0], 2, [4, 2], {'sep': '/'})]},
    # Line 0 repeats the reprint (a second copy of the question in the text layer). The law in words "//" in symbols,
    # line by line: the scheme's "//" parts answers that are mutually exclusive (its p3), each side [4+2].
    'Q1(o)': {'rows': [('pt', 1, 4, {'piece': 1, 'sep': '//', 'route': 'words'}),
                       ('pt', 2, 2, {'piece': 1, 'sep': '//', 'route': 'words'}),
                       ('pt', 1, 4, {'piece': 2, 'sep': '//', 'route': 'symbols'}),
                       ('pt', 2, 2, {'piece': 2, 'sep': '//', 'route': 'symbols'})]},
    # A drawing: the scheme's two lines are what it marks on it, [4+2].
    'Q1(p)': {'rows': [('crit', 0, 4), ('crit', 1, 2, {'note': 0})]},
    # The equation is in nuclide notation the text layer cannot hold: the paper's line is shown.
    'Q1(q)': {'question': 'A deuterium nucleus and a tritium nucleus fuse together to form a helium nucleus and '
                          'particle X as shown by the equation:',
              'rows': [('pt', 3, 6)],
              'qfigure': {'page': 2, 'rect': (110, 695, 455, 714),
                          'alt': 'The paper\'s line for Q1(q): hydrogen-2 (mass number 2, atomic number 1) plus '
                                 'hydrogen-3 (mass number 3, atomic number 1) gives helium-4 (mass number 4, atomic '
                                 'number 2) plus X. Identify X.'}},
    # The principle in words "//" as an equation with its notation, line by line, each side [4+2].
    'Q1(r)': {'rows': [('pt', 0, 4, {'piece': 1, 'sep': '//', 'route': 'words'}),
                       ('pt', 1, 2, {'piece': 1, 'sep': '//', 'route': 'words'}),
                       ('pt', 0, 4, {'piece': 2, 'sep': '//', 'route': 'equation'}),
                       ('pt', 1, 2, {'piece': 2, 'sep': '//', 'route': 'equation'})]},

    # ---------------------------------------------------------------- Q2 --
    # Q2(a)(i): [6+3] after (b)'s answer pays (a) 6 and (b) 3 in order; (b)'s formula is a stacked fraction.
    'Q2(a)(i)(a)': {'rows': [('pt', 0, 6)]},
    'Q2(a)(i)(b)': {'rows': [('pt', 1, 3, {'piece': 1, 'sep': ' / ',
                                           'note': 'The scheme also accepts the definition written as a formula in '
                                                   'symbols.'})]},
    # Line 0 repeats the reprint; line 3 is the cell's echo; line 4 is the scheme's note. The law in words "//" in
    # symbols, line by line, each side [4+2].
    'Q2(a)(ii)': {'rows': [('pt', 1, 4, {'piece': 1, 'sep': '//', 'route': 'words'}),
                           ('pt', 2, 2, {'piece': 1, 'sep': '//', 'route': 'words',
                                         'note': 'The scheme notes "[Allow F=ma …4]".'}),
                           ('pt', 1, 4, {'piece': 2, 'sep': '//', 'route': 'symbols'}),
                           ('pt', 2, 2, {'piece': 2, 'sep': '//', 'route': 'symbols',
                                         'note': 'The scheme notes "[Allow F=ma …4]".'})]},
    'Q2(a)(iii)': {'rows': [('pt', 1, 6), ('pt', 2, 3)]},
    # The graph's four criteria, [3] each.
    'Q2(b)(i)': {'rows': [('crit', 0, 3), ('crit', 1, 3), ('crit', 2, 3), ('crit', 3, 3)]},
    'Q2(b)(v)': {'rows': [('any', [0], 1, [3], {'sep': '/'})]},

    # ---------------------------------------------------------------- Q3 --
    # Two methods printed side by side, "//" between them on each line: the pin method or the screen method, each
    # line priced by [5+2+2] (the last line is common to both).
    'Q3(a)(ii)': {'rows': [('pt', 0, 5, {'piece': 1, 'sep': '//', 'route': 'pin'}),
                           ('pt', 1, 2, {'piece': 1, 'sep': '//', 'route': 'pin'}),
                           ('pt', 2, 2, {'route': 'pin'}),
                           ('pt', 0, 5, {'piece': 2, 'sep': '//', 'route': 'screen'}),
                           ('pt', 1, 2, {'piece': 2, 'sep': '//', 'route': 'screen'}),
                           ('pt', 2, 2, {'route': 'screen'})]},
    'Q3(b)(i)(a)': {'rows': [('pt', 0, 4, {'piece': 1, 'sep': ' / ', 'note': _SUBST}),
                             ('ask', 3, {'note': 'The scheme\'s next line of working, shown below, is priced 3 of '
                                                 'its [4+3+2].'}),
                             ('pt', 2, 2, {'note': _UNIT})],
                    'solution': {'page': 9, 'rect': (88, 324, 230, 384),
                                 'alt': 'The marking scheme\'s working: 1/f = 1/u + 1/v, or 1/40 = 1/30 + 1/v; then '
                                        '1/v = -1/120; then v = 120 cm.'}},
    # Line 0 is the descenders of the reprint above, read as a line.
    'Q3(b)(i)(b)': {'rows': [('pt', 1, 4, {'piece': 1, 'sep': ' /', 'note': _SUBST}),
                             ('ask', 2, {'note': 'The scheme\'s line for the object height, shown below, is priced 2 '
                                                 'of its [4+2]. ' + _UNIT})],
                    'solution': {'page': 9, 'rect': (88, 433, 245, 480),
                                 'alt': 'The marking scheme\'s working: m = v/u, or m = 120/30 = 4; then height of '
                                        'object = 18/4 = 4.5 cm.'}},
    'Q3(b)(ii)': {'rows': [('any', [0], 3, [6, 2, 1], {'sep': '/'})]},
    # Line 0 is descenders; line 2 is maths-font working, shown as printed.
    'Q3(b)(iii)': {'rows': [('pt', 1, 4),
                            ('ask', 3, {'note': 'The scheme\'s formula and substitution, shown below, are priced 3 '
                                                'of its [4+3+2].'}),
                            ('pt', 3, 2, {'note': _UNIT})],
                   'solution': {'page': 9, 'rect': (30, 592, 180, 650),
                                'alt': 'The marking scheme\'s working: v = 90 cm; 1/f = 1/u + 1/v, or 1/f = 1/30 + '
                                       '1/90 = 4/90; f = 22.5 cm.'}},

    # ---------------------------------------------------------------- Q4 --
    # Four parts the reader joined under one cell: each has its own ("any 2 [4+2]" twice, then [4+2] over (a), (b)).
    'Q4(a)(i)(a)': {'rows': [('any', [[0, 1, 2]], 2, [4, 2], {'sep': '/'})]},
    # The scheme's reprint drops the paper's "by" ("only some gases."): the paper's words.
    'Q4(a)(i)(b)': {'rows': [('any', [[0, 1, 2]], 2, [4, 2], {'sep': '/'})], 'question': 'by only some gases.'},
    'Q4(a)(ii)(a)': {'rows': [('pt', 0, 4)]},
    'Q4(a)(ii)(b)': {'rows': [('pt', 0, 2)]},
    # The slope and the temperature are maths-font working: the values after "≈" are kept, the working shown.
    'Q4(b)(i)': {'rows': [('pt', 0, 4),
                          ('pt', 1, 4, {'piece': 2, 'sep': '≈',
                                        'note': 'The scheme\'s working for the slope is shown below.'}),
                          ('pt', 2, 2),
                          ('pt', 3, 2, {'piece': 2, 'sep': '≈',
                                        'note': 'The scheme divides the slope by R, shown below. ' + _UNIT})],
                 'solution': {'page': 11, 'rect': (30, 600, 530, 700),
                              'alt': 'The marking scheme\'s working: m = (y2 - y1)/(x2 - x1); m = (9.95 - 5.1) x 10^3 '
                                     'over (4 - 2), about 2.425 x 10^3; PV = nRT, T = PV/nR; T = slope/R = 2.425 x '
                                     '10^3 over 8.31, about 292 K.'}},
    # Two methods side by side, "//" between them on each line: read off the graph, or pV = nRT; [4+2] each.
    'Q4(b)(ii)': {'rows': [('pt', 0, 4, {'piece': 1, 'sep': '//', 'route': 'graph'}),
                           ('pt', 1, 2, {'piece': 1, 'sep': '//', 'route': 'graph'}),
                           ('pt', 0, 4, {'piece': 2, 'sep': '//', 'route': 'formula'}),
                           ('pt', 1, 2, {'piece': 2, 'sep': '//', 'route': 'formula'})]},

    # ---------------------------------------------------------------- Q5 --
    # Q5(a)(i): [6+3] after (b) pays (a) 6 and (b) 3 in order; (a)'s formula is a stacked fraction.
    'Q5(a)(i)(a)': {'rows': [('pt', 1, 6, {'piece': 1, 'sep': ' / ',
                                           'note': 'The scheme also accepts the definition written as a formula in '
                                                   'symbols.'})]},
    'Q5(a)(i)(b)': {'rows': [('pt', [0, 1], 3)]},
    'Q5(a)(ii)': {'rows': [('any', [0], 2, [4, 2], {'sep': '/'})]},
    # The scheme glues "I²andΔθ", so the reprint's lift stops at "I".
    'Q5(b)(i)': {'question': 'Draw a graph, on graph paper, that shows the relationship between I 2 and Δθ.',
                 'rows': [('crit', 0, 3), ('crit', 1, 3), ('crit', 2, 3), ('crit', 3, 3), ('crit', 4, 3)]},
    'Q5(c)(ii)(a)': {'rows': [('pt', 0, 4),
                              ('ask', 2, {'note': 'The scheme substitutes the values, shown below, and prices this '
                                                  'line [2].'}),
                              ('pt', 2, 2)],
                     'solution': {'page': 14, 'rect': (80, 194, 180, 258),
                                  'alt': 'The marking scheme\'s working: Np/Ns = Vp/Vs; 9200/Ns = 230/6; Ns = 240 '
                                         'turns.'}},
    # The scheme glues "0.23A", so the reprint's lift stops at "0.".
    'Q5(c)(ii)(b)': {'question': 'the current in the primary circuit, if the current in the lamp is 0.23 A.'},

    # ---------------------------------------------------------------- Q6 --
    # (Needs the reader to open "6(b)", "6(c)", "6(d)"; see the docstring.)
    'Q6(a)(iii)': {'rows': [('pt', 1, 4), ('pt', 2, 4, {'piece': 1, 'sep': '//'}),
                            ('pt', 3, 4, {'piece': 1, 'sep': '//',
                                          'note': 'The scheme also accepts the law written as the ratio of the two '
                                                  'sines equal to a constant, shown below.'})],
                   'solution': {'page': 15, 'rect': (315, 250, 395, 292),
                                'alt': 'The marking scheme\'s alternative: sin i over sin r = constant.'}},
    'Q6(a)(iv)': {'rows': [('ask', 4, {'note': 'The scheme writes the formula with the two angles, shown below, and '
                                               'prices it [4].'}),
                           ('pt', 1, 2)],
                  'solution': {'page': 15, 'rect': (60, 306, 125, 331),
                               'alt': 'The marking scheme\'s working: n = sin 66 over sin 40.'}},
    'Q6(a)(vi)': {'rows': [('ask', 4, {'note': 'The scheme writes the formula for the critical angle, shown below, '
                                               'and prices it [4].'}),
                           ('pt', 1, 2)],
                  'solution': {'page': 15, 'rect': (60, 421, 115, 447),
                               'alt': 'The marking scheme\'s formula: n = 1 over sin C.'}},
    # "//" sets two complete explanations side by side (the rod attracts positive charges to the near side, or
    # repels negative charges to the far side): each route is [3+2]. The scheme's note allows a diagram for 5.
    'Q6(b)(iii)': {'rows': [('pt', 0, 3, {'piece': 1, 'sep': '//', 'route': 'attracts'}),
                            ('pt', 1, 2, {'piece': 1, 'sep': '//', 'route': 'attracts', 'note': 1}),
                            ('pt', 0, 3, {'piece': 2, 'sep': '//', 'route': 'repels'}),
                            ('pt', 1, 2, {'piece': 2, 'sep': '//', 'route': 'repels',
                                          'note': 'The scheme ends this line "(farthest from it)".'})]},
    # (i)'s cell [6] is printed inside its line; (ii) is two criteria [3] each. The reader joined them.
    'Q6(c)(i)': {'rows': [('pt', 0, 6, {'piece': 1, 'sep': '['})]},
    'Q6(c)(ii)': {'rows': [('crit', 0, 3), ('crit', 1, 3, {'note': 0})]},
    'Q6(c)(v)': {'lead': ['A moving-coil galvanometer operates on the principle demonstrated above.']},
    # A drawing: the scheme's line is what it marks on it, [5].
    'Q6(b)(vi)': {'rows': [('crit', 0, 5)]},
    # Line 0 is descenders.
    'Q6(d)(iv)': {'rows': [('pt', 1, 3), ('pt', 2, 3, {'note': 0})]},

    # ---------------------------------------------------------------- Q7 --
    # "6/28" is a maths-font fraction the text layer garbles; the value after "/" is kept.
    'Q7(a)': {'rows': [('pt', 0, 4, {'piece': 2, 'sep': ' / ',
                                     'note': 'The scheme also accepts the moles written as the mass over the molar '
                                             'mass.'}),
                       ('pt', 1, 2)]},
    # [4+2] after (ii) pays (i) 4 and (ii) 2. (ii) is a drawing of the orbital boxes; line 1 is the next reprint.
    'Q7(b)(i)': {'rows': [('pt', 0, 4)]},
    'Q7(b)(ii)': {'rows': [('ask', 2, {'note': 'The scheme draws the correct representation, shown below, and prices '
                                               'it 2 of the [4+2].'})],
                  'solution': {'page': 19, 'rect': (100, 219, 285, 242),
                               'alt': 'The marking scheme\'s three orbital boxes: the first holds two arrows, one up '
                                      'and one down; the second and third each hold one arrow pointing up.'}},
    # The half in {3, 1, 0, 1/2} is a stacked fraction the paper's text layer loses: the paper's line is shown.
    'Q7(c)(i)': {'qfigure': {'page': 9, 'rect': (110, 217, 525, 243),
                             'alt': 'The paper\'s line for Q7(c): the set of quantum numbers {3, 1, 0, 1/2} '
                                    'describes one of the electrons in an atom.'}},
    'Q7(c)(ii)': {'qfigure': {'page': 9, 'rect': (110, 217, 525, 243),
                              'alt': 'The paper\'s line for Q7(c): the set of quantum numbers {3, 1, 0, 1/2} '
                                     'describes one of the electrons in an atom.'}},
    # Line 0 is descenders; the second answer wraps onto line 3 before the cell.
    'Q7(e)': {'rows': [('pt', 1, 4), ('pt', [2, 3], 2, {'piece': 1, 'sep': '['})]},
    # The reprint's equation is read as an answer line.
    'Q7(h)': {'question': 'Balance the following equation: FeSO4 → Fe2O3 + SO2 + SO3', 'rows': [('pt', 1, 6)]},
    # Two statements of the law side by side, "//" between them on each line, each priced [4+2]. (Line 2 is the
    # nuclide of (j)'s reprint.)
    'Q7(i)': {'rows': [('pt', 0, 4, {'piece': 1, 'sep': '//', 'route': 'independent-of-path'}),
                       ('pt', 1, 2, {'piece': 1, 'sep': '//', 'route': 'independent-of-path', 'note': 0}),
                       ('pt', 0, 4, {'piece': 2, 'sep': '//', 'route': 'sum-of-heat-changes'}),
                       ('pt', 1, 2, {'piece': 2, 'sep': '//', 'route': 'sum-of-heat-changes', 'note': 0})]},
    # Q7(j) is left to the reader's draft (a PROBLEM): its two inline asks cannot be carded here yet. The paper
    # loses the nuclide ⁵⁶₂₆Fe and the full stop after it from the letter's lift ("... than an atom of"), so pc_all
    # glues that whole sentence onto a lower-case ask ("identify the atom,"), and roman (ii) has no reprint of its
    # own (the scheme prints "(i)identify the atom, (ii) state its atomic and mass numbers." as (i)'s one line).
    # Once the reader can keep an ask apart from its stem (see the report of 10 Dec 2026), these settle it:
    #   'Q7(j)': {'skip': 'the nuclide of the reprint, read as a line'},
    #   'Q7(j)(i)': {'question': 'identify the atom,', 'rows': [('pt', 0, 2)], 'qfigure': _NUCLIDE},
    #   'Q7(j)(ii)': {'question': 'state its atomic and mass numbers.', 'qfigure': _NUCLIDE,
    #                 # "28, 61" against [2 + 2]: the atomic number and the mass number, in the order asked.
    #                 'rows': [('pt', 0, 2, {'piece': 1, 'sep': ','}), ('pt', 0, 2, {'piece': 2, 'sep': ','})]},
    #   _NUCLIDE = {'page': 9, 'rect': (110, 441, 475, 461), 'alt': 'The paper\'s line for Q7(j): an atom has 2 more '
    #               'protons and 3 more neutrons than an atom of iron-56 (mass number 56, atomic number 26).'}
    # Line 0 is descenders.
    'Q7(k)': {'rows': [('pt', 1, 4), ('pt', 2, 2)]},
    # The scheme reprints the three romans on one line opening "(i)"; each part is asked in its own words.
    'Q7(l)(i)': {'question': 'an acidic oxide,'},
    'Q7(l)(ii)': {'question': 'a hydride with low solubility in water,'},
    'Q7(l)(iii)': {'question': 'a basic hydride.'},
    # "What two substances": [4+2], a menu.
    'Q7(m)': {'rows': [('any', [0], 2, [4, 2], {'sep': ','})]},
    # The scheme glues "acidH₂O", so the reprint's lift stops at "conjugate": the paper's words.
    'Q7(n)': {'question': 'Write (i) the formula of the acid which has the conjugate base H2PO4–, (ii) the formula of '
                          'the base which has the conjugate acid H2O.'},
    # Line 0 is descenders; the two criteria describe the structure (the scheme draws none).
    'Q7(r)': {'rows': [('crit', 1, 4), ('crit', 2, 2)]},

    # ---------------------------------------------------------------- Q8 --
    # Lines 3-5 are (ii)'s lead-in and equation, read as answers.
    'Q8(a)(i)': {'rows': [('pt', 0, 3), ('pt', 1, 3), ('pt', 2, 3, {'note': 0})]},
    'Q8(a)(ii)': {'rows': [('ask', 9, {'note': 'The scheme writes the equation, shown below, and prices it '
                                               '"[3 + 3 + 3]". [state symbols omitted ..(-1)]'})],
                  'lead': ['The following equation describes the process occurring when the first ionisation energy '
                           'of sodium is measured:', 'Na(g) → Na+(g) + e–'],
                  'solution': {'page': 22, 'rect': (60, 228, 175, 250),
                               'alt': 'The marking scheme\'s equation: Na+(g) gives Na2+(g) plus an electron.'},
                  # pc_all drops a lead-in's last line of six words or fewer as a dangling phrase, so the stem
                  # loses the equation: the paper's line is shown.
                  'qfigure': {'page': 10, 'rect': (138, 106, 294, 123),
                              'alt': 'The paper\'s equation for the first ionisation energy of sodium: Na(g) gives '
                                     'Na+(g) plus an electron.'}},
    # The second line opens on the "//" that continues the first; its words follow it.
    'Q8(b)(i)': {'rows': [('pt', 0, 4), ('pt', 1, 2, {'piece': 2, 'sep': '//'})]},
    'Q8(b)(ii)': {'rows': [('pt', 0, 2), ('pt', 1, 2),
                           ('ask', 2, {'note': 'The scheme\'s third point, shown below, is priced [2]. '
                                               '[average omitted ..(-1)]'})],
                  'solution': {'page': 23, 'rect': (60, 198, 285, 223),
                               'alt': 'The marking scheme\'s line: relative to 1/12th the mass of a C-12 isotope.'}},

    # ---------------------------------------------------------------- Q9 --
    'Q9(a)(iii)': {'rows': [('pt', 0, 3, {'piece': 2, 'sep': '=',
                                          'note': 'The scheme divides the mass by the relative molecular mass.'})]},
    # The concentration of H⁺ "//" the formula for pH earns the [4]; the pH itself [2] on either side.
    'Q9(a)(iv)': {'rows': [('pt', 0, 4, {'piece': 1, 'sep': '//', 'route': 'concentration'}),
                           ('pt', 1, 2, {'route': 'concentration'}),
                           ('pt', 0, 4, {'piece': 2, 'sep': '//', 'route': 'formula'}),
                           ('pt', 1, 2, {'route': 'formula'})]},
    'Q9(b)': {'skip': 'the stem\'s equation, shown as print on the parts'},
    'Q9(b)(i)': {'rows': [('pt', 0, 3)]},
    'Q9(b)(ii)': {'rows': [('pt', 1, 3)]},
    # The scheme prints "an in an inaccurate"; the paper's words are used.
    'Q9(b)(vi)': {'question': 'Explain why this does not result in an inaccurate result.', 'rows': [('pt', 1, 3)]},
    # Lines 3-4 are (xi)'s lead-in, read as answers.
    'Q9(b)(x)': {'rows': [('pt', [0, 1, 2], 3)], 'picture': True},
    # "or": the titration formula (its substitution is maths-font, shown as printed) or the moles route; each line
    # [3]. The moles route is the rows; the formula route is the solution crop.
    'Q9(b)(xi)(a)': {'rows': [('pt', 4, 3, {'piece': 1, 'sep': '['}), ('pt', 5, 3, {'piece': 1, 'sep': '['}),
                              ('pt', 6, 3, {'piece': 1, 'sep': '[',
                                            'note': 'The scheme also accepts the titration formula, its values '
                                                    'substituted and the answer, shown below, each line priced [3].'})],
                     'solution': {'page': 25, 'rect': (88, 482, 530, 545),
                                  'alt': 'The marking scheme\'s first route: M1V1/n1 = M2V2/n2; 13.2 x 0.15 over 1 = '
                                         '25 x M2 over 2; M2 = 0.1584 moles per litre; each line [3].'}},

    # --------------------------------------------------------------- Q10 --
    # Lines 3-4 are (ii)'s lead-in and the list of metals, read as answers.
    'Q10(a)(i)': {'rows': [('pt', 0, 4), ('pt', [1, 2], 2)]},
    'Q10(a)(ii)': {'rows': [('pt', 0, 6)]},
    'Q10(c)': {'skip': 'the stem\'s equation, read as lines'},
    # The balanced equation's charges and states are stacked; the scheme's print is shown.
    'Q10(c)(i)': {'rows': [('ask', 6, {'note': 'The scheme writes the balanced equation, shown below, and prices it '
                                               '[4+2].'})],
                  'lead': ['O2(g) + H+ + e– → H2O(l)'],
                  'solution': {'page': 26, 'rect': (60, 706, 200, 742),
                               'alt': 'The marking scheme\'s equation: O2(g) + 4H+(g) + 4e- gives 2H2O(l).'}},
    'Q10(c)(ii)': {'rows': [('ask', 6, {'note': 'The scheme writes the equation, shown below, and prices it '
                                                '[4+2].'})],
                   'lead': ['O2(g) + H+ + e– → H2O(l)'],
                   'solution': {'page': 27, 'rect': (60, 78, 200, 112),
                                'alt': 'The marking scheme\'s equation: 2H2(g) gives 4H+(g) + 4e-.'}},
    'Q10(c)(iii)': {'rows': [('pt', 0, 4), ('pt', 1, 2)], 'lead': ['O2(g) + H+ + e– → H2O(l)']},
    # The (iv) reprint "Calculate how many" is the start of (a)'s ask. The paper's figure labels are read between
    # those words and (a)'s, so they cannot be lifted as one 'question' (0.625), and pc_all drops a stem's last
    # phrase of six words or fewer before a capitalised ask ("Faradays ..."). The words printed above (a) are given
    # again as its lead-in: pc_all drops that copy, and the (iv) lift "Calculate how many" stays the stem's last
    # words, directly before the ask.
    'Q10(c)(iv)(a)': {'lead': ['Calculate how many']},

    # --------------------------------------------------------------- Q11 --
    # Two lines carry four classifications; [4+4+2+2] pays them in the order printed.
    'Q11(a)(i)': {'rows': [('pt', 0, 4, {'piece': 1, 'sep': '&'}),
                           ('pt', 0, 4, {'piece': 2, 'sep': '&', 'note': 'The scheme prints "aromatic: A & D".'}),
                           ('pt', 1, 2, {'piece': 1, 'sep': '&'}),
                           ('pt', 1, 2, {'piece': 2, 'sep': '&', 'note': 'The scheme prints "aliphatic: B & C".'})]},
    # "functional groups E, F, G & H" are drawn on the page.
    'Q11(a)(iii)': {'picture': True},
    # Line 0 is descenders of the reprint above.
    'Q11(b)(i)': {'rows': [('pt', 1, 3)]},
    'Q11(b)(v)': {'rows': [('pt', 1, 5), ('pt', 2, 2), ('pt', 3, 2)]},
    'Q11(b)(vi)': {'lead': ['Ethyne undergoes the three reactions shown in the diagram below.']},
    # Line 0 is descenders of the reprint above.
    'Q11(b)(vii)': {'lead': ['Ethyne undergoes the three reactions shown in the diagram below.'],
                    'rows': [('pt', 1, 3)]},

    # --------------------------------------------------------------- Q12 --
    # (Needs the reader to open "12(b)", "12(c)(i)", "12 (d)"; see the docstring.)
    # "State two ways": a menu, [4+2].
    'Q12(a)(i)': {'rows': [('any', [0, 1], 2, [4, 2])]},
    'Q12(b)': {'skip': 'the stem\'s equations, shown as print on the parts'},
    # The first step of (i) and (ii) is set in the reprint's regular type; the division is maths-font.
    'Q12(b)(i)': {'question': 'How many moles of water are produced?',
                  'rows': [('rp', 1, 2), ('pt', 0, 1, {'piece': 2, 'sep': '=',
                                                       'note': 'The scheme divides the mass of water by 18.'})]},
    'Q12(b)(ii)': {'question': 'How many grams of Mg(OH)2 is present in the mixture?',
                   'rows': [('rp', 1, 2), ('pt', 0, 1)]},
    'Q12(b)(iv)': {'rows': [('pt', 0, 3, {'piece': 2, 'sep': '=',
                                          'note': 'The scheme divides the mass of MgO by its relative molecular '
                                                  'mass.'}),
                            ('pt', 1, 2)]},
    'Q12(b)(vi)': {'rows': [('pt', 1, 3), ('pt', 2, 2)]},
    # Lines 2-3 are (ii)'s lead-in and equation, read as answers.
    'Q12(c)(i)': {'rows': [('pt', 0, 4), ('pt', 1, 2)]},
    'Q12(c)(ii)': {'lead': ['The following balanced equation represents the complete combustion of methanol:',
                            '2CH3OH(l) + 3O2(g) → 2CO2(g) + 4H2O(l)'],
                   'rows': [('pt', 0, 3)]},
    # Lines 0-2 are the question's data. Each of the five working lines is [2]; three hold equations the text layer
    # garbles (an underline read as a fraction bar, "2½" as "21/2"), so those rows keep the line's ΔH and the
    # working is shown as printed.
    'Q12(c)(iv)': {'question': 'Calculate the heat of combustion of N2 from the following data:',
                   'rows': [('pt', 3, 2), ('pt', 4, 2),
                            ('pt', 5, 2, {'piece': 2, 'sep': 'O2(g)/2',
                                          'note': 'The scheme\'s equation for this line is shown below.'}),
                            ('pt', 6, 2, {'piece': 2, 'sep': 'O5(g)',
                                          'note': 'The scheme\'s equation for this line is shown below.'}),
                            ('pt', 7, 2, {'piece': 2, 'sep': '→N₂O5(g)',
                                          'note': 'The scheme\'s equation for this line is shown below.'})],
                   'picture': True,
                   'solution': {'page': 31, 'rect': (60, 364, 525, 462),
                                'alt': 'The marking scheme\'s working, five lines each [2]: 2N2 + 6O2 + 2H2 gives '
                                       '4HNO3, ΔH = -696.4; 4HNO3 gives 2N2O5 + 2H2O, ΔH = 153.2; 2H2O gives 2H2 + '
                                       'O2, ΔH = 571.6; 2N2 + 5O2 gives 2N2O5, ΔH = 28.4; N2 + 2½O2 gives N2O5, '
                                       'ΔH = 14.2 kJ mol-1.'}},
    'Q12(d)(iv)': {'rows': [('any', [0], 2, [3, 3], {'sep': '/'}), ('any', [1, 2, 3], 2, [1, 1])]},
    'Q12(d)(v)': {'rows': [('any', [1, 2, 3], 1, [4])]},
}

# Lead-ins a later part needs that the reader gives only to the part after them, lifted from the paper.
_X = 'The first 10 successive ionisation energies of element X are shown on the right.'
_LIST = ['The following is a list of metals arranged in order of their increasing ability to act as oxidising agents:',
         'K Mg Zn Fe Ni Pb']
_TITRE = 'On average, 13.2 cm3 of 0.15 M H2SO4 were required to neutralise the 25 cm3 portions of the diluted NH4OH ' \
         'solution.'
for _k in ('Q8(a)(iv)', 'Q8(a)(v)', 'Q8(a)(vi)', 'Q8(a)(vii)', 'Q8(a)(viii)'):
    LEDGER.setdefault(_k, {}).setdefault('lead', []).append(_X)
for _k in ('Q10(a)(ii)', 'Q10(a)(iii)', 'Q10(a)(iv)'):
    LEDGER.setdefault(_k, {}).setdefault('lead', []).extend(_LIST)
for _k in ('Q9(b)(xi)(a)', 'Q9(b)(xi)(b)', 'Q9(b)(xi)(c)'):
    LEDGER.setdefault(_k, {}).setdefault('lead', []).append(_TITRE)

# 10 Dec 2026 (ledger helper, check mode): a reading of every card against the scheme and paper.

# Q9(b): the scheme glues its units ("20cm³", "500cm³", "0.15M"), so its reprint of the letter's lead-in is not
# found in the paper and no part showed it. The lead-in, lifted from the paper, goes on every part except (iii) and
# (vi), whose own lead-ins say what they need and would print before it. (vii) asks about "the above titration": it
# gets the lead-in too, printed after its own line about the curves. The parts of (xi) are asked "Calculate (a) ...":
# the word printed above them is given last, so each part is asked in full.
_TITRATION = ('To determine the ammonia concentration in a household cleaning product a chemist diluted 20 cm3 of the '
              'product to 500 cm3 using deionised water. 25 cm3 portions of the diluted solution were titrated against '
              '0.15 M H2SO4. In solution ammonia (NH3) exists as ammonium hydroxide (NH4OH), a weak base. The '
              'following reaction occurs during this titration: 2NH4OH + H2SO4 → (NH4)2SO4 + 2H2O')
for _k in ('Q9(b)(i)', 'Q9(b)(ii)', 'Q9(b)(iv)', 'Q9(b)(v)', 'Q9(b)(vii)', 'Q9(b)(viii)', 'Q9(b)(ix)', 'Q9(b)(x)'):
    LEDGER.setdefault(_k, {}).setdefault('lead', []).append(_TITRATION)
for _k in ('Q9(b)(xi)(a)', 'Q9(b)(xi)(b)', 'Q9(b)(xi)(c)'):
    LEDGER[_k]['lead'] = [_TITRATION, _TITRE, 'Calculate']

# Q6(b): the rod and the ball, printed above (iii), are what (iv) to (vi) ask about.
_ROD = ('A plastic rod is rubbed with a cloth and becomes negatively charged. The rod is then held close to a neutral '
        'metallic ball suspended from a nylon thread.')
for _k in ('Q6(b)(iv)', 'Q6(b)(v)', 'Q6(b)(vi)'):
    LEDGER.setdefault(_k, {}).setdefault('lead', []).append(_ROD)

# Q12(b): the two equations and the mass of water, printed under the letter's lead-in, are what (ii) to (vi) work
# from. Part (i) carries the reader's lift of the water sentence, cut short at "0." by the scheme's glued "0.315g"
# (a reader defect; a second copy would print after it), so the paper's lines are shown on it.
_MG = ['MgO + CO2 → MgCO3 Mg(OH)2 + CO2 → MgCO3 + H2O', 'The mass of water produced is 0.315 g.']
for _k in ('Q12(b)(ii)', 'Q12(b)(iii)', 'Q12(b)(iv)', 'Q12(b)(v)', 'Q12(b)(vi)'):
    LEDGER.setdefault(_k, {}).setdefault('lead', []).extend(_MG)
LEDGER['Q12(b)(i)']['qfigure'] = {'page': 14, 'rect': (110, 462, 345, 519),
                                  'alt': 'The paper\'s lines for Q12(b): MgO plus CO2 gives MgCO3; Mg(OH)2 plus CO2 '
                                         'gives MgCO3 plus H2O; the mass of water produced is 0.315 g.'}

# Q6(c): the scheme's glued "8.620g." cuts the letter's lift at "the balance reads 8." (a reader defect): (i), which
# asks about that reading, shows the paper's lead-in; (iii) asks about pole X, so it shows the drawing.
LEDGER.setdefault('Q6(c)(i)', {})['qfigure'] = {
    'page': 8, 'rect': (110, 57, 352, 132),
    'alt': 'The paper\'s lead-in to Q6(c): a magnet with poles X and Y is supported by a frame on an electronic mass '
           'balance reading 7.980 g; when the current I flows in the wire the balance reads 8.620 g.'}
LEDGER.setdefault('Q6(c)(iii)', {})['qfigure'] = {
    'page': 8, 'rect': (349, 38, 585, 207),
    'alt': 'The apparatus of Q6(c): a U-shaped magnet standing on an electronic balance, its two poles labelled Y '
           '(left) and X (right); a wire carrying a current I, its direction shown by arrows, runs between the poles.',
    'labels': [('X', 'the pole on the right of the magnet', True), ('Y', 'the pole on the left of the magnet', False)]}

# The paper's figure labels are read between these asks' words, so the lift loses some of them (a reader defect,
# and a 'question' does not lift either): the ask as printed is shown.
LEDGER.setdefault('Q8(a)(v)', {})['qfigure'] = {
    'page': 10, 'rect': (110, 301, 302, 346),
    'alt': 'The paper\'s words for Q8(a)(v): Identify element X if it occurs in period 3 of the periodic table. '
           'Justify your answer.'}
LEDGER.setdefault('Q11(b)(vi)', {})['qfigure'] = {
    'page': 13, 'rect': (110, 568, 300, 643),
    'alt': 'The paper\'s words for Q11(b)(vi): Classify the reactions resulting in the products X and Y as being '
           'either an oxidation, reduction, hydrogenation or a substitution reaction.'}

# Q10: the list of metals is a lead-in's last line of six words, which pc_all drops from the stem; (a)(iv) and
# (b)(ii) ask about it, so the paper's list is shown.
_METALS = {'page': 12, 'rect': (110, 78, 525, 107),
           'alt': 'The paper\'s list for Q10(a): metals arranged in order of their increasing ability to act as '
                  'oxidising agents: K, Mg, Zn, Fe, Ni, Pb.'}
LEDGER['Q10(a)(iv)']['qfigure'] = _METALS
LEDGER.setdefault('Q10(b)(ii)', {})['qfigure'] = _METALS

# Topics the vocabulary files plainly wrong (by the ask's own words).
_TOPICS = {
    'Q1(d)': '0-8',                                                   # work done
    'Q1(e)': '5-9',                                                   # properties of electromagnetic waves
    'Q1(f)': '7-0',                                                   # the wave nature of electrons
    'Q1(o)': '6-16',                                                  # Faraday's law of induction
    'Q1(q)': '7-7',                                                   # nuclear fusion
    'Q3(b)(i)(b)': '5-1', 'Q3(b)(ii)': '5-1', 'Q3(b)(iii)': '5-1',    # a concave mirror's image
    'Q4(a)(iv)': '1-3', 'Q4(b)(i)': '1-3', 'Q4(b)(ii)': '1-3', 'Q4(b)(iii)': '1-3', 'Q4(b)(iv)': '1-3',  # gas laws
    'Q6(a)(i)': '5-2', 'Q6(a)(ii)(a)': '5-2', 'Q6(a)(ii)(b)': '5-2', 'Q6(a)(iii)': '5-2', 'Q6(a)(v)': '5-2',  # refraction
    'Q6(b)(iii)': '6-1', 'Q6(b)(iv)': '6-1', 'Q6(b)(v)': '6-1',      # charging by induction, earthing
    'Q6(b)(vi)': '6-2',                                               # distribution of charge
    'Q6(c)(i)': '6-15', 'Q6(c)(ii)': '6-15', 'Q6(c)(iii)': '6-15',  # force on a current in a magnetic field
    'Q7(i)': '8-5',                                                   # Hess's law
    'Q7(l)(i)': '8-5', 'Q7(l)(ii)': '8-5', 'Q7(l)(iii)': '8-5',      # oxides and hydrides
    'Q10(b)(i)(a)': '8-3', 'Q10(b)(i)(b)': '8-3', 'Q10(b)(ii)': '8-3',  # displacement, the electrochemical series
}
for _k, _v in _TOPICS.items():
    LEDGER.setdefault(_k, {})['topic'] = 'physics-and-chemistry-' + _v

"""Physics and Chemistry 2023 Higher Level: the units the scheme's cells do not settle on their own.

Read against the scheme (2023-hl.pdf, 36 pages, marking pages 5 to 35) and the paper (12 pages), each region
rendered and looked at on 10 December 2026. Every row is a line, or a piece of a line, the scheme prints; every
mark is the scheme's cell. This is an older ("era A") scheme: the reprint is bold with the ask's tariff at the
right margin, and each answer line is priced at its end ("…3").
"""
LEDGER = {
    # ---------------------------------------------------------------- Q1
    # The scheme's line ends in a stray "/" with nothing after it; the line before it is the substitution.
    'Q1(b)': {'rows': [('pt', 0, 3), ('pt', 1, 3, {'piece': 1, 'sep': '/', 'note': 0})],
              # Figure 1 is a road sign drawn beside (b) and (c); the ask does not need it.
              'picture': False},
    # The scheme reprints "focal point"; the paper prints "focus?", and the lift stopped at "its".
    'Q1(h)': {'question': 'What type of mirror forms an image at infinity of an object placed at its focus?'},
    # The note's formula is a stacked fraction the text layer reads as "C = d".
    'Q1(l)': {'rows': [('pt', 0, 6, {'note': 'The scheme allows 3 marks for C = εA/d.'})]},
    # Figure 2 is drawn beside (k), (l) and (m): the card shows the figure alone.
    'Q1(k)': {'picture': False,
              'qfigure': {'page': 2, 'rect': (320, 498, 560, 592),
                          'alt': 'Figure 2: a longitudinal wave drawn as a row of vertical lines, bunched close '
                                 'together in places and spread apart between them, with an arrow pointing right. '
                                 'A bracket labelled A spans a stretch of the wave from above.',
                          'labels': [('A', 'the length of wave spanned by the bracket above the drawing', True)]}},
    # Figure 3's labels ("–α", "–β", "?") are read into the ask's lines; the ask is lifted in three slices
    # that leave them out, in the paper's own order.
    'Q1(r)': {'lead': ['Figure 3 represents the last two stages of a', 'radioactive decay chain. Identify the last'],
              'question': 'isotope of the chain which is formed when a bismuth–211 nucleus emits an alpha particle, '
                          'and then its daughter nucleus (D) emits a beta particle.',
              'picture': False,
              'qfigure': {'page': 2, 'rect': (352, 680, 540, 737),
                          'alt': 'Figure 3: three circles joined by arrows. A circle marked Bi–211, an arrow marked '
                                 '–α to a circle marked D, then an arrow marked –β to a circle marked with a '
                                 'question mark.',
                          'labels': [('D', 'the circle reached from Bi–211 by the arrow marked –α', True)]}},

    # ---------------------------------------------------------------- Q2
    # (vi) needs the child's mass and the height, printed before (v). (The letter's "Define" stays at the head of
    # the stem when a lead-in follows it, as it does on (v): reported.)
    'Q2(a)(vi)': {'lead': ['Figure 4 shows how an architect incorporated an access ramp into a building design. A '
                           'child of mass 21.0 kg used the ramp to enter the building, the floor of which is 2.5 m '
                           'vertically above the ground.']},
    'Q2(b)(i)': {'rows': [('crit', 0, 3), ('crit', 1, 3), ('crit', 2, 3), ('crit', 3, 3, {'note': 0})],
                 'solution': {'page': 8, 'rect': (180, 250, 425, 610),
                              'alt': 'The marking scheme\'s graph of work (J), 0 to 2500, against force (N), 0 to 80: '
                                     'seven plotted points, the origin among them, on a dotted straight line '
                                     'through the origin.'}},
    # The scheme's own heading lines ("Work from candidate's chosen points.", "e.g.") are bold and were read as
    # reprint. Two routes, either side of "or or", each "2×3": force on the x-axis, or work on the x-axis.
    'Q2(b)(iii)': {'question': 'Find the value of this quantity from your graph.',
                   'rows': [('pt', 0, 3, {'route': 'force-on-x-axis',
                                          'note': 'The scheme works the slope from the candidate\'s own chosen '
                                                  'points; these are its example.'}),
                            ('pt', 1, 3, {'route': 'force-on-x-axis', 'note': 0}),
                            ('pt', 5, 3, {'route': 'work-on-x-axis',
                                          'note': 'The scheme prints this route "if work given on x-axis, marks may '
                                                  'be earned", worked from example points.'}),
                            ('pt', 6, 3, {'route': 'work-on-x-axis', 'note': 1})]},

    # ---------------------------------------------------------------- Q3
    # Figure 5 is a photograph beside (i) and (ii); the ask does not need it.
    'Q3(a)(ii)': {'picture': False},
    'Q3(a)(iii)': {'rows': [('crit', 0, 3), ('crit', 1, 3), ('crit', 2, 3), ('crit', 3, 3, {'note': 0})],
                   'solution': {'page': 11, 'rect': (85, 150, 470, 605),
                                'alt': 'The marking scheme\'s graph of pressure (kPa), 0 to 140, against temperature '
                                       '(K), 0 to 400: seven plotted points and the origin on a dotted straight '
                                       'line through the origin.'}},
    # The underline is lost in the text; the paper's sentence is shown with it.
    'Q3(b)(iii)': {'qfigure': {'page': 4, 'rect': (138, 428, 540, 462),
                               'alt': 'The paper\'s sentence for Q3(b)(iii), with the words "thermometric property" '
                                      'underlined.'}},
    # (iv): one list of accepted answers over four lines, priced …6; its fifth line is (v)'s lead-in.
    'Q3(b)(iv)': {'rows': [('pt', [0, 1, 2, 3], 6)]},
    # (v): line 0 is the power "4" of "9.40 × 10⁴", lifted out of the substitution, which the third alternative of
    # line 1 therefore prints without it: the formula is kept. The lead-in's fraction reads "273.16( Pₜₚ)" in the
    # paper's text layer, so the paper's expression is shown as printed.
    'Q3(b)(v)': {'rows': [('pt', 1, 2, {'piece': 1, 'sep': ' / ',
                                        'note': 'The scheme also accepts the expression rearranged for Pₜₚ, and the '
                                                'values substituted into it.'}),
                          ('pt', 2, 1, {'note': 0})],
                 'qfigure': {'page': 4, 'rect': (108, 482, 545, 562),
                             'alt': 'The paper\'s definition before Q3(b)(v): T = 273.16 multiplied by the fraction '
                                    'P with subscript T over P with subscript tp, where these are the pressure '
                                    'readings of a constant volume gas thermometer at temperature T and at the '
                                    'triple point temperature of water.'}},

    # ---------------------------------------------------------------- Q4
    # "State whether a change occurs in (iv) its speed, (v) its frequency, (vi) its wavelength, ...": each part
    # carries the sentence's opening (the closing words can only be lifted with the other parts' words).
    'Q4(a)(v)': {'lead': ['State whether a change occurs in']},
    'Q4(a)(vi)': {'lead': ['State whether a change occurs in']},
    'Q4(b)(ii)': {'rows': [('crit', 0, 2), ('crit', 1, 2)],
                  'solution': {'page': 13, 'rect': (40, 556, 400, 714),
                               'alt': 'The marking scheme\'s ray diagram: an upright object arrow between a convex '
                                      'lens and its focus; two rays from its tip pass through the lens and spread '
                                      'out, and dashed lines traced back from them meet above and behind the '
                                      'object at a larger upright image, drawn dotted, on the same side of the '
                                      'lens.'}},

    # ---------------------------------------------------------------- Q5
    'Q5(b)(iii)': {'lead': ['Calculate the current flowing']},
    'Q5(b)(iv)': {'lead': ['Calculate the current flowing']},
    # Figure 7 is drawn beside Q5(b), so a cut of the page holds (b)'s parts: (i) shows the drawing alone, and
    # (ii) and (iii) do not ask about it.
    'Q5(c)(i)': {'picture': False,
                 'qfigure': {'page': 5, 'rect': (380, 545, 545, 712),
                             'alt': 'Figure 7: a dynamo. A rectangular loop sits between the N and S poles of a '
                                    'horseshoe magnet; below it two dark blocks press against a ring on the '
                                    'loop\'s axle, and the blocks are wired to a meter marked G. Labels A, B and C '
                                    'point to parts of it.',
                             'labels': [('A', 'the rectangular loop between the poles of the magnet', True),
                                        ('B', 'the dark block pressing against the ring below the loop', True),
                                        ('C', 'the ring on the loop\'s axle, between the two dark blocks', True)]}},
    'Q5(c)(ii)': {'picture': False},
    'Q5(c)(iii)': {'picture': False},

    # ---------------------------------------------------------------- Q6
    # "first correct from either …6 second correct from other …3": a statement about mass and one about weight.
    'Q6(a)(i)': {'rows': [('any', [[0, 1, 2], [3, 4, 5]], 2, [6, 3])],
                 'note': 'The scheme prices this "first correct from either …6 second correct from other …3".'},
    # "What is meant by (ii) the frequency, (iii) the wavelength, of a wave?"
    'Q6(b)(iii)': {'lead': ['What is meant by']},
    # The tariff "4×3, or 2×6" was read into the reprint. Two routes either side of "or or", each 12.
    'Q6(b)(iv)': {'question': 'Calculate the wavelength of the wave associated with photons of energy 7.5 × 10–19 J.',
                  'rows': [('pt', 0, 3, {'route': 'frequency-first'}), ('pt', 1, 3, {'route': 'frequency-first'}),
                           ('pt', 2, 3, {'route': 'frequency-first'}),
                           ('pt', 3, 3, {'route': 'frequency-first', 'note': 0}),
                           ('pt', 5, 6, {'route': 'energy-and-wavelength'}),
                           ('pt', 6, 6, {'route': 'energy-and-wavelength', 'note': 1})]},
    'Q6(c)(ii)': {'rows': [('crit', 0, 6)]},
    # The scheme reprints "around the sphere"; the paper prints "around this sphere".
    'Q6(c)(iii)': {'question': 'the electrical field around this sphere.',
                   'lead': ['Draw separate diagrams to show'],
                   'rows': [('crit', 0, 3), ('crit', 1, 3)]},
    # (v) and (vi) were read as one run because (v)'s bracketed deduction has no cell: each has its own.
    'Q6(c)(v)': {'rows': [('pt', 0, 3, {'route': 'in-words'}), ('pt', 1, 3, {'route': 'in-words'}),
                          ('pt', 3, 6, {'route': 'formula',
                                        'note': 'The scheme deducts 1 mark for the formula written as '
                                                'F = q₁q₂/d².'})]},
    'Q6(c)(vi)': {'rows': [('pt', 0, 6, {'note': 0})]},
    # The nuclear equations are set in nuclide notation the text layer cannot hold; line 0 is the reprint.
    'Q6(d)(i)': {'rows': [('pt', 1, 6)], 'picture': False,
                 'qfigure': {'page': 6, 'rect': (80, 590, 360, 610),
                             'alt': 'The paper\'s reaction (i): uranium-235 (mass number 235, atomic number 92) plus '
                                    'a neutron gives krypton-92 (atomic number 36) plus barium-141 (atomic number '
                                    '56) plus three neutrons plus energy.'}},
    'Q6(d)(ii)': {'rows': [('pt', 1, 6)], 'picture': False,
                  'qfigure': {'page': 6, 'rect': (80, 609, 330, 628),
                              'alt': 'The paper\'s reaction (ii): two helium-3 nuclei (mass number 3, atomic number '
                                     '2) give a helium-4 nucleus (mass number 4, atomic number 2) plus two '
                                     'hydrogen-1 nuclei (mass number 1, atomic number 1) plus energy.'}},

    # ---------------------------------------------------------------- Q7
    # Q7(a) asks (i) and (ii) inline and the scheme prices them "first correct …4, second…2": the reader's joint
    # card at the letter is right, but it is never written (reported 10 December 2026: the letter is itself one
    # of the joint's units, so it is filed under its own joint and skipped). Inert until then: the reprint line
    # read as an answer, and the page for the ion's nuclide notation.
    'Q7(a)': {'drop': ['(ii) electrons, are there in a ₄Be ion?'], 'picture': True},
    # Figure 9's arrows are read into the ask's lines; the ask is lifted in slices that leave them out.
    'Q7(b)': {'lead': ['Figure 9 represents the 9 outer electrons in the 4s and 3d sub‐levels of a neutral atom of a',
                       'certain transition element in its ground state.'],
              'question': 'What is the element?',
              'picture': False,
              'qfigure': {'page': 7, 'rect': (345, 168, 525, 226),
                          'alt': 'Figure 9: six boxes in a row, the first labelled 4s and the other five 3d. The 4s '
                                 'box and the first two 3d boxes each hold a pair of opposed arrows; the last three '
                                 '3d boxes hold one arrow each.'}},
    # "graphite" read as "graph": no figure.
    'Q7(d)': {'picture': False},
    # Figure 10 is a photograph beside (g), (h) and (i); the ask does not need it.
    'Q7(j)': {'picture': False},
    # Figure 11 is drawn beside (p) and (q).
    'Q7(o)': {'picture': False,
              'qfigure': {'page': 7, 'rect': (440, 575, 560, 703),
                          'alt': 'Figure 11: a benzene ring drawn as a hexagon with a circle inside, with a CH3 '
                                 'group bonded to one corner.'}},
    # Two drawn structures, "first correct …4, second …2"; the scheme prints no words.
    'Q7(r)': {'rows': [('ask', 6, {'note': 'The scheme draws the two structures, shown below, and prices them "first '
                                           'correct …4, second …2"; the hydrogen atoms need not be shown.'})],
              'solution': {'page': 23, 'rect': (55, 80, 300, 312),
                           'alt': 'The marking scheme\'s two structures of C4H10, every atom and bond shown: a '
                                  'straight chain of four carbon atoms, and a chain of three carbon atoms with a CH3 '
                                  'group on the middle one; below them the scheme\'s note "[Hs need not be '
                                  'explicitly shown]".'}},

    # ---------------------------------------------------------------- Q8
    # "element:" and "compound:" head their answers: each heading and its answer is one option.
    'Q8(a)(i)': {'rows': [('any', [[0, 1, 2], [3, 4]], 2, [2, 1])]},
    'Q8(a)(ii)': {'rows': [('any', [[0, 1], [2, 3, 4]], 2, [2, 1])]},
    # The scheme reprints (b)'s letter at the top of page 25 with (iv)'s lead-in, so every part of (b) carries it
    # (reported). Figure 12 is a photograph beside (i) to (iii) that no part needs.
    'Q8(b)(i)': {'picture': False},
    'Q8(b)(ii)': {'picture': False},
    'Q8(b)(iii)': {'lead': ['Write the s, p, electron configuration for'], 'picture': False},
    # The flame test is a table of three methods, each three steps priced …3 ("3×3"); the reader reads only
    # fragments of its cells, so the table is shown as printed.
    'Q8(b)(iv)': {'rows': [('ask', 9, {'note': 'The scheme prints three methods in a table, shown below; each of the '
                                               'three steps of the method used is priced …3.'})],
                  'picture': False,
                  'solution': {'page': 25, 'rect': (55, 84, 480, 326),
                               'alt': 'The marking scheme\'s table of three methods, each step priced …3. Method 1: '
                                      'use a (clean) platinum wire*; dip wire in solid; hold salt in (over) hot '
                                      '(blue) part of (Bunsen) flame / observe colour of flame. Method 2: use a damp '
                                      'splint (stick); dip splint (stick) in solid; hold salt in (over) hot (blue) '
                                      'part of (Bunsen) flame / observe colour of flame. Method 3: prepare a '
                                      'solution of the solid in water and ethanol (propanol); spray solution; onto '
                                      '(into) hot (blue) part of flame (Bunsen) / observe colour of flame. Below: '
                                      '*[allow \'inoculating loop\', or \'spatula\' for \'platinum wire\'].'}},
    'Q8(b)(v)': {'rows': [('pt', 0, 3)], 'picture': False},
    'Q8(c)(ii)': {'rows': [('crit', 0, 6), ('crit', 1, 3)]},

    # ---------------------------------------------------------------- Q9
    # The scheme drops "above"; the underline is lost in the text, so the paper's opening is shown with it.
    'Q9(a)(i)': {'question': 'Explain the underlined term above.', 'picture': False,
                 'qfigure': {'page': 8, 'rect': (80, 381, 545, 426),
                             'alt': 'The opening of Question 9 on the paper, with the words "standard solution" '
                                    'underlined.'}},
    # Figure 13 is drawn beside Q9(c).
    'Q9(a)(ii)': {'picture': False,
                  'qfigure': {'page': 8, 'rect': (445, 470, 580, 760),
                              'alt': 'Figure 13: a flask with a long narrow neck, a mark on the neck, a round '
                                     'stopper and a wide pear-shaped base printed with 250 cm³.'}},
    # "any three in appropriate order …3×3" closes the last option's line: cut away, said in the note.
    'Q9(a)(iii)': {'rows': [('any', [0, 1, 2, 3, 4, 5, 6, 7], 3, [3, 3, 3],
                             {'sep': 'any three in appropriate order'})],
                   'note': 'The scheme accepts any three of these, "in appropriate order".'},
    'Q9(b)(ii)': {'rows': [('any', [0, 1, 2, 3, 4, 5, 6, 7], 3, [3, 3, 3],
                            {'sep': 'any three in appropriate order'})],
                  'note': 'The scheme accepts any three of these, "in appropriate order".'},
    # (vi) and (vii) took the stem's equation as their opening; their own opening is the sentence above (v).
    'Q9(c)(vi)': {'lead': ['On average, 18.65 cm3 of the diluted vinegar were required to neutralise 25.0 cm3 of '
                           'this KOH solution. Calculate the concentration of CH3COOH']},
    'Q9(c)(vii)': {'lead': ['On average, 18.65 cm3 of the diluted vinegar were required to neutralise 25.0 cm3 of '
                            'this KOH solution. Calculate the concentration of CH3COOH']},

    # ---------------------------------------------------------------- Q10
    # The cathode reaction, printed before (iv), is what (v) and (vi) are worked from.
    'Q10(b)(v)': {'lead': ['The balanced equation for the cathode reaction is: 2H2O (l) + 2e– → H2 (g) + 2OH– (aq)']},
    'Q10(b)(vi)': {'lead': ['The balanced equation for the cathode reaction is: 2H2O (l) + 2e– → H2 (g) + 2OH– (aq)']},
    'Q10(b)(vii)': {'qfigure': {'page': 9, 'rect': (125, 390, 530, 585),
                                'alt': 'Figure 15: a solar panel, its terminals marked – and +, wired to two '
                                       'electrodes standing in a dish of acidified water, X on the left and Y on '
                                       'the right, each under an upturned gas tube; the tube over Y is labelled H2.',
                                'labels': [('X', 'the electrode on the left of the dish', True),
                                           ('Y', 'the electrode on the right of the dish', True)]}},

    # ---------------------------------------------------------------- Q11
    'Q11(a)(i)': {'qfigure': {'page': 10, 'rect': (138, 307, 300, 341),
                              'alt': 'The paper\'s sentence for Q11(a)(i), with the word "hydrocarbon" underlined.'}},
    'Q11(a)(ii)': {'rows': [('crit', 0, 3), ('crit', 1, 3), ('crit', 2, 3), ('crit', 3, 3, {'note': 0})],
                   'solution': {'page': 30, 'rect': (90, 464, 550, 578),
                                'alt': 'The marking scheme\'s apparatus: a clamped, sloping test tube with glass wool '
                                       'soaked in ethanol at its closed end and the catalyst Al2O3 in the middle, '
                                       'heated by a Bunsen burner; a delivery tube from its stopper runs into a '
                                       'trough of water, where ethene collects in an upturned test tube.'}},
    # The drawing is the answer, priced …6; the reprint holds the tariff and (v)'s lead-in.
    'Q11(b)(iv)': {'question': 'Draw a diagram to show all of the atoms and all of the bonds in a molecule of X.',
                   'rows': [('ask', 6, {'note': 'The scheme draws the structure, shown below, and prices it …6.'})],
                   'solution': {'page': 31, 'rect': (180, 284, 420, 425),
                                'alt': 'The marking scheme\'s structure of ethyl ethanoate, every atom and bond shown: '
                                       'a CH3 group bonded to a carbon that carries a double-bonded oxygen and a '
                                       'single-bonded oxygen, which is bonded in turn to a CH2 group and a CH3 '
                                       'group.'}},
    'Q11(b)(v)': {'lead': ['Explain why, in the scheme,']},
    'Q11(b)(vi)': {'lead': ['Explain why, in the scheme,']},

    # ---------------------------------------------------------------- Q12
    'Q12(b)(i)': {'solution': {'page': 33, 'rect': (100, 136, 445, 270),
                               'alt': 'The marking scheme\'s two dot and cross diagrams of H2S, joined by "or": a '
                                      'large circle for sulfur overlapped by two small circles for hydrogen, a dot '
                                      'and cross pair shared with each, and two pairs of dots on sulfur; and the same '
                                      'written with symbols, H, S and H, a dot and cross between S and each H and '
                                      'two lone pairs on S.'}},
    # (iv) and (v) were read as one run because the reprint's "State" sits on a line of its own. "State (v) the
    # shape of, (vi) the bond angle in, a molecule of gaseous XH2.": each part carries XH2's lead-in and "State".
    # ("periodic table" in the lead-in reads as a table: there is no figure.)
    'Q12(b)(iv)': {'rows': [('pt', 0, 3)], 'picture': False},
    'Q12(b)(v)': {'rows': [('pt', 0, 3)], 'picture': False,
                  'lead': ['XH2 is a compound of hydrogen and another element X. Its molecules do not have an overall '
                           'dipole moment. X is in the second period of the periodic table.', 'State']},
    'Q12(b)(vi)': {'picture': False,
                   'lead': ['XH2 is a compound of hydrogen and another element X. Its molecules do not have an overall '
                            'dipole moment. X is in the second period of the periodic table.', 'State']},
    # The rule above the result is its own line.
    'Q12(c)(ii)': {'rows': [('pt', 0, 3), ('pt', 1, 3), ('pt', 2, 3), ('pt', 4, 3)]},
    'Q12(c)(iv)': {'lead': ['Use the heats of reaction given above to calculate']},
}

# Figure 16, the reaction scheme every part of Q11 works from: X is named in (b)(iii) and (b)(iv).
_FIG16 = {'page': 10, 'rect': (180, 88, 500, 290),
          'alt': 'Figure 16: a reaction scheme of five boxes. Arrow 1 runs from C2H5OH (ethanol) up to C2H4 (ethene) '
                 'and arrow 2 back down; arrow 3 runs from ethanol to CH3CHO (ethanal), and arrow 4 from ethanal to '
                 'CH3COOH (ethanoic acid); lines from ethanoic acid and ethanol join into arrow 5, which points to a '
                 'box labelled X.',
          'labels': [('X', 'the box at the end of arrow 5', True)]}
LEDGER['Q11(b)(iii)'] = {'qfigure': _FIG16}
LEDGER['Q11(b)(iv)']['qfigure'] = _FIG16

# Topics the vocabulary files plainly wrong (by the ask's own words).
_TOPICS = {
    'Q1(f)': '2-0',        # quantity of heat
    'Q1(g)': '1-3',        # the equation of state for a gas
    'Q1(h)': '5-1',        # curved mirrors
    'Q1(o)': '6-18',       # the transformer
    'Q1(p)': '6-17',       # transmission at high voltage (the coordinator's 2025 ruling)
    'Q2(a)(i)': '0-2',     # force
    'Q2(a)(ii)': '0-8',    # work
    'Q2(a)(iv)': '0-10',   # power
    'Q3(a)(ii)': '1-3', 'Q3(a)(iii)': '1-3', 'Q3(a)(iv)': '1-3',      # the gas laws
    'Q4(a)(vi)': '5-2',    # refraction
    'Q5(b)(i)': '6-11',    # Ohm's law
    'Q6(c)(i)': '6-0',     # charging an object
    'Q6(c)(ii)': '6-2',    # distribution of charge on a conductor
    'Q6(c)(iii)': '6-5',   # electric field
    'Q6(c)(v)': '6-4', 'Q6(c)(vi)': '6-4',                           # Coulomb's law
    'Q7(b)': '8-0',        # sub-levels
    'Q7(f)': '8-0',        # ionisation energy
    'Q7(k)': '8-3',        # the electrochemical series
    'Q7(o)': '8-4', 'Q7(q)': '8-4',                                  # organic chemistry
    'Q8(b)(iii)': '8-0',   # electron configuration
    'Q8(b)(v)': '8-0',     # flame colour
    'Q8(c)(iv)': '8-1',    # bonding from electronegativity
    'Q12(b)(ii)': '8-1', 'Q12(b)(iii)': '8-1', 'Q12(b)(v)': '8-1', 'Q12(b)(vi)': '8-1',   # shapes of molecules
}
for _k, _v in _TOPICS.items():
    LEDGER.setdefault(_k, {})['topic'] = 'physics-and-chemistry-' + _v

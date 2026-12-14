"""Physics and Chemistry 2021 Higher Level: the units the scheme's cells do not settle on their own.

Read against the scheme (LC023ALP000EV, 36 pages, marking pages 5 to 34) and the paper (12 pages), each region
rendered and looked at on 10 December 2026. Every row is a line, or a piece of a line, the scheme prints; every
mark is the scheme's cell. This is an older ("era A") scheme: the reprint is bold with the ask's tariff at the
right margin, and each answer line is priced at its end ("…3").

Reader pass 3 (10 Dec 2026): the reader now reads the asks the helpers could not settle here. Q6(a) prints its
romans without their numbers in the scheme (read since D3); the letter's own two asks are carded one each (split).
Q6(d) is split by the reader into one card per ask (its six tariffs, the paper's (15) and (18)); each card shows its
reaction as printed (the nuclide notation the text layer cannot hold). Q11(b)(vii), which the scheme numbers "(vi)" a
second time, is read as (vii) (D1). The check now reads every mark the paper prints (Q6(b)'s "(6)"), so no TOTALS.

11 Dec 2026 (one card per ask the scheme prices with its own tariff): Q12(b), Q12(c) and Q12(d) are split, a card per
ask; romans printed inline in one sentence ("Define (i) atomic number, (ii) atomic mass, (iii) relative atomic mass.",
"Predict (i) the shape, (ii) the bond angle, ...") stay one card, their own units' lines read with {'unit': ...}.
Q4(b)(ii) stays one card: "Explain your answer in each case." only explains the asks before it.
"""
_UNDERLINE = 'The paper\'s sentence for {}, with the {} underlined.'

# The two reactions of Q6(d) as the paper prints them (page 6), each crop opened and looked at.
_R1 = {'page': 6, 'rect': (80, 628, 485, 650),
       'alt': 'The paper\'s first reaction: uranium-235, atomic number 92, plus a neutron, mass number 1 and atomic number '
              '0, gives barium-144, atomic number 56, plus krypton-89, atomic number w, plus x neutrons, plus energy.'}
_R2 = {'page': 6, 'rect': (80, 691, 435, 712),
       'alt': 'The paper\'s second reaction: helium-3, atomic number 2, plus helium-3 gives Y, mass number b and atomic '
              'number a, plus two hydrogen-1 nuclei, atomic number 1, plus energy.'}

# Figure 1, the work-time graph Q1(b) is read from (page 2 holds all of Question 1).
_FIG1 = {'page': 2, 'rect': (368, 128, 545, 300),
         'alt': 'Figure 1: a graph of work (J), 0 to 1000, against time (seconds), 0 to 5. Six points, one at each whole '
                'second from 0 to 5, are joined by a curve that starts at the origin and rises ever more steeply, '
                'reaching 1000 J at 5 s.'}

# Figure 18, the reaction scheme every part of Q11(b) works from.
_FIG18 = {'page': 10, 'rect': (366, 502, 560, 697),
          'alt': 'Figure 18: a reaction scheme with ethanol in a box in the middle. An arrow labelled W runs up from '
                 'it to a box marked ethanoic acid; an arrow labelled X runs to a box marked C2H4 + H2O; an arrow '
                 'labelled Y, with the word sodium beside it, runs to a box marked C2H5ONa; and an arrow labelled Z '
                 'runs down to a box marked CH3COOC2H5.'}
_FIG18_LABELS = [('W', 'the arrow from ethanol up to the box marked ethanoic acid'),
                 ('X', 'the arrow from ethanol to the box marked C2H4 + H2O'),
                 ('Y', 'the arrow from ethanol, marked sodium, to the box marked C2H5ONa'),
                 ('Z', 'the arrow from ethanol down to the box marked CH3COOC2H5')]


def _fig18(*asked):
    return dict(_FIG18, labels=[(a, b, a in asked) for a, b in _FIG18_LABELS])


# Q9(b)'s opening, every sentence the paper prints before "How should": the titration, its equation and the pipette.
_Q9B = ['Many fizzy drinks contain citric acid (C6H8O7), a weak tribasic acid, as a flavouring.',
        'To determine the concentration of citric acid in a colourless fizzy drink, that had been allowed to go flat, '
        '25.0 cm3 portions of the drink were titrated with a standard solution of 0.08 M sodium hydroxide in the '
        'presence of phenolphthalein indicator.',
        'Taking R(COOH)3 to represent the tribasic citric acid, the balanced equation for the reaction can be given '
        'as:',
        'R(COOH)3 + 3NaOH → R(COONa)3 + 3H2O',
        'A pipette like that shown in Figure 15 was used to measure a 25.0 cm3 portion of the flat fizzy drink into a '
        'conical flask for each titration.']
# Q9(d) is worked "according to the balanced equation above", printed in (b): the equation leads its stem.
_Q9D = [_Q9B[2], _Q9B[3],
        'On average, 13.3 cm3 of 0.08 M NaOH were required to neutralise 25.0 cm3 of citric acid solution according '
        'to the balanced equation above.',
        'Calculate the concentration of citric acid (C6H8O7) in the fizzy drink']

# Q7(a)'s line on the paper (p7), its ion in nuclide notation.
_Q7A = {'page': 7, 'rect': (80, 133, 435, 157),
        'alt': 'The paper\'s line for Q7(a): How many (i) neutrons, (ii) electrons, does a Ti²⁺ ion, with mass number '
               '48 and atomic number 22, have?'}

LEDGER = {
    # ---------------------------------------------------------------- Q1
    # The power ("3") and whether it is constant ("3"), a card each. The note "[Allow P = W/t for …(3) ...]" is printed
    # under "no" but is about the power's working: its row. Figure 1 is shown alone.
    'Q1(b)': {'split': [{'stem': ['Figure 1 is a work-time graph.'], 'question': 'Find the average power developed over '
                                                                                  'the 5 s.',
                         'rows': [('pt', 0, 3, {'note': 0})], 'qfigure': _FIG1},
                        {'stem': ['Figure 1 is a work-time graph.'], 'question': 'Is power constant in this case?',
                         'rows': [('pt', 1, 3)], 'qfigure': _FIG1}],
              'picture': False},
    # The list is in the ask; "the following" reads as a figure.
    'Q1(a)': {'picture': False},
    # "Sketch the graph": no printed figure is needed.
    'Q1(f)': {'picture': False},
    # The reader's joint card at the letter ("4, 2": "first correct …4, second correct …2"); no figure.
    'Q1(g)': {'picture': False},
    # Figure 2 is drawn beside (h) to (j): the card shows the figure alone.
    'Q1(j)': {'picture': False,
              'qfigure': {'page': 2, 'rect': (351, 364, 552, 433),
                          'alt': 'Figure 2: a prism drawn as a trapezium, wider at its base. A ray of light comes in '
                                 'from the left, meets the prism\'s sloping left face at the point labelled X, '
                                 'travels down through the prism to its base at the point labelled Y, and from Y '
                                 'travels up to the right and out through the right-hand face, arrows marking its '
                                 'direction.',
                          'labels': [('X', 'the point where the ray meets the prism\'s sloping left face', True),
                                     ('Y', 'the point where the ray meets the prism\'s base', True)]}},
    # The scheme's note below the answer, "[4F ….(3)][F ∝ ... ….(3)]", has no cell of its own (the reader read it as
    # an answer line); its formula is a stacked fraction, so the line is shown as printed.
    'Q1(l)': {'rows': [('pt', 0, 6, {'note': 'The scheme allows 3 marks for each of two partial answers, printed in '
                                             'its note shown below.'})],
              'solution': {'page': 6, 'rect': (52, 553, 545, 592),
                           'alt': 'The marking scheme\'s answer for Q1(l), F ÷ 4 or F/4, …6, and its note below it: '
                                  '[4F ….(3)] and [F ∝ q1q2/d² or F = (1/4πε) q1q2/d² ….(3)].'}},
    # The scheme reprints (i) as "the sizes of the output voltage and input voltage compare,".
    'Q1(p)(i)': {'question': 'the sizes of the output and the input voltages compare,'},

    # ---------------------------------------------------------------- Q2
    # A drawing: the scheme's four lines are what it marks on it.
    'Q2(b)(i)': {'rows': [('crit', 0, 3), ('crit', 1, 3), ('crit', 2, 3), ('crit', 3, 3)], 'picture': False},

    # ---------------------------------------------------------------- Q3
    # "first correct…6, second correct …3": the reader's menu; its note is printed between the laws and that line.
    'Q3(a)(i)': {'note': 'The scheme adds "[refraction instead of reflection (–3) but once only]".'},
    'Q3(b)': {'rows': [('crit', 0, 3), ('crit', 1, 3)], 'picture': False},
    # The underline is lost in the text; the paper's sentence is shown with it.
    'Q3(c)(i)': {'qfigure': {'page': 4, 'rect': (80, 134, 485, 164),
                             'alt': _UNDERLINE.format('Q3(c)', 'words "virtual image"')}},

    # ---------------------------------------------------------------- Q4
    # "Explain your answer in each case." (2×3) is printed after (ii) and carded with it; its two lines explain (i)
    # and (ii) in turn, "average kinetic energy:" and "volume:", …3 each.
    'Q4(b)(ii)': {'note': 'The paper asks "Explain your answer in each case." after (ii): the scheme prices one '
                          'explanation for the average kinetic energy, asked in (i), and one for the volume, …3 '
                          'each.'},
    # A drawing: the scheme's three lines are what it marks on it.
    'Q4(c)(ii)': {'rows': [('crit', 0, 3), ('crit', 1, 3), ('crit', 2, 3)]},
    # Line 1, "5 5", is the powers of "10⁵" in line 2's first route, lifted out of it (line 2 reads "1.19 × 10 ×
    # 8.7"): that route is shown as printed and line 2's row is its second route.
    'Q4(d)': {'rows': [('pt', 0, 3), ('pt', 2, 3, {'piece': 2, 'sep': '//', 'note': 0}), ('pt', 3, 3, {'note': 1})],
              'note': 'The scheme also accepts the values substituted into the first formula; its working is shown '
                      'below.',
              'solution': {'page': 13, 'rect': (52, 100, 545, 215),
                           'alt': 'The marking scheme\'s working for Q4(d): p1V1/T1 = p2V2/T2 or pV = nRT, …3; '
                                  '(1.19 × 10⁵ × 8.7)/297 = (1.13 × 10⁵ × 10.2)/T2, or n = pV/RT = (1.19 × 10⁵ × '
                                  '8.7 × 10⁻³)/(8.31 × 297) = 0.419 moles, …3, with its note [Using 24 °C in '
                                  'calculations is not a slip in this step.]; (T2 =) 330 – 331 K or 57 – 58 °C, or '
                                  '(T2 =) pV/nR = (1.13 × 10⁵ × 10.2 × 10⁻³)/(0.419 × 8.31) = 330 – 331 or 57 – 58 '
                                  '°C, …3, and its note on the unit.'}},

    # ---------------------------------------------------------------- Q5
    'Q5(b)(i)': {'rows': [('crit', 0, 3), ('crit', 1, 3), ('crit', 2, 3), ('crit', 3, 3)],
                 'solution': {'page': 14, 'rect': (125, 305, 455, 500),
                              'alt': 'The marking scheme\'s graph of Δθ, 0 to 12, against R, 0 to 8: seven plotted '
                                     'points, the origin among them, on a straight line through the origin.'}},
    # Line 0 is the row of I² values the scheme adds to its reprint of the table; its criterion is line 1, and the
    # table and graph are shown.
    'Q5(c)(i)': {'rows': [('crit', 1, 3), ('crit', 2, 3), ('crit', 3, 3), ('crit', 4, 3)],
                 'solution': {'page': 15, 'rect': (52, 171, 545, 480),
                              'alt': 'The marking scheme\'s row of I² values added to the table, I² (A²): 0, 0.25, '
                                     '1, 1.56, 2.25, 3.06, 4; its four criteria, each …3; and its graph of Δθ, 0 to '
                                     '12, against I², 0 to 4: seven plotted points, the origin among them, on a '
                                     'straight line through the origin.'}},
    'Q5(d)': {'rows': [('crit', 0, 3), ('crit', 1, 3)],
              'solution': {'page': 16, 'rect': (305, 135, 490, 298),
                           'alt': 'The marking scheme\'s Figure 7 completed: the vertical wire, an arrow labelled I '
                                  'pointing up along it, passes through the square of cardboard, on which concentric '
                                  'circles are drawn around the wire, with arrowheads along them showing the '
                                  'field\'s direction.'}},

    # ---------------------------------------------------------------- Q6
    # (a): the letter's own two asks, "2×3" each, under the paper's (12): a card each.
    'Q6(a)': {'split': [{'question': 'Define the S.I. unit of energy, i.e. the joule.',
                         'rows': [('pt', 0, 3), ('pt', 1, 3, {'note': 0})]},
                        {'question': 'Distinguish between potential energy and kinetic energy.',
                         'rows': [('pt', 2, 3), ('pt', 3, 3)]}],
              'topic': 'physics-and-chemistry-0-9'},
    # "above the launch pad" reads as a figure: there is none.
    'Q6(a)(i)': {'picture': False},
    # Line 1, the gravitational force's substitution, is a stacked fraction the text layer garbles after "10−11": the
    # row keeps the part before the fraction, and the working is shown.
    'Q6(a)(ii)': {'rows': [('pt', 0, 3),
                           ('pt', 1, 3, {'piece': 1, 'sep': '(5.10',
                                         'note': 'The scheme\'s substitution of the values into the formula is a '
                                                 'fraction; it is shown below.'}),
                           ('pt', 2, 3, {'note': 0})],
                  'picture': False,
                  'solution': {'page': 17, 'rect': (52, 400, 545, 470),
                               'alt': 'The marking scheme\'s working for the gravitational force: (F =) G M1M2/d², …3; '
                                      '(F =) 6.67 × 10⁻¹¹ × (5.10 × 10⁵)(5.97 × 10²⁴) over (6.78 × 10⁶)², …3; (F =) '
                                      '4.42 × 10⁶ N / 4.42 × 10¹² μN, …3; [no unit or incorrect unit …. (–1)].'}},
    # (c)(iv) and (v) do not need Figure 10.
    'Q6(c)(iv)': {'picture': False,
                  'qfigure': {'page': 6, 'rect': (80, 577, 500, 604),
                              'alt': _UNDERLINE.format('Q6(c)(iv)', 'words "transverse" and "diffraction"')}},
    'Q6(c)(v)': {'picture': False},
    # (d): the reader's split, one card per ask ("3", "2×3", "6" under (15); "3", "3×3", "2×3" under (18)). Each card
    # shows its reaction as the paper prints it: the nuclide notation is lost in the text layer.
    # The text layer garbles the nuclide equations ("²³⁵ + n U ¹ → Ba …"): the stem keeps the paper's words up to
    # the colon and the crop shows each equation as printed.
    'Q6(d)': {'groups': [dict(picture=False, qfigure=_R1, stem=['Consider the nuclear reaction:'])] * 3
                        + [dict(picture=False, qfigure=_R2, stem=['Consider the nuclear reaction:'])] * 3},

    # ---------------------------------------------------------------- Q7
    # The ion is set in nuclide notation the text layer cannot hold (the lift reads "a Ti²⁺ ion"): its line is shown.
    # (i) and (ii), printed inside one sentence and priced "2×3", each answer "…3": a card per roman (ruling of 11 Dec
    # (2)), each with the paper's line (the ion's nuclide notation is lost in the text layer).
    'Q7(a)': {'picture': False, 'split': [
        {'question': 'How many (i) neutrons,', 'rows': [('pt', 0, 3)], 'roman': 'i', 'qfigure': _Q7A},
        {'stem': ['How many'], 'question': 'electrons, does a Ti2+ ion have?', 'rows': [('pt', 1, 3)], 'roman': 'ii',
         'qfigure': _Q7A}]},
    # "periodic table" reads as a table: there is no figure.
    'Q7(c)(ii)': {'picture': False},
    # Line 0 ends on a stray "/".
    'Q7(e)': {'rows': [('pt', 0, 3, {'piece': 1, 'sep': ' /'}), ('pt', 1, 3, {'note': 0})]},
    # Figure 12 is a photograph of a burette stopcock; the calculation does not need it.
    'Q7(n)': {'picture': False},
    'Q7(p)': {'picture': False},
    # "first correct …4, second correct …2": the reader's menu; its note is printed between the formulae and that line.
    'Q7(q)': {'note': 'The scheme adds "[Hs need not be shown explicitly]".'},
    # Figure 13 is drawn under (q) and (r): the card shows the figure alone.
    'Q7(r)': {'picture': False,
              'qfigure': {'page': 7, 'rect': (228, 692, 500, 780),
                          'alt': 'Figure 13: two benzene rings, each drawn as a hexagon with a circle inside; the '
                                 'first has an OH group on one corner and the second a COOH group.'}},

    # ---------------------------------------------------------------- Q8
    # "the following orbitals" and "the equation" read as figures: there are none.
    'Q8(a)(iii)': {'picture': False},
    'Q8(a)(iv)': {'picture': False},
    'Q8(a)(v)': {'picture': False},
    'Q8(b)(ii)': {'picture': False},

    # ---------------------------------------------------------------- Q9
    # The scheme reprints "a acid-base conjugate pair."
    'Q9(a)(ii)': {'question': 'an acid-base conjugate pair.'},
    # Two routes, "or" between them; line 0 ends on a stray "/".
    'Q9(a)(iii)': {'rows': [('pt', 0, 3, {'piece': 1, 'sep': ' /', 'route': 'proton-donor'}),
                            ('pt', 1, 3, {'route': 'proton-donor'}),
                            ('pt', 3, 3, {'route': 'dissociation'}), ('pt', 4, 3, {'route': 'dissociation'})]},
    # "6, 3", closed by "first correct …6, second correct…3": the pipette's two rinses are a menu. The paper's
    # sentence "How should (i) the pipette, (ii) the conical flask, have been prepared for use?" closes after (ii):
    # (i)'s stem ends on its own words and its ask is the closing words, so the card holds (i) only.
    'Q9(b)(i)': {'rows': [('any', [0, 1], 2, [6, 3])],
                 'note': 'The scheme prices the two rinses "first correct …6, second correct…3", and adds "[Rinse with '
                         'water …(–1)] [Rinsing solutions reversed allow …6 max]".',
                 'stem': _Q9B + ['How should', 'the pipette,'],
                 'question': 'have been prepared for use?',
                 'picture': False},
    # Figure 15 is a photograph of a pipette that no part needs.
    'Q9(b)(ii)': {'picture': False},
    'Q9(b)(iii)': {'picture': False},
    'Q9(c)(i)': {'qfigure': {'page': 9, 'rect': (80, 528, 460, 544),
                             'alt': _UNDERLINE.format('Q9(c)', 'words "standard solution"')}},
    'Q9(d)(i)': {'stem': _Q9D, 'picture': False},
    'Q9(d)(ii)': {'stem': _Q9D, 'picture': False},

    # ---------------------------------------------------------------- Q10
    'Q10(a)(i)': {'qfigure': {'page': 10, 'rect': (52, 60, 345, 105),
                              'alt': 'The opening of Question 10 on the paper, with the words "oxidation" and '
                                     '"reduction" underlined.'}},
    # The equation is in the ask; Figure 16 is a photograph of a rusting padlock that no part needs.
    'Q10(a)(ii)': {'picture': False},
    'Q10(b)(i)': {'picture': False},
    'Q10(b)(ii)': {'picture': False},
    'Q10(b)(iii)': {'picture': False},
    # The scheme reprints "Describe two ways, that involve chemical reactions, ...".
    'Q10(b)(iv)': {'question': 'Describe two ways, involving chemical reactions, of preventing corrosion.'},
    'Q10(c)(i)': {'qfigure': {'page': 10, 'rect': (80, 273, 520, 289),
                              'alt': _UNDERLINE.format('Q10(c)', 'words "electrolysis" and "inert electrodes"')}},

    # ---------------------------------------------------------------- Q11
    # Figure 17 is a photograph of a sanitiser that no part needs.
    'Q11(a)(i)': {'picture': False},
    'Q11(a)(ii)': {'picture': False},
    'Q11(a)(iii)': {'picture': False},
    'Q11(b)(i)': {'picture': False, 'qfigure': _fig18('W', 'X', 'Z')},
    'Q11(b)(ii)': {'picture': False, 'qfigure': _fig18('W')},
    'Q11(b)(iii)': {'picture': False, 'qfigure': _fig18('Z')},
    'Q11(b)(iv)': {'picture': False, 'qfigure': _fig18('Y')},
    'Q11(b)(v)': {'picture': False, 'qfigure': _fig18('X')},
    # (vi): the drawing's three criteria, "3×3" (lines 3 and 4 are the labels "LABEL:" and "ethene" of its drawing).
    'Q11(b)(vi)': {'rows': [('crit', 0, 3, {'note': 0}), ('crit', 1, 3), ('crit', 2, 3, {'note': 1})],
                   'picture': False, 'qfigure': _fig18('X'),
                   'solution': {'page': 30, 'rect': (55, 182, 545, 292),
                                'alt': 'The marking scheme\'s apparatus, labelled: a clamped test tube lying almost '
                                       'flat, glass wool soaked in ethanol at its closed end and the catalyst, Al2O3, '
                                       'nearer its mouth, heated from below by a Bunsen burner; a delivery tube from '
                                       'its stopper runs down into a trough of water and up into an upturned test '
                                       'tube, where ethene collects.'}},
    # (vii), printed "(vi)" again in the scheme: any one of the three precautions it lists, "…6".
    'Q11(b)(vii)': {'rows': [('any', [0, 1, 2], 1, [6], {'sep': '/'})], 'picture': False},

    # ---------------------------------------------------------------- Q12
    # Figure 19 is a photograph that no part of (a) needs; the equations are in the stem.
    'Q12(a)(i)': {'picture': False},
    'Q12(a)(ii)': {'picture': False},
    'Q12(a)(iii)': {'picture': False},
    'Q12(a)(iv)': {'picture': False},
    # Four asks, each priced with its own tariff (scheme p33): the definition "2×3", the description "3×3", the dot and
    # cross diagram "3" (the scheme draws it, shown, and prices "3 bond pairs and no lone pairs in valence shell boron
    # …3"), and the shape and angle, "(i) … 2", "(ii) … 2", printed inline in one sentence: their card holds both
    # (the romans' own lines, merged into the letter).
    'Q12(c)': {'split': [
        {'question': 'Define electronegativity.', 'rows': [('pt', 0, 3), ('pt', 1, 3, {'note': 0})]},
        {'question': 'Describe how electronegativity values can be used to predict the type of bond that occurs '
                     'between a pair of atoms.',
         'rows': [('pt', [2, 3], 3), ('pt', [4, 5], 3), ('pt', [6, 7], 3, {'note': 1})]},
        {'question': 'Draw a dot and cross diagram to show the bonding in a molecule of BF3.',
         'rows': [('crit', 8, 3)],
         'solution': {'page': 33, 'rect': (70, 325, 390, 440),
                      'alt': 'The marking scheme\'s two dot and cross diagrams of BF3, joined by "/": three circles '
                             'marked F overlapping a central circle marked B, a dot and a cross in each overlap; and B '
                             'with three F atoms around it, each joined to B by a dot and a cross.'}},
        # (i) and (ii), printed inside one sentence, each "2": a card per roman (ruling of 11 Dec (2)).
        {'question': 'Predict (i) the shape,', 'rows': [('pt', 0, 2, {'unit': 'Q12(c)(i)'})], 'roman': 'i'},
        {'stem': ['Predict'], 'question': 'the bond angle, in a BF3 molecule.',
         'rows': [('pt', 0, 2, {'unit': 'Q12(c)(ii)', 'note': 0})], 'roman': 'ii'}],
               'picture': False},
    # Three asks, each with its own tariff (scheme p34): Hess's law "2×3", the heat of formation "2×3" and the value of
    # x "5×2", whose card has the fuel's sentence as its stem and shows the paper's equations (stacked fractions the
    # text layer garbles). Hess's law is printed in two forms side by side, "//" between them, each line's half "…3":
    # a route each. Line 5, "3x", is the numerator of the fraction in line 10's equation, and line 9 is the rule above
    # the sum.
    'Q12(d)': {'split': [
        {'question': 'State Hess’s law.',
         'rows': [('pt', 0, 3, {'piece': 1, 'route': 'A'}), ('pt', [1, 2], 3, {'piece': 1, 'route': 'A'}),
                  ('pt', 0, 3, {'piece': 2, 'route': 'B'}), ('pt', [1, 2], 3, {'piece': 2, 'route': 'B'})]},
        {'question': 'Define heat of formation.', 'rows': [('pt', 3, 3), ('pt', 4, 3, {'note': 0})]},
        {'stem': ['CxH2x is a gaseous fuel that burns completely in oxygen according to the following balanced '
                  'equation.'],
         'question': 'Use Hess’s law and the following information to deduce the value of x in the formula CxH2x.',
         'rows': [('pt', 6, 2), ('pt', 7, 2), ('pt', 8, 2), ('pt', 10, 2), ('pt', 11, 2, {'note': 1})],
         'qfigure': {'page': 11, 'rect': (100, 641, 565, 748),
                     'alt': 'The paper\'s equations for Q12(d): CxH2x (g) + 3x/2 O2 (g) gives x CO2 (g) + x H2O (l), '
                            'ΔH = –1412 kJ; then, under "Use Hess\'s law and the following information to deduce the '
                            'value of x in the formula CxH2x.": x C (s) + x H2 (g) gives CxH2x (g), ΔH = 52 kJ; H2 (g) + '
                            '½O2 (g) gives H2O (l), ΔH = –286 kJ; C (s) + O2 (g) gives CO2 (g), ΔH = –394 kJ.'}}],
               'picture': False},
    # The three definitions, "(i) … 3", "(ii) … 3", "(iii) … 2×3", printed inline in one sentence, are one card (the
    # romans' own lines, merged into the letter); the calculation after them, "2×3, 4", is its own card, the isotope
    # data its stem (scheme p32).
    # The three definitions, romans printed inside one sentence, each with its own tariff ("3", "3", "2×3"): a card per
    # roman (ruling of 11 Dec (2)); the calculation after them ("2×3, 4") the letter's own card.
    'Q12(b)': {'split': [
        {'question': 'Define (i) atomic number,', 'rows': [('pt', 0, 3, {'unit': 'Q12(b)(i)'})], 'roman': 'i'},
        {'stem': ['Define'], 'question': 'atomic mass,', 'rows': [('pt', [0, 1], 3, {'unit': 'Q12(b)(ii)'})],
         'roman': 'ii'},
        {'stem': ['Define'], 'question': 'relative atomic mass.',
         'rows': [('pt', [0, 1, 2, 3], 3, {'unit': 'Q12(b)(iii)'}), ('pt', 4, 3, {'unit': 'Q12(b)(iii)'})],
         'roman': 'iii'},
        {'stem': ['Silicon has three naturally occurring stable isotopes with mass numbers 28, 29 and 30. Silicon–28 '
                  'occurs with 92.2% abundance, silicon–29 with 4.7 % abundance and silicon–30 with 3.1% abundance. '
                  'Only traces of other radioactive isotopes exist.'],
         'question': 'Use this data to calculate the relative atomic mass of silicon, correct to two decimal places.',
         'rows': [('pt', 5, 3, {'unit': 'Q12(b)(iii)'}), ('pt', 6, 3, {'unit': 'Q12(b)(iii)'}),
                  ('pt', 7, 4, {'unit': 'Q12(b)(iii)', 'note': 0})]}],
               'picture': False},
}

# Figure 3: the charges' field pattern, drawn beside (m) and (n).
_FIG3 = {'page': 2, 'rect': (404, 533, 555, 642),
         'alt': 'Figure 3: the electric field pattern of two charges, Q₁ on the left and Q₂ on the right, drawn as curved '
                'field lines running between them and out from them, with arrowheads pointing away from Q₂ and '
                'towards Q₁.'}
LEDGER['Q1(m)(i)'] = {'picture': False, 'qfigure': dict(_FIG3, labels=[
    ('Q₁', 'the charge on the left of the pattern', True), ('Q₂', 'the charge on the right of the pattern', False)])}
LEDGER['Q1(m)(ii)'] = {'picture': False, 'qfigure': dict(_FIG3, labels=[
    ('Q₁', 'the charge on the left of the pattern', False), ('Q₂', 'the charge on the right of the pattern', True)])}

# Topics the vocabulary files plainly wrong (by the ask's own words).
_TOPICS = {
    'Q1(f)': '1-3',        # volume of a gas against temperature
    'Q1(g)': '1-1',        # thermometric property
    'Q1(l)': '6-4',        # the force between charges
    'Q1(m)(i)': '6-5', 'Q1(m)(ii)': '6-5',                            # electric field pattern
    'Q4(b)(i)': '1-3', 'Q4(b)(ii)': '1-3',                            # the gas laws and kinetic theory
    'Q4(c)(i)': '1-3', 'Q4(c)(ii)': '1-3', 'Q4(c)(iii)': '1-3', 'Q4(c)(iv)': '1-3', 'Q4(d)': '1-3',
    'Q5(b)(i)': '6-12', 'Q5(b)(ii)': '6-12', 'Q5(b)(iii)': '6-12',    # the heating effect of a current
    'Q5(c)(i)': '6-12', 'Q5(c)(ii)': '6-12', 'Q5(c)(iii)': '6-12',
    'Q5(d)': '6-14',       # the magnetic field of a current
    'Q5(e)(i)': '6-15', 'Q5(e)(ii)': '6-15', 'Q5(e)(iii)': '6-15',  # a current in a magnetic field
    'Q6(b)': '6-11', 'Q6(b)(ii)': '6-11', 'Q6(b)(iii)': '6-11', 'Q6(b)(iv)': '6-11',   # Ohm's law, the circuit
    'Q6(c)(i)': '5-9', 'Q6(c)(ii)': '5-9', 'Q6(c)(iii)': '5-9',       # the electromagnetic spectrum
    'Q7(h)': '8-1',        # metallic bonding
    'Q7(k)': '8-0',        # transition elements
    'Q7(n)': '8-5',        # percentage by mass
}
for _k, _v in _TOPICS.items():
    LEDGER.setdefault(_k, {})['topic'] = 'physics-and-chemistry-' + _v

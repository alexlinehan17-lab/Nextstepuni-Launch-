"""Physics and Chemistry 2014 Higher Level: the units the scheme's cells do not settle on their own.

Read against the scheme (32 pages, marking pages 2 to 28 as printed, 4 to 30 in the file) and the paper (12 pages),
each region rendered and looked at on 12 December 2026. Every row is a line, or a piece of a line, the scheme prints;
every mark is the scheme's cell. This is an older ("era A") scheme: the reprint is bold with the ask's tariff at the
right margin, and each answer line is priced at its end ("…3").

One card per ask the scheme prices with its own tariff (rulings of 10 and 11 Dec 2026): letters that print several
asks, each with its own tariff, are split ('split'); romans printed inside one sentence that the census holds whole
and the scheme prices one each are a card per roman ('roman'); an ask that only points back ("Justify your answer.")
stays with the ask it explains. Where the scheme's text layer garbles a stacked fraction, the row is the line's clean
piece and the scheme's line is shown.
"""

P = 'physics-and-chemistry-'
_WHOLE = 'The scheme\'s whole line for these 3 marks is shown below.'

# ---------------------------------------------------------------- paper crops (each opened and looked at)
_FIG1 = {'page': 2, 'rect': (366, 276, 560, 392),
         'alt': 'Figure 1: a concave mirror on the left with its principal axis; along the axis the focus F, then an '
                'upright arrow O standing between F and C, then the centre of curvature C.',
         'labels': [('O', 'the object', True), ('F', 'the focus', True), ('C', 'the centre of curvature', True)]}

# ---------------------------------------------------------------- lead-ins a card needs, lifted from the paper
# (The text layer sets Figure 9's "θ" between "6th bright" and "image": the sentence is lifted in two pieces round it.)
_Q6C = ['Diffraction and interference both occur when a narrow beam of red monochromatic light passes through a pair of '
        'narrow slits whose separation is 0.3 mm. The light then strikes a screen 2.4 m from the slits forming a pattern '
        'of bright and dark images. The distance from the central bright image to the 6th bright',
        'image is 3.12 cm as shown in Figure 9.']
_FRACK = ('Fracking is the process of drilling and injecting fluid at high pressure into the ground to release natural gas '
          'and oil trapped in rock. Radon–222 sometimes occurs in rocks as a result of the radioactive decay of '
          'uranium–238. Radon–222 gas could be released into the environment as a result of fracking.')
_SPHERES = ('Two uniform lead spheres A and B, of different sizes and whose surfaces touch, are shown in Figure 7. The mass '
            'of A is 64 times the mass of B and the density of lead is 1.13 × 104 kg m–3.')
_FIG13 = 'Figure 13 shows parts of the crystal structures of diamond (A) and graphite (B).'
_Q12B = ['Sulfuric acid (H2SO4) is a strong acid that is used in car batteries like that shown in Figure 16. The sulfuric '
         'acid is concentrated when the battery is fully charged. When the battery is ‘flat’ the sulfuric acid in the '
         'battery is very dilute.']
_HESS = ('Use Hess’s law and the heats of reaction above to calculate the heat change for the following reaction. 2CO2 (g) '
         '+ 4H2O (l) → 2CH3OH (l) + 3O2 (g)')
_Q2D = ['The motion of an object of mass 1.5 kg on a smooth horizontal surface is represented by the graph in Figure 3 '
        'and consists of two parts A (first 3 seconds) and B (final 2 seconds), as indicated.',
        'For part B of the motion, what is']

_FIG5 = {'page': 4, 'rect': (370, 335, 545, 517),
         'alt': 'Figure 5: a right hand with the thumb, forefinger and second finger held at right angles, an arrow along '
                'each: A along the thumb, B along the forefinger, C along the second finger.',
         'labels': [('A', 'the arrow along the thumb', True), ('B', 'the arrow along the forefinger', True),
                    ('C', 'the arrow along the second finger', True)]}
_FIG8 = {'page': 5, 'rect': (405, 280, 535, 400),
         'alt': 'Figure 8: a 12 µF and an 8 µF capacitor connected in parallel, and that pair in series with a 4 µF '
                'capacitor.'}
_FIG10 = {'page': 5, 'rect': (363, 625, 575, 790),
          'alt': 'Figure 10: a graph of mass radon-222 (g), 0 to 20, against time (days), 0 to 12: a curve falling '
                 'from 20 at 0 days through marked points at about 10, 5 and 2.5; the paper\'s mark "(15)" for the '
                 'part beside it.'}
_Q6CU = {'page': 5, 'rect': (80, 411, 392, 491),
         'alt': 'The paper\'s paragraph for Q6(c), with the words "Diffraction", "interference" and "monochromatic light" '
                'underlined.'}
_Q9U = {'page': 7, 'rect': (30, 402, 545, 458),
        'alt': 'The paper\'s paragraph for Q9, with the words "primary standard" underlined.'}
_FIG14 = {'page': 7, 'rect': (428, 552, 590, 792),
          'alt': 'Figure 14: a pipette marked 25 cm³ with its graduation mark circled and drawn enlarged beside an eye '
                 'level with it; in the enlarged view the curved surface of the liquid dips down to the mark line.'}
_Q11U = {'page': 8, 'rect': (30, 493, 500, 510),
         'alt': 'The paper\'s sentence for Q11, with the words "hydrocarbon" and "homologous" underlined.'}

LEDGER = {
    # ---------------------------------------------------------------- Q1
    # The list of quantities is in the ask.
    'Q1(a)': {'picture': False},
    # Two asks under one "2×3", each answer …3 (line 2 is the superscripts of the note's units).
    'Q1(b)': {'rows': [('pt', 0, 3), ('pt', 1, 3, {'note': 0})]},
    # Line 1's first working is a stacked fraction the text layer garbles: its last piece is the row, the line shown.
    'Q1(c)': {'rows': [('pt', 1, 3, {'route': 'A', 'piece': 2, 'sep': ' / ', 'note': _WHOLE}),
                       ('pt', 2, 3, {'route': 'A'}),
                       ('pt', 4, 3, {'route': 'B'}), ('pt', 5, 3, {'route': 'B'})],
              'solution': {'page': 4, 'rect': (80, 273.8, 300, 303),
                           'alt': 'The marking scheme\'s first working for Q1(c): E2 over E1 equals half m v2 squared '
                                  'over half m v1 squared, equals v2 squared over v1 squared, equals 1600 over 100 / '
                                  'E2 = 16 × E1.'}},
    # "5, 1": the first ray …5, the second meeting it …1; the scheme draws the diagram.
    'Q1(e)': {'rows': [('crit', 0, 5, {'piece': 1, 'sep': '…'}), ('crit', 1, 1)],
              'picture': False, 'qfigure': _FIG1,
              'solution': {'page': 4, 'rect': (140, 528, 500, 682),
                           'alt': 'The marking scheme\'s ray diagram: a concave mirror on the left, an upright object '
                                  'between the focus and the centre of curvature, two rays from the top of the object '
                                  'reflected by the mirror and crossing beyond the centre of curvature, where a larger '
                                  'inverted image is drawn.'}},
    # E = hf / E = hc/λ: the stacked fraction is garbled, the first piece is the row and the line is shown.
    'Q1(h)': {'rows': [('pt', 1, 3, {'piece': 1, 'sep': ' / ', 'note': _WHOLE}), ('pt', 3, 3)],
              'solution': {'page': 5, 'rect': (80, 197, 300, 224),
                           'alt': 'The marking scheme\'s formula line for Q1(h): E = hf / E = hc over λ.'}},
    # "2×3 or 6": any two of the motion's descriptions …3 each, or the second description …6.
    'Q1(i)': {'rows': [('any', [0], 2, [3, 3], {'sep': '/', 'route': 'A'}),
                       ('pt', [3, 4], 6, {'route': 'B', 'note': 0})],
              'note': 'The scheme adds "[‘particles’ omitted...(–1)]".'},
    # The examples are one list, "any one…3", cut at its commas.
    'Q1(j)': {'rows': [('pt', 0, 3), ('any', [[1, 2, 3]], 1, [3], {'sep': ','})]},
    # Line 0 is the "=" of the stacked law; its first form is the row and the line is shown.
    'Q1(k)': {'rows': [('pt', 1, 3, {'piece': 1, 'sep': ' / ', 'note': _WHOLE}), ('pt', 2, 3, {'note': 0})],
              'solution': {'page': 5, 'rect': (80, 506, 300, 534),
                           'alt': 'The marking scheme\'s first line for Q1(k): V1 over T1 = V2 over T2 / V over T '
                                  'constant / V over T = k.'}},
    # The law in words, …3 and …3; after "or" the scheme prints it as formulas with no mark of their own: shown.
    'Q1(l)': {'rows': [('pt', 0, 3), ('pt', 1, 3, {'note': 0})],
              'note': 'The scheme also prints the law as formulas after "or", shown below, with no marks beside them.',
              'solution': {'page': 5, 'rect': (80, 641, 545, 704),
                           'alt': 'The marking scheme\'s formulas for Coulomb\'s law: or F ∝ Q1Q2 over d squared // F '
                                  '= kQ1Q2 over d squared // F = 1 over 4πε times Q1Q2 over d squared; [omit to explain '
                                  'F, Q1, Q2, d, ε …(–1)].'}},
    # The properties are one list, cut at its commas ("moderately / penetrating" is one property wrapped).
    'Q1(o)': {'rows': [('any', [[0, 1, 2]], 2, [5, 1], {'sep': ','})]},

    # ---------------------------------------------------------------- Q2
    # (i) "2×3" and (ii) "2×3", printed inside one sentence: a card per roman.
    'Q2(a)': {'split': [
        {'question': 'Define (i) work,',
         'rows': [('pt', 0, 3, {'unit': 'Q2(a)(i)'}), ('pt', 1, 3, {'unit': 'Q2(a)(i)', 'note': 0})], 'roman': 'i'},
        {'stem': ['Define'], 'question': 'power.',
         'rows': [('pt', 0, 3, {'unit': 'Q2(a)(ii)'}), ('pt', 1, 3, {'unit': 'Q2(a)(ii)', 'note': 0})],
         'roman': 'ii', 'topic': P + '0-10'}]},
    # The apparatus is drawn, not printed.
    'Q2(c)': {'picture': False},
    'Q2(c)(i)': {'rows': [('any', [[0, 1]], 1, [3], {'sep': '/'})], 'picture': False},
    'Q2(c)(ii)': {'rows': [('any', [0], 1, [3], {'sep': '/'})], 'picture': False,
                  'note': 'The scheme adds "[known masses...(−1)]".'},
    'Q2(c)(iii)': {'picture': False},
    # Two routes, "or" between, each "2×3"; line 4's equations are stacked fractions: its first is the row, shown.
    'Q2(d)(iii)': {'question': 'the work done,',
                   'rows': [('pt', 0, 3, {'route': 'A'}), ('pt', 1, 3, {'route': 'A', 'note': 0}),
                            ('pt', 4, 3, {'route': 'B', 'piece': 1, 'sep': ' / ', 'note': _WHOLE}),
                            ('pt', 6, 3, {'route': 'B', 'note': 0})],
                   'solution': {'page': 8, 'rect': (52, 300, 545, 362),
                                'alt': 'The marking scheme\'s second route for Q2(d)(iii): or s = ut + ½at² / s = (v² − '
                                       'u²) over 2a / s = 27 (m), …3; work = force × displacement / W = Fs / W = 9 × 27 '
                                       '= 243 J, …3.'}},
    # The power's working is stacked fractions: its formula P = F × v is the row, the scheme's line shown.
    'Q2(d)(iv)': {'rows': [('pt', 0, 3, {'piece': 2, 'sep': ' / ', 'note': _WHOLE})],
                  'solution': {'page': 8, 'rect': (52, 400, 545, 445),
                               'alt': 'The marking scheme\'s answer to Q2(d)(iv): power = work over time = energy over '
                                      'time / P = W over t = E over t / P = F × v / P = 243 over 3 = 81 W, …3; [no unit '
                                      'or incorrect unit (−1)] [incorrect calculations or no calculations...(−1)].'}},
    # Part B's asks: the letter's opening and their own lead-in, not part A's.
    'Q2(d)(v)': {'rows': [('pt', 0, 3, {'note': 0})], 'stem': _Q2D},
    'Q2(d)(vi)': {'stem': _Q2D},

    # ---------------------------------------------------------------- Q3
    # "5, 1" and "2×3": a card each. Snell's law: two wordings, "//" between, each half …3; the ratio is a stacked
    # fraction, shown.
    'Q3(a)': {'split': [
        {'question': 'What is refraction of light?', 'rows': [('pt', 0, 5), ('pt', 1, 1)]},
        {'question': 'State Snell’s law of refraction.',
         'rows': [('pt', 2, 3, {'piece': 1, 'sep': '//', 'route': 'A'}),
                  ('pt', 6, 3, {'piece': 1, 'sep': '//', 'route': 'A', 'note': 0}),
                  ('pt', 4, 3, {'piece': 1, 'sep': ' or', 'route': 'B', 'note': _WHOLE}),
                  ('pt', 7, 3, {'route': 'B', 'note': 0})],
         'solution': {'page': 9, 'rect': (70, 120, 545, 190),
                      'alt': 'The marking scheme\'s answer: sine the angle of incidence or sin i // (ratio of) sine of '
                             'angle of incidence to sine of angle of refraction or sin i over sin r, …3; is '
                             'proportional to sine angle of refraction or ∝ sin r // is constant or equal to '
                             'refractive index or n or µ, …3.'}}]},
    'Q3(b)(ii)': {'rows': [('any', [[0, 1]], 1, [3], {'sep': '/'})]},
    # The graph "5×3" and its explanation "3": a card each. The sines the scheme tabulates are shown.
    'Q3(c)': {'split': [
        {'question': 'Using the data above, draw a suitable graph to verify Snell’s law.',
         'rows': [('crit', 0, 3, {'note': 'The scheme\'s table of sines is shown below.'}), ('crit', 3, 3),
                  ('crit', 4, 3), ('crit', 5, 3), ('crit', 6, 3, {'note': 0})],
         'note': 'The scheme adds "[max 9 if i versus r graphed]".',
         'solution': {'page': 9, 'rect': (100, 488, 478, 526),
                      'alt': 'The marking scheme\'s table: sin i 0.09, 0.26, 0.42, 0.57, 0.71, 0.81, 0.89; sin r '
                             '0.05, 0.17, 0.29, 0.39, 0.47, 0.54, 0.59.'}},
        {'stem': ['Using the data above, draw a suitable graph to verify Snell’s law.'],
         'question': 'Explain how the graph verifies Snell’s law.', 'rows': [('pt', 7, 3)]}],
        'picture': True},
    # "3×3": the two differences and the slope. The text layer sets the subscripts out of place ("x −₂ x₁"): the
    # clean pieces are rows, the second line is a row of its own, and the scheme's lines are shown.
    'Q3(d)': {'rows': [('crit', 0, 3, {'piece': 1, 'sep': ' and calculate',
                                       'note': 'The scheme\'s three lines for this part are shown below.'}),
                       ('ask', 3, {'note': 'This row is the scheme\'s second line, shown below, priced …3.'}),
                       ('pt', 2, 3, {'piece': 3, 'sep': ' = ', 'note': 0})],
              'solution': {'page': 9, 'rect': (80, 674.2, 545, 753),
                           'alt': 'The marking scheme\'s answer to Q3(d): choose two points on the graph (x1, y1) and '
                                  '(x2, y2) and calculate y2 − y1, …3; calculate x2 − x1, …3; slope = (y2 − y1) over '
                                  '(x2 − x1) = approx 1.5, …3; [accept values 1.48 – 1.52].'}},
    # "2×3": the first line is a stacked fraction whose digits the text layer reverses ("5.1" for the printed 1.5), and
    # the angle reads "418." for 41.8°: the first is shown as a row of its own, the second's clean piece is the row.
    'Q3(e)': {'rows': [('ask', 3, {'note': 'This row is the scheme\'s first line, shown below, priced …3.'}),
                       ('pt', 1, 3, {'piece': 1, 'sep': ' ⇒', 'note': _WHOLE})],
              'solution': {'page': 10, 'rect': (52, 95, 545, 143),
                           'alt': 'The marking scheme\'s answer to Q3(e): 1 over sin C = 1.5, …3; sin C = 0.6667 ⇒ C = '
                                  '41.8°, …3.'}},

    # ---------------------------------------------------------------- Q4
    # The law "2×3" (two wordings, "or" between), the apparatus "3×3", the measurements "3" and the verification "3":
    # a card each.
    'Q4(a)': {'split': [
        {'question': 'State Boyle’s law.',
         'rows': [('pt', 0, 3, {'route': 'A'}), ('pt', 1, 3, {'route': 'A'}),
                  ('pt', 3, 3, {'route': 'B'}), ('pt', 4, 3, {'route': 'B', 'note': 0})]},
        {'question': 'Draw a labelled diagram of an apparatus used to investigate Boyle’s law.',
         'rows': [('crit', 5, 3), ('crit', 6, 3), ('crit', 7, 3, {'note': 1})]},
        {'question': 'What measurements were taken?', 'rows': [('pt', 8, 3, {'note': 2})], 'topic': P + '1-3'},
        {'stem': ['What measurements were taken?'],
         'question': 'How were these measurements used to verify Boyle’s law?', 'rows': [('pt', 9, 3)]}],
        'picture': False},
    # The definition "2×3", the difference "3" (any one of the scheme's six pairs), the conditions "5, 1" and the
    # property "3": a card each.
    'Q4(b)': {'split': [
        {'question': 'Define the ideal gas.', 'rows': [('pt', 0, 3), ('pt', 1, 3)]},
        {'question': 'State one way that the behaviour of a real gas differs from the behaviour of the ideal gas.',
         'rows': [('any', [[2, 3], [4], [5], [6, 7], [8, 9], [10, 11]], 1, [3])],
         'note': 'The scheme adds "[opposite may be inferred]".'},
        {'question': 'Under what conditions does a real gas behave most like the ideal gas?',
         'rows': [('any', [13, 14], 2, [5, 1])], 'note': 'The scheme adds "[reversed allow 3]".'},
        {'question': 'What property of a gas is related to the average kinetic energy of its molecules?',
         'rows': [('pt', 16, 3, {'note': 2})]}]},
    # (i) "9" and (ii) "2, 1", printed inside one sentence: a card per roman; the value "3", the temperature "2×3" and
    # the advantage "6", printed after (ii) before the paper's (27), a card each at the letter. The temperature's
    # first line is a stacked fraction, and the text layer reverses the digits of its working ("0.9" for 9.0): shown.
    'Q4(c)': {'split': [
        {'question': 'Explain the terms (i) absolute zero of temperature,',
         'rows': [('pt', [0, 1, 2], 9, {'unit': 'Q4(c)(i)', 'note': 0})], 'roman': 'i'},
        {'stem': ['Explain the terms'], 'question': 'triple point of water.',
         'rows': [('pt', 0, 1, {'unit': 'Q4(c)(ii)'}), ('pt', 1, 2, {'unit': 'Q4(c)(ii)'})], 'roman': 'ii'},
        {'question': 'What value is assigned to the triple point of water on the Kelvin temperature scale?',
         'rows': [('pt', 2, 3, {'unit': 'Q4(c)(ii)', 'note': 0})]},
        {'stem': ['The pressure recorded using a constant volume gas thermometer at the triple point of water was 8.25 '
                  'kPa. The pressure recorded at room temperature was 9.00 kPa.'],
         'question': 'What was the temperature in the room?',
         'rows': [('ask', 3, {'note': 'This row is the scheme\'s first line, shown below, priced …3.'}),
                  ('pt', 8, 3, {'unit': 'Q4(c)(ii)', 'piece': 3, 'sep': ' = ',
                                'note': 'The scheme\'s working for these 3 marks is shown below.'})],
         'solution': {'page': 12, 'rect': (52, 323.7, 545, 428),
                      'alt': 'The marking scheme\'s answer: T over T_tp = P_t over P_tp, …3; T over 273.16 = 9.0 × '
                             '10⁻³ over 8.25 × 10⁻³ = 9.0 over 8.25; ⇒ T = 9.0 × 273.16 over 8.25 = 298 K or 25 °C, '
                             '…3.'}},
        {'question': 'Give one advantage of a constant volume gas thermometer compared to other thermometers.',
         'rows': [('any', [{'unit': 'Q4(c)(ii)', 'line': 9}], 1, [6], {'sep': '/'})]}],
        'picture': False},

    # ---------------------------------------------------------------- Q5
    # Ohm's law "2×3" and the a.c./d.c. distinction "2×3": a card each.
    'Q5(a)': {'split': [
        {'question': 'State Ohm’s law.', 'rows': [('pt', 0, 3, {'note': 0}), ('pt', 1, 3, {'note': 1})]},
        {'question': 'Distinguish between alternating current (a.c.) and direct current (d.c.).',
         'rows': [('pt', [2, 3], 3), ('pt', 4, 3, {'note': 2})]}],
        'picture': False},
    # Induction "2×3" and the arrows "3×3": a card each; the arrows' card shows Figure 5.
    'Q5(b)': {'split': [
        {'question': 'What is electromagnetic induction?', 'rows': [('pt', [0, 1], 3), ('pt', 2, 3)]},
        {'stem': ['Fleming’s right hand generator rule is used to determine the direction of the induced current in a '
                  'conductor as shown in Figure 5.'],
         'question': 'Name the quantities represented by the arrows A, B and C.',
         'rows': [('pt', 3, 3), ('pt', 4, 3), ('pt', 5, 3, {'note': 0})], 'qfigure': _FIG5}],
        'picture': False},
    # The operation "any two…2×3" (the turns ratios are stacked fractions: shown) and the energy loss "any one…6": a
    # card each.
    'Q5(c)': {'split': [
        {'stem': ['Figure 6 shows a step-down transformer.'], 'question': 'Explain the operation of a transformer.',
         'rows': [('any', [[0, 1, 2]], 2, [3, 3], {'sep': '/'})],
         'note': 'The scheme also lists the turns ratios shown below among the points it accepts.',
         'solution': {'page': 13, 'rect': (52, 424.6, 545, 460),
                      'alt': 'The marking scheme\'s ratios: Np over Ns = Vp over Vs / Np over Ns = Is over Ip.'}},
        {'question': 'State one cause of energy loss in a transformer.',
         'rows': [('any', [[9, 10]], 1, [6], {'sep': '/'})]}],
        'picture': False},
    # The letter's own ask, before its romans, "2×3": the ratio of turns is a stacked fraction, shown.
    'Q5(d)': {'rows': [('ask', 3, {'note': 'This row is the scheme\'s first line, shown below, priced …3.'}),
                       ('pt', 6, 3, {'piece': 2, 'sep': '⇒', 'note': _WHOLE})],
              'picture': False,
              'solution': {'page': 13, 'rect': (52, 604, 545, 682),
                           'alt': 'The marking scheme\'s answer: ns over np = Vs over Vp, …3; ns over 460 = 5 over 230 '
                                  '⇒ ns = 10, …3.'}},
    'Q5(d)(i)': {'rows': [('pt', 1, 3, {'piece': 1, 'sep': ' / ', 'note': _WHOLE}), ('pt', 4, 3, {'note': 0})],
                 'picture': False,
                 'solution': {'page': 14, 'rect': (52, 100, 545, 172),
                              'alt': 'The marking scheme\'s answer to Q5(d)(i): V = IR / V over I = R / I = V over R, …3; '
                                     'I = 5 over 4.5 = 1.1 A, …3.'}},
    'Q5(d)(ii)': {'rows': [('pt', 0, 3), ('pt', 1, 3, {'note': 0})], 'picture': False},
    'Q5(d)(iii)': {'picture': False},

    # ---------------------------------------------------------------- Q6
    # The law in words, …3 and …3; after "or" the scheme prints it as formulas, "…6": shown.
    'Q6(a)': {'rows': [('pt', 0, 3), ('pt', 1, 3, {'note': 0})], 'picture': False,
              'note': 'The scheme also accepts the law written as formulas after "or", shown below, priced …6, and adds '
                      '"[accept relationship between g and G for…3]".',
              'solution': {'page': 15, 'rect': (52, 153, 545, 215),
                           'alt': 'The marking scheme\'s formulas for the law: or F ∝ m1m2 over d squared / F = Gm1m2 '
                                  'over d squared, …6; [omit to explain F, m1, m2, G, d…(−1)][square omitted '
                                  '…(−3)][sum instead of product…(−3)].'}},
    'Q6(a)(i)': {'rows': [('pt', 0, 3), ('pt', 1, 3, {'note': 0})]},
    # The force "5×3" (its substitution line has its digits reversed in the text layer: shown), then the change and its
    # "Justify your answer." "3" and "3", printed after the paper's (21), a card at the letter.
    'Q6(a)(ii)': {'split': [
        {'stem': [_SPHERES, 'Calculate'],
         'question': 'the gravitational force between the two spheres when they are in contact.',
         'rows': [('pt', 0, 3), ('pt', 1, 3), ('pt', [2, 3], 3),
                  ('ask', 3, {'note': 'This row is the scheme\'s substitution, shown below, priced …3.'}),
                  ('pt', 6, 3, {'note': 0})],
         'solution': {'page': 15, 'rect': (52, 451.5, 545, 498),
                      'alt': 'The marking scheme\'s substitution: F = 6.6742 × 10⁻¹¹ × 47.46 × 0.74 over 0.125², …3; '
                             '= 1.5 × 10⁻⁷ N, …3.'}},
        {'question': 'How would you expect the gravitational force between the two spheres to change as they are moved '
                     'apart? Justify your answer.',
         'rows': [('pt', 7, 3), ('pt', 8, 3)], 'at': 'Q6(a)'}]},
    # Five asks, each with its own tariff ("2×3", "3×3", "2×3", "2×3", "6"): a card each. Line 7 is the label of the
    # scheme's own Figure 8, and line 10 the broken end of a note.
    'Q6(b)': {'split': [
        {'question': 'Define capacitance.', 'rows': [('pt', 0, 3), ('pt', 1, 3, {'note': 0})]},
        {'question': 'Describe an experiment to investigate how the capacitance of a parallel-plate capacitor depends on '
                     'the distance between its plates.',
         'rows': [('pt', 2, 3), ('pt', 3, 3), ('pt', [4, 5, 6], 3)]},
        {'question': 'Calculate the effective capacitance of the combination of capacitors shown in Figure 8.',
         'rows': [('pt', 8, 3), ('pt', 9, 3, {'note': 1})],
         'note': 'The scheme\'s working and its notes are shown below.',
         'qfigure': _FIG8,
         'solution': {'page': 16, 'rect': (52, 246.1, 345, 335),
                      'alt': 'The marking scheme\'s working: 12 + 8 = 20 µF, …3; 1 over C = 1 over 20 + 1 over 4 = 3 '
                             'over 10 ⇒ C = 3.33 µF, …3; [no unit or incorrect unit …(−1)]; [failure to invert 1 over C '
                             '...(−1)][reversal of formulae...(−3)].'}},
        {'stem': ['The charge stored in the capacitor in a defibrillator can be used to shock the heart of a person in '
                  'cardiac arrest back into a normal rhythm.'],
         'question': 'What charge is stored in a 32 μF capacitor in a defibrillator when it is connected to a 500 V '
                     'supply?',
         'rows': [('pt', 11, 3), ('pt', 12, 3, {'note': 3})]},
        {'question': 'Give one other use for a capacitor.', 'rows': [('any', [[13, 14, 15]], 1, [6], {'sep': '/'})]}],
        'picture': False},
    # The terms "5×3", the wavelength "4×3 or 6, 2×3" and Young's conclusion "6": a card each. The underlines are lost
    # in the text: the paragraph is shown. The tan θ line's digits are reversed in the text layer, and the second
    # method after "or" is stacked fractions: both shown.
    'Q6(c)': {'split': [
        {'stem': _Q6C, 'question': 'Explain the underlined terms.',
         'rows': [('pt', 0, 3), ('pt', [1, 2], 3, {'note': 0}), ('pt', 3, 3), ('pt', 4, 3, {'note': 1}),
                  ('pt', 5, 3)],
         'qfigure': _Q6CU},
        {'stem': _Q6C, 'question': 'Calculate the wavelength of the red light used.', 'topic': P + '5-5',
         'rows': [('pt', 6, 3),
                  ('ask', 3, {'note': 'This row is the scheme\'s line for tan θ, shown below, priced …3.'}),
                  ('pt', 9, 3), ('pt', [10, 11], 3)],
         'note': 'The scheme also accepts the second method shown below, after "or", priced …6, …3 and …3.',
         'solution': {'page': 17, 'rect': (52, 271.8, 545, 518),
                      'alt': 'The marking scheme\'s working: nλ = d sin θ, …3; tan θ = 3.12 × 10⁻² over 2.4 = 0.013, …3; '
                             'sin θ ≈ tan θ = 0.013 / tan⁻¹ = 0.7448° ⇒ sin θ = 0.013, …3; 6λ = 0.3 × 10⁻³ × 0.013, λ = '
                             '6.5 × 10⁻⁷ m or 650 nm, …3; [no unit or incorrect unit …(−1)][tan θ = 1.3 …(−1)]; or nλ '
                             '= dx over D, …6; 6λ = 0.3 × 10⁻³ × 3.12 × 10⁻² over 2.4, …3; λ = 6.5 × 10⁻⁷ m or 650 nm, '
                             '…3; [no unit or incorrect unit …(−1)][failure to convert mm to m...(−1)][failure to '
                             'convert cm to m...(−1)].'}},
        {'stem': _Q6C,
         'question': 'What did Thomas Young conclude about the nature of light, when he pioneered this experiment in '
                     '1801?',
         'rows': [('pt', 21, 6)]}],
        'picture': False},
    # The half-life "2×3", its estimate from the graph "6" and the alpha-particle "2×3", the letter's own asks before
    # its romans: a card each; the estimate shows Figure 10.
    'Q6(d)': {'split': [
        {'question': 'Define the half-life of a radioactive isotope.', 'rows': [('pt', 0, 3), ('pt', 1, 3)]},
        {'question': 'Use the graph in Figure 10 to estimate the half-life of radon–222, an alpha-particle emitter.',
         'rows': [('pt', 2, 6, {'note': 0})], 'qfigure': _FIG10},
        {'question': 'What is an alpha-particle?', 'rows': [('pt', 3, 3), ('pt', 4, 3)]}],
        'picture': False},
    # "3×3" over (i) and (ii), printed inside one sentence: (i)'s two lines …3 each, (ii)'s working and answer …3.
    'Q6(d)(i)': {'stem': [_FRACK, 'Starting with one U–238 nucleus, how many'], 'question': 'alpha-particles,',
                 'rows': [('pt', 0, 3), ('pt', 1, 3)], 'picture': False},
    # (ii) carries the damage ask printed after it before the paper's (15): the scheme's "3×3" over (i)-(ii) is read
    # onto (i) and the damage ask's "6" onto (ii), so (ii) cannot be split from it (reader defect, reported).
    'Q6(d)(ii)': {'stem': [_FRACK, 'Starting with one U–238 nucleus, how many'],
                  'question': 'beta-particles, are released in the production of one Rn–222 nucleus by radioactive '
                              'decay? Refer to pages 79 and 82 of the Formulae and Tables booklet. State one way that a '
                              'radioactive gas like radon–222 can damage human tissue.',
                  'rows': [('pt', [0, 1], 3), ('any', [2], 1, [6], {'sep': '/'})], 'picture': False},

    # ---------------------------------------------------------------- Q7
    # "2×3", (i) and (ii) …3 each, printed inside one sentence: a card per roman.
    'Q7(a)': {'split': [
        {'question': 'In a crystal of potassium chloride (KCl), an ionic compound, identify (i) the particles that '
                     'occupy the lattice points,',
         'rows': [('pt', 0, 3)], 'roman': 'i'},
        {'stem': ['In a crystal of potassium chloride (KCl), an ionic compound, identify'],
         'question': 'the forces that bind these particles together.', 'rows': [('pt', 1, 3)], 'roman': 'ii'}]},
    # The equation is in the ask.
    'Q7(b)': {'picture': False},
    # "2×3", (i) and (ii) …3 each, printed inside one sentence: a card per roman.
    'Q7(d)': {'split': [
        {'question': 'Give a reason why the atomic radii of the elements in the periodic table (i) decrease across a '
                     'period,',
         'rows': [('pt', 0, 3, {'unit': 'Q7(d)(i)'})], 'roman': 'i'},
        {'stem': ['Give a reason why the atomic radii of the elements in the periodic table'],
         'question': 'increase down a group.', 'rows': [('pt', [0, 1], 3, {'unit': 'Q7(d)(ii)'})], 'roman': 'ii'}],
        'picture': False},
    'Q7(e)': {'picture': False},
    # Figure 11 is a photograph of fingerprints that the ask does not need.
    'Q7(g)': {'picture': False},
    # "5, 1" over both romans: one card on the closing. The lift drops H3O+'s "+." even from the paper's words given
    # here (reader defect, reported), so the page is shown.
    'Q7(j)': {'question': 'Identify (i) the conjugate acid of NH2 – (ii) the conjugate base of H3O +.',
              'note': 'The scheme adds "[charge incorrect (–1)]".', 'picture': True},
    # Figure 12 (paper p6) is the three structures the ask names by letter.
    'Q7(n)': {'picture': False,
              'qfigure': {'page': 6, 'rect': (384, 646, 564, 756),
                          'alt': 'Figure 12: a box of three structures lettered A, B and C, each a benzene ring drawn '
                                 'as a hexagon with a circle inside. A has CH3 on its top corner, B has OH, C has NO2.',
                          'labels': [('A', 'the left structure: a benzene ring carrying CH3', True),
                                     ('B', 'the middle structure: a benzene ring carrying OH', True),
                                     ('C', 'the right structure: a benzene ring carrying NO2', True)]}},

    # ---------------------------------------------------------------- Q8
    # (i) "6" and (ii) "6", printed inside one sentence, a card per roman (the scheme's (i) is read into the letter's
    # unit); the explanation "3", printed after them, a card at the letter.
    'Q8(a)': {'split': [
        {'question': 'Define (i) mass number,', 'rows': [('pt', 0, 3), ('pt', 1, 3)], 'roman': 'i'},
        {'stem': ['Define'], 'question': 'relative atomic mass.',
         'rows': [('pt', 0, 3, {'unit': 'Q8(a)(ii)'}), ('pt', 1, 3, {'unit': 'Q8(a)(ii)', 'note': 0})],
         'roman': 'ii'},
        {'question': 'Explain why the relative atomic mass of naturally occurring carbon is not a whole number.',
         'rows': [('pt', [2, 3], 3, {'unit': 'Q8(a)(ii)'})]}],
        'picture': False},
    'Q8(b)': {'picture': False},
    # The diagram "6" and the bond angle "2×3": a card each.
    'Q8(c)': {'split': [
        {'question': 'Use dot and cross diagrams to show the bonding in a molecule of methane (CH4).',
         'rows': [('crit', 0, 6)]},
        {'question': 'State and explain the bond angle in a methane molecule.',
         'rows': [('pt', 1, 3), ('pt', [2, 3], 3, {'note': 0})]}],
        'picture': False},
    # Electronegativity "2×3", the bond "3" and the solubility "2×3": a card each.
    'Q8(d)': {'split': [
        {'question': 'Define electronegativity.', 'rows': [('pt', 0, 3), ('pt', 1, 3, {'note': 0})]},
        {'question': 'Identify the type of bond that occurs in a water molecule.', 'rows': [('pt', 2, 3, {'note': 1})]},
        {'question': 'Predict the solubility or otherwise of methane in water, justifying your answer in terms of '
                     'bonding.',
         'rows': [('pt', 3, 3), ('pt', [4, 5], 3, {'note': 2})]}],
        'picture': False},
    # Figure 13 shows the two structures; no ask needs it.
    'Q8(e)': {'picture': False},
    'Q8(e)(i)': {'picture': False},
    # (ii) "6", then the conductor "3" and how it conducts "3", printed after (ii) before the paper's (18): a card each,
    # the conductor's ask in the last one's stem.
    'Q8(e)(ii)': {'split': [
        {'stem': [_FIG13, 'In graphite, what type of bonding force holds'], 'question': 'the layers together?',
         'rows': [('pt', 0, 6)]},
        {'question': 'Which of these two allotropes is a good electrical conductor?', 'rows': [('pt', 1, 3)],
         'at': 'Q8(e)'},
        {'stem': [_FIG13, 'Which of these two allotropes is a good electrical conductor?'],
         'question': 'Explain how electricity is conducted through this allotrope.', 'rows': [('pt', 2, 3)],
         'at': 'Q8(e)'}],
        'picture': False},

    # ---------------------------------------------------------------- Q9
    # The term "2×3" and the standard "3": a card each. The underline is lost in the text: the stem is shown.
    'Q9(a)': {'split': [
        {'question': 'Explain the underlined term.', 'rows': [('pt', 0, 3), ('pt', 1, 3, {'note': 0})],
         'qfigure': _Q9U},
        {'question': 'Name a suitable primary standard used to standardise the hydrochloric acid solution.',
         'rows': [('pt', 2, 3, {'note': 1})]}]},
    # The rinsing "3", the filling "2×3" (Figure 14) and the transfer "5, 1": a card each.
    'Q9(b)': {'split': [
        {'question': 'Having rinsed a 25.0 cm3 pipette with deionised water for use in the titration, why was it then '
                     'rinsed with a little of the solution it was to deliver?',
         'rows': [('pt', 0, 3)]},
        {'stem': ['Figure 14 shows the level of solution in the pipette before it was released into a titration '
                  'flask.'],
         'question': 'Explain whether the pipette had been filled correctly or incorrectly to 25.0 cm3.',
         'rows': [('pt', 1, 3), ('pt', 2, 3, {'note': 0})], 'qfigure': _FIG14},
        {'question': 'Describe the procedure for transferring exactly 25.0 cm3 of solution to a titration flask from '
                     'this pipette, assuming it has been correctly filled.',
         'rows': [('any', [[3], [4, 5]], 2, [5, 1], {'sep': '/'})]}],
        'picture': False},
    # The indicator "3" and its colour change "2×3" (one route per indicator, "//" between): a card each.
    'Q9(d)': {'split': [
        {'stem': ['Barium hydroxide is a strong base.'], 'question': 'Name an indicator suitable for this titration.',
         'rows': [('pt', 0, 3)]},
        {'stem': ['Barium hydroxide is a strong base.', 'Name an indicator suitable for this titration.'],
         'question': 'State the colour change observed at the end point.',
         'rows': [('pt', 1, 3, {'piece': 1, 'route': 'methyl orange'}),
                  ('pt', 2, 3, {'piece': 1, 'route': 'methyl orange'}),
                  ('pt', 1, 3, {'piece': 2, 'route': 'phenolphthalein'}),
                  ('pt', 2, 3, {'piece': 2, 'route': 'phenolphthalein'}),
                  ('pt', 1, 3, {'piece': 3, 'route': 'litmus'}), ('pt', 2, 3, {'piece': 3, 'route': 'litmus'})],
         'note': 'The scheme adds "[allow max 3 if colours are inconsistent with named indicator or reversed]".'}],
        'picture': False},
    # The equation "…6", which the scheme breaks into "products correct …3" and "balanced …3".
    'Q9(e)': {'rows': [('pt', 0, 3, {'note': 'The scheme prices this equation "…6": "products correct …3" and '
                                             '"balanced …3".'}),
                       ('crit', 2, 3, {'note': 0})],
              'picture': False},
    # The formula's first forms are stacked fractions, read with reversed digits: the worded form is the row, all shown.
    'Q9(f)(i)': {'rows': [('pt', 2, 3, {'note': 'The scheme also accepts the formulas shown below.'}), ('pt', 3, 3)],
                 'solution': {'page': 24, 'rect': (52, 132.8, 545, 194),
                              'alt': 'The marking scheme\'s answer to Q9(f)(i): M1V1 over n1 = M2V2 over n2 / 25 × M1 '
                                     'over 1 = 23.08 × 0.18 over 2 / (volume × molarity × proticity)1 = (volume × '
                                     'molarity × proticity)2, …3; (M1) = 0.083 (M), …3.'}},

    # ---------------------------------------------------------------- Q10
    # "2×3", (i) and (ii) …3 each, printed inside one sentence: a card per roman.
    'Q10(a)': {'split': [
        {'question': 'Define (i) oxidation,', 'rows': [('pt', 0, 3)], 'roman': 'i'},
        {'stem': ['Define'], 'question': 'reduction, in terms of electron transfer.', 'rows': [('pt', 1, 3)],
         'roman': 'ii'}]},
    # The lift loses the end of the second equation: the paper's words.
    'Q10(b)': {'question': 'Identify the oxidising agent in each of these reactions given by the following equations. '
                           '2PbS + 3O2 → 2PbO + 2SO2 2PbO + C → 2Pb + CO2',
               'picture': True},
    # The order "2×3" and the metals found free "6": a card each.
    'Q10(c)': {'split': [
        {'question': 'Arrange the following metals in order of decreasing ease of oxidation. gold sodium copper '
                     'aluminium lead',
         'rows': [('pt', 0, 3), ('pt', 1, 3, {'note': 0})]},
        {'stem': ['Arrange the following metals in order of decreasing ease of oxidation. gold sodium copper '
                  'aluminium lead'],
         'question': 'Which of these metals may be found free in nature?', 'rows': [('pt', 2, 6)]}],
        'picture': False},
    # Electrolysis "2×3" and Faraday's law "2×3": a card each.
    'Q10(d)': {'split': [
        {'question': 'What is electrolysis?', 'rows': [('pt', 0, 3), ('pt', 1, 3, {'note': 0})]},
        {'question': 'State Faraday’s first law of electrolysis.', 'rows': [('pt', 2, 3), ('pt', 3, 3, {'note': 1})]}]},
    # Figure 15's electrodes X and Y are needed only to say which is which.
    'Q10(e)(i)': {'picture': False},
    'Q10(e)(ii)': {'picture': False},
    'Q10(e)(iv)': {'picture': False},

    # ---------------------------------------------------------------- Q11
    # The underlines are lost in the text: the sentence is shown.
    'Q11(a)': {'qfigure': _Q11U},
    # The structure "3" (a drawing) and the two alkenes "4×3" (any two of three, each name …3 and its structure …3,
    # drawn): a card each, the scheme's drawings shown.
    'Q11(b)': {'split': [
        {'question': 'Draw the structure of the ethene molecule.',
         'rows': [('ask', 3, {'note': 'The scheme\'s structure is shown below.'})],
         'solution': {'page': 27, 'rect': (330, 205, 410, 268),
                      'alt': 'The marking scheme\'s structure of ethene: two carbon atoms joined by a double bond, '
                             'each carrying two hydrogen atoms.'}},
        {'question': 'Give the names and structural formulae of two members of the alkene family that have four '
                     'carbon atoms.',
         'rows': [('ask', 12, {'note': 'The scheme names three alkenes, shown below, each with its formulae; it gives '
                                       '…3 for each correct name and …3 for its structure, for any two correct names '
                                       'and corresponding structures.'})],
         'solution': {'page': 27, 'rect': (52, 296.6, 545, 563),
                      'alt': 'The marking scheme\'s three alkenes: but-1-ene or 1-butene, …3, CH2=CHCH2CH3 or its '
                             'skeletal formula or its full structural formula, …3; but-2-ene or 2-butene, …3, '
                             'CH3CH=CHCH3 or its skeletal or full structural formula, …3; methyl propene, …3, '
                             'CH3C(CH3)CH2 or its skeletal or full structural formula, …3; [any two correct names and '
                             'corresponding structures].'}}],
        'picture': False},
    # The experiment "4×3" and the test "2×3": a card each.
    'Q11(c)': {'split': [
        {'question': 'Describe, with the aid of a labelled diagram, an experiment to prepare ethene gas.',
         'rows': [('pt', 0, 3), ('pt', 1, 3), ('pt', 2, 3), ('pt', 3, 3, {'note': 0})]},
        {'question': 'How could the gas be tested for unsaturation?',
         'rows': [('pt', 4, 3), ('pt', 5, 3, {'note': 1})]}],
        'picture': False},
    # (iv) "3", then the type of reaction "3", printed after (iv) before the paper's (15): a card each.
    'Q11(d)(iv)': {'split': [
        {'stem': ['Name the reagent required, in each case, to convert ethene to'], 'question': 'ethanol.',
         'rows': [('pt', 0, 3)]},
        {'stem': ['Name the reagent required, in each case, to convert ethene to (i) ethane (ii) chloroethane (iii) '
                  '1,2-dichloroethane (iv) ethanol.'],
         'question': 'What is the common type of reaction that occurs in each of these conversions?',
         'rows': [('pt', 1, 3)], 'at': 'Q11(d)'}]},

    # ---------------------------------------------------------------- Q12
    # The orbital "2×3", its sketch "3" (drawn) and the electrons "3", the letter's own asks before its romans: a card
    # each.
    'Q12(a)': {'split': [
        {'question': 'What is an atomic orbital?', 'rows': [('pt', 0, 3), ('pt', 1, 3, {'note': 0})]},
        {'question': 'Sketch the shape of a p-orbital.',
         'rows': [('ask', 3, {'note': 'The scheme\'s sketch is shown below.'})],
         'solution': {'page': 29, 'rect': (360, 88, 425, 210),
                      'alt': 'The marking scheme\'s sketch of a p-orbital: two lobes meeting at a point, one above the '
                             'other, like a figure of eight.'}},
        {'question': 'What is the maximum number of electrons that can occupy a single p-orbital?',
         'rows': [('pt', 2, 3)]}]},
    # (ii) "3", then what happens "4", printed after it: a card each.
    'Q12(a)(ii)': {'split': [
        {'stem': ['What information about an electron in an atom is given by'],
         'question': 'the fourth quantum number?', 'rows': [('pt', 0, 3)]},
        {'question': 'What happens to an electron in an atom when it gains energy?', 'rows': [('pt', 1, 4)],
         'at': 'Q12(a)'}]},
    # Four asks, "4", "2×3", "2×3", "2×3": a card each. Figure 16 is a photograph of a car battery.
    'Q12(b)': {'split': [
        {'stem': _Q12B, 'question': 'Define an acid according to Brønsted-Lowry theory.', 'rows': [('pt', 0, 4)]},
        {'stem': _Q12B, 'question': 'Distinguish between a concentrated solution and a dilute solution of an acid.',
         'rows': [('pt', [1, 2], 3, {'note': 0}), ('pt', [3, 4], 3, {'note': 1})]},
        {'stem': _Q12B, 'question': 'Distinguish between a strong acid and a weak acid.',
         'rows': [('pt', 5, 3), ('pt', 6, 3, {'note': 2})]},
        {'stem': _Q12B, 'question': 'Calculate the pH of a 0.06 M solution of sulfuric acid.',
         'rows': [('pt', 7, 3), ('pt', 8, 3)]}],
        'picture': False},
    # The letter's own ask, before its romans; the equation and the gas are its stem.
    'Q12(c)': {'question': 'Would you expect nitrogen(I) oxide to be acidic, basic or neutral? Justify your answer.',
               'stem': ['The following balanced equation shows the reaction that occurs when ammonium nitrate (NH4NO3) '
                        'decomposes when heated to form nitrogen(I) oxide (N2O).', 'NH4NO3 → N2O + 2H2O',
                        'Nitrogen(I) oxide gas is frequently used to anaesthetise patients during dental surgery and '
                        'is sometimes known as ‘laughing gas’ because of the behaviour of many patients as they '
                        'recover from its anaesthetic effects.'],
               'picture': True},
    # The definition "3×2" (two lines …3), the heat change "4×3" and the heat of combustion "2×2": a card each. The
    # scheme's working for the heat change is a table the text layer cannot read: its first line is a row, the rest
    # shown.
    'Q12(d)': {'split': [
        {'question': 'Define heat of combustion.', 'rows': [('pt', 0, 3), ('pt', 1, 3, {'note': 0})]},
        {'stem': ['Consider the following three heats of reaction.',
                  '2CO (g) + O2 (g) → 2CO2 (g) ∆H = – 566.0 kJ CO (g) + 2H2 (g) → CH3OH (l) ∆H = – 128.1 kJ 2H2 (g) + '
                  'O2 (g) → 2H2O (l) ∆H = – 571.6 kJ'],
         'question': _HESS,
         'rows': [('pt', 2, 3),
                  ('ask', 9, {'note': 'This row is the rest of the scheme\'s working, shown below: its next three '
                                      'lines, …3 each.'})],
         'picture': True,
         'solution': {'page': 30, 'rect': (52, 614, 545, 674),
                      'alt': 'The marking scheme\'s working: 2CO2 (g) → 2CO (g) + O2 (g), ΔH = 566.0 kJ, …3; 2CO (g) '
                             '+ 4H2 (g) → 2CH3OH (l), ΔH = −256.2 kJ, …3; 4H2O (l) → 4H2 (g) + 2O2 (g), ΔH = 1143.2 '
                             'kJ, …3; 2CO2 (g) + 4H2O (l) → 2CH3OH (l) + 3O2 (g), ΔH = 1453 kJ, …3.'}},
        {'stem': [_HESS], 'question': 'Hence find the heat of combustion of methanol (CH3OH).',
         'rows': [('pt', 6, 2), ('pt', 7, 2, {'note': 1})], 'picture': True}],
        'picture': False},
}

# Topics the automatic filing gets plainly wrong (by the ask's own words).
_TOPICS = {
    'Q1(a)': '0-1',                                     # vector quantities
    'Q1(k)': '1-3',                                     # Charles' law
    'Q1(l)': '6-4',                                     # Coulomb's law
    'Q2(d)(iii)': '0-8', 'Q2(d)(iv)': '0-10',           # work, power
    'Q3(f)': '5-2', 'Q3(g)': '5-2',                     # refraction in the perspex block
    'Q5(d)(i)': '6-11', 'Q5(d)(ii)': '6-12', 'Q5(d)(iii)': '6-12',   # the charger's current, power and energy
    'Q7(f)': '8-1',                                     # a molecule's dipole moment
    'Q7(g)': '8-5',                                     # percentage by mass
}
for _k, _v in _TOPICS.items():
    LEDGER.setdefault(_k, {})['topic'] = P + _v

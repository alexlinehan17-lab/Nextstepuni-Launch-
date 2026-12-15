"""Physics and Chemistry 2012 Higher Level: the units the scheme's cells do not settle on their own.

Read against the scheme (2012-hl.pdf, 32 pages, marking pages 4 to 30 in the file) and the paper (12 pages), each
region rendered and looked at on 12 December 2026. Every row is a line, or a piece of a line, the scheme prints; every
mark is the scheme's cell. This is an older ("era A") scheme: the reprint is bold with the ask's tariff at the right
margin, and each answer line is priced at its end ("…3").

One card per ask the scheme prices with its own tariff (rulings of 10 and 11 Dec 2026): letters that print several
asks, each with its own tariff, are split ('split'); an ask that only points back ("Justify your answers.") stays with
the asks it explains. Romans printed inside one sentence that the census holds whole are a card per roman where each
carries its own tariff ('roman'); where one closing prices them ("first correct …5, second correct …1") they are one
card on the printed total. Questions 2 and 4 print no letters, and each prints its own asks, a first run of romans
inside one sentence among them, before the romans the census counts: those asks are carded at the question ('at').
Question 10(c) prints two runs of romans, each inside one sentence: its asks are carded at the letter.

The scheme letters Question 4 "(a)" and "(b)" (pages 9 and 10); the paper prints no letter there (page 4). LETTERS
drops the scheme's "(b)", so its romans are the paper's Q4(i)-(iii); the scheme's "(a)" asks are carded at Q4.
"""

P = 'physics-and-chemistry-'

# The scheme's "(b)" over Q4's calculation is no letter of the paper's: its romans are the question's own.
LETTERS = {4: {'b': None}}

# ---------------------------------------------------------------- paper crops (each opened and looked at)
_Q1I = {'page': 2, 'rect': (80, 497, 475, 548),
        'holes': [(80, 497, 300, 500)],
        'alt': 'The paper\'s ask for Q1(i): the equation defining temperature θ on the Celsius scale, θ over 100 equals '
               '(Xθ – X0) over (X100 – X0), and the question what Xθ and X100 represent.'}
_FIG5 = {'page': 3, 'rect': (160, 575, 365, 694),
         'alt': 'Figure 5: an object O, a small upright arrow, just outside the focus fA of a small convex lens A; rays '
                'from it pass through A to an inverted image I at the focus fB of a larger convex lens B to the right.'}
_FIG6 = {'page': 4, 'rect': (295, 180, 560, 326),
         'alt': 'Figure 6: volume V (m³) against temperature θ (°C). The volume axis, drawn at 0 °C, has evenly spaced '
                'ticks, the top one marked 0.025 and the lowest 0.005. Lines A and B rise to the right from just left of '
                'that axis, line A crossing it at the lowest tick and line B at the second; line C, dotted and steeper, '
                'rises from the point X °C on the temperature axis.'}
_Q5TABLE = {'page': 4, 'rect': (55, 542, 545, 582),
            'alt': 'The paper\'s table: V/V 1.00, 2.00, 3.00, 4.00, 5.00, 6.00, 7.00, 8.00; I/A 0.08, 0.17, 0.25, 0.33, '
                   '0.42, 0.47, 0.50, 0.51.'}
_Q6BU = {'page': 5, 'rect': (80, 256, 515, 272),
         'alt': 'The paper\'s sentence for Q6(b): Calculate the energy of a photon of monochromatic light of wavelength '
                '589 nm. The words "monochromatic light" are underlined.'}
_FIG12 = {'page': 7, 'rect': (373, 150, 566, 360),
          'alt': 'Figure 12: water molecules, each an O with two H atoms, arranged in a ring of six, with dotted lines '
                 'joining the H of one molecule to the O of the next.'}
_Q9U = {'page': 7, 'rect': (55, 424, 545, 456),
        'alt': 'The paper\'s sentence for Q9: A solution of sodium hydrogencarbonate was titrated with a standard solution '
               'of hydrochloric acid to determine the concentration of the sodium hydrogencarbonate solution. The words '
               '"standard solution" are underlined.'}
_Q10EQ = {'page': 8, 'rect': (160, 164, 400, 184),
          'alt': 'The paper\'s reaction: 2MgO + Si → 2Mg + SiO2.'}
_FIG14 = {'page': 8, 'rect': (75, 452, 580, 566),
          'alt': 'Figure 14: boxes joined by lettered arrows. C2H2 goes by A to C2H4; C2H4 and C2H5OH are joined by B '
                 '(to C2H4) and C (back to C2H5OH); C2H5OH goes by D to X; X goes by E to CH3COOH; CH3COOH goes by F to '
                 'CH3COOC2H5, which C2H5OH also points to; C2H4 goes by G to C2H6; C2H6 goes by H to C2H5Cl.'}
_Q11CU = {'page': 8, 'rect': (80, 621, 515, 650),
          'alt': 'The paper\'s sentence for Q11(c): Ethane, a saturated hydrocarbon, is a good fuel, but most ethane '
                 'produced is converted into ethene, an unsaturated hydrocarbon. The word "hydrocarbon" after '
                 '"saturated" and the words "unsaturated hydrocarbon" are underlined.'}
_FIG15 = {'page': 9, 'rect': (380, 80, 545, 160),
          'alt': 'Figure 15: a figure of eight, two lobes meeting at a point, one lobe shaded.'}
_Q12BEQ = {'page': 9, 'rect': (80, 252, 440, 276),
           'alt': 'The paper\'s reaction: H2SO4 + HCN ⇌ HSO4⁻ + H2CN⁺.'}
_Q12CEQ = {'page': 9, 'rect': (160, 355, 435, 377),
           'alt': 'The paper\'s equation: Al2O3 + 6HCl → 2AlCl3 + 3H2O.'}
_Q12DEQ = {'page': 9, 'rect': (80, 541, 545, 660),
           'alt': 'The paper\'s equation C7H16 (l) → C7H8 (l) + 4H2 (g), and the three heats of reaction: C7H16 (l) + '
                  '11O2 (g) → 7CO2 (g) + 8H2O (l), ΔH = –4854.9 kJ mol⁻¹; C7H8 (l) + 9O2 (g) → 7CO2 (g) + 4H2O (l), ΔH = '
                  '–3949.0 kJ mol⁻¹; H2 (g) + ½O2 (g) → H2O (l), ΔH = –286.0 kJ mol⁻¹.'}
_FIG16 = {'page': 9, 'rect': (370, 660, 475, 748),
          'alt': 'Figure 16: a benzene ring, a hexagon with a circle inside, with CH3 on one corner.'}

# ---------------------------------------------------------------- lead-ins a card needs, lifted from the paper
_CAR = ('The driver of a Formula 1 racing car of laden mass 640 kg was travelling at 75 m s–1 along a straight, '
        'horizontal stretch of a racing circuit, as shown in Figure 4. The driver applied the brakes over the last 25 m '
        'to reduce the speed to 60 m s–1 to negotiate the next bend of the circuit.')
_Q2EXP = ('A student carried out an experiment to show that the acceleration of an object is directly proportional to '
          'the force applied.')
_Q3F = ('A compound microscope consists of two convex lenses A and B of focal lengths fA and fB, respectively. An object '
        'O is placed just outside the focus of the objective lens A and its image I is formed at the focus of the '
        'eyepiece lens B as shown in Figure 5.')
_GAS = 'The gas laws describe the various relationships between the pressure, volume and temperature of a fixed mass of gas.'
_Q4B = ('In Figure 6 the lines A and B show the experimental relationship between the volume V and the temperature θ '
        'on the Celsius scale for the same fixed mass of oxygen gas at two different pressures, P1 = 4.04 × 105 Pa and '
        'P2, respectively. Line C represents the theoretical relationship between volume and temperature of a fixed '
        'mass of an ideal gas.')
_FIG8 = 'Figure 8 shows a moving coil galvanometer.'
_Q6C = ('In Ireland, the mains voltage is supplied at 230 V a.c. and in the United States of America the mains voltage is '
        '110 V a.c. A travel voltage adaptor purchased in Ireland for use in the United States of America, shown in '
        'Figure 9, contains a transformer designed to change a 110 V supply to a 230 V supply.')
_Q7O = ['When an organic compound and phenylhydrazine was heated gently in a test tube as shown in Figure 11, an orange '
        'precipitate appeared.', 'This result confirms the presence of a carbonyl group in the organic compound.']
_Q10C = 'Magnesium metal is extracted from magnesium oxide at high temperatures in this reaction:'
_Q10D = ('Magnesium metal can also be extracted by the electrolysis of molten magnesium chloride using inert electrodes as '
         'shown in Figure 13.')
_Q12C = ['The amphoteric compound aluminium oxide reacts with hydrochloric acid according to the following balanced '
         'equation.', 'When 10.2 g of aluminium oxide reacted with hydrochloric acid, calculate']
_Q12D = ('In the petrochemical industry, heptane C7H16 is converted into the aromatic hydrocarbon C7H8 according to the '
         'following balanced equation.')

LEDGER = {
    # ---------------------------------------------------------------- Q1
    # Three wordings, "//" between them, each in two halves "…3" and "…3": a route each.
    'Q1(b)': {'rows': [('pt', 0, 3, {'piece': 1, 'route': 'A'}), ('pt', 3, 3, {'piece': 1, 'route': 'A'}),
                       ('pt', 1, 3, {'route': 'B'}), ('pt', 3, 3, {'piece': 2, 'route': 'B'}),
                       ('pt', 2, 3, {'piece': 2, 'route': 'C'}), ('pt', 3, 3, {'piece': 3, 'route': 'C', 'note': 0})]},
    # The scheme reprints "Give two properties": the paper's words.
    'Q1(f)': {'question': 'List two properties of ultraviolet radiation.', 'picture': False,
              'rows': [('any', [[0, 1, 2]], 2, [5, 1], {'sep': ','})]},
    # The menu, "first correct…5 second correct…1"; the note under it is the reprint's equation, read as a note.
    'Q1(h)': {'rows': [('any', [[0, 1, 2]], 2, [5, 1], {'sep': ','})]},
    # Lines 0 and 1 are the reprint's equation, printed as fractions: the paper's line is shown.
    'Q1(i)': {'stem': ['The equation used to define temperature θ on the Celsius scale is'],
              'question': 'What do Xθ and X100 represent?',
              'rows': [('pt', 2, 3), ('pt', 3, 3, {'note': 0})], 'picture': False, 'qfigure': _Q1I},
    # "any one…6": the uses, commas between them.
    'Q1(k)': {'rows': [('any', [[0, 1, 2]], 1, [6], {'sep': ','})]},
    # "any two …2×3": three steps, a line each ("//" between the wordings of a step).
    'Q1(l)': {'rows': [('any', [0, 1, 2], 2, [3, 3], {'sep': '`'})]},
    # Two wordings, "//" between them, each in two halves: a route each.
    'Q1(n)': {'rows': [('pt', 0, 3, {'piece': 1, 'route': 'A'}), ('pt', 1, 3, {'piece': 1, 'route': 'A'}),
                       ('pt', 0, 3, {'piece': 2, 'route': 'B'}), ('pt', 1, 3, {'piece': 2, 'route': 'B', 'note': 0})]},

    # ---------------------------------------------------------------- Q2
    # The scheme reads Q2's two runs of romans into one: (i) holds "kinetic energy" "6" and the acceleration "2×3",
    # (ii) "power" "2×3", the question's own asks and the time "2×3". The question's asks are carded at Q2: kinetic
    # energy "6" and power "2×3" (printed inside one sentence, a card each), the law "2×3", the newton "2×3" (two
    # routes, "or" between them), the apparatus "3×3" and the measurements "any three …3×3".
    'Q2(i)': {'split': [
        {'stem': [], 'question': 'Define (i) kinetic energy,', 'rows': [('pt', 0, 6, {'note': 0})], 'at': 'Q2'},
        {'stem': [_CAR, 'Calculate'], 'question': 'the acceleration of the car approaching the bend', 'topic': P + '0-0',
         'rows': [('pt', 1, 3), ('pt', 2, 3, {'note': 'The scheme adds "[allow positive or negative sign or 40.54]" '
                                                     'and "[no unit or incorrect unit (–1)]".'})]}],
        'picture': False},
    # Four wordings of power, "//" between them, each in two halves "…3": a route each, the two in words first (the
    # six-row cap joins the formulas' halves, F × v and W ÷ t or E ÷ t, a row each). The time's working is printed as
    # fractions (lines 20 to 24): shown.
    'Q2(ii)': {'split': [
        {'stem': ['Define'], 'question': 'power.', 'at': 'Q2', 'topic': P + '0-10',
         'rows': [('pt', 0, 3, {'piece': 3, 'route': 'per unit time'}), ('pt', 1, 3, {'piece': 3, 'route': 'per unit time'}),
                  ('pt', 0, 3, {'piece': 1, 'route': 'rate'}), ('pt', 1, 3, {'piece': 1, 'route': 'rate'}),
                  ('pt', 0, 3, {'piece': 4, 'route': 'F × v'}), ('pt', 1, 3, {'piece': 4, 'route': 'F × v', 'note': 0}),
                  ('pt', 0, 3, {'piece': 2, 'route': 'W ÷ t'}), ('pt', 1, 3, {'piece': 2, 'route': 'W ÷ t'})]},
        {'question': 'State Newton’s second law of motion.', 'at': 'Q2',
         'rows': [('pt', 2, 3), ('pt', 3, 3, {'note': 1})]},
        {'question': 'How is the unit of force, the newton, derived from Newton’s second law of motion?', 'at': 'Q2',
         'rows': [('pt', [4, 5], 3, {'route': 'A'}), ('pt', [6, 7], 3, {'route': 'A'}),
                  ('pt', 8, 3, {'route': 'B'}), ('pt', 9, 3, {'route': 'B', 'note': 2})]},
        {'stem': [_Q2EXP], 'question': 'Draw a labelled diagram of a suitable apparatus.', 'at': 'Q2',
         'rows': [('pt', 10, 3), ('pt', 11, 3),
                  ('pt', 12, 3, {'note': 'The scheme adds "[no labels (–3)]" and "[ticker tape instead of ticker (tape) '
                                         'timer (–1)]".'})]},
        {'stem': [_Q2EXP], 'at': 'Q2',
         'question': 'State what measurements were made and how the relationship between acceleration and the applied '
                     'force was established.',
         'rows': [('any', [[13, 14], 15, [16, 17], 18], 3, [3, 3, 3], {'sep': '`', 'note': 5})]},
        {'stem': [_CAR, 'Calculate'], 'question': 'the time spent braking', 'topic': P + '0-0',
         'rows': [('ask', 3, {'note': 'The scheme\'s formula, shown below, is priced …3.'}),
                  ('ask', 3, {'note': 'The scheme\'s substitution and answer, shown below, are priced …3. It adds "[no '
                                      'unit or incorrect unit (–1)]".'})],
         'solution': {'page': 7, 'rect': (80, 212, 545, 312),
                      'alt': 'The marking scheme\'s working: v = u + at / t = (v – u) over a, …3; (t =) (60 – 75) over '
                             '(–40.5) = 0.37 s, …3; [no unit or incorrect unit (–1)]; [accept s = ½(v + u)t followed by '
                             'v = u + at to give answers to (i) and (ii) in reverse order].'}}],
        'picture': False},
    'Q2(iii)': {'stem': [_CAR, 'Calculate'], 'picture': False,
                'rows': [('pt', 0, 3, {'note': 'The scheme adds "[no unit or incorrect unit (–1)]" and "[allow positive '
                                               'or negative sign]".'})]},
    # The power's working is printed as fractions (lines 0 to 7): shown. The energy conversion "3", printed after the
    # paper's (21), is the question's.
    'Q2(iv)': {'split': [
        {'stem': [_CAR, 'Calculate'], 'question': 'the power generated during braking.',
         'rows': [('ask', 3, {'note': 'The scheme\'s formula, shown below, is priced …3.'}),
                  ('ask', 3, {'note': 'The scheme\'s substitution and answer, shown below, are priced …3. It adds "[no '
                                      'unit or incorrect unit (–1)]" and "[negative sign (–1)]".'})],
         'solution': {'page': 7, 'rect': (80, 404.5, 545, 510),
                      'alt': 'The marking scheme\'s working: P = W over t = (F × s) over t / P = W over t = ½m(v² – u²) '
                             'over t, …3; (P =) 25920 × 25 over 0.37 / P = ½ × 640(75² – 60²) over 0.37 = 1 751 351.35 '
                             'W, …3; [no unit or incorrect unit (–1)]; [negative sign (–1)].'}},
        {'stem': [_CAR], 'question': 'What energy conversion takes placed during braking?', 'rows': [('pt', 8, 3)],
         'at': 'Q2'}],
        'picture': False},

    # ---------------------------------------------------------------- Q3
    # The plane "2×3"; Snell's law "2×3", two lines each priced "…3", their wordings "//" between them (lines 2 and 4
    # are the fraction sin i over sin r, shown). Line 5 ends on its cell "3", printed without dots: cut off.
    'Q3(a)': {'rows': [('pt', 0, 3), ('pt', 1, 3, {'note': 0}), ('pt', 3, 3),
                       ('pt', 5, 3, {'piece': 1, 'sep': ' 3', 'note': 1})],
              'solution': {'page': 8, 'rect': (80, 133, 545, 196),
                           'alt': 'The marking scheme\'s second law: sine angle of incidence / sin i // (ratio of) sine '
                                  'angle of incidence to sine angle of refraction / sin i over sin r, …3; is '
                                  'proportional to sine angle of refraction / ∝ sin r // is constant or equal to '
                                  'refractive index or n or μ, 3.'}},
    # The last line's formula and graph are printed as fractions (lines 5 to 8): shown.
    'Q3(c)': {'rows': [('pt', [0, 1], 3), ('pt', 2, 3), ('pt', 3, 3), ('pt', 4, 3),
                       ('ask', 3, {'note': 'The scheme\'s last line, shown below, is priced …3. It adds "[approximate '
                                           'method …6 max]".'})],
              'solution': {'page': 8, 'rect': (80, 370, 545, 431),
                           'alt': 'The marking scheme\'s last line: use formula 1/f = 1/u + 1/v / use intercepts of '
                                  'graph of 1/u versus 1/v / where object and image reflected by plane mirror are '
                                  'equidistant from lens, this distance is focal length, …3; [approximate method …6 '
                                  'max].'}},
    # The magnification is printed as fractions: the working is shown.
    'Q3(d)(ii)': {'rows': [('pt', 0, 3), ('pt', 2, 3, {'note': 0})],
                  'solution': {'page': 8, 'rect': (80, 596, 545, 682),
                               'alt': 'The marking scheme\'s working: m = v over u, …3; m = 20 over 30 = 2 over 3 or '
                                      '0.67, …3; [inverted m = 1.5 …3].'}},
    'Q3(e)': {'solution': {'page': 9, 'rect': (170, 165, 440, 331),
                           'alt': 'The marking scheme\'s diagram: an object, an upright arrow, inside the focus f of a '
                                  'convex lens; rays from its tip pass through the lens and their dotted lines traced '
                                  'back meet at a larger upright image on the same side as the object.'}},
    # The drawing "2×3" and the description "6 or 2×3" (two routes, "or" between them): a card each.
    'Q3(f)': {'split': [
        {'stem': [_Q3F],
         'question': 'Copy the diagram into your answerbook and show the formation of the final image by the eyepiece '
                     'lens B.',
         'rows': [('pt', 0, 3), ('pt', 1, 3, {'note': 0})], 'qfigure': _FIG5,
         'solution': {'page': 9, 'rect': (100, 482, 520, 690),
                      'alt': 'The marking scheme\'s drawing: the object and the objective lens A on the left, the image '
                             'I at the focus of the eyepiece lens B, and two parallel rays leaving B to the upper '
                             'right, their dotted lines traced back to the lower left.'}},
        {'stem': [_Q3F], 'question': 'Describe the final image.',
         'rows': [('pt', 2, 6, {'route': 'A'}), ('pt', 3, 3, {'route': 'B'}), ('pt', 4, 3, {'route': 'B'})],
         'qfigure': _FIG5}],
        'picture': False},

    # ---------------------------------------------------------------- Q4
    # The scheme's "(a)": Boyle's law "2×3" (words, or one of three formulas: "//" between them, each in two halves),
    # the experiment "6×3", and real and ideal gases "2×3" (two wordings, or "any two" of the differences). Its
    # tariffs do not read in order (the law's is not in the run): each card is checked on the paper's mark after it.
    'Q4(a)': {'split': [
        {'stem': [_GAS], 'question': 'State Boyle’s law.', 'by_mark': True, 'at': 'Q4',
         'rows': [('pt', 0, 3, {'route': 'words'}), ('pt', 1, 3, {'route': 'words', 'note': 0}),
                  ('pt', 2, 3, {'route': 'formula'}), ('pt', 3, 3, {'route': 'formula', 'note': 1})]},
        {'stem': [], 'question': 'Describe, with the aid of a labelled diagram, an experiment to verify Boyle’s law.',
         'by_mark': True, 'at': 'Q4',
         'rows': [('pt', 4, 3), ('pt', 5, 3), ('pt', 6, 3), ('pt', 7, 3), ('pt', 8, 3), ('pt', [9, 10], 3, {'note': 2})]},
        {'stem': [], 'question': 'Distinguish between a real gas and an ideal gas.', 'by_mark': True, 'at': 'Q4',
         'rows': [('pt', 11, 3, {'route': 'ideal'}), ('pt', 12, 3, {'route': 'ideal', 'note': 3}),
                  ('pt', 13, 3, {'route': 'real'}), ('pt', 14, 3, {'route': 'real', 'note': 4}),
                  ('any', [[15, 16, 17, 18]], 2, [3, 3], {'sep': ' / ', 'route': 'differences'})]}],
        'picture': False},
    'Q4(a)(i)': {'skip': 'answered on the Q4 card for "Under what conditions of (i) temperature, (ii) pressure": its '
                         'justification "6" explains both romans'},
    # (i) "3" and (ii) "3" printed inside one sentence, and "Justify your answers." "6" explaining both: one card on
    # the paper's (12), the two conditions a menu of both at 3 each.
    'Q4(a)(ii)': {'split': [
        {'stem': [], 'question': 'Under what conditions of (i) temperature, (ii) pressure, does a real gas behave like '
                                'an ideal gas? Justify your answers.', 'by_mark': True, 'at': 'Q4',
         'rows': [('any', [{'unit': 'Q4(a)(i)', 'line': 0}, 0], 2, [3, 3],
                   {'note': 'The scheme gives (i) "high temperatures …3" and (ii) "low pressures …3".'}),
                  ('pt', [1, 2, 3], 6)]}],
        'picture': False},
    'Q4(i)': {'qfigure': _FIG6, 'picture': False,
              'rows': [('pt', 0, 3), ('pt', 1, 3),
                       ('pt', 2, 3, {'note': 'The scheme adds "[any incorrect multiple of 0.89 (–3)]" and "[no '
                                             'substitution for R (–3)]".'})]},
    'Q4(ii)': {'qfigure': _FIG6, 'picture': False},
    # X "3", and the significance "2×3", printed after the paper's (18), the question's.
    'Q4(iii)': {'split': [
        {'stem': [_Q4B, 'Using the value of P1 and the data provided in Figure 6,'], 'question': 'state the value of X.',
         'rows': [('pt', 0, 3, {'note': 0})], 'qfigure': _FIG6},
        {'question': 'Describe the significance of the point (X, 0) on the graph.', 'at': 'Q4',
         'rows': [('pt', 1, 3), ('pt', [2, 3], 3, {'note': 1})], 'qfigure': _FIG6}],
        'picture': False},

    # ---------------------------------------------------------------- Q5
    # Ohm's law "2×3" (three wordings, "//" between them, each in two halves: a route each) and the ampere "any three
    # …3×3" (line 4 is the "–1" raised over line 5's "N m"): a card each.
    'Q5': {'split': [
        {'question': 'State Ohm’s law.',
         'rows': [('pt', [0, 1], 3, {'piece': 1, 'route': 'I'}), ('pt', 2, 3, {'piece': 1, 'route': 'I'}),
                  ('pt', [0, 1], 3, {'piece': 2, 'route': 'V'}), ('pt', 2, 3, {'piece': 2, 'route': 'V'}),
                  ('pt', [0, 1], 3, {'piece': 3, 'route': 'IR'}), ('pt', 2, 3, {'piece': 3, 'route': 'IR', 'note': 0})]},
        {'question': 'Define the ampere, the SI unit of current.',
         'rows': [('any', [[3, 5, 4]], 3, [3, 3, 3], {'sep': ' / '})]}],
        'picture': False},
    'Q5(i)': {'qfigure': _Q5TABLE, 'picture': False,
              'rows': [('crit', 0, 3), ('crit', 1, 3), ('crit', 2, 3), ('crit', 3, 3), ('crit', 4, 3)]},
    'Q5(ii)': {'qfigure': _Q5TABLE, 'picture': False, 'rows': [('pt', 0, 3), ('pt', [1, 2], 3)]},
    'Q5(iii)': {'picture': False, 'rows': [('pt', 0, 3)]},
    'Q5(iv)': {'qfigure': _Q5TABLE, 'picture': False},
    'Q5(v)': {'stem': [_FIG8], 'picture': False},
    'Q5(vi)': {'stem': [_FIG8]},
    'Q5(vii)': {'stem': [_FIG8], 'picture': False},

    # ---------------------------------------------------------------- Q6
    # The law "2×3" (after "or" the scheme prints it as formulas, "…6", which the text layer breaks into lines 2 to 4:
    # shown), the experiment "6×3" (its last line's formula loses its root sign in the text layer: shown), the force
    # "2×3" (its working printed as fractions: shown) and the reason "3": a card each.
    'Q6(a)': {'split': [
        {'question': 'State Newton’s law of gravitation.',
         'rows': [('pt', 0, 3), ('pt', 1, 3, {'note': 0})],
         'note': 'The scheme also accepts the law written as formulas after "or", shown below, priced …6.',
         'solution': {'page': 14, 'rect': (52, 205, 545, 296),
                      'alt': 'The marking scheme\'s formulas for the law: or F ∝ Gm1m2 over d² / F = Gm1m2 over d², '
                             '…6; [square omitted (–3)][sum instead of product of masses (–3)][omit to explain F, G, m, '
                             'd (–1)]; [relationship between g and G …3].'}},
        {'question': 'Describe an experiment to measure to acceleration due to gravity, g.',
         'rows': [('pt', 5, 3), ('pt', 6, 3), ('pt', 7, 3), ('pt', [8, 9], 3), ('pt', 10, 3),
                  ('ask', 3, {'note': 'The scheme\'s last line, shown below, is priced …3.'})],
         'solution': {'page': 14, 'rect': (52, 413, 545, 458),
                      'alt': 'The marking scheme\'s last line: use formula T = 2π√(l/g) / find slope from graph of l '
                             'versus T² // use formula s = ½gt² / find slope from graph of s versus t² // v² = u² + 2gs, '
                             '…3.'}},
        {'question': 'Calculate the gravitational force between two objects, each of mass 5.0 kg, when the distance '
                     'between them is 0.25 m on a horizontal table.',
         'rows': [('ask', 3, {'note': 'The scheme\'s formula or substitution, shown below, is priced …3.'}),
                  ('pt', 18, 3, {'note': 3})],
         'solution': {'page': 14, 'rect': (52, 506, 545, 634),
                      'alt': 'The marking scheme\'s working: (F =) Gm1m2 over d², or 6.67 × 10⁻¹¹ × 5 × 5 over (0.25)², '
                             '…3; (F =) 2.7 × 10⁻⁸ N [2.668 × 10⁻⁸ – 2.7 × 10⁻⁸], …3; [no unit or incorrect unit (–1)].'}},
        {'stem': ['Calculate the gravitational force between two objects, each of mass 5.0 kg, when the distance '
                  'between them is 0.25 m on a horizontal table.'],
         'question': 'Explain why this gravitational force does not cause the two spheres to move towards each other.',
         'rows': [('pt', 19, 3)]}],
        'picture': False},
    # Interference "3", the two kinds "6", the demonstration "3×3", the photon "4×3 or 2×6" (two routes, "or" between
    # them; the frequency's working is printed as fractions: its answer is the row, the line shown) and the
    # underlined term "3": a card each.
    'Q6(b)': {'split': [
        {'question': 'What is meant by interference of waves?', 'rows': [('pt', 0, 3)]},
        {'question': 'Distinguish between constructive interference and destructive interference.',
         'rows': [('pt', [1, 2, 3], 6, {'note': 0})]},
        {'question': 'Describe, with the aid of a labelled diagram, how you would demonstrate an interference pattern, '
                     'using a monochromatic light source.', 'rows': [('pt', 4, 3), ('pt', 5, 3), ('pt', 6, 3)]},
        {'question': 'Calculate the energy of a photon of monochromatic light of wavelength 589 nm.',
         'rows': [('pt', 7, 3, {'route': 'f'}),
                  ('pt', 9, 3, {'piece': 3, 'sep': ' = ', 'route': 'f',
                                'note': 'The scheme\'s whole line, with its working, is shown below. It adds '
                                        '"[incorrect multiple (–1)]".'}),
                  ('pt', 10, 3, {'route': 'f'}), ('pt', 11, 3, {'route': 'f', 'note': 2}),
                  ('pt', 12, 6, {'route': 'hc'}), ('pt', 13, 6, {'route': 'hc'})], 'topic': P + '7-2',
         'solution': {'page': 15, 'rect': (52, 332.5, 545, 410),
                      'alt': 'The marking scheme\'s working: c = fλ or f = c over λ, …3; f = 3 × 10⁸ over 589 × 10⁻⁹ = '
                             '5.09 × 10¹⁴ (Hz), …3; [incorrect multiple (–1)].'}},
        {'stem': ['Calculate the energy of a photon of monochromatic light of wavelength 589 nm.'],
         'question': 'Explain the underlined term.', 'rows': [('pt', 14, 3)], 'qfigure': _Q6BU}],
        'picture': False},
    # Faraday's law "2×3": in words, or "or" as a formula, each in two halves: a route each.
    'Q6(c)': {'rows': [('pt', 0, 3, {'route': 'words'}), ('pt', 1, 3, {'route': 'words'}),
                       ('pt', 2, 3, {'route': 'formula'}), ('pt', 3, 3, {'route': 'formula', 'note': 0})],
              'picture': False, 'topic': P + '6-16'},
    'Q6(c)(i)': {'picture': False, 'topic': P + '6-17'},
    # (ii) "3", then the letter's own asks printed after it: the transformer "4×3", the losses "any one… 3" and the
    # turns "2×3" (the ratio printed as fractions: shown).
    'Q6(c)(ii)': {'split': [
        {'stem': ['Describe the behaviour of the electrons in a conductor carrying'],
         'question': 'an alternating current (a.c.).', 'topic': P + '6-17',
         'rows': [('pt', 0, 3, {'note': 'The scheme adds "[flow in two directions not acceptable]" and "[two correct '
                                        'sketches of current versus time for (i) and (ii) …3 but voltage versus time not '
                                        'acceptable]".'})]},
        {'question': 'Describe, with the aid of a labelled diagram, how a transformer works.', 'at': 'Q6(c)',
         'rows': [('pt', 1, 3), ('pt', 2, 3), ('pt', 3, 3), ('pt', [4, 5], 3, {'note': 2})]},
        {'question': 'Give one way of reducing energy losses in a transformer.', 'at': 'Q6(c)',
         'rows': [('any', [[6, 7, 8]], 1, [3], {'sep': ','})]},
        {'stem': [_Q6C], 'question': 'If the primary coil of the transformer has 46 turns, how many turns in the '
                                     'secondary coil?', 'at': 'Q6(c)',
         'rows': [('ask', 3, {'note': 'The scheme\'s ratio, shown below, is priced …3.'}), ('pt', 16, 3, {'piece': 2, 'sep': '⇒', 'note': 3})],
         'solution': {'page': 16, 'rect': (52, 669.5, 545, 752),
                      'alt': 'The marking scheme\'s working: Vp over Vs = Np over Ns, …3; 110 over 230 = 46 over Ns ⇒ Ns '
                             '= 96, …3; [inverted, 22 turns ….3].'}}],
        'picture': False},
    'Q6(d)(ii)': {'rows': [('any', [[0, 1, 2, 3]], 2, [5, 1], {'sep': ','})]},
    # The nuclides' raised and lowered numbers: the scheme's equation is shown.
    'Q6(d)(vi)': {'rows': [('pt', 1, 3), ('pt', 2, 3),
                           ('pt', 3, 3, {'note': 'The scheme also accepts the beta particle\'s symbol, shown below.'})],
                  'solution': {'page': 17, 'rect': (80, 552, 545, 650),
                               'alt': 'The marking scheme\'s equation: iodine-131 (atomic number 53) → xenon-131 (54) + '
                                      'an electron (mass number 0, charge –1); iodine-131 (53), …3; xenon-131 (54), …3; + '
                                      'the electron as a product, …3; [accept the beta particle, 0 over –1 β].'}},

    # ---------------------------------------------------------------- Q7
    # (i) and (ii), printed inside one sentence, "2×3": a card per roman.
    'Q7(a)': {'split': [
        {'question': 'How many (i) neutrons,', 'rows': [('pt', 0, 3, {'unit': 'Q7(a)(i)', 'piece': 2, 'sep': ')'})],
         'roman': 'i'},
        {'stem': ['How many'], 'question': 'electrons, are there in the 9 4 Be2+ ion?', 'topic': P + '8-0',
         'rows': [('pt', 0, 3, {'unit': 'Q7(a)(ii)', 'piece': 2, 'sep': ')', 'note': 0})], 'roman': 'ii'}]},
    # The equation (line 0) is priced "NaOH product …3", "H₂ product …3".
    'Q7(i)': {'rows': [('pt', 0, 3, {'note': 'The scheme gives these marks for "NaOH product".'}), ('crit', 2, 3)]},
    # (i) and (ii), printed inside one sentence, priced by one closing "first correct…5 second correct…1": one card.
    'Q7(j)': {'split': [
        {'question': 'Give a major use for (i) sulfur dioxide, (ii) hydrogen peroxide.',
         'rows': [('any', [{'unit': 'Q7(j)(i)', 'line': 0}, {'unit': 'Q7(j)(ii)', 'line': 0}], 2, [5, 1],
                   {'note': 'The scheme adds "[acid rain for SO₂ …3]".'})]}]},
    'Q7(j)(i)': {'skip': 'an option of Q7(j)\'s card: one closing prices (i) and (ii)'},
    'Q7(j)(ii)': {'skip': 'an option of Q7(j)\'s card: one closing prices (i) and (ii)'},
    # The structure "6" is drawn (lines 0 to 2 are its atoms): shown.
    'Q7(m)': {'question': 'Draw the structure of an isomer of 2-methylpropane.',
              'rows': [('ask', 6, {'note': 'The scheme draws the structure, shown below, and prices it …6. It adds '
                                           '"[hydrogen atoms need not be explicitly shown but carbon atoms must]" and '
                                           '"[2-methylpropane …3]".'})],
              'solution': {'page': 19, 'rect': (80, 168, 330, 222),
                           'alt': 'The marking scheme\'s drawing: a straight chain of four carbon atoms, each with a '
                                  'hydrogen atom above and below it, a hydrogen atom on the left end and a bond drawn '
                                  'from the right end.'}},
    # The equation (line 0) is priced "either product correct …5", "second product and balanced …1".
    'Q7(n)': {'question': 'A mixture of one mole of methane and one mole of chlorine is exposed to sunlight. Write the '
                          'equation for this reaction.',
              'rows': [('pt', 0, 5, {'note': 'The scheme gives these marks for "either product correct".'}),
                       ('crit', 2, 1, {'note': 0})], 'picture': False},
    # The carbonyl group "6"; lines 2 to 4 are the labels of the scheme's drawing, shown.
    'Q7(o)': {'stem': _Q7O, 'question': 'Draw the structure of the carbonyl group.',
              'rows': [('pt', [0, 1], 6, {'note': 0})], 'picture': False,
              'solution': {'page': 19, 'rect': (45, 445, 160, 522),
                           'alt': 'The marking scheme\'s drawing: a carbon atom joined by a double bond to an oxygen '
                                  'atom above it and by single bonds to R and R1, the C=O group boxed.'}},

    # ---------------------------------------------------------------- Q8
    # (i) "3", (ii) "3" and (iii) "2×3" (two wordings, "//" between them, each in two halves), printed inside one
    # sentence: a card per roman.
    'Q8(a)': {'split': [
        {'question': 'Define (i) atomic number,', 'rows': [('pt', 0, 3, {'unit': 'Q8(a)(i)'})], 'roman': 'i'},
        {'stem': ['Define'], 'question': 'atomic mass number,', 'rows': [('pt', 0, 3, {'unit': 'Q8(a)(ii)'})],
         'roman': 'ii'},
        {'stem': ['Define'], 'question': 'relative atomic mass.',
         'rows': [('pt', 0, 3, {'unit': 'Q8(a)(iii)', 'piece': 1, 'route': 'isotopes'}),
                  ('pt', 1, 3, {'unit': 'Q8(a)(iii)', 'piece': 1, 'route': 'isotopes'}),
                  ('pt', 0, 3, {'unit': 'Q8(a)(iii)', 'piece': 2, 'route': 'carbon-12'}),
                  ('pt', 1, 3, {'unit': 'Q8(a)(iii)', 'piece': 2, 'route': 'carbon-12'})], 'roman': 'iii'}]},
    # The mass "3×3", the bonding "2×3" and the property "any one…3": a card each.
    'Q8(b)': {'split': [
        {'question': 'Calculate the relative atomic mass of copper, correct to two decimal places.',
         'stem': ['Naturally occurring copper is composed of 69.15% 63 29 Cu and 30.85% 65 29 Cu.'],
         'rows': [('pt', 0, 3), ('pt', 1, 3), ('pt', 2, 3, {'note': 0})]},
        {'question': 'Describe the bonding in copper metal.', 'rows': [('pt', 3, 3), ('pt', 4, 3, {'note': 1})],
         'topic': P + '8-1'},
        {'question': 'Copper is a transition metal. Give one characteristic property of a transition metal.',
         'rows': [('any', [5], 1, [3], {'sep': ' / ', 'note': 2})]}]},
    # Electronegativity "2×3", the bonding "any two… 2×3", the diagram "2×3", the shape and angle "2×3" and the dipole
    # "3": a card each.
    'Q8(c)': {'split': [
        {'question': 'Define electronegativity.', 'rows': [('pt', [0, 1], 3), ('pt', 2, 3, {'note': 0})]},
        {'question': 'Use electronegativity values to predict the type of bonding in a molecule of ammonia (NH3).',
         'rows': [('any', [3], 2, [3, 3], {'sep': ' / '})]},
        {'question': 'Draw a diagram to show the bonding in a molecule of ammonia.',
         'rows': [('pt', 5, 3), ('pt', 6, 3, {'note': 1})]},
        {'question': 'Use electron pair repulsion theory to predict the shape and bond angle in a molecule of ammonia.',
         'rows': [('pt', 7, 3), ('pt', 8, 3)]},
        {'question': 'Why does a molecule of ammonia have a dipole moment?', 'rows': [('pt', [9, 10], 3)]}],
        'picture': False},
    # The bonding "3", the property "any one…3" and the boiling "3": a card each.
    'Q8(d)': {'split': [
        {'question': 'Identify the type of intermolecular bonding that occurs in ice as represented by the dotted lines '
                     'in Figure 12.', 'rows': [('pt', 0, 3)], 'qfigure': _FIG12},
        {'question': 'Give a property of liquid water that is associated with this type of intermolecular bonding.',
         'rows': [('any', [[1, 2]], 1, [3], {'sep': ','})]},
        {'question': 'What happens to these intermolecular bonds when water boils?', 'rows': [('pt', 4, 3)]}],
        'picture': False},

    # ---------------------------------------------------------------- Q9
    # The underline is seen only on the page: the paper's sentence is shown.
    'Q9(a)': {'qfigure': _Q9U, 'picture': False},
    # "any six…6×3"; "read at eye level" (line 5), printed without a mark, goes with the meniscus (line 4).
    'Q9(b)': {'rows': [('any', [0, 1, 2, 3, [4, 5], 6, 7, 8, 9], 6, [3, 3, 3, 3, 3, 3])], 'picture': False},
    'Q9(c)': {'picture': False},
    # "any one …6": the reasons, "/" between them.
    'Q9(d)': {'rows': [('any', [[0, 1, 2]], 1, [6], {'sep': ' / '})], 'picture': False},
    # The colour change "2×3" and the indicator "3": a card each.
    'Q9(e)': {'split': [
        {'question': 'State the colour change observed in the conical flask at the end point.',
         'rows': [('pt', 0, 3), ('pt', 1, 3, {'note': 0})]},
        {'question': 'Explain why methyl orange was a suitable indicator for this titration.',
         'rows': [('pt', [2, 3], 3)]}],
        'picture': False},
    # The formula's subscripts are set apart in the text layer (line 1): the working is shown.
    'Q9(f)(i)': {'rows': [('pt', 0, 3), ('pt', 2, 3)], 'picture': False,
                 'solution': {'page': 23, 'rect': (105, 230, 545, 297),
                              'alt': 'The marking scheme\'s working: V1M1 over n1 = V2M2 over n2 / (volume × molarity × '
                                     'proticity)1 = (volume × molarity × proticity)2, …3; 25 × M1 over 1 = 21.4 × 0.12 over '
                                     '1 ⇒ M1 = 0.103 (M) = [0.1 - 0.103 (M)], …3.'}},
    'Q9(f)(ii)': {'picture': False},
    # "2×3 or 6": the formula and the volume, or "or" the shortcut: a route each.
    'Q9(g)': {'rows': [('pt', 0, 3, {'route': 'formula'}), ('pt', 2, 3, {'route': 'formula'}),
                       ('pt', 3, 6, {'route': 'ratio'})], 'picture': False,
              'solution': {'page': 23, 'rect': (80, 426.5, 545, 540),
                           'alt': 'The marking scheme\'s working: V1M1 over n1 = V2M2 over n2, …3; 50 × 0.103 over 1 = '
                                  'V2 × 0.12 over 1 ⇒ V2 = 42.92 (cm³) = [41.67 – 42.92 (cm³)], …3; or 21.4 × 2 = 42.8 '
                                  'cm³ HCl, …6.'}},

    # ---------------------------------------------------------------- Q10
    # The scheme reorders the metals: the paper's words.
    'Q10(b)': {'question': 'Compare the reactivities of magnesium, silver and aluminium with water.'},
    # Two runs of romans, each inside one sentence, every roman "3", and the protection "3": a card each, at the letter.
    # The scheme reads the two runs into (i) and (ii).
    'Q10(c)(i)': {'split': [
        {'stem': [], 'question': 'Define (i) oxidation,', 'rows': [('pt', 0, 3)], 'at': 'Q10(c)'},
        {'stem': [_Q10C], 'question': 'Identify (i) the substance reduced,', 'rows': [('pt', 1, 3)], 'at': 'Q10(c)',
         'qfigure': _Q10EQ}],
        'picture': False},
    'Q10(c)(ii)': {'split': [
        {'stem': ['Define'], 'question': 'reduction, in terms of electron transfer.',
         'rows': [('pt', 0, 3, {'note': 0})], 'at': 'Q10(c)'},
        {'stem': [_Q10C, 'Identify'], 'question': 'the species that behaves as the reducing agent.',
         'rows': [('pt', 1, 3)], 'at': 'Q10(c)', 'qfigure': _Q10EQ},
        {'question': 'How do pieces of magnesium metal, that are attached to underground pipes or underwater structures '
                     'made of iron or steel, protect these objects from corrosion?', 'rows': [('pt', [2, 3], 3)],
         'at': 'Q10(c)'}],
        'picture': False},
    # Electrolysis "2×3", Faraday's law "2×3", the equations "4×3" (each equation, lines 4 and 7, priced "reactants and
    # products correct …3" and "balanced …3") and the molten salt "3": a card each.
    'Q10(d)': {'split': [
        {'stem': [_Q10D], 'question': 'What is electrolysis?', 'rows': [('pt', 0, 3), ('pt', 1, 3)]},
        {'question': 'State Faraday’s first law of electrolysis.', 'rows': [('pt', 2, 3), ('pt', 3, 3, {'note': 0})]},
        {'stem': [_Q10D], 'question': 'Write balanced equations for the reactions at the cathode and at the anode.',
         'rows': [('pt', 4, 3, {'note': 'The scheme gives these marks for "reactants and products correct".'}),
                  ('crit', 6, 3, {'note': 'The scheme prices the cathode\'s equation balanced …3.'}),
                  ('pt', 7, 3, {'note': 'The scheme gives these marks for "reactants and products correct". It adds '
                                        '"[omit → Cl₂ (–1)]".'}),
                  ('crit', 9, 3, {'note': 'The scheme prices the anode\'s equation balanced …3, and adds "[reversed '
                                          'order …6][if second equation given correctly on its own but not labelled '
                                          '‘anode’ ..3]".'})]},
        {'stem': [_Q10D], 'question': 'Why must the magnesium chloride be molten?', 'rows': [('pt', 10, 3)],
         'topic': P + '8-3'}],
        'picture': False},
    # The scheme rewords the ask: the paper's words.
    'Q10(d)(i)': {'stem': ['A current of 90 000 A is passed through the molten magnesium chloride for 30 seconds.',
                           'Calculate'], 'question': 'the charge that flows',
                  'rows': [('pt', 0, 3, {'note': 0})], 'picture': False},
    'Q10(d)(ii)': {'stem': ['A current of 90 000 A is passed through the molten magnesium chloride for 30 seconds.',
                            'Calculate'], 'picture': False},

    # ---------------------------------------------------------------- Q11
    # (i) "2×3" and (ii) "any two …2×3", printed inside one sentence: a card per roman.
    'Q11(a)': {'split': [
        {'question': 'Explain each of the following terms: (i) functional group,',
         'rows': [('pt', 0, 3, {'unit': 'Q11(a)(i)'}), ('pt', 1, 3, {'unit': 'Q11(a)(i)'})], 'roman': 'i'},
        {'stem': ['Explain each of the following terms:'], 'question': 'homologous series.',
         'rows': [('any', [[0, 1, 2]], 2, [3, 3], {'sep': ' / ', 'unit': 'Q11(a)(ii)'})], 'roman': 'ii'}],
        'picture': False},
    'Q11(b)': {'picture': False},
    # The underline is seen only on the page: the paper's sentence is shown.
    'Q11(c)': {'qfigure': _Q11CU, 'picture': False},
    # (i) "3" and (ii) "3", printed inside one sentence: a card per roman.
    'Q11(d)': {'split': [
        {'question': 'Give a major use for (i) ethene,', 'rows': [('pt', 0, 3, {'unit': 'Q11(d)(i)'})], 'roman': 'i'},
        {'stem': ['Give a major use for'], 'question': 'ethanoic acid.', 'rows': [('pt', 0, 3, {'unit': 'Q11(d)(ii)'})],
         'roman': 'ii'}],
        'picture': False},
    # The scheme rewords the ask: the paper's words.
    'Q11(e)': {'question': 'Name the reagent used for conversion B in a school laboratory.', 'qfigure': _FIG14,
               'picture': False},
    'Q11(f)': {'qfigure': _FIG14, 'picture': False},
    # (i), (ii) and (iii), printed inside one sentence, "3" each: a card per roman.
    'Q11(g)': {'split': [
        {'question': 'Identify (i) an addition,', 'rows': [('pt', 0, 3, {'unit': 'Q11(g)(i)'})], 'roman': 'i',
         'qfigure': _FIG14},
        {'stem': ['Identify'], 'question': 'a substitution,', 'rows': [('pt', 0, 3, {'unit': 'Q11(g)(ii)'})],
         'roman': 'ii', 'qfigure': _FIG14},
        {'stem': ['Identify'], 'question': 'an oxidation, reaction in Figure 14.', 'topic': P + '8-4',
         'rows': [('pt', 0, 3, {'unit': 'Q11(g)(iii)'})], 'roman': 'iii', 'qfigure': _FIG14}],
        'picture': False},
    'Q11(h)': {'picture': False},
    # The name "3" and the structure "3" (drawn, lines 1 to 4 its atoms: shown). The scheme rewords the ask.
    'Q11(i)': {'question': 'Name and draw the structural formula of CH3COOC2H5 that can be used as a solvent to '
                           'decaffeinate coffee or to remove nail polish.',
               'rows': [('pt', 0, 3), ('ask', 3, {'note': 'The scheme draws the structure, shown below, and prices it '
                                                          '…3.'})],
               'picture': False,
               'solution': {'page': 27, 'rect': (80, 208, 260, 272),
                            'alt': 'The marking scheme\'s drawing: ethyl ethanoate, CH3 joined to a C with a double bond '
                                   'to O below it and a single bond to O, which is joined to CH2 and then CH3, every '
                                   'hydrogen drawn.'}},

    # ---------------------------------------------------------------- Q12
    # (i) "3, 2" and (ii) "2×3", printed inside one sentence, a card per roman; then the letter's own asks, each with
    # its tariff: the orbital "3", the configuration "2×3" and the number "2".
    'Q12(a)': {'split': [
        {'question': 'Define (i) an atomic energy level,',
         'rows': [('pt', 0, 3, {'unit': 'Q12(a)(i)'}), ('pt', 1, 2, {'unit': 'Q12(a)(i)'})], 'roman': 'i'},
        {'stem': ['Define'], 'question': 'an atomic orbital.',
         'rows': [('pt', 0, 3, {'unit': 'Q12(a)(ii)'}), ('pt', 1, 3, {'unit': 'Q12(a)(ii)', 'note': 0})],
         'roman': 'ii'},
        {'question': 'Identify the type of atomic orbital shown in Figure 15.', 'rows': [('pt', 2, 3, {'unit': 'Q12(a)(ii)'})],
         'qfigure': _FIG15},
        {'question': 'Write the electron configuration (s, p) of an atom of phosphorus.',
         'rows': [('pt', 3, 3, {'unit': 'Q12(a)(ii)'}), ('pt', 4, 3, {'unit': 'Q12(a)(ii)'})]},
        {'question': 'How many atomic orbitals are occupied by electrons in an atom of phosphorus in its ground state?',
         'rows': [('pt', 5, 2, {'unit': 'Q12(a)(ii)'})]}],
        'picture': False},
    # (i) "4" and (ii) "2×3", printed inside one sentence, a card per roman; the distinction "2×3" and the pair and
    # base "2×3", the letter's.
    'Q12(b)': {'split': [
        {'question': 'Define (i) acid,', 'rows': [('pt', 0, 4, {'unit': 'Q12(b)(i)', 'note': 0})], 'roman': 'i'},
        {'stem': ['Define'], 'question': 'conjugate pair, according to Brønsted-Lowry theory.',
         'rows': [('pt', 0, 3, {'unit': 'Q12(b)(ii)'}), ('pt', 1, 3, {'unit': 'Q12(b)(ii)'})], 'roman': 'ii'},
        {'question': 'Distinguish between a strong acid and a weak acid using this theory.',
         'rows': [('pt', 2, 3, {'unit': 'Q12(b)(ii)'}), ('pt', 3, 3, {'unit': 'Q12(b)(ii)', 'note': 0})]},
        {'question': 'Identify a conjugate pair and a species acting as a base in the following reaction.',
         'rows': [('pt', 4, 3, {'unit': 'Q12(b)(ii)', 'note': 1}), ('pt', 5, 3, {'unit': 'Q12(b)(ii)', 'note': 2})],
         'qfigure': _Q12BEQ}],
        'picture': False},
    'Q12(c)': {'picture': False},
    # The scheme rewords (i) and (ii): the paper's words.
    'Q12(c)(i)': {'stem': _Q12C, 'question': 'the number of moles of aluminium oxide used', 'qfigure': _Q12CEQ,
                  'picture': False},
    'Q12(c)(ii)': {'stem': _Q12C, 'question': 'the number of moles of water formed', 'qfigure': _Q12CEQ,
                   'picture': False},
    # (iii) "3×2" and "What is meant by the term amphoteric?" "2", the letter's.
    'Q12(c)(iii)': {'split': [
        {'stem': _Q12C, 'question': 'the mass of aluminium chloride formed in this reaction.',
         'rows': [('pt', 0, 2), ('pt', 1, 2), ('pt', 2, 2)], 'qfigure': _Q12CEQ},
        {'stem': [_Q12C[0]], 'question': 'What is meant by the term amphoteric?', 'rows': [('pt', 3, 2)],
         'at': 'Q12(c)'}],
        'picture': False},
    # The definition "2×3", Hess's law "4×3" and the name "2×2 or 4" (two routes, "or" between them): a card each.
    'Q12(d)': {'split': [
        {'question': 'Define heat of combustion.', 'rows': [('pt', [0, 1], 3), ('pt', 2, 3, {'note': 0})]},
        {'stem': [_Q12D],
         'question': 'Use Hess’s law and the heats of reaction listed below to calculate the heat change for this '
                     'reaction.',
         'rows': [('pt', 3, 3), ('pt', 4, 3), ('pt', 5, 3), ('pt', 7, 3)], 'qfigure': _Q12DEQ},
        {'stem': ['The structure of a molecule of the aromatic hydrocarbon C7H8 is shown in Figure 16.'],
         'question': 'Name this compound.',
         'rows': [('pt', 8, 2, {'route': 'parts'}), ('pt', 9, 2, {'route': 'parts'}), ('pt', 10, 4, {'route': 'name'})],
         'qfigure': _FIG16, 'topic': P + '8-4'}],
        'picture': False},
}

# Photographs and pages no ask needs (Figure 4 a racing circuit, Figure 9 a travel adaptor, Figure 11 a test tube; the
# equation of Q7(k) is in the words).
for _k in ('Q3(b)', 'Q3(c)', 'Q3(d)(i)', 'Q3(d)(ii)', 'Q3(e)', 'Q7(k)'):
    LEDGER.setdefault(_k, {})['picture'] = False

# Topics the automatic filing gets plainly wrong (by the ask's own words).
_TOPICS = {
    'Q1(j)': '1-3',                                     # the kinetic theory of gases
    'Q1(m)': '6-12',                                    # the heating effect of a current
    'Q3(b)': '5-4',                                     # real and virtual images (a lens question)
    'Q5(i)': '6-11',                                    # the Ohm's law graph
    'Q6(d)(i)': '7-7', 'Q6(d)(iii)': '7-8',             # nuclear fission; the hazard of fission products
    'Q7(g)': '8-1',                                     # ionic bonding in sodium chloride
    'Q7(n)': '8-4', 'Q7(o)': '8-4',                     # methane and chlorine; the carbonyl group
    'Q10(d)(i)': '8-3', 'Q10(d)(ii)': '8-3',            # electrolysis
    'Q11(e)': '8-4',                                    # converting ethanol to ethene
}
for _k, _v in _TOPICS.items():
    LEDGER.setdefault(_k, {})['topic'] = P + _v

# Codex final source-formula review — 14 December 2026.
# Formula rows are source regions, never a repeated question as a placeholder.
def _region(page,boxes,marks,**opts):return ('region',page,boxes,marks,opts)
LEDGER['Q1(f)']['rows']=[('any',[{'page':4,'region':b} for b in [[(83,506,175,521)],[(176,506,299,521)],[(300,506,415,521)],[(416,506,515,521),(83,518,140,534)],[(141,518,306,534)],[(307,518,424,534)],[(425,518,467,534),(83,530,142,547)],[(149,530,389,547)],[(390,530,432,547)]]],2,[5,1])]
LEDGER['Q2(ii)']['split'][5]['rows']=[_region(7,[(82,210,194,246)],3),_region(7,[(82,244,195,280)],3,note='[no unit or incorrect unit (–1)] [accept s = ½(v + u)t followed by v = u + at to give answers to (i) and (ii) in reverse order]')]
LEDGER['Q2(iv)']['split'][0]['rows']=[_region(7,[(83,401,289,441)],3),_region(7,[(82,438,366,478)],3,note='[no unit or incorrect unit (–1)] [negative sign (–1)]')]
LEDGER['Q3(a)']['rows'][2]=_region(8,[(82,133,515,168)],3)
LEDGER['Q3(c)']['rows'][-1]=_region(8,[(82,368,489,402),(82,401,436,417)],3,note='[approximate method …6 max]')
_w=LEDGER['Q6(a)']['split'][0]
_w['rows']=[('pt',0,3,{'route':'words'}),('pt',1,3,{'route':'words','note':0}),_region(14,[(54,235,180,270)],6,route='formula',note='[square omitted (–3)][sum instead of product of masses (–3)][omit to explain F, G, m, d (–1)] [relationship between g and G …3]')]
_w.pop('note',None)
LEDGER['Q6(a)']['split'][1]['rows'][-1]=_region(14,[(54,408,530,441),(54,440,210,459)],3)
LEDGER['Q6(a)']['split'][2]['rows']=[_region(14,[(54,502,121,540)],3,route='formula'),('pt',18,3,{'route':'formula','note':3}),_region(14,[(55,568,147,601)],3,route='substitution'),('pt',18,3,{'route':'substitution','note':3})]
LEDGER['Q6(b)']['split'][3]['rows'][1]=_region(15,[(54,359,222,391)],3,route='f',note='[incorrect multiple (–1)]')
LEDGER['Q6(c)(ii)']['split'][3]['rows']=[_region(16,[(54,667,102,704)],3),_region(16,[(54,702,160,737)],3,note='[inverted, 22 turns ….3]')]
for _g in LEDGER['Q8(d)']['split'][1:]:
    # Keep the source's description of the bonds without repeating the
    # separately priced instruction to identify them.
    _g['stem']=[LEDGER['Q8(d)']['split'][0]['question'].split('the type of ',1)[1]]
    _g['qfigure']=_FIG12
LEDGER['Q9(f)(i)']['rows'][0]=_region(23,[(106,231,500,264)],3)
LEDGER['Q9(g)']['rows'][0]=_region(23,[(83,426,151,459)],3,route='formula')
LEDGER['Q12(b)']['split'][2]['stem']=['according to Brønsted-Lowry theory.']

# Keep every given quantity, but remove a preceding calculation instruction.
LEDGER['Q6(a)']['split'][3]['stem']=[LEDGER['Q6(a)']['split'][2]['question'].removeprefix('Calculate ')]
_g=LEDGER['Q6(b)']['split'][4]
_g['stem']=[LEDGER['Q6(b)']['split'][3]['question'].split('the energy of ',1)[1]]
_g['qfigure']=dict(_g['qfigure'],rect=(189,256,441,272),alt='The printed photon context, with the words monochromatic light underlined; the preceding calculation instruction is omitted.')

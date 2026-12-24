"""Physics and Chemistry 2013 Higher Level: the units the scheme's cells do not settle on their own.

Read against the scheme (2013-hl.pdf, 32 pages, marking pages 4 to 29 in the file) and the paper (12 pages), each
region rendered and looked at on 12 December 2026. Every row is a line, or a piece of a line, the scheme prints; every
mark is the scheme's cell. This is an older ("era A") scheme: the reprint is bold with the ask's tariff at the right
margin, and each answer line is priced at its end ("…3").

One card per ask the scheme prices with its own tariff (rulings of 10 and 11 Dec 2026): letters that print several
asks, each with its own tariff, are split ('split'); an ask that only points back ("Explain.") stays with the ask it
explains. Romans printed inside one sentence that the census holds whole are a card per roman where each carries its
own tariff ('roman'); where one closing prices them ("first correct …5, second correct …1") they are one card on the
printed total. Asks a letter prints before or after its romans are the letter's ('at'). Where the scheme's text layer
garbles a stacked fraction, the row is the line's clean piece (or an 'ask' row) and the scheme's lines are shown.
"""

P = 'physics-and-chemistry-'
_WHOLE = 'The scheme\'s whole line for these marks is shown below.'

# ---------------------------------------------------------------- paper crops (each opened and looked at)
_FIG6 = {'page': 5, 'rect': (372, 239, 562, 400),
         'holes': [(372, 239, 390, 247)],
         'alt': 'Figure 6: a semi-circular glass block, flat side down. Ray A enters the curved side from below right, '
                'meets the centre of the flat face at 37° to the normal and leaves upward at 24° to the normal; ray B '
                'comes in from the upper right towards the centre at 45° to the normal.'}
_FIG7 = {'page': 5, 'rect': (420, 440, 560, 626),
         'alt': 'Figure 7: a 12 V battery and a 9 μF capacitor; a two-way switch connects the capacitor to the battery '
                'at A or to a bulb at C, with B the middle position.'}
_FUSION = {'page': 5, 'rect': (190, 689, 365, 711),
           'alt': 'The paper\'s reaction: hydrogen-1 (atomic number 1) plus hydrogen-2 (1) gives helium-3 (2) and '
                  'energy.'}
_Q5TABLE = {'page': 4, 'rect': (55, 560, 545, 615),
            'alt': 'The paper\'s table: I (A) 0.5, 1.0, 1.5, 2.0, 2.5, 3.0, 3.5; Δθ (K) 1.0, 4.1, 8.8, 15.8, 24.4, 36.1, '
                   '50.0.'}
_FIG9 = {'page': 6, 'rect': (375, 525, 570, 730),
         'alt': 'Figure 9: a flask on a stand joined to a Liebig condenser sloping down to a receiving flask; the '
                'condenser\'s upper nozzle, near the first flask, is labelled B, and its lower nozzle, near the '
                'receiving flask, is labelled A.',
         'labels': [('A', 'the condenser\'s lower nozzle', True), ('B', 'the condenser\'s upper nozzle', True)]}
_Q7I = {'page': 6, 'rect': (60, 484, 460, 508),
        'alt': 'The paper\'s ask for Q7(i): Identify (i) the conjugate acid of H2PO4⁻ (ii) the conjugate base of HF.'}
_FIG13 = {'page': 8, 'rect': (355, 252, 540, 418),
          'alt': 'Figure 13: a beaker of H2SO4 solution with a copper rod (Cu) and a zinc rod (Zn) dipped in it, joined '
                 'above the beaker through a voltmeter V.'}

_FIG14 = {'page': 8, 'rect': (350, 448, 556, 613),
          'alt': 'Figure 14: a tap funnel holding liquid A over a flask holding solid B; a delivery tube runs from the '
                 'flask to an upturned test tube of water in a trough, collecting gas.'}
_FIG15 = {'page': 8, 'rect': (350, 615, 545, 802),
          'alt': 'Figure 15: arrows lead from C2H2 to three boxes: C2H4, labelled X; CH3CHO, labelled Y; and a benzene '
                 'ring, labelled Z.',
          'labels': [('X', 'the box holding C2H4', True), ('Y', 'the box holding CH3CHO', True),
                     ('Z', 'the box holding a benzene ring', True)]}
_FIG16 = {'page': 9, 'rect': (430, 92, 527, 218),
          'alt': 'Figure 16: a photograph of a man in a suit and tie.'}
_FIG17 = {'page': 9, 'rect': (380, 280, 540, 522),
          'alt': 'Figure 17: an electrolysis apparatus of three tubes joined at the bottom, the middle one open to a '
                 'reservoir at the top; each side tube has a tap at the top and an electrode at the bottom, the left '
                 'electrode labelled A and the right one B, wired to a battery.'}
_Q12D = {'page': 9, 'rect': (120, 622, 480, 672),
         'alt': 'The paper\'s reactions: C(s) + O2(g) → CO2(g), ΔH = –393.5 kJ mol⁻¹; C(s) + ½O2(g) → CO(g), ΔH = '
                '–110.5 kJ mol⁻¹; ½N2(g) + ½O2(g) → NO(g), ΔH = 91.3 kJ mol⁻¹.'}

# (iii) and (iv) are asked of (ii)'s hailstone: (ii)'s words are shown on their cards.
_Q2E = {'page': 3, 'rect': (100, 233, 520, 273),
        'alt': 'The paper\'s part (ii) of Q2(e): the change in momentum when a hailstone of mass 0.065 g travelling '
               'vertically with a velocity of 12 m s⁻¹ strikes the ground and rebounds with an initial upwards velocity '
               'of 2 m s⁻¹.'}
_Q4C = ['A weather balloon like that shown in Figure 5, carrying a small instrument package that transmitted weather '
        'data, was filled with hydrogen gas. At ground level when the temperature was 5.0 C, the balloon had a volume '
        'of 4.2 m3. At night, when the temperature had dropped, the volume was 3.9 m3.']
_Q4C_ASK = ('Assuming that the atmospheric pressure remained constant at 1 ×105 N m–2, use Charles’ law to deduce the '
            'night-time temperature at ground level.')
_Q6B = ['Two rays of light labelled A and B, travelling through air, enter a semi-circular block of glass as shown in '
        'Figure 6. The path of ray A in the glass and as it emerges into air is also shown.']
_Q9 = ['A student titrated an acidic solution of approximate concentration 0.1 M and known to be either HCl or H2SO4 '
       'against 25.0 cm3 portions of a standard sodium carbonate solution that had a concentration of exactly 0.05 M. The '
       'two possible titration reactions are as follows.', 'Na2CO3 + 2HCl  2NaCl + H2O + CO2',
       'Na2CO3 + H2SO4  Na2SO4 + H2O + CO2']
_Q12B = ['Figure 17 shows an apparatus used in the electrolysis of acidified water using inert electrodes.']

LEDGER = {
    # ---------------------------------------------------------------- Q1
    # Two wordings, "//" between them, each in two halves "…3" and "…3": a route each.
    'Q1(a)': {'rows': [('pt', 0, 3, {'piece': 1, 'route': 'A'}), ('pt', 1, 3, {'piece': 1, 'route': 'A'}),
                       ('pt', 0, 3, {'piece': 2, 'route': 'B'}), ('pt', 1, 3, {'piece': 2, 'route': 'B', 'note': 0})]},
    # "2×3", each line …3; the note after them holds two stacked fractions: shown.
    'Q1(c)': {'rows': [('pt', 0, 3), ('pt', 1, 3, {'note': 'The scheme\'s note, shown below, gives …3 for the '
                                                           'definition in the other forms it lists.'})],
              'solution': {'page': 4, 'rect': (52, 263, 545, 296),
                           'alt': 'The marking scheme\'s note: [energy used / work done per unit time / P = VI / work '
                                  'over time / energy over time ...3].'}},
    # Two wordings, "//" between them (the second half of the second wraps to line 2), each "…3" and "…3".
    'Q1(f)': {'rows': [('pt', 0, 3, {'piece': 1, 'route': 'A'}), ('pt', [1, 2], 3, {'piece': 1, 'route': 'A'}),
                       ('pt', 0, 3, {'piece': 2, 'route': 'B'}), ('pt', [1, 2], 3, {'piece': 2, 'route': 'B'})],
              'note': 'The scheme adds "[example of a transverse wave...3]" and "[correct idea of perpendicularity '
                      'associated with a wave…3]".'},
    'Q1(h)': {'rows': [('pt', 0, 3, {'piece': 1, 'route': 'words'}), ('pt', 1, 3, {'piece': 1, 'route': 'words'}),
                       ('pt', 0, 3, {'piece': 2, 'route': 'formula'}),
                       ('pt', 1, 3, {'piece': 2, 'route': 'formula', 'note': 0})]},
    # The examples are one list, "any one…3", cut at its commas.
    'Q1(i)': {'rows': [('pt', 0, 3), ('any', [[1, 2, 3]], 1, [3], {'sep': ','})]},
    # Figure 2 is a photograph of a plug that the ask does not need.
    'Q1(j)': {'picture': False},
    # The law in words, …3 and …3; after "//" the scheme prints it as formulas (stacked fractions), "…3" with "explain
    # terms …3": shown.
    'Q1(k)': {'rows': [('pt', 0, 3, {'piece': 1}), ('pt', 1, 3, {'piece': 1, 'note': 0})],
              'note': 'The scheme also accepts the formulas shown below, after "//", …3, with "explain terms …3".',
              'solution': {'page': 5, 'rect': (52, 70, 545, 89),
                           'alt': 'The marking scheme\'s first line for Q1(k): emf / current produced (in a conductor or '
                                  'coil) // E = –N dΦ over dt / E = –dΦ over dt / E = dΦ over dt, …3.'}},

    # ---------------------------------------------------------------- Q2
    # (i) "2×3" (two wordings, "//" between them) and (ii) "6", printed inside one sentence: a card per roman.
    'Q2(a)': {'split': [
        {'question': 'Define (i) momentum,',
         'rows': [('pt', 0, 3, {'piece': 1, 'route': 'A'}), ('pt', 1, 3, {'piece': 1, 'route': 'A'}),
                  ('pt', 0, 3, {'piece': 2, 'route': 'B'}), ('pt', 1, 3, {'piece': 2, 'route': 'B', 'note': 0})],
         'roman': 'i'},
        {'stem': ['Define'], 'question': 'potential energy.',
         'rows': [('pt', 0, 6, {'unit': 'Q2(a)(ii)', 'note': 0})], 'roman': 'ii'}]},
    'Q2(c)(i)': {'picture': False}, 'Q2(c)(ii)': {'picture': False}, 'Q2(c)(iii)': {'picture': False},
    # "9, 3": "first correct…9, second correct…3" over the experiment's points (lines 0-1 one point wrapped; the
    # velocity's formulas, lines 4 and 6, are stacked fractions: shown).
    'Q2(d)': {'rows': [('any', [[0, 1], 2, 3, [5, 7]], 2, [9, 3],
                        {'sep': '..', 'note': 'The scheme\'s lines, its formulas for the velocity among them, are '
                                              'shown below.'})],
              'note': 'The scheme adds "[no diagram (−3), no labels (–1 )]".', 'picture': False,
              'solution': {'page': 6, 'rect': (52, 450, 545, 570),
                           'alt': 'The marking scheme\'s answer: labelled diagram with trolley on sloped track or on a '
                                  'smooth frictionless horizontal track, e.g. air track moving at constant velocity '
                                  'mentioned or shown in ticker tape diagram or otherwise; timing using ticker tape '
                                  'timer, light gates, Fletcher\'s trolley, etc gives t; measure length of ten spaces on '
                                  'tape s / measure length of card s; velocity = s over t / velocity = s over 0.2 / '
                                  'velocity = distance over time / datalogger or datalogger and computer or computer '
                                  'measure velocity; [no diagram (−3), no labels (–1)]; [first correct…9, second '
                                  'correct…3].'}},
    # "2×3": two routes, "or" between them. The acceleration's working and the second route's force are stacked
    # fractions whose digits the text layer reverses (".008" for 0.08): their answers are the rows, all shown.
    'Q2(e)(iii)': {'qfigure': _Q2E, 'picture': False, 'rows': [('pt', 1, 3, {'piece': 2, 'sep': ' =', 'route': 'a', 'note': _WHOLE}),
                            ('pt', 2, 3, {'route': 'a', 'note': 0}),
                            ('pt', 3, 3, {'route': 'force'}),
                            ('pt', 4, 3, {'piece': 2, 'sep': ' =', 'route': 'force', 'note': _WHOLE})],
                   'note': 'The scheme adds "[allow positive or negative sign]".',
                    'solution': {'page': 7, 'rect': (52, 80, 545, 348),
                                 'holes': [(500, 80, 540, 83)],
                                'alt': 'The marking scheme\'s working: v = u + at / a = (v – u) over t; a = [2 – (–12)] '
                                       'over 0.08 = 175 m s⁻², …3; F = ma = 0.065 × 175 = 0.011375 N = 11.375 g m s⁻², '
                                       '…3; or F = (mv – mu) over t, …3; F = [0.00013 – (–0.00078)] over 0.08 = '
                                       '0.011375 N = 11.375 g m s⁻², …3.'}},
    # (iv) "2, 1" (its first line's equations set with fractions and squares: shown), then the reason "3", printed
    # after (iv) before the paper's (27): a card at the letter.
    'Q2(e)(iv)': {'split': [
        {'stem': ['Calculate'], 'question': 'the maximum height reached by the hailstone after the bounce.',
         'qfigure': _Q2E, 'topic': P + '0-0',
         'rows': [('ask', 2, {'note': 'The scheme\'s first line, shown below, is priced …2.'}),
                  ('pt', 3, 1, {'note': 0})],
         'solution': {'page': 7, 'rect': (52, 376, 545, 419),
                      'alt': 'The marking scheme\'s working: v² = u² + 2as / 0 = 4 – (2 × 9.8 × s) / ½mv² = mgh / ½mv² '
                             '= Fs, …2; s = 0.2(04) m, …1.'}},
        {'stem': [], 'question': 'Suggest a reason why hailstones, striking bare skin, hurt more than raindrops do.',
         'rows': [('pt', [4, 5], 3)], 'at': 'Q2(e)'}]},

    # ---------------------------------------------------------------- Q3
    'Q3(c)': {'picture': False,
             'solution': {'page': 8, 'rect': (158, 287, 410, 434),
                           'alt': 'The marking scheme\'s ray diagram: an upright object O in front of a convex mirror; '
                                  'two rays from its top reflect off the mirror and their lines, traced back as dotted '
                                  'lines, meet behind the mirror at a smaller upright image I, between the mirror and '
                                  'its focus f.'}},
    # "9, 9, 1, 1, 1" beside the letter's reprint, closed under (vi) by "[9×2 for first two correct points, then 3×1]":
    # one closing pricing the six romans' points, one card for (i)-(vi) on 21 (reader pass 7's 'span'). (v)'s formula
    # and graph are stacked fractions: shown.
    'Q3(d)': {'split': [
        {'stem': ['An experiment was carried out to measure the focal length of a convex mirror.'],
         'question': 'A tall search pin was used to locate each image. (i) Sketch the arrangement of the apparatus. (ii) Explain why the images could not be located '
                     'using a screen. (iii) How was the tall search pin used to find the image positions? (iv) What '
                     'measurements were made in the experiment? (v) How were these measurements used to determine the '
                     'focal length of the mirror? (vi) Mention one precaution taken to ensure an accurate result.',
         'rows': [('any', [{'unit': 'Q3(d)(i)', 'line': 0}, {'unit': 'Q3(d)(ii)', 'line': 0},
                           {'unit': 'Q3(d)(iii)', 'line': 0}, {'unit': 'Q3(d)(iv)', 'line': 0},
                           {'unit': 'Q3(d)(v)', 'line': 1}, {'unit': 'Q3(d)(vi)', 'line': [0, 1]}], 5, [9, 9, 1, 1, 1],
                   {'sep': '§', 'note': 'The scheme closes the six romans "[9×2 for first two correct points, then '
                                        '3×1]": each option is one roman\'s point. (v)\'s formula and graph are shown '
                                        'below; the scheme adds "[find image on screen …6 max]".'})],
         'roman': 'i', 'span': 'vi',
         'solution': {'page': 8, 'rect': (52, 646, 545, 709),
                      'alt': 'The marking scheme\'s answer to (v): use formula 1 over f = 1 over u + 1 over v / graph of '
                             '1 over u versus 1 over v; [find image on screen …6 max].'}}],
        'picture': False},
    'Q3(d)(i)': {'skip': 'an option of the Q3(d)(i)–(vi) card: one closing prices the six romans'},
    'Q3(d)(ii)': {'skip': 'an option of the Q3(d)(i)–(vi) card: one closing prices the six romans'},
    'Q3(d)(iii)': {'skip': 'an option of the Q3(d)(i)–(vi) card: one closing prices the six romans'},
    'Q3(d)(iv)': {'skip': 'an option of the Q3(d)(i)–(vi) card: one closing prices the six romans'},
    'Q3(d)(v)': {'skip': 'an option of the Q3(d)(i)–(vi) card: one closing prices the six romans'},
    'Q3(d)(vi)': {'skip': 'an option of the Q3(d)(i)–(vi) card: one closing prices the six romans'},
    # Figure 4 is a photograph of a car's door mirror that the ask does not need.
    'Q3(e)': {'picture': False},
    # "4×3": the formulas, the substitution and the working are stacked fractions whose digits the text layer reverses
    # ("5.1" for 1.5): the first line is a row, the rest shown.
    'Q3(f)(i)': {'rows': [('pt', 0, 3),
                          ('ask', 3, {'note': 'The scheme\'s second line, shown below, is priced …3.'}),
                          ('ask', 3, {'note': 'The scheme\'s third line, shown below, is priced …3.'}),
                          ('ask', 3, {'note': 'The scheme\'s last line, shown below, is priced …3. It adds "[no unit '
                                              'or incorrect unit (–1)]" and "[if mirror treated as concave (v = 1.62 '
                                              'm) max... 9]".'})],
                 'picture': False,
                 'solution': {'page': 9, 'rect': (52, 221, 545, 381),
                              'alt': 'The marking scheme\'s working: 1 over f = 1 over u + 1 over v / –1 over f = 1 over u '
                                     '+ 1 over v, …3; –1 over 1.5 = 1 over 21 + 1 over v, …3; 1 over v = –1 over 1.5 – 1 '
                                     'over 21, …3; v = (–) 7 over 5 = (–)1.4 m, …3.'}},
    'Q3(f)(ii)': {'rows': [('ask', 3, {'note': 'The scheme\'s formula, shown below, is priced …3.'}),
                           ('ask', 3, {'note': 'The scheme\'s working, shown below, is priced …3.'})],
                  'picture': False,
                  'solution': {'page': 9, 'rect': (52, 413, 545, 480),
                               'alt': 'The marking scheme\'s answer: m = v over u, …3; (m) = 1.4 over 21 = 1 over 15 = '
                                      '0.06667 / (m) = 1.62 over 21 = 0.077, …3.'}},

    # ---------------------------------------------------------------- Q4
    # The assumptions "any two…2×3", the ideal gas "2×3", the real gas "any two…2×3" and the demonstration "6, 3"
    # ("first correct point …6, second correct point…3"): a card each.
    'Q4(a)': {'split': [
        {'question': 'State two of the assumptions of the kinetic theory of gases.',
         'rows': [('any', [[0, 1, 2, 3]], 2, [3, 3], {'sep': ','})]},
        {'question': 'Define the ideal gas.', 'rows': [('pt', 5, 3), ('pt', 6, 3, {'note': 0})]},
        {'question': 'State two ways in which the behaviour of a real gas differs from the behaviour of the ideal gas.',
         'rows': [('any', [[7, 8, 9, 10]], 2, [3, 3], {'sep': ','})]},
        {'question': 'Describe how you would demonstrate Brownian motion.',
         'rows': [('any', [12, 13, [14, 15]], 2, [6, 3], {'sep': '§', 'note': 0})]}],
        'picture': False},
    # The graph "3×3" (the scheme's two sketches, their labels read as line 0, shown) and absolute zero "2×3".
    'Q4(b)': {'split': [
        {'question': 'Sketch a labelled graph to show the relationship established by Charles.',
         'rows': [('crit', 1, 3), ('crit', 2, 3), ('crit', [3, 4], 3)],
         'solution': {'page': 10, 'rect': (52, 522, 545, 645),
                      'alt': 'The marking scheme\'s two sketches: volume against temperature (°C), a straight line '
                             'rising and crossing the volume axis above the origin; volume against temperature (K), a '
                             'straight line rising from the origin.'}},
        {'question': 'How is the concept of absolute zero of temperature related to Charles’ law?',
         'rows': [('pt', 5, 3), ('pt', 6, 3, {'note': 0})]}],
        'picture': False},
    # The night temperature "3×3" (its first two lines are fractions the text layer drops: shown), the moles "3×3" and
    # the pressure "2×3" (two routes, "or" between them; the second's ratios are stacked fractions: shown).
    'Q4(c)': {'split': [
        {'stem': _Q4C, 'question': _Q4C_ASK,
         'rows': [('ask', 3, {'note': 'The scheme\'s first line, shown below, is priced …3.'}),
                  ('ask', 3, {'note': 'The scheme\'s second line, shown below, is priced …3.'}),
                  ('pt', 2, 3, {'note': 0})],
         'solution': {'page': 11, 'rect': (52, 206, 545, 312),
                      'alt': 'The marking scheme\'s working: V1 over T1 = V2 over T2, …3; 4.2 over 298 = 3.9 over T2, '
                             '…3; T2 = 258.14 K or –14.86 °C, …3.'}},
        {'stem': _Q4C + [_Q4C_ASK], 'question': 'Calculate the number of moles of hydrogen gas in the balloon.',
         'rows': [('pt', 3, 3), ('pt', 4, 3), ('pt', 5, 3, {'note': 1})],
         'note': 'The scheme adds "[no substitution for R (–3)]".'},
        {'stem': _Q4C + [_Q4C_ASK, 'Calculate the number of moles of hydrogen gas in the balloon.',
                         'When the balloon was released it ascended, expanding as it rose, to a height of about 30 km '
                         'where it had a volume of 464 m3. The temperature reading transmitted at this height was 230.7 '
                         'K.'],
         'question': 'Calculate the pressure of the atmosphere at this height.',
         'rows': [('pt', [6, 7], 3), ('pt', 8, 3, {'note': 3})],
         'note': 'The scheme adds "[no substitution for R (–3)]", and accepts the second route shown below, after "or", '
                 '…3 and …3.',
         'solution': {'page': 11, 'rect': (52, 556, 545, 638),
                      'alt': 'The marking scheme\'s second route: or P1V1 over T1 = P2V2 over T2 / 1 × 10⁵ × 4.2 over '
                             '278 = P2 × 464 over 230.7 / 1 × 10⁵ × 3.9 over 258.14 = P2 × 464 over 230.7, …3; P2 = '
                             '751.15 N m⁻², …3.'}}],
        'picture': False},

    # ---------------------------------------------------------------- Q5
    # Ohm's law "2×3" (three wordings, "//" between them), resistance "2×3" (two wordings; the second's ratio is a
    # slanted fraction the text layer drops: shown) and the ampere "3×3": a card each.
    'Q5(a)': {'split': [
        {'question': 'State Ohm’s law.',
         'rows': [('pt', 0, 3, {'piece': 1, 'route': 'A'}), ('pt', [1, 2], 3, {'piece': 1, 'route': 'A'}),
                  ('pt', 0, 3, {'piece': 2, 'route': 'B'}), ('pt', [1, 2], 3, {'piece': 2, 'route': 'B'}),
                  ('pt', 0, 3, {'piece': 3, 'route': 'C'}), ('pt', [1, 2], 3, {'piece': 3, 'route': 'C', 'note': 0})]},
        {'question': 'Define resistance.',
         'rows': [('pt', 3, 3, {'piece': 1}), ('pt', 4, 3, {'piece': 1, 'note': 1})],
         'note': 'The scheme also accepts the ratio written as a fraction, with the symbols explained, shown below.',
         'solution': {'page': 12, 'rect': (52, 162, 545, 191),
                      'alt': 'The marking scheme\'s answer: ratio of potential difference // V over I, …3; to current '
                             '(through a conductor) // explain symbols, …3.'}},
        {'question': 'Define the ampere, the unit of electrical current.',
         'rows': [('pt', 5, 3), ('pt', 6, 3), ('pt', 7, 3, {'note': 2})]}]},
    # The diagram "3×3" and the graph "5×3": a card each.
    'Q5(b)': {'split': [
        {'question': 'Draw a labelled diagram of an apparatus that could have been used.',
         'rows': [('crit', 0, 3), ('crit', 1, 3), ('crit', 2, 3, {'note': 0})],
         'note': 'The scheme adds "[accept A for ammeter as a label]".'},
        {'stem': ['A student measured the temperature rise ∆θ of a fixed mass of water in a certain time for a number '
                  'of different currents I, using a heating coil immersed in the water.',
                  'The following data were recorded.'],
         'question': 'Use the data to draw a suitable graph to show the relationship between the rise in temperature of '
                     'the water and the current.',
         'rows': [('crit', 4, 3), ('crit', 5, 3), ('crit', 6, 3), ('crit', 7, 3), ('crit', 8, 3, {'note': 3})],
         'note': 'The scheme adds "[allow maximum 9 for ∆θ and I as follows: 3 marks for axes labelled ∆θ and I or '
                 'temperature change and current, 3 for units °C (or K) and A, 3 for six points plotted accurately]".',
         'qfigure': _Q5TABLE}],
        'picture': False},
    # The current "2×3", the resistance "2×3", the half-power rise "3" (two answers, "or" between them, "…3" each) and
    # the effects "5, 1" ("first correct gets 5 marks, second 1 mark"): a card each.
    'Q5(c)': {'split': [
        {'question': 'Calculate the current in the heating coil of an 8.5 kW electric shower that is connected to the '
                     'mains supply of 230 V when it is used at full power.',
         'rows': [('pt', 0, 3), ('pt', 1, 3, {'note': 0})], 'note': 'The scheme adds "[any incorrect multiple of '
                                                                   '36.96(–1)]".'},
        {'stem': ['Calculate the current in the heating coil of an 8.5 kW electric shower that is connected to the mains '
                  'supply of 230 V when it is used at full power.'],
         'question': 'Hence calculate the resistance of the heating coil.',
         'rows': [('pt', 2, 3), ('pt', 3, 3)]},
        {'stem': ['The temperature rise of the water when the shower is operating at full power is 30 ºC.'],
         'question': 'Deduce the temperature rise, assuming the same flow rate of water, when the shower is used at half '
                     'power.',
         'rows': [('pt', 4, 3, {'route': 'A'}), ('pt', 5, 3, {'route': 'B'})], 'topic': P + '6-12'},
        {'question': 'State two effects of an electric current, other than heating.',
         'rows': [('any', [6, 7], 2, [5, 1])], 'topic': P + '6-12'}],
        'picture': False},

    # ---------------------------------------------------------------- Q6
    # Weight "3", the apple "3", the experiment "6, 3, 3, 3" ("first correct …6, then 3×3" over its five points, each
    # a line with the three methods, "//" between them; the pendulum's formula is a stacked fraction: shown), the law
    # "2×3" and the force "2×3" (its first line stacked fractions: shown): a card each.
    'Q6(a)': {'split': [
        {'question': 'Define weight.', 'rows': [('pt', 0, 3, {'note': 0})]},
        {'question': 'What is the weight of a 0.2 kg apple?', 'rows': [('pt', 1, 3, {'note': 1})]},
        {'question': 'Describe a laboratory experiment to measure the acceleration due to gravity, g.',
         'rows': [('any', [2, 3, 4, 5, [6, 7]], 4, [6, 3, 3, 3],
                   {'sep': '§', 'note': 'Each option is one point, its three methods "//" between them; the scheme '
                                        'closes them "[first correct …6, then 3×3]". Its formulas are shown below.'})],
         'solution': {'page': 14, 'rect': (52, 284, 545, 344),
                      'alt': 'The marking scheme\'s last point: use formula T = 2π √(l over g) / find slope from graph of '
                             'l versus T² // use formula s = ½gt² / find slope from graph of s versus t² // v² = u² + '
                             '2gs.'}},
        {'question': 'State Newton’s law of universal gravitation.',
         'rows': [('pt', 9, 3), ('pt', 10, 3, {'note': 2})],
         'note': 'The scheme also accepts the law written as formulas after "or", shown below, …3, with "terms explained '
                 '..3".',
         'solution': {'page': 14, 'rect': (52, 440, 545, 506),
                      'alt': 'The marking scheme\'s second way: or F ∝ m1m2 over d² / F = Gm1m2 over d², …3; terms '
                             'explained, ..3; [square omitted (–3)][sum instead of product of masses (–3)][omit to '
                             'explain F, G, m1, m2, d (–1) each].'}},
        {'question': 'Calculate the gravitational force between the 0.2 kg apple and the earth. The mass of the earth is '
                     '6.0 × 1024 kg and its radius is 6.4 × 106 m.',
         'rows': [('ask', 3, {'note': 'The scheme\'s first line, shown below, is priced …3.'}),
                  ('pt', 17, 3, {'note': 4})],
         'solution': {'page': 14, 'rect': (52, 544, 545, 579),
                      'alt': 'The marking scheme\'s first line: (F =) Gm1m2 over d² = 6.67 × 10⁻¹¹ × 0.2 × 6.0 × 10²⁴ '
                             'over (6.4 × 10⁶)² / (F) = mg = 0.2 × 9.8, …3.'}}],
        'picture': False},
    # The scheme prints "Define (i) critical angle" (its (i)) and "(ii) total internal reflection" (its (ii)) before
    # the paper's second run, "Calculate (i) ... (ii) ... (iii) ...", and reads each pair of romans into one unit. The
    # definitions, printed inside one sentence before the second run, "2×3" each, are the letter's ('at'); the
    # calculations are the census's (i)-(iii). The calculations' working is stacked fractions: shown.
    'Q6(b)(i)': {'split': [
        {'stem': [], 'question': 'Define (i) critical angle,', 'rows': [('pt', 0, 3), ('pt', 1, 3)], 'at': 'Q6(b)'},
        {'stem': _Q6B + ['Calculate'], 'question': 'the refractive index of the glass', 'topic': P + '5-2',
         'rows': [('pt', 2, 3, {'piece': 3, 'sep': ' = ', 'note': _WHOLE})],
         'qfigure': _FIG6,
         'solution': {'page': 15, 'rect': (52, 305, 545, 333),
                      'alt': 'The marking scheme\'s answer: n = sin i over sin r = sin 37 over sin 24 = 1.48, …3.'}}],
        'picture': False},
    'Q6(b)(ii)': {'split': [
        {'stem': ['Define'], 'question': 'total internal reflection.',
         'rows': [('pt', [0, 1], 3), ('pt', 2, 3, {'note': 0})],
         'note': 'The scheme adds "[diagram maximum …3]".', 'at': 'Q6(b)'},
        {'stem': _Q6B + ['Calculate'], 'question': 'the critical angle for the glass',
         'rows': [('ask', 3, {'note': 'The scheme\'s first line, shown below, is priced …3.'}),
                  ('pt', 6, 3), ('pt', 7, 3)],
         'solution': {'page': 15, 'rect': (52, 363, 545, 429),
                      'alt': 'The marking scheme\'s working: n = 1 over sin c / sin c = 1 over n = 1 over 1.48, …3; sin '
                             'c = 0.6757, …3; c = 42.51°, …3.'}}],
        'picture': False},
    # (iii) "2×3", then the pathway of ray B "3", printed after (iii) before the paper's (21): a card at the letter.
    'Q6(b)(iii)': {'split': [
        {'stem': _Q6B + ['Calculate'], 'question': 'the speed of light in the glass.', 'topic': P + '5-2',
         'rows': [('ask', 3, {'note': 'The scheme\'s first line, shown below, is priced …3.'}),
                  ('pt', 3, 3, {'note': 0})],
         'solution': {'page': 15, 'rect': (52, 457, 545, 514),
                      'alt': 'The marking scheme\'s working: n = c1 over c2 / 3 × 10⁸ over c2 = 1.48, …3; c2 = 2 × 10⁸ '
                             'm s⁻¹, …3.'}},
        {'stem': _Q6B, 'question': 'Copy the diagram into your answerbook and complete the pathway followed by ray B showing clearly '
                     'where ray B emerges from the glass block.',
         'rows': [('pt', 4, 3)], 'at': 'Q6(b)', 'qfigure': _FIG6}],
        'picture': False},
    # Capacitance "2×3" (two wordings; the second's ratio is a slanted fraction the text layer drops: shown), the
    # experiment "3×3", the charge "2×3", the field "2×3" (drawn: shown) and the explanation "2×3" (three wordings,
    # "//" between them): a card each.
    'Q6(c)': {'split': [
        {'question': 'Define capacitance.', 'rows': [('pt', 0, 3, {'piece': 1}), ('pt', 1, 3, {'piece': 1, 'note': 0})],
         'note': 'The scheme also accepts the ratio written as a fraction, with the symbols explained, shown below.',
         'solution': {'page': 16, 'rect': (52, 95, 545, 126),
                      'alt': 'The marking scheme\'s answer: ratio of charge // Q over V, …3; to potential // explain '
                             'symbols, …3.'}},
        {'question': 'Describe an experiment to show how the capacitance of a parallel-plate capacitor depends on the '
                     'common area of the plates.',
         'rows': [('pt', 2, 3), ('pt', 3, 3), ('pt', [4, 5], 3)]},
        {'stem': ['The switch in the circuit shown in Figure 7 was initially in position B. The switch was moved from '
                  'position B to position A, connecting the 9 μF parallel-plate capacitor to the 12 V battery.'],
         'question': 'What charge was stored in the capacitor?',
         'rows': [('pt', 6, 3, {'piece': 2, 'sep': '/', 'note': _WHOLE}), ('pt', 7, 3, {'note': 1})],
         'qfigure': _FIG7,
         'solution': {'page': 16, 'rect': (52, 289, 545, 312),
                      'alt': 'The marking scheme\'s first line: C = Q over V / Q = CV, …3.'}},
        {'question': 'Draw the electric field pattern around a charged capacitor.',
         'rows': [('crit', 8, 3), ('crit', 9, 3)],
         'solution': {'page': 16, 'rect': (198, 394, 307, 606),
                      'alt': 'The marking scheme\'s drawing: two parallel plates, + on the left and – on the right, with '
                             'straight parallel lines running from one to the other, each with an arrow pointing from '
                             'the + plate to the – plate, the lines at the ends bowing outward.'}},
        {'stem': ['The switch in the circuit shown in Figure 7 was initially in position B. The switch was moved from '
                  'position B to position A, connecting the 9 μF parallel-plate capacitor to the 12 V battery.'],
         'question': 'When the switch was then moved to position C, the bulb glowed briefly. Explain.',
         'rows': [('pt', 10, 3, {'piece': 1, 'route': 'A'}), ('pt', 11, 3, {'piece': 1, 'route': 'A'}),
                  ('pt', 10, 3, {'piece': 2, 'route': 'B'}), ('pt', 11, 3, {'piece': 2, 'route': 'B'}),
                  ('pt', 10, 3, {'piece': 3, 'route': 'C'}), ('pt', 11, 3, {'piece': 3, 'route': 'C'})],
         'qfigure': _FIG7}],
        'picture': False},
    # The distinction "2×3" and "6", the energy "5×3" (line 3 is a nuclide's number from the scheme's reprint of the
    # reaction), the advantage "any one...3" and the example "3": a card each.
    'Q6(d)': {'split': [
        {'question': 'Distinguish between nuclear fusion reactions and nuclear fission reactions.',
         'rows': [('pt', 0, 3), ('pt', 1, 3), ('pt', 2, 6, {'note': 0})],
         'note': 'The scheme adds "[if ‘two omitted in definition of fusion (–1)]".'},
        {'stem': ['The following fusion reaction occurs in the sun.'],
         'question': 'Using the relevant data listed on page 83 of the Formulae and Tables booklet, calculate the energy '
                     'released by this reaction when one helium–3 nucleus is produced.',
         'rows': [('pt', 4, 3), ('pt', 5, 3), ('pt', 6, 3), ('pt', 7, 3), ('pt', 8, 3)], 'qfigure': _FUSION},
        {'stem': ['Controlled nuclear fusion has not yet been achieved.'],
         'question': 'Give one potential advantage that nuclear fusion would have over nuclear fission for energy '
                     'production.',
         'rows': [('any', [[9, 10]], 1, [3], {'sep': ','})]},
        {'question': 'Give an example of an uncontrolled nuclear fusion reaction that has already been developed on '
                     'earth.', 'rows': [('pt', 12, 3)]}],
        'picture': False},

    # ---------------------------------------------------------------- Q7
    # (i) and (ii), printed inside one sentence, priced by one closing "first correct…5, second correct…1": one card.
    'Q7(a)': {'split': [
        {'question': 'Identify the metal associated with (i) a yellow colour, (ii) a lilac colour, when metal salts are '
                     'heated strongly in a Bunsen flame.',
         'rows': [('any', [{'unit': 'Q7(a)(i)', 'line': 0}, {'unit': 'Q7(a)(ii)', 'line': 0}], 2, [5, 1],
                   {'note': 'The scheme adds "[reversed …3]".'})]}]},
    'Q7(a)(i)': {'skip': 'an option of Q7(a)\'s card: one closing prices (i) and (ii)'},
    'Q7(a)(ii)': {'skip': 'an option of Q7(a)\'s card: one closing prices (i) and (ii)'},
    'Q7(b)': {'rows': [('pt', 0, 3, {'piece': 1, 'route': 'A'}), ('pt', 1, 3, {'piece': 1, 'route': 'A'}),
                       ('pt', 0, 3, {'piece': 2, 'route': 'B'}), ('pt', 1, 3, {'piece': 2, 'route': 'B'})]},
    # The closing "5, 1" is printed beside (i)'s line, the romans' words in one sentence: the card is the letter's.
    'Q7(c)(i)': {'split': [
        {'question': 'What information about an electron in an atom is given by (i) the principal quantum number, (ii) '
                     'the fourth quantum number?',
         'rows': [('any', [0, {'unit': 'Q7(c)(ii)', 'line': 0}], 2, [5, 1])], 'at': 'Q7(c)'}]},
    'Q7(c)(ii)': {'skip': 'an option of Q7(c)\'s card: one closing prices (i) and (ii)'},
    'Q7(d)': {'split': [
        {'question': 'Give a reason why (i) the first ionisation energy values show a general increase, (ii) atomic radii '
                     'decrease, across the periods in the periodic table of the elements.',
         'rows': [('any', [{'unit': 'Q7(d)(i)', 'line': 0}, {'unit': 'Q7(d)(ii)', 'line': 0}], 2, [5, 1])]}],
        'picture': False},
    'Q7(d)(i)': {'skip': 'an option of Q7(d)\'s card: one closing prices (i) and (ii)'},
    'Q7(d)(ii)': {'skip': 'an option of Q7(d)\'s card: one closing prices (i) and (ii)'},
    'Q7(f)': {'rows': [('any', [0, 1], 2, [5, 1])], 'picture': False},
    # Line 0 is the reprint's data, read with the tariff "2×3"; Figure 8 is a photograph the ask does not need.
    'Q7(g)': {'rows': [('pt', 1, 3), ('pt', 2, 3)], 'picture': False},
    'Q7(h)': {'rows': [('pt', 0, 3, {'piece': 1, 'route': 'A'}), ('pt', 1, 3, {'piece': 1, 'route': 'A'}),
                       ('pt', 0, 3, {'piece': 2, 'route': 'B'}), ('pt', 1, 3, {'piece': 2, 'route': 'B'})],
              'note': 'The scheme adds "[charge on atom/ion...3]", "[number of bonds formed...5]", "[gives, takes or '
                      'shares omitted (–1)]" and "[to achieve noble gas configuration or full outer shell when bonding '
                      '(–1)]".'},
    # "2×3", (i) and (ii) …3 each, printed inside one sentence: a card per roman. The scheme sets each answer in bold
    # after the roman, read as the roman's reprint: (i)'s is the row; (ii)'s loses its charge in the text layer, shown.
    # The lift loses H2PO4's charge: the paper's line is shown.
    'Q7(i)(i)': {'stem': [], 'question': 'Identify (i) the conjugate acid of H2PO4', 'rows': [('rp', 0, 3)], 'picture': False,
                 'qfigure': _Q7I},
    'Q7(i)(ii)': {'stem': ['Identify'], 'question': 'the conjugate base of HF.',
                  'rows': [('ask', 3, {'note': 'The scheme\'s answer, shown below, is priced …3. It adds "[charge '
                                               'incorrect or no charge (–1)]".'})],
                  'picture': False, 'qfigure': _Q7I,
                  'solution': {'page': 19, 'rect': (52, 85, 545, 100),
                               'alt': 'The marking scheme\'s answer to (ii): F⁻, …3.'}},
    'Q7(j)': {'split': [
        {'question': 'Give an example of (i) a basic oxide, (ii) an amphoteric oxide.',
         'rows': [('any', [{'unit': 'Q7(j)(i)', 'line': 0}, {'unit': 'Q7(j)(ii)', 'line': 0}], 2, [5, 1])]}]},
    'Q7(j)(i)': {'skip': 'an option of Q7(j)\'s card: one closing prices (i) and (ii)'},
    'Q7(j)(ii)': {'skip': 'an option of Q7(j)\'s card: one closing prices (i) and (ii)'},
    'Q7(l)': {'picture': False, 'qfigure': _FIG9},
    # The structure "6" is drawn (lines 0 to 3 are its atoms): shown with its notes.
    'Q7(o)': {'rows': [('ask', 6, {'note': 'The scheme draws the structure, shown below with its notes, and prices it '
                                           '…6.'})],
              'solution': {'page': 19, 'rect': (52, 470, 545, 596),
                           'alt': 'The marking scheme\'s structure of methyl ethanoate: H–C(H)(H)–C(=O)–O–C(H)(H)–H, every '
                                  'atom drawn; its notes: [CH3COOCH3 …3] [hydrogen atoms need not be explicitly shown but '
                                  'carbon atoms must].'}},

    # ---------------------------------------------------------------- Q8
    # The diagram "4×3" (drawn; lines 0 to 2 are its symbols: shown) and the arrangement "3×3": a card each. Figure 10
    # is a photograph of salt crystals.
    'Q8(a)': {'split': [
        {'stem': ['Figure 10 shows crystals of table salt, or sodium chloride, which is an ionic compound.'],
         'question': 'Draw a dot and cross diagram to show how a sodium atom and a chlorine atom react to form sodium '
                     'chloride.',
         'rows': [('crit', 3, 3), ('crit', 4, 3), ('crit', 5, 3), ('crit', 6, 3)],
         'solution': {'page': 20, 'rect': (52, 138, 330, 175.5),
                      'alt': 'The marking scheme\'s diagram: a sodium atom with one outer electron (a cross) and a '
                             'chlorine atom with seven outer electrons (dots), an arrow, then a chloride ion in brackets '
                             'with eight outer electrons, the cross among them, and a minus charge, beside a sodium ion '
                             'in brackets with a plus charge.'}},
        {'question': 'Describe the arrangement of ions within a crystal of sodium chloride.',
         'rows': [('pt', 7, 3), ('pt', 8, 3), ('pt', 9, 3, {'note': 0})],
         'note': 'The scheme adds "[one sodium...(–3)]".'}],
        'picture': False},
    # Bonding "6", shape "3", angle "3", the bond in ice "3" and its formation "2×3": a card each. Figure 11 is a
    # photograph of an ice cube.
    'Q8(b)': {'split': [
        {'question': 'Use electronegativity values to predict the type of bonding that occurs in a water molecule.',
         'rows': [('pt', 0, 6, {'note': 0})]},
        {'question': 'Use electron pair repulsion theory to predict the shape of the water molecule.',
         'rows': [('pt', 1, 3)]},
        {'question': 'State the bond angle in the water molecule.', 'rows': [('pt', 2, 3)]},
        {'question': 'Name the type of bonding that holds water molecules together in ice and that is broken when ice '
                     'melts as shown in Figure 11.', 'rows': [('pt', 3, 3)]},
        {'stem': ['Name the type of bonding that holds water molecules together in ice and that is broken when ice melts '
                  'as shown in Figure 11.'],
         'question': 'Explain how this type of bond between water molecules is formed.',
         'rows': [('pt', [4, 5], 3), ('pt', 6, 3, {'note': 1})]}],
        'picture': False},
    'Q8(c)(i)': {'picture': False}, 'Q8(c)(ii)': {'picture': False},
    # Category "3", particles "3" and hardness "2×3" (two wordings, "//" between them): a card each.
    'Q8(d)': {'split': [
        {'question': 'Name the category of crystal to which diamond belongs.', 'rows': [('pt', 0, 3)]},
        {'question': 'What particles occupy the lattice points in a diamond?', 'rows': [('pt', 1, 3)]},
        {'question': 'Explain the hardness of diamond.',
         'rows': [('pt', 2, 3, {'piece': 1, 'route': 'A'}), ('pt', 3, 3, {'piece': 1, 'route': 'A'}),
                  ('pt', 2, 3, {'piece': 2, 'route': 'B'}), ('pt', 3, 3, {'piece': 2, 'route': 'B'})]}],
        'picture': False},

    # ---------------------------------------------------------------- Q9
    # Definition "3", strong and weak "2×3" and an example "any correct example …3": a card each.
    'Q9(a)': {'split': [
        {'question': 'Define an acid in terms of the Brønsted-Lowry theory.', 'rows': [('pt', 0, 3, {'note': 0})]},
        {'question': 'Distinguish between a strong acid and a weak acid in terms of the Brønsted-Lowry theory.',
         'rows': [('pt', 1, 3, {'note': 1}), ('pt', 2, 3, {'note': 2})]},
        {'question': 'Give an example of a weak acid.', 'rows': [('any', [3], 1, [3], {'sep': ','})]}]},
    'Q9(b)(ii)': {'stem': ['Calculate the pH of a solution of']},
    # The indicator "3", its justification "3" and the colour change "2×3": a card each.
    'Q9(c)': {'split': [
        {'stem': _Q9, 'question': 'Name one indicator suitable for both of these titrations.', 'rows': [('pt', 0, 3)]},
        {'stem': _Q9 + ['Name one indicator suitable for both of these titrations.'],
         'question': 'Justify your choice of indicator.', 'rows': [('pt', [1, 2], 3)]},
        {'stem': _Q9 + ['Name one indicator suitable for both of these titrations.'],
         'question': 'State the colour change observed at the end point.',
         'rows': [('pt', 3, 3), ('pt', 4, 3, {'note': 0})]}],
        'picture': False},
    # "any four …4×3".
    'Q9(d)': {'rows': [('any', [0, 1, 2, 3, 4, 5, 6, 7, 8], 4, [3, 3, 3, 3])]},

    # "6×3" beside the test for HCl or H2SO4 and the concentration in (i) moles and (ii) grams per litre, printed
    # inside one sentence: the test "…3" ×3 (two routes, "or" between them; the formula's first form is a stacked
    # fraction: shown), (i) "…3" and (ii) "…3" ×2. One tariff counts the three asks' six items, so one card on 18 (a
    # count-by-price tariff is laid on cards only one item each). The pH measurement "3", the scheme's "(g)" (LETTERS
    # below), is its own card.
    'Q9(e)': {'split': [
        {'stem': _Q9 + ['One rough and two accurate titrations were carried out and the following volumes of acidic '
                        'solution were recorded: 24.9 cm3, 24.6 cm3 and 24.5 cm3.'],
         'question': 'Determine, by calculation, whether the acid used was HCl or H2SO4. Calculate, correct to three '
                     'significant figures, the concentration of the acid in terms of (i) moles per litre, (ii) grams '
                     'per litre.',
         'rows': [('pt', 0, 3, {'piece': 2, 'sep': ' / ', 'route': 'calculation', 'note': _WHOLE}),
                  ('pt', 2, 3, {'route': 'calculation'}), ('pt', 4, 3, {'route': 'calculation', 'note': 0}),
                  ('pt', [5, 6], 6, {'route': 'volumes', 'note': 1}), ('pt', 7, 3, {'route': 'volumes', 'note': 2}),
                  ('pt', [8, 9], 3), ('pt', 10, 3), ('pt', 11, 3, {'note': 3})],
         'note': 'The scheme prices the test, (i) and (ii) together, "6×3": the test\'s three lines (one route or the '
                 'other), (i)\'s one and (ii)\'s two.',
             'solution': {'page': 23, 'rect': (52, 153, 545, 299),
                          'holes': [(52, 153, 505, 154.2), (510, 153, 540, 156)],
                      'alt': 'The marking scheme\'s working: V1M1 over n1 = V2M2 over n2 / (volume1 × molarity1 × '
                             'proticity2) = (volume2 × molarity2 × proticity1), …3; 25 × 0.05 over 1 = 24.55 × 0.1 over '
                             'n, …3; 25 × 0.05 over 1 = 24.55 × M2 over 2; ⇒ n = 1.96, indicates hydrochloric acid, …3; '
                             '[incorrect acid volume used ......(–1)].'}},
        {'question': 'How could the student measure accurately the pH of the acid to confirm the identity of the acid?',
         'rows': [('pt', 12, 3)]}],
        'picture': False},

    # ---------------------------------------------------------------- Q10
    # The order "6" and the metal found free "3": a card each.
    'Q10(a)': {'split': [
        {'question': 'Arrange the following metals in order of decreasing reactivity according to the electrochemical '
                     'series. silver iron aluminium zinc sodium', 'rows': [('pt', 0, 6, {'note': 0})]},
        {'stem': ['Arrange the following metals in order of decreasing reactivity according to the electrochemical '
                  'series. silver iron aluminium zinc sodium'],
         'question': 'Which of these metals may be found free in nature?', 'rows': [('pt', 1, 3)]}],
        'picture': False},
    # The configurations "2×3" (two wordings, "//" between them), the transition metals "5, 1" and the properties "any
    # two …2×3": a card each.
    'Q10(b)': {'split': [
        {'question': 'What do the electron configurations of the transition metals have in common?',
         'rows': [('pt', 0, 3, {'piece': 1, 'route': 'A'}), ('pt', 1, 3, {'piece': 1, 'route': 'A'}),
                  ('pt', 0, 3, {'piece': 2, 'route': 'B'}), ('pt', 1, 3, {'piece': 2, 'route': 'B'})]},
        {'stem': ['Arrange the following metals in order of decreasing reactivity according to the electrochemical '
                  'series. silver iron aluminium zinc sodium'],
         'question': 'Which of the metals listed above are transition metals?',
         'rows': [('any', [2, 3], 2, [5, 1], {'note': 'The scheme adds "(cancelling applies for 3 or 4 metals)".'})]},
        {'question': 'List two properties that are common to transition metals.',
         'rows': [('any', [5], 2, [3, 3], {'sep': ','})]}],
        'picture': False},
    'Q10(c)': {'split': [
        {'question': 'Explain why iron corrodes more rapidly than aluminium.', 'rows': [('pt', [0, 1], 3)]},
        {'question': 'How does galvanising with zinc protect iron from corrosion?',
         'rows': [('any', [[2, 3, 4]], 1, [9], {'sep': '/ '})]}]},
    # The equation "2×3": "one product correct …3" and "balanced …3".
    'Q10(d)': {'rows': [('pt', 0, 3, {'note': 'The scheme prices this equation "one product correct …3" and "balanced '
                                              '…3".'}), ('crit', 2, 3)]},
    # The observations "any two …2×3" and the reason "3": a card each.
    'Q10(e)': {'split': [
        {'question': 'Give two observations made when a zinc rod and a copper rod are dipped into dilute sulfuric acid '
                     'solution and joined as shown in Figure 13.',
         'rows': [('any', [[0, 1]], 2, [3, 3], {'sep': ','})], 'qfigure': _FIG13},
        {'stem': ['Give two observations made when a zinc rod and a copper rod are dipped into dilute sulfuric acid '
                  'solution and joined as shown in Figure 13.'],
         'question': 'Give a reason for one of these observations.', 'rows': [('pt', [3, 4], 3)], 'qfigure': _FIG13}],
        'picture': False},
    # (i) "3" and (ii) "3", printed inside one sentence: a card per roman; the reducing agents "2×3", printed after
    # them, the letter's. The paper's reactions are shown.
    'Q10(f)': {'split': [
        {'question': 'Define (i) oxidation,', 'rows': [('pt', 0, 3, {'unit': 'Q10(f)(i)'})], 'roman': 'i'},
        {'stem': ['Define'], 'question': 'reduction, in terms of electron transfer.',
         'rows': [('pt', 0, 3, {'unit': 'Q10(f)(ii)', 'note': 0})], 'roman': 'ii'},
        {'question': 'Identify the reducing agent in each of the following reactions that involve silver.',
         'rows': [('pt', 1, 3, {'unit': 'Q10(f)(ii)'}), ('pt', 2, 3, {'unit': 'Q10(f)(ii)'})],
         'qfigure': {'page': 8, 'rect': (100, 365, 262, 404),
                     'alt': 'The paper\'s two reactions: 2Ag + S → Ag2S; 3Ag2S + 2Al → 6Ag + Al2S3.'}}],
        'picture': False},

    # ---------------------------------------------------------------- Q11
    # "any two …2×3"; line 0 opens the answer.
    'Q11(a)': {'rows': [('any', [[1, 2]], 2, [3, 3], {'sep': '/', 'note': 'The scheme opens the answer "(homologous '
                                                                           'series) is a group (of organic compounds) '
                                                                           'with".'})]},
    # The hydrocarbon "2×3" and unsaturation "2×3": a card each.
    'Q11(b)': {'split': [
        {'question': 'What is a hydrocarbon?', 'rows': [('pt', 0, 3), ('pt', 1, 3)]},
        {'question': 'Explain the term unsaturated hydrocarbon.', 'rows': [('pt', 2, 3), ('pt', 3, 3, {'note': 0})]}]},
    # The structure "3" and the series "3": a card each.
    'Q11(c)': {'split': [
        {'question': 'Draw the structure of the ethyne molecule.', 'rows': [('pt', 0, 3)]},
        {'question': 'Name the homologous series to which ethyne belongs.', 'rows': [('pt', 1, 3)]}]},
    # The arrangement and its liquid A and solid B are in Figure 14.
    'Q11(d)': {'picture': False, 'qfigure': _FIG14},
    # Bromine or permanganate, "//" between them, each with its colour: a route each; the decolouring is both routes'.
    'Q11(f)': {'rows': [('pt', 0, 3, {'piece': 1, 'route': 'bromine'}), ('pt', 1, 3, {'piece': 1, 'route': 'bromine'}),
                        ('pt', 0, 3, {'piece': 2, 'route': 'permanganate'}),
                        ('pt', 1, 3, {'piece': 2, 'route': 'permanganate'}), ('pt', 2, 3)]},

    'Q11(g)': {'picture': False},
    # The compounds "9" and the reaction type "3" (the scheme's second "(g)", LETTERS below): a card each.
    'Q11(h)': {'split': [
        {'stem': ['Ethyne gas can be converted into other useful organic compounds including X, Y and Z, as shown in '
                  'Figure 15.'],
         'question': 'Name the compounds X, Y and Z.', 'rows': [('pt', 0, 3), ('pt', 1, 3), ('pt', 2, 3)],
         'qfigure': _FIG15},
        {'stem': ['Ethyne gas can be converted into other useful organic compounds including X, Y and Z, as shown in '
                  'Figure 15.'],
         'question': 'Name the reaction type when ethyne is converted to compound X.', 'rows': [('pt', 3, 3)],
         'qfigure': _FIG15}],
        'picture': False},

    # ---------------------------------------------------------------- Q12
    # The scientist "2", (i) "2×2" and (ii) "2×4", printed inside one sentence (a card per roman), the configuration
    # "2×3" and the orbitals "2": a card each.
    'Q12(a)': {'split': [
        {'question': 'Name the scientist, pictured in Figure 16, who first applied quantum theory to the energy of '
                     'electrons in atoms.', 'rows': [('pt', 0, 2)], 'qfigure': _FIG16},
        {'question': 'Define (i) an atomic energy level,',
         'rows': [('pt', 0, 2, {'unit': 'Q12(a)(i)'}), ('pt', 1, 2, {'unit': 'Q12(a)(i)', 'note': 0})], 'roman': 'i'},
        {'stem': ['Define'], 'question': 'an atomic orbital.',
         'rows': [('pt', 0, 4, {'unit': 'Q12(a)(ii)'}), ('pt', 1, 4, {'unit': 'Q12(a)(ii)'})], 'roman': 'ii'},
        {'question': 'Write the electron configuration (s, p) for a magnesium atom.',
         'rows': [('pt', 2, 3, {'unit': 'Q12(a)(ii)'}), ('pt', 3, 3, {'unit': 'Q12(a)(ii)'})]},
        {'question': 'How many orbitals are occupied by electrons in a magnesium atom in its ground state?',
         'rows': [('pt', 4, 2, {'unit': 'Q12(a)(ii)'})]}],
        'picture': False},
    # The cathode "2", the gas "2", the equation "2×3" ("correct reactants and products …3", "balanced …3"; the
    # scheme's last note holds fractions: shown) and the volume "6×2": a card each.
    'Q12(b)': {'split': [
        {'stem': _Q12B, 'question': 'Which electrode, A or B, is the cathode?', 'rows': [('pt', 0, 2)], 'qfigure': _FIG17},
        {'stem': _Q12B, 'question': 'What gas is collected above the cathode?', 'rows': [('pt', 1, 2, {'note': 0})],
         'qfigure': _FIG17},
        {'stem': _Q12B, 'question': 'Write a balanced equation for the cathode reaction.',
         'rows': [('pt', 2, 3, {'note': 'The scheme prices this equation "correct reactants and products …3" and '
                                        '"balanced …3".'}),
                  ('crit', 4, 3, {'note': 1})],
         'note': 'The scheme\'s last note, shown below, accepts the anode\'s equation where oxygen was given before.',
         'solution': {'page': 27, 'rect': (52, 606, 545, 638),
                      'alt': 'The marking scheme\'s note: [accept H2O → ½O2 + 2H⁺ + 2e⁻ / 2OH⁻ → ½O2 + H2O + 2e⁻ if oxygen '
                             'accepted in previous answer].'}},
        {'stem': _Q12B, 'question': 'A current of 0.60 A was passed through the acidified water for 8 minutes. What volume of gas, '
                     'measured at STP, was produced at the cathode?',
         'rows': [('pt', 7, 2), ('pt', 8, 2), ('pt', 9, 2), ('pt', 10, 2), ('pt', 11, 2), ('pt', 12, 2)]}],
        'picture': False},
    # "6×3" beside (iii) over the three romans, each line …3 (the moles of aluminium is a stacked fraction: shown): one
    # tariff counting the romans' six items, one card for (i)-(iii) on 18 (a count-by-price tariff is laid on cards only
    # one item each). The reason "4", printed after (iii), the letter's.
    'Q12(c)(iii)': {'split': [
        {'question': 'When 10.8 g of aluminium is added to excess dilute sodium hydroxide solution, calculate (i) the '
                     'number of moles of water that react (ii) the mass of sodium aluminate (NaAlO2) produced (iii) the '
                     'number of hydrogen molecules formed.',
         'rows': [('pt', 2, 3, {'note': 'The scheme\'s line for the moles of aluminium, a fraction, is shown below.'}),
                  ('pt', 4, 3), ('pt', 6, 3), ('pt', 7, 3), ('pt', 8, 3), ('pt', 9, 3)],
         'note': 'The scheme prices (i) to (iii) together, "6×3", each line …3.',
         'roman': 'i', 'span': 'iii',
         'solution': {'page': 28, 'rect': (52, 186, 545, 262),
                      'alt': 'The marking scheme\'s working: (Ar) = 27 / 26.98; 10.8 over 27 = 0.4 (moles Al) / 10.8 over '
                             '26.98 = 0.4 (moles of Al), …3; 0.4 moles water, …3.'}},
        {'question': 'Suggest a reason why a sodium hydroxide solution should not be stored in an aluminium container.',
         'rows': [('pt', [10, 11], 4, {'note': 0})], 'at': 'Q12(c)'}],
        'picture': False},
    # Hess's law "2×2", the heat of reaction "4×4" (the paper's reactions shown) and the reason "2": a card each.
    'Q12(d)': {'split': [
        {'question': 'State Hess’s law.', 'rows': [('pt', 0, 2), ('pt', 1, 2)]},
        {'stem': ['Consider the following reactions.'],
         'question': 'Use Hess’s law and the heats of formation above to calculate the heat of reaction for the following '
                     'conversion that occurs in the catalytic converter in a car exhaust system. 2NO (g) + 2CO (g) → 2CO2 (g) + '
                     'N2 (g)',
         'rows': [('pt', 2, 4), ('pt', 3, 4), ('pt', 4, 4), ('pt', 6, 4)], 'qfigure': _Q12D},
        {'question': 'Although CO2 has a significant greenhouse effect, explain why the product gases of this reaction are '
                     'considered environmentally less harmful than the reactant gases.',
         'rows': [('pt', [7, 8], 2)]}],
        'picture': False},
}

# The scheme letters the paper's unlettered last ask of Q9 ("How could the student measure accurately the pH ...?",
# printed after Q9(e)'s (18)) "(g)": it is Q9(e)'s own. It also prints Q11(h) as a second "(g)" (scheme p26, "Name the
# compounds X, Y and Z."): that printing is (h).
LETTERS = {9: {'g': 'e'}, 11: {'g2': 'h'}}

# Topics the automatic filing gets plainly wrong (by the ask's own words).
_TOPICS = {
    'Q2(e)(iii)': '0-3',                                # the force from the hailstone's change of momentum
    'Q3(b)': '5-1', 'Q3(f)(i)': '5-1', 'Q3(f)(ii)': '5-1',   # images in a mirror
    'Q4(c)': '1-3',                                     # Charles' law and the gas equation
    'Q5(b)': '6-12',                                    # the heating effect of a current
    'Q7(a)': '8-0',                                     # flame tests
    'Q7(e)': '8-1', 'Q7(f)': '8-1',                     # metallic bonding; polar molecules
    'Q7(l)': '8-4', 'Q7(n)': '8-4',                     # distillation; the substitution of methane
    'Q8(a)': '8-1', 'Q8(c)(ii)': '8-1',                 # ionic bonding and the sodium chloride lattice
    'Q10(a)': '8-3', 'Q10(c)': '8-3', 'Q10(e)': '8-3',  # the electrochemical series, corrosion, a simple cell
}
for _k, _v in _TOPICS.items():
    if 'split' in LEDGER.get(_k, {}) and isinstance(LEDGER[_k]['split'], list):
        LEDGER[_k]['topic'] = P + _v
    else:
        LEDGER.setdefault(_k, {})['topic'] = P + _v

# Codex final source-formula review — 14 December 2026.
# Inspected Cambria glyphs are mapped only in explicit source regions, so the
# source-unit indexes remain stable. These glyphs have blank ToUnicode values.
_REGION_GLYPHS={'Cambria#20Math':{3023:'V',3117:'1',3021:'T',3118:'2',3404:'=',2872:'4',484:'.',2870:'2',2877:'9',2876:'8',2871:'3',2869:'1',2873:'5',3031:'d',1486:'ϕ',3047:'t',2914:'d',2930:'t',3036:'i',3046:'s',3028:'a',3041:'n',3030:'c',3032:'e',3040:'m'}}
def _region(page,boxes,marks,**opts):
    return ('region',page,boxes,marks,{'glyphs':_REGION_GLYPHS,**opts})
LEDGER['Q1(k)']['rows']=[('pt',0,3,{'piece':1,'route':'words'}),('pt',1,3,{'piece':1,'route':'words','note':0}),_region(5,[(273,69,403,92)],3,route='formula'),('pt',1,3,{'piece':2,'route':'formula'})]
LEDGER['Q2(d)']['rows']=[('any',[[0,1],2,{'page':6,'region':[(52,486,385,502)]},{'page':6,'region':[(52,499,540,532),(52,532,150,547)],'glyphs':_REGION_GLYPHS}],2,[9,3])]
LEDGER['Q2(e)(iv)']['split'][0]['rows'][0]=_region(7,[(52,375,350,405)],2)
_r=LEDGER['Q3(d)']['split'][0]['rows'][0]
_r[1][4]={'unit':'Q3(d)(v)','page':8,'region':[(52,662,300,696)]}
LEDGER['Q3(f)(i)']['rows']=[('pt',0,3),('pt',1,3),('pt',2,3),_region(9,[(52,318,160,355)],3,note='[no unit or incorrect unit (–1)] [if mirror treated as concave (v = 1.62 m) max... 9]')]
LEDGER['Q3(f)(ii)']['rows']=[_region(9,[(52,413,90,448)],3),_region(9,[(52,450,280,483)],3)]
LEDGER['Q4(a)']['split'][3]['rows'][0][-1].pop('note',None)
LEDGER['Q4(c)']['split'][0]['rows']=[_region(11,[(52,206,125,236)],3),_region(11,[(52,248,125,283)],3),('pt',2,3,{'note':0})]
LEDGER['Q4(c)']['split'][0]['note']='The substitution is reproduced as printed in the scheme.'
LEDGER['Q4(c)']['split'][2]['rows']=[('pt',[6,7],3,{'route':'ideal gas'}),('pt',8,3,{'route':'ideal gas','note':3}),_region(11,[(52,570,365,605)],3,route='ratio'),('pt',11,3,{'route':'ratio'})]
LEDGER['Q4(c)']['split'][2]['solution']['alt']='The scheme’s alternative working and result, including its printed ratio substitutions.'
_pressure_context=_Q4C_ASK.split('use Charles')[0].strip()
LEDGER['Q4(c)']['split'][1]['stem']=_Q4C+[_pressure_context]
LEDGER['Q4(c)']['split'][2]['stem']=_Q4C+[_pressure_context,LEDGER['Q4(c)']['split'][2]['stem'][-1]]
_REGION_GLYPHS['Cambria#20Math'].update({1848:'V',1835:'I',3415:'/',1843:'Q'})
LEDGER['Q5(a)']['split'][1]['rows']=[('pt',3,3,{'piece':1,'route':'words'}),('pt',4,3,{'piece':1,'route':'words','note':1}),_region(12,[(190,159,208,184)],3,route='formula'),('pt',4,3,{'piece':2,'route':'formula'})]
LEDGER['Q5(b)']['split'][0]['stem']=[LEDGER['Q5(b)']['split'][1]['stem'][0]]
LEDGER['Q6(a)']['split'][2]['rows']=[('any',[2,3,4,5,{'page':14,'region':[(52,284,540,319),(52,316,215,334)]}],4,[6,3,3,3])]
LEDGER['Q6(a)']['split'][3]['rows']=[('pt',9,3,{'route':'words'}),('pt',10,3,{'route':'words','note':2}),_region(14,[(52,447,175,482)],3,route='formula'),('pt',14,3,{'route':'formula','note':3})]
LEDGER['Q6(a)']['split'][4]['rows'][0]=_region(14,[(52,544,385,576)],3)
LEDGER['Q6(b)(ii)']['split'][1]['rows'][0]=_region(15,[(52,363,183,398)],3)
LEDGER['Q6(b)(ii)']['split'][1]['qfigure']=_FIG6
LEDGER['Q6(b)(iii)']['split'][0]['rows'][0]=_region(15,[(52,459,165,496)],3)
LEDGER['Q6(b)(iii)']['split'][0]['qfigure']=_FIG6
LEDGER['Q6(c)']['split'][0]['rows']=[('pt',0,3,{'piece':1,'route':'words'}),('pt',1,3,{'piece':1,'route':'words','note':0}),_region(16,[(131,94,153,117)],3,route='formula'),('pt',1,3,{'piece':2,'route':'formula'})]
LEDGER['Q7(i)(ii)']['rows']=[_region(19,[(83,86,98,101)],3,note='[charge incorrect or no charge (–1)]')]
LEDGER['Q7(i)(ii)'].pop('qfigure',None)
LEDGER['Q7(i)(i)']['qfigure']=dict(page=6,rect=(84,484,266,508),prompt=True,alt='The paper asks to identify the conjugate acid of H₂PO₄⁻.')
_c=LEDGER['Q9(c)']['split']
_c[0]['question']+=' '+_c[1]['question']
_c[0]['rows']+=_c[1]['rows']
del _c[1]
LEDGER['Q9(d)']['stem']=_Q9
LEDGER['Q9(e)']['split'][1]['stem']=_Q9
LEDGER['Q11(d)']['rows']=[('pt',0,3),('pt',1,3),('pt',2,3,{'note':0}),_region(26,[(124,431,165,448)],3)]
LEDGER['Q4(b)']['split'][0]['stem']=['In 1787 Jacques Charles investigated the relationship between the volume and the temperature of a fixed mass of gas at constant pressure.']
LEDGER['Q2(e)(iv)']['split'][0]['stem']=['Take the acceleration due to gravity, g = 9.8 m s⁻².', 'Calculate']
LEDGER['Q12(d)']['split'][2]['stem']=['2NO ₍g₎ + 2CO ₍g₎ → 2CO₂ (g) + N2 (g₎']

# Own-context review: do not repeat the preceding separately priced instruction.
LEDGER['Q5(c)']['split'][1]['stem']=[LEDGER['Q5(c)']['split'][0]['question'].split('the current in ',1)[1]]
LEDGER['Q8(b)']['split'][4]['stem']=[LEDGER['Q8(b)']['split'][3]['question'].split('the type of ',1)[1].split(' and that is broken',1)[0]]
LEDGER['Q10(e)']['split'][1]['stem']=[LEDGER['Q10(e)']['split'][0]['question'].split('Give two ',1)[1]]

# Scheme p23: the acid-only award crosses the ordinary 6+3 components,
# so the alternative uses the existing published-mark chooser. Calculation
# steps retain their separate prices when joined to meet the six-row cap.
_r=LEDGER['Q9(e)']['split'][0]['rows']
_r[2][-1]['permittedMarks']=[0,2,3]
_r[3:5]=[('crit',[5,6,7],9,{'route':'volumes','permittedMarks':[0,6,9],
    'note':'[correct acid without deduction shown...6] [where error in deduction of acid (–3)] The scheme prices this answer in parts: 6 + 3.'})]
_r[-1][-1]['permittedMarks']=[0,2,3]

"""Physics and Chemistry 2010 Higher Level: the units the scheme's cells do not settle on their own.

Read against the scheme (2010-hl.pdf, 29 pages, marking pages 4 to 28 in the file) and the paper (12 pages), each
region rendered and looked at on 14 December 2026. Every row is a line, or a piece of a line, the scheme prints; every
mark is the scheme's cell. This is an older ("era A") scheme: the reprint is bold with the ask's tariff at the right
margin, and each answer line is priced at its end ("…3").

One card per ask the scheme prices with its own tariff: letters that print several asks, each with its own tariff, are
split ('split'); an ask that only points back ("Justify your answer.") stays with the ask it explains. Romans printed
inside one sentence that the census holds whole are a card per roman where each carries its own tariff ('roman'); where
one closing prices them ("first correct …5, second correct …1") they are one card on the printed total.

Question 2 prints one run of romans, (i) to (viii) (paper page 3): "Define (i) mass, (ii) weight." inside one sentence,
then the question's own asks, then (iii) to (v) and (vi) to (viii) on lines of their own. The scheme (pages 6 and 7)
numbers the second and third groups "(i)", "(ii)", "(iii)" again, so its reader holds three units, each with one roman
of every group: each ask is carded at the paper's roman ('roman'), and the question's own asks at the question ('at').
Questions 5 and 11 print asks of their own before, after or without romans: carded at the question the same way.
"""

P = 'physics-and-chemistry-'

# ---------------------------------------------------------------- paper crops (each opened and looked at)
_Q1O = {'page': 2, 'rect': (85, 741, 400, 765),
        'alt': 'The paper\'s reaction: hydrogen-2 (mass number 2, atomic number 1) + hydrogen-2 → helium-4 (mass number '
               '4, atomic number 2) + energy.'}

_Q4AU = {'page': 4, 'rect': (80, 139, 300, 185),
         'alt': 'The paper\'s sentence for Q4(a): The lower reference point on the Kelvin scale is absolute zero. Explain '
                'the underlined term. The words "absolute zero" are underlined.'}
_Q4TABLE = {'page': 4, 'rect': (110, 313, 488, 355),
            'alt': 'The paper\'s table: P/kPa 101, 150, 175, 200, 225, 250; V/cm³ 20.0, 13.1, 11.2, 10.2, 8.8, 8.0.'}
_FIG8 = {'page': 5, 'rect': (334, 205, 558, 280),
         'holes': [(334, 205, 410, 211), (520, 205, 545, 211), (334, 273, 350, 280)],
         'alt': 'Figure 8: a wave drawn along a horizontal axis, four crests showing. A horizontal double-headed arrow '
                'marked X runs above the wave from over the first crest to over the trough that follows the third '
                'crest. A vertical double-headed arrow marked Y, at the fourth crest, runs from the level of the crest '
                'to the level of the troughs.',
         'labels': [('X', 'the horizontal distance the arrow above the wave marks', True),
                    ('Y', 'the vertical distance the arrow at the fourth crest marks', True)]}
_FIG9 = {'page': 5, 'rect': (405, 286, 548, 424),
         'alt': 'Figure 9: seven straight, parallel, evenly spaced vertical lines, the wavefronts, to the left of a '
                'thick vertical barrier with a small gap at its middle.'}
_FIG10 = {'page': 6, 'rect': (438, 140, 556, 334),
          'alt': 'Figure 10: three flat layers of carbon atoms, one above the other, each layer a sheet of joined '
                 'hexagonal rings; dashed vertical lines run between the layers.'}
_Q7HEQ = {'page': 6, 'rect': (100, 404, 380, 430),
          'alt': 'The paper\'s reaction: HNO3 + H2F2, a reversible arrow, H2NO3+ + HF2–.'}
_FIG11 = {'page': 6, 'rect': (404, 500, 548, 620),
          'alt': 'Figure 11: a ball-and-stick model. A central dark ball is joined to three other dark balls and to one '
                 'small light ball; each of the three outer dark balls carries three small light balls.'}
_FIG12 = {'page': 6, 'rect': (200, 680, 460, 760),
          'alt': 'Figure 12: two structures. On the left, a benzene ring with an OH group attached. On the right, a '
                 'carbon atom double-bonded to an oxygen atom above it, with a CH3 group on each side.'}
_FIG13 = {'page': 7, 'rect': (95, 100, 510, 180),
          'alt': 'Figure 13: the outline of the first four rows of the periodic table, drawn as grey boxes. Some boxes '
                 'carry a number: 1 at the top left, 11 at the left of the third row, 7 in the second row of the '
                 'right-hand block, and 21 to 30 along the fourth row between the left and right blocks.'}

# ---------------------------------------------------------------- lead-ins a card needs, lifted from the paper
_BALL = 'A child threw a ball vertically up into the air. When the ball fell down it struck the ground.'
_BALL2 = 'Ignoring the effect of air resistance, state an energy conversion that occurred:'
_HAND = ('The ball left the child’s hand at a height 1.5 m above the ground and its initial velocity was 7.0 m s–1 '
         'upwards.')
_Q2EXP = 'A student carried out an experiment to measure the acceleration due to gravity, g.'
_Q4A = 'A thermometric property, two reference temperatures and a scale are required to measure temperature.'
_FIG6 = ('Figure 6 shows an apparatus used to verify Boyle’s law. The volume V of the argon gas trapped in the apparatus '
         'was measured at different values of pressure P.')
_Q4DATA = 'The following data were recorded at room temperature.'
_Q4GRAPH = 'Draw a suitable graph on graph paper to show the relationship between the pressure of the gas and its volume.'
_TENNIS = ('A tennis ball of mass 0.06 kg, moving horizontally in an easterly direction at 20.0 m s–1, struck a vertical '
           'wall and bounced back horizontally at a speed of 15.0 m s–1.')
_MEET = 'Explain, in terms of amplitude what happens when two waves travelling in the same direction meet:'
_GAP = ('Plane transverse waves approach a gap in an obstacle as shown in Figure 9. Copy the diagram into your '
        'answerbook and show on it what happens as the waves go through the gap and into the space beyond the '
        'obstacle.')
_PE = ('To demonstrate the photoelectric effect, a freshly cleaned zinc plate was placed on the cap of a negatively '
       'charged gold leaf electroscope and was exposed to different types of electromagnetic radiation.')
_PE2 = 'Radiation of wavelength 3.6 × 10–7 m caused the gold leaf to collapse.'
_CH = '[speed of light, c = 3.0 × 108 m s–1; Planck constant, h = 6.6 × 10–34 J s]'
_PO = ('The radioactive element polonium was discovered in 1898 by Marie Curie. Polonium–209 is its longest-lived '
       'isotope and has a half-life of 103 years. It is an alpha particle emitter.')
_FIG13S = ('Figure 13 shows the layout of the first thirty-six elements on the Periodic Table of the elements. (Refer to '
           'the formulae and tables booklet, p.79.)')
_BOHR = 'Explain the following terms used in Bohr’s model of the hydrogen atom:'
_ORBITALS = 'Sublevels and atomic orbitals are also important structural features of an atom.'
_N7 = 'Give the electron configuration of the element 7 showing the arrangement of the electrons in orbitals.'
_QN = 'Quantum numbers give information about electrons in atoms.'
_PHONE = ('A mobile phone contains a rechargeable 3.7 V battery that supplies direct current to the phone’s electrical '
          'circuits.')
_CHARGER = ('The phone’s battery can be recharged by connecting the phone to a charger plugged into the mains supply. '
            'The charger contains a transformer.')
_TURNS = ('The transformer in the phone charger has 1200 turns in the primary coil and is connected to the 230 V mains '
          'supply.')

LEDGER = {
    # ---------------------------------------------------------------- Q1
    # A sketch: the scheme's two criteria.
    'Q1(j)': {'rows': [('crit', 0, 3), ('crit', 1, 3)]},
    # "2×3": two criteria, the second line printed without its "…3".
    'Q1(m)': {'rows': [('crit', 0, 3),
                       ('crit', 1, 3, {'note': 'The scheme prints no mark at the end of this line; its tariff for (m) is '
                                               '"2×3".'})]},
    # Line 0 is the "2" of the reprint's nuclide. Two wordings, "//" between them, each in two halves: a route each.
    # The paper's reaction is set with raised and lowered numbers: shown.
    'Q1(o)': {'stem': ['The following fusion nuclear reaction takes place in the sun:'],
              'question': 'Explain why a large quantity of energy is produced in this reaction.',
              'rows': [('pt', 1, 3, {'piece': 1, 'route': 'mass'}), ('pt', 2, 3, {'piece': 1, 'route': 'mass'}),
                       ('pt', 1, 3, {'piece': 2, 'route': 'binding energy'}),
                       ('pt', 2, 3, {'piece': 2, 'route': 'binding energy', 'note': 0})],
              'picture': False, 'qfigure': _Q1O},

    # ---------------------------------------------------------------- Q2
    # The scheme's first "(i)"s: mass "3", the rising ball "3" (the paper's (iii)) and the time "2×3" (the paper's (vi)).
    'Q2(i)': {'split': [
        {'stem': [], 'question': 'Define (i) mass,', 'rows': [('pt', 0, 3)]},
        {'stem': [_BALL, _BALL2], 'question': 'as the ball was rising through the air', 'roman': 'iii',
         'rows': [('pt', 1, 3, {'note': 0})], 'topic': P + '0-9'},
        {'stem': [_HAND, 'Calculate'], 'question': 'the time taken for the ball to reach its maximum height above the '
                                                   'ground', 'roman': 'vi',
         'rows': [('pt', 2, 3), ('pt', 3, 3, {'note': 1})], 'topic': P + '0-0'}],
        'picture': False},
    # The scheme's "(ii)"s: weight "2×3" (two wordings in halves, "//" between them, or the formula, bold, "…6": its
    # cell is read as a tariff and is no ask's), the falling ball "3" (the paper's (iv)) and the height "2×3" (the
    # paper's (vii)). Between them the question's own asks: the law "2×3" (words in two halves, or the formula "…6"),
    # G and g "5, 1", the diagram "3×3" and the measurements "3×3". The formulas are printed as fractions: shown.
    'Q2(ii)': {'shared': {'…6': 'the cell of the scheme\'s bold "(W =) mg", an answer to (ii), not an ask\'s tariff'},
               'split': [
        {'stem': ['Define'], 'question': 'weight.',
         'rows': [('pt', 0, 3, {'piece': 1, 'route': 'product'}), ('pt', 1, 3, {'piece': 1, 'route': 'product'}),
                  ('pt', 0, 3, {'piece': 2, 'route': 'force'}),                   ('pt', 1, 3, {'piece': 2, 'route': 'force'})],
         'note': 'The scheme also accepts the formula it prints in bold after "or", shown below, for …6, and adds '
                 '"[omit to explain m, g (–1)]".',
         'solution': {'page': 6, 'rect': (55, 143, 530, 222),
                      'alt': 'The marking scheme\'s answer for weight: product of mass // force, …3; and acceleration due '
                             'to gravity // due to gravity, …3; or, in bold, (W =) mg, …6; [omit to explain m, g (–1)].'}},
        {'stem': [], 'question': 'State Newton’s law of universal gravitation.', 'at': 'Q2', 'topic': P + '0-4',
         'rows': [('pt', 3, 3, {'route': 'words'}), ('pt', 4, 3, {'route': 'words'}),
                  ('pt', 6, 6, {'route': 'formula',
                                'note': 'The scheme adds "[omit to explain symbols used F, m, G, r or d (–1)]" and '
                                        '"[W = mg or F = mg …3]".'})],
         'solution': {'page': 6, 'rect': (55, 298, 530, 368),
                      'alt': 'The marking scheme\'s formula: F = G m1m2 over r² / F ∝ m1m2 over r² / F = G m1m2 over d² / '
                             'F ∝ m1m2 over d², …6; [omit to explain symbols used F, m, G, r or d (–1)]; [W = mg or F = '
                             'mg …3].'}},
        {'stem': [], 'at': 'Q2', 'topic': P + '0-4',
         'question': 'What is the relationship between G, the gravitational constant, and g, the acceleration due to '
                     'gravity at the surface of the earth?',
         'rows': [('pt', 7, 5),
                  ('pt', [8, 9], 1, {'note': 'The scheme adds "(can allow same symbols explained above)".'})],
         'solution': {'page': 6, 'rect': (55, 409.1, 530, 479),
                      'alt': 'The marking scheme\'s answer: g = Gm over r² / g = Gm over d², …5; where m is the mass (of '
                             'the earth) and r is the radius (of the earth) or d is distance (from object to earth’s '
                             'centre) (can allow same symbols explained above), …1.'}},
        {'stem': [_Q2EXP], 'question': 'Draw a labelled diagram of a suitable apparatus.', 'at': 'Q2',
         'topic': P + '0-4',
         'rows': [('crit', 11, 3), ('crit', 12, 3), ('crit', 13, 3, {'note': 3})]},
        {'stem': [_Q2EXP], 'at': 'Q2', 'topic': P + '0-4',
         'question': 'State what measurements were made and how a value for g was obtained from these measurements.',
         'rows': [('pt', 14, 3, {'piece': 1, 'sep': ' …'}), ('pt', 15, 3, {'piece': 1, 'sep': ' …'}),
                  ('ask', 3, {'note': 'The scheme\'s last line, shown below, is priced …3.'})],
         'solution': {'page': 6, 'rect': (55, 630, 530, 681),
                      'alt': 'The marking scheme\'s last line: use formula T = 2π times the square root of l over g / '
                             'find slope from graph l versus T² // use formula s = ½gt² / find slope from graph s '
                             'versus t², …3.'}},
        {'stem': [_BALL, _BALL2], 'question': 'as the ball was falling to the ground', 'roman': 'iv',
         'rows': [('pt', 20, 3, {'note': 4})], 'topic': P + '0-9'},
        {'stem': [_HAND, 'Calculate'], 'question': 'the maximum height of the ball above the ground', 'roman': 'vii',
         'rows': [('pt', 21, 3), ('pt', [22, 23], 3, {'note': 5})], 'topic': P + '0-0'}],
        'picture': False},
    # The scheme's "(iii)"s: the ball striking the ground "3" (the paper's (v)) and the kinetic energy "2×3" (the
    # paper's (viii)).
    'Q2(iii)': {'split': [
        {'stem': [_BALL, _BALL2], 'question': 'as the ball struck the ground.', 'roman': 'v',
         'rows': [('pt', 0, 3)], 'topic': P + '0-9'},
        {'stem': [_HAND, 'Calculate'], 'question': 'the maximum kinetic energy of the ball that had a mass of 0.2 kg.',
         'roman': 'viii', 'rows': [('pt', 1, 3), ('pt', 2, 3, {'note': 0})], 'topic': P + '0-9'}],
        'picture': False},

    # ---------------------------------------------------------------- Q3
    # (i) "3" and (ii) "2×3", printed inside one sentence: a card per roman.
    'Q3(a)': {'split': [
        {'question': 'What is meant by (i) reflection of light,', 'rows': [('pt', 0, 3)], 'roman': 'i',
         'topic': P + '5-0'},
        {'stem': ['What is meant by'], 'question': 'refraction of light?',
         'rows': [('pt', 0, 3, {'unit': 'Q3(a)(ii)'}), ('pt', 1, 3, {'unit': 'Q3(a)(ii)'})], 'roman': 'ii',
         'topic': P + '5-2'}]},
    # Ray diagrams: the scheme's criteria, and its own drawing shown.
    'Q3(b)(i)': {'rows': [('crit', 0, 3), ('crit', 1, 6), ('crit', 2, 3)], 'picture': False,
                 'solution': {'page': 8, 'rect': (170, 243, 400, 345),
                              'alt': 'The marking scheme\'s ray diagram: an upright object between a concave mirror and '
                                     'its focus, marked on the axis; one ray from the object\'s tip runs parallel to the '
                                     'axis and reflects through the focus, another strikes the mirror at the axis and '
                                     'reflects below it; dashed lines trace both back behind the mirror to a larger '
                                     'upright image.'}},
    'Q3(b)(ii)': {'picture': False,
                  'solution': {'page': 8, 'rect': (170, 438, 400, 540),
                               'alt': 'The marking scheme\'s ray diagram: an upright object close to a converging lens, '
                                      'inside its focus; one ray from the object\'s tip runs parallel to the axis and '
                                      'bends through the focus marked on the far side, another passes straight through '
                                      'the centre of the lens; dashed lines trace both back to a larger upright image '
                                      'behind the object, on the same side of the lens.'}},
    # Two methods, "//" between them in lines 0 and 2: the scheme's lines as printed. The last line's formula and graph
    # are printed as fractions (lines 4 to 7): shown.
    'Q3(d)': {'rows': [('pt', 0, 3), ('pt', 1, 3), ('pt', 2, 3), ('pt', 3, 3),
                       ('ask', 3, {'note': 'The scheme\'s last line, shown below, is priced …3. It adds "[approximate '
                                           'method …maximum 6]".'})],
              'picture': False,
              'solution': {'page': 8, 'rect': (55, 690, 530, 740),
                           'alt': 'The marking scheme\'s last line: use formula 1/f = 1/v + 1/u / use graph of 1/v versus '
                                  '1/u / where pin and image are equidistant from mirror half this distance is the '
                                  'focal length, …3.'}},
    # The working is printed as fractions: shown. Figure 4 is a photograph of a dentist\'s mirror that no part needs.
    'Q3(e)(i)': {'picture': False,
                 'solution': {'page': 9, 'rect': (55, 94, 530, 176),
                              'alt': 'The marking scheme\'s working: 1/f = 1/v + 1/u / 1/2.4 = 1/v + 1/2.0, …3; 1/2.4 − '
                                     '1/2 = −1/12 ⇒ v = 12 cm, …3; [no unit or incorrect unit (–1)].'}},
    # Line 1 is the "=" of the second fraction, read with its cell; line 2 the rest of it: shown.
    'Q3(e)(ii)': {'rows': [('pt', 0, 3),
                           ('ask', 3, {'note': 'The scheme\'s substitution and answer, shown below, are priced …3.'})],
                  'picture': False,
                  'solution': {'page': 9, 'rect': (55, 198, 530, 262),
                               'alt': 'The marking scheme\'s working: m = v over u, …3; m = 12 over 2 = 6 (or –6), '
                                      '…3.'}},
    # Figure 5 is a photograph of glasses fitted with lenses that the ask does not need.
    'Q3(f)': {'picture': False},

    # ---------------------------------------------------------------- Q4
    # Four asks, "6", "2×3", "2×3" and "6": a card each. The properties are one list, cut at its commas. The underline
    # is seen only on the page: the paper\'s sentence is shown.
    'Q4(a)': {'split': [
        {'stem': [_Q4A], 'question': 'Give an example of a thermometric property.',
         'rows': [('any', [[0, 1, 2]], 1, [6], {'sep': ','})], 'topic': P + '1-1'},
        {'stem': [_Q4A], 'question': 'What are the two reference temperatures used to establish the Celsius scale?',
         'rows': [('pt', 4, 3), ('pt', 5, 3, {'note': 0})], 'topic': P + '1-2'},
        {'stem': ['What are the two reference temperatures used to establish the Celsius scale?'],
         'question': 'Describe how each of these reference temperatures can be achieved in the laboratory.',
         'rows': [('pt', 6, 3), ('pt', 7, 3, {'note': 1})], 'topic': P + '1-2'},
        {'stem': ['The lower reference point on the Kelvin scale is absolute zero.'],
         'question': 'Explain the underlined term.', 'rows': [('pt', [8, 9, 10], 6)], 'qfigure': _Q4AU,
         'topic': P + '1-2'}],
        'picture': False},
    # Five asks, "2×3", "2×3", "4×3", "2×3" and "6, 3, 3": a card each. Boyle\'s law in words, or "or" as a formula,
    # each in two halves: a route each. The graph and the slope need the paper\'s table: shown.
    'Q4(b)': {'split': [
        {'stem': [], 'question': 'State Boyle’s law.',
         'rows': [('pt', 0, 3, {'route': 'words'}), ('pt', 1, 3, {'route': 'words'}),
                  ('pt', 3, 3, {'route': 'formula'}), ('pt', 4, 3, {'route': 'formula', 'note': 0})]},
        {'stem': [], 'question': 'What is an ideal gas?', 'rows': [('pt', 5, 3), ('pt', 6, 3)]},
        {'stem': [_FIG6, _Q4DATA], 'question': _Q4GRAPH,
         'rows': [('crit', 7, 3), ('crit', 8, 3), ('crit', 9, 3), ('crit', 10, 3, {'note': 1})], 'qfigure': _Q4TABLE},
        {'stem': [_Q4GRAPH], 'question': 'Explain how your graph verifies Boyle’s law.',
         'rows': [('pt', 11, 3), ('pt', 12, 3, {'note': 2})]},
        {'stem': [_FIG6, _Q4DATA, '[Universal gas constant, R = 8.3 J K–1 mol–1]'],
         'question': 'Use the slope of your graph to calculate the number of moles of argon gas trapped in the '
                     'apparatus when the room temperature was 290 K.',
         'rows': [('pt', 13, 6), ('pt', 14, 3), ('pt', 15, 3, {'note': 3})], 'qfigure': _Q4TABLE}],
        'picture': False, 'topic': P + '1-3'},

    # ---------------------------------------------------------------- Q5
    # The question\'s first three asks, "3", "2×3" and "2×3": a card each. Ohm\'s law in words or as a formula, "//"
    # between them, each in two halves: a route each.
    'Q5': {'split': [
        {'question': 'Define electric current.', 'rows': [('pt', 0, 3)]},
        {'question': 'Distinguish between direct current and alternating current.',
         'rows': [('pt', 1, 3), ('pt', 2, 3)]},
        {'question': 'State Ohm’s law.', 'topic': P + '6-11',
         'rows': [('pt', 3, 3, {'piece': 1, 'route': 'words'}), ('pt', 4, 3, {'piece': 1, 'route': 'words'}),
                  ('pt', 3, 3, {'piece': 2, 'route': 'formula'}),
                  ('pt', 4, 3, {'piece': 2, 'route': 'formula', 'note': 0})]}],
        'picture': False},
    # Line 1 is the formula for resistors in parallel, printed as fractions, its subscripts read as line 2: shown.
    'Q5(i)': {'rows': [('pt', 0, 3),
                       ('ask', 3, {'note': 'The scheme\'s formula and substitution, shown below, are priced …3.'}),
                       ('pt', 3, 3, {'note': 0})],
              'solution': {'page': 12, 'rect': (55, 336.5, 550, 410),
                           'alt': 'The marking scheme\'s working: 400 + 350 = 750 (Ω), …3; 1/R = 1/R1 + 1/R2 = 1/500 + '
                                  '1/750, …3; R = 300 Ω, …3; [no unit or incorrect unit (–1)].'}},
    # (iii) "2×3", then the question\'s own asks about the transformer: "5×3" (any five of seven lines), the turns
    # "2×3" (printed as fractions: shown), the higher voltage "3" and the energy losses "6" (one list, cut at its
    # commas): a card each.
    'Q5(iii)': {'split': [
        {'stem': [_PHONE, 'Calculate:'], 'question': 'the electrical energy used by this circuit in 30 seconds.',
         'rows': [('pt', 0, 3), ('pt', 1, 3, {'note': 0})], 'picture': True, 'topic': P + '6-12'},
        {'stem': [_CHARGER], 'question': 'Explain the operation of a transformer.', 'at': 'Q5',
         'rows': [('any', [2, 3, 4, 5, 6, 7, 8], 5, [3, 3, 3, 3, 3])]},
        {'stem': [_CHARGER, _TURNS], 'at': 'Q5',
         'question': 'Calculate the number of turns required in the secondary coil to generate an output of 4.6 V.',
         'rows': [('ask', 3, {'note': 'The scheme\'s formula, shown below, is priced …3.'}),
                  ('pt', 16, 3, {'piece': 2, 'sep': '⇒',
                                 'note': 'The scheme\'s whole line, with its substitution, is shown below.'})],
         'solution': {'page': 13, 'rect': (55, 272, 550, 348),
                      'alt': 'The marking scheme\'s working: ns over np = Vs over Vp, …3; ns over 1200 = 4.6 over 230 ⇒ '
                             'ns = 24, …3.'}},
        {'stem': [_CHARGER, _TURNS], 'at': 'Q5',
         'question': 'How could the transformer be modified to produce a higher output voltage?',
         'rows': [('pt', 18, 3)]},
        {'stem': [_CHARGER], 'question': 'Give one way of reducing energy losses in a transformer.', 'at': 'Q5',
         'rows': [('any', [[19, 20, 21]], 1, [6], {'sep': ','})]}],
        'picture': False, 'topic': P + '6-18'},

    # ---------------------------------------------------------------- Q6
    # Five asks, each with its own tariff and the paper's mark after it, "2×3", "2×3", "2×3", "3×3" and "3, 3": a card
    # each. Momentum: two lines priced "…3" and a third, "or" with the formula alone, without a cell: the lines as
    # printed, the block shown. The last ask: "no" or "yes", "//" between them, each with its reason: a route each.
    'Q6(a)': {'split': [
        {'question': 'Distinguish between a vector and a scalar.', 'rows': [('pt', 0, 3), ('pt', 1, 3)],
         'topic': P + '0-1'},
        {'question': 'Define momentum.', 'rows': [('pt', 2, 3), ('pt', 3, 3, {'note': 0})],
         'note': 'The scheme prints a third line, without a mark, after these two: its lines are shown below.',
         'solution': {'page': 14, 'rect': (55, 191, 550, 242),
                      'alt': 'The marking scheme\'s lines for momentum: product of mass mv, …3; and velocity // explain '
                             'm, v, …3; or mv; [omit to explain m, v (–1)].'}},
        {'question': 'State Newton’s third law of motion.', 'rows': [('pt', 5, 3), ('pt', 6, 3)],
         'topic': P + '0-2'},
        {'stem': [_TENNIS], 'question': 'Calculate the change in momentum when the ball bounced off the wall.',
         'rows': [('pt', 7, 3), ('pt', 8, 3),
                  ('pt', 9, 3, {'note': 'The scheme adds "[no unit or incorrect unit (–1)]" and "[0.3 kg ms⁻¹ …6]".'})]},
        {'stem': [_TENNIS],
         'question': 'Does the principle of conservation of momentum apply in this case? Justify your answer.',
         'rows': [('pt', 10, 3, {'piece': 1, 'route': 'no'}), ('pt', [11, 12], 3, {'piece': 1, 'route': 'no'}),
                  ('pt', 10, 3, {'piece': 2, 'route': 'yes'}), ('pt', [11, 12], 3, {'piece': 2, 'route': 'yes'})],
         'note': 'The scheme adds "[the two parts linked but allow the first 3 if the principle of conservation of '
                 'momentum is stated as an answer or part of an answer]".'}],
        'picture': False, 'topic': P + '0-3'},
    # The census holds (b) whole: it prints two runs of romans, each inside one sentence, every roman "3". Every ask
    # is filed at the letter, a card each. The scheme reads the first run's (i) into the letter and the second run's
    # (i) into its own unit; everything else into (ii).
    'Q6(b)': {'split': [
        {'question': 'What is meant by (i) the frequency of a wave,', 'rows': [('pt', 0, 3)]},
        {'question': _MEET + ' (i) in phase,', 'rows': [('pt', 0, 3, {'unit': 'Q6(b)(i)'})], 'topic': P + '3-1'}],
        'picture': False, 'topic': P + '3-0'},
    # The speed "3", X and Y "2×3" (Figure 8), the phenomenon "6", out of phase "3", the drawing "6" (the scheme draws
    # it: shown) and the gap's width "3" (its cell printed without dots).
    'Q6(b)(ii)': {'split': [
        {'stem': ['What is meant by'], 'question': 'the speed of a wave?', 'rows': [('pt', 0, 3, {'note': 0})],
         'at': 'Q6(b)', 'topic': P + '3-0'},
        {'stem': ['Figure 8 shows a wave of wavelength λ and amplitude A.'],
         'question': 'State the distance marked X in terms of λ and the distance marked Y in terms of A.',
         'rows': [('pt', 1, 3), ('pt', 2, 3, {'note': 1})], 'at': 'Q6(b)', 'qfigure': _FIG8, 'topic': P + '3-0'},
        {'stem': [], 'question': 'Name the phenomenon that occurs when two waves meet.', 'rows': [('pt', 3, 6)],
         'at': 'Q6(b)'},
        {'stem': [_MEET], 'question': 'completely out of phase.', 'rows': [('pt', 4, 3, {'note': 2})],
         'at': 'Q6(b)'},
        {'stem': [], 'question': _GAP, 'at': 'Q6(b)', 'qfigure': _FIG9,
         'rows': [('ask', 6, {'note': 'The scheme draws its answer, shown below, and prices it …6.'})],
         'solution': {'page': 15, 'rect': (90, 450, 300, 585),
                      'alt': 'The marking scheme\'s drawing: the straight wavefronts reach the barrier, and beyond the '
                             'gap four semicircular wavefronts spread out from it, one inside the next.'}},
        {'stem': [_GAP], 'at': 'Q6(b)', 'qfigure': _FIG9,
         'question': 'How does the outcome depend on the relationship between λ and the width of the gap?',
         'rows': [('pt', [5, 6], 3)]}],
        'picture': False, 'topic': P + '3-1'},
    # Four asks, each with the paper's mark after it, "2×3", "2×3", "2×3" and "3": a card each. The charging: by
    # induction, or "//" from a generator, each in two halves: a route each. The applications are one list, cut at
    # its commas.
    'Q6(c)': {'split': [
        {'stem': [_PE], 'question': 'What is the photoelectric effect?',
         'rows': [('pt', 0, 3), ('pt', [1, 2], 3, {'note': 0})]},
        {'stem': [_PE], 'question': 'What was observed when infrared radiation was used? Justify your answer.',
         'rows': [('pt', 3, 3), ('pt', [4, 5], 3)]},
        {'stem': [_PE], 'question': 'Describe how the electroscope was charged negatively.', 'topic': P + '6-1',
         'rows': [('pt', 6, 3, {'piece': 1, 'route': 'induction'}), ('pt', 7, 3, {'piece': 1, 'route': 'induction'}),
                  ('pt', 6, 3, {'piece': 2, 'route': 'generator'}), ('pt', 7, 3, {'piece': 2, 'route': 'generator'})]},
        {'stem': [], 'question': 'Give one application of the photoelectric effect.',
         'rows': [('any', [[8, 9]], 1, [3], {'sep': ','})]}],
        'picture': False, 'topic': P + '7-2'},
    # The paper's constants are printed after (ii): lifted into the stems. (i): line 1 is the "8" of 3 × 10⁸, lost
    # from line 2's fraction: the answer is the row, the working shown.
    'Q6(c)(i)': {'stem': [_PE, _PE2, _CH, 'Calculate:'],
                 'rows': [('pt', 0, 3),
                          ('pt', 2, 3, {'piece': 2, 'sep': '⁻⁷) =',
                                        'note': 'The scheme\'s whole line, with its substitution, is shown below. It '
                                                'adds "[no unit or incorrect unit (–1)]".'})],
                 'solution': {'page': 16, 'rect': (55, 421, 550, 498),
                              'alt': 'The marking scheme\'s working: c = fλ or f = c over λ, …3; f = 3 × 10⁸ over 3.6 × '
                                     '10⁻⁷ = 8.33 × 10¹⁴ Hz, …3; [no unit or incorrect unit (–1)].'}},
    'Q6(c)(ii)': {'stem': [_PE, _PE2, _CH, 'Calculate:']},
    # The scheme prints "3" beside "What is an alpha particle?" over two lines each priced "…3", and "3" beside the
    # range: 6 and 3 are the paper's (9), printed after the two asks. The two are one card on that (9), its rows the
    # scheme's three cells; every card of the letter is checked against the mark the paper prints after it. The
    # equation is set with raised and lowered numbers: shown. The precautions are one list, cut at its commas.
    'Q6(d)': {'split': [
        {'stem': [_PO], 'question': 'What is an alpha particle? How far can alpha particles penetrate air?',
         'rows': [('pt', 0, 3), ('pt', 1, 3), ('pt', 2, 3, {'note': 0})], 'by_mark': True,
         'note': 'The scheme prints the tariff "3" beside each ask; its two lines for the alpha particle are each '
                 'priced "…3", and the paper prints (9) after the two asks.'},
        {'stem': [_PO], 'by_mark': True,
         'question': 'Write a nuclear equation to represent the decay of a polonium–209 nucleus when it emits an alpha '
                     'particle. (Refer to formulae and tables booklet, p.79.)',
         'rows': [('crit', 4, 3), ('crit', 5, 3), ('crit', 6, 3),
                  ('crit', 7, 3, {'note': 'The scheme\'s equation and the note it adds are shown below.'})],
         'solution': {'page': 17, 'rect': (55, 246, 550, 340),
                      'alt': 'The marking scheme\'s equation: polonium-209 (atomic number 84) → lead-205 (atomic number '
                             '82) + helium-4 (atomic number 2); lead product, …3; alpha particle written as helium-4 '
                             '(atomic number 2), …3; atomic masses balanced, …3; atomic numbers balanced, …3; [lead-205 '
                             '(atomic number 82) …9].'}},
        {'stem': [_PO], 'by_mark': True,
         'question': 'The laboratory notebooks used by Marie Curie in 1898 are still contaminated with her radioactive '
                     'fingerprints. In what year had the radioactivity due to the polonium–209 in the notebooks '
                     'reduced to half its original level?',
         'rows': [('pt', 8, 6)]},
        {'stem': [], 'by_mark': True, 'topic': P + '7-8',
         'question': 'Give two precautions that should be taken when working with radioactive substances.',
         'rows': [('any', [[9, 10]], 2, [5, 1], {'sep': ','})]}],
        'picture': False, 'topic': P + '7-6'},

    # ---------------------------------------------------------------- Q7
    # (c), (j) and (o): two answers under one closing, "first correct…5 second correct…1": one card each. Figures 10,
    # 11 and 12 and the equation of (h) are shown as crops; the page holds the whole question.
    'Q7(c)': {'picture': False, 'qfigure': _FIG10},
    # "2×3", (i) and (ii) …3 each, printed inside one sentence: a card per roman. Line 0 is the reprint's equation.
    'Q7(h)': {'split': [
        {'question': 'In the following reaction, what species acts (i) as the acid,', 'rows': [('pt', 1, 3)],
         'roman': 'i', 'qfigure': _Q7HEQ},
        {'stem': ['In the following reaction, what species acts'], 'question': 'the conjugate acid?',
         'rows': [('pt', 2, 3)], 'roman': 'ii', 'qfigure': _Q7HEQ}],
        'picture': False},
    # The properties are one list, cut at its commas; line 2 is the closing "any two …2×3".
    'Q7(i)': {'rows': [('any', [[0, 1]], 2, [3, 3], {'sep': ','})]},
    'Q7(j)': {'split': [
        {'question': 'Give an example of (i) an acidic oxide, (ii) an amphoteric oxide.',
         'rows': [('any', [{'unit': 'Q7(j)(i)', 'line': 0}, {'unit': 'Q7(j)(ii)', 'line': 0}], 2, [5, 1])]}]},
    'Q7(j)(i)': {'skip': 'an option of Q7(j)\'s card: one closing prices (i) and (ii)'},
    'Q7(j)(ii)': {'skip': 'an option of Q7(j)\'s card: one closing prices (i) and (ii)'},
    # The paper prints the atomic masses under the item: lifted with it.
    'Q7(l)': {'question': 'Calculate the percentage of nitrogen by mass in sodium azide (NaN3), a substance that can be '
                          'used to inflate air bags in cars. [N = 14; Na = 23]'},
    # Two equations, either one (lines 0 and 1), priced "substances …3" and "balanced …3".
    'Q7(m)': {'rows': [('any', [0, 1], 1, [3], {'note': 'The scheme gives these marks for "substances".'}),
                       ('crit', 3, 3)]},
    'Q7(n)': {'picture': False, 'qfigure': _FIG11},
    # The scheme numbers the two structures "(i) and (ii)"; the paper does not: the paper's words.
    'Q7(o)': {'question': 'Name the organic compounds shown in Figure 12.',
              'rows': [('any', [0, 1], 2, [5, 1])], 'picture': False, 'qfigure': _FIG12},

    # ---------------------------------------------------------------- Q8
    # (i) "3", (ii) "3" and (iii) "2×3" (two wordings, "//" between them, each in two halves: a route each), printed
    # inside one sentence: a card per roman.
    'Q8(a)': {'split': [
        {'stem': [], 'question': 'Define (i) atomic number,', 'rows': [('pt', 0, 3)], 'roman': 'i'},
        {'stem': ['Define'], 'question': 'mass number,', 'rows': [('pt', 0, 3, {'unit': 'Q8(a)(ii)'})],
         'roman': 'ii'},
        {'stem': ['Define'], 'question': 'relative atomic mass.', 'roman': 'iii',
         'rows': [('pt', 0, 3, {'unit': 'Q8(a)(iii)', 'piece': 1, 'route': 'isotopes'}),
                  ('pt', 1, 3, {'unit': 'Q8(a)(iii)', 'piece': 1, 'route': 'isotopes'}),
                  ('pt', 0, 3, {'unit': 'Q8(a)(iii)', 'piece': 2, 'route': 'carbon-12'}),
                  ('pt', 1, 3, {'unit': 'Q8(a)(iii)', 'piece': 2, 'route': 'carbon-12'})]}],
        'picture': False},
    # The terms do not need Figure 13.
    'Q8(b)(i)': {'stem': [_BOHR], 'picture': False},
    'Q8(b)(ii)': {'stem': [_BOHR], 'picture': False},
    # (iii) "3", the falling electron "6" and the flame test, whose tariff "4×3" stands over three lines each priced
    # "…3": 9, which with the other asks of (b) is the paper's (24). The ledger's split cannot lay a card of 9 on
    # "4×3", so the three asks stay one card, every line at its own cell (reader defect, reported).
    'Q8(b)(iii)': {'stem': [_FIG13S, _BOHR],
                   'question': 'excited state. What happens when an electron in an excited state in an atom falls to '
                               'a lower energy state? Describe how to carry out a flame test on a salt of element 11.',
                   'rows': [('pt', 0, 3), ('pt', 1, 6, {'note': 0}), ('pt', 2, 3), ('pt', 3, 3), ('pt', 4, 3)],
                   'note': 'The scheme prints the tariff "4×3" for the flame test over three lines, each priced "…3"; '
                           'the paper prints (24) for the whole of part (b).',
                   'picture': False, 'qfigure': _FIG13},
    # The definition "2×3", the shapes (i) "3" and (ii) "3" (the scheme draws each: shown), the configuration "3"
    # (set with raised and lowered letters: shown), the sublevels "3" and the d-block "2×3" (two wordings, "//"
    # between them, each in two halves: a route each): a card each, the shapes at their romans.
    'Q8(c)': {'split': [
        {'stem': [_ORBITALS], 'question': 'Define the term atomic orbital.',
         'rows': [('pt', 0, 3), ('pt', 1, 3, {'note': 0})]},
        {'stem': [], 'question': 'Sketch the shape of (i) an s atomic orbital,', 'roman': 'i',
         'rows': [('crit', 2, 3, {'note': 'The scheme draws it, shown below.'})],
         'solution': {'page': 20, 'rect': (262, 598, 385, 677),
                      'alt': 'The marking scheme\'s s orbital: a circle, labelled "sphere".'}},
        {'stem': ['Sketch the shape of'], 'question': 'a p atomic orbital.', 'roman': 'ii',
         'rows': [('crit', 0, 3, {'unit': 'Q8(c)(ii)', 'note': 'The scheme draws it, shown below.'})],
         'solution': {'page': 20, 'rect': (360, 664, 470, 753),
                      'alt': 'The marking scheme\'s p orbital: an upright figure of eight, two lobes meeting at a '
                             'point, labelled "one dumbell".'}},
        {'stem': [_FIG13S], 'question': _N7, 'qfigure': _FIG13,
         'rows': [('ask', 3, {'note': 'The scheme\'s configuration, shown below, is priced …3.'})],
         'solution': {'page': 21, 'rect': (55, 76.5, 545, 92),
                      'alt': 'The marking scheme\'s configuration: 1s² 2s² 2px¹ 2py¹ 2pz¹, with x, y and z as '
                             'subscripts, …3.'}},
        {'stem': [_FIG13S, _N7], 'question': 'How many sublevels are occupied by these electrons?',
         'rows': [('pt', 2, 3, {'unit': 'Q8(c)(ii)'})], 'qfigure': _FIG13},
        {'stem': [_FIG13S], 'question': 'What do the electron configurations of elements 21 to 30 have in common?',
         'rows': [('pt', 3, 3, {'unit': 'Q8(c)(ii)', 'piece': 1, 'route': 'last electron'}),
                  ('pt', 4, 3, {'unit': 'Q8(c)(ii)', 'piece': 1, 'route': 'last electron'}),
                  ('pt', 3, 3, {'unit': 'Q8(c)(ii)', 'piece': 2, 'route': 'filling'}),
                  ('pt', 4, 3, {'unit': 'Q8(c)(ii)', 'piece': 2, 'route': 'filling'})],
         'qfigure': _FIG13}],
        'picture': False},
    # "2×3", a line for each roman, printed inside one sentence: a card per roman.
    'Q8(d)': {'split': [
        {'stem': [_QN], 'question': 'What information about an electron is given by (i) the principal quantum number,',
         'rows': [('pt', 0, 3)], 'roman': 'i'},
        {'stem': [_QN, 'What information about an electron is given by'],
         'question': 'the subsidiary quantum number?', 'rows': [('pt', 1, 3)], 'roman': 'ii'}],
        'picture': False},
}

# Codex continuation: Q10(b), 14 December 2026. Paper p8 numbers the four asks
# (i) to (iv); scheme p24 restarts (i), (ii). Each printed answer earns 3.
# Questions and shared equation below are slices of pc_paper.Paper.segs 422–425.
LEDGER.update({'Q10(b)': {'split': [{'question': 'Define in terms of electron transfer (i) oxidation,',
                       'rows': [('pt', 0, 3)],
                       'roman': 'i',
                       'stem': []}],
            'picture': False},
 'Q10(b)(ii)': {'split': [{'question': 'reduction.',
                           'stem': ['Define in terms of electron transfer'],
                           'rows': [('pt', 0, 3)],
                           'roman': 'ii'},
                          {'question': 'Identify (iii) the substance oxidised,',
                           'stem': ['3Mg + Fe₂O₃ → 3MgO + 2Fe'],
                           'rows': [('pt', 1, 3)],
                           'roman': 'iii'},
                          {'question': 'the species that behaves as the reducing agent in the following '
                                       'reaction:',
                           'stem': ['3Mg + Fe₂O₃ → 3MgO + 2Fe', 'Identify'],
                           'rows': [('pt', 2, 3)],
                           'roman': 'iv'}],
                'picture': False}})

# Q10(c): paper p8 uses the singular equation/reaction; scheme p24 rewords it.
# The two observations have 3 marks each; the equation has products 3, balanced 3.
# Question selectors below were lifted from paper segments 428–429.
LEDGER.update({'Q10(c)': {'split': [{'question': 'What is observed when small pieces of (i) sodium,',
                       'stem': [],
                       'rows': [('pt', 0, 3)],
                       'roman': 'i'},
                      {'question': 'silver, are added to cold water?',
                       'stem': ['What is observed when small pieces of'],
                       'rows': [('pt', 1, 3)],
                       'roman': 'ii'},
                      {'question': 'Write a balanced chemical equation for any reaction that occurs.',
                       'stem': ['What is observed when small pieces of (i) sodium, (ii) silver, are added to '
                                'cold water?'],
                       'rows': [('rp',
                                 2,
                                 3,
                                 {'note': 'The scheme gives these marks for "correct products".'}),
                                ('crit', 3, 3)]}],
            'picture': False}})

# Codex continuation: Q11, paper p8 and scheme p26, inspected 14 December 2026.
# The scheme reads every later ask into (ii); each printed tariff is kept in order.
# Question selectors and shared context were lifted from paper segments 469–496.
LEDGER.update({'Q11': {'split': [{'question': 'Explain each of the following terms: (i) functional group,',
                    'stem': [],
                    'rows': [('pt', 0, 3), ('pt', 1, 3)],
                    'roman': 'i'}],
         'picture': False},
 'Q11(ii)': {'split': [{'question': 'homologous series.',
                        'stem': ['Explain each of the following terms:'],
                        'rows': [('any', [[0, 1]], 2, [3, 3], {'sep': '/'})]},
                       {'question': 'Draw the molecular structures of ethene, ethanol and ethanal.',
                        'stem': [],
                        'at': 'Q11',
                        'rows': [('ask',
                                  3,
                                  {'note': 'The scheme gives 3 marks for the ethene structure shown below.'}),
                                 ('ask',
                                  3,
                                  {'note': 'The scheme gives 3 marks for the ethanol structure shown '
                                           'below.'}),
                                 ('ask',
                                  3,
                                  {'note': 'The scheme gives 3 marks for the ethanal structure shown '
                                           'below.'})],
                        'solution': {'page': 26,
                                     'rect': (90, 187, 488, 301),
                                     'alt': 'The scheme draws the molecular structures of ethene, ethanol '
                                            'and ethanal, in that order, with 3 marks under each.'}},
                       {'question': 'Name the homologous series to which ethene belongs.',
                        'stem': [],
                        'at': 'Q11',
                        'rows': [('pt', 9, 3)]},
                       {'question': 'Name and draw the molecular structure of the next member of this '
                                    'series.',
                        'stem': ['Name the homologous series to which ethene belongs.'],
                        'at': 'Q11',
                        'rows': [('pt', 10, 3),
                                 ('ask',
                                  3,
                                  {'note': 'The scheme gives 3 marks for the structure shown below.'})],
                        'solution': {'page': 26,
                                     'rect': (92, 378, 173, 422),
                                     'alt': 'The scheme draws propene, with a single bond from CH3 to CH and '
                                            'a double bond from CH to CH2.'}},
                       {'question': 'Describe, with the aid of a labelled diagram, how you could prepare '
                                    'ethene from ethanol.',
                        'stem': [],
                        'at': 'Q11',
                        'rows': [('pt', 13, 3, {'piece': 1, 'route': 'aluminium oxide'}),
                                 ('pt', 14, 3, {'piece': 1, 'route': 'aluminium oxide'}),
                                 ('pt', 15, 3, {'piece': 1, 'route': 'aluminium oxide'}),
                                 ('pt', 16, 3, {'route': 'aluminium oxide'}),
                                 ('pt', 13, 3, {'piece': 2, 'route': 'sulfuric acid'}),
                                 ('pt', 14, 3, {'piece': 2, 'route': 'sulfuric acid'}),
                                 ('pt', 15, 3, {'piece': 2, 'route': 'sulfuric acid'}),
                                 ('pt', 16, 3, {'route': 'sulfuric acid'})]},
                       {'question': 'Describe a test to show that ethene is unsaturated.',
                        'stem': [],
                        'at': 'Q11',
                        'rows': [('pt', 17, 3, {'piece': 1, 'route': 'bromine'}),
                                 ('pt', 18, 3, {'piece': 1, 'route': 'bromine'}),
                                 ('pt', 19, 3, {'route': 'bromine', 'note': 0}),
                                 ('pt', 17, 3, {'piece': 2, 'route': 'permanganate'}),
                                 ('pt', 18, 3, {'piece': 2, 'route': 'permanganate'}),
                                 ('pt', 19, 3, {'route': 'permanganate', 'note': 0})]},
                       {'question': 'Name the orange-coloured reagent A.',
                        'stem': ['The arrangement shown in Figure 16 was used to prepare ethanal from '
                                 'ethanol by oxidation and collect it over ice-water.'],
                        'at': 'Q11',
                        'rows': [('pt', 20, 3)],
                        'qfigure': {'page': 8,
                                    'rect': (330, 565, 575, 785),
                                    'alt': 'Figure 16: a flask containing ethanol and sulfuric acid, '
                                           'connected to a condenser and a receiving flask cooled by '
                                           'ice-water; reagent A enters from above.',
                                    'labels': [('A',
                                                'the reagent entering the heated flask from above',
                                                True)]}},
                       {'question': 'Why is the ethanal distilled off as soon as it is formed?',
                        'stem': ['The arrangement shown in Figure 16 was used to prepare ethanal from '
                                 'ethanol by oxidation and collect it over ice-water.'],
                        'at': 'Q11',
                        'rows': [('pt', 21, 3)],
                        'qfigure': {'page': 8,
                                    'rect': (330, 565, 575, 785),
                                    'alt': 'Figure 16: a flask containing ethanol and sulfuric acid, '
                                           'connected to a condenser and a receiving flask cooled by '
                                           'ice-water; reagent A enters from above.',
                                    'labels': [('A',
                                                'the reagent entering the heated flask from above',
                                                False)]}},
                       {'question': 'Why is the collecting flask cooled in ice-water?',
                        'stem': ['The arrangement shown in Figure 16 was used to prepare ethanal from '
                                 'ethanol by oxidation and collect it over ice-water.'],
                        'at': 'Q11',
                        'rows': [('pt', 22, 3)],
                        'qfigure': {'page': 8,
                                    'rect': (330, 565, 575, 785),
                                    'alt': 'Figure 16: a flask containing ethanol and sulfuric acid, '
                                           'connected to a condenser and a receiving flask cooled by '
                                           'ice-water; reagent A enters from above.',
                                    'labels': [('A',
                                                'the reagent entering the heated flask from above',
                                                False)]}},
                       {'question': 'What is the purpose of this test?',
                        'stem': ['A red precipitate formed when a few drops of Fehling’s reagent was added '
                                 'to the ethanal product.'],
                        'at': 'Q11',
                        'rows': [('pt', [23, 24], 6, {'note': 1})]}],
             'picture': False,
             'topic': 'physics-and-chemistry-8-4'}})

# Figure 16 shares its left margin with the preceding asks' printed totals.
# These two small blank regions preserve the complete figure and its own labels.
for _group in LEDGER["Q11(ii)"]["split"]:
    if _group.get("qfigure"):
        _group["qfigure"]["holes"] = [(330, 565, 350, 645), (330, 765, 350, 785)]

# Codex continuation: Q12(c) and (d), paper p9 / scheme p28, inspected 14 December.
# All question/context strings are lifted from paper segments 519–565. The
# fraction’s result is lifted as text and its complete printed working is shown.
# Q12(d) uses the source’s five calculation awards (3, 3, 2, 2, 2).
LEDGER.update({'Q12(c)(i)': {'stem': ['Air purifying cartridges containing lithium peroxide Li₂O₂ are used in submarines '
                        'and in spacecraft to absorb the carbon dioxide produced during respiration and to '
                        'release oxygen. The reaction that occurs is:',
                        '2Li₂O₂ + 2CO₂ → 2Li₂CO₃ + O₂',
                        '[Li = 7; C = 12; O = 16; molar volume at STP = 22.4 litres; Avogadro constant = 6.0 '
                        '× 10²³ mol⁻¹]',
                        'Calculate'],
               'question': 'the number of moles of lithium peroxide in a 460 g air purifying cartridge',
               'rows': [('pt', 0, 3),
                        ('pt',
                         2,
                         3,
                         {'piece': 2,
                          'sep': '46 ',
                          'note': 'The scheme’s fraction and working are shown below.'})],
               'picture': False,
               'solution': {'page': 28,
                            'rect': (52, 151, 179, 194),
                            'alt': 'The scheme calculates relative molecular mass 46, then 460 divided by 46 '
                                   'equals 10 moles.'}},
 'Q12(c)(ii)': {'stem': ['Air purifying cartridges containing lithium peroxide Li₂O₂ are used in submarines '
                         'and in spacecraft to absorb the carbon dioxide produced during respiration and to '
                         'release oxygen. The reaction that occurs is:',
                         '2Li₂O₂ + 2CO₂ → 2Li₂CO₃ + O₂',
                         '[Li = 7; C = 12; O = 16; molar volume at STP = 22.4 litres; Avogadro constant = '
                         '6.0 × 10²³ mol⁻¹]',
                         'Calculate'],
                'question': 'the volume of carbon dioxide absorbed by one cartridge, if measured at STP',
                'rows': [('pt', 0, 2), ('pt', 1, 2)],
                'picture': False},
 'Q12(c)(iii)': {'stem': ['Air purifying cartridges containing lithium peroxide Li₂O₂ are used in submarines '
                          'and in spacecraft to absorb the carbon dioxide produced during respiration and to '
                          'release oxygen. The reaction that occurs is:',
                          '2Li₂O₂ + 2CO₂ → 2Li₂CO₃ + O₂',
                          '[Li = 7; C = 12; O = 16; molar volume at STP = 22.4 litres; Avogadro constant = '
                          '6.0 × 10²³ mol⁻¹]',
                          'Calculate'],
                 'question': 'the mass of lithium carbonate waste formed when a cartridge is used up',
                 'picture': False},
 'Q12(c)(iv)': {'stem': ['Air purifying cartridges containing lithium peroxide Li₂O₂ are used in submarines '
                         'and in spacecraft to absorb the carbon dioxide produced during respiration and to '
                         'release oxygen. The reaction that occurs is:',
                         '2Li₂O₂ + 2CO₂ → 2Li₂CO₃ + O₂',
                         '[Li = 7; C = 12; O = 16; molar volume at STP = 22.4 litres; Avogadro constant = '
                         '6.0 × 10²³ mol⁻¹]',
                         'Calculate'],
                'question': 'the number of molecules of oxygen released when one cartridge is used up.',
                'picture': False},
 'Q12(d)': {'split': [{'question': 'State Hess’s law.', 'stem': [], 'rows': [('pt', 0, 3), ('pt', 1, 3)]},
                      {'question': 'Use Hess’s law and the heats of formation listed to calculate the heat '
                                   'produced in the preparation of ethyne.',
                       'stem': ['The balanced equation for the preparation of ethyne is:'],
                       'rows': [('pt',
                                 8,
                                 3,
                                 {'piece': 2,
                                  'sep': '= ) ',
                                  'note': 'The scheme’s working is shown below, in the same order as these '
                                          'rows.'}),
                                ('pt', 9, 3, {'piece': 2, 'sep': '= ) '}),
                                ('pt', 10, 2, {'piece': 2, 'sep': '= ) '}),
                                ('pt', 11, 2, {'piece': 2, 'sep': '= ) '}),
                                ('pt', 13, 2, {'piece': 2, 'sep': '=) ', 'note': 0})],
                       'qfigure': {'page': 9,
                                   'rect': (80, 509, 565, 658),
                                   'alt': 'The balanced equation for preparing ethyne, the instruction to '
                                          'calculate the heat produced, and the four published heats of '
                                          'formation.',
                                   'prompt': True},
                       'solution': {'page': 28,
                                    'rect': (53, 582, 548, 696),
                                    'alt': 'The five lines of the scheme’s Hess’s law calculation, including '
                                           'the reversed reactions and their sum, with marks 3, 3, 2, 2 and '
                                           '2.'}},
                      {'question': 'Does the temperature inside the reaction flask increase or decrease as '
                                   'the reaction proceeds? Justify your answer.',
                       'stem': ['Ethyne gas is prepared in a school laboratory by adding water to solid '
                                'calcium carbide and collecting the gas produced over water, as shown in '
                                'Figure 17.'],
                       'rows': [('pt', 14, 2), ('pt', 15, 2)],
                       'qfigure': {'page': 9,
                                   'rect': (335, 665, 575, 795),
                                   'alt': 'Figure 17: water is added through a dropping funnel to solid in a '
                                          'flask; the gas passes through a delivery tube and is collected '
                                          'over water in an inverted tube.'}}],
            'picture': False}})

LEDGER["Q10(c)"]["topic"] = P + "8-3"

# Reviewed crop edges and the 460 g dependency on the earlier printed part.
LEDGER["Q12(c)(i)"]["solution"]["rect"] = (55, 156.2, 180, 200)
for _part in ("Q12(c)(ii)", "Q12(c)(iii)", "Q12(c)(iv)"):
    LEDGER[_part]["stem"].insert(2, 'a 460 g air purifying cartridge')
LEDGER["Q12(d)"]["split"][2]["stem"].extend(['The balanced equation for the preparation of ethyne is: CaC₂ ₍ₛ₎ + 2H₂O ₍ₗ₎ → C₂H₂ (g) + Ca(OH)₂ ₍ₛ₎',
 '2C ₍ₛ₎ + H2 (g) → C₂H₂ (g) ΔH = 227 kJ mol⁻¹',
 'H2 (g) + ½O₂ (g) → H₂O ₍ₗ₎ ΔH = – 286 kJ mol⁻¹',
 'Ca ₍ₛ₎ + 2C ₍ₛ₎ → CaC₂ ₍ₛ₎ ΔH = – 60 kJ mol⁻¹',
 'Ca ₍ₛ₎ + H2 (g) + O₂ (g) → Ca(OH)₂ ₍ₛ₎ ΔH = – 985 kJ mol⁻¹'])

# Codex final text and formula review — 14 December 2026.
# Every region is a source rectangle, read by the formula-aware PDF reader.
LEDGER['Q2(ii)']['split'][0]['rows'].append(('rp',1,6,{'route':'formula'}))
LEDGER['Q2(ii)']['split'][4]['rows'][-1] = ('region',6,[(55,630,540,665),(55,665,150,680)],3)
LEDGER['Q3(d)']['rows'][-1] = ('region',8,[(55,690,540,720),(55,720,350,738)],3,{'note':'[approximate method …maximum 6]'})
LEDGER['Q3(e)(ii)']['rows'][-1] = ('region',9,[(55,226,240,255)],3)
LEDGER['Q5(i)']['rows'][1] = ('region',12,[(55,355,275,385)],3)
LEDGER['Q5(iii)']['split'][2]['rows'][0] = ('region',13,[(55,272,205,310)],3)
LEDGER['Q8(c)']['split'][3]['rows'] = [('region',21,[(55,76.5,300,92)],3,{'unit':'Q8(c)(ii)'})]
LEDGER['Q4(b)']['split'][3].update(stem=[_FIG6,_Q4DATA,_Q4GRAPH],qfigure=_Q4TABLE)
_alpha = LEDGER['Q6(d)']['split']
_alpha[:1] = [dict(stem=[_PO],question='What is an alpha particle?',rows=[('pt',0,3),('pt',1,3)],note='The scheme prints a heading of 3 but two answer lines priced …3; with the following 3-mark ask these make the paper’s subtotal of 9.'),dict(stem=[_PO],question='How far can alpha particles penetrate air?',rows=[('pt',2,3,{'note':0})])]
for _g in _alpha: _g.pop('by_mark',None)
LEDGER.update({'Q9(a)': {'split': [{'question': 'Define (i) a weak acid,',
                      'rows': [('pt', 0, 3), ('pt', 1, 3)],
                      'stem': [],
                      'roman': 'i'},
                     {'question': 'a strong base, according to the Brønsted-Lowry theory.',
                      'rows': [('pt', 0, 3, {'unit': 'Q9(a)(ii)'})],
                      'stem': ['Define'],
                      'roman': 'ii'},
                     {'question': 'What is the conjugate base of CH₃COOH?',
                      'rows': [('pt', 1, 3, {'unit': 'Q9(a)(ii)'})],
                      'stem': [],
                      'at': 'Q9(a)'},
                     {'question': 'Is this conjugate base weak or strong? Justify your answer.',
                      'rows': [('pt', 2, 3, {'unit': 'Q9(a)(ii)'})],
                      'stem': ['What is the conjugate base of CH₃COOH?'],
                      'at': 'Q9(a)'}],
           'picture': False,
           'topic': 'physics-and-chemistry-8-2'},
 'Q9(b)': {'split': [{'question': 'Define pH.', 'rows': [('pt', 0, 3)], 'stem': []},
                     {'question': 'Calculate the pH of the 0.12 M potassium hydroxide solution.',
                      'rows': [('pt', 1, 3), ('pt', 2, 3)],
                      'stem': []}],
           'picture': False,
           'topic': 'physics-and-chemistry-8-2'},
 'Q9(d)': {'split': [{'question': 'What is an acid-base indicator?', 'rows': [('pt', 0, 6)], 'stem': []},
                     {'question': 'Name a suitable indicator for this titration.',
                      'rows': [('pt', 1, 3)],
                      'stem': ['Vinegar is an aqueous solution containing CH₃COOH, a weak acid. A solution '
                               'of diluted vinegar was titrated against 20.0 cm³ portions of a 0.12 M '
                               'standard solution of potassium hydroxide, which is a strong base, using a '
                               'suitable indicator. One rough and two accurate titrations were carried out.',
                               'The following volumes of diluted vinegar were recorded: 22.7 cm³ 22.4 cm³ '
                               '22.3 cm³',
                               'The balanced equation for the titration reaction is: CH₃COOH + KOH → CH₃COOK '
                               '+ H₂O']},
                     {'question': 'State the colour change observed in the conical flask at the end point of '
                                  'this titration.',
                      'rows': [('pt', 2, 3), ('pt', 3, 3, {'note': 0})],
                      'stem': ['Vinegar is an aqueous solution containing CH₃COOH, a weak acid. A solution '
                               'of diluted vinegar was titrated against 20.0 cm³ portions of a 0.12 M '
                               'standard solution of potassium hydroxide, which is a strong base, using a '
                               'suitable indicator. One rough and two accurate titrations were carried out.',
                               'The following volumes of diluted vinegar were recorded: 22.7 cm³ 22.4 cm³ '
                               '22.3 cm³',
                               'The balanced equation for the titration reaction is: CH₃COOH + KOH → CH₃COOK '
                               '+ H₂O']}],
           'picture': False,
           'topic': 'physics-and-chemistry-8-2'},
 'Q9(e)(i)': {'stem': ['Vinegar is an aqueous solution containing CH₃COOH, a weak acid. A solution of '
                       'diluted vinegar was titrated against 20.0 cm³ portions of a 0.12 M standard solution '
                       'of potassium hydroxide, which is a strong base, using a suitable indicator. One '
                       'rough and two accurate titrations were carried out.',
                       'The following volumes of diluted vinegar were recorded: 22.7 cm³ 22.4 cm³ 22.3 cm³',
                       'The balanced equation for the titration reaction is: CH₃COOH + KOH → CH₃COOK + H₂O',
                       'Calculate the concentration of CH₃COOH in the diluted vinegar solution in:',
                       '[H = 1; C = 12; O = 16]'],
              'rows': [('pt', 0, 3),
                       ('region', 23, [(55, 105, 435, 138)], 3),
                       ('region', 23, [(55, 140, 350, 170)], 3)],
              'picture': False},
 'Q9(e)(ii)': {'stem': ['Vinegar is an aqueous solution containing CH₃COOH, a weak acid. A solution of '
                        'diluted vinegar was titrated against 20.0 cm³ portions of a 0.12 M standard '
                        'solution of potassium hydroxide, which is a strong base, using a suitable '
                        'indicator. One rough and two accurate titrations were carried out.',
                        'The following volumes of diluted vinegar were recorded: 22.7 cm³ 22.4 cm³ 22.3 cm³',
                        'The balanced equation for the titration reaction is: CH₃COOH + KOH → CH₃COOK + H₂O',
                        'Calculate the concentration of CH₃COOH in the diluted vinegar solution in:',
                        '[H = 1; C = 12; O = 16]'],
               'picture': False},
 'Q8(b)(iii)': {'split': [{'question': 'excited state.',
                           'rows': [('pt', 0, 3)],
                           'stem': ['Explain the following terms used in Bohr’s model of the hydrogen '
                                    'atom:']},
                          {'question': 'What happens when an electron in an excited state in an atom falls '
                                       'to a lower energy state?',
                           'rows': [('pt', 1, 6, {'note': 0})],
                           'stem': [],
                           'at': 'Q8(b)'},
                          {'question': 'Describe how to carry out a flame test on a salt of element 11.',
                           'rows': [('pt', 2, 3), ('pt', 3, 3), ('pt', 4, 3)],
                           'stem': [],
                           'at': 'Q8(b)',
                           'note': 'The scheme prints a 4×3 heading but only three answer lines, each priced '
                                   '…3. These nine marks make the paper’s total of 24 for Q8(b).'}],
                'picture': False},
 'Q10(a)': {'split': [{'question': 'Place the metals iron, silver, sodium and magnesium in the order they '
                                   'occur in the electrochemical series.',
                       'rows': [('pt', 0, 6, {'note': 0})],
                       'stem': []},
                      {'question': 'Explain why everyday objects are rarely made of magnesium and never made '
                                   'of sodium.',
                       'rows': [('pt', 1, 3)],
                       'stem': []}],
            'picture': False},
 'Q10(d)': {'question': 'Explain why a piece of magnesium ribbon wound tightly around an iron key, as shown '
                        'in Figure 14, protects the key from corrosion.'},
 'Q10(e)': {'split': [{'question': 'What is electrolysis?', 'rows': [('pt', 0, 3), ('pt', 1, 3)], 'stem': []},
                      {'question': 'State Faraday’s first law of electrolysis.',
                       'rows': [('pt', 2, 3), ('pt', 3, 3)],
                       'stem': []},
                      {'question': 'Write balanced equations for the reactions at the cathode and at the '
                                   'anode.',
                       'rows': [('pt', 4, 3), ('pt', 5, 3)],
                       'stem': ['A second identical iron key is electroplated with silver to protect it from '
                                'corrosion using an electrolysis arrangement as shown in Figure 15.'],
                       'qfigure': {'page': 8,
                                   'rect': (375, 296, 569, 480),
                                   'alt': 'Figure 15: a silver electrode labelled Ag and an iron key '
                                          'labelled Fe are immersed in AgNO₃ solution; a battery and ammeter '
                                          'complete the circuit.'}},
                      {'question': 'the charge that flows',
                       'rows': [('pt', 6, 3, {'note': 0})],
                       'stem': ['A second identical iron key is electroplated with silver to protect it from '
                                'corrosion using an electrolysis arrangement as shown in Figure 15.',
                                'A current of 1.93 A is passed through the silver nitrate solution for 2.5 '
                                'minutes.',
                                'Calculate:'],
                       'roman': 'i'}],
            'picture': False},
 'Q10(e)(ii)': {'question': 'the mass of silver plated on the key.',
                'stem': ['A second identical iron key is electroplated with silver to protect it from '
                         'corrosion using an electrolysis arrangement as shown in Figure 15.',
                         'A current of 1.93 A is passed through the silver nitrate solution for 2.5 minutes.',
                         'Calculate:',
                         '[Ag = 108; 1 faraday = 96 485 C]'],
                'picture': False},
 'Q12(a)': {'split': [{'question': 'Define electronegativity.',
                       'rows': [('pt', 0, 3), ('pt', 1, 3)],
                       'stem': []},
                      {'question': 'Explain the general increase in electronegativity values across a period '
                                   'in the periodic table.',
                       'rows': [('pt', 2, 3), ('pt', 3, 3)],
                       'stem': []}],
            'picture': False},
 'Q12(a)(ii)': {'split': [{'question': 'carbon and hydrogen.',
                           'rows': [('pt', 0, 3, {'note': 0})],
                           'stem': ['Use electronegativity values to predict the type of bond in the '
                                    'simplest compound of:']},
                          {'question': 'Which of these two compounds occurs in crystalline form?',
                           'rows': [('pt', 1, 2)],
                           'stem': ['Use electronegativity values to predict the type of bond in the '
                                    'simplest compound of: magnesium and oxygen carbon and hydrogen.'],
                           'at': 'Q12(a)'},
                          {'question': 'What type of crystal is formed? (Refer to formulae and tables '
                                       'booklet, p.81.)',
                           'rows': [('pt', 2, 2)],
                           'stem': ['Use electronegativity values to predict the type of bond in the '
                                    'simplest compound of: magnesium and oxygen carbon and hydrogen.',
                                    'Which of these two compounds occurs in crystalline form?'],
                           'at': 'Q12(a)'}],
                'picture': False},
 'Q12(b)(ii)': {'split': [{'question': 'Use the electron pair repulsion theory to explain: (i) the shape of '
                                       'an ammonia molecule, (ii) the bond angle in an ammonia molecule.',
                           'rows': [('pt', 0, 3), ('pt', 1, 3), ('any', [[2, 3]], 1, [2], {'sep': ','})],
                           'stem': [],
                           'roman': 'i',
                           'span': 'ii'},
                          {'question': 'Does an ammonia molecule have a dipole moment? Justify your answer.',
                           'rows': [('pt', 5, 3), ('pt', 6, 3)],
                           'stem': [],
                           'at': 'Q12(b)'},
                          {'question': 'Account for the difference in shape between an ammonia molecule and '
                                       'a boron trifluoride molecule.',
                           'rows': [('any', [[7, 8]], 1, [2], {'sep': '/'})],
                           'stem': [],
                           'at': 'Q12(b)'}],
                'picture': False}})
LEDGER['Q8(b)(iii)']['split'][2].update(stem=[_FIG13S],qfigure=_FIG13)

# Final topic read: each ask's subject, not incidental vocabulary.
for _label,_suffix in {'Q1(h)':'1-3','Q1(i)':'1-3','Q1(m)':'6-17','Q3(c)':'5-0','Q3(e)(ii)':'5-1'}.items():
    LEDGER.setdefault(_label,{})['topic']='physics-and-chemistry-'+_suffix

# Own-context continuation review: retain the source fragment, not its preceding instruction.
_w=LEDGER['Q4(a)']['split'][2]
assert len(_w['stem'])==1 and _w['stem'][0].startswith('What are '), ('Q4(a)',2,_w['stem'])
_w['stem']=[_w['stem'][0][9:]]
_w=LEDGER['Q9(a)']['split'][3]
assert len(_w['stem'])==1 and _w['stem'][0].startswith('What is '), ('Q9(a)',3,_w['stem'])
_w['stem']=[_w['stem'][0][8:]]
_w=LEDGER['Q10(c)']['split'][2]
assert len(_w['stem'])==1 and _w['stem'][0].startswith('What is observed when '), ('Q10(c)',2,_w['stem'])
_w['stem']=[_w['stem'][0][22:]]
_w=LEDGER['Q11(ii)']['split'][3]
assert len(_w['stem'])==1 and _w['stem'][0].startswith('Name '), ('Q11(ii)',3,_w['stem'])
_w['stem']=[_w['stem'][0][5:]]

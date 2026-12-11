"""Physics and Chemistry 2019 Ordinary Level: the units the scheme's cells do not settle on their own.

Read against the scheme (2019-ol.pdf, 28 pages, marking pages 6 to 26, the older layout: the question reprinted in
bold with its tariff at the right margin, each answer line priced at its end "…3") and the paper (12 pages), each
region rendered and looked at on 11 December 2026. Every row is a line, or a piece of a line, the scheme prints;
every mark is the scheme's cell.

Questions 2, 3, 4, 8 and 11 print no letters: their asks, each with its own tariff, are a card each (ruling of 10 Dec
2026), cut by a 'split' list where the reader cannot cut them itself. An ask that only points back ("Give a reason for
your answer.") stays on the card of the ask it explains (ruling of 11 Dec). Where the scheme rewords an ask ("State one
distinguishing property", "is composed of"), the ask is lifted from the paper with 'question'. "Explain the underlined
term(s)" asks show the paper's sentence, its underline lost in the text, as a crop.

Q6(d)(i)-(ii) and Q12(c)(i)-(ii), each priced together by one closing ("first correct…9, second correct…3"; "first
correct…6, second correct…3"), are the reader's joint cards, filed at (i) (reader pass 4, 11 Dec). Q3's uses and
Q9(a)'s definitions, romans printed inline in one sentence, each with its own tariff, are a card per roman (ruling of
11 Dec (2)).
"""
P = 'physics-and-chemistry-'

# Figure 6, the pin before the curved mirror (paper p3), opened and looked at.
_FIG6 = {'page': 3, 'rect': (322, 576, 500, 666),
         'alt': 'Figure 6: a pin drawn as a short upright line with a dot at its head, standing on the principal axis in '
                'front of a curved mirror on the right whose hatched back faces right. From the head of the pin one ray '
                'travels parallel to the axis and another slopes down to cross the axis at the point marked F.',
         'labels': [('F', 'the point marked on the principal axis between the pin and the mirror', True)]}
# Q4's table of pressures and volumes (paper p4).
_GAS = {'page': 4, 'rect': (140, 228, 455, 288),
        'alt': 'The paper\'s table for Q4: pressure (kPa) 600, 300, 200, 150, 120, 100 against volume (L) 1.0, 2.0, '
               '3.0, 4.0, 5.0, 6.0.'}
# Figure 10, the electromagnetic spectrum (paper p6).
_FIG10 = {'page': 6, 'rect': (135, 104, 495, 218),
          'alt': 'Figure 10: a strip of five boxes in a row, X-rays, A, Visible light, B, Microwaves, with an arrow '
                 'beneath it pointing right, labelled increasing wavelength.',
          'labels': [('A', 'the box between X-rays and Visible light', True),
                     ('B', 'the box between Visible light and Microwaves', True)]}
# Q8's table of the two dot and cross diagrams (paper p8).
_AB = {'page': 8, 'rect': (85, 234, 545, 370),
       'alt': 'The paper\'s table for Q8, two columns. A: a large atom drawn with a nucleus and three shells of '
              'electrons, touching a small atom with one shell; where they touch, a dot and a cross. B: two ions, each '
              'in square brackets: the first has two shells of crosses, eight in the outer, and the charge +1; the '
              'second has three shells of dots, its outer shell seven dots and a cross, and the charge –1.',
       'labels': [('A', 'the diagram in the left column: two atoms sharing a pair of electrons', True),
                  ('B', 'the diagram in the right column: two ions in brackets, charges +1 and –1', True)]}
_AB_STEM = ('In the table below A is a dot and cross diagram that represents the bond formed between the two atoms in a '
            'molecule. B is a dot and cross diagram that represents the bond formed between two ions.')
# Q5(a): the paper sets Figure 7's label "A" between "B has" and "a resistance of 10 Ω": lifted either side.
_FIG7 = ['Figure 7 shows a circuit with two light bulbs, A and B, in series with a battery. A has a resistance of 5 Ω '
         'and B has', 'a resistance of 10 Ω. The current in the circuit is 0.80 A.']
_BOW = ['Figure 5 shows a bow before and after it was prepared by an archer to fire an arrow at a target. The archer '
        'used an average force of 180 N to pull the centre of the string back by 0.45 m.']
_MIRROR = ['A plane mirror was used in an experiment to verify the relationship between the angle of incidence and the '
           'angle of reflection.']
_PIN = ['Figure 6 shows a pin placed 12 cm in front of a curved mirror of focal length 4 cm.']
_GASDATA = ['The following data were collected during an experiment to investigate the relationship between the '
            'pressure and the volume of the gas in an apparatus at constant temperature T:']
_ETH = ['Ethene (C2H4) is a hydrocarbon and is the first member of a particular homologous series.']
_FIG17 = ['Figure 17 shows part of a laboratory set‐up to prepare and collect samples of ethene gas for testing. In the '
          'experiment vaporised ethanol is passed over a hot catalyst C.']
_CO2DATA = {'page': 10, 'rect': (110, 271, 400, 289),
            'alt': 'The paper\'s data for Q12(a), printed after (iii): C = 12; O = 16; molar volume at s.t.p. = 22.4 '
                   'litres, in square brackets.'}

LEDGER = {
    # ---------------------------------------------------------------- Q1 --
    # The data bracket (line 0) is read as an answer line, its cell the ask's tariff "2×3": it is the paper's, after
    # the ask. Figure 1 is a photograph of the drone.
    'Q1(a)': {'question': 'Figure 1 shows a drone of mass 0.31 kg used in racing competitions. Calculate the weight of '
                          'the drone. [acceleration due to gravity, g = 9.8 m s–2]',
              'rows': [('pt', 1, 3), ('pt', 2, 3)], 'picture': False, 'topic': P + '0-4'},
    'Q1(e)': {'topic': P + '1-3'},
    'Q1(h)': {'topic': P + '3-1'},
    'Q1(i)': {'rows': [('crit', 0, 6)],
              'solution': {'page': 6, 'rect': (335, 612, 492, 732),
                           'alt': 'The marking scheme\'s Figure 3 completed: straight parallel wavefronts travelling '
                                  'right towards a barrier with a narrow opening; beyond the opening, curved '
                                  'wavefronts spreading out in arcs centred on the opening.'},
              'topic': P + '3-1'},
    'Q1(k)': {'topic': P + '6-16'},
    # Two wordings side by side, "//" between them, each half "…3": each a route.
    'Q1(l)': {'rows': [('pt', 0, 3, {'piece': 1, 'route': 'A'}), ('pt', 1, 3, {'piece': 1, 'route': 'A'}),
                       ('pt', 0, 3, {'piece': 2, 'route': 'B'}), ('pt', 1, 3, {'piece': 2, 'route': 'B', 'note': 0})]},

    # ---------------------------------------------------------------- Q2 --
    # Five asks before (i), each with its own tariff ("5, 1"; "2×6" under the paper's (18); "6, 3", "2×6", "6" under
    # its (27)): a card each. The census holds no words of Q2 before (i), so the reader cannot cut them itself.
    # Figure 5 is a drawing of the bow; its force and distance are in the words.
    'Q2': {'split': [
        {'question': 'State the law of conservation of energy.', 'rows': [('pt', 0, 5), ('pt', 1, 1)],
         'topic': P + '0-9'},
        {'question': 'Define work and state its S.I. unit of measurement.', 'rows': [('pt', [2, 3], 6), ('pt', 4, 6)],
         'topic': P + '0-8'},
        {'stem': _BOW, 'question': 'Calculate the work done by the archer in pulling the string on the bow.',
         'rows': [('pt', 5, 6), ('pt', 6, 3, {'note': 0})], 'topic': P + '0-8'},
        {'stem': _BOW,
         'question': 'What energy conversion takes place in the bow as the archer pulls back on the string?',
         'rows': [('pt', 7, 6), ('pt', 8, 6, {'note': 1})], 'topic': P + '0-9'},
        {'stem': _BOW, 'question': 'Explain why no work is done by the archer if the pulled string is held steady.',
         'rows': [('pt', 9, 6)], 'topic': P + '0-8'}],
        'picture': False},
    'Q2(iii)': {'topic': P + '0-0'},

    # ---------------------------------------------------------------- Q3 --
    # Seven asks before the uses, each with its own tariff (the reader reads the "Figure 6 Figure 6 completed" captions
    # as an eighth): a card each. The image's properties are answered in a table the reader does not read as lines
    # (an 'ask' row, the table shown).
    'Q3': {'split': [
        {'stem': ['The path of a light ray is changed by reflection in a mirror.'],
         'question': 'Give one other phenomenon which changes the path of a ray of light.', 'rows': [('pt', 0, 6)],
         'topic': P + '5-2'},
        {'stem': _MIRROR, 'question': 'What is meant by the underlined term?', 'rows': [('pt', 1, 6, {'note': 0})],
         'qfigure': {'page': 3, 'rect': (55, 474, 525, 505),
                     'alt': 'The paper\'s sentence for Q3: A plane mirror was used in an experiment to verify the '
                            'relationship between the angle of incidence and the angle of reflection. The words plane '
                            'mirror are underlined.'},
         'topic': P + '5-1'},
        {'stem': _MIRROR,
         'question': 'Describe, with the aid of a diagram, how the angle of reflection could be found after a light ray '
                     'strikes a plane mirror at an angle.',
         'rows': [('crit', 2, 3), ('crit', [3, 4], 3), ('crit', 5, 3)], 'topic': P + '5-0'},
        {'stem': _MIRROR, 'question': 'State the relationship between the angle of incidence and the angle of '
                                      'reflection.',
         'rows': [('pt', 6, 9)], 'topic': P + '5-0'},
        {'stem': _PIN, 'question': 'Give the name of this type of curved mirror.', 'rows': [('pt', 7, 9, {'note': 1})],
         'qfigure': _FIG6, 'topic': P + '5-1'},
        {'stem': _PIN,
         'question': 'Copy the diagram and complete it to show how the two rays are reflected and then meet at the head '
                     'of the image pin.',
         'rows': [('any', [8, 9], 2, [6, 3])],
         'note': 'The scheme prices the two rays "first ray drawn correctly …6, second ray drawn correctly …3".',
         'qfigure': _FIG6,
         'solution': {'page': 9, 'rect': (250, 455, 540, 545),
                      'alt': 'The marking scheme\'s Figure 6 completed: the ray from the head of the pin parallel to the '
                             'axis reflects back through F, and the ray through F reflects back parallel to the axis; '
                             'the two reflected rays, with arrowheads, meet below the axis at a dot, the head of the '
                             'image, joined to the axis by a short vertical line.'},
         'topic': P + '5-1'},
        {'stem': _PIN,
         'question': 'Give two differences between the properties of this image and the properties of images formed in '
                     'plane mirrors.',
         'rows': [('ask', 6, {'note': 'The scheme\'s table of the two images\' properties is shown below, priced "first '
                                      'line correct …5, second line correct …1".'})],
         'note': 'The scheme adds "Take order of question if candidate does not indicate which properties are '
                 'associated with which type of mirror".',
         'qfigure': _FIG6,
         'solution': {'page': 10, 'rect': (45, 92, 545, 195.5),
                      'alt': 'The marking scheme\'s table, two columns. This image in concave mirror: real; inverted or '
                             'upside down; diminished or smaller than object; image distance and object distance '
                             'differ. Images in plane mirrors: virtual or imaginary; erect or right side up; same size '
                             'as object or unmagnified; same distance behind mirror as object is in front. Then: first '
                             'line correct …5, second line correct …1.'},
         'topic': P + '5-1'}],
        'picture': False},
    # The uses: "Give one use for (i) a plane mirror, (ii) a curved mirror.", each "6". (i)'s line is refused by the
    # reader (its cell's run crosses Q3's unpriced closing lines), so the two cannot be one card: a card each.
    'Q3(i)': {'question': 'Give one use for (i) a plane mirror,', 'stem': [], 'rows': [('pt', [0, 1], 6)],
              'topic': P + '5-1'},
    'Q3(ii)': {'stem': ['Give one use for'], 'rows': [('pt', [0, 1, 2], 6)], 'topic': P + '5-1'},

    # ---------------------------------------------------------------- Q4 --
    'Q4(i)': {'topic': P + '1-2'},
    # (ii) and the six asks printed after it, each with its own tariff ("3"; "6, 4×3" and "3×3" under the paper's
    # (27); "5×3" under (15); "6", "6", "6" under (18)): a card each. The completed statement is set in large type the
    # reader does not read as words: the matching's options are the five terms of the paper's list (reprint line 3).
    'Q4(ii)': {'split': [
        {'stem': ['Water freezes to form ice.', 'At what temperature does pure water freeze on the'],
         'question': 'Kelvin scale?', 'rows': [('pt', 0, 3)], 'topic': P + '1-2'},
        {'stem': [], 'question': '‘The ……… of a fixed ……… of gas is ……… to the absolute ……… at a constant ………’. The following '
                     'terms are missing from the statement of Charles’ law given above: mass volume pressure '
                     'temperature directly proportional Copy and complete this statement of Charles’ law in your '
                     'answerbook.',
         'rows': [('rpwords', [(3, 1), (3, 2), (3, 3), (3, 4), (3, 5, 6)], 5, [6, 3, 3, 3, 3])],
         'note': 'The scheme prices the statement "first correct …6, next four correct…4×3"; its completed statement '
                 'is shown below.',
         'solution': {'page': 11, 'rect': (45, 232, 545, 296),
                      'alt': 'The marking scheme\'s completed statement, the filled-in words in large type: The volume '
                             'of a fixed mass of gas is (directly) proportional to the absolute temperature at a '
                             'constant pressure. Then: first correct …6, next four correct…4×3.'},
         'topic': P + '1-3'},
        {'stem': ['A balloon containing 100 cm3 of neon gas at 300 K was cooled to 150 K.'],
         'question': 'Use Charles’ law to predict the new volume of the gas in the balloon at 150 K.',
         'rows': [('pt', 4, 3), ('pt', 5, 3), ('pt', 6, 3, {'note': 0})], 'topic': P + '1-3'},
        {'stem': _GASDATA, 'question': 'Draw a graph of pressure (y‐axis) against volume (x‐axis).',
         'rows': [('crit', 7, 3), ('crit', 8, 3), ('crit', 9, 3), ('crit', 10, 3), ('crit', 11, 3, {'note': 1})],
         'qfigure': _GAS, 'topic': P + '1-3'},
        {'stem': _GASDATA,
         'question': 'Use your graph to estimate the pressure of this gas when it occupies a volume of 1.5 litres at '
                     'temperature T.',
         'rows': [('pt', 12, 6)], 'qfigure': _GAS, 'topic': P + '1-3'},
        {'stem': [], 'question': 'Which Irish scientist has a gas law named in recognition of his work examining the relationship '
                     'between the pressure and the volume of a gas at constant temperature?',
         'rows': [('pt', 13, 6)], 'topic': P + '1-3'},
        {'stem': [], 'question': 'What term describes the gas which obeys the gas laws at all temperatures and pressures?',
         'rows': [('pt', 14, 6, {'note': 2})], 'topic': P + '1-3'}],
        'picture': False},

    # ---------------------------------------------------------------- Q5 --
    # Two wordings, "//" between the first and last lines' halves, each line "…3": each a route.
    'Q5(a)': {'rows': [('pt', 0, 3, {'piece': 1, 'route': 'A'}), ('pt', 1, 3, {'route': 'A'}),
                       ('pt', 2, 3, {'piece': 1, 'route': 'A', 'note': 0}),
                       ('pt', 0, 3, {'piece': 2, 'route': 'B'}), ('pt', 1, 3, {'route': 'B'}),
                       ('pt', 2, 3, {'piece': 2, 'route': 'B', 'note': 0})]},
    'Q5(a)(i)': {'stem': _FIG7 + ['Calculate']},
    'Q5(a)(ii)': {'stem': _FIG7 + ['Calculate'], 'topic': P + '6-11'},
    # (iii) and the two asks printed after the paper's (18), each with its own tariff ("3"; "6" and "6, 3" under (15)).
    'Q5(a)(iii)': {'split': [
        {'stem': _FIG7 + ['Calculate'], 'question': 'the voltage across A.', 'rows': [('pt', 0, 3, {'note': 0})],
         'topic': P + '6-11'},
        {'stem': [], 'question': 'Name a device used to measure electric current.', 'rows': [('pt', 1, 6)],
         'picture': False, 'topic': P + '6-8'},
        {'stem': [], 'question': 'Give two effects of an electric current.',
         'rows': [('any', [2], 2, [6, 3], {'sep': '/'})], 'picture': False, 'topic': P + '6-12'}]},
    # Figure 8 is part of an energy label; its figure, 280 units a year, is in the words.
    'Q5(b)': {'groups': [{'picture': False}, {'picture': False, 'topic': P + '6-13'},
                         {'picture': False, 'topic': P + '6-13'}, {'picture': False, 'topic': P + '6-13'}]},

    # ---------------------------------------------------------------- Q6 --
    # Two asks, a card each ("2×3", "2×3"). The principle is printed in three wordings side by side, "//" between them,
    # each half "…3": each wording is a route.
    'Q6(a)': {'split': [
        {'question': 'What is meant by momentum?', 'rows': [('pt', 0, 3), ('pt', 1, 3)]},
        {'question': 'State the principle of conservation of momentum.',
         'rows': [('pt', 2, 3, {'piece': 1, 'route': 'A'}), ('pt', 5, 3, {'piece': 1, 'route': 'A'}),
                  ('pt', 3, 3, {'piece': 1, 'route': 'B'}), ('pt', 5, 3, {'piece': 2, 'route': 'B'}),
                  ('pt', 4, 3, {'route': 'C'}), ('pt', 5, 3, {'piece': 3, 'route': 'C'})],
         'note': 'The scheme adds "[when no external force acts or in a closed system omitted (–1)]", "[the rate of '
                 'change of momentum is proportional to the applied force, allow…3]" and "[principle of conservation '
                 'of energy, allow…3]".'}],
        'topic': P + '0-3'},
    # Line 2, "*Penalise once only ...", is the scheme's note on the unit deduction.
    'Q6(a)(ii)': {'rows': [('pt', 0, 3), ('pt', 1, 3, {'note': 0})],
                  'note': 'The scheme adds "*Penalise once only for no unit or incorrect unit for momentum '
                          'throughout."'},
    'Q6(a)(iii)': {'rows': [('pt', 0, 3), ('pt', 1, 3), ('pt', 2, 3, {'note': 0})]},
    # The matching ("7×3") and the uses ("9, 3"), a card each. The scheme's completed table is not read as lines: the
    # matching's options are the seven terms of the paper's list (reprint lines 9 to 11), the table shown.
    'Q6(b)': {'split': [
        {'stem': ['Natural radioactivity is a process that was discovered in the late nineteenth century by the French '
                  'scientist Henri Becquerel.', 'Consider the descriptions in the table:'],
         'question': 'In your answerbook match each term below with its description (A, B, C, D, E, F or G) in the '
                     'table. alpha electron photographic films gamma half-life isotopes nucleus',
         'rows': [('rpwords', [(9, 1), (9, 2), (9, 3, 4), (10, 1), (10, 2), (10, 3), (11, 1)], 7, [3] * 7)],
         'note': 'The scheme prices the matching "7×3", 3 marks for each correct match; its completed table is shown '
                 'below.',
         'picture': False,
         'qfigure': {'page': 5, 'rect': (108, 440, 512, 616),
                     'alt': 'The paper\'s table for Q6(b): seven descriptions lettered A to G. A, unstable part of a '
                            'radioactive atom; B, subatomic particle emitted during β-decay; C, time taken for 50% of a '
                            'radioactive species in a sample to decay; D, type of radiation stopped by paper and thin '
                            'sheets of metal; E, used to monitor exposure to radioactivity; F, atoms differing only in '
                            'the number of neutrons; G, type of radiation undeflected in a magnetic field.'},
         'solution': {'page': 14, 'rect': (72, 377, 540, 518),
                      'alt': 'The marking scheme\'s completed matching, as two tables. By letter: A nucleus, B '
                             'electron, C half-life, D alpha, E photographic films, F isotopes, G gamma. By term: gamma '
                             'G, electron B, photographic films E, alpha D, half-life C, isotopes F, nucleus A. Then '
                             '"… 7×3".'}},
        {'stem': [], 'question': 'Give two uses of radioactive materials.',
         'rows': [('any', [1, 2, 3], 2, [9, 3], {'sep': '/'})], 'picture': False, 'topic': P + '7-8'}],
        'topic': P + '7-6'},
    # Five asks, a card each ("6, 3"; "6"; "6" and "6" under the paper's (12); "6"). The scheme reprints the underlined
    # "wavelength" as a line of its own, read as a sixth ask. It rewords two asks ("State one distinguishing property",
    # "is composed of"): the paper's words.
    'Q6(c)': {'split': [
        {'question': 'Figure 10 shows some regions of the electromagnetic spectrum in order of increasing wavelength. '
                     'Explain, with the aid of a diagram, the underlined term.',
         'rows': [('pt', [0, 1], 6), ('crit', 2, 3, {'note': 0})], 'picture': False,
         'qfigure': {'page': 6, 'rect': (80, 56, 545, 218),
                     'alt': 'The paper\'s Q6(c): Figure 10 shows some regions of the electromagnetic spectrum in order '
                            'of increasing wavelength, the word wavelength underlined. Explain, with the aid of a '
                            'diagram, the underlined term. (9). Below, Figure 10: a strip of five boxes, X-rays, A, '
                            'Visible light, B, Microwaves, over an arrow pointing right labelled increasing '
                            'wavelength.'},
         'solution': {'page': 15, 'rect': (195, 272, 320, 322),
                      'alt': 'The marking scheme\'s diagram: a wave drawn as a smooth curve with two crests, and a '
                             'double-headed arrow labelled wavelength from the top of one crest to the top of the '
                             'next.'},
         'topic': P + '3-0'},
        {'question': 'Give one distinguishing property common to all the waves of the electromagnetic spectrum.',
         'rows': [('pt', 3, 6, {'note': 1})], 'picture': False},
        {'stem': ['Figure 10 shows some regions of the electromagnetic spectrum in order of increasing wavelength.'],
         'question': 'Identify the type of electromagnetic radiation found at A.', 'rows': [('pt', 4, 6)],
         'picture': False, 'qfigure': _FIG10},
        {'stem': ['Figure 10 shows some regions of the electromagnetic spectrum in order of increasing wavelength.'],
         'question': 'Give one characteristic property of the type of electromagnetic radiation found at B.',
         'rows': [('pt', 5, 6, {'note': 'The scheme adds "[Allow correct property for uv if infrared given for A …6]" '
                                        'and "[Infra-red given as answer – allow …3]".'})],
         'picture': False, 'qfigure': _FIG10},
        {'question': 'How would you show that visible light consists of different wavelengths?', 'rows': [('pt', 6, 6)],
         'picture': False, 'topic': P + '5-7'}],
        'topic': P + '5-9'},
    # Coulomb's law ("3×3": three halves "…3", or the formula "....9", "or" between them, each a route) and the table
    # ("4×3", answered in the scheme's table the reader does not read as lines: an 'ask' row, the table shown), a card
    # each. (i) and (ii), priced together by "first correct…9, second correct…3", have no card: the reader draws the
    # letter into their joint (Figure 11's labels, "rod A rod B", are read as a line before (i)), so a ledger entry for
    # the letter dissolves the joint (left for the reader).
    'Q6(d)': {'split': [
        {'question': 'State Coulomb’s law of electrical forces.',
         'rows': [('pt', 0, 3, {'route': 'A'}), ('pt', 1, 3, {'route': 'A'}), ('pt', 2, 3, {'route': 'A'}),
                  ('pt', 4, 9, {'route': 'B'})], 'picture': False},
        {'stem': ['Figure 11 shows two freely‐suspended rods which are charged.'],
         'question': 'Copy and complete the table below to show the possible interactions between the rods depending '
                     'on their net charges.',
         'rows': [('ask', 12, {'note': 'This row is the table: the scheme\'s completed table is shown below, priced '
                                       '"4×3".'})],
         'picture': False,
         'qfigure': {'page': 6, 'rect': (100, 522, 545, 663),
                     'alt': 'The paper\'s table for Q6(d), three columns: charge on rod A, charge on rod B, force '
                            'between rods. Row 1: positive, blank, repulsive. Row 2: negative, blank, attractive. Row '
                            '3: negative, negative, blank. Row 4: positive, blank, attractive.'},
         'solution': {'page': 16, 'rect': (102, 452, 544, 584),
                      'alt': 'The marking scheme\'s completed table, the filled-in answers in large type. Row 1: '
                             'positive, positive, repulsive. Row 2: negative, positive, attractive. Row 3: negative, '
                             'negative, repulsive. Row 4: positive, negative, attractive.'}}],
        'topic': P + '6-4'},
    # (i) and (ii), priced together "first correct…9, second correct…3": the reader's joint card, filed at (i). The
    # scheme rewords (i) ("one of the charges is doubled"): its words are the paper's. Its stem is the figure's
    # statement and the lead-in, not the table's ask printed between them.
    'Q6(d)(i)': {'words': '(i) the charge on one of the rods is doubled',
                 'stem': ['Figure 11 shows two freely‐suspended rods which are charged.',
                          'If the original force between the two rods is 0.02 N calculate the size of the force when']},

    # ---------------------------------------------------------------- Q7 --
    'Q7(a)': {'picture': False},
    # The nuclide ³¹₁₅P is lost in the paper's text layer: the ask is lifted to its comma and the line shown.
    'Q7(b)': {'question': 'How many neutrons has an atom of phosphorus,',
              'qfigure': {'page': 7, 'rect': (108, 172, 420, 198),
                          'alt': 'The paper\'s line for Q7(b), ending with the nuclide: P with mass number 31 and '
                                 'atomic number 15.'}},
    'Q7(e)': {'picture': False},
    'Q7(f)': {'picture': False},
    'Q7(i)': {'topic': P + '8-5'},
    # The scheme prints the completed equation (line 0), then "CO₂ …3" and "balanced …3".
    'Q7(k)': {'rows': [('pt', 1, 3), ('pt', 0, 3, {'note': 'The scheme gives these marks for "balanced".'})],
              'picture': False},
    # The data bracket (line 0) is read as an answer line, its cell the ask's tariff "2×3".
    'Q7(l)': {'question': 'Calculate the number of molecules in 4.5 moles of a gas. [Avogadro constant = 6.0 × 1023 '
                          'mol–1]',
              'rows': [('pt', 1, 3), ('pt', 2, 3)], 'topic': P + '8-5'},
    # Line 1, "Figure 14", is the caption of the scheme's drawing. Figure 14 is one of three figures on the page.
    'Q7(o)': {'rows': [('pt', 0, 6, {'note': 0})], 'picture': False,
              'qfigure': {'page': 7, 'rect': (458, 592, 548, 690),
                          'alt': 'Figure 14: a regular hexagon with a circle drawn inside it.'},
              'topic': P + '8-4'},

    # ---------------------------------------------------------------- Q8 --
    # Three cards for the four asks before (i) (each "6"): "Give a reason for your answer." points back at the group
    # (under the paper's (24)). The paper prints "Formula and Tables booklet". Figure 15 is a logo.
    'Q8': {'split': [
        {'question': 'What is an element?', 'rows': [('pt', [0, 1], 6)]},
        {'question': 'Which group of elements in the periodic table on page 79 of the Formula and Tables booklet is '
                     'chemically unreactive? Give a reason for your answer.',
         'rows': [('pt', 2, 6), ('pt', [3, 4], 6, {'note': 'The scheme adds "[Allow ‘full outer shell’.]" and "[Allow '
                                                           '‘outer’ for ‘valence’.]".'})]},
        {'question': 'What is a molecule?', 'rows': [('pt', [5, 6], 6)]}],
        'picture': False, 'topic': P + '8-0'},
    # (i) to (iv) are census leaves, each "6". "A," and "B." alone lift from elsewhere on the paper: (i) and (iii) are
    # asked from their lead-in, (ii) in the reader's own lift under its lead-in.
    'Q8(i)': {'stem': [_AB_STEM], 'question': 'What name is given to the type of chemical bonding shown in (i) A,',
              'picture': False, 'qfigure': _AB},
    'Q8(ii)': {'stem': [_AB_STEM, 'What name is given to the type of chemical bonding shown in'], 'picture': False,
               'qfigure': _AB},
    'Q8(iii)': {'stem': [_AB_STEM],
                'question': 'Give an example of a substance containing the type of bonding shown in (iii) A,',
                'picture': False, 'qfigure': _AB},
    # (iv) and the asks printed after it, each "6": B's example, the state with its reason (under the paper's (12)),
    # the condition (6).
    'Q8(iv)': {'split': [
        {'stem': [_AB_STEM, 'Give an example of a substance containing the type of bonding shown in'],
         'question': 'B.', 'rows': [('pt', 0, 6)], 'picture': False, 'qfigure': _AB},
        {'stem': [_AB_STEM],
         'question': 'Is a substance with the type of bonding shown in B likely to be a solid, or a liquid, or a gas, at '
                     'room temperature? Give a reason for your answer.', 'rows': [('pt', 1, 6), ('pt', 2, 6)],
         'picture': False, 'qfigure': _AB},
        {'stem': [_AB_STEM], 'question': 'Substances with the type of bonding shown in B conduct electricity under certain conditions. '
                     'State one of these conditions.', 'rows': [('pt', 3, 6)], 'picture': False, 'qfigure': _AB}],
        'topic': P + '8-1'},

    # ---------------------------------------------------------------- Q9 --
    # (ii) and the four asks printed after the paper's (12), each with its own tariff ("2×3"; "9, 3"; "3" and "6"
    # under (9); "6"). The paper prints "(12)" between "the following equation:" and the equation: the equation is
    # shown as a crop. (i)'s definition is the letter's card (the census holds Q9(a) whole); (ii)'s is refused by the
    # reader for its further asks, so it is not merged into the letter's card.
    # (The census holds Q9(a) whole, (i) and (ii) printed inside its sentence: the asks after them are the letter's,
    # filed at Q9(a).)
    'Q9(a)(ii)': {'split': [
        {'stem': ['Give the Brønsted‐Lowry definition of'], 'question': 'a base.', 'roman': 'ii',
         'rows': [('pt', 0, 3), ('pt', 1, 3, {'note': 0})]},
        {'question': 'Identify the two bases in the following equation:', 'rows': [('any', [2, 3], 2, [9, 3])],
         'at': 'Q9(a)',
         'qfigure': {'page': 8, 'rect': (108, 528, 470, 548),
                     'alt': 'The paper\'s equation for Q9(a): HSO4 minus plus OH minus, an equilibrium arrow, SO4 two '
                            'minus plus H2O.'}},
        {'question': 'What is meant by an acid‐base conjugate pair?', 'rows': [('pt', 5, 3)], 'at': 'Q9(a)'},
        {'stem': ['HSO4– + OH– ⇌ SO42– + H2O'],
         'question': 'Give an example of an acid‐base conjugate pair from the equation above.', 'rows': [('pt', 6, 6)],
         'at': 'Q9(a)'},
        {'question': 'What term describes an acid which fully dissociates in water?', 'rows': [('pt', 7, 6)],
         'at': 'Q9(a)'}],
        'picture': False, 'topic': P + '8-2'},
    # (i)-(ii) are the reader's joint ("first correct…9, second correct...3"), (ii) asked in its own words. The two asks
    # printed after the paper's (18), the equation ("2×3") and the oxidising agent (the scheme's "(iv)", "3"), are
    # (ii)'s further asks, a card each: the equation's card needs no stem, the agent's the equation it asks about.
    'Q9(b)(ii)': {'words': '(ii) 2KI + Cl2 → 2KCl + I2',
                  'groups': [{'stem': [], 'picture': False},
                             {'stem': ['HCl + Mg → _____ + _____'], 'picture': False}]},

    # ---------------------------------------------------------------- Q10 --
    'Q10(c)': {'note': 'The scheme adds "[Deionised or distilled omitted ...(–1)]".'},
    'Q10(e)': {'qfigure': {'page': 9, 'rect': (55, 184, 418, 216),
                           'alt': 'The paper\'s sentence for Q10: A burette was prepared and filled with a standard '
                                  'solution of 0.18 M hydrochloric acid (HCl). The words standard solution are '
                                  'underlined.'}},
    # "Using the data above": the volume of KOH, the acid's concentration, the average titre and the equation. Two
    # routes, "or" between them, each "3×3". The first route's formula is a stacked fraction the text layer reads as
    # "(V₁M ₁)/n ⁼ (V₂ M ₂)/n" over "1 2": its substituted form is the row, at the formula's 3 and the substitution's 3,
    # and the working is shown.
    'Q10(j)': {'stem': ['Figure 16 shows pieces of glassware A and B. B was used to deliver exactly 20 cm3 of a solution '
                        'of potassium hydroxide (KOH) into A in preparation for a titration.',
                        'A burette was prepared and filled with a standard solution of 0.18 M hydrochloric acid (HCl).',
                        'The average volume of HCl added to A was 17.8 cm3.',
                        'The equation for the reaction between hydrochloric acid and potassium hydroxide is: HCl + KOH '
                        '→ KCl + H2O'],
               'rows': [('pt', 2, 6, {'route': 'A', 'note': 'The scheme gives 3 marks for the formula, shown below, '
                                                            'and 3 for these values substituted into it.'}),
                        ('pt', 3, 3, {'route': 'A', 'note': 0}),
                        ('pt', 5, 3, {'route': 'B'}), ('pt', 6, 3, {'route': 'B'}), ('pt', 7, 3, {'route': 'B'})],
               'solution': {'page': 22, 'rect': (45, 98, 545, 270),
                            'alt': 'The marking scheme\'s two methods. First: V1M1/n1 = V2M2/n2, …3; (17.8 × 0.18)/1 = '
                                   '(20 × M2)/1, …3; (M2 =) 0.16 – 0.1602 (mole/l), …3; [correct formula, incorrect '
                                   'substitution …6 max]. Or: moles of HCl used = (17.8 × 0.18)/1000, …3; (moles HCl '
                                   'used) = 0.0032, …3; 0.0032 moles of KOH in 20.0 cm3 ⇒ (0.0032 × 1000)/20 = 0.16 '
                                   '(moles/L) [0.16 – 0.1602 M], …3.'}},

    # ---------------------------------------------------------------- Q11 --
    # Eight cards, one per ask (the two underlined terms are one ask, "5, 1" and "6"; the paper's (24), (6), (9), (6),
    # (12), (9)). The sketch is answered with a drawing ('ask', shown).
    'Q11': {'split': [
        {'stem': _ETH, 'question': 'Explain the underlined terms.',
         'rows': [('pt', 0, 5), ('pt', 1, 1), ('any', [2, 3, 4, 5], 1, [6], {'sep': '/'})],
         'note': 'The scheme answers "hydrocarbon:" with "compound of carbon and hydrogen …5, only …1", and "homologous '
                 'series:" with four wordings, "any one…6".',
         'qfigure': {'page': 9, 'rect': (80, 466, 545, 485),
                     'alt': 'The paper\'s sentence for Q11: Ethene (C2H4) is a hydrocarbon and is the first member of a '
                            'particular homologous series. The words hydrocarbon and homologous series are '
                            'underlined.'}},
        {'stem': _ETH, 'question': 'To which homologous series does ethene belong?', 'rows': [('pt', 7, 6)]},
        {'question': 'Sketch the structure of ethene to show all of its atoms and all of its bonds.',
         'rows': [('ask', 6, {'note': 'The scheme draws the structure, shown below, and prices it "…6".'})],
         'solution': {'page': 23, 'rect': (52, 296, 200, 404),
                      'alt': 'The marking scheme\'s structure of ethene: two C atoms joined by a double line, each '
                             'joined by a single line to two H atoms, one up and one down.'}},
        {'stem': ['Methane (CH4) is also a hydrocarbon.'],
         'question': 'Explain why it is not a member of the same homologous series as ethene.',
         'rows': [('pt', [8, 9], 6)]},
        {'stem': _FIG17,
         'question': 'Explain, using a diagram, what additional apparatus must be added at X to collect the gas.',
         'rows': [('pt', 10, 9, {'route': 'A'}),
                  ('crit', 11, 3, {'route': 'B'}), ('crit', 12, 3, {'route': 'B'}), ('crit', 13, 3, {'route': 'B'})],
         'note': 'The scheme prices the description "…9", or its diagram\'s three labelled parts "…3" each.',
         'picture': True,
         'solution': {'page': 23, 'rect': (55, 544, 222, 672),
                      'alt': 'The marking scheme\'s diagram: a delivery tube from the left bends down into a trough of '
                             'water and turns up under an upturned test tube standing in the water; bubbles rise in '
                             'the tube.'}},
        {'stem': _FIG17, 'question': 'What chemical is used as the catalyst C?', 'rows': [('pt', 14, 6, {'note': 0})],
         'picture': True},
        {'stem': ['When separate samples of methane and ethene are burned in excess oxygen the same two products are '
                  'formed.'],
         'question': 'Give the chemical formulae for both products.', 'rows': [('pt', 15, 6), ('pt', 16, 6, {'note': 1})]},
        {'question': 'How could you distinguish between methane and ethene using bromine solution?',
         'rows': [('any', [17, 18, [19, 20]], 2, [6, 3], {'sep': '/'})],
         'note': 'The scheme prices the test "first point …6, second correct…3".'}],
        'picture': False, 'topic': P + '8-4'},

    # ---------------------------------------------------------------- Q12 --
    # Figure 18 is the dashboard display; its 88 g is in the words. The data the paper prints after (iii) serve (i)
    # and (iii): shown as a crop (lifted alone, it loses its opening bracket).
    'Q12(a)(i)': {'picture': False, 'qfigure': _CO2DATA, 'topic': P + '8-5'},
    'Q12(a)(ii)': {'picture': False, 'topic': P + '8-5'},
    # The data bracket printed after (iii) is read as a note of (iii)'s.
    'Q12(a)(iii)': {'rows': [('pt', 0, 3), ('pt', 1, 3)], 'picture': False, 'qfigure': _CO2DATA, 'topic': P + '8-5'},
    'Q12(a)(iv)': {'picture': False, 'topic': P + '8-5'},
    'Q12(a)(v)': {'picture': False, 'topic': P + '8-5'},
    'Q12(b)': {'picture': False},
    'Q12(b)(i)': {'picture': False},
    'Q12(b)(ii)': {'picture': False},
    'Q12(b)(iii)': {'picture': False},
    # The underlined term ("6") and the table ("2×5, 4×2", answered in a table the reader does not read as lines: an
    # 'ask' row, the table shown), a card each. The bond angles, (i) and (ii) priced together by "first correct…6,
    # second correct…3", have no card: their joint is filed at (i), which has no words of its own (the romans are
    # printed inline in its lead-in), and a ledger cannot give them (left for the reader).
    'Q12(c)': {'split': [
        {'stem': ['The shape of a molecule can be predicted from the number of bond pairs of electrons and the number '
                  'of lone pairs of electrons around the central atom.'],
         'question': 'Explain the underlined term.', 'rows': [('pt', 0, 6)],
         'qfigure': {'page': 11, 'rect': (108, 56, 545, 88),
                     'alt': 'The paper\'s sentence for Q12(c): The shape of a molecule can be predicted from the number '
                            'of bond pairs of electrons and the number of lone pairs of electrons around the central '
                            'atom. The words lone pairs are underlined.'}},
        {'question': 'Copy the table below and complete it by filling in the missing information.',
         'rows': [('ask', 18, {'note': 'This row is the table: the scheme\'s completed table is shown below, priced '
                                       '"2×5, 4×2" ("first two correct responses…2×5, then…5×2").'})],
         'qfigure': {'page': 11, 'rect': (95, 150, 505, 306),
                     'alt': 'The paper\'s table for Q12(c), four columns: molecule, number of bond pairs of electrons, '
                            'number of lone pairs of electrons, shape. BF3: blank, 0, blank. CH4: blank, 0, '
                            'tetrahedral. H2O: 2, blank, blank. NH3: blank, 1, pyramidal.'},
         'solution': {'page': 26, 'rect': (88, 343, 545, 544),
                      'alt': 'The marking scheme\'s completed table, the filled-in answers in large type. BF3: 3, 0, '
                             'trigonal. CH4: 4, 0, tetrahedral. H2O: 2, 2, v-shaped (allow planar or bent). NH3: 3, 1, '
                             'pyramidal. Then: first two correct responses…2×5, then…5×2.'}}],
        'picture': False, 'topic': P + '8-1'},
}

"""Physics and Chemistry 2018 Ordinary Level: the units the scheme's cells do not settle on their own.

Read against the scheme (2018-ol.pdf, 24 pages, marking pages 5 to 23, the older layout: the question reprinted in
bold with its tariff at the right margin, each answer line priced at its end "…3") and the paper (12 pages), each
region rendered and looked at on 11 December 2026. Every row is a line, or a piece of a line, the scheme prints;
every mark is the scheme's cell.

Parts holding several asks each priced with its own tariff are one card per ask (ruling of 10 Dec 2026): a 'split'
list gives each card's words, lifted from the paper, and its rows; 'split': 'asks' where the reader cuts them on its
own. An ask that only points back at the one before it ("Explain your answer.", "Give a reason for your answer.") is
carded with that ask, where no mark the paper prints separates them. Asks the scheme prices together with one
closing ("first correct …9, second correct …3, third correct …3" over three asks) stay one card.

Asks printed before the romans the census counts, or in a letter the census holds whole (its romans printed inside
one sentence), are the question's or letter's own: their cards are filed there ('at'), a roman's own card at the
roman ('roman'). Reader pass 4 (11 Dec) read the "N×M" tariffs over inline romans one per roman (Q3, Q6(a)), Q6(c)'s
unclosed note and its closing "first two correct 2×6, third correct …3", and Question 3 into the census.
"""
P = 'physics-and-chemistry-'

_G = 'acceleration due to gravity, g = 9.8 m s–2]'
_DIVER = 'Figure 4 shows a diver of mass 60 kg about to step off a platform and drop into a pool which is 7.5 m below.'
_DROP = 'At an instant during the drop the diver’s potential energy is 3,660 J. Calculate'

_F5 = {'page': 3, 'rect': (371, 436, 564, 550),
       'alt': 'Figure 5: a ray of light, with an arrowhead, enters the left face of a triangular prism and travels down '
              'through it to the base, where it leaves the point of contact upward to the right with another '
              'arrowhead. A is the angle between the incoming ray and a line drawn across the left face where the ray '
              'enters; B is the angle inside the prism between the ray and that line; D is the angle between the ray '
              'and a vertical line standing on the base where the ray meets it; C labels that point on the base.',
       'labels': [('A', 'the angle between the incoming ray and the line drawn across the left face', True),
                  ('B', 'the angle inside the prism between the ray and the line drawn across the left face', True),
                  ('C', 'the point on the base of the prism where the ray meets it', True),
                  ('D', 'the angle between the ray and the vertical line at the point on the base', True)]}
_F6 = {'page': 3, 'rect': (305, 670, 558, 782),
       'alt': 'Figure 6: a convex lens standing upright on a horizontal principal axis, with two points marked on the '
              'axis to its left: 2F, further from the lens, and F, nearer to it.'}
_F8 = {'page': 4, 'rect': (100, 399, 340, 488),
       'alt': 'Figure 8: a transformer drawn as a square frame with a coil of wire wound round its left side, joined to '
              'two leads labelled input, and a coil wound round its right side, joined to two leads labelled output. A '
              'points to the left coil, B to the right coil and C to the top of the frame.',
       'labels': [('A', 'the coil wound round the left side of the frame, on the input side', True),
                  ('B', 'the coil wound round the right side of the frame, on the output side', True),
                  ('C', 'the square frame that both coils are wound on', True)]}
_F9 = {'page': 4, 'rect': (405, 565, 552, 668),
       'alt': 'Figure 9: a circuit drawn as a rectangle with a 9 V battery in its top wire and two 150 Ω resistors one '
              'after the other in its bottom wire.'}
_F15 = {'page': 8, 'rect': (346, 538, 574, 762),
        'alt': 'Figure 15: a beaker of acidified water with two upturned tubes standing in it, each over an electrode at '
               'its foot; the electrode on the left is labelled A and the one on the right B. Wires run down from the '
               'electrodes to a battery drawn below, its + side on the left, under A, and its – side on the right, '
               'under B.',
        'labels': [('A', 'the electrode on the left, wired to the battery\'s + side', True),
                   ('B', 'the electrode on the right, wired to the battery\'s – side', True)]}
_F16 = {'page': 9, 'rect': (440, 116, 576, 252),
        'alt': 'Figure 16: three pieces of apparatus side by side: A, a long thin glass tube with a bulb part-way down; '
               'B, a plastic bottle with a screw cap and a bent spout; C, a cone-shaped glass flask with a narrow neck.',
        'labels': [('A', 'the long thin tube with a bulb part-way down, on the left', True),
                   ('B', 'the bottle with a screw cap and a bent spout, in the middle', True),
                   ('C', 'the cone-shaped flask with a narrow neck, on the right', True)]}
_HEAT = 'The equation for the heat of formation of the ketone found in nail polish remover is: 3C + ½O2 + 3H2 → ' \
        'CH3COCH3 ΔH = –249 kJ mol–1'
_AGNO3 = 'Silver nitrate (AgNO3) decomposes upon heating as shown in the equation: 2AgNO3 → 2Ag + 2NO2 + O2'

LEDGER = {
    # ---------------------------------------------------------------- Q1 --
    # Figure 1 is a photograph of the vacuum cleaner; the ask does not need it.
    'Q1(a)': {'picture': False},
    'Q1(b)': {'topic': P + '0-2'},
    # "above the ground" is no figure.
    'Q1(c)': {'picture': False},
    # Line 1, "Figure 2", is the scheme's caption; Figure 2 is one of three figures down the page's right side.
    'Q1(g)': {'rows': [('pt', 0, 6)], 'picture': False,
              'qfigure': {'page': 2, 'rect': (438, 338, 552, 412),
                          'alt': 'Figure 2: a wave drawn as a smooth curve with three crests; above it a double-headed '
                                 'arrow labelled X runs from the top of the first crest to the top of the second.',
                          'labels': [('X', 'the distance spanned by the double-headed arrow above the wave', True)]},
              'topic': P + '3-0'},
    'Q1(h)': {'topic': P + '6-13'},
    # The answer is a drawing: its two criteria ("…4", "…2"; line 0 ends on a stray "/"), the allowance, and the
    # scheme's figure. Lines 2 and 3 are the scheme's captions.
    'Q1(i)': {'rows': [('crit', 0, 4, {'piece': 1, 'sep': '/'}), ('crit', 1, 2, {'note': 0})],
              'picture': False,
              'qfigure': {'page': 2, 'rect': (438, 458, 552, 514),
                          'alt': 'Figure 3: a bar magnet drawn as a rectangle, its left half white and marked N, its '
                                 'right half grey and marked S.'},
              'solution': {'page': 5, 'rect': (268, 632, 472, 772),
                           'alt': 'The marking scheme\'s Figure 3 completed: the bar magnet, N on the left and S on the '
                                  'right, with curved field lines looping from the N end round to the S end above and '
                                  'below the magnet and lines spreading out from each end; the arrowheads point away '
                                  'from N and towards S.'},
              'topic': P + '6-14'},
    # The statement is printed in the ask.
    'Q1(j)': {'picture': False, 'topic': P + '6-15'},
    'Q1(k)': {'topic': P + '6-4'},
    # The list is printed in the ask.
    'Q1(m)': {'picture': False},

    # ---------------------------------------------------------------- Q2 --
    # The scheme reads Q2's two runs of romans as two units: (i) holds the potential energy's definition ("6") and the
    # kinetic energy at the instant ("9"); (ii) the kinetic energy's definition and every ask after it. A card per ask.
    # The definitions, the law and the platform's potential energy are printed before the romans the census counts
    # ("Calculate (i) the kinetic energy ..., (ii) the speed ..."): Q2's own asks, filed at Q2.
    'Q2(i)': {'split': [
        {'stem': [], 'question': 'What is meant by (i) potential energy,', 'rows': [('pt', 0, 6)], 'at': 'Q2'},
        {'stem': [_DIVER, 'At an instant during the drop the diver’s potential energy is 3,660 J.', _G],
         'question': 'Calculate (i) the kinetic energy of the diver at this instant',
         'rows': [('pt', 1, 9, {'note': 0})]}],
        'picture': False, 'topic': P + '0-9'},
    # The definition ("6"), the law ("2×3"), the potential energy gained ("6, 3"), the speed ("2×3"), the time to the
    # water (two routes, "9, 3 or 2×6", "or" between them) and the next dive: "Does the speed ... change?" ("6", no mark
    # printed at the end of its line) with its "Explain your answer." ("6"), one card, no mark printed between them.
    'Q2(ii)': {'split': [
        {'stem': ['What is meant by'], 'question': 'kinetic energy?', 'rows': [('pt', 0, 6)], 'at': 'Q2'},
        {'question': 'State the law of conservation of energy.', 'rows': [('pt', 1, 3), ('pt', 2, 3)], 'at': 'Q2'},
        {'stem': [_DIVER, _G],
         'question': 'What is the potential energy gained by the diver when she climbs on to the platform from pool '
                     'level?', 'rows': [('pt', 3, 6), ('pt', 4, 3, {'note': 0})], 'at': 'Q2'},
        {'stem': [_DIVER, _DROP], 'question': 'the speed of the diver at this instant.',
         'rows': [('pt', 5, 3), ('pt', 6, 3, {'note': 1})],
         'note': 'The scheme adds "[Where no marks awarded in (i) and (ii) allow 9 for (E =) = ½mv².]".'},
        {'stem': [_DIVER, _G],
         'question': 'Calculate how long it takes, from the instant she steps off the platform, for the diver to strike '
                     'the water 7.5 m below.',
         'rows': [('pt', 7, 9, {'route': 'A'}), ('pt', 8, 3, {'route': 'A', 'note': 3}),
                  ('pt', [10, 11], 6, {'route': 'B'}), ('pt', 12, 6, {'route': 'B'})],
         'note': 'The scheme adds "[Where no marks awarded for ‘how long’ allow 6 for any equation of motion, e.g. '
                 'v = u + at and s = vt, etc.]".', 'topic': P + '0-0'},
        {'stem': [_DIVER, 'The next dive is from the 10 m platform.'],
         'question': 'Does the speed at which she strikes the water change? Explain your answer.',
         'rows': [('pt', 13, 6, {'note': 'The scheme prints the tariff 6 beside this question and no mark at the end '
                                         'of its answer line.'}),
                  ('pt', [14, 15], 6)]}],
        'picture': False, 'topic': P + '0-9'},

    # ---------------------------------------------------------------- Q3 --
    # Two wordings, "//" between them, each half "…3": each is a route.
    'Q3': {'rows': [('pt', 0, 3, {'piece': 1, 'route': 'A'}), ('pt', 1, 3, {'piece': 1, 'route': 'A'}),
                    ('pt', 0, 3, {'piece': 2, 'route': 'B'}), ('pt', 1, 3, {'piece': 2, 'route': 'B'})],
           'note': 'The scheme adds "[reflection instead of refraction (–3)] [sines omitted (–3)]" and, where no other '
                   'marks are awarded, allows 3 for "the incident ray or beam, the refracted ray or beam and the normal '
                   'all lie in the same plane".',
           'topic': P + '5-2'},
    # (i) and (ii) are asked inline, "What name is given to (i) angle A, (ii) angle B?", each answer "…6".
    'Q3(i)': {'stem': ['Figure 5 shows the path of a laser passing through a transparent prism of refractive index 1.4.'],
              'question': 'What name is given to (i) angle A,', 'rows': [('pt', 0, 6)],
              'qfigure': _F5, 'picture': False, 'topic': P + '5-2'},
    # A card per ask: (ii) ("6", its item of the "2×6" over both romans) and the asks after it, each with its own
    # tariff ("6, 2×3", "2×3", "6", "9, 6" over the two lens asks priced together, "3×3"). The census holds Q3 whole:
    # the asks after the romans are Q3's own, filed there.
    'Q3(ii)': {'split': [
        {'stem': ['Figure 5 shows the path of a laser passing through a transparent prism of refractive index 1.4.',
                  'What name is given to'],
         'question': 'angle B?', 'rows': [('pt', 0, 6, {'note': 0})], 'qfigure': _F5, 'roman': 'ii'},
        {'stem': ['Figure 5 shows the path of a laser passing through a transparent prism of refractive index 1.4.'],
         'question': 'Using Snell’s law, calculate angle B if angle A is 35°.',
         'rows': [('pt', 1, 6), ('pt', 2, 3), ('pt', 3, 3, {'note': 1})], 'qfigure': _F5, 'at': 'Q3'},
        {'stem': ['Figure 5 shows the path of a laser passing through a transparent prism of refractive index 1.4.'],
         'question': 'Identify the phenomenon which occurs at C.', 'rows': [('pt', 4, 3), ('pt', 5, 3)],
         'qfigure': _F5, 'topic': P + '5-3', 'at': 'Q3'},
        {'stem': ['Figure 5 shows the path of a laser passing through a transparent prism of refractive index 1.4.'],
         'question': 'How does angle D compare in size with the critical angle for the material in the prism?',
         'rows': [('pt', 6, 6)], 'qfigure': _F5, 'topic': P + '5-3', 'at': 'Q3'},
        # The two asks are priced together, "first correct …9, second correct …6".
        {'stem': ['Figure 6 shows a convex lens on its principal axis and indicates the positions of the focus F and '
                  'the point 2F. A magnified real image is formed when an object is placed between F and 2F.'],
         'question': 'Identify where on the principal axis an object should be placed to form a magnified virtual '
                     'image. In what other way do these magnified images differ?',
         'rows': [('any', [7, 8], 2, [9, 6])],
         'note': 'The scheme prices the two asks together, "first correct …9, second correct …6", and adds "[may be '
                 'shown on diagram]".', 'qfigure': _F6, 'topic': P + '5-4', 'at': 'Q3'},
        {'question': 'Copy Figure 6 and show the formation of either a magnified real image or a magnified virtual '
                     'image.',
         'rows': [('crit', 10, 3), ('crit', 11, 3), ('pt', [12, 13], 3, {'note': 2})], 'qfigure': _F6, 'at': 'Q3',
         'solution': {'page': 8, 'rect': (60, 590, 500, 694),
                      'alt': 'The marking scheme\'s two completed Figure 6 drawings. Left: an upright arrow standing on '
                             'the axis between 2F and F; a ray from its tip runs parallel to the axis to the lens and '
                             'is bent down through the far side, a second ray passes through the centre of the lens, '
                             'and they meet below the axis on the far side at a larger, downward arrow. Right: a small '
                             'upright arrow standing between F and the lens; its two rays leave the lens spreading '
                             'apart, and dotted lines traced back from them meet at the tip of a larger upright arrow '
                             'standing on the same side as the object, further from the lens.'},
         'topic': P + '5-4'}],
        'picture': False, 'topic': P + '5-2'},

    # ---------------------------------------------------------------- Q4 --
    # The assumptions are one list, "/" between them, over four lines ("collisions" / "elastic ..." wraps): any two,
    # "…2×6". Brownian motion in two wordings, "//" between them, each part "…3": each wording a route.
    'Q4(a)': {'split': [
        {'question': 'State two assumptions of the kinetic theory of gases.',
         'rows': [('any', [[0, 1, 2, 3]], 2, [6, 6], {'sep': '/'})]},
        {'question': 'What is meant by Brownian motion?',
         'rows': [('pt', 5, 3, {'piece': 1, 'route': 'A'}), ('pt', 6, 3, {'piece': 1, 'route': 'A'}),
                  ('pt', 7, 3, {'piece': 1, 'route': 'A'}),
                  ('pt', 5, 3, {'piece': 2, 'route': 'B'}), ('pt', 6, 3, {'piece': 2, 'route': 'B'}),
                  ('pt', 7, 3, {'piece': 2, 'route': 'B'})],
         'note': 'The scheme adds "[Example only …3]".'},
        {'question': 'Describe an experiment to show Brownian motion.', 'rows': [('pt', 8, 6), ('pt', 9, 6)]}],
        'topic': P + '1-3'},
    # The underlined term ("2×3", the paper's sentence shown), the graph ("7×3") and the reading ("6"), a card each. The
    # graph's seven criteria are joined to six rows by its two axis labels (each "…3"; a card shows six rows at most).
    'Q4(b)': {'split': [
        {'stem': ['The resistance of a metal is an example of a thermometric property.'],
         'question': 'Explain the underlined term.', 'rows': [('pt', 0, 3), ('pt', 1, 3, {'note': 0})],
         'picture': False,
         'qfigure': {'page': 4, 'rect': (108, 120, 450, 139),
                     'alt': 'The paper\'s sentence for Q4(b): The resistance of a metal is an example of a thermometric '
                            'property. The words thermometric property are underlined.'}},
        {'stem': ['A student collected the following data for the resistance of a length of copper wire over a range '
                  'of temperatures:'],
         'question': 'Draw a graph of resistance (y‐axis) against temperature (x‐axis).',
         'rows': [('crit', [2, 3], 6, {'note': 'The scheme gives 3 marks for each axis\'s label, one line each.'}),
                  ('crit', 4, 3), ('crit', 5, 3), ('crit', 6, 3), ('crit', 7, 3), ('crit', 8, 3, {'note': 1})],
         'solution': {'page': 9, 'rect': (55, 568, 540, 708),
                      'alt': 'The marking scheme\'s two graphs of resistance (mΩ) against temperature (°C). Left: '
                             'resistance from 55 to 100 against temperature from 10 to 80, eight points from (10, 74) '
                             'to (80, 95) on a straight line. Right: resistance from 0 to 100 against temperature from '
                             '0 to 80, the same points on a straight line extended back to about 71 at 0 °C.'}},
        {'stem': ['A student collected the following data for the resistance of a length of copper wire over a range '
                  'of temperatures:'],
         'question': 'Using your graph estimate the resistance of the copper wire at 0 °C.',
         'rows': [('pt', 9, 6, {'note': 2})]}],
        'topic': P + '1-1'},

    # ---------------------------------------------------------------- Q5 --
    # Three asks priced together ("9, 2×3": "first correct …9, second corrrect …3, third correct…3"), one card on the
    # paper's (15); the parts A, B and C ("3×3") and the turns ("6, 3"), a card each. Figure 7 is a photograph of the
    # charger; the underlined term is shown in the paper's sentence.
    'Q5(a)': {'split': [
        {'stem': ['Figure 7 shows a mobile phone charger. It contains a transformer which connects to an alternating '
                  'current (a.c.) supply.'],
         'question': 'What is meant by the underlined term? Give one source of a.c. What is the purpose of a '
                     'transformer?',
         'rows': [('any', [0, 1, 2], 3, [9, 3, 3])],
         'note': 'The scheme prices the three asks together, "first correct …9, second correct …3, third correct …3".',
         'qfigure': {'page': 4, 'rect': (108, 326, 440, 358),
                     'alt': 'The paper\'s sentence for Q5(a): Figure 7 shows a mobile phone charger. It contains a '
                            'transformer which connects to an alternating current (a.c.) supply. The words alternating '
                            'current are underlined.'},
         'topic': P + '6-17'},
        {'stem': ['Figure 8 shows the main parts of a transformer.'],
         'question': 'Identify the parts labelled A, B and C.',
         'rows': [('pt', 4, 3), ('pt', 5, 3), ('pt', 6, 3)], 'qfigure': _F8},
        {'stem': ['Figure 8 shows the main parts of a transformer.',
                  'Part A has 4,600 turns and is connected to a 230 V a.c. supply.'],
         'question': 'If the output voltage is 5 V a.c. how many turns are required on Part B?',
         'rows': [('pt', 7, 6), ('pt', 8, 3)], 'qfigure': _F8}],
        'picture': False, 'topic': P + '6-18'},
    'Q5(b)': {'picture': False, 'qfigure': _F9},
    'Q5(b)(i)': {'picture': False, 'qfigure': _F9},
    'Q5(b)(ii)': {'picture': False, 'qfigure': _F9},
    # (iii) the power ("2×3") and the circuit, its tariff "2×3" read into the reprint ("that will conduct a larger
    # current. 2×3"): the paper's (6) after it. The scheme draws the circuit.
    'Q5(b)(iii)': {'split': [
        {'stem': ['Figure 9 shows two 150 Ω resistors connected to a 9 V d.c. supply.', 'Calculate'],
         'question': 'the power lost by the resistors.',
         'rows': [('pt', 0, 3), ('pt', 1, 3, {'note': 0})], 'qfigure': _F9},
        {'stem': ['Figure 9 shows two 150 Ω resistors connected to a 9 V d.c. supply.'],
         'question': 'Draw a circuit using the same components that will conduct a larger current.',
         'rows': [('crit', 2, 3), ('crit', 3, 3)], 'qfigure': _F9,
         'solution': {'page': 10, 'rect': (325, 600, 495, 732),
                      'alt': 'The marking scheme\'s circuit: a battery in the top wire of a rectangle and, below it, '
                             'the two resistors in parallel, one in an upper branch and one in a lower branch, the '
                             'branches joined at a dot on each side.'}}],
        'picture': False, 'topic': P + '6-11'},

    # ---------------------------------------------------------------- Q6 --
    # A card per ask: the principle (three wordings side by side, "//" between them, each part "…3": each a route) and
    # the unit ("3").
    'Q6(a)': {'split': [
        {'question': 'What is the principle of conservation of momentum?',
         'rows': [('pt', 0, 3, {'piece': 1, 'route': 'A'}), ('pt', 1, 3, {'route': 'A'}),
                  ('pt', 2, 3, {'piece': 1, 'route': 'A'}),
                  ('pt', 0, 3, {'piece': 2, 'route': 'B'}), ('pt', 1, 3, {'route': 'B'}),
                  ('pt', 2, 3, {'piece': 2, 'route': 'B'}),
                  ('pt', 0, 3, {'piece': 3, 'route': 'C'}), ('pt', 1, 3, {'route': 'C'}),
                  ('pt', 2, 3, {'piece': 3, 'route': 'C'})],
         'note': 'The scheme adds "[when no external force acts / in a closed system omitted (–1)]", "[the rate of '
                 'change of momentum is proportional to the applied force, allow…3]" and "[principle of conservation '
                 'of energy, allow…3]".'},
        {'question': 'Give the SI unit of momentum.', 'rows': [('pt', 3, 3)]}],
        'picture': False, 'topic': P + '0-3'},
    # The masses are asked inline, "What is the total mass of (i) trolley A and its baggage, (ii) trolley B ...?".
    'Q6(a)(i)': {'stem': ['Figure 10 shows two airport trolleys, each of mass 25 kg, on a smooth floor. Trolley A is '
                          'carrying a suitcase of mass 20 kg and trolley B is carrying a suitcase of mass 10 kg.'],
                 'question': 'What is the total mass of (i) trolley A and its baggage,', 'rows': [('pt', 0, 3)],
                 'picture': False, 'topic': P + '0-3'},
    # A card per ask: (ii) ("…3", its item of the "2×3" over both masses), the initial momentum ("2×3") and the speed
    # after ("3×3"). The census holds Q6(a) whole: the asks after the romans are the letter's, filed there.
    'Q6(a)(ii)': {'split': [
        {'stem': ['Figure 10 shows two airport trolleys, each of mass 25 kg, on a smooth floor. Trolley A is carrying '
                  'a suitcase of mass 20 kg and trolley B is carrying a suitcase of mass 10 kg.',
                  'What is the total mass of'],
         'question': 'trolley B and its baggage?', 'rows': [('pt', 0, 3)], 'roman': 'ii'},
        {'stem': ['Figure 10 shows two airport trolleys, each of mass 25 kg, on a smooth floor. Trolley A is carrying '
                  'a suitcase of mass 20 kg and trolley B is carrying a suitcase of mass 10 kg.',
                  'Trolley A moving at 2.2 m s–1 collides with trolley B which is at rest. After the collision they '
                  'connect and move together in the same direction.'],
         'question': 'Calculate the initial momentum of trolley A and its baggage.',
         'rows': [('pt', 1, 3), ('pt', 2, 3, {'note': 0})], 'at': 'Q6(a)'},
        {'stem': ['Figure 10 shows two airport trolleys, each of mass 25 kg, on a smooth floor. Trolley A is carrying '
                  'a suitcase of mass 20 kg and trolley B is carrying a suitcase of mass 10 kg.',
                  'Trolley A moving at 2.2 m s–1 collides with trolley B which is at rest. After the collision they '
                  'connect and move together in the same direction.'],
         'question': 'Use the principle of conservation of momentum to find the speed of the connected trolleys and '
                     'their baggage after the collision.',
         'rows': [('pt', 3, 3), ('pt', 4, 3), ('pt', 5, 3, {'note': 1})], 'at': 'Q6(a)',
         'note': 'The scheme deducts the mark for a missing or incorrect unit once only across the momentum and this '
                 'answer ("*Penalise once only for no unit or incorrect unit for momentum.").'}],
        'picture': False, 'topic': P + '0-3'},
    # The underlined term ("2×3", the paper's sentence shown), the radiation ("6"), the fraction ("2×3"), brighter or
    # dimmer ("6") with its reason ("3"), one card, and the precaution (one line of accepted answers, "any one ...6").
    'Q6(b)': {'split': [
        {'stem': ['Figure 11 shows a self‐illuminating device that can be attached to an object to locate it in the '
                  'dark. It contains a tiny amount of tritium, a radioactive isotope of hydrogen, in a sealed '
                  'transparent container.'],
         'question': 'What is meant by the underlined term?', 'rows': [('pt', 0, 3), ('pt', 1, 3)],
         'qfigure': {'page': 5, 'rect': (108, 505, 370, 580),
                     'alt': 'The paper\'s sentence for Q6(b): Figure 11 shows a self-illuminating device that can be '
                            'attached to an object to locate it in the dark. It contains a tiny amount of tritium, a '
                            'radioactive isotope of hydrogen, in a sealed transparent container. The words radioactive '
                            'isotope are underlined.'}},
        {'stem': ['As the tritium decays it emits electrons which cause a phosphor coating to glow.'],
         'question': 'Name the type of nuclear radiation emitted by tritium.', 'rows': [('pt', 2, 6)]},
        {'stem': ['The half‐life of tritium is 12.3 years.'],
         'question': 'What fraction of undecayed tritium will remain in the device after 24.6 years?',
         'rows': [('pt', 3, 3), ('pt', 4, 3, {'note': 0})]},
        {'stem': ['Figure 11 shows a self‐illuminating device that can be attached to an object to locate it in the '
                  'dark. It contains a tiny amount of tritium, a radioactive isotope of hydrogen, in a sealed '
                  'transparent container.', 'As the tritium decays it emits electrons which cause a phosphor coating '
                  'to glow.', 'The half‐life of tritium is 12.3 years.'],
         'question': 'Does the device become brighter or dimmer over time? Give a reason for your answer.',
         'rows': [('pt', 5, 6), ('pt', 6, 3)]},
        {'question': 'Give one safety precaution taken when using radioactive isotopes.',
         'rows': [('pt', [7, 8], 6, {'note': 'The scheme prices this line "any one ...6".'})], 'topic': P + '7-8'}],
        'picture': False, 'topic': P + '7-6'},
    # The wave properties ("9, 3": "first correct …9, second correct…3", the note's allowances) and the colours ("6"), a
    # card each. The "3×6, 3" the scheme prints beside "Figure 12 shows ..." prices the colours (whose own "6" is
    # printed again beside that ask) and (i), (ii) and the detection, the reader's joint card filed at (i) ("first two
    # correct 2×6, third correct …3"): shared, not this part's alone.
    'Q6(c)': {'split': [
        {'question': 'Give two properties characteristic of wave motion.', 'rows': [('any', [0, 1], 2, [9, 3])],
         'note': 'The scheme adds "[Allow reflection, refraction, polarisation, dispersion, etc." and prices the '
                 'properties "first correct …9, second correct…3".'},
        {'stem': ['Figure 12 shows a beam of visible light passing through a glass prism.'],
         'question': 'List three colours of light found between the red light and the violet light.',
         'rows': [('pt', 3, 6)]}],
        'shared': {'3×6, 3': 'printed beside the figure\'s statement over the colours ("6", printed again beside that '
                              'ask) and the joint (i)-(ii) with the detection ("2×6, 3")'},
        'picture': False, 'topic': P + '5-5'},
    # (i), (ii) and the detection, priced together "first two correct 2×6, third correct …3": the reader's joint, filed
    # at (i). Its stem is the figure's statement and the lead-in, not the letter's opening sentence.
    'Q6(c)(i)': {'stem': ['Figure 12 shows a beam of visible light passing through a glass prism.',
                          'Identify the type of invisible radiation located just beyond']},
    # The devices ("9, 3", a menu of the scheme's list) and the matching ("9, 6×2"), a card each. The reprint is not
    # found (the scheme prints the paper's table between its words, "answer book" for "answerbook"): the words are
    # the paper's, the table shown as a crop.
    'Q6(d)': {'split': [
        {'stem': ['Capacitors are commonly found in electronic devices.'],
         'question': 'Give two devices which contain capacitors.', 'rows': [('any', [0], 2, [9, 3], {'sep': ','})],
         'note': 'The scheme prices this "first correct ...9, next correct... 3".'},
        {'stem': ['Consider the descriptions in the table:'],
         'question': 'In your answerbook match each of the descriptions (A, B, C, D, E, F or G) above with one of the '
                     'words below. air charge parallel direct capacitance electric farad',
         'rows': [('any', [2, 3, 4, 5, 6, 7, 8], 7, [9, 2, 2, 2, 2, 2, 2])],
         'note': 'The scheme prices the matching "first correct ...9, next six correct... 6×2".',
         'qfigure': {'page': 6, 'rect': (110, 452, 545, 628),
                     'alt': 'The paper\'s table for Q6(d): seven descriptions lettered A to G. A, stored on the plates '
                            'of a capacitor; B, the unit used to measure capacitance; C, defined as the ratio of charge '
                            'to potential difference (voltage); D, substance commonly found between the plates of a '
                            'parallel-plate capacitor; E, type of current blocked by a capacitor; F, arrangement of '
                            'capacitors if total capacitance is the sum of their capacitances; G, type of field which '
                            'exits between the plates of a charged capacitor.'}}],
        'picture': False, 'topic': P + '6-7'},

    # ---------------------------------------------------------------- Q7 --
    # The scheme draws the p-orbital; its allowance is the note.
    'Q7(b)': {'rows': [('ask', 6, {'note': 'The scheme adds "[allow …3 for s-orbital]".'})],
              'solution': {'page': 14, 'rect': (250, 176, 410, 230),
                           'alt': 'The marking scheme\'s drawing of a p-orbital: a figure of eight lying on its side, '
                                  'two loops meeting at a point in the middle.'},
              'topic': P + '8-0'},
    'Q7(c)': {'topic': P + '8-0'},
    'Q7(e)': {'picture': False},
    # Figure 13 is one of two figures on the page: the burette and its magnified scale, shown as a crop.
    'Q7(f)': {'picture': False,
              'qfigure': {'page': 7, 'rect': (433, 312, 566, 590),
                          'alt': 'Figure 13: a 50 cm³ burette marked 0 at the top down to 50 near its tap, an eye level '
                                 'with the liquid surface near the 20 mark, and a magnified circle showing the scale '
                                 'between 18 and 19 with the bottom of the liquid surface on it.'}},
    'Q7(h)': {'topic': P + '8-0'},
    'Q7(i)': {'topic': P + '8-5'},
    'Q7(k)': {'picture': False, 'topic': P + '8-0'},
    # Line 0, the Avogadro constant, is the reprint's data read as a line with the tariff "2×3" as its cell: the
    # data is the paper's, asked with the question.
    'Q7(l)': {'question': 'Calculate the number of molecules in 3 moles of water. [Avogadro constant = 6.0 × 1023 '
                          'mol–1]',
              'rows': [('pt', 1, 3), ('pt', 2, 3)]},
    # The equation is printed in the ask.
    'Q7(m)': {'picture': False, 'topic': P + '8-2'},
    # Line 1, "Figure 14", is the scheme's caption.
    'Q7(n)': {'rows': [('pt', 0, 6, {'note': 0})], 'picture': False,
              'qfigure': {'page': 7, 'rect': (478, 628, 570, 714),
                          'alt': 'Figure 14: a hexagonal ring with a circle drawn inside it and an OH group joined to '
                                 'one corner.'}},

    # ---------------------------------------------------------------- Q8 --
    # A card per ask. The table ("2×6, 6×2") is completed in a drawn table the reader does not read as lines: an 'ask'
    # row, the scheme's table shown. The group's elements are one line of accepted answers ("any one…3").
    'Q8': {'split': [
        {'question': 'Copy and complete the table below using information from the Formulae and Tables booklet (pages '
                     '79 & 81).',
         'rows': [('ask', 24, {'note': 'This row is the table: the scheme\'s completed table is shown below, its eight '
                                       'answers priced "first two correct…2×6, next six correct…6×2", with "[take 35 '
                                       'for 35.45 or 35.5 as a rounding slip]".'})],
         'qfigure': {'page': 8, 'rect': (85, 100, 548, 188),
                     'alt': 'The paper\'s table for Q8: columns element, atomic number, relative atomic mass, group '
                            'number, period number and electronegativity value; a row for Mg with only its period '
                            'number, 3, filled in, and a row for Cl with only its electronegativity value, 3.16, '
                            'filled in.'},
         'solution': {'page': 16, 'rect': (45, 196, 560, 318),
                      'alt': 'The marking scheme\'s completed table. Mg: atomic number 12, relative atomic mass 24.31, '
                             'group number 2 or II, electronegativity value 1.31. Cl: atomic number 17, relative atomic '
                             'mass 35.45 or 35.5, group number 17 or 7 or VII, period number 3. Below it: first two '
                             'correct…2×6, next six correct…6×2, and [take 35 for 35.45 or 35.5 as a rounding slip].'}},
        {'question': 'Identify another element with the same group number as magnesium.',
         'rows': [('pt', 1, 3, {'note': 'The scheme prices this line "any one…3".'})]},
        {'question': 'What do the elements with the same group number have in common?', 'rows': [('pt', [3, 4], 3)]},
        {'question': 'How many protons are there in an atom of magnesium?', 'rows': [('pt', 5, 6)]},
        {'question': 'What is meant by relative atomic mass (Ar)?',
         'rows': [('pt', 6, 3, {'route': 'A'}), ('pt', 7, 3, {'route': 'A'}),
                  ('pt', 9, 3, {'route': 'B'}), ('pt', 10, 3, {'route': 'B'})]},
        {'stem': ['10% of magnesium atoms have a mass number of 25.'],
         'question': 'How many neutrons are there in one of these atoms?', 'rows': [('pt', 11, 6)]},
        {'stem': ['The type of bonding in the compound magnesium chloride can be predicted from the electronegativity '
                  'values of magnesium and chlorine.'],
         'question': 'What type of bonding exists in this compound?', 'rows': [('pt', 12, 6)], 'topic': P + '8-1'},
        {'stem': ['The type of bonding in the compound magnesium chloride can be predicted from the electronegativity '
                  'values of magnesium and chlorine. What type of bonding exists in this compound?'],
         'question': 'Give two properties of substances with this type of bonding.',
         'rows': [('any', [13, 14, 15, 16], 2, [9, 3])], 'topic': P + '8-1'}],
        'picture': False, 'topic': P + '8-0'},

    # ---------------------------------------------------------------- Q9 --
    # (i) in two wordings, "//" between them, each half "…3": each a route.
    'Q9(a)': {'rows': [('pt', 0, 3, {'piece': 1, 'route': 'A'}), ('pt', 1, 3, {'piece': 1, 'route': 'A'}),
                       ('pt', 0, 3, {'piece': 2, 'route': 'B'}), ('pt', 1, 3, {'piece': 2, 'route': 'B'})],
              'note': 'The scheme adds "[Allow …3 for turns blue litmus red, pH less than 7, sour, etc.]".'},
    # (ii) pH ("6"), the pH ("2×3"), the two acids ("9, 3") and the conjugate pair ("3"), a card each.
    # (The census holds Q9(a) whole, (i) and (ii) printed inside its sentence: the asks after (ii) are the letter's.)
    'Q9(a)(ii)': {'split': [
        {'stem': ['Define'], 'question': 'pH.', 'rows': [('pt', [0, 1], 6, {'note': 0})], 'roman': 'ii'},
        {'question': 'Calculate the pH of a 0.015 M hydrochloric acid (HCl) solution.',
         'rows': [('pt', 2, 3), ('pt', 3, 3)], 'at': 'Q9(a)'},
        {'question': 'Identify two acids, according to the Brønsted‐Lowry theory, in the following equation: NH3 + '
                     'H2S ⇌ NH4+ + HS–', 'rows': [('any', [4, 5], 2, [9, 3])], 'at': 'Q9(a)'},
        {'stem': ['NH3 + H2S ⇌ NH4+ + HS–'],
         'question': 'Give an example of an acid‐base conjugate pair in this equation.', 'rows': [('pt', [7, 8], 3)],
         'at': 'Q9(a)'}],
        'picture': False, 'topic': P + '8-2'},
    # The definition ("6") and the ions ("6, 3"), a card each.
    'Q9(b)': {'split': [
        {'question': 'Define reduction in terms of electron transfer.', 'rows': [('pt', 0, 6)]},
        {'stem': ['Figure 15 shows water, acidified by the addition of a few drops of sulfuric acid, undergoing '
                  'electrolysis using platinum electrodes.'],
         'question': 'Identify two ions present in the solution.', 'rows': [('any', [1, 2, 3], 2, [6, 3])]}],
        'picture': False, 'topic': P + '8-3'},
    'Q9(b)(i)': {'picture': False, 'qfigure': _F15},
    # (ii) B ("3"), the electrode where reduction occurs ("6") and its gas ("6"), a card each.
    'Q9(b)(ii)': {'split': [
        {'stem': ['Figure 15 shows water, acidified by the addition of a few drops of sulfuric acid, undergoing '
                  'electrolysis using platinum electrodes.', 'Name the electrode labelled'],
         'question': 'B.', 'rows': [('pt', 0, 3, {'note': 0})], 'qfigure': _F15},
        {'stem': ['Figure 15 shows water, acidified by the addition of a few drops of sulfuric acid, undergoing '
                  'electrolysis using platinum electrodes.'],
         'question': 'At which electrode does reduction occur?', 'rows': [('pt', 1, 6)], 'qfigure': _F15},
        {'stem': ['Figure 15 shows water, acidified by the addition of a few drops of sulfuric acid, undergoing '
                  'electrolysis using platinum electrodes.', 'At which electrode does reduction occur?'],
         'question': 'What gas is produced at this electrode?', 'rows': [('pt', 2, 6)], 'qfigure': _F15}],
        'picture': False, 'topic': P + '8-3'},

    # ---------------------------------------------------------------- Q10 --
    # The underlined term ("6", the paper's sentence shown) and the solvent ("5, 1"), a card each.
    'Q10': {'split': [
        {'stem': ['A student followed a procedure to standardise a solution of sodium hydroxide (NaOH) using a burette '
                  'containing 0.18 M hydrochloric acid (HCl).'],
         'question': 'What is meant by the underlined term?', 'rows': [('pt', 0, 6, {'note': 0})],
         'qfigure': {'page': 9, 'rect': (80, 55, 520, 88),
                     'alt': 'The paper\'s sentence for Q10: A student followed a procedure to standardise a solution of '
                            'sodium hydroxide (NaOH) using a burette containing 0.18 M hydrochloric acid (HCl). The '
                            'word standardise is underlined.'}},
        {'stem': ['A student followed a procedure to standardise a solution of sodium hydroxide (NaOH) using a burette '
                  'containing 0.18 M hydrochloric acid (HCl).'],
         'question': 'What solvent is used in making up the solution of sodium hydroxide?',
         'rows': [('pt', 1, 5), ('pt', 2, 1)]}],
        'picture': False, 'topic': P + '8-2'},
    'Q10(a)': {'picture': False, 'qfigure': _F16},
    'Q10(b)': {'picture': False, 'qfigure': _F16},
    'Q10(c)': {'picture': False, 'qfigure': _F16},
    'Q10(d)': {'picture': False, 'qfigure': _F16},
    'Q10(e)': {'picture': False, 'qfigure': _F16},
    # Two routes, "or" between them. Route A's formula is two stacked fractions the text layer garbles (line 1, "1 2",
    # is their subscripts): its substituted form is the row and the working is shown.
    'Q10(f)(ii)': {'rows': [('pt', 0, 6, {'piece': 2, 'sep': ' / ', 'route': 'A',
                                          'note': 'The scheme also accepts the formula written in symbols; its working '
                                                  'is shown below.'}),
                            ('pt', 2, 3, {'route': 'A', 'note': 0}),
                            ('pt', 4, 6, {'route': 'B'}), ('pt', 5, 3, {'route': 'B'})],
                   'solution': {'page': 19, 'rect': (45, 98, 552, 250),
                                'alt': 'The marking scheme\'s two methods. First: V1M1/n1 = V2M2/n2, (24.4 × 0.18)/1 = '
                                       '(20 × M2)/1, …6; (M2 =) 0.22 (mole/l), …3; [correct formula, incorrect '
                                       'substitution …6 max]. Or: (volume HCl/1000) × M, (24.4/1000) × 0.18, 0.004392 '
                                       '(moles HCl or NaOH used), …6; (0.04392/20 × 1000 =) 0.22 (mole/l), …3.'}},

    # ---------------------------------------------------------------- Q11 --
    # A card per ask: the formula ("6"), the structure (drawn: "6", the scheme's two structures shown), the test ("9,
    # 3"), the acid ("6"), the heat of formation ("6, 3"), exothermic ("6") with its reason ("3"), one card, the
    # equation ("2×6": "O₂ …6", "balancing …6", over the completed equation) and the ketone ("6"). Figure 17 is a
    # photograph of the products; no ask needs it. The skeleton equation is printed after the ask's (12).
    'Q11': {'split': [
        {'stem': ['Figure 17 shows examples of common household products containing organic compounds.'],
         'question': 'Give the formula of butane, a propellant used in hair spray.', 'rows': [('pt', 0, 6)]},
        {'question': 'Sketch a structural formula for a butane molecule.',
         'rows': [('ask', 6, {'note': 'The scheme draws two structures, shown below, and adds "[Accept either correct '
                                      'C₄H₁₀ structure]".'})],
         'solution': {'page': 20, 'rect': (45, 120, 560, 275),
                      'alt': 'The marking scheme\'s two structures for C4H10, each in a box. Left: four carbon atoms in '
                             'a chain, the end carbons each bonded to three hydrogen atoms and the middle carbons each '
                             'to two. Right: three carbon atoms in a chain with a CH3 group bonded to the middle carbon, '
                             'the end carbons each bonded to three hydrogen atoms and the middle carbon to one.'}},
        {'stem': ['Sunscreen contains unsaturated carbon compounds.'],
         'question': 'Describe a test for unsaturated carbon compounds.', 'rows': [('pt', [4, 5], 9), ('pt', 6, 3)]},
        {'question': 'Name the carboxylic acid found in vinegar.', 'rows': [('pt', 7, 6)]},
        {'stem': [_HEAT], 'question': 'What is meant by the heat of formation?',
         'rows': [('pt', 8, 6), ('pt', 9, 3, {'note': 1})], 'topic': P + '8-5'},
        {'stem': [_HEAT], 'question': 'Is this reaction exothermic or endothermic? Give a reason for your answer.',
         'rows': [('pt', 10, 6), ('pt', 11, 3)], 'topic': P + '8-5'},
        {'stem': [_HEAT, 'CH3COCH3 + ___ → CO2 + H2O'],
         'question': 'Copy, complete and balance the equation for the combustion of the ketone.',
         'rows': [('pt', 13, 6), ('pt', 12, 6, {'note': 'The scheme gives these marks for "balancing".'})]},
        {'stem': [_HEAT], 'question': 'Name the ketone found in nail polish remover.', 'rows': [('pt', 15, 6)]}],
        'picture': False, 'topic': P + '8-4'},

    # ---------------------------------------------------------------- Q12 --
    # The appearances ("3×3") and the molar mass ("6"), a card each; the data for the mass is printed after (iii).
    'Q12(a)': {'split': [
        {'stem': [_AGNO3], 'question': 'Describe the appearance of each of the three products at s.t.p.',
         'rows': [('pt', 0, 3), ('pt', 1, 3), ('pt', 2, 3)]},
        {'stem': [_AGNO3, 'N = 14; O = 16; Ag = 108]'], 'question': 'What is the mass of one mole of silver nitrate?',
         'rows': [('pt', 3, 6, {'note': 0})]}],
        'picture': False, 'topic': P + '8-5'},
    # (i) to (iii): the equation, the data and "When 85 g ... calculate" (the letter's own asks are not theirs).
    'Q12(a)(i)': {'stem': [_AGNO3, 'N = 14; O = 16; Ag = 108]', 'When 85 g of silver nitrate are decomposed, calculate'],
                  'picture': False},
    'Q12(a)(ii)': {'stem': [_AGNO3, 'N = 14; O = 16; Ag = 108]', 'When 85 g of silver nitrate are decomposed, calculate'],
                   'picture': False},
    # Lines 3 and 4 are the paper's data and the scheme's "** Penalise once only in 12 (a)".
    'Q12(a)(iii)': {'stem': [_AGNO3, 'N = 14; O = 16; Ag = 108]',
                             'When 85 g of silver nitrate are decomposed, calculate'],
                    'rows': [('pt', 0, 3), ('pt', 1, 3), ('pt', 2, 3)],
                    'note': 'The scheme deducts the mark for a missing or incorrect unit once only in 12 (a) ("** '
                            'Penalise once only in 12 (a)").', 'picture': False},
    # Five asks, the last two priced together ("6, 3": "first correct …6, second correct …3"), cut by the reader.
    'Q12(b)': {'split': 'asks',
               'groups': [{}, {}, {}, {},
                          {'note': 'The scheme prices the two asks together, "first correct …6, second correct …3", '
                                   'and adds "[linked to observation]" to the chemical property.'}]},
    # The table, completed in a drawn table the reader does not read as lines: an 'ask' row, the scheme's table shown.
    'Q12(c)': {'stem': ['Many elements react with oxygen to form stable compounds. The table below refers to oxides of '
                        'four elements.'],
               'question': 'Copy the table above and complete it by filling in the missing information.',
               'rows': [('ask', 24, {'note': 'This row is the table: the scheme\'s completed table is shown below, its '
                                             'eight answers priced "first two correct …2×6, third and fourth …2×3, '
                                             'fifth and sixth correct …2×2, last two correct …2×1".'})],
               'picture': False,
               'qfigure': {'page': 11, 'rect': (116, 110, 538, 212),
                           'alt': 'The paper\'s table for Q12(c): rows element, name of oxide and formula of oxide, '
                                  'four columns. Given: calcium as the third element, water as the first name of oxide, '
                                  'NO2 as the second formula and CO as the fourth formula; every other cell is blank.'},
               'solution': {'page': 23, 'rect': (45, 262, 560, 480),
                            'alt': 'The marking scheme\'s completed table: hydrogen, water, H2O; nitrogen, nitrogen '
                                   'dioxide / nitrogen(IV) oxide, NO2; calcium, calcium oxide, CaO; carbon, carbon '
                                   'monoxide, CO. The given cells are shaded. Below it: first two correct …2×6, third and '
                                   'fourth …2×3, fifth and sixth correct …2×2, last two correct …2×1.'}},
    # The scheme prints "a basic oxide and".
    'Q12(c)(ii)': {'question': 'a basic oxide'},
}

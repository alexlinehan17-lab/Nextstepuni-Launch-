"""Physics and Chemistry 2013 Ordinary Level: the units the scheme's cells do not settle on their own.

Read against the scheme (2013-ol.pdf, 28 pages, marking pages 4 to 23, the older layout: the question reprinted in
bold with its tariff at the right margin, each answer line priced at its end "…3") and the paper (12 pages), each
region rendered and looked at on 12 December 2026. Every row is a line, or a piece of a line, the scheme prints;
every mark is the scheme's cell.

Parts holding several asks each priced with its own tariff are one card per ask (rulings of 10 Dec 2026): a 'split'
list gives each card's words, lifted from the paper, and its rows. Asks printed after a roman but before its letter's
total are that roman's cards; asks printed after the total are the letter's own ('at'). Q2(a)'s "Define (i) velocity,
(ii) acceleration." and Q12(a)'s "Describe the appearance of (i) ethanol, (ii) sodium, ..." are a first run of romans
inside one sentence before a second run on lines of their own: the census holds them in the letter's text, and each is
carded at the letter ('at'), never on the second run's roman ids (census decision of 12 Dec 2026). Romans printed
inside a sentence of a part the census holds whole (Q3, Q9(b)) are a card each at the roman where each prints its own
marks; romans one closing prices together (Q12(b)) are one card.
"""
P = 'physics-and-chemistry-'

# Paper words used as stems (each lifted from the paper).
_WALRUS = ('Figure 4 shows a walrus which is a large sea-based mammal found in the Arctic. A walrus starting from rest '
           'accelerates to a velocity of 9 m s–1 in 18 seconds.')
_FIG5 = ('Figure 5 shows a 0.25 m high platform used by a 65 kg student while doing a personal fitness test. The student '
         'steps on and off the platform 208 times during the test.')
_G = '[Acceleration due to gravity, g = 9.8 m s–2 ]'
_FIG6 = 'Figure 6 shows a ray of light striking a plane mirror at an angle of 32º.'
_FIG7 = 'Figure 7 shows a pin placed 16 cm in front of a concave mirror of focal length 8 cm.'
_CALIB = ('A student carried out an activity to calibrate an unmarked mercury thermometer to measure temperatures on the '
          'Celsius scale.')
_FIG9 = 'Figure 9 shows a circuit with two lamps each of resistance 3 Ω connected in series with a 9 V battery.'
_WHEELIE = ('Wheelie bin A of total mass 64 kg sliding with a velocity of 3 m s–1 collides with an empty wheelie bin B of '
            'mass 16 kg which is at rest. After the collision both bins continue in the same direction with wheelie bin '
            'A now moving at 2 m s–1.')
_CURIE = ('Marie Curie first isolated the element polonium, which exhibits radioactivity. Polonium–210 has a half-life of '
          '138 days and is an alpha-particle emitter.')
_NACL = ('Figure 13 shows the structure of a sodium chloride crystal. It consists of positively-charged particles and '
         'negatively-charged particles.')
_F16 = 'In Figure 16 a butane lighter is used to ignite the methane gas in a Bunsen burner.'
_CH4 = ('In a Bunsen burner methane burns according to the following equation: CH4 + 2O2 → CO2 + 2H2O ΔH = –895 kJ '
        'mol–1')
_ETH = 'Ethanol reacts with sodium according to the following equation: 2C2H5OH + 2Na → 2C2H5ONa + H2'
_CALC12 = 'If 69 g of ethanol are used in the reaction, calculate'
_DATA12 = '[H = 1; C = 12; O = 16; Na = 23]'


def _asking(fig, *letters):
    """A figure whose labels are asked on this card only where the card's question names them."""
    return {**fig, 'labels': [(k, m, k in letters) for k, m, _ in fig['labels']]}


# Paper figures and lines (each crop opened and looked at).
_Q1C = {'page': 2, 'rect': (98, 254, 345, 290),
        'alt': 'The paper\'s line for Q1(c): In the equation g = GM over d squared, set as a fraction, what does G '
               'represent?'}
_FIG2 = {'page': 2, 'rect': (415, 318, 550, 422),
         'alt': 'Figure 2: five parallel rays, each with an arrow, travelling to the right towards a tall thin lens '
                'standing upright.'}
_F6 = {'page': 3, 'rect': (440, 495, 530, 635),
       'alt': 'Figure 6: a plane mirror drawn as an upright line hatched on its right side. A ray comes down from the '
              'upper left and strikes the mirror; the angle between the ray and the mirror is marked 32°.'}
_F7 = {'page': 3, 'rect': (390, 678, 545, 772),
       'alt': 'Figure 7: a pin standing upright on a horizontal axis on the left, and a concave mirror on the right, '
              'curving towards the pin; a point marked F lies on the axis midway between them.'}
_FIG10 = {'page': 4, 'rect': (395, 595, 560, 750),
          'alt': 'Figure 10: a rod marked with plus signs held slanting to the left of two touching spheres, A on the '
                 'left and B on the right, each on an insulated stand.',
          'labels': [('A', 'the left-hand sphere, nearer the rod', True),
                     ('B', 'the right-hand sphere, further from the rod', True)]}
_Q6C = {'page': 6, 'rect': (98, 54, 535, 86),
        'alt': 'The paper\'s sentence for Q6(c): Figure 12 shows an interference pattern of bright and dark areas formed '
               'by light waves during an experiment to find the wavelength of a monochromatic light source. The word '
               'wavelength is underlined.'}
_Q6D = {'page': 6, 'rect': (98, 440, 480, 472),
        'alt': 'The paper\'s sentences for Q6(d): Marie Curie first isolated the element polonium, which exhibits '
               'radioactivity. Polonium–210 has a half-life of 138 days and is an alpha-particle emitter. The words '
               'radioactivity and half-life are underlined.'}
_Q9A = {'page': 8, 'rect': (98, 492, 295, 524),
        'alt': 'The paper\'s sentence for Q9(a): Oxidation and reduction occur during the electrolysis of acidified '
               'water. The words Oxidation and reduction are underlined.'}
_Q9B = {'page': 8, 'rect': (135, 726, 420, 750),
        'alt': 'The paper\'s equation for Q9(b): HCN + H2O, an equilibrium arrow, H3O⁺ + CN⁻.'}
_FIG15 = {'page': 9, 'rect': (430, 75, 545, 320),
          'alt': 'Figure 15: three pieces of glassware. A, a long thin glass tube with a bulb part-way down; B, a tall '
                 'thin tube marked with a scale, with a tap near its foot; C, a cone-shaped flask with a narrow neck.',
          'labels': [('A', 'the long thin tube with a bulb part-way down', True),
                     ('B', 'the tall tube marked with a scale, with a tap near its foot', True),
                     ('C', 'the cone-shaped flask with a narrow neck', True)]}
_FIG16 = {'page': 9, 'rect': (375, 420, 560, 622),
          'alt': 'Figure 16: a Bunsen burner with a flame at its top; a ring near its foot is labelled collar, and a '
                 'tube entering its foot is labelled methane gas in. A butane lighter is held to the flame.'}
_TABLE12B = {'page': 10, 'rect': (100, 392, 509, 455),
             'alt': 'The paper\'s table for Q12(b): columns Location in atom, Mass and Charge; rows Proton (nucleus, '
                    'blank, +1), Neutron (blank, blank, blank) and Electron (blank, 1/1836, blank).'}
_EQ12C = {'page': 10, 'rect': (135, 722, 390, 746),
          'alt': 'The paper\'s equation for Q12(c): CuSO4 + Mg, an arrow, then two blanks joined by a plus sign.'}

LEDGER = {
    # ---------------------------------------------------------------- Q1 --
    # Figure 1 is a photograph of the lawnmower; the ask gives its figures.
    'Q1(a)': {'picture': False},
    # The paper's text layer sets the fraction GM/d² flat: the line is shown. Line 0, "d", is the reprint's fraction.
    'Q1(c)': {'rows': [('pt', 1, 6, {'note': 0})], 'picture': False, 'qfigure': _Q1C},
    # The answer is a drawing: the figure, and the scheme's completed figure.
    'Q1(e)': {'picture': False, 'qfigure': _FIG2,
              'solution': {'page': 4, 'rect': (205, 400, 350, 484),
                           'alt': 'The marking scheme\'s Figure 2 completed: five parallel rays pass through the lens '
                                  'and converge to one point on its right.'}},
    'Q1(f)': {'topic': P + '5-7'},
    'Q1(g)': {'topic': P + '7-2'},
    # A list "/" between, "any one…6".
    'Q1(h)': {'rows': [('any', [0], 1, [6], {'sep': '/'})]},
    'Q1(j)': {'topic': P + '6-12'},
    'Q1(k)': {'topic': P + '6-13'},
    'Q1(l)': {'topic': P + '6-15'},
    # The capacitors are described in the ask. The scheme's note on the series formula is set as fractions the text
    # layer flattens: shown.
    'Q1(m)': {'rows': [('pt', 0, 3), ('pt', 1, 3, {'note': 'The scheme\'s note on using the series formula is shown '
                                                          'below.'})],
              'picture': False,
              'solution': {'page': 5, 'rect': (40, 276, 300, 324),
                           'alt': 'The marking scheme\'s working: 4 + 8, …3; = 12 (μF), …3; and its note [1/4 + 1/8 = '
                                  '3/8 …3, 8/3 …5].'}},
    'Q1(n)': {'topic': P + '7-8'},

    # ---------------------------------------------------------------- Q2 --
    # The letter's "Define (i) velocity, (ii) acceleration." (each "2×3") is a first run of romans the census holds in
    # the letter's text: a card each at the letter. The walrus's (i) ("2×3") is the leaf (i). Figure 4 is a photograph.
    'Q2(a)(i)': {'split': [
        {'question': 'Define (i) velocity,', 'rows': [('pt', 0, 3), ('pt', 1, 3, {'note': 0})], 'at': 'Q2(a)'},
        {'stem': ['Define'], 'question': 'acceleration.', 'rows': [('pt', 2, 3), ('pt', 3, 3, {'note': 1})],
         'note': 'The scheme adds "[a = F/m, F = ma …3]".', 'at': 'Q2(a)'},
        {'stem': [_WALRUS, 'Calculate'], 'question': 'the acceleration of the walrus',
         'rows': [('pt', 4, 3), ('pt', 5, 3, {'note': 3})]}],
        'picture': False, 'topic': P + '0-0'},
    'Q2(a)(ii)': {'stem': [_WALRUS, 'Calculate'], 'picture': False},
    'Q2(a)(iii)': {'stem': [_WALRUS, 'Calculate'], 'picture': False},
    # The definition ("2×3", three wordings side by side, "//" between them: routes) and the unit ("3"), a card each.
    'Q2(b)': {'split': [
        {'question': 'Define work.',
         'rows': [('pt', 0, 3, {'piece': 1, 'route': 'A'}), ('pt', 1, 3, {'piece': 1, 'route': 'A'}),
                  ('pt', 0, 3, {'piece': 2, 'route': 'B'}), ('pt', 1, 3, {'piece': 2, 'route': 'B'}),
                  ('pt', 0, 3, {'piece': 3, 'route': 'C'}), ('pt', 1, 3, {'piece': 3, 'route': 'C'})],
         'note': 'The scheme prints three wordings side by side, "//" between them, each half "…3".'},
        {'question': 'Give the unit of work.', 'rows': [('pt', 2, 3, {'note': 0})]}],
        'picture': False, 'topic': P + '0-8'},
    # Figure 5 is a photograph; its height is in the words.
    'Q2(b)(i)': {'stem': [_FIG5, _G, 'Calculate'], 'picture': False},
    'Q2(b)(ii)': {'stem': [_FIG5, _G, 'Calculate'], 'picture': False},
    # (iii) ("3"), then the conversion ("any one…3") and the forces ("2×3"), printed after (iii)'s (15): the letter's
    # own, a card each.
    'Q2(b)(iii)': {'split': [
        {'stem': [_FIG5, 'Calculate'], 'question': 'the total work done by the student during the test.',
         'rows': [('pt', 0, 3, {'note': 'The scheme adds "[66248 J or 66.248 kJ (–1)]" and "[no unit or incorrect unit '
                                        '(–1)]".'})]},
        {'stem': [_FIG5], 'question': 'Give one example of an energy conversion during the test.',
         'rows': [('any', [1], 1, [3], {'sep': ','})], 'at': 'Q2(b)', 'topic': P + '0-9'},
        {'stem': [_FIG5],
         'question': 'Sketch a diagram showing two forces that act on the student when he is standing still on the step.',
         'rows': [('crit', 3, 3), ('crit', 4, 3)], 'at': 'Q2(b)', 'topic': P + '0-2'}],
        'picture': False, 'topic': P + '0-8'},

    # ---------------------------------------------------------------- Q3 --
    # Five asks, each its own tariff: the laws ("4×3"; the second law in two wordings, "//" between them: routes), the
    # angle ("6"), the properties ("any two …2×6"), the experiment ("5×3") and the image distance ("6, 3 or 9"). The
    # image distance's formula is set as fractions the text layer loses ("= / ="): an 'ask' row, the scheme's working
    # shown; its answer is read from the unit the reader opened at the working's "(v)" (Q3(v)).
    'Q3': {'split': [
        {'question': 'State the laws of reflection of light.',
         'rows': [('pt', 0, 3), ('pt', 1, 3, {'note': 0}),
                  ('pt', 2, 3, {'piece': 1, 'route': 'A'}), ('pt', 3, 3, {'piece': 1, 'route': 'A'}),
                  ('pt', 2, 3, {'piece': 2, 'route': 'B'}), ('pt', 3, 3, {'piece': 2, 'route': 'B'})],
         'note': 'The scheme adds "[refraction instead of reflection (–1)]" under each law, and "[allow object distance '
                 'is equal to image distance…6]".', 'topic': P + '5-0'},
        {'stem': [_FIG6], 'question': 'What is the angle of incidence of the ray?', 'rows': [('pt', 4, 6, {'note': 4})],
         'qfigure': _F6, 'topic': P + '5-0'},
        {'question': 'Give two properties of the image formed by a plane mirror.',
         'rows': [('any', [[5, 6]], 2, [6, 6], {'sep': ','})]},
        {'question': 'Describe an experiment to measure the focal length of a concave mirror.',
         'rows': [('crit', 8, 3), ('crit', 9, 3), ('crit', 10, 3), ('crit', 11, 3), ('crit', 12, 3)]},
        {'stem': [_FIG7], 'question': 'What distance is the image of the pin from the concave mirror?',
         'rows': [('ask', 6, {'note': 'This row is the scheme\'s formula and substitution, shown below, priced …6. The '
                                      'scheme gives the whole 9 marks to the answer deduced from the diagram.'}),
                  ('any', [{'unit': 'Q3(v)', 'line': 0}], 1, [3],
                   {'note': 'The scheme adds "[no unit or incorrect unit (–1)][mathematical error with fractions '
                            '(–1)][incorrect substitution (–1)]".'})],
         'qfigure': _F7,
         'solution': {'page': 8, 'rect': (40, 508, 545, 632),
                      'alt': 'The marking scheme\'s working: 1/u + 1/v = 1/f / 1/16 + 1/v = 1/8, …6; (v) = 16 cm, …3; '
                             '[no unit or incorrect unit (–1)][mathematical error with fractions (–1)][incorrect '
                             'substitution (–1)]; or (v) = 16 cm (deduced from diagram), …9.'}}],
        'picture': False, 'topic': P + '5-1'},
    'Q3(v)': {'skip': 'not a part: "(v) = 16 cm" is the image distance v in the working of the ask before it, read on '
                      'that card'},
    # The census holds Q3 whole; its uses, "Give one use of (i) a plane mirror, (ii) a concave mirror.", print their
    # own "6" each: a card each at its roman.
    'Q3(i)': {'stem': [], 'question': 'Give one use of (i) a plane mirror,', 'rows': [('any', [[0, 1]], 1, [6], {'sep': ','})],
              'picture': False, 'topic': P + '5-1'},
    'Q3(ii)': {'stem': ['Give one use of'], 'question': 'a concave mirror.',
               'rows': [('any', [[0, 1]], 1, [6], {'sep': ',', 'note': 0})], 'picture': False, 'topic': P + '5-1'},

    # ---------------------------------------------------------------- Q4 --
    # Three asks before the romans, each its own tariff ("2×3", "6", "9, 3"): a card each. The thermometers are listed
    # in a table the reader does not read as lines: the scheme's table is shown.
    'Q4': {'split': [
        {'question': 'What is meant by a thermometric property?',
         'rows': [('pt', 0, 3), ('pt', 1, 3, {'note': 0})]},
        {'stem': ['Some laboratory thermometers contain mercury.'],
         'question': 'State the thermometric property on which the mercury thermometer is based.',
         'rows': [('pt', 2, 6)]},
        {'question': 'Name one other type of thermometer used in a laboratory and state the thermometric property on '
                     'which it is based.',
         'rows': [('pt', 3, 9, {'piece': 1, 'sep': '…9',
                                'note': 'The scheme\'s table of thermometers and their properties is shown below.'}),
                  ('pt', 3, 3, {'piece': 2, 'sep': '…9', 'note': 1})],
         'solution': {'page': 9, 'rect': (40, 222, 545, 356),
                      'alt': 'The marking scheme\'s table. Type: alcohol thermometer, thermometric property: height or '
                             'volume (of liquid); constant volume gas thermometer, pressure; thermistor, resistance; '
                             'thermocouple, emf; etc. Any thermometer other than mercury …9, corresponding thermometric '
                             'property …3. [where thermometer named and thermometric property do not correspond (–3)]'}}],
        'picture': False, 'topic': P + '1-1'},
    # (ii) ("6"), then the reasons ("6, 3"), the disadvantages ("6, 3") and the Kelvin temperature ("2×3"), printed
    # after (ii)'s (18): the question's own, a card each.
    'Q4(ii)': {'split': [
        {'stem': [_CALIB], 'question': 'After marking the fixed points, what must the student then do to be able to use '
                                       'the thermometer to measure temperatures on the Celsius scale?',
         'rows': [('pt', 0, 6)]},
        {'stem': [], 'question': 'Give two reasons why mercury is suitable for use in a thermometer.',
         'rows': [('any', [[1, 2]], 2, [6, 3], {'sep': ','})], 'at': 'Q4'},
        {'stem': [], 'question': 'Give two disadvantages of a mercury thermometer.',
         'rows': [('any', [[4, 5, 6]], 2, [6, 3], {'sep': ','})], 'at': 'Q4'},
        {'stem': [], 'question': 'Pure silver melts at 962 ºC. What is this temperature on the Kelvin scale?',
         'rows': [('pt', 8, 3), ('pt', 9, 3, {'note': 0})], 'at': 'Q4'}],
        'picture': False, 'topic': P + '1-2'},

    # ---------------------------------------------------------------- Q5 --
    # Two asks, each its own tariff ("6", "6"). Figure 8 is a drawing of the plug.
    'Q5(a)': {'split': [
        {'stem': ['Figure 8 shows a three-pin plug containing a fuse.'],
         'question': 'On which effect of an electric current is a fuse based?', 'rows': [('pt', 0, 6, {'note': 0})]},
        {'question': 'Give one other effect of an electric current.', 'rows': [('any', [1], 1, [6], {'sep': '/'})]}],
        'picture': False, 'topic': P + '6-12'},
    'Q5(a)(i)': {'stem': [_FIG9, 'Calculate'], 'picture': False},
    # (ii) ("2×3"; the formula is set as a fraction the text layer loses: its first wording is the row, the working
    # shown), the parallel circuit ("6", drawn: the scheme's drawing) and its advantage ("3"), printed after (ii)
    # before the (21): (ii)'s cards.
    'Q5(a)(ii)': {'split': [
        {'stem': [_FIG9, 'Calculate'], 'question': 'the current in the circuit.',
         'rows': [('pt', 1, 3, {'piece': 1, 'sep': ' / ',
                                'note': 'The scheme also accepts the formula written as a fraction; its working is '
                                        'shown below.'}),
                  ('pt', 3, 3, {'note': 'The scheme adds "[no unit or incorrect unit (–1)]" and "[6/9 /0.67A…3]".'})],
         'solution': {'page': 10, 'rect': (40, 255, 240, 352),
                      'alt': 'The marking scheme\'s working: V = IR / I = V over R, …3; 9 over 6 = 1.5 A, …3; [no unit '
                             'or incorrect unit (–1)]; [6/9 /0.67A…3].'}},
        {'stem': [_FIG9], 'question': 'Draw a circuit diagram in which the two lamps are connected in parallel.',
         'rows': [('ask', 6, {'note': 'The scheme draws the circuit, shown below, and adds "[battery in correct '
                                      'position…5]".'})],
         'solution': {'page': 10, 'rect': (270, 278, 440, 458),
                      'alt': 'The marking scheme\'s circuit: a battery in the top wire, and below it the two lamps of '
                             '3 Ω in two branches, one above the other, joined on each side.'}},
        {'stem': ['Draw a circuit diagram in which the two lamps are connected in parallel.'],
         'question': 'Give one advantage of this parallel arrangement.',
         'rows': [('any', [[4, 5]], 1, [3], {'sep': '/'})]}],
        'picture': False, 'topic': P + '6-11'},
    # The electroscope ("4×3"), its use ("9") and the spheres ("6", "6"): the reader's split. The scheme draws the
    # electroscope; Figure 10 (spheres A and B) shown as a crop.
    'Q5(b)': {'groups': [
        {'picture': False,
         'solution': {'page': 10, 'rect': (226, 536, 470, 710),
                      'alt': 'The marking scheme\'s gold-leaf electroscope: a metal cap on top of a rod that passes '
                             'down through a stopper into a case, with gold leaves hanging from the foot of the rod; '
                             'labelled cap, case, rod and gold leaf.'}},
        {'picture': False},
        {'picture': False, 'qfigure': _FIG10, 'topic': P + '6-1'}]},

    # ---------------------------------------------------------------- Q6 --
    # The principle ("6, 2×3": three wordings side by side, "//" between them, each line kept whole) and the reason B
    # has no momentum ("3"), a card each. Figure 11 draws the bins; their masses and speeds are in the words.
    'Q6(a)': {'split': [
        {'question': 'State the principle of conservation of momentum.',
         'rows': [('pt', 0, 6), ('pt', 1, 3), ('pt', 2, 3, {'note': 0})],
         'note': 'The scheme prints three wordings side by side, "//" between them, and adds "[principle of conservation '
                 'of energy …6]".'},
        {'stem': [_WHEELIE], 'question': 'Explain why wheelie bin B has zero momentum before the collision.',
         'rows': [('pt', 3, 3)]}],
        'picture': False, 'topic': P + '0-3'},
    'Q6(a)(i)': {'stem': [_WHEELIE, 'Calculate'], 'picture': False},
    'Q6(a)(ii)': {'stem': [_WHEELIE, 'Calculate'], 'picture': False},
    # Three asks, each its own tariff ("2×6"; "6, 3×3", the two methods side by side, "//" between them, each line
    # kept whole; "any one…6").
    'Q6(b)': {'split': [
        {'question': 'State two assumptions of the kinetic theory of gases.',
         'rows': [('any', [[0, 1, 2, 3]], 2, [6, 6], {'sep': ','})]},
        {'question': 'How would you show Brownian motion?',
         'rows': [('pt', 5, 6), ('pt', 6, 3), ('pt', [7, 8], 3), ('pt', 9, 3)]},
        {'question': 'What information does Brownian motion give about the nature of gases?',
         'rows': [('any', [[10, 11]], 1, [6], {'sep': '/'})]}],
        'picture': False, 'topic': P + '1-3'},
    # Four asks cut by the reader at the paper's subtotals. The underlined term is seen only on the page; the scheme
    # draws the waves combining. Figure 12 is a photograph of the pattern.
    'Q6(c)': {'groups': [
        {'picture': False, 'qfigure': _Q6C, 'topic': P + '3-0'},
        {'picture': False},
        {'picture': False},
        {'picture': False,
         'solution': {'page': 13, 'rect': (195, 285, 390, 362),
                      'alt': 'The marking scheme\'s sketch: two identical waves drawn one above the other, a plus sign '
                             'between them, an equals sign, and one wave of the same wavelength and twice the height.'}}]},
    # Four asks, each its own tariff ("4×3", "any one… 6", "6", "first correct …6, second correct…3"). The underlined
    # terms are seen only on the page.
    'Q6(d)': {'split': [
        {'stem': [_CURIE], 'question': 'Explain the underlined terms.',
         'rows': [('pt', 0, 3), ('pt', 1, 3, {'note': 0}), ('pt', 2, 3), ('pt', 3, 3)], 'qfigure': _Q6D},
        {'stem': [_CURIE], 'question': 'Give one property of an alpha particle.',
         'rows': [('any', [[4, 5]], 1, [6], {'sep': ','})]},
        {'stem': [_CURIE], 'question': 'What fraction of a sample of polonium–210 will remain after a period of time '
                                       'equal to two half-lives (276 days)?',
         'rows': [('pt', 7, 6, {'note': 1})]},
        {'question': 'Give two safety precautions used when handling radioactive sources.',
         'rows': [('any', [[8, 9]], 2, [6, 3], {'sep': ','})], 'topic': P + '7-8'}],
        'picture': False, 'topic': P + '7-6'},

    # ---------------------------------------------------------------- Q7 --
    'Q7(c)': {'topic': P + '8-1'},
    # A list "," between, "any one".
    'Q7(d)': {'rows': [('any', [0], 1, [6], {'sep': ',', 'note': 0})]},
    # The molecules are listed in the ask.
    'Q7(e)': {'picture': False, 'topic': P + '8-1'},
    # Line 0 is the paper's data, "[Avogadro constant ...]", read as a line with the tariff "2×3" as its cell.
    'Q7(f)': {'question': 'The relative atomic mass of neon gas (Ne) is 20. Calculate the number of atoms in 100 g of '
                          'neon. [Avogadro constant = 6.0 × 1023 mol –1]',
              'rows': [('pt', 1, 3), ('pt', 2, 3)]},
    'Q7(h)': {'rows': [('any', [[0, 1]], 1, [6], {'sep': ','})], 'topic': P + '8-0'},
    # The equation is in the ask.
    'Q7(l)': {'picture': False},
    'Q7(m)': {'picture': False, 'topic': P + '8-0'},
    'Q7(n)': {'rows': [('any', [0], 1, [6], {'sep': '/'})]},

    # ---------------------------------------------------------------- Q8 --
    # Five asks, each its own tariff ("6", "6", "3×3", "3", "6"): a card each. The two diagrams are drawn in the scheme,
    # with the drawings it allows part marks for; the lines between them ("[ [", "...3]", "....6]") are those
    # drawings' brackets, read as lines.
    'Q8(a)': {'split': [
        {'question': 'Sketch a diagram to show the arrangement of electrons in the main energy levels (shells) in an '
                     'atom of chlorine.',
         'rows': [('crit', 0, 6, {'note': 'The scheme\'s drawings are shown below; it adds "[electrons in outer shell '
                                          'only ...3]" (drawn) and "[2, 8, 7 ...3]".'})],
         'solution': {'page': 16, 'rect': (40, 95, 545, 290),
                      'alt': 'The marking scheme\'s chlorine atom: a nucleus with three circles of electrons drawn as '
                             'dots, …6; then [electrons in outer shell only: the symbol Cl with its outer electrons '
                             'drawn as dots round it …3] and [2, 8, 7 …3].'},
         'topic': P + '8-0'},
        {'question': 'What is the chemical formula for a molecule of chlorine?', 'rows': [('pt', 1, 6, {'note': 2})]},
        {'question': 'Sketch a diagram to show the arrangement of electrons in a molecule of chlorine.',
         'rows': [('crit', 2, 3), ('crit', 3, 3), ('crit', 4, 3)],
         'note': 'The scheme draws the molecule, shown below, and allows two simpler drawings, …6 and …3.',
         'solution': {'page': 16, 'rect': (40, 364, 545, 600),
                      'alt': 'The marking scheme\'s chlorine molecule: two atoms drawn as overlapping sets of circles '
                             'of electrons sharing a pair where they overlap; two atoms of chlorine depicted …3, 34 '
                             'electrons represented by dots and/or crosses / 14 outer shell electrons …3, two electrons '
                             'shared …3. Below, in brackets: two letters Cl, each with its outer electrons as dots or '
                             'crosses, sharing a pair, …6; and Cl x • Cl …3.'}},
        {'question': 'State the shape of a molecule of chlorine.', 'rows': [('pt', 8, 3)]},
        {'stem': ['Chlorine is a gas at room temperature.'],
         'question': 'What does this tell you about the bonding between the molecules of chlorine at room temperature?',
         'rows': [('pt', 9, 6, {'note': 3})]}],
        'picture': False, 'topic': P + '8-1'},
    # Five asks, each its own tariff ("2×3", "2×3", "2×3", "9", "6, 3"): a card each. Figure 13 is a drawing of the
    # crystal; the asks do not need it.
    'Q8(b)': {'split': [
        {'stem': [_NACL], 'question': 'How does a neutral atom become a charged particle?',
         'rows': [('pt', 0, 3), ('pt', 1, 3, {'note': 0})]},
        {'stem': [_NACL], 'question': 'Name the positively-charged particles in sodium chloride.',
         'rows': [('pt', 2, 3), ('pt', 3, 3, {'note': 1})]},
        {'stem': ['The negatively-charged particles in a sodium chloride crystal are larger than the positively-charged '
                  'particles.'],
         'question': 'Give a reason for this.', 'rows': [('pt', 4, 3), ('pt', 5, 3)]},
        {'question': 'Name the type of bonding in sodium chloride crystals.', 'rows': [('pt', 6, 9, {'note': 2})]},
        {'question': 'Give two properties of substances that have this type of bonding.',
         'rows': [('any', [[7, 8]], 2, [6, 3], {'sep': ',', 'note': 3})]}],
        'picture': False, 'topic': P + '8-1'},

    # ---------------------------------------------------------------- Q9 --
    # Four asks cut by the reader at the paper's subtotals. The underlined words are seen only on the page; Figure 14
    # (the apparatus) is not needed by the asks.
    'Q9(a)': {'groups': [{'picture': False, 'qfigure': _Q9A}, {'picture': False}, {'picture': False},
                         {'picture': False}]},
    # The census holds Q9(b) whole. (i) and (ii) print their own "…3" lines under one "4×3": one card on the 12, filed
    # at its romans (a ledger split cannot lay two of the four items on each roman). (iii) ("first correct…6, second
    # correct..3") and (iv) ("6") a card each at its roman, the equation shown; the amphoteric substance ("6"),
    # printed after the (15), the letter's.
    'Q9(b)': {'split': [
        {'question': 'Define (i) an acid, (ii) a base, in terms of the Brønsted-Lowry theory.',
         'rows': [('pt', 0, 3), ('pt', 1, 3, {'note': 0}), ('pt', 2, 3), ('pt', 3, 3, {'note': 1})],
         'roman': 'i', 'span': 'ii'}],
        'picture': False, 'topic': P + '8-2'},
    'Q9(b)(iii)': {'stem': [], 'question': 'Identify (iii) two acids,', 'rows': [('any', [0, 1], 2, [6, 3], {'note': 0})],
                   'picture': False, 'qfigure': _Q9B, 'topic': P + '8-2'},
    'Q9(b)(iv)': {'split': [
        {'stem': ['Identify'], 'question': 'one acid-base conjugate pair in the following reaction:',
         'rows': [('pt', 0, 6, {'note': 0})], 'qfigure': _Q9B},
        {'stem': [], 'question': 'What is meant by an amphoteric substance?', 'rows': [('pt', [1, 2], 6, {'note': 1})],
         'at': 'Q9(b)'}],
        'picture': False, 'topic': P + '8-2'},

    # ---------------------------------------------------------------- Q10 --
    # Figure 15 (A, B, C) is shown as a crop on the parts that name its glassware.
    'Q10(i)': {'picture': False, 'qfigure': _asking(_FIG15, 'A', 'B', 'C')},
    'Q10(ii)': {'rows': [('any', [0, 1, 2, 3, 4, 5, 6, 7, 8], 3, [3, 3, 3], {'sep': '/', 'note': 0})],
                'note': 'The scheme adds "[no penalty if reference is to use of NaOH instead of HCl]".',
                'picture': False, 'qfigure': _asking(_FIG15, 'B')},
    'Q10(iii)': {'picture': False, 'qfigure': _asking(_FIG15, 'B')},
    'Q10(iv)': {'rows': [('any', [0], 1, [6], {'sep': ','})], 'picture': False},
    'Q10(v)': {'rows': [('any', [0], 1, [6], {'sep': ','})], 'picture': False},
    # The colour depends on the indicator named in (v): one route per indicator, each "…6", its part-mark note kept.
    'Q10(vi)': {'rows': [('pt', 0, 6, {'piece': 1, 'sep': '…', 'route': 'A',
                                       'note': 'The scheme adds "[yellow or red …3]".'}),
                         ('pt', 1, 6, {'piece': 1, 'sep': '…', 'route': 'B',
                                       'note': 'The scheme adds "[pink /purple …3]".'}),
                         ('pt', 2, 6, {'piece': 1, 'sep': '…', 'route': 'C',
                                       'note': 'The scheme adds "[blue or red …3]".'})],
                'picture': False, 'qfigure': _asking(_FIG15, 'C')},
    # The formula and the substitution are stacked fractions the text layer garbles (lines 1 and 0 are the formula's
    # one printed line; line 2, "2", is the substitution): the formula as read, the substitution an 'ask' row, the
    # answer (after "(M₂ =)"), and the working shown.
    'Q10(vii)': {'rows': [('pt', [1, 0], 3, {'note': 'The scheme writes the formula as two fractions; its working is '
                                                     'shown below.'}),
                          ('ask', 3, {'note': 'This row is the scheme\'s substitution, shown below, priced …3.'}),
                          ('pt', 4, 3, {'piece': 2, 'sep': '=)',
                                        'note': 'The scheme adds "[correct formula, incorrect substitution …6 max]" '
                                                'and "[0.14 or incorrect rounding (–1)]".'})],
                 'picture': False,
                 'solution': {'page': 20, 'rect': (40, 70, 545, 156),
                              'alt': 'The marking scheme\'s working: V1M1 over n1 = V2M2 over n2 / 26.335, …3; 24.7 × '
                                     '0.12 over 1 = 20 × M2 over 1, …3; (M2 =) 0.1482 (M) (0.1482 – 0.15 (M)), …3; '
                                     '[correct formula, incorrect substitution …6 max]; [0.14 or incorrect rounding '
                                     '(–1)].'}},
    'Q10(viii)': {'rows': [('any', [[0, 1]], 1, [6], {'sep': ','})], 'picture': False},

    # ---------------------------------------------------------------- Q11 --
    # Figure 16 shown as a crop for the collar.
    'Q11(a)': {'picture': False, 'qfigure': _FIG16},
    # Five asks, each its own tariff ("6", "any one…6", "first correct…6, second correct..3", "6", "2×3"). "this
    # homologous series" points back at the ask before it: that ask is its stem. The scheme draws butane.
    'Q11(b)': {'split': [
        {'stem': [_F16], 'question': 'To which homologous series do both methane and butane belong?',
         'rows': [('pt', 0, 6)]},
        {'stem': ['To which homologous series do both methane and butane belong?'],
         'question': 'Name one other member of this homologous series.', 'rows': [('any', [1], 1, [6], {'sep': ','})]},
        {'stem': [], 'question': 'Give two sources of methane (CH4).',
         'rows': [('any', [3], 2, [6, 3], {'sep': ','})]},
        {'stem': ['Butane is a saturated hydrocarbon.'], 'question': 'What does this tell you about its structure?',
         'rows': [('pt', 5, 6)]},
        {'stem': [], 'question': 'Sketch the molecular structure of butane (C4H10).',
         'rows': [('crit', 9, 3), ('crit', 10, 3, {'note': 0})],
         'solution': {'page': 21, 'rect': (85, 358, 230, 430),
                      'alt': 'The marking scheme\'s structure of butane: four carbon atoms C in a row joined by single '
                             'lines, each joined to an H above and below, and an H at each end: ten H in all.'}}],
        'picture': False, 'topic': P + '8-4'},
    # The definition ("3×3") and the energy ("9"), a card each.
    'Q11(c)': {'split': [
        {'stem': [], 'question': 'What is meant by the heat of combustion of a substance?',
         'rows': [('pt', 0, 3), ('pt', 1, 3), ('pt', 2, 3, {'note': 0})]},
        {'stem': [_CH4], 'question': 'How much energy is released when 0.05 moles of methane are burned?',
         'rows': [('pt', 3, 9, {'note': 'The scheme adds "[ignore negative sign]" and "[17900 (kJ) …..3]".'})]}],
        'picture': False, 'topic': P + '8-5'},
    'Q11(d)': {'stem': [], 'rows': [('any', [[0, 1]], 1, [9], {'sep': '/'})], 'picture': False, 'topic': P + '8-5'},

    # ---------------------------------------------------------------- Q12 --
    # The letter's "Describe the appearance of (i) ethanol, (ii) sodium, at room temperature." (each "2×3") is a first
    # run of romans the census holds in the letter's text: a card each at the letter. The calculations (i) ("6, 3")
    # and (ii) ("2×3") are the leaves, after "If 69 g ..., calculate" with the data printed after (iii).
    'Q12(a)(i)': {'split': [
        {'stem': [_ETH], 'question': 'Describe the appearance of (i) ethanol,', 'rows': [('pt', 0, 3), ('pt', 1, 3)],
         'at': 'Q12(a)'},
        {'stem': [_ETH, _DATA12, _CALC12], 'question': 'the number of moles of ethanol used',
         'rows': [('pt', 2, 6), ('pt', 3, 3, {'note': 0})]}],
        'picture': False, 'topic': P + '8-5'},
    'Q12(a)(ii)': {'split': [
        {'stem': [_ETH, 'Describe the appearance of'], 'question': 'sodium, at room temperature.',
         'rows': [('pt', 0, 3), ('pt', 1, 3)], 'at': 'Q12(a)'},
        {'stem': [_ETH, _DATA12, _CALC12], 'question': 'the mass of sodium needed to react with the ethanol',
         'rows': [('pt', 2, 3), ('pt', 3, 3, {'note': 0})]}],
        'picture': False, 'topic': P + '8-5'},
    'Q12(a)(iii)': {'stem': [_ETH, _DATA12, _CALC12], 'question': 'the number of moles of hydrogen produced.',
                    'picture': False, 'topic': P + '8-5'},
    # The table ("6×3"): lift each printed entry with its row and column headers as a scored row.
    # The protons and neutrons ((i) and (ii) priced together, "first correct …6, second correct… 3": one card)
    # and the configuration ("2×3"), a card each.
    'Q12(b)': {'split': [
        {'stem': ['There are three subatomic particles: protons, neutrons and electrons.'],
         'question': 'Copy and complete the following table, filling in the missing information, in your answerbook.',
         'rows': [('cells', 23, [(128, 171, 168, 188), (332, 156, 364, 174), (341, 171, 354, 188)], 3),
                  ('cells', 23, [(126, 185, 172, 202), (201, 156, 289, 174), (224, 185, 265, 202)], 3),
                  ('cells', 23, [(126, 185, 172, 202), (332, 156, 364, 174), (341, 185, 354, 202)], 3),
                  ('cells', 23, [(126, 185, 172, 202), (433, 156, 476, 174), (448, 185, 461, 202)], 3),
                  ('cells', 23, [(125, 198, 174, 216), (201, 156, 289, 174), (207, 198, 283, 241)], 3),
                  ('cells', 23, [(125, 198, 174, 216), (433, 156, 476, 174), (445, 198, 464, 216)], 3)],
         'qfigure': _TABLE12B,
         'solution': {'page': 23, 'rect': (100, 155, 507, 241),
                      'alt': 'The marking scheme\'s table completed. Proton: mass 1. Neutron: location in atom nucleus, '
                             'mass 1, charge 0. Electron: location in atom electron cloud or outside nucleus, charge –1.'}},
        {'stem': ['The atomic number of a fluorine (F) atom is 9 and its mass number is 19.'],
         'question': 'How many (i) protons, (ii) neutrons, are there in the fluorine atom?',
         'rows': [('any', [1, 2], 2, [6, 3], {'note': 0})]},
        {'question': 'Write the electronic (s, p) configuration for a fluorine atom.',
         'rows': [('pt', 4, 3), ('pt', 5, 3, {'note': 1})]}],
        'picture': False, 'topic': P + '8-0'},
    # Four asks, each its own tariff ("6, 3"; "6, 3, 3", "first correct statement 6, either of remaining statements …3
    # each"; "any one …6"; "5, 1", the completed equation earning 5 for one correct product). The equation is shown.
    'Q12(c)': {'split': [
        {'question': 'What is the electrochemical series?', 'rows': [('pt', 0, 6), ('pt', 1, 3, {'note': 0})]},
        {'stem': ['The following list shows three elements in order of their positions in the electrochemical series: '
                  'potassium magnesium copper'],
         'question': 'Explain why the elements are in this order by considering their reaction (if any) with water.',
         'rows': [('any', [2, 3, 4], 3, [6, 3, 3],
                   {'note': 'The scheme prices the statements "first correct statement 6, either of remaining '
                            'statements …3 each", and adds "[potassium is the most reactive, copper is the least '
                            'reactive …9]".'})]},
        {'question': 'Name one element that is below copper in the electrochemical series.',
         'rows': [('any', [6], 1, [6], {'sep': ','})]},
        {'question': 'Copy and complete the following equation:',
         'rows': [('pt', 8, 5, {'note': 'The scheme gives 5 marks for one correct product.'}), ('crit', 10, 1)],
         'qfigure': _EQ12C}],
        'picture': False, 'topic': P + '8-3'},
}

# Codex final source-formula review — 14 December 2026.
# Blank-ToUnicode glyphs inspected in the scheme's printed formulas on pp8,10,14,20.
_REGION_GLYPHS={'Cambria#20Math':{2868:'0',2869:'1',2870:'2',2872:'4',2874:'6',2875:'7',2876:'8',2877:'9',484:'.',3048:'u',3049:'v',3033:'f',3397:'+',3400:'×',3404:'=',3014:'M',3118:'2',2780:'3',2779:'2',2785:'8',2784:'7'}}
def _region(page,boxes,marks,**opts):
    return ('region',page,boxes,marks,{'glyphs':_REGION_GLYPHS,**opts})
# These five printed properties are independently selectable; the print omits
# a comma between the third and fourth, so coordinates identify their words.
LEDGER['Q3']['split'][2]['rows']=[('any',[{'page':8,'region':[b]} for b in [(45,348,81,364),(82,348,115,364),(116,348,202,364),(203,348,282,364),(45,360,205,377)]],2,[6,6])]
LEDGER['Q3']['split'][4]['rows']=[_region(8,[(44,516,157,544)],6,route='calculation'),_region(8,[(44,551,105,570)],3,route='calculation',note='[no unit or incorrect unit (–1)][mathematical error with fractions (–1)][incorrect substitution (–1)]'),_region(8,[(44,601,211,620)],9,route='diagram',note='[no unit or incorrect unit (–1)]')]
# Keep the scheme's surprising low-temperature statement as printed, flagged.
LEDGER['Q4(ii)']['split'][1]['note']='The reasons are reproduced as printed in the scheme.'
# Slash and comma separators both divide the printed disadvantages.
LEDGER['Q4(ii)']['split'][2]['rows']=[('any',[{'page':9,'region':b} for b in [[(45,605,191,622)],[(198,605,331,622)],[(337,605,501,622),(45,618,108,635)],[(109,618,468,635)],[(469,618,487,635),(45,631,198,648)],[(199,631,324,648)]]],2,[6,3])]
LEDGER['Q5(a)(ii)']['split'][0]['rows']=[_region(10,[(44,272,115,306)],3),_region(10,[(44,306,90,330)],3,note='[no unit or incorrect unit (–1)] [6/9 /0.67A…3]')]
# Missing fraction glyphs in the oxygen-percentage calculation.
LEDGER['Q7(g)']={'rows':[('pt',0,3),_region(14,[(44,455,131,479)],3,note='[32 ...3]')]}
LEDGER['Q8(b)']['split'][4]['stem']=[LEDGER['Q8(b)']['split'][3]['question']]
LEDGER['Q10(vii)']['rows']=[_region(20,[(44,70,158,96)],3),_region(20,[(44,96,125,116)],3),('pt',4,3,{'piece':2,'sep':'=)','note':'[correct formula, incorrect substitution …6 max] [0.14 or incorrect rounding (–1)]'})]

# Preserve the given arrangement or material without a second instruction.
LEDGER['Q5(a)(ii)']['split'][2]['stem']=[LEDGER['Q5(a)(ii)']['split'][1]['question'].split('in which ',1)[1]]
LEDGER['Q8(b)']['split'][4]['stem']=[LEDGER['Q8(b)']['split'][3]['question'].removeprefix('Name ')]

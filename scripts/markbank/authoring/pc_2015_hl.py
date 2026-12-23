"""Physics and Chemistry 2015 Higher Level: the units the scheme's cells do not settle on their own.

Read against the scheme (2015-hl.pdf, 32 pages, marking pages 4 to 30 in the file) and the paper (12 pages), each
region rendered and looked at on 12 December 2026. Every row is a line, or a piece of a line, the scheme prints; every
mark is the scheme's cell. This is an older ("era A") scheme: the reprint is bold with the ask's tariff at the right
margin, and each answer line is priced at its end ("…3").

One card per ask the scheme prices with its own tariff (rulings of 10 and 11 Dec 2026): letters that print several
asks, each with its own tariff, are split ('split'); an ask that only points back ("Explain your answer.") stays with
the ask it explains. Romans printed inside one sentence that the census holds whole are a card per roman where each
carries its own tariff ('roman'); where one closing prices them ("first correct …5, second correct …1") they are one
card on the printed total. Asks printed after a letter's romans are the letter's ('at').
"""

P = 'physics-and-chemistry-'

# ---------------------------------------------------------------- paper crops (each opened and looked at)
_FIG7 = {'page': 5, 'rect': (360, 350, 560, 525),
         'alt': 'Figure 7: a generator. A rectangular coil C turns between the poles N and S of a magnet; its ends '
                'run to two rings on the axle, labelled A, each touched by a block labelled B.'}
_FIG7_LABELS = [('A', 'the rings on the coil\'s axle'), ('B', 'the blocks pressing on the rings'),
                ('C', 'the coil turning between the magnet\'s poles')]
_FISSION = {'page': 5, 'rect': (190, 555, 510, 578),
            'alt': 'The paper\'s equation: uranium-235 (atomic number 92) plus a neutron gives barium-141 (56), '
                   'krypton-92 (36), three neutrons and energy.'}
_FUSION = {'page': 5, 'rect': (190, 648.5, 435, 667),
           'alt': 'The paper\'s equation: hydrogen-3 (atomic number 1) plus hydrogen-2 (1) gives helium-4 (2), a '
                  'neutron and energy.'}
_LITHIUM = {'page': 5, 'rect': (190, 728.5, 432, 747),
            'alt': 'The paper\'s equation: lithium-7 (atomic number 3) plus hydrogen-1 (1) gives two helium-4 (2) '
                   'nuclei and energy.'}
_Q4TABLE = {'page': 4, 'rect': (115, 141, 525, 196),
            'alt': 'The paper\'s table: temperature (°C) –13, 17, 37, 57, 87, 117; volume (cm³) 800, 900, 960, 1020, '
                   '1110, 1200.'}
_Q9TABLE = {'page': 8, 'rect': (50, 566, 572, 627),
            'alt': 'The paper\'s table: volume (cm³) of NH4OH added 0.0, 6.0, 10.0, 11.0, 11.7, 12.0, 12.2, 12.4, '
                   '12.9, 15.0, 20.0, 22.0; pH 1.0, 1.2, 1.5, 1.7, 2.0, 2.7, 4.7, 7.2, 8.0, 8.6, 8.8, 9.0.'}
_Q10EQ = {'page': 9, 'rect': (165, 182, 385, 238),
          'alt': 'The paper\'s three reactions: 2Al + 6H+ → 2Al3+ + 3H2; 2NaF + CaCl2 → 2NaCl + CaF2; SnO2 + 2C → '
                 'Sn + 2CO.'}
_FIG14 = {'page': 10, 'rect': (400, 75, 525, 205),
          'alt': 'Figure 14: a block of identical spheres packed closely in layers.'}
_Q12D = {'page': 10, 'rect': (130, 640, 440, 686),
         'alt': 'The paper\'s three heats of formation: S(s) + O2(g) → SO2(g), ΔH = –297.2 kJ mol⁻¹; H2(g) + ½O2(g) → '
                'H2O(l), ΔH = –285.8 kJ mol⁻¹; H2(g) + S(s) → H2S(g), ΔH = –20.6 kJ mol⁻¹.'}


def _fig(base, labels, *asked):
    return dict(base, labels=[(a, b, a in asked) for a, b in labels])


# ---------------------------------------------------------------- lead-ins a card needs, lifted from the paper
_Q3 = ['A beam of monochromatic light undergoes refraction when it passes through a triangular glass prism.',
       'A beam of white light undergoes refraction and dispersion when it passes through the same prism.']
_Q6A = ['A negatively-charged zinc plate rests on the cap of an electroscope as shown in Figure 6.']
_Q6B_ISS = ['The acceleration due to gravity at the orbit of the international space station (ISS) around the Earth '
            'is 8.61 m s–2.']
_Q6C = ['Figure 7 shows a generator in which coil C rotates inside a magnetic field.']
_Q6D = ['In a nuclear reactor uranium–235 is bombarded with neutrons and the following is a typical energy releasing '
        'reaction that occurs.']
_Q8D = ['One of the electrons in a nitrogen atom is described by the set of quantum numbers {2, 0, 0, +½}.']
_Q9 = ['A student titrated an ammonium hydroxide (NH4OH) solution against 25.0 cm3 volumes of a 0.10 M solution of '
       'hydrochloric acid (HCl). Ammonium hydroxide solution is a weak base. On average, 12.25 cm3 of the ammonium '
       'hydroxide solution was required for neutralisation. The equation for the titration reaction is as follows. '
       'NH4OH + HCl → NH4Cl + H2O']
_Q9E = ['In one of these titrations the student also measured the pH of the contents of the beaker, as the ammonium '
        'hydroxide solution was added from the burette as shown in Figure 11. The data in the table were obtained.']
_Q10E = ['During the electrolysis of molten potassium iodide (KI), purple iodine (I2) vapour was observed at the anode '
         'and molten potassium metal was produced at the cathode.']
_Q12A = ['Copper is a transition metal. A small part of its crystal structure is shown in Figure 14.']
_Q12B = ['Simple compounds of chlorine can have ionic or covalent bonding.']
_HESS = ('Use Hess’s law and the heats of formation above to calculate the heat change for the following reaction used '
         'to desulfurise fuels in oil refineries. SO2 (g) + 2H2S (g) → 3S (s) + 2H2O (l)')

LEDGER = {
    # ---------------------------------------------------------------- Q1
    # The drawing, "2×3", is the scheme's too.
    'Q1(m)': {'solution': {'page': 5, 'rect': (295, 359, 475, 618),
                           'alt': 'The marking scheme\'s drawing: a vertical wire with an arrow pointing up passes '
                                  'through a sheet; around the wire on the sheet, four concentric circles with '
                                  'arrows going anticlockwise.'}},

    # ---------------------------------------------------------------- Q2
    # (i) "6" and (ii) "3", printed inside one sentence: a card per roman.
    'Q2(a)': {'split': [
        {'question': 'Define (i) force,', 'rows': [('pt', [0, 1], 6, {'unit': 'Q2(a)(i)', 'note': 0})], 'roman': 'i'},
        {'stem': ['Define'], 'question': 'momentum.', 'rows': [('pt', 0, 3, {'unit': 'Q2(a)(ii)', 'note': 0})],
         'roman': 'ii'}]},
    # The expression is printed as fractions: the scheme's lines are shown.
    'Q2(b)': {'solution': {'page': 6, 'rect': (52, 197, 545, 256),
                           'alt': 'The marking scheme\'s answer: F ∝ // F = // F =, …3; (mv – mu) over t // k(mv – '
                                  'mu) over t, …3.'}},
    'Q2(e)': {'picture': False, 'note': 'The scheme adds "[no labels…(–1)]" and "[‘ticker tape’ instead of ‘ticker (tape) timer’…(–1)]".'},
    # Three wordings, "//" between them, each in two halves "…3" and "…3": a route each (the "//" after each half
    # cut away).
    'Q2(d)': {'rows': [('pt', 0, 3, {'piece': 1, 'route': 'A'}), ('pt', 4, 3, {'piece': 1, 'route': 'A'}),
                       ('pt', [1, 2], 3, {'piece': 1, 'route': 'B'}), ('pt', 5, 3, {'piece': 1, 'route': 'B'}),
                       ('pt', 3, 3, {'route': 'C'}), ('pt', 6, 3, {'route': 'C', 'note': 0})]},

    # ---------------------------------------------------------------- Q3
    # The description "3×3", the infrared "3" and its detection "3": a card each. Lines 0 to 2 are the labels of the
    # scheme's diagram, shown.
    'Q3(c)': {'split': [
        {'question': 'Describe with the aid of a labelled diagram how you would use a prism and lenses to project a '
                     'spectrum of white light onto a screen.',
         'rows': [('pt', 3, 3), ('pt', 4, 3), ('pt', 5, 3, {'note': 0})],
         'solution': {'page': 8, 'rect': (140, 283, 425, 408),
                      'alt': 'The marking scheme\'s diagram: a light source, a lens, a triangular prism, a second '
                             'lens and a screen, with the beam drawn through them.'}},
        {'question': 'Show on your diagram where you would expect to be able to detect infrared radiation.',
         'rows': [('pt', 6, 3)]},
        {'question': 'How could you detect the presence of this invisible radiation?', 'rows': [('pt', 7, 3)]}],
        'picture': False},
    # The ray diagram "2×3" and the use "6": a card each.
    'Q3(e)': {'split': [
        {'question': 'Use a ray diagram to show how a magnified erect image is produced by a concave mirror.',
         'rows': [('pt', 0, 3), ('pt', 1, 3)],
         'solution': {'page': 9, 'rect': (232, 122, 480, 278),
                      'alt': 'The marking scheme\'s ray diagram: an object inside the focus of a concave mirror, two '
                             'rays reflected from the mirror, and their lines traced back to an upright, larger image '
                             'behind the mirror.'}},
        {'question': 'Give a use for a concave mirror based on its magnifying ability.', 'rows': [('pt', 2, 6)],
         'topic': P + '5-1'}],
        'picture': False},

    # ---------------------------------------------------------------- Q4
    # Two routes, "or" between them, "…3" for each half.
    'Q4(a)': {'question': 'State Charles’ law.',
              'rows': [('pt', 0, 3, {'route': 'A'}), ('pt', [1, 2], 3, {'route': 'A'}),
                       ('pt', 3, 3, {'route': 'B'}), ('pt', 4, 3, {'route': 'B', 'note': 0})]},
    # Two routes, "or" between them: the Kelvin graph's five criteria or the Celsius graph's, "…3" each.
    'Q4(c)(i)': {'rows': [('crit', 0, 3, {'route': 'Kelvin'}), ('crit', 1, 3, {'route': 'Kelvin'}),
                          ('crit', 2, 3, {'route': 'Kelvin'}), ('crit', 3, 3, {'route': 'Kelvin'}),
                          ('crit', 4, 3, {'route': 'Kelvin'}),
                          ('crit', 5, 3, {'route': 'Celsius'}), ('crit', 6, 3, {'route': 'Celsius'}),
                          ('crit', 7, 3, {'route': 'Celsius'}), ('crit', 8, 3, {'route': 'Celsius'}),
                          ('crit', 9, 3, {'route': 'Celsius'})],
                 'picture': False, 'qfigure': _Q4TABLE,
                 'solution': {'page': 10, 'rect': (55, 383, 525, 562),
                              'alt': 'The marking scheme\'s graphs of volume (cm³) against temperature (K): one from '
                                     '0 K, a straight line rising from the origin through six points to about 1200 '
                                     'cm³ at 390 K; the other a close-up of the six points, from 260 K and 800 cm³ to '
                                     '390 K and 1200 cm³, on a straight line.'}},
    'Q4(c)(ii)': {'rows': [('pt', 0, 5, {'route': 'Kelvin'}), ('pt', 1, 1, {'route': 'Kelvin'}),
                           ('pt', 2, 5, {'route': 'Celsius'}), ('pt', 3, 1, {'route': 'Celsius', 'note': 0})],
                  'picture': False},
    'Q4(e)(i)': {'note': 'The scheme adds "[marks available for clear diagrams]".'},
    # The equation is printed as fractions (line 1 is its subscripts): shown.
    'Q4(e)(ii)': {'rows': [('pt', 0, 3, {'note': 'The scheme\'s equation is shown below.'})],
                  'solution': {'page': 11, 'rect': (52, 685, 545, 735),
                               'alt': 'The marking scheme\'s answer: θ = (pθ – p0) over (p100 – p0) × 100 / θ = (Xθ – '
                                      'X0) over (X100 – X0) × 100, …3; [pressure differences inverted (–1)].'}},

    # ---------------------------------------------------------------- Q5
    # The definition "6" and Ohm's law "2×3" (three wordings, "//" between them, in two halves): a card each.
    'Q5(a)': {'split': [
        {'question': 'What is electric current?', 'rows': [('pt', 0, 6)]},
        {'question': 'State Ohm’s law.', 'topic': P + '6-11',
         'rows': [('pt', [1, 2], 3, {'piece': 1, 'route': 'A'}), ('pt', 3, 3, {'piece': 1, 'route': 'A'}),
                  ('pt', [1, 2], 3, {'piece': 2, 'route': 'B'}), ('pt', 3, 3, {'piece': 2, 'route': 'B'}),
                  ('pt', [1, 2], 3, {'piece': 3, 'route': 'C'}),
                  ('pt', 3, 3, {'piece': 3, 'route': 'C', 'note': 0})]}]},
    # The diagram "6, 3, 3" (lines 0 to 3 are its labels; "first correct …6, second two correct …2×3") and the
    # relationship "2×3" (three wordings, "//" between them): a card each.
    'Q5(b)': {'split': [
        {'question': 'Describe, with the aid of a labelled diagram, the apparatus and electrical circuit used in an '
                     'investigation into the heating effect of an electric current in a coil of wire.',
         'rows': [('any', [4, 5, 6, 7, 8, 9, 10], 3, [6, 3, 3])],
         'note': 'The scheme adds "[labels omitted …(–1)][all marks available from good diagram]".',
         'solution': {'page': 12, 'rect': (130, 196, 470, 472),
                      'alt': 'The marking scheme\'s diagram: a coil in water in an insulated container, with a '
                             'thermometer in the water; the coil is wired to a battery through a variable resistor '
                             'and an ammeter.'}},
        {'question': 'What relationship was established?',
         'rows': [('pt', 12, 3, {'piece': 1, 'route': 'A'}), ('pt', 13, 3, {'piece': 1, 'route': 'A'}),
                  ('pt', 12, 3, {'piece': 2, 'route': 'B'}), ('pt', 13, 3, {'piece': 2, 'route': 'B'}),
                  ('pt', 12, 3, {'piece': 3, 'route': 'C'}), ('pt', 13, 3, {'piece': 3, 'route': 'C', 'note': 1})]}],
        'picture': False, 'topic': P + '6-12'},
    # The principle "6" and the conversion "2×3": a card each.
    'Q5(c)': {'split': 'asks'},
    # Line 1's fraction "2.8 over 64" comes through the text layer with its digits reversed ("8.2"; reader defect,
    # reported): the scheme's working is shown.
    'Q5(d)(i)': {'picture': False,
                 'rows': [('pt', 0, 3),
                          ('ask', 3, {'note': 'The scheme\'s calculation, shown below, is priced …3. ' +
                                              'It adds "[no unit or incorrect unit …(–1)]".'})],
                 'solution': {'page': 13, 'rect': (52, 148, 545, 234),
                              'alt': 'The marking scheme\'s working: V = IR / V over I = R / I = V over R, …3; I = 2.8 '
                                     'over 64 = 0.04375 A, …3.'}},
    # The scheme rewords both asks ("minimized", "over long distances"): the paper's words. The way "9" and the
    # reason "3": a card each.
    'Q5(e)': {'split': [
        {'stem': ['Energy loss due to heating must be minimised when transmitting electricity from generating '
                  'stations to the point of use.'],
         'question': 'Explain how this is achieved.', 'rows': [('pt', [0, 1], 9)]},
        {'question': 'Why is alternating current used in the transmission of electricity?', 'rows': [('pt', 2, 3)]}]},

    # ---------------------------------------------------------------- Q6
    # The photon "2×3", the letter's own ask before its romans (its cells print no dots).
    'Q6(a)': {'rows': [('pt', 0, 3), ('pt', 1, 3, {'note': 0})], 'picture': False},
    # (i)-(iii) are priced together, "max 5×3" beside (i), each line "…3", closed under (iii) by "first two correct
    # describe and explain pairs ... 2 × 6 , ...3 for remainder": one card for (i)-(iii) on 15, a menu of the three
    # describe-and-explain pairs at 6, 6 and 3 (reader pass 7's 'span'). The frequency "2×3" and the energy "2×3",
    # printed after the romans' (15), are the letter's.
    'Q6(a)(i)': {'split': [
        {'stem': ['A negatively-charged zinc plate rests on the cap of an electroscope as shown in Figure 6.'],
         'question': 'Describe and explain what you would expect to observe if the zinc plate were illuminated with (i) '
                     'ultraviolet light from a lamp placed 50 cm from the zinc plate, (ii) ultraviolet light from the '
                     'same lamp placed 10 cm from the zinc plate, (iii) infrared radiation from a lamp placed 10 cm from '
                     'the zinc plate.',
         'rows': [('any', [[0, 1], {'unit': 'Q6(a)(ii)', 'line': [0, 1, 2]}, {'unit': 'Q6(a)(iii)', 'line': [0, 1, 2]}],
                   3, [6, 6, 3], {'note': 'The scheme gives each line "…3", "max 5×3", and closes "first two correct '
                                          'describe and explain pairs ... 2 × 6, ...3 for remainder": each option is '
                                          'one roman\'s describe-and-explain pair.'})],
         'roman': 'i', 'span': 'iii'}],
        'picture': False},
    'Q6(a)(ii)': {'skip': 'answered on the Q6(a)(i)–(iii) card, its lines one option of that card\'s menu'},
    'Q6(a)(iii)': {'split': [
        {'question': 'Calculate the frequency of radiation of wavelength 2.0 × 10–7 m.',
         'rows': [('pt', 4, 3),
                  ('pt', 6, 3, {'piece': 1, 'sep': ' Hz = ',
                                'note': 'The scheme\'s whole line, with its answer, is shown below. It adds "[no unit or '
                                        'incorrect unit …(–1)]".'})],
         'at': 'Q6(a)',
         'solution': {'page': 14, 'rect': (52, 387, 545, 436),
                      'alt': 'The marking scheme\'s working: c = fλ, …3; f = c over λ = 3 × 10⁸ over 2.0 × 10⁻⁷ Hz = '
                             '1.5 × 10¹⁵ Hz, …3.'}},
        {'stem': ['Calculate the frequency of radiation of wavelength 2.0 × 10–7 m.'],
         'question': 'What is the energy of a photon of ultraviolet radiation of this frequency?',
         'rows': [('pt', 7, 3), ('pt', 8, 3, {'note': 1})], 'at': 'Q6(a)'}],
        'picture': False},
    # The law "3×3 or 9" (two routes), the derivation "2×3", the distance "7, 3×3" and the mass's effect with its
    # "Explain your answer." "1" and "1": a card each. The derivation's and the distance's formulas are printed as
    # fractions the text layer breaks into lines of their own (lines 4 to 16): shown.
    'Q6(b)': {'split': [
        {'question': 'State Newton’s law of universal gravitation.',
         'rows': [('pt', 0, 3, {'route': 'words'}), ('pt', 1, 3, {'route': 'words'}),
                  ('pt', 2, 3, {'route': 'words', 'note': 0}),
                  ('pt', 3, 9, {'route': 'formula', 'note': 2})]},
        {'question': 'Using this law, derive the relationship between g the acceleration due to the Earth’s gravity '
                     'and G the gravitational constant.',
         'rows': [('ask', 3, {'note': 'The scheme\'s first line of working, shown below, is priced …3.'}),
                  ('ask', 3, {'note': 'The scheme\'s last line, shown below, is priced …3.'})],
         'solution': {'page': 15, 'rect': (52, 240, 545, 358),
                      'alt': 'The marking scheme\'s derivation: F = GMm over d² and F = mg; GMm over d² = mg, …3; GM '
                             'over d² = g, …3.'}},
        {'stem': _Q6B_ISS,
         'question': 'Calculate the distance of the space station from the surface of the Earth. Take the mass of the '
                     'Earth as 5.97 × 1024 kg and the radius of the Earth as 6.37 × 106 m.',
         'rows': [('ask', 3, {'note': 'The scheme\'s formula, shown below, is priced …3.'}),
                  ('ask', 7, {'note': 'The scheme\'s substitution, shown below, is priced …7.'}),
                  ('pt', 17, 3), ('pt', 18, 3, {'note': 4})],
         'solution': {'page': 15, 'rect': (52, 413, 545, 523),
                      'alt': 'The marking scheme\'s working: GM over d² = g, …3; 8.61 = 6.6742 × 10⁻¹¹ × 5.97 × 10²⁴ '
                             'over d², …7; d = 6.80 × 10⁶ m, …3; r = 6.80 × 10⁶ – 6.37 × 10⁶ = 4.3 × 10⁵ m = 430 km, '
                             '…3.'}},
        {'question': 'If an astronaut’s mass decreased by 3.50 kg while living for a few months in the ISS, how would '
                     'this affect the acceleration due to gravity he or she experienced? Explain your answer.',
         'rows': [('pt', 19, 1), ('pt', [20, 21], 1)]}]},
    # The law "2×3" (two routes, "or" between them), the experiment "3×3", the parts "5, 1", their functions "any
    # one…3", and the sketch with a way of raising the voltage "6, 3" (one closing, "first correct …6, second correct
    # …3", pricing the two together): a card each. Lines 15 and 16 are the axis labels of the scheme's sketch.
    'Q6(c)': {'split': [
        {'question': 'State Faraday’s law of electromagnetic induction.',
         'rows': [('pt', 0, 3, {'route': 'words'}), ('pt', 1, 3, {'route': 'words'}),
                  ('pt', 2, 3, {'route': 'formula'}), ('pt', 3, 3, {'route': 'formula', 'note': 0})]},
        {'question': 'Describe an experiment to demonstrate electromagnetic induction.',
         'rows': [('pt', 4, 3), ('pt', 5, 3), ('pt', 6, 3)]},
        {'stem': _Q6C, 'question': 'Name the parts labelled A and B.', 'rows': [('any', [7, 8], 2, [5, 1])],
         'qfigure': _fig(_FIG7, _FIG7_LABELS, 'A', 'B')},
        {'stem': _Q6C, 'question': 'State the functions of A and B.', 'rows': [('any', [10, 11], 1, [3])],
         'qfigure': _fig(_FIG7, _FIG7_LABELS, 'A', 'B')},
        {'question': 'Sketch the variation of the output voltage with time. Give one way of increasing the output '
                     'voltage from a generator.',
         'rows': [('any', [[13, 14], [17, 18]], 2, [6, 3])],
         'note': 'The scheme prices the sketch and the way together, "first correct …6, second correct …3".',
         'solution': {'page': 16, 'rect': (170, 418, 420, 524),
                      'alt': 'The marking scheme\'s sketch: voltage against time, a sine wave of equal peaks above '
                             'and below the time axis.'}}],
        'picture': False, 'topic': P + '6-16'},
    'Q6(d)(i)': {'stem': _Q6D, 'rows': [('any', [[0, 1]], 1, [3], {'sep': ','})], 'picture': False,
                 'qfigure': _FISSION},
    # (ii) "any one…3", then the letter's own asks after it, each with its tariff: the reaction's name "3", the
    # difficulty "3", mass-energy conservation "6" and the energy released "5×3".
    'Q6(d)(ii)': {'split': [
        {'stem': _Q6D, 'question': 'harmful to the environment.', 'rows': [('any', [0], 1, [3], {'sep': ','})],
         'qfigure': _FISSION, 'note': 'The scheme adds "[allow mention of nuclear weapons or bombs, etc]".'},
        {'question': 'What name is given to the type of nuclear reaction represented by the following equation?',
         'rows': [('pt', 2, 3)], 'at': 'Q6(d)', 'qfigure': _FUSION, 'stem': []},
        {'stem': ['What name is given to the type of nuclear reaction represented by the following equation?'],
         'question': 'Why is it difficult to bring about such a reaction?', 'rows': [('pt', [3, 4], 3)],
         'at': 'Q6(d)', 'qfigure': _FUSION},
        {'question': 'What is meant by mass-energy conservation in a nuclear reaction?', 'rows': [('pt', [5, 6], 6)],
         'at': 'Q6(d)', 'stem': []},
        {'stem': ['In 1932 Cockroft and Walton verified, for the first time, the principle of mass-energy conservation '
                  'in nuclear reactions by bombarding lithium atoms with protons as follows.'],
         'question': 'Use data from pages 47 and 83 of the Formulae and Tables booklet to calculate the number of '
                     'joules of mass-energy released when two helium nuclei are produced in this reaction.',
         'rows': [('pt', 7, 3), ('pt', 8, 3), ('pt', 9, 3), ('pt', [10, 11], 3), ('pt', [12, 13], 3, {'note': 1})],
         'at': 'Q6(d)', 'qfigure': _LITHIUM}],
        'picture': False},

    # ---------------------------------------------------------------- Q7
    # Two routes, "or" between them, "…6" each.
    'Q7(b)': {'rows': [('pt', [0, 1], 6, {'route': 'boron'}), ('pt', [2, 3], 6, {'route': 'carbon'})]},
    # Two wordings, "//" between them, each in two halves "…3" and "…3": a route each.
    'Q7(d)': {'rows': [('pt', 0, 3, {'piece': 1, 'route': 'A'}), ('pt', 1, 3, {'piece': 1, 'route': 'A'}),
                       ('pt', 0, 3, {'piece': 2, 'route': 'B'}), ('pt', 1, 3, {'piece': 2, 'route': 'B', 'note': 0})]},
    # The balanced equation is the scheme's own reprint, set in italic under the paper's.
    'Q7(e)': {'picture': False, 'question': 'Balance the following chemical equation. Na2S2O3 + HCl  NaCl + H2O + S + SO2',
              'rows': [('rp', 2, 6, {'note': 'The scheme adds "[sodium balanced …3, all balanced …6]".'})]},
    # The lift drops the "+." printed after H2NO3 (reader defect, reported): the paper's line is shown.
    'Q7(j)': {'picture': False, 'note': 'The scheme adds "[charge incorrect (–1)]".',
              'qfigure': {'page': 6, 'rect': (80, 438, 412, 462),
                          'alt': 'The paper\'s ask for Q7(j): Identify (i) the conjugate acid of HS⁻ (ii) the '
                                 'conjugate base of H2NO3⁺.'}},
    # (i) and (ii), printed inside one sentence, priced by one closing "first correct …5, second correct …1": one
    # card. Line 1 of (ii) holds the subscripts of Al2O3 and H2O: the scheme's lines are shown.
    'Q7(k)': {'split': [
        {'question': 'Name or give the formula of an oxide that is (i) basic, (ii) amphoteric.',
         'rows': [('any', [{'unit': 'Q7(k)(i)', 'line': 0}, {'unit': 'Q7(k)(ii)', 'line': 0}], 2, [5, 1])],
         'solution': {'page': 19, 'rect': (80, 121, 545, 166),
                      'alt': 'The marking scheme\'s answer: (i) sodium oxide or Na2O, lithium oxide or Li2O, magnesium '
                             'oxide or MgO, etc; (ii) aluminium oxide or Al2O3, zinc oxide or ZnO, water or H2O etc; '
                             'first correct …5, second correct …1.'}}]},
    'Q7(k)(i)': {'skip': 'an option of Q7(k)\'s card: one closing prices (i) and (ii)'},
    'Q7(k)(ii)': {'skip': 'an option of Q7(k)\'s card: one closing prices (i) and (ii)'},
    # The structure "5" is drawn (lines 0 to 9 are its atoms); the circled group "1".
    'Q7(m)': {'rows': [('ask', 5, {'note': 'The scheme draws the structure, shown below, and prices it …5.'}),
                       ('pt', 10, 1, {'note': 0})],
              'solution': {'page': 19, 'rect': (135, 385, 310, 500),
                           'alt': 'The marking scheme\'s drawing: benzocaine, a benzene ring with H2N on one side and '
                                  'C(=O)–O–CH2–CH3 on the other, the C=O group circled.'}},

    # ---------------------------------------------------------------- Q8
    # "(adding) heat or light or electrical energy": three ways, "or" between them; "first correct …5, second correct
    # …1".
    'Q8(a)(ii)': {'rows': [('any', [0], 2, [5, 1], {'sep': ' or '})]},
    'Q8(a)(iii)': {'note': 'The scheme adds "[order unimportant]".'},
    # The orbital "2×3", the number "3" and the s orbital "3" (a drawing, shown): a card each, the s orbital at (i).
    'Q8(c)': {'split': [
        {'question': 'Define an atomic orbital.', 'rows': [('pt', 0, 3), ('pt', 1, 3, {'note': 0})]},
        {'question': 'What is the maximum number of electrons that can occupy any atomic orbital?',
         'rows': [('pt', 2, 3)]},
        {'question': 'Sketch the shape of (i) an s orbital,',
         'rows': [('ask', 3, {'note': 'The scheme draws it, shown below, and prices it …3.'})], 'roman': 'i',
         'solution': {'page': 20, 'rect': (322, 602, 396, 674),
                      'alt': 'The marking scheme\'s s orbital: a circle.'}}]},
    'Q8(c)(ii)': {'stem': ['Sketch the shape of'], 'question': 'a p orbital.',
                  'rows': [('ask', 3, {'note': 'The scheme draws it, shown below, and prices it …3.'})],
                  'solution': {'page': 20, 'rect': (205, 664, 254, 750),
                               'alt': 'The marking scheme\'s p orbital: a figure of eight, two lobes meeting at a '
                                      'point.'}},
    # The configuration "2×3" is the letter's card; (i) and (ii), printed inside one sentence, are priced by one
    # closing "first correct …5, second correct …1" (one card), and the orbital "3" after them is the letter's.
    'Q8(d)': {'rows': [('pt', 0, 3), ('pt', 1, 3, {'note': 0})]},
    'Q8(d)(i)': {'skip': 'an option of the card for "How many (i) main energy levels, (ii) orbitals": one closing '
                         'prices (i) and (ii)'},
    'Q8(d)(ii)': {'split': [
        {'question': 'How many (i) main energy levels, (ii) orbitals, are occupied by electrons in a nitrogen atom?',
         'rows': [('any', [{'unit': 'Q8(d)(i)', 'line': 0}, 0], 2, [5, 1])], 'at': 'Q8(d)'},
        {'stem': _Q8D, 'question': 'Specify the orbital occupied by this electron.',
         'rows': [('pt', 2, 3, {'note': 0})], 'at': 'Q8(d)'}]},

    # ---------------------------------------------------------------- Q9
    # The indicator "3", the colour change "2×3" and the drops "3": a card each.
    'Q9(c)': {'split': [
        {'question': 'Name a suitable indicator for this titration.', 'rows': [('pt', 0, 3)]},
        {'question': 'State the colour change observed at the end point of the titration.',
         'rows': [('pt', 1, 3), ('pt', 2, 3, {'note': 0})]},
        {'question': 'Why should only one or two drops of indicator be used?', 'rows': [('pt', [3, 4], 3)]}]},
    # Two routes, "or" between them, "…3" for each line.
    'Q9(d)(i)': {'stem': _Q9 + ['Calculate the concentration of the ammonium hydroxide solution in'],
                 'question': 'moles per litre,',
                 'rows': [('pt', [0, 1], 3, {'route': 'formula'}), ('pt', 2, 3, {'route': 'formula'}),
                          ('pt', 3, 3, {'route': 'moles'}), ('pt', 4, 3, {'route': 'moles'})]},
    # Lines 2 and 3 are the paper's table, reprinted before (e). The reprint runs into (e)'s lead-in: the paper's words.
    'Q9(d)(ii)': {'stem': _Q9 + ['Calculate the concentration of the ammonium hydroxide solution in'],
                  'question': 'grams per litre.', 'rows': [('pt', 0, 3), ('pt', 1, 3)]},
    # pH "2×3", the graph "2×3, 6, 5" and the reading "1": a card each. The definition's second line, "[H⁺] / hydrogen
    # ion concentration …3", opens in a bracket and is read as a note (reader defect, reported): shown.
    'Q9(e)': {'split': [
        {'stem': [], 'question': 'Define pH.',
         'rows': [('pt', 0, 3), ('ask', 3, {'note': 'The scheme\'s second half of the definition, shown below, is '
                                                    'priced …3.'})],
         'solution': {'page': 23, 'rect': (52, 158, 545, 188),
                      'alt': 'The marking scheme\'s answer: pH = – log [H⁺] / hydrogen ion concentration; …3 for each '
                             'line.'}},
        {'stem': _Q9E,
         'question': 'Use the data in the table above to plot a graph of pH (y-axis) versus volume of ammonium '
                     'hydroxide added (x-axis).',
         'rows': [('crit', 1, 3), ('crit', 2, 3),
                  ('crit', 3, 6, {'note': 'The scheme prices the points "…6, 3, 0".'}), ('crit', 4, 5)],
         'qfigure': _Q9TABLE,
         'solution': {'page': 23, 'rect': (196, 240, 380, 458),
                      'alt': 'The marking scheme\'s graph of pH, 0 to 10, against volume of NH4OH added (cm³), 0 to '
                             '30: the pH rises slowly from 1 to about 2 by 12 cm³, rises steeply near 12.25 cm³ to '
                             'about 8, then slowly to 9 by 22 cm³.'}},
        {'stem': _Q9 + _Q9E,
         'question': 'Use the volume of ammonium hydroxide solution required for neutralisation to estimate the pH at '
                     'neutralisation from your graph.',
         'rows': [('pt', 5, 1, {'note': 1})]}],
        'picture': False},

    # ---------------------------------------------------------------- Q10
    # The definition "6" and the series "3": a card each.
    'Q10(a)': {'split': 'asks', 'picture': False},
    'Q10(b)': {'picture': False, 'note': 'The scheme adds "[allow ‘zinc galvanises’ instead of the first two points for …3]".'},
    # The reactions "4×3": three pairs of statements, "…3" each line, "any two pairs of statements …4×3"; the
    # oxidising agents "5, 1". A card each; the paper's reactions are shown. The paper says "reagent".
    'Q10(c)': {'split': [
        {'question': 'Explain which, if any, of the following is / are redox reactions.',
         'rows': [('any', [[0, 1], [2, 3], [4, 5]], 2, [6, 6])],
         'note': 'The scheme prices each line of a pair "…3": any two pairs of statements, "…4×3".',
         'qfigure': _Q10EQ},
        {'question': 'Identify clearly any substance acting as an oxidising reagent in the reactions above.',
         'rows': [('any', [7, 8], 2, [5, 1])], 'qfigure': _Q10EQ}],
        'picture': False},
    # The equation "2×3" and the reason "3": a card each.
    'Q10(d)': {'split': 'asks', 'picture': False},
    # The anode's equation "2×3" (four wordings, "//" between them; line 1 holds the charges of line 2, shown), the
    # mass "4×3" and the conduction "3": a card each. The paper prints "5 A" and "6 minutes".
    'Q10(e)': {'split': [
        {'stem': _Q10E, 'question': 'Write a balanced equation for the reaction that took place at the anode.',
         'rows': [('pt', 0, 3), ('ask', 3, {'note': 'The scheme\'s right-hand sides, shown below, are priced …3.'})],
         'solution': {'page': 25, 'rect': (52, 70, 545, 122),
                      'alt': 'The marking scheme\'s answer: I⁻ // I⁻ – e⁻ // 2I⁻ // 2I⁻ – 2e⁻, …3; (→ I + e⁻) → ½I2 '
                             '+ e⁻ // (→ I) → ½I2 // (→ 2I + 2e⁻) → I2 + 2e⁻ // (→ 2I) → I2, …3.'}},
        {'stem': _Q10E,
         'question': 'What mass of potassium metal was produced when a current of 5 A flowed through the electrolyte '
                     'for 6 minutes?',
         'rows': [('pt', 3, 3), ('pt', 4, 3), ('pt', 5, 3), ('pt', 6, 3)]},
        {'stem': _Q10E, 'question': 'Explain how the current was conducted through the electrolyte.',
         'rows': [('pt', 7, 3)]}],
        'picture': False},

    # ---------------------------------------------------------------- Q11
    # The scheme prints "6" beside the ask and "…3" beside its one answer; the question's printed total (39) counts 6.
    'Q11(a)(iii)': {'rows': [('pt', 0, 6, {'note': 'The scheme prints the tariff "6" beside this ask and "…3" beside '
                                                   'its answer; the question\'s total, 39, counts 6.'})]},
    # The families "3×3" and the second members "4×3" (drawn in a table, shown): a card each.
    'Q11(a)(v)': {'split': [
        {'question': 'Name three families of aliphatic compounds that contain carbon and hydrogen only.',
         'rows': [('pt', 0, 3), ('pt', 1, 3), ('pt', 2, 3)]},
        {'question': 'Draw the structural formula and give the IUPAC name for the second member of any two of the '
                     'families you name.',
         'rows': [('crit', 3, 6, {'note': 'The scheme prices this "….2×3".'}),
                  ('crit', 4, 6, {'note': 'The scheme prices this "….2×3" and adds "[if first member of the alkenes or '
                                          'alkynes given….(–3) but once only]".'})],
         'solution': {'page': 26, 'rect': (88, 328, 520, 532),
                      'alt': 'The marking scheme\'s table: ethane drawn as H3C–CH3 and in full, named ethane; propene '
                             'drawn as a skeletal line and in full, named propene; propyne drawn as a skeletal line '
                             'and as HC≡C–CH3, named propyne.'}}]},
    # The diagram's three criteria (lines 0 to 4 are its labels), and the scheme's diagram.
    'Q11(b)(iv)': {'rows': [('crit', 5, 3), ('crit', 6, 3), ('crit', 7, 3, {'note': 0})],
                   'solution': {'page': 27, 'rect': (120, 290, 490, 446),
                                'alt': 'The marking scheme\'s diagram: water drips from a tap funnel onto solid X in a '
                                       'flask; a delivery tube runs to a gas jar of water upside down in a trough, '
                                       'collecting C2H2.'}},

    # ---------------------------------------------------------------- Q12
    # The definition "2", the property "8", the bonding "2×3" and (i) "5" and (ii) "1", printed inside one sentence: a
    # card each, (i) and (ii) at their romans.
    'Q12(a)': {'split': [
        {'question': 'Define transition elements in terms of electron configuration.', 'rows': [('pt', [0, 1], 2)]},
        {'question': 'Give a property characteristic of a transition metal compound.',
         'rows': [('any', [2], 1, [8], {'sep': '/'})]},
        {'stem': _Q12A, 'question': 'Describe the bonding within this metallic crystal.',
         'rows': [('pt', 3, 3), ('pt', 4, 3)], 'qfigure': _FIG14},
        {'stem': _Q12A,
         'question': 'Explain in terms of the crystal structure and bonding why copper is (i) an excellent electrical '
                     'conductor,', 'rows': [('pt', 0, 5, {'unit': 'Q12(a)(i)'})], 'roman': 'i', 'qfigure': _FIG14},
        {'stem': _Q12A + ['Explain in terms of the crystal structure and bonding why copper is'],
         'question': 'a good conductor of heat.', 'rows': [('pt', 0, 1, {'unit': 'Q12(a)(ii)'})], 'roman': 'ii',
         'qfigure': _FIG14}],
        'picture': False},
    # The bonding "3", electronegativity "2×3" and the reason "3": a card each.
    'Q12(b)': {'split': [
        {'question': 'Describe the bonding in a chlorine (Cl2) molecule.', 'rows': [('pt', 0, 3)]},
        {'question': 'Define electronegativity.', 'rows': [('pt', 1, 3), ('pt', 2, 3, {'note': 0})]},
        {'question': 'Give a reason why electronegativity values increase across the third period of the periodic '
                     'table.', 'rows': [('pt', [3, 4], 3)]}],
        'picture': False},
    # (i) and (ii), printed inside one sentence, priced by one closing "5, 1": one card, the letter's.
    'Q12(b)(i)': {'split': [
        {'stem': _Q12B,
         'question': 'Referring to the electronegativity values of any of the first 18 elements, give the formula of a '
                     'compound of chlorine that has (i) ionic bonding, (ii) polar-covalent bonding.',
         'rows': [('any', [0, {'unit': 'Q12(b)(ii)', 'line': 0}], 2, [5, 1])], 'at': 'Q12(b)'}],
        'picture': False},
    # HCl or HBr "2×2", the letter's.
    'Q12(b)(ii)': {'split': [
        {'stem': [], 'question': 'Explain whether you would expect HCl or HBr to have the stronger bond.',
         'rows': [('pt', 2, 2), ('pt', 3, 2)], 'at': 'Q12(b)'}],
        'picture': False},
    # "2×3": two answers, the second line printed without its "…3".
    'Q12(c)(iii)': {'picture': False, 'rows': [('pt', 0, 3), ('pt', 1, 3, {'note': 'The scheme prints no mark at the end of this line; '
                                                                 'its tariff for (iii) is "2×3".'})]},
    'Q12(c)(iv)': {'picture': False, 'rows': [('pt', 0, 3, {'note': 0})]},
    # The definition "2×3", the heat change "6, 3×3" ("first line correct …6, each other line correct …3×3"; lines 3 to
    # 5 are its other lines, their subscripts set apart in the text layer: shown) and the reason "1": a card each.
    'Q12(d)': {'split': [
        {'question': 'Define heat of formation.', 'rows': [('pt', 0, 3), ('pt', 1, 3, {'note': 0})]},
        {'stem': ['Consider the following three heats of formation.'], 'question': _HESS, 'qfigure': _Q12D,
         'rows': [('pt', 2, 6),
                  ('ask', 3, {'note': 'The scheme\'s second line, shown below, is priced …3.'}),
                  ('ask', 3, {'note': 'The scheme\'s third line, shown below, is priced …3.'}),
                  ('ask', 3, {'note': 'The scheme\'s last line, shown below, is priced …3.'})],
         'solution': {'page': 29, 'rect': (52, 646, 545, 720),
                      'alt': 'The marking scheme\'s working: SO2(g) → S(s) + O2(g), ΔH = 297.2 kJ; 2H2S(g) → 2H2(g) '
                             '+ 2S(s), ΔH = 41.2 kJ; 2H2(g) + O2(g) → 2H2O(l), ΔH = –571.6 kJ; added: SO2(g) + '
                             '2H2S(g) → 3S(s) + 2H2O(l), ΔH = –233.2 kJ. First line correct …6, each other line '
                             'correct …3×3.'}},
        {'question': 'Why is it desirable to remove sulfur compounds from fuels as part of oil refining?',
         'rows': [('pt', [7, 8], 1)]}],
        'picture': False},
}

# Photographs and pages no ask needs (Figure 4 a crashed car, Figure 8 an eye, Figure 12 a watering can and a tin,
# Figure 15 a cracked wall; the data of Q5(d) and Q7(e) are in the words); Figure 10 is needed only where the ask
# names its levels or lines, Figure 13 only where the ask names X or the conversion.
for _k in ('Q2(f)(iv)', 'Q5(d)(ii)', 'Q7(f)', 'Q8(a)(i)', 'Q8(a)(ii)', 'Q11(b)(ii)', 'Q11(b)(v)', 'Q12(c)(i)',
           'Q12(c)(ii)', 'Q12(c)(v)'):
    LEDGER.setdefault(_k, {})['picture'] = False

# Topics the automatic filing gets plainly wrong (by the ask's own words).
_TOPICS = {
    'Q1(d)': '5-1',                                     # real and virtual images
    'Q1(h)': '1-3',                                     # moles of gas at the same volume, temperature and pressure
    'Q1(k)': '6-9',                                     # a cell and a capacitor
    'Q3(d)(i)': '5-1', 'Q3(d)(ii)': '5-1', 'Q3(d)(iii)': '5-1', 'Q3(d)(iv)': '5-1',   # a concave mirror
    'Q7(h)': '8-1',                                     # the shape of a molecule
    'Q7(o)': '8-4',                                     # uses of organic chemicals
}
for _k, _v in _TOPICS.items():
    LEDGER.setdefault(_k, {})['topic'] = P + _v

# Photo review: Q3(d) starts a separate mirror problem; the prism lead-in is Q3(a)–(c).
for _k in ('Q3(d)(i)', 'Q3(d)(ii)', 'Q3(d)(iii)', 'Q3(d)(iv)'):
    LEDGER.setdefault(_k, {})['stem'] = ['The graph in Figure 5 shows the relationship between image distance v and magnification m for a concave mirror.']

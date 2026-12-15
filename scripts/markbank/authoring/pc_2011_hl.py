"""Physics and Chemistry 2011 Higher Level: the units the scheme's cells do not settle on their own.

Read against the scheme (2011-hl.pdf, 30 pages, marking pages 3 to 29 in the file) and the paper (12 pages), each
region rendered and looked at on 14 December 2026. Every row is a line, or a piece of a line, the scheme prints; every
mark is the scheme's cell. This is an older ("era A") scheme: the reprint is bold with the ask's tariff at the right
margin, and each answer line is priced at its end ("…3").

One card per ask the scheme prices with its own tariff: letters that print several asks, each with its own tariff, are
split ('split'); an ask that only points back ("Justify your answer.") stays with the ask it explains. Romans printed
inside one sentence that the census holds whole are a card per roman where each carries its own tariff ('roman');
where one closing prices them ("first correct …5, second correct …1") they are one card on the printed total.
"""

P = 'physics-and-chemistry-'

# ---------------------------------------------------------------- paper crops (each opened and looked at)
_FIG1 = {'page': 2, 'rect': (365, 160, 560, 360),
         'alt': 'Figure 1: a child in the air above a round trampoline, arms raised, with an arrow pointing straight up '
                'beside the child.'}
_FIG2 = {'page': 2, 'rect': (420, 405, 560, 605),
         'alt': 'Figure 2: a straight vertical wire passing through the middle of a flat horizontal card, with an arrow '
                'on the wire pointing up.'}

_FIG3 = {'page': 3, 'rect': (100, 143, 520, 220),
         'alt': 'Figure 3: two trolleys on a track that slopes down from right to left, trolley A higher up the track on '
                'the right and trolley B lower down on the left.'}
_Q2TABLE = {'page': 3, 'rect': (55, 324, 510, 388),
            'alt': 'The paper\'s table. Process 1: mass A 0.200 kg, mass B 0.300 kg, initial velocity of A 0.160 m s⁻¹, '
                   'final velocity of A 0.063 m s⁻¹. Process 2: mass A 0.200 kg, mass B 0.600 kg, initial velocity of A '
                   '0.160 m s⁻¹, final velocity of A 0.041 m s⁻¹.'}

# ---------------------------------------------------------------- lead-ins a card needs, lifted from the paper
_Q2EXP = ('Figure 3 shows an arrangement of two trolleys on a sloped track that you used to investigate the principle of '
          'conservation of momentum. Trolley A was set in motion at constant velocity and collided with trolley B that '
          'was stationary. Both trolleys then moved together at a new constant velocity.')
_Q2DATA = 'The mass of trolley B was increased and the process was repeated. The following data were obtained:'
_Q3TABLE = {'page': 3, 'rect': (82, 612, 500, 658),
            'alt': 'The paper\'s table: i/degrees 10.0, 20.0, 30.0, 40.0, 50.0, 60.0, 70.0; r/degrees 7.0, 13.0, 19.5, '
                   '25.0, 31.0, 35.0, 39.0.'}
_Q3A = 'Refraction occurs when light changes direction as it passes from one medium into another.'
_Q3B = ('To verify Snell’s law, a student measured the angle of incidence i and the corresponding angle of refraction r, '
        'for a ray of light passing through a rectangular block of glass. The procedure was repeated for different '
        'angles of incidence i. The following results were obtained:')
_FIG4 = {'page': 4, 'rect': (350, 170, 572, 332),
         'alt': 'Figure 4: a beaker of water holding a mercury thermometer and a round bulb labelled helium; a narrow tube '
                'runs from the bulb, out of the beaker, to a U-tube of liquid with a fixed mark on its near arm.'}
_Q4BROWN = ['Brownian movement provides evidence to support the kinetic theory of gases.',
            'Describe how to demonstrate Brownian movement.']
_Q4HE = 'A sample of helium gas is stored in a container of fixed volume.'
_Q4B = ('A mercury thermometer and a constant volume gas thermometer containing helium are both immersed in a container '
        'of warm water as shown in Figure 4.')
_Q4WARM = ('The temperature of the warm water was calculated to be 330 K using measurements taken with the constant '
           'volume gas thermometer. The helium gas in the thermometer had a pressure of 130 kPa and a volume of 500 cm3 '
           'at this temperature.')
_FIG5 = {'page': 4, 'rect': (440, 497, 572, 592),
         'alt': 'Figure 5: a pear-shaped conductor lying on its side, its rounded end to the left and its pointed end '
                'to the right, on a thin stand with a round base.'}
_FIG6 = {'page': 4, 'rect': (395, 603, 572, 694),
         'alt': 'Figure 6: a parallel plate capacitor with one plate earthed and the other joined by a wire to the cap of '
                'an electroscope, whose case is earthed and whose two leaves hang apart.'}
_Q5PEAR = ('Make a copy in your answerbook of Figure 5, a pear-shaped conductor on an insulated stand. Show on your '
           'diagram how the charge is distributed over the conductor when it is charged positively.')
_Q5PLATES = ['A charged parallel plate capacitor and an electroscope were arranged as shown in Figure 6.',
             'As the plates were moved farther apart']
_Q5CAP = 'The capacitance of a parallel plate capacitor is 3.6 μF.'
_FIG78 = {'page': 5, 'rect': (368, 340, 585, 575),
          'alt': 'Figure 7: a 12 V battery and a switch joined in one loop with two lamps, each marked 4 Ω, one after the '
                 'other. Figure 8: a 12 V battery and a switch joined to two lamps, each marked 4 Ω, set side by side on '
                 'two branches.'}
_Q6DEQ = {'page': 5, 'rect': (85, 604, 400, 636),
          'alt': 'The paper\'s nuclear equation: uranium, mass number 235 and atomic number X, plus a neutron gives '
                 'rubidium, mass number 93 and atomic number Y, plus caesium, mass number Z and atomic number 55, plus '
                 'three neutrons, plus energy.'}
_Q6B = ('The photoelectric effect provides evidence for the particle behaviour of electromagnetic radiation and for the '
        'existence of photons.')
_Q6BUV = ('Electrons are released by the photoelectric effect when ultraviolet light shines on a freshly cleaned zinc '
          'plate, but electrons are not released when infrared radiation shines on the zinc plate.')
_Q6C = ('Figures 7 and 8 show two circuits, each containing two filament lamps, each of which has a resistance of 4 Ω. '
        'Each circuit is connected to a 12 V battery.')
_Q6D = ('Figure 9 illustrates the nuclear fission of a uranium-235 nucleus when it was struck by a neutron and '
        'disintegrated according to the following nuclear equation:')
_Q7TABLE = {'page': 6, 'rect': (436, 166, 548, 236),
            'alt': 'The paper\'s table, headed CARBON, with two columns. Column A: Diamond, Graphite. Column B: Carbon-12, '
                   'Carbon-13, Carbon-14.'}
_FIG10 = {'page': 6, 'rect': (452, 276, 572, 388),
          'alt': 'Figure 10: a lit Bunsen burner with the end of a thin rod held in its flame.'}
_FIG11 = {'page': 6, 'rect': (462, 478, 575, 608),
          'alt': 'Figure 11: a photograph of a small bottle of liquid correction fluid with its cap, which carries a '
                 'brush, lying beside it.'}
_FIG12 = {'page': 6, 'rect': (120, 636, 400, 728),
          'alt': 'Figure 12: two structures. (i) a hexagon with a circle inside it. (ii) a hexagon with a circle inside '
                 'it and a CH3 group joined to one corner.'}
_Q7LIST = {'page': 6, 'rect': (80, 482, 345, 502), 'alt': 'The paper\'s list of hydrides: H2S, NH3, MgH2, NaH.'}
_Q7D = ('A platinum rod was cleaned in hydrochloric acid, dipped into a salt of a metal and held in the flame of a Bunsen '
        'burner as shown in Figure 10.')
_FIG13 = {'page': 7, 'rect': (350, 158, 572, 362),
          'alt': 'Figure 13: a chart of ionisation energy in kJ mol⁻¹, on a scale from 0 to 1,600, against atomic number '
                 'from 11 to 18. The values rise overall, from about 500 at 11 to about 1,500 at 18, but the value at 12 '
                 'is higher than the value at 13, and the value at 15 is a little higher than the value at 16.'}
_Q8QN = 'The four quantum numbers of an electron in a chlorine atom are 3, 1, 1, ½.'
_Q8C = ('Figure 13 represents the first ionisation energy values of the elements in the third period of the periodic '
        'table.')
_Q9U = {'page': 7, 'rect': (26, 441, 548, 472),
        'alt': 'The paper\'s paragraph for Q9, with the words "primary standard" underlined.'}
_Q9 = ('A student determined the concentration of a hydrochloric acid solution by titration with 25.0 cm3 portions of a '
       'primary standard solution of anhydrous sodium carbonate.')
_Q9E = ('On average 21.2 cm3 of hydrochloric acid was required to neutralise 25.0 cm3 portions of the 0.05 M sodium '
        'carbonate solution.')
_FIG14 = {'page': 8, 'rect': (362, 338, 594, 492),
          'alt': 'Figure 14: an electrolysis cell. Two coiled wires from a dc supply, one marked − and one marked +. The '
                 'anode is a dark block with three legs dipping into the liquid, with bubbles labelled O2 around the '
                 'legs. The cathode is the lining of the container. Inside, a layer labelled molten Al2O3 lies above a '
                 'layer labelled molten Al at the bottom.'}
_Q10BU = {'page': 8, 'rect': (54, 276, 522, 324),
          'alt': 'The paper\'s paragraph for Q10(b), with the word "electrolysis" and the words "inert electrodes" '
                 'underlined.'}
_Q10AL = 'A freshly sanded piece of aluminium is placed in a solution of copper sulfate in a beaker.'
_Q10EQ = 'The following reaction occurs: 2Al + 3CuSO4 → Al2(SO4) 3 + 3Cu'
_Q10B = ['Aluminium oxide Al2O3 is purified in Ireland and exported to Russia for electrolysis to produce pure aluminium '
         'metal and oxygen gas as a co-product.',
         'The electrolysis of the molten aluminium oxide is carried out using inert electrodes in a cell like that '
         'shown in Figure 14.']
_Q11U = {'page': 8, 'rect': (26, 526, 530, 562),
         'alt': 'The paper\'s paragraph for Q11, with the word "hydrocarbons", the words "organic chemicals" and the '
                'words "homologous series" underlined.'}
_Q11E = 'What are the products when one mole of chlorine and one mole of methane react at room temperature?'
_FIG15 = {'page': 9, 'rect': (398, 97, 568, 206),
          'alt': 'Figure 15: a dot at the centre of four circles, one inside the next, labelled E1 (the innermost), E2, E3 '
                 'and E4 (the outermost). Two arrows point inwards and end on the E2 circle: one starts on the E4 '
                 'circle and one on the E3 circle.'}
_Q12CEQ = {'page': 9, 'rect': (100, 440, 400, 525),
           'alt': 'The paper\'s four reactions, one to a line: C2H5OH → CH3CHO + H2; H2 + ½O2 → H2O; CH3CHO + ½O2 → '
                  'CH3COOH; CH3COOH + 2O2 → 2H2O + 2CO2.'}
_Q12DEQ = {'page': 9, 'rect': (80, 648, 535, 774),
           'alt': 'The paper\'s reactions, one to a line. Consider the following reactions: Fe2O3 (s) + 3CO (g) → 2Fe (s) '
                  '+ 3CO2 (g), ΔH = –26.3 kJ mol⁻¹; C (s) + O2 (g) → CO2 (g), ΔH = –393.5 kJ mol⁻¹; CO (g) + ½O2 (g) → '
                  'CO2 (g), ΔH = –283.5 kJ mol⁻¹. Then the reaction whose heat is to be calculated: 2Fe2O3 (s) + 3C (s) '
                  '→ 4Fe (s) + 3CO2 (g).'}
_Q12A = ['Figure 15 shows four of the energy levels of the electron in a hydrogen atom.',
         'E1 is the ground state and E2, E3, E4 are the excited states.']
_Q12D = ('Consider the following reactions: Fe2O3 (s) + 3CO (g) → 2Fe (s) + 3CO2 (g) ΔH = – 26.3 kJ mol–1 C (s) + O2 (g) '
         '→ CO2 (g) ΔH = – 393.5 kJ mol–1 CO (g) + ½O2 (g) → CO2 (g) ΔH = – 283.5 kJ mol–1')
_Q12DUSE = ('Use Hess’s law and the heats of reaction listed above to calculate the heat of reaction for the extraction '
            'of iron metal from one of its ores using coke, according to the following reaction: 2Fe2O3 (s) + 3C (s) → '
            '4Fe (s) + 3CO2 (g)')

LEDGER = {
    # ---------------------------------------------------------------- Q1
    'Q1(a)': {'qfigure': _FIG1, 'picture': False},
    # Two wordings, "/ /" between them, each in two halves "…3": a route each.
    'Q1(c)': {'rows': [('pt', 0, 3, {'piece': 1, 'sep': '/ /', 'route': 'joule'}),
                       ('pt', 1, 3, {'piece': 1, 'sep': '/ /', 'route': 'joule'}),
                       ('pt', 0, 3, {'piece': 2, 'sep': '/ /', 'route': 'volt'}),
                       ('pt', 1, 3, {'piece': 2, 'sep': '/ /', 'route': 'volt', 'note': 0})]},
    # "any one…6": the uses, commas between them.
    'Q1(d)': {'rows': [('any', [[0, 1]], 1, [6], {'sep': ',', 'note': 0})]},
    # "first correct…5 second correct…1": the properties, commas between them; "Allow real." is printed under them.
    'Q1(e)': {'rows': [('any', [0], 2, [5, 1], {'sep': ',', 'note': 'The scheme adds "Allow real."'})]},
    # The working's first line is printed as fractions, its subscripts on a line of their own: shown.
    'Q1(h)': {'rows': [('ask', 3, {'note': 'The scheme\'s formula or substitution, shown below, is priced …3.'}),
                       ('pt', 2, 3)],
              'solution': {'page': 3, 'rect': (50, 647, 545, 725),
                           'alt': 'The marking scheme\'s working: V1 over T1 = V2 over T2 / 330 over 300 = V over 450, '
                                  '…3; 495 (cm³), …3.'}},
    # The scheme reprints "current carrying wire": the paper's words.
    'Q1(i)': {'question': 'Copy the diagram in Figure 2 into your answerbook and draw the magnetic field around the '
                          'current-carrying conductor.', 'qfigure': _FIG2, 'picture': False},
    # In words "2×3" (the first half in two wordings, "//" between them), or "or" as a formula, "E" "…3" and the rate
    # of change of flux "…3", printed as fractions: shown.
    'Q1(k)': {'rows': [('pt', 0, 3), ('pt', 1, 3, {'piece': 1})],
              'note': 'The scheme also accepts the answer written as a formula after "or", shown below, priced …3 and '
                      '…3.',
              'solution': {'page': 4, 'rect': (50, 118, 545, 244),
                           'alt': 'The marking scheme\'s answer: when there is a change in magnetic flux // where '
                                  'magnetic field lines are cut, …3; current induced / emf induced, …3; or E, …3; = –N '
                                  'dφ over dt / = – dφ over dt / = dφ over dt, …3.'}},
    # The paper prints "tranformer": its words as printed.
    'Q1(l)': {'question': 'Give two ways of reducing energy losses in a tranformer.'},
    # ---------------------------------------------------------------- Q2
    # Question 2 prints no letters and no romans of its own but "Define (i) velocity, (ii) momentum.", inside one
    # sentence: (i) "2×3" (two wordings, "//" between them, each in two halves: a route each) and (ii) "3", a card per
    # roman. The scheme reads every later ask of the question under its (ii): each has its own tariff and is carded
    # at Q2.
    'Q2': {'split': [
        {'question': 'Define (i) velocity,', 'roman': 'i',
         'rows': [('pt', 0, 3, {'piece': 1, 'route': 'rate of change'}),
                  ('pt', 1, 3, {'piece': 1, 'route': 'rate of change', 'note': 0}),
                  ('pt', 0, 3, {'piece': 2, 'route': 'speed'}), ('pt', 1, 3, {'piece': 2, 'route': 'speed'})]}],
        'picture': False},
    # The principle "6": in words (lines 2 and 3, "…6") or, after "or", as a formula (line 5, printed with no cell of
    # its own: the ask's "6"). The measurement "6, 2×3 or 6, 6": the timer "…6" and "any two of last three points
    # ...2×3", or "or" the motion sensor "…6" and the computer "…6". The data "5×3": the second process's two lines
    # share one cell, as do the conclusion's two.
    'Q2(ii)': {'split': [
        {'stem': ['Define'], 'question': 'momentum.', 'rows': [('pt', 0, 3, {'note': 0})]},
        {'question': 'What is kinetic energy?', 'at': 'Q2', 'rows': [('pt', 1, 3, {'note': 1})], 'topic': P + '0-9'},
        {'question': 'State the principle of conservation of momentum.', 'at': 'Q2',
         'rows': [('pt', [2, 3], 6, {'route': 'words', 'note': 2}), ('pt', 5, 6, {'route': 'formula', 'note': 3})]},
        {'stem': [_Q2EXP], 'question': 'Explain why the track was sloped.', 'at': 'Q2', 'qfigure': _FIG3,
         'rows': [('pt', [6, 7], 3, {'note': 4})], 'topic': P + '0-3'},
        {'stem': [_Q2EXP], 'question': 'How did you ensure that the two trolleys moved together after collision?',
         'at': 'Q2', 'qfigure': _FIG3, 'rows': [('any', [8], 1, [3], {'sep': ','})]},
        {'stem': [_Q2EXP], 'question': 'Describe how the initial velocity of trolley A was measured.', 'at': 'Q2',
         'qfigure': _FIG3,
         'rows': [('pt', 10, 6, {'route': 'timer'}),
                  ('any', [[11, 12], [13, 14], 15], 2, [3, 3], {'sep': '`', 'route': 'timer'}),
                  ('pt', 18, 6, {'route': 'motion sensor'}), ('pt', 19, 6, {'route': 'motion sensor'})]},
        {'stem': [_Q2EXP], 'at': 'Q2', 'qfigure': _FIG3,
         'question': 'How do you know that trolley A, before the collision, did not accelerate down the track?',
         'rows': [('pt', [20, 21], 3, {'note': 'The scheme adds "[may refer to previous answer, good diagram may be '
                                               'sufficient]" and "[because total momentum was conserved is not '
                                               'acceptable]".'})]},
        {'stem': [_Q2EXP, _Q2DATA], 'at': 'Q2', 'qfigure': _Q2TABLE,
         'question': 'Show that the data in the table are consistent with the principle of conservation of momentum.',
         'rows': [('pt', 22, 3, {'piece': 1, 'sep': ' or any equivalent',
                                 'note': 'The scheme also accepts "any equivalent momentum expression"; its whole '
                                         'working is shown below.'}),
                  ('pt', 23, 3), ('pt', 24, 3), ('pt', [25, 26], 3), ('pt', [27, 28], 3, {'note': 7})],
         'solution': {'page': 6, 'rect': (50, 180, 545, 345),
                      'alt': 'The marking scheme\'s working: m1u1 + m2u2 = (m1 + m2)v or any equivalent momentum '
                             'expression, e.g. ma ua1 + mb ub = ma va + mb vb, …3; (0.200 × 0.160) + (0.300 × 0) = '
                             '(0.500 × 0.063), …3; 0.032 = 0.0315, …3; (0.200 × 0.160) + (0.600 × 0) = (0.800 × 0.041) '
                             'and 0.032 = 0.0328, …3; (results of both tests show total) momentum is (almost) constant '
                             'or constant within experimental error / true / consistent, etc, …3; [In process 1 '
                             'non-zero initial momentum for Trolley B (–3) and non-common or no final velocity for '
                             'Trolleys A and B (–3). Where same errors made in Process 2 no further penalty.]'}},
        {'stem': [_Q2EXP, _Q2DATA], 'at': 'Q2', 'qfigure': _Q2TABLE, 'topic': P + '0-9',
         'question': 'Calculate the kinetic energy lost in the collision between the trolleys during process 1.',
         'rows': [('pt', 29, 3), ('pt', 30, 3),
                  ('pt', 31, 3, {'note': 'The scheme adds "[either 0.00256 J or 0.0009922 J alone …6 maximum]", "[no '
                                         'unit or incorrect unit (–1)]" and "[square shown but not included in '
                                         'calculation is a mathematical error (–1)]".'})]},
        {'stem': ['Calculate the kinetic energy lost in the collision between the trolleys during process 1.'],
         'question': 'What happened to this lost energy?', 'at': 'Q2', 'rows': [('pt', 32, 3)], 'topic': P + '0-9'}],
        'picture': False},

    # ---------------------------------------------------------------- Q3
    # Snell's law "2×3": two wordings, "//" between them, each in two halves (the second wording's first half ends in
    # the fraction sin i over sin r, lines 0 and 2: shown). No change of direction "any one…6", two cases with a
    # comma between them. Total internal reflection "6, 3": "first correct…6 second correc...3", a line each. The
    # prism "2×3", its diagram drawn (line 13 is the next page's heading): shown. A card each.
    'Q3(a)': {'split': [
        {'stem': [_Q3A], 'question': 'State Snell’s law of refraction.',
         'rows': [('pt', 1, 3, {'piece': 1, 'route': 'proportional'}),
                  ('pt', 3, 3, {'piece': 1, 'route': 'proportional', 'note': 0}),
                  ('pt', 1, 3, {'piece': 4, 'sep': '/', 'route': 'ratio',
                                'note': 'The scheme also prints this ratio as a fraction, shown below.'}),
                  ('pt', 3, 3, {'piece': 2, 'route': 'ratio'})],
         'solution': {'page': 7, 'rect': (50, 97, 545, 170),
                      'alt': 'The marking scheme\'s law: sine angle of incidence / sin i // (ratio of) sine angle of '
                             'incidence to sine angle of refraction / sin i over sin r, …3; is proportional to sine '
                             'angle of refraction / ∝ sin r // is constant or equal to refractive index or n or μ, …3; '
                             '[sines omitted (–3), reflection instead of refraction (–3)] [no need to explain i, r '
                             'etc].'}},
        {'stem': [_Q3A],
         'question': 'When does a ray of light not change direction when it passes from one medium into another?',
         'rows': [('any', [[4, 5]], 1, [6], {'sep': ','})]},
        {'question': 'Explain the term total internal reflection.', 'topic': P + '5-3',
         'rows': [('any', [7, 8, 9], 2, [6, 3], {'sep': '`'})]},
        {'question': 'Draw a diagram to show how the direction of a ray of light can be changed by 90º using a 45º '
                     'glass prism.', 'topic': P + '5-3',
         'rows': [('pt', 11, 3),
                  ('pt', 12, 3, {'note': 'The scheme draws the diagram, shown below, and a second arrangement marked '
                                         '"(–1)".'})],
         'solution': {'page': 7, 'rect': (50, 346, 545, 550),
                      'alt': 'The marking scheme\'s two lines, "ray enters short side of prism at right angles …3" and '
                             '"ray leaves short side at right angles …3", and its diagram: a ray enters one short side '
                             'of a right-angled prism at right angles, is reflected at the long side and leaves '
                             'through the other short side at right angles, turned through 90º. Below it, in brackets '
                             'and marked (–1), a second prism: a ray enters through the long side, is reflected at '
                             'both short sides and leaves through the long side, back the way it came.'}}],
        'picture': False},
    'Q3(b)': {'skip': 'not an ask: the paper\'s (b) prints only the set-up and its table of results, the lead-in of '
                      '(c), (d) and (e), and the scheme reprints them with no answer and no mark'},
    # One drawing, "4×3" printed after the letter's last line: four things to show, "…3" each. One card for
    # (i)-(iii) and "Label the refracted ray ...". Line 0 is the scheme's word "showing".
    'Q3(c)(iii)': {'split': [
        {'stem': [_Q3B],
         'question': 'Draw a diagram to show (i) a ray of light striking the side of the glass block at an angle of '
                     'incidence of 30º (ii) the path of the light through the glass (iii) the ray emerging from the '
                     'block. Label the refracted ray and the angle of refraction on your diagram.',
         'rows': [('crit', 1, 3), ('crit', 2, 3), ('crit', 3, 3), ('crit', 4, 3, {'note': 0})],
         'roman': 'i', 'span': 'iii', 'qfigure': _Q3TABLE,
         'solution': {'page': 8, 'rect': (50, 232, 545, 400),
                      'alt': 'The marking scheme\'s lines and diagram. Showing: angle of incidence labelled '
                             'correctly, …3; incident ray refracted towards normal upon entering block, …3; emergent '
                             'ray parallel to incident ray, …3; either angle of refraction labelled correctly, …3; '
                             '[arrows not essential]. The diagram: a ray comes up from the lower left to the bottom '
                             'side of a rectangular block, passes through the block closer to the normal, and leaves '
                             'through the top side parallel to the way it came in. A short normal is drawn at each '
                             'side. The angle of incidence is labelled under the block, and "angle of refraction" '
                             'points to the angle with the normal inside the block at each side.'}}],
        'picture': False},
    # "6×3": five things the graph must show and the explanation, "…3" each. The scheme's table of sines is shown.
    'Q3(d)': {'stem': [_Q3B], 'qfigure': _Q3TABLE, 'picture': False,
              'rows': [('crit', 0, 3), ('crit', 1, 3), ('crit', 2, 3), ('crit', 3, 3), ('crit', 4, 3, {'note': 0}),
                       ('pt', 5, 3, {'note': 1})],
              'solution': {'page': 8, 'rect': (50, 432, 545, 495),
                           'alt': 'The marking scheme\'s table: i/degrees 10.0, 20.0, 30.0, 40.0, 50.0, 60.0, 70.0; sin i '
                                  '0.1736, 0.3420, 0.5000, 0.6428, 0.7660, 0.8660, 0.9397; r/degrees 7.0, 13.0, 19.5, '
                                  '25.0, 31.0, 35.0, 39.0; sin r 0.1219, 0.2250, 0.3338, 0.4226, 0.5150, 0.5736, '
                                  '0.6293.'}},
    'Q3(e)': {'stem': [_Q3B, 'Using the above data, draw a suitable graph and explain how your graph verifies Snell’s '
                             'law.'], 'qfigure': _Q3TABLE, 'picture': False},

    # ---------------------------------------------------------------- Q4
    # The assumptions "6, 3": a list, commas between them, "6 for first, 3 for second". The demonstration "2×3", what
    # is observed "3", the ideal gas "2×3", the pressure "2×3" (two wordings, "//" between them, each in two halves:
    # a route each), the cooling "3" and helium "3": a card each. Line 19 is the next page's heading.
    'Q4(a)': {'split': [
        {'question': 'Give two assumptions of the kinetic theory of gases.',
         'rows': [('any', [[0, 1, 2, 3]], 2, [6, 3], {'sep': ','})]},
        {'stem': [_Q4BROWN[0]], 'question': 'Describe how to demonstrate Brownian movement.',
         'rows': [('pt', 5, 3), ('pt', 6, 3, {'note': 0})]},
        {'stem': _Q4BROWN, 'question': 'What is observed?', 'rows': [('pt', [7, 8, 9], 3)], 'topic': P + '1-3'},
        {'question': 'What is an ideal gas?', 'rows': [('pt', 10, 3), ('pt', 11, 3, {'note': 1})]},
        {'stem': [_Q4HE],
         'question': 'How does the pressure on the walls of the container depend on the motion of the helium atoms '
                     'inside?',
         'rows': [('pt', [12, 13], 3, {'piece': 1, 'route': 'collisions'}),
                  ('pt', 14, 3, {'piece': 1, 'route': 'collisions'}),
                  ('pt', [12, 13], 3, {'piece': 2, 'route': 'speed'}), ('pt', 14, 3, {'piece': 2, 'route': 'speed'})],
         'topic': P + '1-3'},
        {'stem': [_Q4HE], 'question': 'Describe how the motion of the helium atoms changes as the gas is cooled.',
         'rows': [('pt', 15, 3)]},
        {'stem': [_Q4HE],
         'question': 'At very low temperatures, how does helium differ in its behaviour from an ideal gas?',
         'rows': [('pt', [16, 17, 18], 3)]}],
        'picture': False},
    # The scheme reprints "a mercury thermometer": the paper's words.
    'Q4(b)(i)': {'stem': [_Q4B, 'What is the thermometric property of'], 'question': 'the mercury thermometer',
                 'qfigure': _FIG4, 'picture': False, 'topic': P + '1-1'},
    # (ii) "3", then the letter's own asks printed after it: the need "2×3 or 6" (two routes, "or" between them), the
    # choice "3", the disadvantage "any one…3" (a list, commas between them) and the moles "4×3" ("…3", "…6", "…3").
    'Q4(b)(ii)': {'split': [
        {'stem': [_Q4B, 'What is the thermometric property of'], 'question': 'the constant volume gas thermometer?',
         'rows': [('pt', 0, 3)], 'qfigure': _FIG4, 'topic': P + '1-1'},
        {'stem': [], 'question': 'Why is there a need for a standard thermometer?', 'at': 'Q4(b)',
         'rows': [('pt', [1, 2], 3, {'route': 'disagree'}), ('pt', 3, 3, {'route': 'disagree'}),
                  ('pt', 5, 6, {'route': 'calibrate'})]},
        {'stem': [], 'question': 'Why is the constant volume gas thermometer chosen as the standard?', 'at': 'Q4(b)',
         'rows': [('pt', 6, 3, {'note': 0})]},
        {'stem': [], 'question': 'Give one disadvantage of the constant volume gas thermometer.', 'at': 'Q4(b)',
         'rows': [('any', [[7, 8]], 1, [3], {'sep': ','})]},
        {'stem': [_Q4WARM], 'at': 'Q4(b)', 'topic': P + '1-3',
         'question': 'Calculate the number of moles of helium gas in the constant volume gas thermometer.',
         'rows': [('pt', 10, 3), ('pt', 11, 6),
                  ('pt', 12, 3, {'note': 'The scheme adds "[any incorrect multiple of 0.024 (–3)]", "[(n =) 0.024 '
                                         'obtained by cancellation of two errors (–3)]" and "[no substitution for R '
                                         '(–3)]".'})]}],
        'picture': False},

    # ---------------------------------------------------------------- Q5
    # Charging "3"; Coulomb's law "2×3 or 6" (in words, or "or" as a formula "…6", printed as fractions, lines 4 to 6:
    # shown); the force "2×3"; the pear-shaped conductor "2×3" (drawn: shown); the field "2×3"; the demonstration
    # "2×3". A card each. Line 16 is the next page's heading.
    'Q5(a)': {'split': [
        {'question': 'Explain, in terms of electron transfer, what happens when an object becomes positively charged.',
         'rows': [('pt', 0, 3)], 'topic': P + '6-0'},
        {'question': 'State Coulomb’s law of force between two point charges.',
         'rows': [('pt', 1, 3), ('pt', 2, 3, {'note': 0})],
         'note': 'The scheme also accepts the law written as a formula after "or", shown below, priced …6.',
         'solution': {'page': 11, 'rect': (80, 131, 545, 282),
                      'alt': 'The marking scheme\'s law: force (between two point charges) is proportional to the '
                             'product of the (two) charges, …3; (and) inversely proportional to square of the distance '
                             'between them, …3; [square omitted (–3)][product omitted (–1)]; or F ∝ Q1Q2 over d² // F = '
                             'k Q1Q2 over d², …6; [omit to explain F, Q, d // omit to explain F, Q, d, k (–1)]; [square '
                             'omitted (–3)].'}},
        {'question': 'When two point charges are separated by distance of 2 cm, the force between them is 2250 N. '
                     'What is the size of the force between the two charges when the distance between them is changed '
                     'to 4 cm?', 'topic': P + '6-4',
         'rows': [('pt', 7, 3), ('pt', 8, 3, {'note': 3})]},
        {'question': _Q5PEAR, 'qfigure': _FIG5, 'topic': P + '6-2',
         'rows': [('pt', 9, 3),
                  ('pt', 10, 3, {'note': 'The scheme adds "[positive charges but evenly distributed …3]", "[positive '
                                         'charge at one end only …3]" and "[negative charges correctly distributed '
                                         '…3]". Its drawing is shown below.'})],
         'solution': {'page': 11, 'rect': (80, 420, 545, 540),
                      'alt': 'The marking scheme\'s lines and drawing: high density of positive charge at pointed end, '
                             '…3; low density of positive charge at curved end, …3; [positive charges but evenly '
                             'distributed …3]; [positive charge at one end only …3]; [negative charges correctly '
                             'distributed …3]. The drawing: the pear-shaped conductor on its stand, its pointed end to '
                             'the left, with plus signs crowded together around the pointed end and only a few spread '
                             'around the curved end.'}},
        {'question': 'What is an electric field?', 'rows': [('pt', 11, 3), ('pt', 12, 3, {'note': 7})]},
        {'question': 'Describe how to demonstrate the presence of an electric field pattern.',
         'rows': [('pt', [13, 14], 3, {'note': 8}), ('crit', 15, 3)]}],
        'picture': False},
    # Capacitance "2×3 or 6": in words, each half closing on "//", or "or" as a formula "…6", printed as a fraction
    # (lines 3 to 5): shown. The use "any one…6", a list with commas between them. A card each.
    'Q5(b)': {'split': [
        {'question': 'Define capacitance.', 'rows': [('pt', 0, 3, {'piece': 1}), ('pt', 1, 3, {'piece': 1})],
         'note': 'The scheme also accepts the definition written as a formula after "or", shown below, priced …6.',
         'solution': {'page': 12, 'rect': (80, 80, 545, 205),
                      'alt': 'The marking scheme\'s definition: ratio of charge //, …3; to potential //, …3; or C = Q '
                             'over V, …6; [omit to explain Q, V (–1)].'}},
        {'question': 'Give one use for a capacitor.', 'rows': [('any', [[6, 7, 8]], 1, [6], {'sep': ','})]}],
        'picture': False},
    'Q5(b)(i)': {'stem': _Q5PLATES, 'qfigure': _FIG6, 'picture': False},
    'Q5(b)(ii)': {'stem': _Q5PLATES, 'qfigure': _FIG6, 'picture': False},
    # (iii) "3", then the letter's own asks printed after it: the charge "2×3" and the new capacitance "6".
    'Q5(b)(iii)': {'split': [
        {'stem': _Q5PLATES, 'question': 'how did the capacitance of the parallel plate capacitor change?',
         'rows': [('pt', 0, 3, {'note': 0})], 'qfigure': _FIG6},
        {'stem': [_Q5CAP], 'question': 'What charge is stored in this capacitor when it is connected to a 9.0 V battery?',
         'at': 'Q5(b)', 'rows': [('pt', 1, 3), ('pt', 2, 3, {'note': 1})]},
        {'stem': [_Q5CAP], 'at': 'Q5(b)',
         'question': 'What is the capacitance of the capacitor if the common area of the plates is doubled, without '
                     'changing the distance between the plates?', 'rows': [('pt', 3, 6, {'note': 2})]}],
        'picture': False},

    # ---------------------------------------------------------------- Q6
    # "Define (i) acceleration, (ii) force.", printed inside one sentence: (i) "2×3 or 6" (in words, or "or" as a
    # formula "…6", printed as fractions, lines 3 and 4: shown) and (ii) "3", a card per roman. The scheme reads the
    # letter's later asks under (ii): the law "2×3", the apparatus "3×3" and the force "3×3", a card each.
    'Q6(a)(i)': {'split': [
        {'question': 'Define (i) acceleration,', 'rows': [('pt', 0, 3), ('pt', 1, 3, {'note': 0})],
         'note': 'The scheme also accepts the definition written as a formula after "or", shown below, priced …6.',
         'solution': {'page': 13, 'rect': (50, 133, 545, 280),
                      'alt': 'The marking scheme\'s definition: rate of change, …3; of velocity / speed in a given '
                             'direction, …3; [rate of change of speed (–1)]; or v over t / dv over dt / F/m, …6; [omit '
                             'to explain v and t or F and m (–1)].'}}],
        'picture': False, 'topic': P + '0-2'},
    'Q6(a)(ii)': {'split': [
        {'stem': ['Define'], 'question': 'force.',
         'rows': [('pt', [0, 1], 3, {'note': 'The scheme adds "[F = ma, m and a not explained (–1)]" and "[causes '
                                             'change of direction, push, pull, weight, friction, etc. – not '
                                             'sufficient]".'})]},
        {'stem': [], 'question': 'State Newton’s second law of motion.', 'at': 'Q6(a)',
         'rows': [('pt', 2, 3), ('pt', 3, 3)]},
        {'stem': [], 'at': 'Q6(a)',
         'question': 'Draw a labelled diagram of an arrangement of apparatus used to show that the acceleration of a '
                     'moving body is proportional to the applied force.',
         'rows': [('pt', 4, 3), ('pt', 5, 3), ('pt', 6, 3, {'note': 2})]},
        {'stem': [], 'at': 'Q6(a)',
         'question': 'Calculate the force required to accelerate an object of mass 50 kg from rest to a velocity of 20 '
                     'm s–1 in a distance of 80 m across a smooth horizontal surface.',
         'rows': [('pt', 7, 3), ('pt', 8, 3),
                  ('pt', 9, 3, {'note': 'The scheme adds "[no unit or incorrect unit (–1)]" and "[F = ma alone, no '
                                        'marks; 50 × 20 = 1000 N, no marks]".'})]}],
        'picture': False, 'topic': P + '0-2'},
    # The photon "3"; its energy "4×3" (the frequency's working is printed as a fraction, its index on a line of its
    # own: its answer is the row, the working shown); the explanation "6"; the phenomenon "3" and its demonstration
    # "3×3", each line three wordings, "//" between them, one for each phenomenon named. A card each.
    'Q6(b)': {'split': [
        {'stem': [_Q6B], 'question': 'What is a photon?', 'rows': [('pt', 0, 3)]},
        {'stem': [],
         'question': 'Calculate the energy of a photon of infrared radiation that has a wavelength of 1.4 × 10–5 m.',
         'rows': [('pt', 1, 3),
                  ('pt', 3, 3, {'piece': 3, 'sep': ' = ',
                                'note': 'The scheme\'s whole line, with its working, is shown below.'}),
                  ('pt', 4, 3), ('pt', 5, 3, {'note': 0})],
         'solution': {'page': 14, 'rect': (50, 180, 545, 300),
                      'alt': 'The marking scheme\'s working: c = fλ or f = c over λ, …3; f = 3 × 10⁸ over 1.4 × 10⁻⁵ = '
                             '2.14 × 10¹³ (Hz), …3; E = hf, …3; E = 6.6 × 10⁻³⁴ × 2.14 × 10¹³ = 1.41 × 10⁻²⁰ J, …3; [no '
                             'unit or incorrect unit (–1)].'}},
        {'stem': [_Q6BUV], 'topic': P + '7-2',
         'question': 'Explain why electrons are released from zinc by ultraviolet radiation but not by infrared '
                     'radiation.', 'rows': [('pt', [6, 7, 8], 6, {'note': 1})]},
        {'stem': [], 'question': 'Name a phenomenon that provides evidence for the wave nature of light.',
         'rows': [('pt', 9, 3)], 'topic': P + '5-5'},
        {'stem': ['Name a phenomenon that provides evidence for the wave nature of light.'], 'topic': P + '5-5',
         'question': 'Describe how you could demonstrate the phenomenon you have named.',
         'rows': [('pt', [10, 11], 3), ('crit', 12, 3), ('pt', [13, 14], 3, {'note': 2})]}],
        'picture': False},
    # The current "3"; Ohm's law "2×3", three wordings, "//" between them, each in two halves: a route each; the
    # resistances "3×3" (the parallel circuit's line is printed as fractions, lines 4 and 5: shown). A card each.
    'Q6(c)': {'split': [
        {'question': 'What is an electric current?', 'rows': [('pt', 0, 3)], 'topic': P + '6-8'},
        {'question': 'State Ohm’s law.',
         'rows': [('pt', 1, 3, {'piece': 1, 'route': 'I'}), ('pt', 2, 3, {'piece': 1, 'route': 'I', 'note': 0}),
                  ('pt', 1, 3, {'piece': 2, 'route': 'V'}), ('pt', 2, 3, {'piece': 2, 'route': 'V'}),
                  ('pt', 1, 3, {'piece': 3, 'route': 'IR'}), ('pt', 2, 3, {'piece': 3, 'route': 'IR'})]},
        {'stem': [_Q6C], 'question': 'Calculate the effective resistance of each circuit.', 'qfigure': _FIG78,
         'rows': [('pt', 3, 3),
                  ('ask', 3, {'note': 'The scheme\'s line for the lamps in parallel, shown below, is priced …3.'}),
                  ('pt', 6, 3, {'note': 'The scheme adds "[correct unit must appear here in at least one of these '
                                        'answers; no unit or incorrect unit in (–1)]" and "[answers reversed (–1)] '
                                        '[error in fractions (–1)]".'})],
         'solution': {'page': 15, 'rect': (50, 269, 545, 388),
                      'alt': 'The marking scheme\'s working: R = R1 + R2 = 4 + 4 = 8 Ω, …3; 1 over R = 1 over R1 + 1 '
                             'over R2 = 1 over 4 + 1 over 4 = 1 over 2, …3; R = 2 Ω, …3; [correct unit must appear here '
                             'in at least one of these answers; no unit or incorrect unit in (–1)]; [answers reversed '
                             '(–1)] [error in fractions (–1)].'}}],
        'picture': False},
    'Q6(c)(i)': {'stem': [_Q6C, 'Calculate the current flowing through each lamp'], 'qfigure': _FIG78,
                 'picture': False},
    # (ii) "2×3" (its second line is printed as a fraction: its answer is the row, the working shown), then the
    # letter's own ask printed after the paper's (12): the brightest "3".
    'Q6(c)(ii)': {'split': [
        {'stem': [_Q6C, 'Calculate the current flowing through each lamp'], 'question': 'in the parallel circuit.',
         'qfigure': _FIG78,
         'rows': [('pt', 0, 3),
                  ('pt', 2, 3, {'piece': 3, 'sep': ' ',
                                'note': 'The scheme\'s whole line, with its working, is shown below. It adds "[correct '
                                        'unit must appear here in at least one of these current answers; no unit or '
                                        'incorrect unit in (–1)]".'})],
         'solution': {'page': 15, 'rect': (50, 551, 545, 652),
                      'alt': 'The marking scheme\'s working: I = V over R, …3; = 12 over 2 = 6A, …3; [correct unit must '
                             'appear here in at least one of these current answers; no unit or incorrect unit in '
                             '(–1)].'}},
        {'stem': [_Q6C], 'question': 'In which circuit do the lamps light brightest?', 'at': 'Q6(c)',
         'rows': [('pt', 3, 3)], 'qfigure': _FIG78}],
        'picture': False},
    # X, Y and Z "3×3"; the chain reaction "2×3"; mass-energy "2×3" (two wordings, "//" between them, each in two
    # halves: a route each); the mass lost "2×3" (the rearranged formula and the substitution are pictures in the
    # scheme: shown); the application "6". A card each.
    'Q6(d)': {'split': [
        {'stem': [_Q6D], 'question': 'What are the values of X, Y and Z?', 'qfigure': _Q6DEQ,
         'rows': [('pt', 0, 3), ('pt', 1, 3), ('pt', 2, 3)], 'topic': P + '7-5'},
        {'stem': [],
         'question': 'Explain how the fission of a uranium-235 nucleus could lead to a chain reaction in a uranium '
                     'sample.', 'rows': [('pt', 3, 3), ('pt', 4, 3, {'note': 0})]},
        {'stem': [], 'question': 'What is meant by mass-energy conservation in a nuclear reaction?',
         'rows': [('pt', 5, 3, {'piece': 1, 'route': 'mass destroyed'}),
                  ('pt', 6, 3, {'piece': 1, 'route': 'mass destroyed', 'note': 1}),
                  ('pt', 5, 3, {'piece': 2, 'route': 'mass-energy'}),
                  ('pt', 6, 3, {'piece': 2, 'route': 'mass-energy'})]},
        {'stem': [],
         'question': 'Calculate the mass lost when a uranium-235 nucleus undergoes fission to release 1.08 × 10–12 J '
                     'of energy.',
         'rows': [('pt', 7, 3),
                  ('pt', 8, 3, {'piece': 2, 'sep': '=',
                                'note': 'The scheme\'s working, shown below, also prints the formula rearranged and '
                                        'the substitution. It adds "[no unit or incorrect unit (–1)]".'})],
         'solution': {'page': 16, 'rect': (50, 427, 545, 526),
                      'alt': 'The marking scheme\'s working: E = mc² / m = E over c², …3; m = 1.08 × 10⁻¹² over (3.0 × '
                             '10⁸)² = 1.2 × 10⁻²⁹ kg, …3; [no unit or incorrect unit (–1)].'}},
        {'stem': [], 'question': 'Give an application of nuclear fission.', 'rows': [('pt', [9, 10], 6, {'note': 3})]}],
        'picture': False},

    # ---------------------------------------------------------------- Q7
    # (i) and (ii), printed inside one sentence, "2×3", an answer "…3" each: a card per roman.
    'Q7(a)': {'split': [
        {'question': 'What is (i) the atomic number,', 'rows': [('pt', 0, 3)], 'roman': 'i', 'topic': P + '8-0'},
        {'stem': ['What is'], 'question': 'the mass number, of an atom of Fe?', 'roman': 'ii', 'topic': P + '8-0',
         'rows': [('pt', 1, 3, {'note': 'The scheme adds "[atomic number is the number of protons and mass number is '
                                        'the number of protons and neutrons …3]" and "[reversed …3]".'})]}]},
    'Q7(b)': {'qfigure': _Q7TABLE, 'picture': False},
    # Two definitions, "//" between them, each in two halves: a route each.
    'Q7(c)': {'rows': [('pt', 0, 3, {'piece': 1, 'route': 'isotopes'}), ('pt', 1, 3, {'piece': 1, 'route': 'isotopes'}),
                       ('pt', 0, 3, {'piece': 2, 'route': 'carbon-12'}),
                       ('pt', 1, 3, {'piece': 2, 'route': 'carbon-12'})]},
    # (i) and (ii), printed inside one sentence, "2×3", an answer "…3" each: a card per roman.
    'Q7(d)': {'split': [
        {'stem': [_Q7D], 'question': 'What colour flame was observed when the salt used was (i) potassium chloride,',
         'rows': [('pt', 0, 3, {'unit': 'Q7(d)(i)'})], 'roman': 'i', 'qfigure': _FIG10, 'topic': P + '8-0'},
        {'stem': [_Q7D, 'What colour flame was observed when the salt used was'], 'question': 'sodium chloride?',
         'rows': [('pt', 0, 3, {'unit': 'Q7(d)(ii)', 'note': 0})], 'roman': 'ii', 'qfigure': _FIG10,
         'topic': P + '8-0'}],
        'picture': False},
    # Two meanings, "//" between them, each in two halves: a route each. Both notes are the first meaning's.
    'Q7(f)': {'rows': [('pt', 0, 3, {'piece': 1, 'route': 'electrons'}),
                       ('pt', 1, 3, {'piece': 1, 'route': 'electrons',
                                     'note': 'The scheme adds "[gives, takes or shares omitted (–1)]" and "[to achieve '
                                             'noble gas configuration or full outer shell instead of when bonding '
                                             '(–1)]".'}),
                       ('pt', 0, 3, {'piece': 2, 'route': 'hydrogen'}),
                       ('pt', 1, 3, {'piece': 2, 'route': 'hydrogen'})]},
    # (i) and (ii), printed inside one sentence, "2×3", an answer "…3" each: a card per roman.
    'Q7(g)': {'split': [
        {'question': 'What is (i) the conjugate acid of H2O,', 'rows': [('pt', 0, 3, {'unit': 'Q7(g)(i)'})],
         'roman': 'i'},
        {'stem': ['What is'], 'question': 'the conjugate base of NH 4 ?', 'roman': 'ii',
         'rows': [('pt', 0, 3, {'unit': 'Q7(g)(ii)',
                                'note': 'The scheme adds "[OH⁻ and NH₅²⁺ …3]" and "[any incorrect charge (–1)]".'})]}]},
    # The scheme's reprint differs from the paper by two words: the paper's are used.
    'Q7(h)': {'question': 'What two types of acid-base titrations use phenolphthalein as a suitable indicator?',
              'rows': [('pt', 0, 3), ('pt', 1, 3)]},
    'Q7(j)': {'question': 'Calculate the percentage of oxygen in silicon dioxide (SiO2). [Si = 28; O = 16]'},
    # (i) and (ii), printed inside one sentence, priced by one closing "first correct…5 second correct…1": one card.
    'Q7(k)': {'split': [
        {'question': 'From the following list of hydrides, select (i) an acidic substance, (ii) a substance that is '
                     'gaseous at room temperature.', 'qfigure': _Q7LIST,
         'rows': [('any', [{'unit': 'Q7(k)(i)', 'line': 0}, {'unit': 'Q7(k)(ii)', 'line': 0}], 2, [5, 1])]}],
        'picture': False},
    'Q7(k)(i)': {'skip': 'an option of Q7(k)\'s card: one closing prices (i) and (ii)'},
    'Q7(k)(ii)': {'skip': 'an option of Q7(k)\'s card: one closing prices (i) and (ii)'},
    # The structure "6": the condensed formula (line 0) is priced, and it is drawn two ways (lines 1 to 11 are the
    # drawings' atoms): shown.
    'Q7(n)': {'rows': [('pt', 0, 6, {'note': 'The scheme also draws the structure in two ways, shown below. It adds '
                                             '"[hydrogen atoms need not be explicitly shown but carbon atoms must]".'})],
              'qfigure': _FIG11, 'picture': False,
              'solution': {'page': 18, 'rect': (50, 504, 545, 636),
                           'alt': 'The marking scheme\'s answer: BrCH2CH2CH3, …6, then the structure drawn two ways: a '
                                  'chain of three carbon atoms with a bromine atom on the first carbon and hydrogen '
                                  'atoms filling every other bond, once with the bonds at angles and once in a straight '
                                  'line; [hydrogen atoms need not be explicitly shown but carbon atoms must].'}},
    # (i) and (ii), the figure's two labels, priced by one closing "first correct…5 second correct…1": one card.
    # (READER: the paper's line is set in chunks, "Figure 1" + "2,", a digit against a digit, which
    # pc_scheme._join_chunks leaves apart, so the paper reads "Figure 1 2," and these words do not lift. The words here
    # are the paper's as printed; the card is made once the joiner takes a digit set against a digit.)
    'Q7(o)': {'split': [
        {'question': 'Name the two aromatic compounds (i) and (ii), shown in Figure 12, that occur in small amounts in '
                     'petrol.', 'qfigure': _FIG12,
         'rows': [('any', [{'unit': 'Q7(o)(i)', 'line': 0}, {'unit': 'Q7(o)(ii)', 'line': 0}], 2, [5, 1],
                   {'note': 'The scheme adds "[reversed …3]".'})]}],
        'picture': False},
    'Q7(o)(i)': {'skip': 'an option of Q7(o)\'s card: one closing prices (i) and (ii)'},
    'Q7(o)(ii)': {'skip': 'an option of Q7(o)\'s card: one closing prices (i) and (ii)'},

    # ---------------------------------------------------------------- Q8
    # The orbital "2×3"; the p-orbital "3", drawn (the scheme prints no words for it): shown; the configuration "6",
    # two lines "…3" each; then (i) "3" and (ii) "3", printed inside one sentence: a card each.
    # (READER: the paper sets "... in a chlor" + "ine atom are ..." in two chunks that overlap by 0.13 pt, which
    # pc_scheme._join_chunks leaves apart, so the paper reads "chlor ine" and the stem _Q8QN, the paper's words as
    # printed, does not lift: (i) and (ii) are made without their stem until the joiner takes that overlap.)
    'Q8(a)': {'split': [
        {'question': 'What is an atomic orbital?', 'rows': [('pt', 0, 3), ('pt', 1, 3, {'note': 0})]},
        {'question': 'Draw the structure of a p-orbital.',
         'rows': [('ask', 3, {'note': 'The scheme draws the p-orbital, shown below, and prices it …3. It adds "[accept '
                                      'a set of three p-orbitals]".'})],
         'solution': {'page': 19, 'rect': (50, 131, 545, 205),
                      'alt': 'The marking scheme\'s drawing: a figure of eight lying on its side, two equal lobes '
                             'meeting at a point; priced …3; [accept a set of three p-orbitals].'}},
        {'question': 'Write the electron configuration (s, p) of a chlorine atom in its ground state.',
         'rows': [('pt', 2, 3), ('pt', 3, 3, {'note': 'The scheme\'s two lines are shown below as it prints them.'})],
         'solution': {'page': 19, 'rect': (50, 207, 545, 252),
                      'alt': 'The marking scheme\'s configuration: 1s² 2s² 2p⁶, …3; 3s² 3px² 3py² 3pz¹ / 3s² 3p⁵, …3.'}},
        {'stem': [_Q8QN], 'question': 'What information about the electron is given by (i) the first quantum number,',
         'rows': [('pt', 4, 3)], 'roman': 'i'},
        {'stem': [_Q8QN, 'What information about the electron is given by'], 'question': 'the fourth quantum number?',
         'rows': [('pt', 0, 3, {'unit': 'Q8(a)(ii)'})], 'roman': 'ii'}],
        'picture': False, 'topic': P + '8-0'},
    # Electronegativity "2×3"; the compound "3"; the bonding in BeH₂ "3"; its shape "3"; the bond "3"; the diagrams
    # "3×3" (drawn: shown). A card each.
    'Q8(b)': {'split': [
        {'question': 'Define electronegativity.', 'rows': [('pt', 0, 3), ('pt', 1, 3, {'note': 0})],
         'topic': P + '8-0'},
        {'question': 'Give the name or formula of a compound made from two different elements of the first eighteen '
                     'elements that has pure covalent bonding.', 'rows': [('pt', [2, 3], 3, {'note': 1})]},
        {'question': 'What type of bonding occurs in the compound BeH2?', 'rows': [('pt', 4, 3, {'note': 2})]},
        {'question': 'What is the shape of a BeH2 molecule?', 'rows': [('pt', 5, 3, {'note': 3})]},
        {'question': 'What type of bond is formed when magnesium and oxygen combine?', 'rows': [('pt', 6, 3)]},
        {'question': 'Use diagrams to show the formation of the bond in magnesium oxide.',
         'rows': [('crit', 7, 3), ('crit', 8, 3),
                  ('crit', 9, 3, {'note': 'The scheme adds "[diagram showing two electrons transferring from magnesium '
                                          'atom to oxygen atom but no ions …9]" and "[diagram of Mg²⁺O²⁻ in a crystal '
                                          'lattice …6 maximum]". Its diagrams are shown below.'})],
         'solution': {'page': 19, 'rect': (50, 639, 545, 788),
                      'alt': 'The marking scheme\'s diagrams: an oxygen atom with six dots around it, plus a magnesium '
                             'atom with two crosses, an arrow, then an oxygen ion in square brackets with six dots and '
                             'two crosses around it and the charge 2−, beside a magnesium ion in square brackets with '
                             'the charge 2+. Atoms correct, …3; oxygen ion product with dinegative charge, …3; '
                             'magnesium ion product with dipositive charge, …3; [diagram showing two electrons '
                             'transferring from magnesium atom to oxygen atom but no ions …9]; [diagram of Mg²⁺O²⁻ in a '
                             'crystal lattice …6 maximum].'}}],
        'picture': False, 'topic': P + '8-1'},
    # The definition "1, 3, 2"; the increase "2×3" (the scheme opens its two answers with words in brackets, carried
    # as a note); magnesium and phosphorus "6". A card each.
    'Q8(c)': {'split': [
        {'question': 'Define the first ionisation energy of an element.',
         'rows': [('pt', 0, 1), ('pt', 1, 3), ('pt', 2, 2, {'note': 0})]},
        {'stem': [_Q8C], 'question': 'Explain the general increase across the period.', 'qfigure': _FIG13,
         'rows': [('pt', 3, 3, {'note': 1}), ('pt', 4, 3)]},
        {'stem': [_Q8C], 'question': 'Why are the values for magnesium and for phosphorus higher than expected?',
         'qfigure': _FIG13, 'rows': [('pt', [5, 6, 7], 6, {'note': 2})]}],
        'picture': False, 'topic': P + '8-0'},

    # ---------------------------------------------------------------- Q9
    # The term "any two…2×3", a list with "/" between them (lines 0 and 1); the preparation "any five…5×3", eleven
    # lines "…3" each (lines 6 and 7 are one). A card each. The underline is lost in the text: the paragraph is shown.
    'Q9(a)': {'split': [
        {'question': 'Explain the underlined term.', 'qfigure': _Q9U,
         'rows': [('any', [[0, 1]], 2, [3, 3], {'sep': '/'})]},
        {'question': 'Describe how the student prepared 500 cm3 of a 0.05 M primary standard solution from 2.65 g of '
                     'pure anhydrous powdered sodium carbonate, supplied on a clockglass.',
         'rows': [('any', [3, 4, 5, [6, 7], 8, 9, 10, 11, 12, 13, 14], 5, [3, 3, 3, 3, 3], {'sep': '`'})]}],
        'picture': False},
    # Line 1 is the next page's heading. (READER: the paper's chunk " the pipette w" opens on a space glyph set
    # where "fill" ends, and pc_scheme._join_chunks glues them: this card reads "fillthe" until the joiner is mended.)
    'Q9(b)(v)': {'rows': [('pt', 0, 3)]},
    # The indicator "3" and its colour change "2×3": a card each.
    'Q9(c)': {'split': [
        {'question': 'Name a suitable indicator for this titration.', 'rows': [('pt', 0, 3)]},
        {'stem': [_Q9, 'Name a suitable indicator for this titration.'],
         'question': 'State the colour change observed in the conical flask at the end-point of this titration.',
         'rows': [('pt', 1, 3),
                  ('pt', 2, 3, {'note': 'The scheme adds "[colours reversed …3]", "[orange to orange not acceptable]", '
                                        '"[if phenolphthalein is given as indicator accept pink to colourless for …6 '
                                        'and colours reversed …3]" and "[if litmus is given as indicator accept blue '
                                        'to red for …6 and colours reversed …3]".'})]}]},
    # (i) "2×3": the formula is printed as a fraction and again in words after "/" (the words are the row; the
    # fraction's lowered numbers are line 1); the working is line 2. Both shown.
    'Q9(e)(i)': {'rows': [('pt', 0, 3, {'piece': 2, 'sep': ' / ',
                                        'note': 'The scheme also prints this as a formula in symbols, shown below.'}),
                          ('pt', 2, 3, {'note': 'The scheme adds "[apply no penalty if n₁: n₂ ratio in (e) is '
                                                'consistent with an incorrect balanced equation given in (d); M₁ = '
                                                '0.0589(M) = [0.0589 - 0.06 (M)] is consistent with n₁: n₂ ratio 1:1]" '
                                                'and "[if (d) not attempted and incorrect ratio used in (e) (–1)]".'})],
                 'solution': {'page': 22, 'rect': (50, 475, 545, 602),
                              'alt': 'The marking scheme\'s working: V1M1 over n1 = V2M2 over n2 / (volume × molarity × '
                                     'proticity)1 = (volume × molarity × proticity)2, …3; 21.2 × M1 over 2 = 25.0 × 0.05 '
                                     'over 1 ⇒ M1 = 0.1179 (M) = [0.1179 - 0.12 (M)], …3; [apply no penalty if n1: n2 '
                                     'ratio in (e) is consistent with an incorrect balanced equation given in (d); M1 = '
                                     '0.0589(M) = [0.0589 - 0.06 (M)] is consistent with n1: n2 ratio 1:1]; [if (d) not '
                                     'attempted and incorrect ratio used in (e) (–1)].'}},
    # (ii) "2×3": line 2 is the scheme's bracketed note, read as an answer line. The paper prints the atomic masses
    # after (ii) and its "(12)": lifted from the mark, which is dropped, the data keeps its opening bracket (the
    # paper sets it in two chunks, "[H = 1; Cl" and "= 35.5]").
    'Q9(e)(ii)': {'stem': [_Q9, _Q9E, '(12) [H = 1; Cl = 35.5]',
                           'Calculate the concentration of the hydrochloric acid solution in'],
                  'question': 'grams per litre.',
                  'rows': [('pt', 0, 3),
                           ('pt', 1, 3, {'note': 'The scheme adds "[2.15 (g l⁻¹) = [2.15 – 2.19 (g l⁻¹)] is consistent '
                                                 'with n₁: n₂ ratio 1:1]".'})]},

    # ---------------------------------------------------------------- Q10
    # Oxidation "3"; the series "2×3"; the order "3"; the changes "any two…2×3", a list with "/" between them; then
    # "Identify (i) ..., (ii) ...", printed inside one sentence, "3" each: a card each ((ii) and the asks after it are
    # read under (ii), below).
    'Q10(a)': {'split': [
        {'question': 'Define oxidation.', 'rows': [('pt', 0, 3)]},
        {'question': 'What is the electrochemical series?', 'rows': [('pt', 1, 3), ('pt', [2, 3], 3, {'note': 0})]},
        {'question': 'In what order do the common metals copper, aluminium and iron occur in the electrochemical '
                     'series?', 'rows': [('pt', 4, 3, {'note': 1})]},
        {'stem': [_Q10AL, _Q10EQ], 'question': 'What changes are observed as the reaction proceeds?',
         'rows': [('any', [[5, 6]], 2, [3, 3], {'sep': '/'})]},
        {'stem': [_Q10AL, _Q10EQ], 'question': 'Identify (i) the substance oxidised,',
         'rows': [('pt', 0, 3, {'unit': 'Q10(a)(i)'})], 'roman': 'i'}],
        'picture': False, 'topic': P + '8-3'},
    # (ii) "3"; then the letter's own asks: the sandpaper "3", and the iron with its "Justify your answer." "3" and
    # "3", which only points back and stays with the ask it explains.
    'Q10(a)(ii)': {'split': [
        {'stem': [_Q10AL, _Q10EQ, 'Identify'], 'question': 'the oxidising reagent.', 'rows': [('pt', 0, 3)]},
        {'stem': [_Q10AL], 'question': 'Why must the aluminium be first cleaned with sandpaper?', 'at': 'Q10(a)',
         'rows': [('pt', 1, 3)]},
        {'stem': [], 'at': 'Q10(a)',
         'question': 'Would a chemical reaction occur if a piece of freshly sanded iron were placed in a solution of '
                     'aluminium sulfate? Justify your answer.',
         'rows': [('pt', 2, 3), ('pt', [3, 4], 3, {'note': 0})]}],
        'picture': False, 'topic': P + '8-3'},
    # The underlined terms "2×3, 6" (the underline is lost in the text: the paragraph is shown); the conduction "3";
    # the anode reaction "2×3" (the equation, line 4, is priced "reactants and products correct …3", "balanced
    # …3"). A card each.
    'Q10(b)': {'split': [
        {'stem': _Q10B, 'question': 'Explain the underlined terms.', 'qfigure': _Q10BU,
         'rows': [('pt', 0, 3), ('pt', 1, 3), ('pt', 2, 6, {'note': 0})]},
        {'stem': _Q10B, 'question': 'How does molten aluminium oxide conduct electricity?', 'qfigure': _FIG14,
         'rows': [('pt', 3, 3)]},
        {'stem': _Q10B + ['The cathode reaction is Al3+ + 3e– → Al.'], 'qfigure': _FIG14,
         'question': 'Write the corresponding anode reaction where oxygen is produced.',
         'rows': [('pt', 4, 3, {'note': 'The scheme gives these marks for "reactants and products correct". It adds '
                                        '"[omit → O₂ (–1)]".'}),
                  ('crit', 6, 3)]}],
        'picture': False, 'topic': P + '8-3'},
    'Q10(b)(i)': {'qfigure': _FIG14, 'picture': False, 'topic': P + '8-3'},
    'Q10(b)(ii)': {'qfigure': _FIG14, 'picture': False, 'topic': P + '8-3'},

    # ---------------------------------------------------------------- Q11
    # The underlined terms "4×3": the first two "…3" each, the third "any two …2×3", a list with "/" between them
    # that the scheme opens with words of its own (line 2, carried as a note). The underline is lost in the text: the
    # paragraph is shown.
    'Q11(a)': {'rows': [('pt', 0, 3, {'note': 0}), ('pt', 1, 3),
                        ('any', [[3, 4]], 2, [3, 3],
                         {'sep': '/', 'note': 'The scheme opens this list with "(homologous series) is a group of '
                                              'organic compounds with".'})],
               'qfigure': _Q11U, 'picture': False},
    # (i) and (ii), printed inside one sentence, priced by one closing "first correct…6 second correct…3": one card.
    # Both structures are drawn (the units' lines are the drawings' atoms): shown.
    'Q11(c)': {'split': [
        {'question': 'Draw the molecular structure of (i) methane, (ii) ethene.',
         'rows': [('ask', 6, {'note': 'The scheme draws both structures, shown below, and gives "first correct…6".'}),
                  ('ask', 3, {'note': 'The scheme gives "second correct…3". It adds "[hydrogen atoms need not be '
                                      'explicitly shown but carbon atoms must]".'})],
         'solution': {'page': 25, 'rect': (50, 376, 545, 578),
                      'alt': 'The marking scheme\'s drawings. (i) methane: a carbon atom with four hydrogen atoms '
                             'bonded to it, drawn flat as a cross, or drawn with one bond up and three spread out '
                             'below. (ii) ethene: two carbon atoms joined by a double bond, each with two hydrogen '
                             'atoms. First correct…6; second correct…3; [hydrogen atoms need not be explicitly shown '
                             'but carbon atoms must].'}}],
        'picture': False},
    'Q11(c)(i)': {'skip': 'drawn: shown on Q11(c)\'s card, one closing prices (i) and (ii)'},
    'Q11(c)(ii)': {'skip': 'drawn: shown on Q11(c)\'s card, one closing prices (i) and (ii)'},
    # The difference "6"; the reagent "3"; the colour change "2×3". A card each. The scheme's reprints of the second
    # and third differ from the paper by a few words: the paper's are used.
    'Q11(d)': {'split': [
        {'question': 'What is the difference between a saturated and an unsaturated organic compound?',
         'rows': [('pt', 0, 6, {'note': 0})]},
        {'question': 'Name a reagent used in a test to show that ethene is unsaturated.',
         'rows': [('pt', 1, 3, {'note': 1})]},
        {'stem': ['Name a reagent used in a test to show that ethene is unsaturated.'],
         'question': 'What colour change confirms that ethene is unsaturated?',
         'rows': [('pt', 2, 3), ('pt', 3, 3, {'note': 2})]}],
        'picture': False},
    # The products "2×3"; the condition "3"; the kind of reaction with its "Justify your answer." "3" and "3", which
    # only points back and stays with the ask it explains. A card each.
    'Q11(e)': {'split': [
        {'question': _Q11E, 'rows': [('pt', 0, 3, {'note': 0}), ('pt', 1, 3, {'note': 1})]},
        {'stem': [_Q11E], 'question': 'What is the essential condition for this reaction to occur?',
         'rows': [('pt', 2, 3)]},
        {'stem': [_Q11E], 'question': 'Is this a substitution reaction or an addition reaction? Justify your answer.',
         'rows': [('pt', 3, 3), ('pt', [4, 5], 3)]}],
        'picture': False},
    'Q11(f)': {'picture': False},

    # ---------------------------------------------------------------- Q12
    # The letter's own ask, "Define energy level." "2×2", before its romans; Figure 15 goes with every card of (a).
    'Q12(a)': {'stem': _Q12A, 'question': 'Define energy level.', 'qfigure': _FIG15, 'picture': False},
    'Q12(a)(i)': {'qfigure': _FIG15, 'picture': False},
    'Q12(a)(ii)': {'qfigure': _FIG15, 'picture': False},
    'Q12(a)(iii)': {'qfigure': _FIG15, 'picture': False},
    'Q12(a)(iv)': {'qfigure': _FIG15, 'picture': False},
    'Q12(a)(v)': {'qfigure': _FIG15, 'picture': False},
    # The letter's own asks, before its romans: the acids "2×3", the expression "3", the relationship "3". A card
    # each.
    'Q12(b)': {'split': [
        {'question': 'Distinguish between a strong acid and a weak acid according to the Brønsted-Lowry theory.',
         'rows': [('pt', 0, 3),
                  ('pt', 1, 3, {'note': 'The scheme adds "[fully dissociated, slightly or weakly dissociated (–1) '
                                        'once]" and "[accept partially dissociated]".'})]},
        {'question': 'Write an expression to define pH.', 'rows': [('pt', 2, 3)]},
        {'question': 'What is the relationship between pH and pOH?', 'rows': [('pt', 3, 3)]}]},
    # The paper's four reactions run together in the text: shown, one to a line, on every card of (c).
    # (i) "2×3": the second line is printed as a fraction (its answer is the row, the working shown).
    'Q12(c)(i)': {'rows': [('pt', 0, 3),
                           ('pt', 2, 3, {'piece': 2, 'sep': '92/46',
                                         'note': 'The scheme\'s whole line, with its working, is shown below.'})],
                  'qfigure': _Q12CEQ, 'picture': False, 'topic': P + '8-5',
                  'solution': {'page': 28, 'rect': (50, 260, 545, 345),
                               'alt': 'The marking scheme\'s working: (Mr) = 46, …3; 92 over 46 = 2 (moles), …3.'}},
    # (ii) "3": the "…3" is printed beside the note under the answer.
    'Q12(c)(ii)': {'rows': [('pt', 0, 3, {'note': 0})], 'qfigure': _Q12CEQ, 'picture': False, 'topic': P + '8-5'},
    'Q12(c)(iii)': {'qfigure': _Q12CEQ, 'picture': False, 'topic': P + '8-5'},
    'Q12(c)(iv)': {'qfigure': _Q12CEQ, 'picture': False, 'topic': P + '8-5'},
    'Q12(c)(v)': {'qfigure': _Q12CEQ, 'picture': False, 'topic': P + '8-5'},
    # Hess's law "2×3"; the calculation "4×3" (its four lines, with the states the scheme prints: shown); and the
    # energy with its "Justify your answer." "2" and "2", which only points back and stays with the ask it explains.
    'Q12(d)': {'split': [
        {'question': 'State Hess’s law.', 'rows': [('pt', 0, 3), ('pt', 1, 3, {'note': 0})]},
        {'stem': [_Q12D], 'question': _Q12DUSE, 'qfigure': _Q12DEQ,
         'rows': [('pt', 2, 3), ('pt', 3, 3), ('pt', 4, 3),
                  ('pt', 5, 3, {'note': 'The scheme\'s four lines are shown below as it prints them.'})],
         'solution': {'page': 29, 'rect': (50, 288, 545, 368),
                      'alt': 'The marking scheme\'s working: 2Fe2O3 (g) + 6CO (g) → 4Fe + 6CO2 (g), ΔH = –52.6 kJ '
                             'mol⁻¹, …3; 3C (s) + 3O2 (g) → 3CO2 (g), ΔH = –1180.5 kJ mol⁻¹, …3; 6CO2 (s) → 6CO (g) + '
                             '3O2 (g), ΔH = 1701.0 kJ mol⁻¹, …3; a line drawn under them, then 2Fe2O3 (g) + 3C (s) → '
                             '4Fe + 3CO2 (g), ΔH = +467.9 kJ mol⁻¹, …3.'}},
        {'stem': [_Q12D, _Q12DUSE], 'qfigure': _Q12DEQ,
         'question': 'Is energy absorbed or released as this reaction proceeds? Justify your answer.',
         'rows': [('pt', 6, 2), ('pt', 7, 2, {'note': 1})]}],
        'picture': False, 'topic': P + '8-5'},
}

# Topics the automatic filing gets plainly wrong (by the ask's own words).
_TOPICS = {
    'Q1(c)': '0-10',                                    # the watt, the unit of power
    'Q1(h)': '1-3',                                     # a gas at constant pressure (Charles's law)
    'Q1(i)': '6-14',                                    # the magnetic field around a current
    'Q1(j)': '6-18',                                    # high voltage transmission
    'Q1(k)': '6-16',                                    # electromagnetic induction
    'Q1(l)': '6-18',                                    # the transformer
    'Q1(o)': '7-7',                                     # nuclear fusion
    'Q7(e)': '8-1',                                     # metallic bonding: electrons free to move
    'Q7(h)': '8-2',                                     # titration and its indicator
    'Q7(m)': '8-4',                                     # burning an organic compound
    'Q7(n)': '8-4',                                     # the structure of 1-bromopropane
}
for _k, _v in _TOPICS.items():
    LEDGER.setdefault(_k, {})['topic'] = P + _v

# Codex final source-formula review — 14 December 2026.
# Coordinates select the scheme's own type; raster-only workings remain in
# their inspected source figures beside the printed, priced answer rows.
def _region(page,boxes,marks,**opts):return ('region',page,boxes,marks,opts)
LEDGER['Q1(e)']['rows']=[('any',[{'page':3,'region':[b]} for b in [(55,395,105,409),(106,395,228,409),(229,395,308,409),(309,395,465,409),(86,408,108,423)]],2,[5,1])]
LEDGER['Q1(h)']['rows'][0]=_region(3,[(55,675,160,709)],3)
LEDGER['Q1(k)']['rows']=[('pt',0,3,{'route':'words'}),('pt',1,3,{'piece':1,'route':'words'}),_region(4,[(55,195,66,210)],3,route='formula'),_region(4,[(55,209,183,240)],3,route='formula')]
LEDGER['Q1(k)'].pop('note',None)
LEDGER['Q3(a)']['split'][0]['rows'][2]=_region(7,[(193,110,495,145)],3,route='ratio')
_w=LEDGER['Q5(a)']['split'][1]
_w['rows']=[('pt',1,3,{'route':'words'}),('pt',2,3,{'route':'words','note':0}),_region(11,[(80,222,215,252)],6,route='formula',note='[omit to explain F, Q, d //omit to explain F, Q d, k (–1)] [square omitted (–3)]')]
_w.pop('note',None)
_w=LEDGER['Q5(b)']['split'][0]
_w['rows']=[('pt',0,3,{'piece':1,'route':'words'}),('pt',1,3,{'piece':1,'route':'words'}),_region(12,[(80,155,145,192)],6,route='formula',note='[omit to explain Q, V (–1)]')]
_w.pop('note',None)
_w=LEDGER['Q6(a)(i)']['split'][0]
_w['rows']=[('pt',0,3,{'route':'words'}),('pt',1,3,{'route':'words','note':0}),_region(13,[(55,237,137,264)],6,route='formula',note='[omit to explain v and t or F and m (–1)]')]
_w.pop('note',None)
LEDGER['Q6(b)']['split'][1]['rows'][1]=_region(14,[(55,230,220,260)],3)
LEDGER['Q6(c)']['split'][2]['rows'][1]=_region(15,[(55,302,200,335)],3)
LEDGER['Q6(c)(ii)']['split'][0]['rows']=[_region(15,[(55,566,88,598)],3),_region(15,[(55,604,112,637)],3,note='The answer is retained as printed in the scheme. Its calculation uses the combined parallel resistance, although the question asks for the current through each lamp. [correct unit must appear here in at least one of these current answers; no unit or incorrect unit in (–1)]')]
for _g in LEDGER['Q7(a)']['split']:
    _g['qfigure']=dict(page=6,rect=(319,144,412,164),alt='The paper specifies an atom of iron with mass number 56 and atomic number 26.')
LEDGER['Q7(g)']['split'][1]['qfigure']=dict(page=6,rect=(270,333,400,355),prompt=True,alt='The paper asks for the conjugate base of NH₄⁺.')
LEDGER['Q9(e)(i)']['rows'][0]=_region(22,[(85,490,470,522)],3)
LEDGER['Q12(c)(i)']['rows'][1]=_region(28,[(55,300,150,328)],3)

# Own-context continuation review: retain the source fragment, not its preceding instruction.
_w=LEDGER['Q2(ii)']['split'][9]
assert len(_w['stem'])==1 and _w['stem'][0].startswith('Calculate '), ('Q2(ii)',9,_w['stem'])
_w['stem']=[_w['stem'][0][10:]]
_w=LEDGER['Q6(b)']['split'][4]
assert len(_w['stem'])==1 and _w['stem'][0].startswith('Name '), ('Q6(b)',4,_w['stem'])
_w['stem']=[_w['stem'][0][5:]]
_w=LEDGER['Q11(d)']['split'][2]
assert len(_w['stem'])==1 and _w['stem'][0].startswith('Name '), ('Q11(d)',2,_w['stem'])
_w['stem']=[_w['stem'][0][5:]]
_w=LEDGER['Q11(e)']['split'][1]
assert len(_w['stem'])==1 and _w['stem'][0].startswith('What are the products when '), ('Q11(e)',1,_w['stem'])
_w['stem']=[_w['stem'][0][27:]]
_w=LEDGER['Q11(e)']['split'][2]
assert len(_w['stem'])==1 and _w['stem'][0].startswith('What are the products when '), ('Q11(e)',2,_w['stem'])
_w['stem']=[_w['stem'][0][27:]]

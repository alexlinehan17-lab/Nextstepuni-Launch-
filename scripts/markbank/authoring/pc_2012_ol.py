"""Physics and Chemistry 2012 Ordinary Level: the units the scheme's cells do not settle on their own.

Read against the scheme (2012-ol.pdf, 24 pages, marking pages 4 to 20, the older layout: the question reprinted in
bold with its tariff at the right margin, each answer line priced at its end "…3") and the paper (12 pages), each
region rendered and looked at on 14 December 2026. Every row is a line, or a piece of a line, the scheme prints;
every mark is the scheme's cell.

Parts holding several asks each priced with its own tariff are one card per ask (rulings of 10 Dec 2026): a 'split'
list gives each card's words, lifted from the paper, and its rows. An ask that only points back ("Give a reason for
your answer.") stays on the card of the ask it explains. Asks printed after a roman but before the paper's next mark
are that roman's cards; asks printed after the mark are the question's or letter's own ('at'). Q2's leaves are (i) to
(v) (census decision): the experiment, its precaution and the last ask are the question's. Q12(a)'s "Describe the
appearance of (i) magnesium, (ii) bromine, at room temperature." is a first run of romans inside one sentence before a
second run on lines of their own: the census holds it in the letter's text, and it is carded at the letter, never on
the second run's roman ids (census decision of 12 Dec 2026). Romans printed inside a sentence of a part the census
holds whole (Q3, Q6(c), Q8(a), Q9(b)) are a card each at the roman, each printing its own marks. The scheme reprints
Q12(b) without its romans: each ask is filed at the roman the paper prints.
"""
P = 'physics-and-chemistry-'

# The scheme sets a few signs in two fonts that carry no character map, so the text layer reports each glyph's id as
# its character. SymbolMT: 32 is "=" (read as a space: "32/64 × 100 = 50%", p13; "I = V/R", p10), 11 and 12 the
# brackets of "(n) =" (p7). TimesNewRoman (the plain face, not the PSMT text face, whose own 3 and 11 are the same
# space and bracket): 3 a space, 11 "(", 168 and 507 the deltas of "negative ΔH" (p18) and "(ΔKE =)" (p6), 314 the
# arrow of "CuO + H2 → Cu + H2O" (p16), 533 and 534 the "β" and "γ" of "beta / β", "gamma / γ" (p12), 541 the "μ" of
# "constant / n or μ" (p7). Each looked at on its page.
GLYPHS = {'SymbolMT': {11: '(', 12: ')', 32: '='},
          'TimesNewRoman': {3: ' ', 11: '(', 168: 'Δ', 314: '→', 507: 'Δ', 533: 'β', 534: 'γ', 541: 'μ'}}

# Paper words used as stems (each lifted from the paper).
_ATHLETE = ('Figure 5 shows an athlete of mass 65 kg running on a track. On the final length of the track, the athlete '
            'accelerates from a velocity of 6 m s–1 to 7 m s–1 in two seconds.')
_EXPT = 'Describe an experiment to measure the acceleration due to gravity, g.'
_DATA3 = 'During an experiment to find the refractive index of the glass in the block the following data were recorded:'
_PIN = 'Figure 7 shows a pin O placed 6 cm from a converging (convex) lens of focal length 12 cm.'
_IMAGE = 'Copy and complete the diagram in Figure 7 to show the formation of the image by the lens.'
_KT = 'The kinetic theory is used to explain the behaviour of gases.'
_TOASTER = ('Figure 8 shows a toaster with a heating element of resistance 46 Ω connected across a potential difference '
            '(voltage) of 230 V.')
_HOT = 'When a current flows through the circuit of the toaster, the toaster gets hot.'
_COIL = ['Figure 9 shows a galvanometer connected across the ends of a coil of wire.',
         'When the string is cut, the bar magnet falls through the coil.',
         'As the bar magnet enters the coil, the needle of the galvanometer deflects to the right.']
_SHARK = ('Figure 10 shows a shark of mass 12 kg moving in a straight line at a constant velocity of 1.1 m s–1 towards a '
          'stationary fish of mass 2.5 kg, which the shark swallows.')
_UV = 'Ultraviolet radiation is part of the electromagnetic spectrum.'
_ZINC = 'Figure 11 shows a piece of freshly cleaned zinc on the cap of a negatively charged electroscope.'
_UVZ = 'When ultraviolet radiation was shone on the zinc, the leaf in the electroscope dropped.'
_FIG12T = 'Figure 12 shows a circuit used to charge a parallel plate capacitor.'
_CAP = 'Calculate the effective capacitance of two 3 µF capacitors when they are connected'
_ALPHA = ('‘Alpha particles, a type of nuclear radiation, were used to examine the structure of the atom during '
          'experiments in the early twentieth century.’')
_EN = 'Electronegativity is a measure of the attraction of an atom of an element for a shared pair of electrons.'
_REFER = '(Refer to formulae and tables booklet, p. 81.)'
_MGO = 'In reacting with oxygen, magnesium is oxidised and the oxygen is reduced.'
_CUO = 'A sample of black copper oxide reacts with hydrogen gas.'
_CUOEQ = 'Copy and complete the chemical equation for this reaction: CuO + H2 → ____ + ____'
_TITR = ['A student carried out an experiment, using a solution of hydrochloric acid (HCl), to determine the '
         'concentration of a sodium hydroxide (NaOH) solution.',
         'Figure 15 shows some of the glassware which the student used.']
_DATA10 = ('The student recorded the following data: Concentration of HCl solution = 1.15 M Volume of NaOH solution used '
           '= 20 cm3 Volume of HCl used = 22.9 cm3')
_MGBR = 'Magnesium reacts with bromine according to the following chemical equation: Mg + Br2 → MgBr2'
_CALC12 = 'If 48 g of magnesium were used in this reaction, calculate:'
_DATA12 = '[Mg = 24; Br = 80]'
_H2O2 = 'Hydrogen peroxide is used in the laboratory preparation of oxygen as shown in Figure 17.'
_SHAPE = ('The shape of a molecule can be determined by using the number of lone pairs of electrons and the number of '
          'bonding pairs of electrons in the molecule.')


def _asking(fig, *letters):
    """A figure whose labels are asked on this card only where the card's question names them."""
    return {**fig, 'labels': [(k, m, k in letters) for k, m, _ in fig['labels']]}


# Paper figures and lines (each crop opened and looked at).
_FIG2 = {'page': 2, 'rect': (420, 300, 555, 412),
         'alt': 'Figure 2: a triangular prism with its base at the bottom. A ray travels straight up through the base to '
                'the left sloping face, near the point marked X, turns to run level across to the right sloping face, '
                'and turns again to leave straight down through the base.',
         'labels': [('X', 'the place on the left sloping face of the prism where the ray inside turns', True)]}
_FIG3 = {'page': 2, 'rect': (495, 445, 555, 502), 'alt': 'Figure 3: a small circle with a plus sign inside it.'}
_Q1I = {'page': 2, 'rect': (110, 498, 478, 532), 'prompt': True,
        'alt': 'The paper\'s line for Q1(i): In the equation for Coulomb\'s law, F = 1 over 4πε times q1 q2 over d '
               'squared, set as fractions, what does d represent?'}
_FIG4 = {'page': 2, 'rect': (408, 556, 558, 612),
         'holes': [(408, 556, 414, 560)],
         'alt': 'Figure 4: two resistors drawn as boxes one after the other along one straight wire, labelled 4 Ω and '
                '12 Ω.'}
_FIG6 = {'page': 3, 'rect': (438, 355, 550, 456),
         'alt': 'Figure 6: a rectangular glass block. A ray with an arrow comes down from the upper left to the top face '
                'of the block, takes a steeper path through the block, and leaves the bottom face going down to the '
                'right, parallel to the way it came in.'}
_T3 = {'page': 3, 'rect': (170, 484, 420, 532),
       'alt': 'The paper\'s table: angle of incidence, i, 35º; angle of refraction, r, 22º.'}
_FIG7 = {'page': 3, 'rect': (308, 566, 548, 671),
         'holes': [(308, 566, 370, 572), (530, 566, 548, 572), (308, 665, 329, 671)],
         'alt': 'Figure 7: a converging lens standing upright on a horizontal axis. A pin, an upright line marked O, '
                'stands on the axis 6 cm to the left of the lens; a point F is marked on the axis on each side of the '
                'lens, the left one 12 cm from the lens.'}
_Q5A = {'page': 4, 'rect': (110, 374, 500, 396),
        'alt': 'The paper\'s sentence for Q5(a): When a current flows through the circuit of the toaster, the toaster '
               'gets hot. The words current and circuit are underlined.'}
_FIG9 = {'page': 4, 'rect': (335, 565, 520, 735),
         'alt': 'Figure 9: a bar magnet hanging upright from a string, its N pole at the top and its S pole at the '
                'bottom, above a coil of wire drawn as a stack of loops; a pair of scissors is drawn at the string. '
                'Wires join the two ends of the coil to a galvanometer, a circle with a pointer, on the left.'}
_FIG10 = {'page': 5, 'rect': (100, 180, 515, 325),
          'alt': 'Figure 10: a shark, labelled 12 kg, facing a fish to its right, labelled 2.5 kg; an arrow above the '
                 'shark points right, towards the fish, and is labelled 1.1 m s⁻¹.'}
_FIG11 = {'page': 5, 'rect': (370, 561, 550, 710),
          'alt': 'Figure 11: an electroscope, drawn as a circle with a rod running down into it from a cap at the top; a '
                 'flat plate labelled zinc lies on the cap, and inside the circle a leaf stands out at an angle from '
                 'the rod.'}
_FIG12 = {'page': 6, 'rect': (220, 90, 410, 204),
          'alt': 'Figure 12: a circuit. A battery sits in the top wire, drawn as two cells joined by a dashed line; the '
                 'wires run down each side and along the bottom to a capacitor in the middle of the bottom wire, drawn '
                 'as two upright parallel plates side by side.'}
_Q7A = {'page': 7, 'rect': (110, 178, 345, 212), 'prompt': True,
        'alt': 'The paper\'s lines for Q7(a): Figure 13 shows a block of the element gold. What is meant by the '
               'underlined term? The word element is underlined.'}
_Q7C = {'page': 7, 'rect': (110, 250, 400, 274), 'prompt': True,
        'alt': 'The paper\'s line for Q7(c): How many neutrons are in an atom of beryllium, Be with 9 written above and '
               '4 below on its left?'}
_FIG14 = {'page': 7, 'rect': (445, 652, 520, 742), 'alt': 'Figure 14: a regular hexagon with a circle drawn inside it.'}
_Q9A = {'page': 8, 'rect': (110, 398, 345, 419),
        'alt': 'The paper\'s sentence for Q9(a): Ethanoic acid is a weak acid found in vinegar. The words weak acid are '
               'underlined.'}
_EQ9A = {'page': 8, 'rect': (135, 492, 345, 522),
         'alt': 'The paper\'s equation for Q9(a): NH3 + H2O, an equilibrium arrow, NH4⁺ + OH⁻.'}
_Q9B = {'page': 8, 'rect': (110, 573, 490, 594),
        'alt': 'The paper\'s sentence for Q9(b): In reacting with oxygen, magnesium is oxidised and the oxygen is '
               'reduced. The words oxidised and reduced are underlined.'}
_FIG15 = {'page': 9, 'rect': (455, 75, 565, 260),
          'alt': 'Figure 15: two pieces of glassware. A, on the left, a long thin glass tube with a bulb part-way down '
                 'marked 20 cm³; B, on the right, a glass vessel with a wide flat base, its sides sloping in to a narrow '
                 'open neck.',
          'labels': [('A', 'the long thin glass tube on the left, with a bulb part-way down marked 20 cm³', True),
                     ('B', 'the glass vessel on the right, with a wide flat base and sides sloping in to a narrow neck',
                      True)]}
_Q11 = {'page': 9, 'rect': (82, 458, 500, 493),
        'alt': 'The paper\'s sentence for Q11: Figure 16 shows a cylinder containing butane (C4H10), which is the fourth '
               'member of a homologous series of hydrocarbons. The word hydrocarbons is underlined.'}
_FIG17 = {'page': 10, 'rect': (380, 358, 575, 515),
          'alt': 'Figure 17: a dropping funnel with a tap fitted into the neck of a flask; a dark solid on the bottom of '
                 'the flask is labelled A. A delivery tube from the side of the flask runs down into a trough of water '
                 'and up under an upturned jar, labelled oxygen, standing on a shelf in the trough.',
          'labels': [('A', 'the dark solid on the bottom of the flask', True)]}
_TABLE12C = {'page': 10, 'rect': (125, 675, 513, 793),
             'alt': 'The paper\'s table for Q12(c): columns molecule, number of bonding pairs, number of lone pairs and '
                    'shape of molecule; rows NH3 (blank, 1, blank), CH4 (4, blank, blank) and BeH2 (blank, blank, '
                    'linear).'}

LEDGER = {
    # ---------------------------------------------------------------- Q1 --
    # Line 0 is the paper's data, "[acceleration due to gravity ...]", read as a line with the tariff "2×3" as its
    # cell. Figure 1 is a photograph of the bicycle; the ask gives its mass.
    'Q1(a)': {'question': 'Figure 1 shows a racing bicycle of mass 8 kg. What is the weight of the racing bicycle? '
                          '[acceleration due to gravity, g = 9.8 m s–2]',
              'rows': [('pt', 1, 3), ('pt', 2, 3)], 'picture': False, 'topic': P + '0-4'},
    # A list "," between, "any one …6".
    'Q1(d)': {'rows': [('any', [[0, 1, 2]], 1, [6], {'sep': ','})]},
    # Figure 2 (the prism, with X) is one of four figures down the page's right side: shown as a crop.
    'Q1(e)': {'picture': False, 'qfigure': _FIG2},
    'Q1(f)': {'rows': [('any', [[0, 1, 2]], 1, [6], {'sep': ',', 'note': 0})]},
    'Q1(g)': {'topic': P + '5-0'},
    # The answer is a drawing: its two criteria ("…5", "…1") and the scheme's drawing. Line 2, "1 q q", is the
    # fraction of (i)'s reprint.
    'Q1(h)': {'rows': [('crit', 0, 5), ('crit', 1, 1)], 'picture': False, 'qfigure': _FIG3,
              'solution': {'page': 5, 'rect': (350, 71, 480, 172),
                           'alt': 'The marking scheme\'s drawing: the circle with a plus sign, and eight straight lines '
                                  'drawn out from it in all directions, each with an arrowhead pointing away from the '
                                  'circle.'},
              'topic': P + '6-5'},
    # The paper's text layer loses the fractions of Coulomb's law: the line is shown and stands for the typed words.
    # Line 0, "4 πε d", is the reprint's fraction read as a line.
    'Q1(i)': {'rows': [('pt', 1, 6)], 'picture': False, 'qfigure': _Q1I, 'topic': P + '6-4'},
    # "connected together": Figure 4 shows how.
    'Q1(j)': {'picture': False, 'qfigure': _FIG4},
    'Q1(k)': {'picture': False, 'topic': P + '6-12'},
    'Q1(l)': {'rows': [('any', [0], 1, [6], {'sep': ','})], 'topic': P + '6-18'},
    'Q1(m)': {'rows': [('any', [0], 1, [6], {'sep': ','})]},

    # ---------------------------------------------------------------- Q2 --
    # Two forms side by side, "/" between them, each half "…3": the words, or the formula: a route each.
    'Q2(i)': {'rows': [('pt', 0, 3, {'piece': 1, 'sep': '/', 'route': 'A'}),
                       ('pt', 1, 3, {'piece': 1, 'sep': '/', 'route': 'A', 'note': 0}),
                       ('pt', 0, 3, {'piece': 2, 'sep': '/', 'route': 'B'}),
                       ('pt', 1, 3, {'piece': 2, 'sep': '/', 'route': 'B'})],
              'note': 'The scheme prints the definition in words and as a formula side by side, "/" between them, each '
                      'half "…3".',
              'topic': P + '0-0'},
    # (ii) ("2×3 or 6": two wordings side by side, "//" between them, or the formula "…6": a route each) and the unit
    # ("6"), printed after (ii) before the (18): (ii)'s cards. The experiment ("6×3": three methods side by side, "//"
    # between them, each line kept whole) and its precaution ("6"), printed after the (18): the question's own. The
    # experiment's last line opens with the pendulum's formula, set with a square root the text layer loses ("T = 2π
    # l/g"): the row is the rest of the line, and the scheme's lines are shown.
    'Q2(ii)': {'split': [
        {'stem': ['Define'], 'question': 'kinetic energy.',
         'rows': [('pt', 0, 3, {'piece': 1, 'route': 'A'}), ('pt', 1, 3, {'piece': 1, 'route': 'A', 'note': 0}),
                  ('pt', 0, 3, {'piece': 2, 'route': 'B'}), ('pt', 1, 3, {'piece': 2, 'route': 'B'}),
                  ('pt', 3, 6, {'route': 'C'})],
         'note': 'The scheme prints two wordings side by side, "//" between them, each half "…3", "or" the formula '
                 '"…6".'},
        {'stem': [], 'question': 'What is the SI unit of kinetic energy?', 'rows': [('pt', 4, 6, {'note': 1})]},
        {'stem': [], 'question': 'Describe an experiment to measure the acceleration due to gravity, g.',
         'rows': [('crit', 5, 3), ('crit', 6, 3), ('crit', 7, 3), ('crit', 8, 3, {'note': 2}), ('crit', 9, 3),
                  ('crit', [10, 11], 3, {'piece': 2, 'sep': 'l/g /',
                                         'note': 'The scheme\'s line opens with the formula for the pendulum, set with '
                                                 'a square root; its lines are shown below. It adds "[trolley on a '
                                                 'slope with timer max …15]".'})],
         'note': 'The scheme prints three methods side by side, "//" between them: a pendulum, a ball falling from an '
                 'electromagnet to a trapdoor, and an object falling between light gates.',
         'solution': {'page': 6, 'rect': (40, 305, 560, 460),
                      'alt': 'The marking scheme\'s lines for the experiment, each …3: string, bob // ball, trapdoor // '
                             'any free falling object; method of suspension // electromagnet // light gates; '
                             'arrangement correctly described or drawn; pendulum length, l // distance from '
                             'electromagnet to trapdoor, s // distance between light gates, s [may be marked in '
                             'diagram]; time / t (for n oscillations, for fall) / time between light gates); use '
                             'formula T = 2π√(l/g) / find slope from graph of l versus T² // use formula s = ½gt² / '
                             'find slope from graph of s versus t² // v² = u² + 2gs; [trolley on a slope with timer max '
                             '…15].'},
         'at': 'Q2', 'topic': P + '0-4'},
        {'stem': [_EXPT], 'question': 'Give one precaution to ensure an accurate result.',
         'rows': [('any', [[12, 13]], 1, [6], {'sep': ',', 'note': 'The scheme closes its list "any valid precaution '
                                                                   '…6".'})],
         'at': 'Q2', 'topic': P + '0-4'}],
        'picture': False, 'topic': P + '0-9'},
    # Figure 5 is a photograph of the athlete; her mass and speeds are in the words.
    'Q2(iii)': {'picture': False, 'topic': P + '0-0'},
    'Q2(iv)': {'picture': False},
    # (v) ("3×3": the formula "…3", the answer "…6") and the last ask ("3"), printed after the (21): the question's.
    'Q2(v)': {'split': [
        {'stem': [_ATHLETE, 'Calculate'],
         'question': 'the change in kinetic energy of the athlete on the final length of the track.',
         'rows': [('pt', 0, 3), ('pt', 1, 6, {'note': 'The scheme adds "[square shown but omitted in calculation 32.5 '
                                                      '(J) (–1)] [square not shown, 32.5 (J) …3]" and "[1592.5 or '
                                                      '1170 …max 6][accept negative answer obtained from ½mu² – '
                                                      '½mv² ]".'})],
         'topic': P + '0-9'},
        {'stem': [_ATHLETE], 'question': 'What is the net force on the athlete when she is moving at a constant '
                                         'velocity?',
         'rows': [('pt', 2, 3)], 'at': 'Q2', 'topic': P + '0-2'}],
        'picture': False},

    # ---------------------------------------------------------------- Q3 --
    # Eight asks, each its own tariff. The law ("2×3": either law, the second in three wordings side by side, "//"
    # between them: a route each). The angles ("2×6", each roman its own "…6" line, the census holding Q3 whole: a
    # card each at its roman; the scheme draws them). The refractive index ("6, 2×3": the formula and the substitution
    # are stacked fractions the text layer cannot read: 'ask' rows, the scheme's working shown). The lens diagram
    # ("2×6, 2 ×3", drawn). "Is this image real or virtual? Give a reason for your answer." ("3", "3": the reason
    # stays with the ask it explains). The size ("6") and the use ("6", a list "any one …6").
    'Q3': {'split': [
        {'stem': [], 'question': 'State one of the laws of refraction of light.',
         'rows': [('pt', 0, 3, {'route': 'A'}),
                  ('pt', 1, 3, {'route': 'A', 'note': 'The scheme adds "[normal omitted (–1)]" and "[reflection instead '
                                                      'of refraction (–1)]".'}),
                  ('pt', 3, 3, {'piece': 1, 'route': 'B'}), ('pt', 4, 3, {'piece': 1, 'route': 'B', 'note': 2}),
                  ('pt', 3, 3, {'piece': 2, 'route': 'C'}), ('pt', 4, 3, {'piece': 2, 'route': 'C'}),
                  ('pt', 3, 3, {'piece': 3, 'route': 'D'}), ('pt', 4, 3, {'piece': 3, 'route': 'D'})],
         'note': 'The scheme prints one law, "or" the other in three wordings side by side, "//" between them, each '
                 'half "…3".'},
        {'stem': ['Figure 6 shows a ray of light undergoing refraction as it enters and leaves a glass block.'],
         'question': 'Copy the diagram in Figure 6 and mark (i) the angle of incidence,',
         'rows': [('crit', 5, 6, {'note': 3})], 'roman': 'i', 'qfigure': _FIG6,
         'solution': {'page': 7, 'rect': (365, 418, 497, 522),
                      'alt': 'The marking scheme\'s Figure 6: a line is drawn straight through the top face of the block '
                             'where the ray enters; the angle between the incoming ray and this line, above the block, '
                             'is marked i, and the angle between the ray inside the block and the line is marked r.'}},
        {'stem': ['Figure 6 shows a ray of light undergoing refraction as it enters and leaves a glass block.',
                  'Copy the diagram in Figure 6 and mark'],
         'question': 'the angle of refraction.',
         'rows': [('crit', 6, 6, {'note': 'The scheme adds "[angle of refraction in glass adjacent to glass/air '
                                          'boundary …3]".'})],
         'roman': 'ii', 'qfigure': _FIG6,
         'solution': {'page': 7, 'rect': (365, 418, 497, 522),
                      'alt': 'The marking scheme\'s Figure 6: a line is drawn straight through the top face of the block '
                             'where the ray enters; the angle between the incoming ray and this line, above the block, '
                             'is marked i, and the angle between the ray inside the block and the line is marked r.'}},
        {'stem': [_DATA3], 'question': 'Use the data to calculate the refractive index of the glass.',
         'rows': [('ask', 6, {'note': 'This row is the scheme\'s formula, shown below, priced …6.'}),
                  ('ask', 3, {'note': 'This row is the scheme\'s substitution, shown below in its two forms, priced '
                                      '…3.'}),
                  ('pt', 17, 3, {'note': 5})],
         'qfigure': _T3,
         'solution': {'page': 7, 'rect': (40, 503, 372, 660),
                      'alt': 'The marking scheme\'s working: (n) = sin i over sin r; (n) = sin 35 over sin 22, or (n) '
                             '= 0.5736 over 0.3746; = 1.5(3); [accept 35 ÷ 22 = 1.59 …6].'}},
        {'stem': [_PIN], 'question': _IMAGE,
         'rows': [('crit', 18, 6), ('crit', 19, 6), ('crit', 20, 3), ('crit', 21, 3)], 'qfigure': _FIG7,
         'solution': {'page': 8, 'rect': (268, 104, 558, 236),
                      'holes': [(268, 165, 284, 193)],
                      'alt': 'The marking scheme\'s Figure 7 completed: from the top of the pin one ray runs level to '
                             'the lens and bends down through F on the far side, and a second ray runs straight through '
                             'the centre of the lens. Both are drawn back to the left as thin lines, which meet above '
                             'the axis to the left of the pin, where an upright dotted arrow taller than the pin, the '
                             'image, is drawn.'},
         'topic': P + '5-4'},
        {'stem': [_PIN, _IMAGE], 'question': 'Is this image real or virtual? Give a reason for your answer.',
         'rows': [('pt', 22, 3), ('pt', [23, 24], 3)], 'qfigure': _FIG7, 'topic': P + '5-4'},
        {'stem': [_PIN, _IMAGE], 'question': 'How does the size of the image compare with the size of the pin?',
         'rows': [('pt', 25, 6)], 'qfigure': _FIG7, 'topic': P + '5-4'},
        {'stem': [_PIN, 'How does the size of the image compare with the size of the pin?'],
         'question': 'Give one use of a converging lens based on this property.',
         'rows': [('any', [26], 1, [6], {'sep': ',', 'note': 6})], 'topic': P + '5-4'}],
        'picture': False, 'topic': P + '5-2'},

    # ---------------------------------------------------------------- Q4 --
    # Three asks cut by the reader at the paper's subtotals ("3×3", "6×3", "5, 1").
    'Q4(a)': {'groups': [
        {},
        {'note': 'The scheme prints two sets of apparatus side by side, "//" between them, each line "…3", then the '
                 'method, "any three…3×3".'},
        {}]},
    # Four asks, each its own tariff ("6, 3", a list "first correct point…6, second correct point …3"; "2×3"; "4×3":
    # the apparatus "…3" each, "any two…2×3", the method "any one…3", the observation "…3"; "6", a list "any one…6").
    # The apparatus line lists two set-ups, "//" between them: it is one menu cut at its commas, the "//" left in the
    # option it falls in (a menu takes whole lines).
    'Q4(b)': {'split': [
        {'stem': [_KT], 'question': 'State two assumptions of the kinetic theory of gases.',
         'rows': [('any', [[0, 1, 2, 3, 4]], 2, [6, 3], {'sep': ','})],
         'note': 'The scheme prices this "first correct point…6, second correct point …3".'},
        {'stem': [], 'question': 'What is Brownian motion?', 'rows': [('pt', 6, 3), ('pt', 7, 3)]},
        {'stem': [], 'question': 'How would you demonstrate Brownian motion?',
         'rows': [('any', [8], 2, [3, 3], {'sep': ','}), ('any', [[10, 11]], 1, [3]), ('crit', 13, 3)],
         'note': 'The scheme prices the apparatus "…3" each, "any two…2×3" (two set-ups, "//" between them: a smoke '
                 'cell, or pollen grains in water), the method "any one…3" and the observation "…3".'},
        {'stem': [], 'question': 'What does Brownian motion tell you about the behaviour of gases?',
         'rows': [('any', [[14, 15]], 1, [6], {'sep': ','})]}],
        'picture': False, 'topic': P + '1-3'},

    # ---------------------------------------------------------------- Q5 --
    # Figure 8 is a photograph of the toaster; its resistance and voltage are in the words. The underlined terms are
    # seen only on the page: the sentence is shown.
    'Q5(a)(i)': {'picture': False, 'qfigure': _Q5A, 'topic': P + '6-8'},
    'Q5(a)(ii)': {'picture': False, 'topic': P + '6-11'},
    'Q5(a)(iii)': {'picture': False, 'topic': P + '6-11'},
    'Q5(a)(iv)': {'picture': False, 'topic': P + '6-13'},
    # Five asks, each its own tariff ("3, 6"; "6": the words the two laws share "…3", then the two laws side by side,
    # "/ /" between them, "…3": a route each; "6"; "6"; "6"). Figure 9 (the magnet above the coil) is shown as a crop
    # on the three asks about it, each with the sentences that set it up.
    'Q5(b)': {'split': [
        {'stem': [], 'question': 'What is electromagnetic induction?', 'rows': [('pt', 0, 3), ('pt', 1, 6)]},
        {'stem': [], 'question': 'State one of the laws of electromagnetic induction.',
         'rows': [('pt', 2, 3, {'route': 'A'}),
                  ('pt', 3, 3, {'piece': 1, 'sep': '/ /', 'route': 'A', 'note': 0}),
                  ('pt', 2, 3, {'route': 'B'}),
                  ('pt', 3, 3, {'piece': 2, 'sep': '/ /', 'route': 'B'})],
         'note': 'The scheme prints the words the two laws share, "…3", then the two laws side by side, "/ /" between '
                 'them, "…3".'},
        {'stem': _COIL, 'question': 'What does the galvanometer detect?', 'rows': [('pt', 4, 6, {'note': 1})],
         'qfigure': _FIG9},
        {'stem': _COIL,
         'question': 'In which direction does the needle of the galvanometer move as the bar magnet leaves the coil?',
         'rows': [('pt', 5, 6)], 'qfigure': _FIG9},
        {'stem': _COIL,
         'question': 'Why would the needle show no deflection, if the bar magnet were stationary in the coil?',
         'rows': [('pt', 6, 6, {'note': 2})], 'qfigure': _FIG9}],
        'picture': False, 'topic': P + '6-16'},

    # ---------------------------------------------------------------- Q6 --
    # The reprint carries its tariff "6, 2×3" glued on: the paper's words. Three wordings side by side, "//" between
    # them, each "…6", "…3", "…3": a route each.
    'Q6(a)': {'question': 'State the principle of conservation of momentum.',
              'rows': [('pt', 0, 6, {'piece': 1, 'route': 'A'}), ('pt', 1, 3, {'piece': 1, 'route': 'A'}),
                       ('pt', 2, 3, {'piece': 1, 'route': 'A'}),
                       ('pt', 0, 6, {'piece': 2, 'route': 'B'}), ('pt', 1, 3, {'piece': 2, 'route': 'B'}),
                       ('pt', 2, 3, {'piece': 2, 'route': 'B'}),
                       ('pt', 0, 6, {'piece': 3, 'route': 'C'}), ('pt', 1, 3, {'piece': 3, 'route': 'C'}),
                       ('pt', 2, 3, {'piece': 3, 'route': 'C'})],
              'note': 'The scheme prints three wordings side by side, "//" between them, and adds "[the rate of change '
                      'of momentum is proportional to ..3, (and in the same direction as) the applied force…3]" and '
                      '"[principle of conservation of energy …6]".',
              'picture': False, 'topic': P + '0-3'},
    # Figure 10 (the shark and the fish, with the arrow of the shark's motion) is shown as a crop.
    'Q6(a)(i)': {'picture': False, 'qfigure': _FIG10},
    # (ii) ("3×3") and the container ship ("6"), printed after (ii)'s (15): the letter's own.
    'Q6(a)(ii)': {'split': [
        {'stem': [_SHARK, 'Calculate:'], 'question': 'the velocity of the shark immediately after swallowing the fish.',
         'rows': [('pt', 0, 3), ('pt', 1, 3), ('pt', 2, 3)], 'qfigure': _FIG10},
        {'stem': [], 'question': 'Why does a moving container ship stop its engines, when it is some distance away from '
                                 'its destination port?',
         'rows': [('pt', [3, 4], 6)], 'at': 'Q6(a)'}],
        'picture': False, 'topic': P + '0-3'},
    # Four asks cut by the reader at the paper's subtotals. Figure 11 (the electroscope with the zinc on its cap) is
    # shown as a crop on the three asks about it; the last ask keeps the sentence it explains.
    'Q6(b)': {'groups': [
        {'picture': False}, {'picture': False, 'qfigure': _FIG11, 'topic': P + '6-3'},
        {'picture': False, 'qfigure': _FIG11, 'topic': P + '7-2'},
        {'picture': False, 'qfigure': _FIG11, 'stem': [_ZINC, _UVZ], 'topic': P + '7-2'}]},
    # The census holds Q6(c) whole. The charges ("2×6", drawn: the figure and the scheme's completed figure), the
    # change ("any one… 6") and, at its roman, (i) ("2×3", its lines read from the unit the reader opened at "(i) in
    # series,"; its first line is the sum, then "/" the formula with subscripts the text layer loses: the sum is the
    # row, the working shown).
    'Q6(c)': {'split': [
        {'stem': [_FIG12T],
         'question': 'Copy the circuit and show the distribution of charges on the plates of the capacitor.',
         'rows': [('crit', 0, 6),
                  ('crit', 1, 6, {'note': 'The scheme prints "LHS" in both lines; its drawing, shown below, marks plus '
                                          'at the left-hand plate and minus at the right-hand plate. It adds "[reversed '
                                          '…6][correct charge on battery …9, reversed …6]".'})],
         'qfigure': _FIG12,
         'solution': {'page': 12, 'rect': (160, 110, 345, 235),
                      'alt': 'The marking scheme\'s Figure 12 completed: the same circuit, with a plus sign beside the '
                             'left-hand plate of the capacitor and a minus sign beside the right-hand plate.'}},
        {'stem': [], 'question': 'Give one way to change the capacitance of a parallel plate capacitor.',
         'rows': [('any', [3], 1, [6], {'sep': '/'})]},
        {'stem': [], 'question': 'Calculate the effective capacitance of two 3 µF capacitors when they are connected (i) '
                                 'in series,',
         'rows': [('pt', 0, 3, {'unit': 'Q6(c)(i)', 'piece': 1, 'sep': ' / 1/C',
                                'note': 'The scheme also accepts the formula for capacitors in series; its working is '
                                        'shown below.'}),
                  ('pt', 2, 3, {'unit': 'Q6(c)(i)', 'note': 0})],
         'roman': 'i',
         'solution': {'page': 12, 'rect': (40, 322.5, 545, 384),
                      'alt': 'The marking scheme\'s working for (i): 1/3 + 1/3 = 2/3, or 1/C1 + 1/C2 = 1/C, …3; (C) = '
                             '3/2 = 1.5 (μF) ...3; [attempt using fractions of one-third (–1)].'}}],
        'picture': False, 'topic': P + '6-7'},
    # (ii) ("6") and the use ("3", a list), printed after the (12): the letter's own.
    'Q6(c)(ii)': {'split': [
        {'stem': [_CAP], 'question': 'in parallel.', 'rows': [('pt', 0, 6, {'note': 0})]},
        {'stem': [], 'question': 'Give one use of a capacitor.', 'rows': [('any', [[1, 2, 3]], 1, [3], {'sep': ','})],
         'at': 'Q6(c)'}],
        'picture': False, 'topic': P + '6-7'},
    # Three asks, each its own tariff ("2×6", a list "any two…2×6"; "2×6", each "…6"; "6, 3", a list "first …6,
    # second…3"). "other" points back at the letter's opening sentence: it is each card's stem.
    'Q6(d)': {'split': [
        {'stem': [_ALPHA], 'question': 'Give two properties of an alpha particle.',
         'rows': [('any', [[0, 1]], 2, [6, 6], {'sep': ','})]},
        {'stem': [_ALPHA], 'question': 'Name two other types of nuclear radiation.',
         'rows': [('pt', 3, 6), ('pt', 4, 6)]},
        {'stem': [_ALPHA], 'question': 'Give two other uses of nuclear radiation.',
         'rows': [('any', [[5, 6]], 2, [6, 3], {'sep': ','})],
         'note': 'The scheme prices this "first …6, second…3".', 'topic': P + '7-8'}],
        'picture': False, 'topic': P + '7-6'},

    # ---------------------------------------------------------------- Q7 --
    # The scheme sets this reprint in regular type, so it is read as answer line 0 with the tariff "2×3" as its cell.
    # The underline is seen only on the page: the paper's lines are shown and stand for the typed words.
    'Q7(a)': {'question': 'Figure 13 shows a block of the element gold. What is meant by the underlined term?',
              'rows': [('pt', 1, 3), ('pt', 2, 3)], 'picture': False, 'qfigure': _Q7A, 'topic': P + '8-0'},
    'Q7(b)': {'topic': P + '8-0'},
    # The nuclide's numbers are lost in the paper's text layer: the line is shown and stands for the typed words.
    'Q7(c)': {'picture': False, 'qfigure': _Q7C},
    'Q7(d)': {'topic': P + '8-0'},
    'Q7(g)': {'topic': P + '8-0'},
    # Two wordings side by side, "//" between them, each half "…3": a route each.
    'Q7(h)': {'rows': [('pt', 0, 3, {'piece': 1, 'route': 'A'}), ('pt', 1, 3, {'piece': 1, 'route': 'A'}),
                       ('pt', 0, 3, {'piece': 2, 'route': 'B'}), ('pt', 1, 3, {'piece': 2, 'route': 'B'})],
              'note': 'The scheme prints two wordings side by side, "//" between them, each half "…3".'},
    # The equation is in the ask.
    'Q7(i)': {'picture': False},
    # The metals are listed in the ask. The scheme's "…6" line and its "…5" note are lifted as printed: the "…6" line
    # is the order its own note calls "reversed" ("K, Zn, Ag …5"); the card says so.
    'Q7(k)': {'picture': False,
              'note': 'The scheme prints this order for the 6 marks; its own note lists the same order, "K, Zn, Ag", as '
                      '"reversed" for 5.',
              'topic': P + '8-3'},
    'Q7(l)': {'topic': P + '8-2'},
    # Line 0 is the paper's data, "[Avogadro constant ...]", read as a line with the tariff "2×3" as its cell.
    'Q7(m)': {'question': 'Calculate the number of molecules in 3 moles of ammonia gas. [Avogadro constant = 6.0 × 1023 '
                          'mol–1]',
              'rows': [('pt', 1, 3), ('pt', 2, 3)], 'topic': P + '8-5'},
    # Figure 14 (the ring) shown as a crop.
    'Q7(o)': {'picture': False, 'qfigure': _FIG14},

    # ---------------------------------------------------------------- Q8 --
    # The census holds Q8(a) whole. The orbital ("2×3") and, at its roman, (i) ("6", its line read from the unit the
    # reader opened at "(i) an s orbital,").
    'Q8(a)': {'split': [
        {'stem': [], 'question': 'What is an atomic orbital ?', 'rows': [('pt', 0, 3), ('pt', 1, 3)]},
        {'stem': [], 'question': 'Sketch the shape of (i) an s orbital,', 'rows': [('pt', 0, 6, {'unit': 'Q8(a)(i)'})],
         'roman': 'i'}],
        'picture': False, 'topic': P + '8-0'},
    # (ii) ("6") and the configuration ("2×6"), printed after the (12): the letter's own.
    'Q8(a)(ii)': {'split': [
        {'stem': ['Sketch the shape of'], 'question': 'a p orbital.', 'rows': [('pt', 0, 6)]},
        {'stem': [], 'question': 'Give the electronic (s, p) configuration of an atom of sodium.',
         'rows': [('pt', 1, 6), ('pt', 2, 6)], 'at': 'Q8(a)'}],
        'picture': False, 'topic': P + '8-0'},
    'Q8(b)': {'picture': False},
    # The answers are drawn: each one's two criteria ("…3", "…3") and the scheme's drawings (whose symbols were read as
    # lines 0 to 3, and 0 to 5).
    'Q8(b)(i)': {'rows': [('crit', [4, 5], 3), ('crit', 6, 3, {'note': 0})], 'picture': False,
                 'solution': {'page': 15, 'rect': (45, 348, 500, 404),
                              'alt': 'The marking scheme\'s drawings for (i). In dots and crosses: a Cl atom with seven '
                                     'crosses round it, plus a Cl atom with seven dots round it, an arrow, then the two '
                                     'Cl atoms side by side with a cross and a dot shared between them. In shells: two '
                                     'atoms each drawn as a nucleus with three rings of electrons, an arrow, then the '
                                     'two atoms with their outer rings overlapping and a pair of electrons in the '
                                     'overlap.'},
                 'topic': P + '8-1'},
    'Q8(b)(ii)': {'rows': [('crit', [6, 7], 3), ('crit', 8, 3, {'note': 0})], 'picture': False,
                  'solution': {'page': 15, 'rect': (45, 505, 500, 568),
                               'alt': 'The marking scheme\'s drawings for (ii). In dots and crosses: a Cl atom with '
                                      'seven crosses round it, plus an Na atom with one dot, an arrow, then Cl in square '
                                      'brackets with seven crosses and a dot round it and a minus sign, beside Na in '
                                      'square brackets with a plus sign. In shells: a sodium atom and a chlorine atom '
                                      'drawn as rings of electrons, a curved arrow from sodium\'s outer electron to '
                                      'chlorine\'s outer ring, an arrow, then the two ions side by side.'},
                  'topic': P + '8-1'},
    # Two asks, each its own tariff ("6"; "6", a list "any one…6"), under the paper's one (12): a card each.
    'Q8(c)': {'split': [
        {'stem': [_EN, _REFER],
         'question': 'Identify the element in the periodic table with the highest electronegativity value.',
         'rows': [('pt', 0, 6)]},
        {'stem': [_EN, _REFER], 'question': 'Why is the element, argon, not given an electronegativity value?',
         'rows': [('any', [1], 1, [6], {'sep': '/', 'note': 0})]}],
        'picture': False, 'topic': P + '8-0'},

    # ---------------------------------------------------------------- Q9 --
    # Four asks, each its own tariff ("3×3": two wordings side by side, "//" between them, a route each; "3"; "2×6";
    # "9"). The underlined term and the equation are seen only on the page: shown as crops. The scheme sets each ion's
    # charge as raised type the reader reads as a line of its own (lines 4 and 6): each is joined to its line, and the
    # scheme's lines are shown.
    'Q9(a)': {'split': [
        {'stem': ['Ethanoic acid is a weak acid found in vinegar.'], 'question': 'What is meant by the underlined term?',
         'rows': [('pt', 0, 3, {'piece': 1, 'route': 'A'}), ('pt', 1, 3, {'piece': 1, 'route': 'A'}),
                  ('pt', 2, 3, {'piece': 1, 'route': 'A'}),
                  ('pt', 0, 3, {'piece': 2, 'route': 'B'}), ('pt', 1, 3, {'piece': 2, 'route': 'B'}),
                  ('pt', 2, 3, {'piece': 2, 'route': 'B'})],
         'note': 'The scheme prints two wordings side by side, "//" between them, each part "…3".', 'qfigure': _Q9A},
        {'stem': [], 'question': 'Give one example of a strong acid.', 'rows': [('pt', 3, 3)]},
        {'stem': [], 'question': 'Identify one acid and one base in the following reaction:',
         'rows': [('pt', [5, 4], 6), ('pt', [7, 6], 6, {'note': 0})],
         'note': 'The scheme prints each ion\'s charge as raised type; its lines are shown below.', 'qfigure': _EQ9A,
         'solution': {'page': 16, 'rect': (60, 229.5, 545, 283),
                      'alt': 'The marking scheme\'s lines: acid: H2O / NH4⁺ …6; base: NH3 / OH⁻ …6; [reversed …6].'}},
        {'stem': [], 'question': 'Give one example of a conjugate acid-base pair in this reaction.',
         'rows': [('pt', 8, 9, {'note': 'The scheme adds "[charge incorrect or omitted (–1)]" and "[H₂O and NH₃ or NH₄ '
                                        'and OH …6]".'})],
         'qfigure': _EQ9A}],
        'picture': False, 'topic': P + '8-2'},
    # The census holds Q9(b) whole. The underlined words ("4×3"; seen only on the page: the sentence is shown), the
    # equation ("2×3": the scheme prints it in two forms side by side over "correct reactants and products …3" and
    # "balanced …3": the first form is the row for the reactants and products, the lines shown), the copper oxide
    # equation ("6 or 2×3": the completed equation "…6", or its two products "…3" each: a route each) and, at its
    # roman, (i) ("3").
    'Q9(b)': {'split': [
        {'stem': [_MGO], 'question': 'Explain the underlined words in terms of electron transfer.',
         'rows': [('pt', 0, 3), ('pt', 1, 3, {'note': 0}), ('pt', 2, 3),
                  ('pt', 3, 3, {'note': 'The scheme adds "[addition of hydrogen or loss of oxygen …3]" and "[oxidation '
                                        'and reduction reversed …6]".'})],
         'qfigure': _Q9B},
        {'stem': [_MGO], 'question': 'Give the balanced chemical equation for this reaction.',
         'rows': [('pt', 4, 3, {'piece': 1, 'sep': ' Mg + ½',
                                'note': 'The scheme gives these marks for "correct reactants and products", and prints '
                                        'the equation in a second form beside this one; its lines are shown below.'}),
                  ('crit', 6, 3)],
         'solution': {'page': 16, 'rect': (60, 529.5, 545, 566),
                      'alt': 'The marking scheme\'s lines: 2Mg + O2 → 2MgO, and beside it Mg + ½O2 → MgO; correct '
                             'reactants and products …3; balanced …3.'}},
        {'stem': [_CUO], 'question': _CUOEQ,
         'rows': [('pt', 7, 6, {'route': 'A'}), ('pt', 8, 3, {'route': 'B'}), ('pt', 9, 3, {'route': 'B'})],
         'note': 'The scheme prices this "6 or 2×3": the completed equation "…6", or each product "…3".'},
        {'stem': [_CUO, _CUOEQ], 'question': 'State (i) the substance oxidised,', 'rows': [('pt', 10, 3)], 'roman': 'i'}],
        'picture': False, 'topic': P + '8-3'},
    # (ii) ("3") and the colour change ("3"), printed after (ii) before the (15): (ii)'s cards.
    'Q9(b)(ii)': {'split': [
        {'stem': [_CUO, _CUOEQ, 'State'], 'question': 'the substance reduced, in the reaction.', 'rows': [('pt', 0, 3)]},
        {'stem': [_CUO], 'question': 'What colour change will be observed during the reaction?', 'rows': [('pt', 1, 3)]}],
        'picture': False, 'topic': P + '8-3'},

    # ---------------------------------------------------------------- Q10 --
    # Figure 15 (A and B) is shown as a crop on every part (each stem names it); its letters are asked only where
    # the part names them.
    'Q10(i)': {'picture': False, 'qfigure': _asking(_FIG15)},
    'Q10(ii)': {'picture': False, 'qfigure': _asking(_FIG15, 'A', 'B')},
    # Eight steps, each "…3", "any three…3×3".
    'Q10(iii)': {'rows': [('any', [0, 1, 2, 3, 4, 5, 6, 7], 3, [3, 3, 3], {'note': 0})], 'picture': False,
                 'qfigure': _asking(_FIG15, 'A')},
    'Q10(iv)': {'picture': False, 'qfigure': _asking(_FIG15)},
    'Q10(v)': {'picture': False, 'qfigure': _asking(_FIG15)},
    # The equation is in the ask; the data printed above it are (vii)'s.
    'Q10(vi)': {'stem': _TITR, 'picture': False, 'qfigure': _asking(_FIG15), 'topic': P + '8-2'},
    # The formula and the substitution are stacked fractions (line 1, "1 2", is the formula's subscripts): the working
    # is shown.
    'Q10(vii)': {'stem': _TITR + [_DATA10],
                 'rows': [('pt', 0, 3, {'note': 'The scheme writes the formula and the substitution as fractions; its '
                                                'working is shown below.'}),
                          ('pt', 2, 3), ('pt', 3, 3, {'note': 0})],
                 'picture': False, 'qfigure': _asking(_FIG15),
                 'solution': {'page': 17, 'rect': (60, 613, 545, 716),
                              'alt': 'The marking scheme\'s working: V1M1 over n1 = V2M2 over n2, / 26.335, …3; 22.9 × '
                                     '1.15 over 1 = 20.0 × M2 over 1, / 20 M2, …3; (M2 =) 1.32 (mole/l) (1.3 – 1.32 '
                                     '(mole/l)) …3; [correct formula, incorrect substitution …6 max].'},
                 'topic': P + '8-2'},
    'Q10(viii)': {'stem': _TITR, 'rows': [('any', [[0, 1]], 1, [6], {'sep': ','})], 'picture': False,
                  'qfigure': _asking(_FIG15)},

    # ---------------------------------------------------------------- Q11 --
    # Figure 16 is a drawing of the gas cylinder. The underlined term is seen only on the page: the sentence is shown.
    'Q11(i)': {'picture': False, 'qfigure': _Q11},
    'Q11(ii)': {'picture': False},
    'Q11(iii)': {'picture': False},
    # The answer is drawn: its two criteria ("…3", "…3") and the scheme's structure (whose letters were read as lines
    # 0 to 2).
    'Q11(iv)': {'rows': [('crit', 3, 3), ('crit', 4, 3)], 'picture': False,
                'solution': {'page': 18, 'rect': (80, 250, 230, 326),
                             'alt': 'The marking scheme\'s structural formula of butane: four carbon atoms C in a row '
                                    'joined by single lines, each joined to an H above and an H below, with an H at '
                                    'each end of the row: ten H in all.'}},
    'Q11(v)': {'picture': False},
    'Q11(vi)': {'picture': False},
    # The equation is in the stem.
    'Q11(vii)': {'picture': False, 'topic': P + '8-5'},
    'Q11(viii)': {'picture': False, 'topic': P + '8-5'},
    'Q11(ix)': {'picture': False, 'topic': P + '8-5'},
    'Q11(x)': {'rows': [('any', [0], 1, [9], {'sep': '/'})], 'picture': False, 'topic': P + '8-5'},

    # ---------------------------------------------------------------- Q12 --
    # The mole ("2×3": four wordings side by side, "//" between them, a route each) and the letter's "Describe the
    # appearance of (i) magnesium," ("6"): a first run of romans the census holds in the letter's text, carded at the
    # letter.
    'Q12(a)': {'split': [
        {'stem': ['The mole is an SI unit.'], 'question': 'Define the mole of a substance.',
         'rows': [('pt', 0, 3, {'piece': 1, 'route': 'A'}), ('pt', 1, 3, {'piece': 1, 'route': 'A'}),
                  ('pt', 0, 3, {'piece': 2, 'route': 'B'}), ('pt', 1, 3, {'piece': 2, 'route': 'B'}),
                  ('pt', 0, 3, {'piece': 3, 'route': 'C'}), ('pt', 1, 3, {'piece': 3, 'route': 'C'}),
                  ('pt', 0, 3, {'piece': 4, 'route': 'D'}), ('pt', 1, 3, {'piece': 4, 'route': 'D'})],
         'note': 'The scheme prints four wordings side by side, "//" between them, each half "…3", and adds "[amount of '
                 'a (chemical or substance) ..5]".'},
        {'stem': [_MGBR], 'question': 'Describe the appearance of (i) magnesium,', 'rows': [('pt', 2, 6)]}],
        'picture': False, 'topic': P + '8-5'},
    # The first run's (ii) ("6") and the use ("3", a list), both the letter's; then the second run's (ii) ("2×3"), the
    # leaf, after "If 48 g ..., calculate:" with the data printed after it.
    'Q12(a)(ii)': {'split': [
        {'stem': [_MGBR, 'Describe the appearance of'], 'question': 'bromine, at room temperature.',
         'rows': [('pt', 0, 6)], 'at': 'Q12(a)'},
        {'stem': [], 'question': 'Give one use of magnesium.', 'rows': [('any', [1], 1, [3], {'sep': ','})],
         'at': 'Q12(a)'},
        {'stem': [_MGBR, _DATA12, _CALC12], 'question': 'the mass of magnesium bromide produced.',
         'rows': [('pt', 2, 3), ('pt', 3, 3)]}],
        'picture': False, 'topic': P + '8-5'},
    'Q12(a)(i)': {'stem': [_MGBR, _DATA12, _CALC12], 'question': 'the number of moles of magnesium used',
                  'picture': False, 'topic': P + '8-5'},
    # The scheme reprints the six asks without their romans, each with its own tariff ("3", "6", "6", "6", "2×3", "6"):
    # a card each at the roman the paper prints. Figure 17 is shown as a crop on the asks that name solid A.
    'Q12(b)': {'split': [
        {'stem': [_H2O2], 'question': 'What is the molecular formula for hydrogen peroxide?', 'rows': [('pt', 0, 3)],
         'roman': 'i'},
        {'stem': [_H2O2], 'question': 'Describe the appearance of hydrogen peroxide at room temperature.',
         'rows': [('pt', 1, 6)], 'roman': 'ii'},
        {'stem': [_H2O2], 'question': 'Identify solid A.', 'rows': [('pt', 2, 6)], 'roman': 'iii', 'qfigure': _FIG17},
        {'stem': [_H2O2], 'question': 'What is the purpose of solid A?', 'rows': [('pt', 3, 6)], 'roman': 'iv',
         'qfigure': _FIG17},
        {'stem': [_H2O2], 'question': 'Describe a test for oxygen.', 'rows': [('pt', 4, 3), ('pt', 5, 3)],
         'roman': 'v'},
        {'stem': [_H2O2], 'question': 'Give one commercial use for oxygen.', 'rows': [('pt', 6, 6)], 'roman': 'vi'}],
        'picture': False, 'topic': P + '8-5'},
    # Three asks, each its own tariff ("6"; "6, 3": the drawing's two criteria, "first correct…6, second correct..3",
    # the scheme's drawings shown; "6×3": six table entries, each lifted with its printed row/column headers).
    'Q12(c)': {'split': [
        {'stem': [_SHAPE], 'question': 'What is meant by a ‘lone pair of electrons’?', 'rows': [('pt', 0, 6)]},
        {'stem': [], 'question': 'Sketch a diagram to show the arrangement of bonding pairs and lone pairs in a '
                                 'molecule of water (H2O).',
         'rows': [('any', [1, 2], 2, [6, 3])],
         'note': 'The scheme prices the drawing "first correct…6, second correct..3"; its two drawings are shown below.',
         'solution': {'page': 20, 'rect': (70, 166, 470, 306),
                      'alt': 'The marking scheme\'s two drawings of a water molecule. Left: O joined by a line to an H '
                             'below it on each side, with two pairs of dots above the O. Right: a large circle marked O '
                             'overlapping two smaller circles marked H; a cross and a dot sit in each overlap, and two '
                             'pairs of crosses sit on the upper edge of the large circle.'}},
        {'stem': [_SHAPE], 'question': 'Copy and complete the following table:',
         'rows': [('cells', 20, [(99, 578, 126, 595), (176, 547, 261, 575), (212, 578, 225, 595)], 3),
                  ('cells', 20, [(99, 578, 126, 595), (401, 547, 463, 575), (399, 578, 464, 620)], 3),
                  ('cells', 20, [(99, 623, 126, 640), (299, 547, 365, 575), (325, 623, 339, 640)], 3),
                  ('cells', 20, [(99, 623, 126, 640), (401, 547, 463, 575), (399, 623, 454, 640)], 3),
                  ('cells', 20, [(99, 644, 131, 660), (176, 547, 261, 575), (212, 644, 225, 660)], 3),
                  ('cells', 20, [(99, 644, 131, 660), (299, 547, 365, 575), (325, 644, 339, 660)], 3)],
         'qfigure': _TABLE12C,
         'solution': {'page': 20, 'rect': (85, 540, 545, 688),
                      'alt': 'The marking scheme\'s table completed. NH3: number of bonding pairs 3, shape pyramidal or '
                             'distorted tetrahedral. CH4: number of lone pairs 0, shape tetrahedral. BeH2: number of '
                             'bonding pairs 2, number of lone pairs 0. Each correct answer…3.'}}],
        'picture': False, 'topic': P + '8-1'},
}

# Codex final source-formula review — 14 December 2026.
def _region(page,boxes,marks,**opts):return ('region',page,boxes,marks,opts)
LEDGER['Q2(ii)']['split'][2]['rows'][-1]=_region(6,[(44,399,502,433),(44,432,201,448)],3,note='[trolley on a slope with timer max …15]')
_g=LEDGER['Q3']['split'][3]
_g['rows']=[_region(7,[(43,500,96,534)],6),('any',[{'page':7,'region':[b],'glyphs':GLYPHS} for b in [(43,536,104,569),(43,584,109,617)]],1,[3]),('pt',17,3,{'note':5})]
# Each separately priced angle shows only its own answer label on the shared geometry.
LEDGER['Q3']['split'][1]['solution']['holes']=[(411,465.8,416.8,472.6)]
LEDGER['Q3']['split'][1]['solution']['alt']='The marking scheme marks the angle of incidence i between the incoming ray and the normal above the glass block.'
LEDGER['Q3']['split'][2]['solution']['holes']=[(399,425,405,437)]
LEDGER['Q3']['split'][2]['solution']['alt']='The marking scheme marks the angle of refraction r between the refracted ray and the normal inside the glass block.'
# Two published Brownian-motion setups, with the apparatus and method for each.
_g=LEDGER['Q4(b)']['split'][2]
_g['rows']=[('any',[{'page':9,'region':[b]} for b in [(128,561,184,576),(185,561,237,576),(238,561,262,576)]],2,[3,3],{'route':'smoke'}),('pt',[10,11],3,{'piece':1,'route':'smoke'}),('crit',13,3,{'route':'smoke'}),('any',[{'page':9,'region':[b]} for b in [(271,561,327,576),(328,561,389,576),(390,561,417,576)]],2,[3,3],{'route':'pollen'}),('pt',[10,11],3,{'piece':2,'route':'pollen'}),('crit',13,3,{'route':'pollen'})]
LEDGER['Q6(c)']['split'][2]['rows'][0]=_region(12,[(42,324,168,356)],3,unit='Q6(c)(i)')
LEDGER['Q9(a)']['split'][2]['rows']=[_region(16,[(71,226,155,248)],6),_region(16,[(71,247,153,271)],6,note='[reversed …6]')]
LEDGER['Q9(b)']['split'][1]['rows']=[_region(16,[(71,527,188,543)],3,route='whole coefficients',note='The scheme prices correct reactants and products …3.'),_region(16,[(190,527,315,543)],3,route='fractional coefficients',note='The scheme prices correct reactants and products …3.'),('crit',6,3)]
LEDGER['Q10(vii)']['rows'][0]=_region(17,[(72,619,187,648)],3)

LEDGER['Q2(ii)']['split'][3]['stem']=[_EXPT.removeprefix('Describe ')]

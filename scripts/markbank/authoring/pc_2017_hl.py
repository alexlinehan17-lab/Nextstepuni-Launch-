"""Physics and Chemistry 2017 Higher Level: the units the scheme's cells do not settle on their own.

Read against the scheme (2017-hl.pdf, 36 pages, marking pages 6 to 33 in the file) and the paper (12 pages), each
region rendered and looked at on 11 December 2026. Every row is a line, or a piece of a line, the scheme prints; every
mark is the scheme's cell. This is an older ("era A") scheme: the reprint is bold with the ask's tariff at the right
margin, and each answer line is priced at its end ("…3").

One card per ask the scheme prices with its own tariff (the ruling of 10 Dec 2026): the letters that print several
asks, each with its own tariff, are split ('split'), an ask that only points back ("Justify your choice.", "Give a
reason for your answer.", "Explain your answer.") staying with the ask it explains (ruling of 11 Dec (1)). Romans
printed inside one sentence are a card each where each carries its own tariff or one item of "N×M" (ruling of 11 Dec
(2)); asks printed after them in a letter the census holds whole are the letter's ('at').

"""
# The scheme's subset Cambria Math font maps letters wrongly (each glyph id cropped at 150 dpi and looked at, 11 Dec
# 2026): "Kr" and "Rb" in Q6(c)'s nuclear equation read "KK" and "RR" (1870, 1854); "mv − mu" in Q2(a) read
# "mm − mm" (3049, 3048); "F = ma" in Q2(b)(iv) read "F = mm" (1853); "F = GMm/d²" in Q6(a) read "GGG" and "= mg"
# read "= mm" (3014 is the M, 3040 the m, 1859 the g); "4πε" in Q6(d) read "4ππ" (3106); "He" in Q1(n)'s equation read
# "HH" (1805); and glyph 19, a speck 0.5 pt wide set after "× 7 =" in Q10(e)(vi)'s last line (p27), prints nothing
# there but reads "P" ("= P0.3 – 0.32 (g)"; its only other use is on the cover page).
GLYPHS = {'CambriaMath': {1870: '𝑟', 1854: '𝑏', 3049: '𝑣', 3048: '𝑢', 1853: '𝑎', 3014: '𝑀', 3040: '𝑚', 1859: '𝑔', 3106: '𝜀',
                          1805: '𝐞', 19: ''}}

_P = 'physics-and-chemistry-'

_UNDERLINE = 'The paper\'s sentence for {}, with the {} underlined.'

# Figure 1, the distance-time graph (paper page 2).
_FIG1 = {'page': 2, 'rect': (354, 134, 567, 285),
         'alt': 'Figure 1: a graph of distance (m), 0 to 200, against time (minutes), 0 to 10. A straight line rises '
                'from O at the origin to A at 2 minutes and 200 m, runs level to B at 6 minutes, then falls in a '
                'straight line to C at 10 minutes and 0 m.'}
_FIG1_LABELS = [('O', 'the start of the line, at the origin'),
                ('A', 'the top of the first rising stretch, at 2 minutes'),
                ('B', 'the end of the level stretch, at 6 minutes'),
                ('C', 'the end of the falling stretch, at 10 minutes')]

# Figure 14, the pipette and its filler (paper page 9).
_FIG14 = {'page': 9, 'rect': (395, 280, 552, 630),
          'alt': 'Figure 14: a long, narrow glass tube with a bulb near its top, labelled X; beside it a round rubber '
                 'bulb with three valves, labelled Y.'}

# Figure 15, the electrolysis of molten lithium chloride (paper page 10).
_FIG15 = {'page': 10, 'rect': (405, 155, 572, 436),
          'alt': 'Figure 15: two rods dipping into a dish of molten LiCl heated by a Bunsen burner, wired through a '
                 'bulb to a battery above; the rod on the left is labelled X and the rod on the right Y.'}
_FIG15_LABELS = [('X', 'the rod on the left, dipping into the molten LiCl'),
                 ('Y', 'the rod on the right, dipping into the molten LiCl')]

# Figure 16, the reaction scheme every part of Q11 works from (paper page 10).
_FIG16 = {'page': 10, 'rect': (85, 488, 530, 572),
          'alt': 'Figure 16: a reaction scheme of four boxes in a row, each lettered below. Box A holds CH2=CH2 and box '
                 'B CH3CH2OH; an arrow labelled X runs from A to B and an arrow labelled W from B back to A. An arrow '
                 'labelled Y runs from B to box C, CH3CHO, and an arrow labelled Z from C to box D, CH3COOH.'}
_FIG16_LABELS = [('A', 'the first box, holding CH2=CH2'),
                 ('B', 'the second box, holding CH3CH2OH'),
                 ('C', 'the third box, holding CH3CHO'),
                 ('D', 'the last box, holding CH3COOH'),
                 ('W', 'the arrow from the CH3CH2OH box back to the CH2=CH2 box'),
                 ('X', 'the arrow from the CH2=CH2 box to the CH3CH2OH box'),
                 ('Y', 'the arrow from the CH3CH2OH box to the CH3CHO box'),
                 ('Z', 'the arrow from the CH3CHO box to the CH3COOH box')]


def _fig(base, labels, *asked):
    return dict(base, labels=[(a, b, a in asked) for a, b in labels])


# The statements the cards of a split need, lifted from the paper.
_Q6A = ['Identify the attractive force that a mass in the Universe exerts on every other mass.']
_Q6B = ['Monochromatic light of wavelength 375 nm was used to demonstrate the photoelectric effect.']
_Q6D = ['F is the electrostatic force between two particles, each carrying a positive charge of 4 μC when their '
        'centres are 6 cm apart in air.']
_Q7A = ['A tripositive ion, M³⁺, has 10 electrons and 14 neutrons.']
_Q8C = ['The table below shows the electronegativity value and the atomic radius for each of the elements in the '
        'second period of the Periodic Table, excluding neon.']
_Q9 = ['Propanoic acid (C₂H₅COOH) is a weak acid and it is monoprotic. It has antibacterial and antifungal properties '
       'and can be used as a food preservative. A solution of propanoic acid was titrated against 25.0 cm³ portions of a '
       'standard solution of 0.10 M sodium hydroxide (NaOH) using a suitable indicator. The balanced equation for the '
       'reaction is: C₂H₅COOH + NaOH → C₂H₅COONa + H₂O']
_Q9C = ['The equipment in Figure 14 is used to deliver 25.0 cm³ of the NaOH solution into a titration flask.']
_Q12A = ['A coal contains 2.5% sulfur by mass. When the coal is burned at a power plant the sulfur in it is converted to '
         'gaseous sulfur dioxide. Scrubbers in the power plant chimneys act as filters, continuously removing this sulfur '
         'dioxide from emission gases by reaction with calcium carbonate. These reactions are described by the following '
         'balanced equations. S ₍ₛ₎ + O2 (g₎ → SO2 (g₎ CaCO3 (ₛ₎ + SO2 (g₎ → CaSO3 (ₛ₎ + CO2 (g₎']
_Q12A2 = ['What mass of sulfur is in 5.12 × 10⁶ kg of this coal, burned in one day at the power plant?']
# Q12(d)'s three heats of formation, shown as the paper prints them: lifted as words, the first equation loses its
# "½" (a lift that opens on a fraction drops it, reported), which unbalances it.
_Q12D_DATA = {'page': 11, 'rect': (105, 633, 470, 696),
              'alt': 'The paper\'s three heats of formation for Q12(d): ½H2(g) + ½Cl2(g) → HCl(g), ΔH = –92.3 kJ mol⁻¹; '
                     'C(s) + 2H2(g) → CH4(g), ΔH = –74.6 kJ mol⁻¹; C(s) + 1½H2(g) + ½Cl2(g) → CH3Cl(g), ΔH = –81.9 '
                     'kJ mol⁻¹.'}
_Q12D_ASK = ('Use the heats of formation above to calculate ΔH for the substitution reaction of methane with chlorine '
             'according to the following equation. CH4 (g₎ + Cl2 (g₎ → CH3Cl (g) + HCl (g)')

LEDGER = {
    # ---------------------------------------------------------------- Q1
    # The principle in three wordings, each half "…3": the first halves side by side ("//") on one line, the second
    # halves on the next; each pair a route.
    'Q1(a)': {'rows': [('pt', 0, 3, {'piece': 1, 'route': 'A', 'note': 0}), ('pt', 3, 3, {'piece': 1, 'route': 'A'}),
                       ('pt', 1, 3, {'piece': 1, 'route': 'B', 'note': 0}), ('pt', 4, 3, {'piece': 1, 'route': 'B'}),
                       ('pt', 2, 3, {'route': 'C', 'note': 0}), ('pt', 5, 3, {'route': 'C'})]},
    # "Define work.": work, not speed.
    'Q1(b)': {'topic': _P + '0-8'},
    # (i) names the graph's lettered points; (ii) is read from the graph, its "this speed" the one (i) asks about.
    'Q1(c)(i)': {'picture': False, 'qfigure': _fig(_FIG1, _FIG1_LABELS, 'O', 'A', 'B', 'C')},
    'Q1(c)(ii)': {'picture': False, 'qfigure': _fig(_FIG1, _FIG1_LABELS),
                  'stem': ['Figure 1 is a graph of the motion of an animal on a straight, horizontal path.',
                           'Between which two points of O, A, B and C on the graph is the animal moving at uniform '
                           'speed towards the starting point?']},
    # The underline is lost in the text; Figure 2 is a scan photograph the ask does not need.
    'Q1(f)': {'picture': False,
              'qfigure': {'page': 2, 'rect': (108, 347, 408, 393),
                          'alt': _UNDERLINE.format('Q1(f)', 'words "longitudinal waves"')}},
    # Dispersion, not the prism's total internal reflection.
    'Q1(e)': {'topic': _P + '5-7'},
    # The name of the property ("3") and the property used ("3"): a card each.
    'Q1(g)': {'split': 'asks', 'groups': [{'topic': _P + '1-1'}, {}]},
    # Neither the thermometer calculation nor the fuse needs a figure (Figure 2 and 3 are beside them).
    'Q1(h)': {'picture': False},
    'Q1(k)': {'picture': False},
    # A drawing: the scheme's two lines are what it marks on it, and it draws the completed figure.
    'Q1(l)': {'rows': [('crit', 0, 3), ('crit', 1, 3)], 'picture': False,
              'qfigure': {'page': 2, 'rect': (395, 562, 535, 650),
                          'alt': 'Figure 3: a coil of wire, a solenoid, in a circuit with a cell and an open switch.'},
              'solution': {'page': 7, 'rect': (312, 396, 545, 500),
                           'alt': 'The marking scheme\'s "Figure 3 completed": the solenoid with field lines drawn '
                                  'through it and looping round from one end to the other outside it, arrows on '
                                  'the lines.'}},
    # The reaction is set in nuclide notation the text layer cannot hold: the paper's line is shown.
    'Q1(n)': {'picture': False,
              'qfigure': {'page': 2, 'rect': (215, 690, 410, 706),
                          'alt': 'The paper\'s reaction for Q1(n): hydrogen-2 (mass number 2, atomic number 1) plus '
                                 'hydrogen-3 (mass number 3, atomic number 1) gives helium-4 (mass number 4, atomic '
                                 'number 2) plus a neutron (mass number 1, atomic number 0) plus energy.'}},
    # Mass lost as energy released, not motion.
    'Q1(o)': {'topic': _P + '7-7'},

    # ---------------------------------------------------------------- Q2
    # The law ("2×3") and the unit ("2×3"), a card each (the paper's "(12)" is after both).
    'Q2(a)': {'split': 'asks'},
    # The scheme completes the table and draws the graph; its lines are what it marks.
    'Q2(b)(ii)': {'rows': [('crit', 0, 3, {'note': 0}), ('crit', 1, 3), ('crit', 2, 3), ('crit', 3, 3),
                           ('crit', 4, 3, {'note': 1})],
                  'note': 'The scheme gives at most 12 marks if graph paper is not used.',
                  'solution': {'page': 8, 'rect': (78, 424, 508, 730),
                               'alt': 'The marking scheme\'s completed table, 1/m (kg⁻¹) 0.25, 0.29, 0.33, 0.4, 0.5 '
                                      'and 0.67 under the masses 4.0 to 1.5 kg, and its graph of a (m s⁻²), 0 to '
                                      '2.5, against 1/m (kg⁻¹), 0 to 0.8: six points on a straight line rising from '
                                      'about 0.75 at 0.25 to 2.0 at 0.67.'}},

    # Figure 4 is a photograph of a drone that no calculation needs.
    'Q2(c)(i)': {'picture': False},
    'Q2(c)(ii)': {'picture': False},
    'Q2(c)(iii)': {'picture': False},

    # ---------------------------------------------------------------- Q3
    # Two experiments, "or" between, each "any four …4×3": a route each, its options one per line.
    'Q3(b)': {'rows': [('any', [0, 1, 2, 3, 4, 5], 4, [3, 3, 3, 3], {'sep': '/', 'route': 'A'}),
                       ('any', [8, 9, 10, 11, 12], 4, [3, 3, 3, 3], {'sep': '/', 'route': 'B'})],
              'note': 'The scheme prices either of two experiments "any four …4×3"; marks may be awarded for '
                      'information given in the diagram.', 'picture': False},
    # Images in mirrors, not alternating current.
    'Q3(c)': {'topic': _P + '5-1'},
    # The ray diagram ("3×3", drawn in the scheme) and the two properties ("any two …2×3"): a card each.
    'Q3(e)': {'split': [
        {'question': 'Draw a ray diagram to show image formation in a convex mirror.',
         'rows': [('crit', 0, 3), ('crit', 1, 3), ('crit', 2, 3)],
         'solution': {'page': 10, 'rect': (160, 538, 432, 672),
                      'alt': 'The marking scheme\'s ray diagram: an upright object arrow in front of a convex mirror; '
                             'two rays from its tip strike the mirror and reflect outwards, and dashed lines traced '
                             'back from them meet behind the mirror at a smaller upright image, labelled image.'}},
        {'question': 'Give two properties of the virtual images formed in a convex mirror.',
         'rows': [('any', [3], 2, [3, 3], {'sep': '/'})]}],
        'picture': False},
    # (i) to (iv) are printed inside two sentences, each with its own tariff: a card each (ruling of 11 Dec (2)); the
    # census holds Q3(f) whole, so the convex mirror and its reason ("3", "3"), printed after (iv), are the letter's.
    # (The mirrors are filed under mirrors, not lenses.)
    'Q3(f)(i)': {'picture': True, 'topic': _P + '5-1'},
    'Q3(f)(ii)': {'picture': True, 'topic': _P + '5-1'},
    'Q3(f)(iii)': {'picture': True, 'topic': _P + '5-1'},
    'Q3(f)(iv)': {'topic': _P + '5-1', 'split': [
        {'stem': ['The table below refers to two spherical mirrors A and B.', 'Calculate'],
         'question': 'the focal length of mirror B.',
         'rows': [('pt', 0, 3, {'note': 0}), ('pt', 1, 3, {'note': 1})], 'roman': 'iv'},
        {'stem': ['The table below refers to two spherical mirrors A and B.'],
         'question': 'Which of the two mirrors is a convex mirror? Give a reason for your answer.',
         'rows': [('pt', 2, 3), ('pt', [3, 4], 3)], 'at': 'Q3(f)'}],
        'picture': True},

    # ---------------------------------------------------------------- Q4
    # How the graph verifies the law ("3") and the value of k ("2×3"): a card each.
    'Q4(a)(v)': {'split': 'asks'},
    # Brownian movement ("3×3") and the evidence it gives ("3"): a card each; the second's "it" is the first's.
    'Q4(b)(i)': {'split': 'asks', 'groups': [{}, {'stem': ['Describe Brownian movement.']}]},
    # The term ("3") and two assumptions ("2×3"): a card each; the assumptions are those the first ask names.
    'Q4(b)(ii)': {'split': 'asks',
                  'groups': [{}, {'stem': ['What term is used to describe a gas that obeys all the assumptions of the '
                                           'kinetic theory of gases at all temperatures and pressures?'],
                                  'topic': _P + '1-3'}]},
    # The two calculations ("3×3", "3"), a card each; the second is worked at the first's temperature.
    'Q4(c)': {'split': 'asks', 'picture': False, 'topic': _P + '1-3',
              'groups': [{}, {'stem': ['Calculate the number of moles of helium gas in a large foil balloon inflated '
                                       'to a volume of 0.072 m³ at a pressure of 1.05 × 10⁵ Pa and at room temperature '
                                       'of 20 °C.', 'Helium gas escaped from the foil balloon over time.']}]},

    # ---------------------------------------------------------------- Q5
    # Ohm's law in three wordings, each half "…3": each pair a route.
    'Q5(a)(ii)': {'rows': [('pt', [0, 1], 3, {'piece': 1, 'route': 'A'}), ('pt', 2, 3, {'piece': 1, 'route': 'A',
                                                                                         'note': 0}),
                           ('pt', [0, 1], 3, {'piece': 2, 'route': 'B'}), ('pt', 2, 3, {'piece': 2, 'route': 'B',
                                                                                         'note': 0}),
                           ('pt', [0, 1], 3, {'piece': 3, 'route': 'C'}), ('pt', 2, 3, {'piece': 3, 'route': 'C',
                                                                                         'note': 0})]},
    # The effects of a current, and a.c. or d.c. (the list is in the words; no figure).
    'Q5(a)(iii)': {'topic': _P + '6-12'},
    'Q5(a)(iv)': {'topic': _P + '6-17', 'picture': False},
    # The heater's power and heat: the heating effect, not the electric field.
    'Q5(b)(ii)': {'topic': _P + '6-12'},
    'Q5(b)(iii)': {'topic': _P + '6-12'},
    # The force on a current in a magnetic field (the galvanometer's principle).
    'Q5(c)(i)': {'topic': _P + '6-15'},
    # The scheme reprints "State the principle being demonstrated."; the paper prints "demonstrated".
    'Q5(c)(ii)': {'question': 'State the principle demonstrated.', 'topic': _P + '6-15'},

    # ---------------------------------------------------------------- Q6
    # The force ("3"), its equation ("6") and weight as an example ("2×3", or the equation "…6", "or" between): a card
    # each (the paper's "(15)" is after all three).
    'Q6(a)': {'split': [
        {'question': _Q6A[0], 'rows': [('pt', 0, 3, {'note': 0})]},
        {'stem': _Q6A, 'question': 'Write an equation for the size of this force in terms of the two masses and the '
                                   'distance between them.',
         'rows': [('pt', 1, 6, {'note': 1})], 'topic': _P + '0-4',
         'note': 'The scheme also allows 3 marks for the relationship between g and G; its lines are shown below.',
         'solution': {'page': 16, 'rect': (52, 176.5, 545, 242),
                      'alt': 'The marking scheme\'s equation, F = GMm/d², …6, with its notes: [square omitted …(−3)]'
                             '[sum instead of product …(−3)] and [accept relationship between g and G / g = GM/d² '
                             'for …(3)].'}},
        {'stem': _Q6A, 'question': 'Explain how weight at the surface of the Earth is a specific example of this force.',
         'rows': [('pt', 2, 3, {'route': 'A'}), ('pt', 3, 3, {'route': 'A'}), ('pt', 5, 6, {'route': 'B'})]}],
        'picture': False},
    # Figure 8 is a photograph of the telescope that no calculation needs.
    'Q6(a)(i)': {'picture': False, 'topic': _P + '0-4'},
    'Q6(a)(ii)': {'picture': False, 'topic': _P + '0-4'},
    'Q6(a)(iii)': {'picture': False},
    # "What is (i) a photon, (ii) the photoelectric effect? (9)", the experiment "(12)", then "Calculate (iii) the
    # frequency, (iv) the energy of a photon, of this light. (12)": each roman its own tariff, a card each; the census
    # holds Q6(b) whole, so the experiment is the letter's.
    'Q6(b)': {'split': [{'question': 'What is (i) a photon,', 'rows': [('pt', 0, 3, {'note': 0})], 'roman': 'i'}]},
    'Q6(b)(ii)': {'split': [
        {'stem': ['What is'], 'question': 'the photoelectric effect?', 'rows': [('pt', 0, 3), ('pt', 1, 3)],
         'roman': 'ii'},
        {'question': 'Describe an experiment to demonstrate the photoelectric effect.',
         'rows': [('pt', 2, 3), ('pt', 3, 3), ('pt', 4, 3), ('pt', [5, 6], 3, {'note': 0})], 'at': 'Q6(b)'},
        {'stem': _Q6B, 'question': 'Calculate (iii) the frequency,', 'rows': [('pt', 7, 3), ('pt', 8, 3, {'note': 1})],
         'roman': 'iii'}]},
    'Q6(b)(iv)': {'stem': _Q6B + ['Calculate']},
    # The nuclear equation is set in nuclide notation: the scheme's line is shown on its card.
    # Figure 9, the electroscope, is the last card's alone.
    'Q6(c)': {'groups': [{'picture': False}, {'picture': False}, {'picture': False, 'solution': {
        'page': 18, 'rect': (52, 194, 170, 214),
        'alt': 'The marking scheme\'s equation: krypton-85 (mass number 85, atomic number 36) gives rubidium-85 (mass '
               'number 85, atomic number 37) plus an electron (mass number 0, atomic number −1).'}},
        {'picture': False}, {'picture': False}, {}]},
    # Coulomb's law ("6,3 or 9"), the force at 3 cm ("3"), the field ("2×3", drawn in the scheme), the capacitor
    # ("3"), two factors ("any two …2×3") and the charge ("2×3"): a card each. The particles' statement is the stem of
    # the two asks about them only.
    'Q6(d)': {'split': [
        {'question': 'State Coulomb’s law of force between electrical charges.',
         'rows': [('pt', 0, 6, {'route': 'A'}), ('pt', 1, 3, {'route': 'A'}), ('pt', 3, 9, {'route': 'B', 'note': 0})],
         'topic': _P + '6-4'},
        {'stem': _Q6D, 'question': 'What is the electrostatic force, in terms of F, when the distance between them is '
                                   '3 cm?', 'rows': [('pt', 4, 3)], 'topic': _P + '6-4'},
        {'stem': _Q6D, 'question': 'Draw a diagram to show the electrical field around these two positive charges.',
         'rows': [('crit', 5, 3), ('crit', 6, 3)], 'topic': _P + '6-5',
         'solution': {'page': 19, 'rect': (279, 290, 428, 374),
                      'alt': 'The marking scheme\'s field diagram: two positive charges side by side, field lines '
                             'running out from each and curving away from the other, none crossing the space '
                             'between them, arrows pointing outwards.'}},
        {'question': 'What is a capacitor?', 'rows': [('pt', 7, 3, {'note': 1})]},
        {'question': 'State two factors on which the capacitance of a parallel‐plate capacitor depends.',
         'rows': [('any', [[8, 9]], 2, [3, 3], {'sep': '/'})]},
        {'question': 'What charge is transferred when a 4 μF parallel‐plate capacitor is connected to a 9 V battery?',
         'rows': [('pt', 11, 3), ('pt', 12, 3, {'note': 2})]}],
        'picture': False},

    # ---------------------------------------------------------------- Q7
    # (i) and (ii), printed inside one sentence, "3" each: a card per roman (ruling of 11 Dec (2)).
    'Q7(a)': {'split': [
        {'stem': _Q7A, 'question': 'What is (i) the atomic number,', 'rows': [('pt', 0, 3)], 'roman': 'i'},
        {'stem': _Q7A + ['What is'], 'question': 'the identity, of element M?',
         'rows': [('pt', 0, 3, {'unit': 'Q7(a)(ii)'})], 'roman': 'ii', 'topic': _P + '8-0'}]},
    # Solubility by polarity, and valency: bonding.
    'Q7(e)': {'topic': _P + '8-1'},
    'Q7(f)(ii)': {'topic': _P + '8-1'},
    # The species are in the words (Figure 11, beside (k), is not needed). "2×3", the romans printed inside one
    # sentence, each answer line its own "...3": a card per roman (ruling of 11 Dec (2)).
    'Q7(h)': {'picture': False, 'split': [
        {'question': 'What is the conjugate base of each of the following species: (i) H₃O⁺,', 'rows': [('pt', 0, 3)],
         'roman': 'i'},
        {'stem': ['What is the conjugate base of each of the following species:'], 'question': 'HCO₃⁻?',
         'rows': [('pt', 1, 3, {'note': 0})], 'roman': 'ii', 'topic': _P + '8-2'}]},
    # Figure 11 is a photograph of a hip joint that the calculation does not need.
    'Q7(k)': {'picture': False},
    # (i): the scheme circles the group on its drawing of vanillin and prints no words. Both romans need Figure 12.
    'Q7(n)(i)': {'rows': [('ask', 3, {'note': 'The scheme circles the carbonyl group on its drawing, shown below.'})],
                 'picture': False, 'topic': _P + '8-4',
                 'qfigure': {'page': 7, 'rect': (398, 623.7, 562, 725),
                             'alt': 'Figure 12: the structure of vanillin. A benzene ring with an O–CH3 group on one '
                                    'corner, an OH group on the corner below it, and on a third corner a carbon '
                                    'double-bonded to O and bonded to H.'},
                 'solution': {'page': 21, 'rect': (318, 445, 502, 546),
                              'alt': 'The marking scheme\'s drawing of vanillin with a circle drawn round the C=O '
                                     'carbon and its double-bonded oxygen, with the H on that carbon.'}},
    'Q7(n)(ii)': {'picture': False, 'topic': _P + '8-4',
                  'qfigure': {'page': 7, 'rect': (398, 623.7, 562, 725),
                              'alt': 'Figure 12: the structure of vanillin. A benzene ring with an O–CH3 group on '
                                     'one corner, an OH group on the corner below it, and on a third corner a carbon '
                                     'double-bonded to O and bonded to H.'}},
    # The equation, then "formulae …3" and "balanced …3": the marks are for the formulae and the balancing of the
    # scheme's equation, shown below.
    'Q7(o)': {'rows': [('crit', 1, 3), ('crit', 2, 3)],
              'solution': {'page': 21, 'rect': (52, 563, 540, 605),
                           'alt': 'The marking scheme\'s lines: C6H6 + 7½O2 → 6CO2 + 3H2O / 2C6H6 + 15O2 → 12CO2 + '
                                  '6H2O, then "formulae …3" and "balanced …3".'}},

    # ---------------------------------------------------------------- Q8
    # The definition ("2×3"), then (i) and (ii) inside one sentence, "2×3", each answer "…3": a card each.
    'Q8(b)': {'split': [
        {'question': 'Define electronegativity.', 'rows': [('pt', 0, 3), ('pt', 1, 3, {'note': 0})]},
        {'question': 'Use electronegativity values to predict the type of bonding you would expect to find in (i) CaO,',
         'rows': [('pt', 2, 3, {'note': 2})], 'roman': 'i'},
        {'stem': ['Use electronegativity values to predict the type of bonding you would expect to find in'],
         'question': 'HBr.', 'rows': [('pt', 3, 3, {'note': 1})], 'roman': 'ii',
         'note': 'The scheme allows 3 marks for two correct electronegativity differences given with no conclusion or '
                 'an incorrect one.'}]},
    # The graph ("3×3", drawn in the scheme), the radius ("2×3"), "Explain (i) how, and (ii) why, electronegativity
    # values across the second period are influenced by atomic radius." ("2×3", each answer "…3") and the alkali metals
    # ("3"): a card each. (i) and (ii) stay one card on their "2×3": the words they share are printed after (ii) and
    # do not open on a joining word, so (i)'s card would ask only "Explain how," (reported).
    'Q8(c)': {'split': [
        {'stem': _Q8C, 'question': 'Draw a graph to show the relationship between electronegativity value and atomic number (Z) for '
                     'elements 3 to 9.',
         'rows': [('crit', 0, 3), ('crit', 1, 3), ('crit', 2, 3, {'note': 0})],
         'solution': {'page': 23, 'rect': (133, 250, 440, 493),
                      'alt': 'The marking scheme\'s graph of electronegativity, 0 to 4.5, against atomic number, 0 to '
                             '10: seven points from about 1.0 at 3 to 4.0 at 9, joined by straight lines rising '
                             'steadily.'}},
        {'stem': _Q8C, 'question': 'Why is there a decrease in atomic radius from element 3 to element 9?',
         'rows': [('pt', 3, 3), ('pt', 4, 3)]},
        # "2×3" over (i) and (ii), printed inside one sentence, one "...3" line each: a card per roman (ruling of 11 Dec
        # (2)).
        {'stem': _Q8C, 'question': 'Explain (i) how,', 'rows': [('pt', [5, 6], 3)], 'roman': 'i'},
        {'stem': _Q8C + ['Explain'], 'question': 'why, electronegativity values across the second period are influenced '
                                                 'by atomic radius.', 'rows': [('pt', [7, 8], 3)], 'roman': 'ii'},
        {'stem': _Q8C, 'question': 'Why do the electronegativity values of the alkali metals decrease as their atomic numbers '
                     'increase?', 'rows': [('pt', 9, 3)]}]},

    # ---------------------------------------------------------------- Q9
    # "first correct….6, second correct…3, third correct …3)" over the three terms, one line each; the underlines
    # are lost in the text, so the paper's opening is shown.
    'Q9(a)': {'rows': [('any', [0, 1, 2], 3, [6, 3, 3])], 'picture': False,
              'qfigure': {'page': 9, 'rect': (80, 55, 545, 117),
                          'alt': _UNDERLINE.format('Question 9', 'words "weak acid", "monoprotic" and "standard '
                                                                 'solution"')}},
    # The symbol ("3") and a precaution ("3"): a card each; the symbol is Figure 13.
    'Q9(b)': {'split': 'asks', 'picture': False,
              'groups': [{'qfigure': {'page': 9, 'rect': (420, 135, 550, 264),
                                      'alt': 'Figure 13: a hazard symbol in a diamond: liquid dripping from two test '
                                             'tubes onto a bar and onto a hand, each marked as being eaten away.'}}, {}]},
    # X ("3"), the rinsing ("2×3") and the suction device ("3"): a card each. ("Name X." alone is too short a
    # question, so its card asks it with the sentence before it.)
    'Q9(c)': {'split': [
        {'question': _Q9C[0] + ' Name X.', 'rows': [('pt', 0, 3)],
         'qfigure': _fig(dict(_FIG14), [('X', 'the long narrow tube with a bulb near its top'),
                                        ('Y', 'the round rubber bulb with three valves')], 'X')},
        {'stem': _Q9 + _Q9C, 'question': 'Describe how X was rinsed before use.', 'rows': [('pt', 1, 3), ('pt', 2, 3)],
         'qfigure': _fig(dict(_FIG14), [('X', 'the long narrow tube with a bulb near its top'),
                                        ('Y', 'the round rubber bulb with three valves')], 'X')},
        {'stem': _Q9 + _Q9C, 'question': 'What is the advantage of attaching a suction device like Y to the top of X?',
         'rows': [('pt', 3, 3)],
         'qfigure': _fig(dict(_FIG14), [('X', 'the long narrow tube with a bulb near its top'),
                                        ('Y', 'the round rubber bulb with three valves')], 'X', 'Y')}],
        'picture': False},
    # The indicator ("3") with its justification ("3"), and the colour change ("2×3"): a card each.
    'Q9(d)': {'split': [
        {'question': 'Name a suitable indicator for this titration. Justify your choice.',
         'rows': [('pt', 0, 3), ('pt', 1, 3)]},
        {'question': 'State the colour change observed at the end point.',
         'rows': [('pt', 2, 3), ('pt', 3, 3, {'note': 0})]}]},
    # The definition ("3") and the calculation ("3×3"): a card each.
    'Q9(f)': {'split': 'asks'},

    # ---------------------------------------------------------------- Q10
    # The definition ("3") and the two reducing agents ("2×3"): a card each.
    'Q10(a)': {'split': 'asks', 'picture': False},
    # The order is one line priced "6" (no dots); the metals are in the words.
    'Q10(b)': {'rows': [('pt', 0, 6, {'note': 0})], 'picture': False, 'topic': _P + '8-3'},
    'Q10(c)': {'split': 'asks'},
    'Q10(d)': {'split': 'asks'},
    # (i) and (ii) name the electrodes X and Y of Figure 15.
    'Q10(e)(i)': {'picture': False, 'qfigure': _fig(_FIG15, _FIG15_LABELS, 'X', 'Y')},
    'Q10(e)(ii)': {'picture': False, 'qfigure': _fig(_FIG15, _FIG15_LABELS)},

    # ---------------------------------------------------------------- Q11
    'Q11(a)(i)': {'picture': False, 'qfigure': _fig(_FIG16, _FIG16_LABELS, 'A', 'B', 'C', 'D')},
    # The underlines are lost in the text: the paper's line is shown.
    'Q11(a)(ii)': {'picture': False,
                   'qfigure': {'page': 10, 'rect': (138, 590, 486, 608),
                               'alt': _UNDERLINE.format('Q11(a)(ii)', 'words "hydrocarbon" and "unsaturated"')}},
    'Q11(a)(iii)': {'picture': False, 'qfigure': _fig(_FIG16, _FIG16_LABELS, 'A')},
    'Q11(a)(iv)': {'picture': False, 'qfigure': _fig(_FIG16, _FIG16_LABELS, 'B')},
    'Q11(a)(v)': {'picture': False, 'qfigure': _fig(_FIG16, _FIG16_LABELS, 'C')},
    'Q11(b)(i)': {'picture': False, 'qfigure': _fig(_FIG16, _FIG16_LABELS, 'W', 'X', 'Y', 'Z')},
    'Q11(b)(ii)': {'picture': False, 'qfigure': _fig(_FIG16, _FIG16_LABELS, 'W', 'X', 'Y', 'Z'), 'topic': _P + '8-4'},
    # "any three …3×3" over four lines, each one option; the scheme draws the apparatus.
    'Q11(c)': {'rows': [('any', [0, 1, 2, 3], 3, [3, 3, 3])], 'picture': False, 'topic': _P + '8-4',
               'note': 'The scheme gives at most 3 marks if the diagram has no labels.',
               'qfigure': _fig(_FIG16, _FIG16_LABELS, 'A'),
               'solution': {'page': 29, 'rect': (135, 74, 545, 211),
                            'alt': 'The marking scheme\'s apparatus: a sloping test tube with ethanol held in glass '
                                   'wool at its closed end and Al2O3 in the middle, heated by a Bunsen burner; a '
                                   'delivery tube runs from it into a trough of water, where C2H4 collects in an '
                                   'upturned test tube.'}},
    # The two compounds ("…3" each) and the ester ("…3", its name or its structure, drawn in the scheme); the letters
    # 0 to 6 below line 2 are the drawing's atoms.
    'Q11(d)': {'rows': [('pt', 0, 3), ('pt', 1, 3), ('pt', 2, 3)], 'picture': False,
               'qfigure': _fig(_FIG16, _FIG16_LABELS),
               'solution': {'page': 29, 'rect': (296, 396, 468, 462),
                            'alt': 'The marking scheme\'s structure of the ester: a CH3 group bonded to a carbon that '
                                   'carries a double-bonded oxygen above and a single-bonded oxygen, which is bonded '
                                   'to a CH2 group and then a CH3 group.'}},

    # ---------------------------------------------------------------- Q12
    # The oxide ("2") and the problem ("2"): a card each.
    'Q12(a)(i)': {'split': 'asks', 'picture': False},
    # The four calculations ("3", "2×3", "3", "2×3"): a card each. (The scheme reprints "sulphur" where the paper
    # prints "sulfur", so the words are the paper's.) The sulfur of the first is the sulfur of the other three.
    'Q12(a)(ii)': {'split': [
        {'question': _Q12A2[0], 'rows': [('pt', 0, 3)]},
        {'stem': _Q12A + _Q12A2, 'question': 'How many moles of SO₂ are produced from this sulfur?',
         'rows': [('pt', 1, 3), ('pt', 2, 3, {'note': 0})]},
        {'stem': _Q12A + _Q12A2, 'question': 'What volume of oxygen gas reacts with this sulfur at s.t.p.?',
         'rows': [('pt', 3, 3, {'note': 1})]},
        {'stem': _Q12A + _Q12A2, 'question': 'What mass of CaSO₃ is produced per day by the scrubbers?',
         'rows': [('pt', 4, 3), ('pt', 5, 3, {'note': 2})]}],
        'picture': False},
    # The orbital ("2×3"), (i) silicon ("2×3"), (ii) phosphorus ("3"), the more stable one with its explanation ("3",
    # "2") and the species ("2"): a card each; the census holds Q12(b) whole.
    'Q12(b)': {'split': [
        {'question': 'Define an atomic orbital.', 'rows': [('pt', 0, 3), ('pt', 1, 3)]},
        {'question': 'Write the s, p electron configuration of (i) a silicon atom,', 'rows': [('pt', 2, 3), ('pt', 3, 3)],
         'roman': 'i'},
        {'stem': ['Write the s, p electron configuration of'], 'question': 'a phosphorus atom.',
         'rows': [('pt', 0, 3, {'unit': 'Q12(b)(ii)', 'note': 0})], 'roman': 'ii'},
        {'question': 'Which electron configuration is more stable? Explain your answer.',
         'rows': [('pt', 1, 3, {'unit': 'Q12(b)(ii)'}), ('pt', 2, 2, {'unit': 'Q12(b)(ii)'})]},
        {'question': 'What species is represented by the electron configuration [1s² 2s² 2p⁶ 3s² 3p⁶]²⁺?',
         'rows': [('pt', 3, 2, {'unit': 'Q12(b)(ii)'})]}]},
    # Figure 17 is two photographs that the asks do not need.
    'Q12(c)(iii)': {'picture': False},
    # (iv) "3", the melting points "3" and the metallic crystal "2": a card each.
    'Q12(c)(iv)': {'split': 'asks', 'picture': False,
                   'groups': [{'stem': ['Figure 17 shows table salt (NaCl), an ionic crystal, and rock candy (sugar), a '
                                        'molecular crystal.', 'What are the bonding forces']}, {}, {}]},
    # The definition ("2×3"), the calculation ("4×3", the scheme's working shown), exothermic ("2") and the
    # ultraviolet light ("2"): a card each.
    'Q12(d)': {'split': [
        {'question': 'Define heat of formation.', 'rows': [('pt', 0, 3), ('pt', 1, 3, {'note': 0})]},
        {'stem': [], 'question': _Q12D_ASK, 'qfigure': _Q12D_DATA,
         'rows': [('pt', 2, 3), ('pt', 3, 3), ('pt', 4, 3), ('pt', 5, 3)],
         'solution': {'page': 33, 'rect': (52, 272, 545, 344),
                      'alt': 'The marking scheme\'s working: CH4(g) → C(s) + 2H2(g), ΔH = 74.6 kJ mol⁻¹, …3; C(s) + '
                             '1½H2(g) + ½Cl2(g) → CH3Cl(g), ΔH = –81.9 kJ mol⁻¹, …3; ½H2(g) + ½Cl2(g) → HCl(g), ΔH = '
                             '–92.3 kJ mol⁻¹, …3; added: CH4(g) + Cl2(g) → CH3Cl(g) + HCl(g), ΔH = –99.6 kJ mol⁻¹, '
                             '…3.'}},
        {'stem': [_Q12D_ASK], 'question': 'Is this reaction exothermic or endothermic?', 'qfigure': _Q12D_DATA,
         'rows': [('pt', 6, 2)]},
        {'stem': ['CH4 (g₎ + Cl2 (g₎ → CH3Cl (g) + HCl (g)'],
         'question': 'Why is ultraviolet light needed for this reaction to happen?',
         'rows': [('pt', 7, 2)]}],
        'picture': False},
}

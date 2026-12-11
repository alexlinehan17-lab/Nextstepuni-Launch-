"""Physics and Chemistry 2017 Ordinary Level: the units the scheme's cells do not settle on their own.

Read against the scheme (2017-ol.pdf, 32 pages, marking pages 6 to 29, the older layout: the question reprinted in
bold with its tariff at the right margin, each answer line priced at its end "…3") and the paper (12 pages), each
region rendered and looked at on 11 December 2026. Every row is a line, or a piece of a line, the scheme prints;
every mark is the scheme's cell.

Parts holding several asks each priced with its own tariff are one card per ask (rulings of 10 Dec 2026): a 'split'
list gives each card's words, lifted from the paper, and its rows. An ask that only points back ("Give a reason for
your answer.") stays on the card of the ask it explains (ruling of 11 Dec). Asks the scheme prices together with one
closing ("first correct …9, second correct …3" over two asks) stay one card. Alternative wordings printed side by side
with "//" between them, each half priced, are routes.
"""
P = 'physics-and-chemistry-'

# The scheme's CambriaMath bold digits come through its ToUnicode wrong: on p21 glyph 2778 (drawn "1") reads "3" and
# 2786 (drawn "9") reads "6" (⁶⁹₃₁Ga, ⁷¹₃₁Ga read "₃₃⁶⁶Ga", "₃₃⁷⁷Ga"); on p25 "23.6 × 0.15 / 1 = 20 × M₂ / 1" reads
# "22.6 × 0.11 / 1 = 22 × M₂ / 1". The font's bold digits are glyphs 2777 + digit (2777 "0" ... 2786 "9"), each
# looked at on those two pages.
GLYPHS = {'CambriaMath': {2777 + d: chr(0x1D7CE + d) for d in range(10)}}

_Q1C = {'page': 2, 'rect': (98, 232, 345, 258),
        'alt': 'The paper\'s line for Q1(c): In the equation g = GM over d squared, set as a fraction, what does d '
               'represent?'}
_FIG4 = {'page': 2, 'rect': (434, 605, 568, 714),
         'alt': 'Figure 4: a straight vertical wire passing through the centre of three flat concentric circles drawn '
                'in perspective around it, the magnetic field lines, each with an arrowhead.'}
_FIG7 = {'page': 3, 'rect': (418, 505, 576, 640),
         'alt': 'Figure 7: a laser beam drawn as a downward arrow at the upper left, pointing at a slanted, hatched '
                'mirror; two horizontal lines, one above the other, run right towards a second slanted, hatched mirror '
                'at the upper right; X is marked below and to the right of the second mirror.',
         'labels': [('X', 'the observer\'s position, below and to the right of the second mirror', True)]}
_FIG9 = {'page': 4, 'rect': (378, 55, 562, 212),
         'alt': 'Figure 9: a graph of volume (cm3) on the vertical axis against temperature (K) on the horizontal axis; '
                'a straight line rises from the corner where the axes meet; an arrow labelled A points at that corner.',
         'labels': [('A', 'the corner where the sloping line meets the temperature axis', True)]}
_KWH = {'page': 4, 'rect': (85, 372, 525, 442),
        'alt': 'The paper\'s table for Q5(a): kilowatt hours (kW h) 0, 0.4, 0.8, 1.2, 1.6, 2.0, 2.4, 2.8 against time '
               '(hours) 0, 1, 2, 3, 4, 5, 6, 7.'}
_FIG10 = {'page': 4, 'rect': (140, 630, 530, 715),
          'alt': 'Figure 10: on the left, A, two 100 Ω resistors side by side in two branches joined at a dot at each '
                 'end; on the right, B, two 100 Ω resistors one after the other in one line.',
          'labels': [('A', 'the two resistors in two branches, on the left', True),
                     ('B', 'the two resistors one after the other, on the right', True)]}
_Q7E = {'page': 7, 'rect': (98, 314, 482, 336),
        'alt': 'The paper\'s line for Q7(e): How many (i) protons, (ii) neutrons, are there in an atom of potassium, K '
               'with mass number 39 and atomic number 19?'}
_FIG12 = {'page': 6, 'rect': (215, 165, 375, 297),
          'alt': 'Figure 12: a rod held slanting down towards two touching spheres on insulated stands; the sphere '
                 'nearer the rod is marked X and the other Y.',
          'labels': [('X', 'the sphere nearer the rod', True), ('Y', 'the sphere further from the rod', True)]}
_TABLE6D = {'page': 6, 'rect': (88, 445, 562, 615),
            'alt': 'The paper\'s table for Q6(d): seven descriptions lettered A to G. A, part of the electromagnetic '
                   'spectrum that has a heating effect; B, the change in direction of light which can occur when light '
                   'moves to a denser medium; C, a type of wave motion; D, where parallel rays meet after passing '
                   'through a convex lens; E, a phenomenon which occurs when two or more waves meet; F, the splitting '
                   'of light into its component colours; G, the distance between two consecutive crests of a wave.'}
_GA = {'page': 8, 'rect': (98, 70, 450, 90),
       'alt': 'The paper\'s line for Q8(a): The element gallium (Ga) exists as two isotopes, Ga with mass number 69 and '
              'atomic number 31 and Ga with mass number 71 and atomic number 31; the words element and isotopes are '
              'underlined.'}
_GA60 = {'page': 8, 'rect': (98, 117, 420, 135),
         'alt': 'The paper\'s line for Q8(a): A sample of gallium consists of 60% Ga with mass number 69 and atomic '
                'number 31 and 40% Ga with mass number 71 and atomic number 31.'}
_TABLE8 = {'page': 8, 'rect': (125, 225, 410, 322),
           'alt': 'The paper\'s table for Q8(b): melting point and boiling point (°C) of four substances. A: –114, 78. '
                  'B: 0, 100. C: 730, 1380. D: –183, –162.'}
_FIG17 = {'page': 9, 'rect': (436, 100, 576, 350),
          'alt': 'Figure 17: two pieces of glassware. A, a funnel, wide at the top narrowing to a stem. B, a pipette, a '
                 'long tube with a bulb in its middle and a mark near its top, labelled 20 cm3.',
          'labels': [('A', 'the funnel, on the left', True), ('B', 'the pipette, on the right', True)]}
_FIG21 = {'page': 10, 'rect': (180, 395, 450, 616),
          'alt': 'Figure 21: a dropping funnel with a tap above a conical flask; a delivery tube from the flask\'s side '
                 'arm runs to an upturned gas jar. A points at the liquid in the funnel; B at the lumps of solid in the '
                 'bottom of the flask.',
          'labels': [('A', 'the liquid in the dropping funnel', True), ('B', 'the solid in the bottom of the flask', True)]}
_HYDRIDES = ('The elements carbon, nitrogen, oxygen and chlorine all react with hydrogen to form compounds '
             'called hydrides. The table below refers to the simplest hydride of each of these elements.')
_TABLE12C = {'page': 11, 'rect': (88, 125, 535, 225),
             'alt': 'The paper\'s table for Q12(c): the simplest hydride of carbon, nitrogen, oxygen and chlorine. Name '
                    'of hydride: blank, ammonia, blank, hydrogen chloride. Formula of hydride: CH4, blank, blank, '
                    'blank.'}

_CHEETAH = ['Figure 5 shows an African cheetah which is the fastest land animal. Starting from rest it reaches a speed '
            'of 27 m s–1 in 3 seconds.']
_CRANE = ['Figure 6 shows a crane lifting industrial tyres onto a storage platform which is 8 metres above the ground. '
          'Each tyre has a mass of 60 kg and it takes the crane 50 seconds to move each one.']
_G = '[acceleration due to gravity, g = 9.8 m s–2]'
_PIN = 'Figure 8 shows a pin placed 9 cm in front of a concave mirror of focal length 3 cm.'
_TROLLEYS = ['Figure 11 shows trolley A of mass 350 g moving at 0.85 m s–1 on a smooth horizontal track approaching '
             'trolley B of mass 200 g which is at rest.',
             'After the collision both trolleys move in the same direction with trolley A moving at 0.45 m s–1.',
             'Calculate']
_COMPOUNDS = 'The table below gives information about four compounds A, B, C and D.'
_KOH = ['Solid potassium hydroxide was dissolved in water and the mixture was made up to the mark on a volumetric '
        'flask.']
_MG = ['In a firework explosion, the magnesium reacts with oxygen according to the following equation: 2Mg + O2 → '
       '2MgO']

LEDGER = {
    # ---------------------------------------------------------------- Q1 --
    # Figure 1 is a photograph of the coins; the ask gives their number and mass.
    'Q1(a)': {'picture': False},
    # Three methods side by side, "//" between them, each step "…3": each method a route.
    'Q1(b)': {'rows': [('pt', [0, 1], 3, {'piece': 1, 'route': 'A'}), ('pt', [2, 3], 3, {'piece': 1, 'route': 'A'}),
                       ('pt', [0, 1], 3, {'piece': 2, 'route': 'B'}), ('pt', [2, 3], 3, {'piece': 2, 'route': 'B'}),
                       ('pt', [0, 1], 3, {'piece': 3, 'route': 'C'}), ('pt', [2, 3], 3, {'piece': 3, 'route': 'C'})]},
    # The paper's text layer sets the fraction GM/d² flat ("g = GM d²"): the line is shown.
    'Q1(c)': {'qfigure': _Q1C},
    'Q1(d)': {'topic': P + '1-3'},
    # Figure 2 is a drawing of the plug, Figure 3 of the capacitors: the asks name what they show.
    'Q1(h)': {'picture': False},
    'Q1(i)': {'topic': P + '6-8'},
    'Q1(j)': {'picture': False},
    'Q1(k)': {'topic': P + '6-4'},
    # The answer is an arrow drawn on the figure: the figure, and the scheme's completed figure.
    'Q1(l)': {'picture': False, 'qfigure': _FIG4,
              'solution': {'page': 7, 'rect': (338, 200, 505, 338),
                           'alt': 'The marking scheme\'s Figure 4 completed: the vertical wire through the circular '
                                  'field lines, with an arrowhead drawn at its top end pointing up.'}},
    # The statement is printed in the ask.
    'Q1(m)': {'picture': False},
    'Q1(n)': {'topic': P + '7-8'},

    # ---------------------------------------------------------------- Q2 --
    # Three wordings, "//" between them, each half "…3": each a route.
    'Q2(a)': {'rows': [('pt', 0, 3, {'piece': 1, 'route': 'A'}), ('pt', 1, 3, {'piece': 1, 'route': 'A', 'note': 0}),
                       ('pt', 0, 3, {'piece': 2, 'route': 'B'}), ('pt', 1, 3, {'piece': 2, 'route': 'B', 'note': 0}),
                       ('pt', 0, 3, {'piece': 3, 'route': 'C'}), ('pt', 1, 3, {'piece': 3, 'route': 'C', 'note': 0})],
              'topic': P + '0-0'},
    # Figure 5 is a photograph of the cheetah; the data are in the words.
    'Q2(a)(i)': {'picture': False, 'topic': P + '0-0'},
    'Q2(a)(ii)': {'picture': False, 'topic': P + '0-0'},
    # (iii) ("3×3") and the ask printed after it ("2×3", both under the paper's (27)): a card each.
    'Q2(a)(iii)': {'split': [
        {'stem': _CHEETAH + ['Calculate'], 'question': 'the time taken by the cheetah to move the first 18 metres.',
         'rows': [('pt', 0, 3), ('pt', 1, 3), ('pt', 2, 3, {'note': 0})], 'topic': P + '0-0'},
        {'stem': _CHEETAH,
         'question': 'Give two factors which determine the kinetic energy of the moving cheetah.',
         'rows': [('pt', 3, 3), ('pt', 4, 3, {'note': 1})], 'topic': P + '0-9'}],
        'picture': False},
    # (ii)'s definition ("6"), the units of both ("and state the SI unit of each.", "2×3", one ask printed after the
    # romans) and the ask printed after the paper's (18) ("3"): a card each.
    'Q2(b)(ii)': {'split': [
        {'stem': ['Define'], 'question': 'work,', 'rows': [('pt', [0, 1], 6)], 'topic': P + '0-8'},
        {'stem': ['Define (i) weight, (ii) work,'], 'question': 'and state the SI unit of each.',
         'rows': [('pt', 2, 3), ('pt', 3, 3)], 'topic': P + '0-8'},
        {'stem': _CRANE, 'question': 'What type of energy do the tyres acquire when raised onto the platform?',
         'rows': [('pt', 4, 3)], 'topic': P + '0-9'}],
        'picture': False},
    # Figure 6 is a drawing of the crane; its height and the tyre's mass are in the words.
    'Q2(b)(iii)': {'stem': _CRANE + [_G, 'Calculate'], 'picture': False, 'topic': P + '0-4'},
    'Q2(b)(iv)': {'stem': _CRANE + [_G, 'Calculate'], 'picture': False, 'topic': P + '0-8'},
    'Q2(b)(v)': {'stem': _CRANE + ['Calculate'], 'picture': False, 'topic': P + '0-10'},

    # ---------------------------------------------------------------- Q3 --
    # Six asks before the uses, each with its own tariff ("9, 3", "2×6", "2×6", "3×3", "6", "3, 6"): a card each. The
    # reason ("Give a reason for your answer.") stays with the ask it explains.
    'Q3': {'split': [
        {'question': 'State the laws of reflection of light.', 'rows': [('any', [0, 2], 2, [9, 3])],
         'note': 'The scheme prices the laws "first part correct ...9, second correct ...3", and adds "[refraction '
                 'instead of reflection (–3)] [sines mentioned (–3)]", "[allow object distance is equal to image '
                 'distance …(6)]" and "[normal omitted (–1)][refraction instead of reflection (–1)]".',
         'topic': P + '5-0'},
        {'stem': ['Two plane mirrors are arranged as shown in Figure 7. A laser pointer is directed at one of the '
                  'mirrors which lies at an angle of 45° to the laser beam.'],
         'question': 'Copy and complete Figure 7 to show the path of the laser beam to reach an observer at X.',
         'rows': [('crit', 4, 6), ('crit', 5, 6, {'note': 3})], 'qfigure': _FIG7,
         'solution': {'page': 10, 'rect': (318, 302, 490, 434),
                      'alt': 'The marking scheme\'s Figure 7 completed: the laser beam comes down onto the first '
                             'mirror, turns through 90° and travels right between the two horizontal lines to the '
                             'second mirror, where it turns down through 90° towards X.'},
         'topic': P + '5-0'},
        {'question': 'Give two properties of the image formed by a plane mirror.', 'rows': [('any', [[6, 7]], 2, [6, 6], {'sep': ','})],
         'topic': P + '5-0'},
        {'stem': [_PIN], 'question': 'How far is the image of the pin from the concave mirror?',
         'rows': [('pt', 9, 3), ('pt', 10, 3), ('pt', 11, 3, {'note': 4})], 'topic': P + '5-1'},
        {'stem': [_PIN], 'question': 'How does the size of the image compare with the size of the pin?',
         'rows': [('pt', 12, 6)], 'topic': P + '5-1'},
        {'stem': [_PIN], 'question': 'Is the image of the pin real or virtual? Give a reason for your answer.',
         'rows': [('pt', 13, 3), ('pt', 14, 6, {'note': 5})], 'topic': P + '5-1'}],
        'picture': False},
    'Q3(i)': {'topic': P + '5-1'},
    # The scheme reprints "Give one use for a (i) plane mirror, (ii) a concave mirror.": the paper's opening.
    'Q3(ii)': {'stem': ['Give one use for'], 'question': 'a concave mirror.', 'topic': P + '5-1'},

    # ---------------------------------------------------------------- Q4 --
    # Four asks, a card each ("9"; "2×3"; "5, 3, 1" under the paper's (24); "3×3" (9)). The scheme reprints "Charles's
    # law" for the paper's "Charles' law". The law is printed in two wordings, "//" between them, each half priced.
    'Q4(a)': {'split': [
        {'stem': ['Figure 9 shows how the volume of a sample of the ideal gas varies as its temperature changes.'],
         'question': 'What term is given to the temperature at A?', 'rows': [('pt', 0, 9)], 'qfigure': _FIG9,
         'topic': P + '1-2'},
        {'stem': ['Figure 9 shows how the volume of a sample of the ideal gas varies as its temperature changes.'],
         'question': 'What is the value of A on the Celsius temperature scale?', 'rows': [('pt', 1, 3), ('pt', 2, 3)],
         'qfigure': _FIG9, 'topic': P + '1-2'},
        {'question': 'State Charles’ law.',
         'rows': [('pt', [3, 4, 5], 5, {'piece': 1, 'route': 'A'}), ('pt', 6, 3, {'piece': 1, 'route': 'A'}),
                  ('pt', 7, 1, {'route': 'A'}),
                  ('pt', [3, 4, 5], 5, {'piece': 2, 'route': 'B'}), ('pt', 6, 3, {'piece': 2, 'route': 'B'}),
                  ('pt', 7, 1, {'route': 'B'})],
         'topic': P + '1-3'},
        {'stem': ['A balloon contains 100 cm3 of helium gas at 280 K. The balloon is then placed in a flask of liquid '
                  'nitrogen at a temperature of 70 K.'],
         'question': 'Calculate the volume of the gas at 70 K if the pressure remains the same.',
         'rows': [('pt', 8, 3, {'piece': 1, 'sep': ' R'}), ('pt', 9, 3), ('pt', 10, 3, {'note': 0})],
         'topic': P + '1-3'}],
        'picture': False},
    'Q4(b)': {'groups': [{'topic': P + '1-1'}, {}, {}]},

    # ---------------------------------------------------------------- Q5 --
    # Five asks, each with its own tariff ("5×3" (15); "6", "3", "3" (12); "6" (6)). The scheme sets "What is the power
    # rating of the appliance in watts?" in bold with its tariff "3", but the reader reads it as an answer line (line 7,
    # cell "3"), so its tariff is not in the unit's run and no split card can pay it (reported as a reader defect).
    # Until the reader reads it as an ask, the fallback of the 10 Dec ruling: one card per printed subtotal, the (12)
    # group's three asks on one card, each row at its own cell. (Once read, split the group into its three asks; the
    # lines after line 7 are named by their words so that they keep their place.)
    'Q5(a)': {'split': [
        {'stem': ['Electrical energy is bought by consumers in units of kilowatt hours (kW h). The table below shows '
                  'the number of kilowatt hours used by a single appliance running continuously for a period of seven '
                  'hours.'],
         'question': 'Draw a graph of kilowatt hours (y‐axis) against time (x‐axis).',
         'rows': [('crit', 0, 3), ('crit', 1, 3), ('crit', 2, 3), ('crit', 3, 3), ('crit', 4, 3, {'note': 0})],
         'qfigure': _KWH, 'topic': P + '6-12'},
        {'question': 'From your graph estimate the number of kilowatt hours used after 6.5 hours. Calculate the cost of '
                     'using the appliance for 6.5 hours if the cost of each unit (kW h) was 20 cent. What is the power '
                     'rating of the appliance in watts?',
         'rows': [('pt', 5, 6), ('pt', 6, 3), ('pt', '400 W', 3, {'note': 1})],
         'note': 'The scheme prices each of the three asks apart: the estimate "6", the cost "3" and the power rating '
                 '"3".',
         'qfigure': _KWH, 'topic': P + '6-12'},
        {'question': 'The appliance contains a transformer. What is the purpose of a transformer?',
         'rows': [('pt', 'changes(ac)', 6)], 'topic': P + '6-18'}],
        'picture': False},
    # Ohm's law ("2×4, 1") and the underlined term ("6"), a card each. The underline is seen only on the page.
    'Q5(b)': {'split': [
        {'question': 'State Ohm’s law.', 'rows': [('pt', 0, 4), ('pt', 1, 4), ('pt', 2, 1)], 'topic': P + '6-11'},
        {'stem': ['In an electrical circuit resistors are used to control the current.'],
         'question': 'What is meant by the underlined term?', 'rows': [('pt', [3, 4], 6)],
         'qfigure': {'page': 4, 'rect': (98, 572, 470, 590),
                     'alt': 'The paper\'s sentence for Q5(b): In an electrical circuit resistors are used to control '
                            'the current. The words electrical circuit are underlined.'},
         'topic': P + '6-8'}],
        'picture': False},
    'Q5(b)(i)': {'picture': False, 'qfigure': _FIG10},
    # (ii) ("5, 1") and the ask printed after the paper's (12) ("4, 2"): a card each.
    'Q5(b)(ii)': {'split': [
        {'stem': ['Figure 10 shows two ways of combining two 100 Ω resistors.', 'Calculate the effective resistance of '
                  'the'], 'question': 'series arrangement in B.',
         'rows': [('pt', 0, 5), ('pt', 1, 1, {'note': 0})], 'qfigure': _FIG10,
         'note': 'The scheme adds "[series and parallel reversed …(–1)]".'},
        {'stem': ['Figure 10 shows two ways of combining two 100 Ω resistors.'],
         'question': 'A potential difference of 5 V is then connected across the arrangement in B. Calculate the '
                     'current through each resistor.',
         'rows': [('pt', 2, 4), ('pt', 3, 2, {'note': 2})], 'qfigure': _FIG10}],
        'picture': False, 'topic': P + '6-11'},

    # ---------------------------------------------------------------- Q6 --
    # The definition ("2×3") and the principle ("2×4, 1"), a card each. The principle is printed in three wordings,
    # "//" between them; the three-route form would pass six rows, so each line keeps its wordings side by side.
    'Q6(a)': {'split': [
        {'question': 'Define momentum.', 'rows': [('pt', 0, 3), ('pt', 1, 3)]},
        {'question': 'State the principle of conservation of momentum.',
         'rows': [('pt', 2, 4), ('pt', 3, 4), ('pt', 4, 1)],
         'note': 'The scheme adds "[the rate of change of momentum is proportional to the applied force, allow…(3)]" and '
                 '"[principle of conservation of energy, allow…(3)]".'}],
        'topic': P + '0-3'},
    # Figure 11 is a drawing of the trolleys; their masses and speeds are in the words.
    'Q6(a)(i)': {'stem': _TROLLEYS, 'picture': False},
    'Q6(a)(ii)': {'stem': _TROLLEYS, 'picture': False},
    # Line 2, "*penalise once only for no unit or incorrect unit.", is the scheme's note on the unit deduction.
    'Q6(a)(iii)': {'stem': _TROLLEYS, 'rows': [('pt', 0, 3), ('pt', 1, 3, {'note': 0})], 'picture': False,
                   'note': 'The scheme adds "*penalise once only for no unit or incorrect unit."'},
    # Six asks, a card each ("2×3 or 6", "6", "3" under the paper's (15); "6", "6" (12); "6" (6)). The structure is
    # printed in two forms, "or" between them: each a route. Which radiation "cannot be deflected in this way" points
    # back at the ask before it: that ask is its stem. The uses are a list "any one…6".
    'Q6(b)': {'split': [
        {'stem': ['All atoms of helium on earth are formed from alpha‐particles released during radioactive decay of '
                  'unstable isotopes.'],
         'question': 'What is the structure of an alpha‐particle?',
         'rows': [('pt', 0, 3, {'route': 'A'}), ('pt', 1, 3, {'route': 'A'}), ('pt', 3, 6, {'route': 'B'})]},
        {'question': 'Give one difference between the structures of an alpha‐particle and of an atom of helium.',
         'rows': [('pt', [4, 5, 6], 6)]},
        {'stem': ['Each alpha‐particle gains two subatomic particles to become an atom of helium.'],
         'question': 'Identify the subatomic particles gained.', 'rows': [('pt', 7, 3)]},
        {'question': 'Give one way to deflect an alpha‐particle.', 'rows': [('pt', 8, 6)]},
        {'stem': ['Give one way to deflect an alpha‐particle.'],
         'question': 'Which type of nuclear radiation cannot be deflected in this way?', 'rows': [('pt', 9, 6)]},
        {'question': 'Give one use of radioactive isotopes.', 'rows': [('any', [10, 11, 12], 1, [6], {'sep': '/'})],
         'topic': P + '7-8'}],
        'picture': False, 'topic': P + '7-6'},
    # The electroscope ("4×3"), its use ("2×3"), sphere X ("6, 3") and sphere Y ("6"): the reader's split.
    'Q6(c)': {'groups': [{'picture': False}, {'picture': False},
                         {'picture': False, 'qfigure': _FIG12, 'topic': P + '6-1'},
                         {'picture': False, 'qfigure': _FIG12, 'topic': P + '6-1'}]},
    # The matching ("first three correct ...3×7, second three correct... 3×2") and diffraction ("6"), a card each.
    'Q6(d)': {'split': [
        {'stem': ['Consider the descriptions in the table:'],
         'question': 'In your answerbook match each term below with its description (A, B, C, D, E, F or G). '
                     'interference wavelength dispersion focus infrared transverse refraction',
         'rows': [('any', [0, 1, 2, 3, 4, 5, 6], 6, [7, 7, 7, 2, 2, 2])],
         'note': 'The scheme prices the matching "first three correct ...3×7, second three correct... 3×2".',
         'qfigure': _TABLE6D, 'topic': P + '3-0'},
        {'question': 'What is meant by the diffraction of a wave?', 'rows': [('pt', 8, 6)], 'topic': P + '3-1'}],
        'picture': False},

    # ---------------------------------------------------------------- Q7 --
    # "periodic table" reads as a table, and Figure 13 is a shaded sphere: the asks need no figure.
    'Q7(a)': {'picture': False},
    'Q7(b)': {'picture': False},
    # (i) and (ii), printed inside one sentence and priced "…3" each: a card per roman (ruling of 11 Dec (2)), each
    # with the paper's line (the nuclide's numbers are lost in the text layer). The reader reads the letter's tariff
    # "6" with the nuclide's 19 beside it as "19 6", so each roman is carded from its own unit.
    'Q7(e)(i)': {'stem': [], 'question': 'How many (i) protons,', 'picture': False, 'qfigure': _Q7E},
    'Q7(e)(ii)': {'stem': ['How many'], 'question': 'neutrons, are there in an atom of potassium,', 'picture': False,
                  'qfigure': _Q7E},
    # Line 2, "[pH = -log10[H+]....(4)]", is the scheme's allowance, read as an answer line.
    'Q7(f)': {'rows': [('pt', 0, 3), ('pt', 1, 3)], 'note': 'The scheme adds "[pH = -log10[H+]....(4)]".',
              'topic': P + '8-2'},
    'Q7(g)': {'topic': P + '8-2'},
    # Figure 14 is a photograph of the tub; the data are in the words.
    'Q7(h)': {'picture': False},
    'Q7(k)': {'picture': False,
              'qfigure': {'page': 7, 'rect': (448, 545, 545, 618),
                          'alt': 'Figure 15: a regular hexagon with a circle drawn inside it.'}},
    'Q7(l)': {'picture': False, 'topic': P + '8-0'},
    # The data bracket (line 0) is read as an answer line, its cell the ask's tariff "2×3".
    'Q7(m)': {'question': 'Calculate the number of molecules in 15 moles of a substance. [Avogadro constant = 6.0 × '
                          '1023 mol–1]', 'rows': [('pt', 1, 3), ('pt', 2, 3)]},
    # The answer is a circle drawn on the structure: the figure, and the scheme's completed figure.
    'Q7(o)': {'rows': [('ask', 6, {'note': 'The scheme draws the circle, shown below, and prices it "…6".'})],
              'picture': False,
              'qfigure': {'page': 7, 'rect': (440, 652, 548, 734),
                          'alt': 'Figure 16: the structural formula of ethanol, H–C–C–O–H in a row, with an H above and '
                                 'below each carbon atom.'},
              'solution': {'page': 20, 'rect': (298, 452, 470, 566),
                           'alt': 'The marking scheme\'s Figure 16 completed: the structural formula of ethanol with a '
                                  'circle drawn around the OH group on the right.'},
              'topic': P + '8-4'},

    # ---------------------------------------------------------------- Q8 --
    # The reader's split: the definition ("6"), the underlined terms ("6, 2×3"), the neutrons ("2×6") and the relative
    # atomic mass ("3×3"). The nuclides are lost in the paper's text layer ("Ga and Ga"): their lines are shown.
    'Q8(a)': {'groups': [
        {},
        {'stem': ['The element gallium (Ga) exists as two isotopes,'], 'qfigure': _GA},
        {'stem': ['The element gallium (Ga) exists as two isotopes,'], 'qfigure': _GA},
        {'stem': [], 'qfigure': _GA60}]},
    # The table is needed by every part.
    'Q8(b)(i)': {'question': 'Which two substances are liquids at room temperature?', 'stem': [_COMPOUNDS], 'rows': [('rp', 1, 3), ('rp', 2, 3)], 'picture': False, 'qfigure': _TABLE8},
    # The substance and the test are priced together, "first correct …9, second correct …3": C "…9 or …3", each step
    # of the test "…1 or …3" ("3×1 or 3×3"). One card on the printed (12); the scheme's circuit drawing is shown.
    'Q8(b)(ii)': {'question': 'Which substance do you think is composed of ions? How could you carry out a test to '
                              'verify your answer?',
                  'stem': [_COMPOUNDS],
                  'rows': [('rp', 1, 9, {'piece': 1, 'sep': '…'}),
                           ('pt', 0, 1, {'piece': 1, 'sep': '…'}), ('pt', 1, 1, {'piece': 1, 'sep': '…'}),
                           ('pt', 2, 1, {'piece': 1, 'sep': '…'})],
                  'note': 'The scheme prices the two asks together, "first correct …9, second correct …3": C "…9 or '
                          '…3", and each step of the test "…1 or …3" ("3×1 or 3×3"). Where the test is the first '
                          'correct answer, its three steps earn 3 each and C earns 3.',
                  'picture': False, 'qfigure': _TABLE8,
                  'solution': {'page': 22, 'rect': (255, 104, 480, 310),
                               'alt': 'The marking scheme\'s drawing of the test: a battery, a bulb and a switch in a '
                                      'circuit with two electrodes dipping into a beaker, labelled solution of C in '
                                      'water / molten C.'}},
    # The difference ("3") and the bonding ("3"), a card each.
    'Q8(b)(iii)': {'split': 'asks', 'groups': [{'stem': [_COMPOUNDS], 'qfigure': _TABLE8},
                                               {'stem': [_COMPOUNDS], 'qfigure': _TABLE8}],
                   'picture': False},

    # ---------------------------------------------------------------- Q9 --
    # The underline is seen only on the page.
    'Q9(a)(i)': {'qfigure': {'page': 8, 'rect': (98, 467, 560, 487),
                             'alt': 'The paper\'s sentence for Q9(a): When sodium metal reacts with chlorine gas, sodium '
                                    'is oxidised and chlorine is reduced. The words oxidised and reduced are '
                                    'underlined.'},
                 'topic': P + '8-3'},
    'Q9(a)(ii)': {'topic': P + '8-3'},
    'Q9(a)(iii)': {'stem': ['A sample of black copper oxide was heated in a stream of hydrogen gas.'],
                   'topic': P + '8-3'},
    'Q9(a)(iv)': {'stem': ['A sample of black copper oxide was heated in a stream of hydrogen gas.'],
                  'topic': P + '8-3'},
    'Q9(a)(v)': {'stem': ['A sample of black copper oxide was heated in a stream of hydrogen gas.'],
                 'topic': P + '8-3'},
    # Five asks, a card each ("2×3", "6", "6" under the paper's (18); "6, 3", "6" (15)). The two bases are set in the
    # scheme's bold type (reprint lines 6 and 7), priced "first correct…6, second correct…3".
    'Q9(b)': {'split': [
        {'question': 'State the Brønsted‐Lowry definition of an acid.', 'rows': [('pt', 0, 3), ('pt', 1, 3, {'note': 0})]},
        {'stem': ['Sulfuric acid is a strong acid commonly used in school laboratories.'],
         'question': 'What is meant by the underlined term?', 'rows': [('pt', 2, 6)],
         'qfigure': {'page': 8, 'rect': (98, 647, 470, 667),
                     'alt': 'The paper\'s sentence for Q9(b): Sulfuric acid is a strong acid commonly used in school '
                            'laboratories. The words strong acid are underlined.'}},
        {'question': 'Give an example of a weak acid.', 'rows': [('pt', 3, 6, {'note': 1})]},
        {'question': 'Identify two bases in the following equation: NH3 + CH3COOH ⇌ NH4+ + CH3COO–',
         'rows': [('rpwords', [(6, 1), (7, 1)], 2, [6, 3])],
         'note': 'The scheme prices the bases "first correct…6, second correct…3".'},
        {'stem': ['NH3 + CH3COOH ⇌ NH4+ + CH3COO–'],
         'question': 'Give an example of an acid‐base conjugate pair in this reaction.', 'rows': [('pt', 5, 6)]}],
        'picture': False, 'topic': P + '8-2'},

    # ---------------------------------------------------------------- Q10 --
    'Q10(a)': {'picture': False},
    'Q10(b)(i)': {'picture': False},
    'Q10(b)(ii)': {'picture': False, 'qfigure': _FIG17},
    'Q10(b)(iii)': {'picture': False, 'qfigure': _FIG17},
    # The scheme prints "Howshould".
    'Q10(b)(iv)': {'question': 'How should B be prepared before use?', 'picture': False, 'qfigure': _FIG17},
    'Q10(b)(v)': {'picture': False, 'qfigure': _FIG17},
    'Q10(b)(vi)': {'picture': False, 'qfigure': _FIG17},
    'Q10(b)(vii)': {'picture': False},
    'Q10(b)(viii)': {'picture': False},
    # The scheme reprints "... of the potassium hydroxide mixture." for the paper's "... in the volumetric flask.". The
    # formula (line 0, "…6") is a stacked fraction the text layer garbles; the substituted line or the answer earns the
    # next 3 ("…3", one line, " / " between them). The scheme's working is shown.
    'Q10(c)': {'stem': _KOH + ['The titration was complete when 23.6 cm3 of 0.15 M hydrochloric acid reacted with 20 cm3 '
                               'of the potassium hydroxide mixture.', 'The equation for the reaction is: HCl + KOH → '
                                                                      'KCl + H2O'],
               'question': 'Calculate the concentration of the potassium hydroxide in the volumetric flask.',
               'rows': [('pt', 2, 6, {'piece': 1, 'sep': ' / ',
                                      'note': 'The scheme gives 6 marks for the formula, shown below; these values '
                                              'substituted into it, or the answer, earn the next 3.'}),
                        ('pt', 2, 3, {'piece': 2, 'sep': ' / ', 'note': 0})],
               'picture': False,
               'solution': {'page': 25, 'rect': (45, 124, 545, 205),
                            'alt': 'The marking scheme\'s working: the formula V1M1 over n1 equals V2M2 over n2, …6; '
                                   'then 23.6 × 0.15 over 1 equals 20 × M2 over 1, or (M2 =) 0.177 – 0.18 (mole/l), '
                                   '…3; [correct formula, incorrect substitution …(6) max].'}},

    # ---------------------------------------------------------------- Q11 --
    # Two asks before the romans, a card each ("6", "9"). The symbol is Figure 19.
    'Q11': {'split': [
        {'stem': ['Figure 18 shows two products which contain the gas butane (C4H10), a member of the alkane series.',
                  'Both products carry the symbol shown in Figure 19.'],
         'question': 'What does this symbol tell you about butane?', 'rows': [('pt', 0, 6)],
         'qfigure': {'page': 9, 'rect': (430, 645, 560, 782),
                     'alt': 'Figure 19: a hazard symbol, a black flame on a white square standing on one corner, inside '
                            'a red border.'}},
        {'question': 'Sketch the structure of a butane molecule.', 'rows': [('pt', 1, 9)]}],
        'picture': False, 'topic': P + '8-4'},
    'Q11(i)': {'stem': ['Why is butane classified as'], 'picture': False},
    # The scheme prints "asaturated".
    'Q11(ii)': {'stem': ['Why is butane classified as'], 'question': 'a saturated compound?', 'picture': False,
                'topic': P + '8-4'},
    # The name ("…6") and the structure ("…3"), "6, 3", closed "first part correct…6, second part correct…3".
    'Q11(iii)': {'stem': ['Figure 18 shows two products which contain the gas butane (C4H10), a member of the alkane '
                          'series.', 'Name and draw the structure of'],
                 'rows': [('pt', 0, 6), ('crit', 1, 3)], 'picture': False,
                 'note': 'The scheme closes "first part correct…6, second part correct…3".'},
    # (iv) ("6, 3"), and the three asks printed after the paper's (18): exothermic with its reason ("3", "6", under
    # (9)), the heat of combustion ("6") and the product ("6"), a card each.
    'Q11(iv)': {'split': [
        {'stem': ['Name and draw the structure of'], 'question': 'a hydrocarbon that is unsaturated.',
         'rows': [('pt', 0, 6), ('crit', 1, 3)],
         'note': 'The scheme closes "first part correct…6, second part correct…3".', 'topic': P + '8-4'},
        {'stem': ['Butane reacts with oxygen according to the following equation: 2C4H10 + 13O2 → 8CO2 + 10H2O ΔH = '
                  '–5756 kJ'],
         'question': 'Is this reaction exothermic or endothermic? Give a reason for your answer.',
         'rows': [('pt', 3, 3), ('pt', 4, 6)], 'topic': P + '8-5'},
        {'stem': ['Butane reacts with oxygen according to the following equation: 2C4H10 + 13O2 → 8CO2 + 10H2O ΔH = '
                  '–5756 kJ'],
         'question': 'What is the value of the heat of combustion of butane?', 'rows': [('pt', 5, 6, {'note': 0})],
         'topic': P + '8-5'},
        {'stem': ['Butane reacts with oxygen according to the following equation: 2C4H10 + 13O2 → 8CO2 + 10H2O ΔH = '
                  '–5756 kJ'],
         'question': 'Which of the products of the reaction is of concern in terms of global climate change?',
         'rows': [('pt', 6, 6)], 'topic': P + '8-5'}],
        'picture': False},

    # ---------------------------------------------------------------- Q12 --
    # The mole ("6") and the source of oxygen ("6", a list "any one…6"), a card each.
    'Q12(a)': {'split': [
        {'question': 'What is meant by a mole of a substance?', 'rows': [('pt', [0, 1], 6)]},
        {'stem': _MG, 'question': 'Give one source of oxygen gas.', 'rows': [('any', [2], 1, [6], {'sep': ','})]}],
        'picture': False, 'topic': P + '8-5'},
    'Q12(a)(i)': {'stem': _MG + ['[O = 16; Mg = 24; molar volume at s.t.p. is 22.4 litres]',
                                 'When 36 g of magnesium react completely in this way, calculate'], 'picture': False},
    'Q12(a)(ii)': {'stem': _MG + ['[O = 16; Mg = 24; molar volume at s.t.p. is 22.4 litres]',
                                  'When 36 g of magnesium react completely in this way, calculate'], 'picture': False},
    'Q12(a)(iii)': {'stem': _MG + ['When 36 g of magnesium react completely in this way, calculate'], 'picture': False},
    # A and B ("9, 3", "first correct…9, second correct…3"). Line 2's note is (i)'s answer, read as a note.
    'Q12(b)': {'question': 'Figure 21 shows carbon dioxide (CO2) gas being prepared in the laboratory by the addition of '
                           'a liquid A on to solid B. Give the names or formulae of A and B.',
               'rows': [('any', [0, 1], 2, [9, 3])],
               'note': 'The scheme adds "[allow any acid dropped on to any carbonate or hydrogencarbonate]".',
               'picture': False, 'qfigure': _FIG21},
    # The properties and the uses. (i)'s answer line ("dense, colourless, ... any one") is read as a note of Q12(b) and
    # no unit (i) is opened, so no row can name it: the properties, priced together "first correct…9, second
    # correct…3" ("9, 3"), are one card on the printed (12), answered by the scheme's lines shown as a crop. The uses
    # ("6, 3", a list closed "first correct…6, second correct …3"). The census holds Q12(b) whole: filed there.
    'Q12(b)(ii)': {'split': [
        {'question': 'State (i) one physical property of CO2, (ii) one chemical property of CO2.',
         'rows': [('ask', 12, {'note': 'The scheme\'s answers are shown below, priced together "first correct…9, '
                                       'second correct…3".'})],
         'solution': {'page': 28, 'rect': (45, 160, 545, 262),
                      'alt': 'The marking scheme\'s answers for Q12(b). State (i) one physical property of CO2: dense, '
                             'colourless, no odour or faint sweet odour, soluble in water, tasteless, etc, any one. '
                             '(ii) one chemical property of CO2: acidic, reacts with water to form carbonic acid, reacts '
                             'with bases, reacts with limewater, etc, any one. Then 9, 3: first correct…9, second '
                             'correct…3.'},
         'stem': [], 'at': 'Q12(b)'},
        {'stem': [], 'question': 'Give two uses for carbon dioxide.', 'rows': [('any', [2, 3, 4, 5, 6], 2, [6, 3], {'sep': '/'})],
         'note': 'The scheme prices the uses "first correct…6, second correct …3".', 'at': 'Q12(b)'}],
        'picture': False, 'topic': P + '8-5'},
    # The table ("3×4, 2, 1") is answered in the scheme's completed table, which the reader does not read as lines: an
    # 'ask' row, the table shown. The acidic and amphoteric hydrides ("4, 2", "first correct…4, second correct …2")
    # are one card: (i)'s line is in unit Q12(c)(i) and (ii)'s in Q12(c)(ii), and a ledger row for the diagram and
    # shape asks in (ii)'s unit dissolves the reader's joint, so their answers are shown as the scheme's crop.
    'Q12(c)': {'split': [
        {'stem': [_HYDRIDES], 'question': 'Copy the table above and complete it by filling in the missing compound '
                                          'names and formulae.',
         'rows': [('ask', 15, {'note': 'This row is the table: the scheme\'s completed table is shown below, priced '
                                       '"3×4, 2, 1".'})],
         'qfigure': _TABLE12C,
         'solution': {'page': 29, 'rect': (95, 290, 535, 400),
                      'alt': 'The marking scheme\'s table with the missing entries filled in. Name of hydride: '
                             'methane under carbon, water under oxygen. Formula of hydride: NH3 under nitrogen, H2O '
                             'under oxygen, HCl under chlorine.'}},
        {'stem': [_HYDRIDES], 'question': 'Identify in your table (i) an acidic hydride, (ii) an amphoteric substance.',
         'rows': [('ask', 6, {'note': 'The scheme\'s answers are shown below, priced together "first correct…4, '
                                      'second correct …2".'})],
         'qfigure': _TABLE12C,
         'solution': {'page': 29, 'rect': (45, 442, 545, 506),
                      'alt': 'The marking scheme\'s answers: (i) acidic: HCl or hydrogen chloride; (ii) amphoteric: '
                             'H2O or water; first correct…4, second correct …2.'}}],
        'picture': False, 'topic': P + '8-5'},
    'Q12(c)(i)': {'skip': 'its answer line, "acidic: HCl or hydrogen chloride", is answered on the Q12(c) card that '
                          'asks (i) and (ii) together, shown in its crop'},
    # The diagram ("9"; the scheme's drawings are read as lines 3 to 8) and the shape ("3"), a card each.
    'Q12(c)(ii)': {'split': [
        {'question': 'Draw a diagram to show the bonding in a CH4 molecule.', 'rows': [('pt', 'four bond pairs', 9)],
         'solution': {'page': 29, 'rect': (75, 527, 470, 606),
                      'alt': 'The marking scheme\'s three diagrams of methane: a structural formula with C joined by '
                             'single lines to four H atoms; a dot and cross diagram with a pair of electrons, a dot and '
                             'a cross, between C and each H; and a shell diagram, a central atom with four outer '
                             'circles each sharing a dot and a cross with it.'},
         'stem': [], 'at': 'Q12(c)', 'topic': P + '8-1'},
        {'stem': [], 'question': 'State the shape of a molecule of CH4.', 'rows': [('pt', 'tetrahedral', 3, {'note': 0})],
         'at': 'Q12(c)', 'topic': P + '8-1'}],
        'picture': False},
}

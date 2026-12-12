"""Physics and Chemistry 2016 Ordinary Level: the units the scheme's cells do not settle on their own.

Read against the scheme (2016-ol.pdf, 28 pages, marking pages 5 to 26, the older layout: the question reprinted in
bold with its tariff at the right margin, each answer line priced at its end "…3") and the paper (12 pages), each
region rendered and looked at on 11 December 2026. Every row is a line, or a piece of a line, the scheme prints;
every mark is the scheme's cell.

Parts holding several asks each priced with its own tariff are one card per ask (ruling of 10 Dec 2026): a 'split'
list gives each card's words, lifted from the paper, and its rows; 'split': 'asks' where the reader cuts them on its
own. An ask that only points back at the one before it ("Give a reason for your answer.", "Explain your answer.") is
carded with that ask. Asks the scheme prices together with one closing ("first correct…6, second correct …3") stay one
card. Romans printed inside a sentence of a letter the census holds whole (Q8(a), Q9(a)) are a card each where each
prints its own marks (ruling of 11 Dec 2026 (2)); Q3(c) and Q6(d), whose romans one closing prices, stay the reader's
joint card on the printed total.
"""
P = 'physics-and-chemistry-'

# The scheme's CambriaMath bold digits in Q10(h)'s substitution (p23) map 8 and 9 to "𝟏" and 5 to "𝟐" ("11.6 × 0.11"
# and "22" for the printed "19.6 × 0.18" and "25", looked at on the page); the font's bold digits run 2777 (𝟎) to
# 2786 (𝟗).
GLYPHS = {'CambriaMath': {2782: '𝟓', 2785: '𝟖', 2786: '𝟗'}}

# The scheme letters Q9's pH asks "(b)" (p22), printed in the paper's Q9(a) after (iv), before its "(12)", and the
# paper's Q9(b) "(c)": the paper has no Q9(c). Each marker takes the paper's letter.
LETTERS = {9: {'b': 'a', 'c': 'b'}}

_FIG5 = ('Figure 5 shows two snooker balls each of mass 0.15 kg on a smooth horizontal table. Ball A is moving at a '
         'velocity of 0.8 m s–1 towards stationary ball B. After the collision ball A continues to move in the same '
         'direction as before but it now has a speed of 0.3 m s–1.')
_EXPT = 'Describe with the aid of a labelled diagram an experiment to measure the acceleration due to gravity, g.'
_OHM = 'A student collected the data below to investigate Ohm’s law using a metallic conductor.'
_VAC = 'Figure 9 shows a vacuum cleaner rated at 1300 W and connected to a 230 V a.c. supply.'
_WEEK = 'The vacuum cleaner was used at full power for a total of 2.5 hours in one week.'
_F11 = 'Figure 11 shows a circuit used to charge a parallel plate capacitor.'
_F17 = 'Figure 17 shows a representation of a single molecule of water.'
_ACIDS = 'CH3COO– + HCl ⇌ CH3COOH + Cl –'
_CUO = 'CuO + H2 Cu + H2O'
_ETHENE = 'Ethene burns exothermically in oxygen to form two compounds.'
_CH4 = ('Methane reacts with steam under certain conditions to form hydrogen according to the following equation: CH4 + '
        'H2O CO + 3H2')
_DATA = '[H = 1; C = 12; molar volume at s.t.p. is 22.4 litres]'
_32G = 'When 32 g of methane is used in the reaction, calculate'



def _asking(fig, *letters):
    """A figure whose labels are asked on this card only where the card's question names them."""
    return {**fig, 'labels': [(k, m, k in letters) for k, m, _ in fig['labels']]}


# Paper figures (each opened and looked at).
_F6 = {'page': 3, 'rect': (410, 438, 528, 551),
       'alt': 'Figure 6: a triangular prism pointing to the right. A ray drawn with an arrow enters its left face '
              'level, travels to the upper sloping face at the point marked X, turns straight down to the lower sloping '
              'face, and leaves through the left face level again, travelling back to the left below the incoming ray.',
       'labels': [('X', 'the point on the upper sloping face of the prism where the ray turns downward', True)]}
_F7 = {'page': 3, 'rect': (213, 591, 445, 694),
       'alt': 'Figure 7: a convex lens standing upright on a horizontal principal axis. To its left a short upright '
              'object stands on the axis at the point marked O, and a point marked F lies on the axis between the object '
              'and the lens.',
       'labels': [('O', 'the point on the axis where the upright object stands', True),
                  ('F', 'the point marked on the axis between the object and the lens', True)]}
_TABLE5 = {'page': 4, 'rect': (105, 460, 545, 515),
           'alt': 'The paper\'s table for Q5(a): potential difference (V) 0, 1, 2, 3, 4, 5, 6; current (A) 0, 0.05, 0.10, '
                  '0.15, 0.20, 0.25, 0.30.'}
_FIG11 = {'page': 6, 'rect': (385, 55, 555, 310),
          'alt': 'Figure 11: a circuit drawn as a rectangle with a 9 V battery in its top wire. The left-hand wire holds '
                 'a switch A in its upper part and a switch B in its lower part, drawn open. Between them a wire crosses '
                 'the middle of the circuit to the right-hand wire through a parallel plate capacitor C. The bottom wire '
                 'holds a bulb, drawn as a circle with a cross in it.',
          'labels': [('A', 'the switch in the upper part of the left-hand wire, between the battery and the capacitor', True),
                     ('B', 'the switch in the lower part of the left-hand wire, between the capacitor and the bulb', True),
                     ('C', 'the parallel plate capacitor in the wire across the middle of the circuit', True)]}
_FIG17 = {'page': 8, 'rect': (445, 150, 548, 258),
          'alt': 'Figure 17: a ball-and-stick model of a water molecule: a white ball marked O on the right joined by '
                 'two sticks to two dark balls marked H, one above and one below on the left.'}
_FIG19 = {'page': 9, 'rect': (404, 46, 572, 331),
          'alt': 'Figure 19: three pieces of glassware side by side. A, on the left, a long thin glass tube with a bulb '
                 'part-way down; B, in the middle, a tall thin tube marked with a scale along its length and a tap near '
                 'its foot; C, on the right, a cone-shaped flask with a narrow neck.',
          'labels': [('A', 'the long thin tube with a bulb part-way down, on the left', True),
                     ('B', 'the tall tube marked with a scale, with a tap near its foot, in the middle', True),
                     ('C', 'the cone-shaped flask with a narrow neck, on the right', True)]}
_FIG21 = {'page': 9, 'rect': (340, 624, 556, 746),
          'alt': 'Figure 21: a test tube lying on its side, a speckled plug labelled ethanol at its closed left end and a '
                 'small lump labelled C part-way along it. A stopper closes its right end; a delivery tube runs from it '
                 'down into a trough of water and up under an upturned test tube labelled ethene, with bubbles rising in '
                 'it.',
          'labels': [('C', 'the small lump part-way along the tube lying on its side, between the ethanol and the '
                           'stopper', True)]}

LEDGER = {
    # ---------------------------------------------------------------- Q1 --
    # Figure 1 is a photograph of the ball; the ask does not need it.
    'Q1(c)': {'picture': False},
    # Line 0 is the reprint's data, "[acceleration due to gravity ...]", read as a line with the tariff "6" as its cell.
    'Q1(d)': {'question': 'A smartphone has a mass of 0.143 kg. Calculate the weight of the phone. [acceleration due to '
                          'gravity, g = 9.8 m s–2]',
              'rows': [('pt', 1, 6, {'note': 0})], 'topic': P + '0-4'},
    # Figure 2 is one of four figures down the page's right side: shown as a crop.
    'Q1(f)': {'picture': False,
              'qfigure': {'page': 2, 'rect': (440, 294, 556, 389),
                          'alt': 'Figure 2: a wave drawn as a smooth curve with two crests; above it a double-headed '
                                 'arrow labelled X runs from the top of the first crest to the top of the second.',
                          'labels': [('X', 'the distance spanned by the double-headed arrow above the wave', True)]}},
    'Q1(h)': {'topic': P + '1-2'},
    # The statement is printed in the ask.
    'Q1(i)': {'picture': False, 'topic': P + '6-4'},
    # The answer is a drawing: its two criteria ("…5", "…1") and the scheme's completed figure.
    'Q1(j)': {'rows': [('crit', 0, 5), ('crit', 1, 1)], 'picture': False,
              'qfigure': {'page': 2, 'rect': (466, 500, 532, 560),
                          'alt': 'Figure 3: a small circle with a plus sign inside it.'},
              'solution': {'page': 5, 'rect': (295, 672, 450, 802),
                           'alt': 'The marking scheme\'s Figure 3 completed: the circle with a plus sign, and five '
                                  'straight lines drawn out from its edge in different directions, each with an '
                                  'arrowhead pointing away from the circle.'}},
    # The resistors are described in the ask.
    'Q1(m)': {'picture': False},

    # ---------------------------------------------------------------- Q2 --
    'Q2(a)(ii)': {'topic': P + '0-9'},
    # (iii) to (v) are asked after "Calculate", below Figure 5's statement (the letter's "Define" is not theirs).
    'Q2(a)(iii)': {'stem': [_FIG5, 'Calculate'], 'picture': False},
    'Q2(a)(iv)': {'stem': [_FIG5, 'Calculate'], 'picture': False},
    'Q2(a)(v)': {'stem': [_FIG5, 'Calculate'], 'picture': False, 'topic': P + '0-9'},
    # A card per ask: the factors ("2×6"), the experiment ("2×3, 6, 3": apparatus "any two…2×3" from one method's items,
    # a route per method; the procedure "any one…6", one menu of the three methods' lines, each whole; the measurements
    # "any one…3", whose pendulum formula the text layer garbles (line 13 is its superscripts), shown as a crop) and the
    # precaution ("6").
    'Q2(b)': {'split': [
        {'question': 'Give two factors that affect the gravitational attraction between the sun and a planet.',
         'rows': [('any', [0], 2, [6, 6], {'sep': '/'})],
         'note': 'The scheme adds "[allow distance from sun to planet]".'},
        {'question': _EXPT,
         'rows': [('any', [3], 2, [3, 3], {'sep': ',', 'route': 'A'}),
                  ('any', [4], 2, [3, 3], {'sep': ',', 'route': 'B'}),
                  ('any', [5], 2, [3, 3], {'sep': ',', 'route': 'C'}),
                  ('any', [8, 9, 10], 1, [6], {'sep': '§'}),
                  ('crit', 12, 3, {'note': 'The scheme accepts any one of its two ways of finding g from the '
                                           'measurements, shown below: one for the pendulum, one for free fall.'})],
         'note': 'The scheme prices the apparatus "any two…2×3" from one method (a row per method), the procedure "any '
                 'one…6" and the measurements "any one…3". With no diagram it allows 3 marks at most for the '
                 'apparatus.',
         'solution': {'page': 8, 'rect': (45, 50, 555, 150),
                      'alt': 'The marking scheme\'s Measurements / Data handing. Pendulum: find g from formula '
                             'T = 2π√(l/g) or T² = 4π²l/g, or graph of T versus √l or T² versus l and find g from slope '
                             'of graph //. Free fall apparatus or freely falling object: find g using formula s = ½gt², or '
                             'graph s versus t² and find g from slope of graph. Any one…3.'}},
        {'stem': [_EXPT], 'question': 'Give one precaution necessary to ensure an accurate result.',
         'rows': [('any', [[19, 20], [21, 22, 23], [24, 25]], 1, [6], {'sep': '§'})]}],
        'picture': False, 'topic': P + '0-4'},

    # ---------------------------------------------------------------- Q3 --
    # Two asks, each its own tariff ("5, 1"; "6", "any one…6" over the two lists of conditions).
    'Q3(a)': {'split': [
        {'question': 'What is meant by the refraction of light?', 'rows': [('pt', 0, 5), ('pt', 1, 1)]},
        {'question': 'Give one difference between the conditions for refracting and reflecting light.',
         'rows': [('any', [2, [3, 4]], 1, [6])]}],
        'topic': P + '5-2'},
    # Figure 6 is one of two figures on the page: shown as a crop.
    'Q3(b)(i)': {'picture': False, 'qfigure': _F6},
    'Q3(b)(ii)': {'picture': False},
    # (i) and (ii) priced together, "first correct ...9, second correct ...3": the reader's joint. The underlined term
    # is shown in the paper's sentence.
    'Q3(c)': {'qfigure': {'page': 3, 'rect': (98, 504, 292, 525),
                          'alt': 'The paper\'s sentence for Q3(c): Real images can be formed by lenses. The words real '
                                 'images are underlined.'}},
    # The scheme's answer is a drawing: its two criteria and its completed figure.
    'Q3(d)(i)': {'rows': [('crit', 0, 9), ('crit', 1, 3, {'note': 0})], 'picture': False, 'qfigure': _asking(_F7, 'O'),
                 'solution': {'page': 9, 'rect': (55, 648, 310, 765),
                              'alt': 'The marking scheme\'s Figure 7 completed: from the top of the object at O three '
                                     'rays run to the lens. One travels parallel to the axis and is bent down through the '
                                     'lens to cross the axis; one passes straight through the centre of the lens; one '
                                     'passes through F and leaves the lens parallel to the axis below it. Beyond the lens '
                                     'they meet below the axis at the tip of a downward arrow, the image.'}},

    # ---------------------------------------------------------------- Q4 --
    # A card per ask, each its own tariff: Boyle's law ("5, 1"), the experiment ("6×3": the apparatus "…3" each, the
    # procedure "any two…2×3", the measurements "any one…3"), the balloon ("3×3"), Charles's law ("5, 3, 1", two
    # routes, "or" between them; each part's trailing "//" cut off), the assumptions ("2×6"), the ideal gas ("2×3") and
    # the volume at 0 K ("6"). Figure 8 is a photograph; the ask gives its figures.
    'Q4': {'split': [
        {'stem': ['In the seventeenth century, the Irish scientist, Robert Boyle, investigated the relationship '
                  'between pressure and volume of a gas.'],
         'question': 'State Boyle’s law.', 'rows': [('pt', 0, 5), ('pt', 1, 1)]},
        {'stem': ['In the seventeenth century, the Irish scientist, Robert Boyle, investigated the relationship '
                  'between pressure and volume of a gas.'],
         'question': 'Describe an experiment to investigate Boyle’s law.',
         'rows': [('crit', 3, 3), ('crit', 4, 3), ('crit', 5, 3, {'note': 0}), ('any', [7, 8, 9], 2, [3, 3]),
                  ('pt', 12, 3, {'note': 'The scheme prices this line "any one…3".'})],
         'note': 'The scheme prices the apparatus shown in the diagram "…3" for each of three items, the procedure "any '
                 'two…2×3" and the measurements "any one…3".'},
        {'stem': ['Figure 8 shows a deflated balloon and an aerosol can containing compressed air at a pressure of '
                  '400 kPa.'],
         'question': 'If 300 cm3 of compressed air from the can were released into the balloon, which was then '
                     'sealed, calculate the final volume of the balloon at a pressure of 100 kPa at the same '
                     'temperature.',
         'rows': [('pt', 14, 3), ('pt', 15, 3), ('pt', 16, 3, {'note': 1})]},
        {'stem': ['In the eighteenth century, the French scientist, Jacques Charles, investigated the relationship '
                  'between volume and temperature of a gas.'],
         'question': 'State Charles’s law.',
         'rows': [('pt', [17, 18], 5, {'piece': 1, 'route': 'A'}), ('pt', 19, 3, {'piece': 1, 'route': 'A'}),
                  ('pt', 20, 1, {'route': 'A'}),
                  ('pt', 22, 5, {'piece': 1, 'route': 'B'}), ('pt', 23, 3, {'piece': 1, 'route': 'B'}),
                  ('pt', 24, 1, {'route': 'B'})]},
        {'stem': ['Both of these gas laws were later explained by the kinetic theory of gases.'],
         'question': 'Give two assumptions of the kinetic theory of gases.',
         'rows': [('any', [[25, 26, 27, 28]], 2, [6, 6], {'sep': '/'})]},
        {'question': 'What is meant by the ideal gas?', 'rows': [('pt', 30, 3), ('pt', 31, 3)]},
        {'stem': ['One mole of the ideal gas at standard pressure occupies 22.4 litres at 0 °C (273 K).'],
         'question': 'State the volume theoretically occupied by the gas at a temperature of –273 °C (0 K).',
         'rows': [('pt', 32, 6, {'note': 2})]}],
        'picture': False, 'topic': P + '1-3'},

    # ---------------------------------------------------------------- Q5 --
    # The statement ("4×3"), the graph ("5×3", the data shown, the scheme's graph after the reveal) and the conclusion
    # with its reason ("2×3"), a card each.
    'Q5(a)': {'split': [
        {'stem': ['The following terms are used to state Ohm’s law : proportional constant current potential '
                  'difference'],
         'question': 'Using the terms above copy and complete the following statement of Ohm’s law. ‘The …………in a '
                     'conductor is directly …………to the …………between its ends at a ………… temperature.’',
         'rows': [('pt', 0, 3), ('pt', 1, 3), ('pt', 2, 3), ('pt', 3, 3)]},
        {'stem': [_OHM], 'question': 'Draw a graph (on graph paper) of current (y-axis) against potential difference '
                                     '(x-axis).',
         'rows': [('crit', 4, 3), ('crit', 5, 3), ('crit', 6, 3), ('crit', 7, 3), ('crit', 8, 3, {'note': 0})],
         'qfigure': _TABLE5,
         'solution': {'page': 13, 'rect': (110, 395, 490, 616),
                      'alt': 'The marking scheme\'s graph of current (A), 0 to 0.35, against potential difference (V), '
                             '0 to 7: seven points from (0, 0) to (6, 0.3) on a straight line through the origin.'}},
        {'stem': [_OHM], 'question': 'Do you think that the data shows that the metallic conductor obeys Ohm’s law? '
                                     'Give a reason for your answer.',
         'rows': [('pt', 9, 3), ('pt', 10, 3)], 'qfigure': _TABLE5}],
        'picture': False, 'topic': P + '6-11'},
    # The energy change ("5, 1") and the current ("2×3"), a card each. Figure 9 is a photograph.
    'Q5(b)': {'split': [
        {'stem': [_VAC], 'question': 'State an energy change that takes place during its use.',
         'rows': [('pt', 0, 5), ('pt', 1, 1)]},
        {'stem': [_VAC], 'question': 'Calculate the current drawn by the vacuum cleaner at full power.',
         'rows': [('pt', 2, 3), ('pt', 3, 3, {'note': 0})]}],
        'picture': False, 'topic': P + '6-12'},
    'Q5(b)(i)': {'stem': [_VAC, _WEEK], 'picture': False, 'topic': P + '6-13'},
    # The cost ("6") and the two asks after (ii)'s (12), priced together ("first correct…6, second correct …3"); the
    # census files them with (ii).
    'Q5(b)(ii)': {'split': [
        {'stem': [_VAC, _WEEK], 'question': 'If the cost of each unit was 20 cent, calculate the cost involved.',
         'rows': [('pt', 0, 6, {'note': 0})], 'topic': P + '6-13'},
        {'stem': [], 'question': 'Explain why electrical power is transmitted over long distances at high voltages. '
                                 'Name the device that can change the voltage of an a.c. supply.',
         'rows': [('any', [[1, 2], 3], 2, [6, 3])],
         'note': 'The scheme prices the two asks together, "first correct…6, second correct …3".',
         'topic': P + '6-18'}],
        'picture': False},

    # ---------------------------------------------------------------- Q6 --
    # Three wordings side by side, "//" between them, each part "…3": each a route.
    'Q6(a)(i)': {'rows': [('pt', 0, 3, {'piece': 1, 'route': 'A'}), ('pt', 1, 3, {'piece': 1, 'route': 'A'}),
                          ('pt', 0, 3, {'piece': 2, 'route': 'B'}), ('pt', 1, 3, {'piece': 2, 'route': 'B'}),
                          ('pt', 0, 3, {'piece': 3, 'route': 'C'}),
                          ('pt', 1, 3, {'piece': 3, 'route': 'C', 'note': 0})]},
    'Q6(a)(ii)': {'rows': [('pt', 0, 3, {'piece': 1, 'route': 'A'}), ('pt', 1, 3, {'piece': 1, 'route': 'A'}),
                           ('pt', 0, 3, {'piece': 2, 'route': 'B'}), ('pt', 1, 3, {'piece': 2, 'route': 'B'}),
                           ('pt', 0, 3, {'piece': 3, 'route': 'C'}),
                           ('pt', 1, 3, {'piece': 3, 'route': 'C', 'note': 0})]},
    'Q6(a)(iii)': {'picture': False},
    # Figure 10 (the graph the ask reads) shown as a crop.
    'Q6(a)(iv)': {'picture': False,
                  'qfigure': {'page': 5, 'rect': (90, 322, 515, 606),
                              'alt': 'Figure 10: a graph of velocity (m s⁻¹), 0 to 18, against time (s), 0 to 30. A '
                                     'straight line rises from the origin to a velocity of 16.5 at 5.5 s, then runs level '
                                     'to 30 s. A running horse and a finishing post are drawn above the line.'}},
    'Q6(a)(v)': {'picture': False},
    'Q6(a)(vi)': {'picture': False},
    # Five asks, each its own tariff, cut by the reader. "…cannot be deflected by these means?" leans on the ask before
    # it: that ask is its stem.
    'Q6(b)': {'split': 'asks',
              'groups': [{}, {'topic': P + '7-8'}, {}, {'stem': []},
                         {'stem': ['Give two ways to deflect charged radiations from radioactive materials.']}]},
    # A card per ask, each its own tariff. The definition in three wordings side by side, "//" between them: routes.
    # The charges are drawn (the scheme's completed figure shown); Figure 11 shown as a crop for the switches.
    'Q6(c)': {'split': [
        {'question': 'Define capacitance.',
         'rows': [('pt', 0, 3, {'piece': 1, 'route': 'A'}), ('pt', 1, 3, {'piece': 1, 'route': 'A'}),
                  ('pt', 0, 3, {'piece': 2, 'route': 'B'}), ('pt', 1, 3, {'piece': 2, 'route': 'B'}),
                  ('pt', 0, 3, {'piece': 3, 'route': 'C'}), ('pt', 1, 3, {'piece': 3, 'route': 'C', 'note': 0})]},
        {'question': 'State the SI unit of capacitance.', 'rows': [('pt', 2, 6)]},
        {'question': 'Which property of a capacitor allows it to be used in a flash light circuit of a camera?',
         'rows': [('pt', 3, 3)]},
        {'stem': [_F11], 'question': 'Copy the circuit and show the distribution of charges on the plates of the '
                                     'capacitor C.',
         'rows': [('crit', 4, 3), ('crit', 5, 3, {'note': 1})], 'qfigure': _asking(_FIG11, 'C'),
         'solution': {'page': 16, 'rect': (300, 272, 500, 535),
                      'alt': 'The marking scheme\'s Figure 11 completed: the same circuit, with four plus signs beside '
                             'the left plate of the capacitor C and four minus signs beside its right plate.'}},
        {'stem': [_F11], 'question': 'What happens when switch A is then opened and switch B is closed?',
         'rows': [('pt', 6, 6)], 'qfigure': _asking(_FIG11, 'A', 'B')},
        {'stem': ['A capacitor connected to a 9 V battery has a charge of 1.5 × 10–6 C.'],
         'question': 'Calculate its capacitance.', 'rows': [('pt', 7, 3), ('pt', 8, 3)]}],
        'picture': False, 'topic': P + '6-7'},
    # The six romans priced together, "first two correct …2×9, third correct …6, last three correct…3×3": the reader's
    # joint. Figure 13 (labels A and M) shown as a crop; Figure 12 is a photograph of Einstein.
    'Q6(d)': {'picture': False,
              'qfigure': {'page': 6, 'rect': (385, 544, 565, 795),
                          'alt': 'Figure 13: a lamp at the top left shines dashed rays down onto a flat plate M. A '
                                 'rod runs down from the plate through a small block into a round case A standing on a '
                                 'base; inside the case a short line slants out from the foot of the rod.',
                          'labels': [('A', 'the round instrument below the plate, standing on a base', True),
                                     ('M', 'the flat plate on top of the instrument, under the lamp', True)]}},

    # ---------------------------------------------------------------- Q7 --
    # Figure 14 is a photograph of the chip.
    'Q7(a)': {'picture': False},
    'Q7(d)': {'topic': P + '8-0'},
    # The scheme draws the orbital.
    'Q7(b)': {'solution': {'page': 18, 'rect': (240, 155, 430, 222),
                           'alt': 'The marking scheme\'s drawing of a p orbital: a figure of eight lying on its side, two '
                                  'loops meeting at a point in the middle.'}},
    # The nuclide's symbol is lost in the paper's text layer ("argon,? 18"): the words up to it, the symbol shown.
    'Q7(e)': {'question': 'How many (i) protons, (ii) neutrons, are there in an atom of argon,',
              'qfigure': {'page': 7, 'rect': (424, 297, 460, 322),
                          'alt': 'The paper\'s symbol for the argon atom: Ar with 40 written above and 18 below on its '
                                 'left, followed by a question mark.'}},
    'Q7(f)': {'picture': False},
    # Line 0 is the paper's skeleton equation read as a line with the tariff "2×3" as its cell.
    'Q7(i)': {'question': 'Copy, complete and balance the following equation. Zn + ____ ZnCl2 + H2',
              'rows': [('pt', 1, 3), ('pt', 2, 3)], 'picture': False},
    'Q7(j)': {'picture': False},
    'Q7(m)': {'topic': P + '8-3'},
    # Line 0 is the paper's data, "[Avogadro constant ...]", read as a line with the tariff "6" as its cell. Figure 15
    # is a photograph of the balloons.
    'Q7(k)': {'question': 'Calculate the number of atoms in the 9 moles of helium inside the balloons shown in Figure '
                          '15. [Avogadro constant = 6.0 1023 mol–1]',
              'rows': [('pt', 1, 6, {'note': 0})], 'picture': False},
    # The scheme draws two structures and rewords the ask ("Draw the symbol used to represent ...").
    'Q7(n)': {'question': 'Draw the structure of the benzene molecule.',
              'rows': [('ask', 6, {'note': 'The scheme draws two structures, shown below, "/" between them, and adds '
                                           '"[allow cyclohexane structure…3]".'})],
              'solution': {'page': 19, 'rect': (110, 285, 320, 355),
                           'alt': 'The marking scheme\'s two drawings, a slash between them. Left: a regular hexagon. '
                                  'Right: a regular hexagon with a short line drawn inside three of its sides, every '
                                  'other side.'}},
    # The scheme draws the answer: Figure 16 completed.
    'Q7(o)': {'rows': [('ask', 6)], 'picture': False,
              'qfigure': {'page': 7, 'rect': (415, 655, 530, 762),
                          'alt': 'Figure 16: a structural formula. A carbon atom C is joined to an H on its left by a '
                                 'single line, to an O above it by a double line, and to an O below right by a single '
                                 'line; that O is joined to an H on its right.'},
              'solution': {'page': 19, 'rect': (290, 460, 445, 580),
                           'alt': 'The marking scheme\'s Figure 16 completed: the same structural formula with a circle '
                                  'drawn round the H joined to the lower O.'}},

    # ---------------------------------------------------------------- Q8 --
    # The census holds Q8(a) whole; (i), (ii) and (iii) are printed inside its sentences, each its own tariff ("6"),
    # a card each at its roman. The electron configuration (the scheme's "(iv)", "2×3") is the letter's.
    'Q8(a)': {'split': [{'question': 'Define (i) atomic number,', 'rows': [('pt', 0, 6, {'note': 0})], 'roman': 'i'}]},
    # (iii) is read into (ii)'s unit; its nuclide's symbol is shown (the paper's text layer sets it apart).
    'Q8(a)(ii)': {'split': [
        {'stem': ['Define'], 'question': 'mass number, of an element.', 'rows': [('pt', [0, 1], 6)], 'roman': 'ii'},
        {'stem': ['State'], 'question': 'the atomic number of an atom of oxygen,', 'rows': [('pt', 2, 6)],
         'roman': 'iii',
         'qfigure': {'page': 8, 'rect': (354, 68, 378, 94),
                     'alt': 'The paper\'s symbol for the oxygen atom: O with 16 written above and 8 below on its left, '
                            'followed by a full stop.'}}]},
    'Q8(a)(iv)': {'split': [
        {'question': 'Write the electron configuration (s, p) for an atom of oxygen.',
         'rows': [('pt', 0, 3), ('pt', 1, 3, {'note': 0})], 'at': 'Q8(a)'}]},
    # The definition ("2×3") and the explanation ("6"), a card each.
    'Q8(b)': {'split': [
        {'question': 'Define electronegativity.', 'rows': [('pt', 0, 3), ('pt', 1, 3, {'note': 0})]},
        {'question': 'Use electronegativity values (page 81 of the Formulae and Tables booklet) to explain why the '
                     'bonding in a water molecule is not pure covalent.', 'rows': [('pt', 2, 6, {'note': 1})]}],
        'picture': False, 'topic': P + '8-1'},
    # The charges are drawn on Figure 17 (the scheme's completed figure shown).
    'Q8(b)(i)': {'stem': [_F17, 'Copy the diagram into your answerbook and show the location of'], 'picture': False,
                 'topic': P + '8-1',
                 'qfigure': _FIG17,
                 'solution': {'page': 20, 'rect': (325, 530, 485, 652),
                              'alt': 'The marking scheme\'s Figure 17 completed: the water molecule with δ+ written '
                                     'beside the upper H and δ– beside the O.'}},
    # (ii) ("3", its item of the "2×3" over both charges) and the shape ("6"), printed after (ii) before the (12).
    'Q8(b)(ii)': {'split': [
        {'stem': [_F17, 'Copy the diagram into your answerbook and show the location of'],
         'question': 'a partial positive charge.', 'rows': [('pt', 0, 3)], 'qfigure': _FIG17,
         'solution': {'page': 20, 'rect': (325, 530, 485, 652),
                      'alt': 'The marking scheme\'s Figure 17 completed: the water molecule with δ+ written beside the '
                             'upper H and δ– beside the O.'}},
        {'stem': [_F17], 'question': 'State the shape of a molecule of water.', 'rows': [('pt', 1, 6, {'note': 0})]}],
        'picture': False, 'topic': P + '8-1'},
    # Four asks, one tariff "9, 3×3" and one closing "[9 + 3 + 3 + 3]", one addend per answer (each answer wraps onto
    # a second line). Figure 18 is a photograph.
    'Q8(c)': {'rows': [('pt', [0, 1], 9), ('pt', [2, 3], 3), ('pt', 4, 3), ('pt', 5, 3)], 'picture': False},

    # ---------------------------------------------------------------- Q9 --
    # The census holds Q9(a) whole; (i) and (ii) each print their own "…3" lines (the "4×3" over both), (iii) its
    # "[5 + 1]" and (iv) its "…3" (the "5, 1, 3" over both): a card each at its roman.
    'Q9(a)(i)': {'question': 'What is (i) an acid,', 'rows': [('pt', 0, 3), ('pt', 1, 3, {'note': 0})]},
    'Q9(a)(ii)': {'stem': ['What is'], 'question': 'a base, according to the Brønsted-Lowry theory?',
                  'rows': [('pt', 0, 3), ('pt', 1, 3, {'note': 0})]},
    'Q9(a)(iii)': {'stem': [_ACIDS], 'question': 'Identify (iii) two bases,',
                   'rows': [('pt', 0, 5, {'piece': 2, 'sep': ')'}), ('pt', 1, 1, {'note': 0})], 'picture': False},
    'Q9(a)(iv)': {'stem': [_ACIDS, 'Identify'], 'question': 'one acid-base pair, in the following equation.',
                  'rows': [('pt', 0, 3)], 'picture': False},
    # The pH asks the paper prints after (iv), in Q9(a) before its "(12)" (LETTERS: the scheme letters them "(b)"),
    # read as the letter's own asks: a card each on its own tariff ("6", "5, 1"). The "4×3" is (i) and (ii)'s.
    'Q9(a)': {'split': [
        {'question': 'Define pH.', 'rows': [('pt', [0, 1], 6, {'note': 0})]},
        {'question': 'Calculate the pH of a 0.025 M solution of nitric acid (HNO3).',
         'rows': [('pt', 2, 5), ('pt', 3, 1)]}],
        'shared': {'4×3': 'printed beside the letter\'s opening over (i) and (ii), carded at each roman ("…3" lines)'},
        'picture': False, 'topic': P + '8-2'},
    # Four asks each its own tariff ("6"), the last two priced together ("first correct…6, second correct …3").
    'Q9(b)': {'split': [
        {'question': 'Define reduction, in terms of electron transfer.', 'rows': [('pt', 0, 6, {'note': 0})]},
        {'question': 'What other chemical process always occurs at the same time as reduction?',
         'rows': [('pt', 1, 6, {'note': 1})]},
        {'stem': [_CUO], 'question': 'Identify the substance reduced in the following reaction.',
         'rows': [('pt', 2, 6)]},
        {'stem': [_CUO], 'question': 'What would you observe during this reaction?', 'rows': [('pt', 3, 6)]},
        {'question': 'Name the electrical process used to extract metals form their ores. At which electrode does '
                     'reduction occur during this process?',
         'rows': [('any', [4, 5], 2, [6, 3])],
         'note': 'The scheme prices the two asks together, "first correct…6, second correct …3", and adds "[allow anode '
                 'or positive …max 3]".'}],
        'picture': False, 'topic': P + '8-3'},

    # ---------------------------------------------------------------- Q10 --
    # Figure 19 (A, B, C) is shown as a crop on the parts that name its glassware; the others need no figure.
    'Q10(a)': {'picture': False},
    'Q10(b)': {'picture': False, 'qfigure': _asking(_FIG19, 'A', 'B', 'C')},
    'Q10(c)': {'picture': False},
    'Q10(d)': {'picture': False},
    'Q10(e)': {'picture': False, 'qfigure': _asking(_FIG19, 'A')},
    # The scheme prints the tariff "3" beside the ask and no mark at the end of its answer line.
    'Q10(f)': {'rows': [('pt', [0, 1], 3, {'note': 'The scheme prints the tariff 3 beside this question and no mark '
                                                   'at the end of its answer line.'})],
               'picture': False, 'qfigure': _asking(_FIG19, 'B')},
    'Q10(g)': {'picture': False, 'qfigure': _asking(_FIG19, 'C')},
    # The formula is two stacked fractions the text layer garbles (line 1, "1 2", is their subscripts): its substituted
    # form is the row and the working is shown.
    'Q10(h)': {'rows': [('pt', 0, 6, {'piece': 2, 'sep': ' / ',
                                      'note': 'The scheme also accepts the formula written in symbols; its working is '
                                              'shown below.'}),
                        ('pt', 2, 3)],
               'picture': False,
               'solution': {'page': 23, 'rect': (45, 564, 545, 609),
                            'alt': 'The marking scheme\'s working: V1M1/n1 = V2M2/n2 / (19.6 × 0.18)/1 = (25 × M2)/1, '
                                   '…6; (M2 =) 0.14 – 0.14112 (mol/l), …3.'}},
    'Q10(i)': {'picture': False},
    'Q10(j)': {'picture': False},

    # ---------------------------------------------------------------- Q11 --
    # Four asks cut by the reader at the paper's subtotals; Figure 20 is a photograph of the bag. "this structural
    # difference" leans on the ask before it: that ask is its stem.
    'Q11(a)': {'groups': [{'picture': False}, {'picture': False}, {'picture': False},
                          {'picture': False,
                           'stem': ['Ethane (C2H6) is another hydrocarbon gas whose molecules also contain two carbon '
                                    'atoms.', 'What is the structural difference between an ethene molecule and an '
                                    'ethane molecule?']}]},
    # Figure 21 (solid C) shown as a crop.
    'Q11(b)': {'picture': False, 'qfigure': _asking(_FIG21, 'C')},
    'Q11(b)(i)': {'picture': False, 'qfigure': _asking(_FIG21)},
    'Q11(b)(ii)': {'picture': False, 'qfigure': _asking(_FIG21)},
    # Three asks, each its own tariff ("6", "2×6", "6"). The scheme says "burning", the paper "glowing".
    'Q11(c)': {'split': [
        {'stem': [_ETHENE], 'question': 'What is meant by an exothermic reaction?', 'rows': [('pt', 0, 6)],
         'topic': P + '8-5'},
        {'stem': [_ETHENE], 'question': 'Identify the two compounds formed.', 'rows': [('pt', 1, 6), ('pt', 2, 6)]},
        {'stem': [_ETHENE], 'question': 'What type of flame is observed when a test tube of ethene is tested with a '
                                        'glowing wooden splint?', 'rows': [('pt', 3, 6)]}],
        'picture': False, 'topic': P + '8-4'},

    # ---------------------------------------------------------------- Q12 --
    # Two asks, each its own tariff ("6", "6").
    'Q12(a)': {'split': [
        {'stem': [_CH4], 'question': 'Give one commercial use for hydrogen.', 'rows': [('pt', [0, 1], 6)]},
        {'question': 'What is meant by a mole of a substance?', 'rows': [('pt', [2, 3], 6)]}],
        'picture': False, 'topic': P + '8-5'},
    # The equation, the data printed after (iii)'s (21), and "When 32 g ..., calculate" (the letter's asks are not
    # theirs).
    'Q12(a)(i)': {'stem': [_CH4, _DATA, _32G], 'picture': False, 'topic': P + '8-5'},
    'Q12(a)(ii)': {'stem': [_CH4, _DATA, _32G], 'picture': False, 'topic': P + '8-5'},
    'Q12(a)(iii)': {'stem': [_CH4, _DATA, _32G], 'question': 'the volume occupied at s.t.p. by the hydrogen gas produced.',
                    'picture': False, 'topic': P + '8-5'},
    # Figure 22 (liquid A, solid B) shown as a crop where the ask names them.
    'Q12(b)(i)': {'picture': False,
                  'qfigure': {'page': 10, 'rect': (125, 360, 452, 626),
                              'alt': 'Figure 22: a funnel with a tap, holding liquid A, fitted into the neck of a '
                                     'cone-shaped flask with solid B at its bottom. A delivery tube from the flask\'s side '
                                     'arm runs down into a trough of water and up under an upturned test tube labelled '
                                     'oxygen, with bubbles rising in it.',
                              'labels': [('A', 'the liquid in the funnel with a tap, above the flask', True),
                                         ('B', 'the solid at the bottom of the flask', True)]}},
    'Q12(b)(ii)': {'picture': False},
    'Q12(b)(iii)': {'picture': False},
    'Q12(b)(iv)': {'picture': False},
    'Q12(b)(v)': {'picture': False},
    # The matching ("3×6, 3×3": "first three correct ...3×6, second three correct... 3×3", six of the seven priced) and
    # the isotopes ("2×3"). The scheme rewords the table: the words are the paper's, the table shown.
    'Q12(c)': {'split': [
        {'stem': ['Consider the descriptions in the table.'],
         'question': 'In your answerbook match each term below with its description (A to G above). proton electron '
                     'alkali metals amphoteric neutral oxide noble gas',
         'rows': [('any', [0, 1, 2, 3, 4, 5, 6], 6, [6, 6, 6, 3, 3, 3])],
         'note': 'The scheme prices the matching "first three correct ...3×6, second three correct... 3×3": six of the '
                 'seven matches are marked.',
         'qfigure': {'page': 11, 'rect': (102, 108, 530, 298),
                     'alt': 'The paper\'s table for Q12(c): seven descriptions lettered A to G. A, a substance capable of '
                            'acting as an acid or as a base in a reaction; B, an element in group 18 of the periodic '
                            'table; C, a group of very reactive elements; D, a substance which does not cause litmus '
                            'solutions to change colour; E, a binary compound containing the eighth element in the '
                            'periodic table; F, a subatomic particle found in the nucleus of every atom; G, a subatomic '
                            'particle with a negative charge.'}},
        {'question': 'What are isotopes of an element?', 'rows': [('pt', [8, 9], 3), ('pt', 10, 3)]}],
        'picture': False, 'topic': P + '8-0'},
}

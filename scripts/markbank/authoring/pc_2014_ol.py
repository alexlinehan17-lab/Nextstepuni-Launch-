"""Physics and Chemistry 2014 Ordinary Level: the units the scheme's cells do not settle on their own.

Read against the scheme (2014-ol.pdf, 28 pages, marking pages 4 to 26, the older layout: the question reprinted in
bold with its tariff at the right margin, each answer line priced at its end "…3") and the paper (12 pages), each
region rendered and looked at on 12 December 2026. Every row is a line, or a piece of a line, the scheme prints;
every mark is the scheme's cell.

Parts holding several asks each priced with its own tariff are one card per ask (rulings of 10 Dec 2026): a 'split'
list gives each card's words, lifted from the paper, and its rows. An ask that only points back ("Explain your
answer.") stays on the card of the ask it explains. Romans printed inside a sentence of a letter the census holds whole
(Q8(a), Q8(b), Q9(a), Q9(b), Q12(b)) are a card each where each prints its own marks (census convention of 12 Dec
2026); romans one closing prices together ("first correct…9, second correct...3") are one card, a claimable menu with
the closing's steps, filed at the letter or question ('at'). Where one closing caps several asks ("first part correct
...9 max, second part ...6 max, third part correct ...3", Q2) the asks are one card on the paper's printed mark.
"""
P = 'physics-and-chemistry-'

# Paper figures and lines (each crop opened and looked at).
_Q1C = {'page': 2, 'rect': (98, 192, 400, 232),
        'alt': 'The paper\'s line for Q1(c): In the equation F = G m1 m2 over d squared, set as a fraction, what does d '
               'represent?'}
_FIG1 = {'page': 2, 'rect': (410, 190, 545, 268),
         'alt': 'Figure 1: a ray drawn with an arrow coming down from the upper left onto a flat mirror, drawn as a '
                'horizontal line hatched on its underside.'}
_FIG2 = {'page': 2, 'rect': (420, 280, 550, 378),
         'alt': 'Figure 2: a wave drawn as a smooth curve; a double-headed arrow labelled A runs above it from the top '
                'of one crest to the top of the next.',
         'labels': [('A', 'the distance spanned by the double-headed arrow, from one crest to the next', True)]}
_FIG3 = {'page': 2, 'rect': (440, 490, 530, 550),
         'alt': 'Figure 3: a small circle with a plus sign inside it.'}
_FIG6 = {'page': 3, 'rect': (378, 460, 570, 611),
         'alt': 'Figure 6: a rectangular glass block on a sheet of paper. A ray with an arrow comes down from the upper '
                'left to the top face of the block, where a dotted normal is drawn; the angle between the ray and the '
                'normal outside the block is marked A and the angle inside the block is marked B. The ray bends '
                'towards the normal, crosses the block and leaves its bottom face.',
         'labels': [('A', 'the angle between the incoming ray and the normal, above the block', True),
                    ('B', 'the angle between the ray inside the block and the normal', True)]}
_FIG7 = {'page': 3, 'rect': (392, 614, 545, 700),
         'alt': 'Figure 7: a right-angled triangular prism. A ray with an arrow enters its vertical left face level, '
                'travels to the sloping face at the point marked X, and turns straight down to leave through the '
                'bottom face.',
         'labels': [('X', 'the point on the sloping face of the prism where the ray turns downward', True)]}
_FIG8 = {'page': 3, 'rect': (385, 700, 545, 787),
         'alt': 'Figure 8: a convex lens standing upright on a horizontal principal axis. To its left an upright arrow, '
                'the object, stands on the axis at the point marked O, and a point marked F lies on the axis between '
                'the object and the lens.',
         'labels': [('O', 'the point on the axis where the upright object stands', True),
                    ('F', 'the point marked on the axis between the object and the lens', True)]}
_FIG9 = {'page': 4, 'rect': (95, 470, 515, 558),
         'alt': 'Figure 9: on the left, A, a 2 Ω resistor and a 6 Ω resistor one after the other in one line; on the '
                'right, B, a 2 Ω resistor and a 6 Ω resistor in two branches, one above the other, joined at a dot at '
                'each end.',
         'labels': [('A', 'the two resistors one after the other, on the left', True),
                    ('B', 'the two resistors in two branches, on the right', True)]}
_TABLE6B = {'page': 5, 'rect': (98, 452, 552, 632),
            'alt': 'The paper\'s table for Q6(b): seven descriptions lettered A to G. A, radiation detected by a heat '
                   'sensor; B, a group of waves with a common speed of 3 × 10⁸ m s⁻¹; C, a wave in which particles of '
                   'the medium vibrate parallel to the direction in which the wave travels; D, formation of a new wave '
                   'when two waves with a similar frequency meet; E, release of electrons from a metal surface when '
                   'light shines on the metal; F, separation of white light into its component colours; G, spreading '
                   'out of waves around an obstacle.'}
_FIG11 = {'page': 6, 'rect': (250, 92, 345, 252),
          'alt': 'Figure 11: two upright parallel plates side by side, the left plate marked with a column of plus signs '
                 'and the right plate with a column of minus signs.'}
_FIG14 = {'page': 8, 'rect': (388, 250, 560, 400),
          'alt': 'Figure 14: the outer electrons in a molecule of ammonia: a circle marked N overlapping three circles '
                 'marked H, to its left, right and below; a pair of dots sits in each overlap and one more pair of dots '
                 'sits on the N circle at the top, where no H circle overlaps.'}
_FIG18 = {'page': 10, 'rect': (352, 477, 560, 640),
          'alt': 'Figure 18: a dropping funnel with a tap, its liquid labelled A, fitted into the neck of a cone-shaped '
                 'flask with a dark solid labelled B on its bottom. A delivery tube from the flask\'s side arm runs '
                 'down into a trough of water and up under an upturned test tube labelled oxygen gas, with bubbles '
                 'rising in it.',
          'labels': [('A', 'the liquid in the dropping funnel above the flask', True),
                     ('B', 'the dark solid on the bottom of the flask', True)]}
_NUCLIDE = {'page': 8, 'rect': (98, 73, 520, 100),
            'alt': 'The paper\'s line for Q8(a): State (iii) the atomic number, (iv) the number of neutrons, in an atom '
                   'of fluorine, F with mass number 19 written above and atomic number 9 below on its left.'}


def _asking(fig, *letters):
    """A figure whose labels are asked on this card only where the card's question names them."""
    return {**fig, 'labels': [(k, m, k in letters) for k, m, _ in fig['labels']]}


# (The paper sets a mark of the helicopter drawing, "“", inside the first sentence: its two halves are lifted apart.)
_HAY = ['During a spell of freezing weather a helicopter was', 'sent to drop bales of hay to stranded animals on a farm.',
        'Figure 5 shows the helicopter hovering 70 m above the ground releasing a bale of hay of mass 20 kg. The bale '
        'was thrown with an initial downward velocity of 2 m s–1.']
_G = '[Acceleration due to gravity, g = 9.8 m s–2 ]'
_SNELL = ('A student recorded the following data when investigating Snell’s law using a glass block placed on a sheet '
          'of paper and a ray of light, as shown in Figure 6.')
_SUITCASES = ['Figure 10 shows a large suitcase of mass 20 kg moving on a smooth surface in a straight line at a '
              'constant velocity of 0.8 m s–1 towards a smaller stationary suitcase of mass 10 kg.',
              'After the collision the smaller suitcase moves with a velocity of 1.2 m s–1.', 'Calculate']
_TITRE = 'An acid-base titration was carried out to find the concentration of a solution of sodium hydroxide (NaOH) ' \
         'using a standard solution of hydrochloric acid (HCl).'
_FES = ['The equation for the reaction between iron and sulfur is as follows: Fe + S → FeS', '[S = 32; Fe = 56]',
        'When 84 g of iron reacted with sulfur according to the equation above, calculate']
_OCTANE = 'Octane (C8H18) burns in air according to the equation: 2C8H18 + 25O2 → 16CO2 + 18H2O ∆H = –10 940 kJ'

LEDGER = {
    # ---------------------------------------------------------------- Q1 --
    'Q1(a)': {'topic': P + '0-2'},
    # The paper's text layer sets the fraction Gm1m2/d² flat: the line is shown. Line 0, "d²", is the reprint's
    # fraction read as a line.
    'Q1(c)': {'rows': [('pt', 1, 6)], 'qfigure': _Q1C,
              'topic': P + '0-4'},
    # The answer is a ray drawn on the figure: the figure, and the scheme's completed figure.
    'Q1(d)': {'question': 'Figure 1 shows a ray of light approaching a mirror. Copy the diagram to show the path of the '
                          'ray after striking the mirror.',
              'rows': [('crit', 0, 6)], 'picture': False, 'qfigure': _FIG1,
              'solution': {'page': 4, 'rect': (320, 404, 480, 510),
                           'alt': 'The marking scheme\'s Figure 1 completed: the ray comes down onto the mirror from the '
                                  'upper left and a reflected ray leaves the same point up to the right at the same '
                                  'angle, with an arrow.'},
              'topic': P + '5-0'},
    # The reprint is not found (the scheme underlines "one"): the paper's words. A list "any one…6".
    'Q1(e)': {'question': 'Give one use for a concave mirror.', 'rows': [('any', [0], 1, [6], {'sep': ','})],
              'note': 'The scheme adds "[correct use for a convex mirror or convex lens allow...3]".', 'topic': P + '5-1'},
    # Figure 2 is one of four figures down the page's right side: shown as a crop.
    'Q1(f)': {'picture': False, 'qfigure': _FIG2},
    # The assumptions are one list, "/" between them, "any two…2×3".
    'Q1(h)': {'rows': [('any', [[0, 1, 2, 3]], 2, [3, 3], {'sep': '/'})], 'topic': P + '1-3'},
    # The statement is printed in the ask.
    'Q1(i)': {'picture': False, 'topic': P + '6-4'},
    # The answer is a drawing: its two criteria ("…5", "…1") and the scheme's completed figure.
    'Q1(j)': {'question': 'Figure 3 shows an isolated positively-charged conductor. Sketch the electric field pattern '
                          'around the conductor.',
              'rows': [('crit', 0, 5), ('crit', 1, 1)], 'picture': False, 'qfigure': _FIG3,
              'solution': {'page': 5, 'rect': (345, 284, 505, 436),
                           'alt': 'The marking scheme\'s Figure 3 completed: the circle with a plus sign, and eight '
                                  'straight lines drawn out from its edge in all directions, each with an arrowhead '
                                  'pointing away from the circle.'},
              'topic': P + '6-5'},
    # Figure 4 is a photograph of the plug; the ask names the fuse. A list "any one…6".
    'Q1(k)': {'rows': [('any', [0], 1, [6], {'sep': ','})], 'picture': False},
    'Q1(l)': {'rows': [('any', [0], 1, [6], {'sep': ','})]},
    'Q1(m)': {'topic': P + '6-12'},

    # ---------------------------------------------------------------- Q2 --
    # The units of (i) and (ii), priced together "first correct ...5, second correct ...1": one card, a menu, filed at
    # the question (Q2(ii)'s line is read from its unit).
    'Q2(i)': {'split': [
        {'stem': [], 'question': 'Give the SI unit of (i) mass, (ii) weight.',
         'rows': [('any', [0, {'unit': 'Q2(ii)', 'line': 0}], 2, [5, 1])],
         'note': 'The scheme prices the two units "first correct ...5, second correct ...1", and adds "[any multiple of '
                 'kilogram, e.g. gram allow…2]".',
         'at': 'Q2'}],
        'picture': False, 'topic': P + '0-4'},
    # The experiment and its precaution, printed after (ii) under the paper's (24): the reader reads the experiment's
    # tariffs ("9, 6", "3", "3", "3") as cells of its sub-headings, so the unit has no tariffs to split on and the two
    # asks are one card on the printed 24 (a reader defect, reported 12 Dec 2026). The apparatus "first correct ….9,
    # second correct …..6" from one method (a route per method), the procedure, measurements and precaution "any one…3".
    # The measurements' formulas are garbled in the text layer: shown as a crop.
    'Q2(ii)': {'stem': [], 'question': 'Describe with the aid of a labelled diagram an experiment to measure the '
                                       'acceleration due to gravity, g. Give one precaution to ensure an accurate result.',
               'rows': [('any', [3], 2, [9, 6], {'sep': ',', 'route': 'A'}),
                        ('any', [4], 2, [9, 6], {'sep': ',', 'route': 'B'}),
                        ('any', [5], 2, [9, 6], {'sep': ',', 'route': 'C'}),
                        ('any', [8, 9, 10], 1, [3], {'sep': '§'}),
                        ('crit', 12, 3, {'note': 'The scheme accepts any one of its ways of finding g from the '
                                                 'measurements, shown below: one for the pendulum, one for free fall.'}),
                        ('any', [[20, 21], [22, 23, 24], [25, 26]], 1, [3], {'sep': '§'})],
               'note': 'The scheme prices the apparatus shown in the diagram "first correct ….9, second correct …..6" '
                       'from one method (a row per method), and the procedure, the measurements and the precaution "any '
                       'one…3" each. It adds "[no diagram allow 3 max]" and "[Description of an experiment involving '
                       'acceleration …….arrangement of apparatus 6, 3 …….allow 3 each for procedure, measurements/data '
                       'handling and precaution]".',
               'solution': {'page': 6, 'rect': (45, 432, 545, 528),
                            'alt': 'The marking scheme\'s Measurements / Data handing. Pendulum: find g from formula T = '
                                   '2π√(l/g) or T² = 4π²l/g, or graph T or T² versus √l or l and find g from slope of '
                                   'graph /. Free fall apparatus or freely falling object: find g using formula s = ½gt² '
                                   'or graph s versus t² and find g from slope of graph. Any one…3.'},
               'picture': False, 'topic': P + '0-4'},
    # (iii), (iv) and (v) are capped together, "first part correct ...9 max, second part ...6 max, third part correct
    # ...3" (each "max 6, 3"): one card on the paper's (18), a menu of the three answers; the working is shown. The two
    # asks printed after the (18) are capped the same way, "first part correct ...9 max, second part ...3 max" (each
    # "max 3, 6", "max 9"): one card on the paper's (12). Both filed at the question.
    'Q2(iii)': {'skip': 'its answer lines are the first option of the Q2 card that asks (iii), (iv) and (v) together'},
    'Q2(iv)': {'skip': 'its answer lines are the second option of the Q2 card that asks (iii), (iv) and (v) together'},
    'Q2(v)': {'split': [
        {'stem': _HAY + [_G], 'question': 'Calculate (iii) the weight of the bale of hay, (iv) the potential energy lost '
                                          'by the bale of hay in its fall, (v) the downward velocity of the bale of hay '
                                          '3 seconds after it left the helicopter.',
         'rows': [('any', [{'unit': 'Q2(iii)', 'line': 1}, {'unit': 'Q2(iv)', 'line': 1}, 1], 3, [9, 6, 3])],
         'note': 'The scheme prices each calculation "…6" for its formula and "…3" for its answer, and caps the three '
                 'together, "first part correct ...9 max, second part ...6 max, third part correct ...3". Each answer '
                 'loses 1 for no unit or an incorrect unit. Its working, with a second way to (iv), is shown below.',
         'solution': {'page': 7, 'rect': (45, 104, 560, 362),
                      'alt': 'The marking scheme\'s working. (iii) (W =) mg …6; (W =) 20 × 9.8 = 196 N …3. (iv) (E =) mgh '
                             '…6; (E =) 20 × 9.8 × 70 = 13720 J …3; or (E =) ½mv² – ½mu², speed striking ground = 37.1 m '
                             's⁻¹ …6; ½ × 20 × 37.1² – ½ × 20 × 2² ≈ 13720 J …3. (v) v = u + at …6; v = 2 + (9.8 × 3) = '
                             '31.4 m s⁻¹ …3. Each with [no unit or incorrect unit (–1)]; first part correct ...9 max, '
                             'second part ...6 max, third part correct ...3.'},
         'at': 'Q2', 'by_mark': True, 'topic': P + '0-9'},
        {'stem': _HAY, 'question': 'What energy conversion took place as the bale of hay was falling? Explain why the '
                                   'bale of hay may not land vertically below where it was released if the helicopter '
                                   'was moving forward.',
         'rows': [('any', [[3, 4], 5], 2, [9, 3])],
         'note': 'The scheme prices the conversion "…3, …6" and the reason "…9", and caps the two together, "first part '
                 'correct ...9 max, second part ...3 max". It adds "[energies reversed ...6]".',
         'at': 'Q2', 'by_mark': True, 'topic': P + '0-9'}],
        'picture': False},

    # ---------------------------------------------------------------- Q3 --
    # Eight asks, each with its own tariff ("5, 1"; "2×3, 6", glued into the reprint, so carded on the paper's (12);
    # "6, 3" (first correct 6, second correct 3, over the scheme's list); "6, 3"; "2×3"; "1, 5"; "6"; "2×6"): a card each.
    'Q3': {'split': [
        {'question': 'What is meant by the refraction of light?', 'rows': [('pt', 0, 5), ('pt', 1, 1)]},
        {'question': 'Copy and complete the following statement of Snell’s law of the refraction of light. “The sine of '
                     'the angle of . . . . . . . . . . is . . . . . . . . . . to the sine of the angle of . . . . . . . '
                     '. . .”',
         'rows': [('pt', 2, 3), ('pt', 3, 3, {'piece': 1, 'sep': ' A'}), ('pt', 4, 6, {'note': 0})]},
        {'stem': [_SNELL], 'question': 'Describe how the student could follow and record the path of the light ray '
                                       'through the glass block.',
         'rows': [('any', [5, 6, 7, 8, 9, 10], 2, [6, 3], {'sep': '/'})],
         'note': 'The scheme prices this "first correct 6, second correct 3".', 'qfigure': _asking(_FIG6)},
        {'stem': [_SNELL, 'Angle A ....................... 38º Angle B ....................... 24º'],
         'question': 'Use the data above to calculate the refractive index of the glass.',
         'rows': [('pt', 12, 6), ('pt', 13, 3, {'note': 1})], 'qfigure': _asking(_FIG6, 'A', 'B')},
        {'stem': ['Figure 7 shows the path of a ray of light through a triangular prism.'],
         'question': 'Name the phenomenon that occurs at X.',
         'rows': [('pt', 14, 3), ('pt', 15, 3, {'piece': 1, 'sep': ' Figure'})], 'qfigure': _FIG7, 'topic': P + '5-3'},
        {'question': 'What is meant by the critical angle of a substance?', 'rows': [('pt', 16, 1), ('pt', 17, 5)],
         'topic': P + '5-3'},
        {'stem': ['The human eye forms an image which is real and inverted.'],
         'question': 'What is meant by a real image?', 'rows': [('pt', 18, 6)], 'topic': P + '5-4'},
        {'question': 'Copy Figure 8 and complete it to show the formation of a real, inverted image of O using any two '
                     'rays.',
         'rows': [('any', [19, 20], 2, [6, 6], {'sep': '/'})], 'note': 'The scheme adds "[if object is at focus and '
                                                                      'correctly drawn ray in incorrect diagram …3 for '
                                                                      'each ray, two correct rays for a mirror ….max 9, '
                                                                      'one correct ray for a mirror ….3, two intersecting '
                                                                      'incorrect rays to get image….3]".',
         'qfigure': _asking(_FIG8, 'O'),
         'solution': {'page': 9, 'rect': (320, 88, 570, 180),
                      'alt': 'The marking scheme\'s Figure 8 completed: from the top of the object at O three rays run '
                             'to the lens: one parallel to the axis, bent down through the focus on the far side; one '
                             'straight through the centre of the lens; and one through F, leaving the lens parallel to '
                             'the axis. Beyond the lens they meet below the axis at the tip of a downward arrow, the '
                             'image.'},
         'topic': P + '5-4'}],
        'picture': False, 'topic': P + '5-2'},

    # ---------------------------------------------------------------- Q4 --
    # The temperature ("2×3") and the significance of (i) ("6", read into the letter's unit: the scheme prints the
    # roman inside its sentence), a card each, (i)'s filed at its roman.
    'Q4(a)': {'split': [
        {'stem': ['The temperature of an object can be measured using the Kelvin scale or the Celsius scale.'],
         'question': 'What is meant by the temperature of an object?', 'rows': [('pt', 0, 3), ('pt', 1, 3)],
         'topic': P + '1-0'},
        {'stem': [], 'question': 'What is the significance of (i) absolute zero on the Kelvin scale,',
         'rows': [('pt', [2, 3, 4], 6, {'note': 0})], 'roman': 'i', 'topic': P + '1-2'}],
        'picture': False},
    # (ii) ("6"), the conversion printed after it before the (18) ("6"), and the two asks after the (18) ("3", "6"),
    # a card each.
    'Q4(a)(ii)': {'split': [
        {'stem': ['What is the significance of'], 'question': '100º on the Celsius scale?', 'rows': [('pt', [0, 1], 6)],
         'topic': P + '1-2'},
        {'question': 'Convert 100º on the Celsius scale to its value on the Kelvin scale.', 'rows': [('pt', 2, 6)],
         'topic': P + '1-2'},
        {'stem': ['A thermometer is based on a thermometric property.'],
         'question': 'What is meant by a thermometric property?', 'rows': [('pt', 3, 3)], 'topic': P + '1-1'},
        {'stem': ['A thermometer is based on a thermometric property.'],
         'question': 'Give one example of a thermometric property.', 'rows': [('any', [4], 1, [6], {'sep': ','})],
         'topic': P + '1-1'}],
        'picture': False},
    # The statement ("4×3": each word "…3", two orders of the words "//" between them, each a route), the volume
    # ("6, 3, 6") and the tyre pressures ("6"), a card each.
    'Q4(b)': {'split': [
        {'question': 'Using the terms: mass, volume, pressure and temperature, copy and complete the following '
                     'statement of Boyle’s law. “The . . . . . . . . . . of a fixed . . . . . . . . . . of gas is '
                     'inversely proportional to the . . . . . . . . . . at constant. . . . . . . . . . ”',
         'rows': [('pt', 0, 3, {'piece': 1, 'sep': ',', 'route': 'A'}), ('pt', 0, 3, {'piece': 2, 'sep': ',', 'route': 'A'}),
                  ('pt', 0, 3, {'piece': 3, 'sep': ',', 'route': 'A'}), ('pt', 0, 3, {'piece': 7, 'sep': ',', 'route': 'A'}),
                  ('pt', 0, 3, {'piece': 3, 'sep': ',', 'route': 'B'}), ('pt', 0, 3, {'piece': 2, 'sep': ',', 'route': 'B'}),
                  ('pt', 0, 3, {'piece': 1, 'sep': ',', 'route': 'B'}), ('pt', 0, 3, {'piece': 7, 'sep': ',', 'route': 'B'})],
         'note': 'The scheme prints the two orders of the words side by side, "//" between them, each word "…3".'},
        {'stem': ['The air inside a car tyre had a volume of 11 litres at a pressure of 340 kPa. The tyre suddenly '
                  'burst.'],
         'question': 'Use Boyle’s law to calculate the new volume of the air released from the tyre when it burst. Assume '
                     'the atmospheric pressure is 100 kPa.',
         'rows': [('pt', 1, 6, {'note': 1}), ('pt', 2, 3), ('pt', 3, 6, {'note': 0})]},
        {'question': 'How do cold tyre pressures compare with warm tyre pressures?', 'rows': [('pt', 4, 6)]}],
        'picture': False, 'topic': P + '1-3'},

    # ---------------------------------------------------------------- Q5 --
    # The scheme answers the paper's (iii) A and (iv) B under the labels "(i) A:" and "(ii) B:" (p11), and the reader
    # reads (i), (ii) and (iii)'s lines into Q5(a)(i), (ii)'s and (iv)'s into Q5(a)(ii), and the tariffs "2×6" and
    # "4×3" into Q5(a) and Q5(a)(iii). (i) and (ii) ("2×6", "..6" each) are a card each at their roman; (iii) and (iv)
    # ("4×3", "…3" per line) one card on the paper's (12), the lines answering (iii) read from Q5(a)(i); Ohm's law
    # ("2×3") and the current ("2×3") a card each, filed at the letter. Figure 9 shown as a crop.
    'Q5(a)': {'split': [
        {'stem': ['Figure 9 shows two ways of connecting a 2 Ω resistor with a 6 Ω resistor.'],
         'question': 'What term is given to the arrangement of resistors in (i) A,',
         'rows': [('any', [{'unit': 'Q5(a)(i)', 'line': 0}], 1, [6])], 'roman': 'i', 'qfigure': _asking(_FIG9, 'A')},
        {'stem': ['Figure 9 shows two ways of connecting a 2 Ω resistor with a 6 Ω resistor.',
                  'What term is given to the arrangement of resistors in'],
         'question': 'B?', 'rows': [('any', [{'unit': 'Q5(a)(ii)', 'line': 0}], 1, [6])], 'roman': 'ii',
         'note': 'The scheme adds "[reversed allow...3]".', 'qfigure': _asking(_FIG9, 'B')}],
        'picture': False, 'topic': P + '6-11'},
    'Q5(a)(i)': {'skip': 'its answer lines, for (i), (ii) and (iii), are carded on the Q5(a) cards that ask them'},
    'Q5(a)(ii)': {'split': [
        {'stem': ['Each arrangement can be replaced by a single resistor.'],
         'question': 'What would the value of this resistor be for arrangement (iii) A, (iv) B?',
         'rows': [('any', [{'unit': 'Q5(a)(i)', 'line': 5}, {'unit': 'Q5(a)(i)', 'line': 6}], 2, [3, 3]),
                  ('pt', 1, 3), ('pt', 2, 3, {'note': 1})],
         'note': 'The scheme labels these answers "(i) A" and "(ii) B", and prices each line "…3".',
         'qfigure': _asking(_FIG9, 'A', 'B'), 'at': 'Q5(a)', 'by_mark': True},
        {'stem': [], 'question': 'State Ohm’s law.',
         'rows': [('pt', [3, 4], 3, {'piece': 1, 'route': 'A'}), ('pt', 5, 3, {'piece': 1, 'route': 'A'}),
                  ('pt', [3, 4], 3, {'piece': 2, 'route': 'B'}), ('pt', 5, 3, {'piece': 2, 'route': 'B'}),
                  ('pt', [3, 4], 3, {'piece': 3, 'route': 'C'}), ('pt', 5, 3, {'piece': 3, 'route': 'C'}),
                  ('pt', [3, 4], 3, {'piece': 4, 'route': 'D'}), ('pt', 5, 3, {'piece': 4, 'route': 'D'})],
         'note': 'The scheme prints four wordings side by side, "//" between them, each half "…3", and adds "[V = IR '
                 'allow 6]".',
         'at': 'Q5(a)'},
        {'stem': ['Figure 9 shows two ways of connecting a 2 Ω resistor with a 6 Ω resistor.'],
         'question': 'Calculate the current flowing through A when it is connected to a 12 V battery.',
         'rows': [('pt', 7, 3), ('pt', 8, 3, {'note': 2})], 'qfigure': _asking(_FIG9, 'A'), 'at': 'Q5(a)'}],
        'picture': False, 'topic': P + '6-11'},
    # Five asks, each with its own tariff ("6"; "3", "6" under the (9); "3×3", "6" under the (15)): a card each.
    'Q5(b)': {'split': [
        {'question': 'Why is electrical power transmitted at high voltages over long distances?',
         'rows': [('any', [0], 1, [6], {'sep': ','})], 'topic': P + '6-18'},
        {'stem': ['A transformer produces a different output a.c. voltage compared to its input a.c. voltage.'],
         'question': 'What does a.c. stand for?', 'rows': [('pt', 2, 3)], 'topic': P + '6-17'},
        {'stem': ['A transformer produces a different output a.c. voltage compared to its input a.c. voltage.'],
         'question': 'Give one example of a device in the home that uses a transformer.',
         'rows': [('any', [3], 1, [6], {'sep': ','})], 'topic': P + '6-18'},
        {'question': 'A transformer produces an output voltage of 11.5 V when connected to a 230 V supply. If the primary '
                     'coil has 460 turns, calculate the number of turns on the secondary coil.',
         'rows': [('pt', 4, 3), ('pt', 5, 3), ('pt', 6, 3)], 'topic': P + '6-18'},
        {'question': 'What is the principle on which the transformer is based?',
         'rows': [('any', [[7, 8]], 1, [6], {'sep': ','})],
         'note': 'The scheme adds "[information on transformer operation ……3, for each piece of information….max 2×3 ]".',
         'topic': P + '6-16'}],
        'picture': False},

    # ---------------------------------------------------------------- Q6 --
    # The reprint carries its tariff "6, 2×3" glued on: the paper's words. Three wordings side by side, "//" between
    # them: each line keeps its wordings side by side (the three-route form would pass six rows).
    'Q6(a)': {'question': 'State the principle of conservation of momentum.', 'topic': P + '0-3'},
    # Figure 10 is a drawing of the suitcases; their masses and speeds are in the words.
    'Q6(a)(i)': {'stem': _SUITCASES, 'picture': False},
    'Q6(a)(ii)': {'stem': _SUITCASES, 'picture': False},
    'Q6(a)(iii)': {'stem': _SUITCASES, 'picture': False},
    # The matching ("8, 8, 8, 1, 1, 1", glued into the reprint: "first 3 correct... 3×8, second three correct 3×1", six
    # of the seven matches priced; carded on the paper's (27)) and the radiation ("6"), a card each. The scheme's
    # completed table is not read as lines: the options are the terms of its reprint, the table and the scheme's answer
    # shown.
    'Q6(b)': {'split': [
        {'stem': ['Consider the descriptions in the table:'],
         'question': 'In your answerbook match each term below with its description (A, B, C, D, E, F or G). '
                     'longitudinal wave photoelectric effect diffraction infrared radiation electromagnetic spectrum '
                     'dispersion interference',
         'rows': [('rpwords', [(8, 1, 2), (8, 3, 4), (8, 5), (9, 1, 2), (9, 3, 4), (9, 5), (10, 1)], 6,
                   [8, 8, 8, 1, 1, 1])],
         'note': 'The scheme prices the matching "first 3 correct... 3×8, second three correct 3×1": six of the seven '
                 'matches are marked.',
         'qfigure': _TABLE6B,
         'solution': {'page': 13, 'rect': (45, 315, 330, 430),
                      'alt': 'The marking scheme\'s completed matching: description A, infrared radiation; B, '
                             'electromagnetic spectrum; C, longitudinal waves; D, interference; E, photoelectric effect; '
                             'F, dispersion; G, diffraction.'},
         'by_mark': True, 'topic': P + '3-0'},
        {'stem': ['Consider the descriptions in the table:'],
         'question': 'Identify one type of electromagnetic radiation that would be suitable to demonstrate the '
                     'phenomenon described in E.',
         'rows': [('pt', 1, 6)], 'qfigure': _TABLE6B, 'topic': P + '7-2'}],
        'picture': False},
    # The definition ("2×3", three wordings side by side, "//" between them: routes), the field pattern ("2×3", drawn:
    # the figure and the scheme's completed figure) and the charges ("6"), a card each.
    'Q6(c)': {'split': [
        {'question': 'Define capacitance.',
         'rows': [('pt', 0, 3, {'piece': 1, 'route': 'A'}), ('pt', 1, 3, {'piece': 1, 'route': 'A'}),
                  ('pt', 0, 3, {'piece': 2, 'route': 'B'}), ('pt', 1, 3, {'piece': 2, 'route': 'B'}),
                  ('pt', 0, 3, {'piece': 3, 'route': 'C'}), ('pt', 1, 3, {'piece': 3, 'route': 'C'})]},
        {'stem': ['Figure 11 shows two charged plates of a parallel-plate capacitor.'],
         'question': 'Copy the diagram and show the electric field pattern between the plates.',
         'rows': [('crit', 2, 3), ('crit', 3, 3, {'note': 0})], 'qfigure': _FIG11,
         'solution': {'page': 14, 'rect': (325, 134, 425, 305),
                      'alt': 'The marking scheme\'s Figure 11 completed: the two plates, plus signs on the left plate '
                             'and minus signs on the right, with parallel horizontal lines drawn straight across the gap '
                             'between them, each with an arrowhead pointing from the positive plate to the negative '
                             'plate.'},
         'topic': P + '6-5'},
        {'stem': ['Figure 11 shows two charged plates of a parallel-plate capacitor.'],
         'question': 'What happens to the negative charges when the plates are connected by a piece of wire?',
         'rows': [('pt', [4, 5], 6)]}],
        'picture': False, 'topic': P + '6-7'},
    # (i) and (ii), priced together "first correct …6, second correct…3": one card, a menu, filed at the letter. The
    # two asks after (ii)'s (9) ("3", "3", lists of answers) a card each, at the letter too.
    'Q6(c)(i)': {'skip': 'its answer line is the first option of the Q6(c) card that asks (i) and (ii) together'},
    'Q6(c)(ii)': {'split': [
        {'stem': [], 'question': 'State how the capacitance of this capacitor will change when (i) the distance between '
                                 'the plates is decreased, (ii) the common area between the plates is decreased.',
         'rows': [('any', [{'unit': 'Q6(c)(i)', 'line': 0}, 0], 2, [6, 3])],
         'note': 'The scheme prices the two "first correct …6, second correct…3".', 'at': 'Q6(c)'},
        {'stem': ['Figure 12 shows a tablet device which uses technology based on the principle of the parallel-plate '
                  'capacitor.'],
         'question': 'Give a reason why a user cannot interact with the tablet when wearing a regular glove.',
         'rows': [('any', [2], 1, [3], {'sep': ','})], 'at': 'Q6(c)'},
        {'question': 'Give one other example of a device that uses a capacitor.',
         'rows': [('any', [3], 1, [3], {'sep': ','})], 'at': 'Q6(c)'}],
        'picture': False, 'topic': P + '6-7'},
    # Four asks, each with its own tariff ("4×3"; "11, 1", "first corrrect …11, second correct …1"; "6"; "3"): a card
    # each. The underline is seen only on the page; the scheme rewords the alpha-decay sentence.
    'Q6(d)': {'split': [
        {'stem': ['Every radioactive isotope has a different half-life.'], 'question': 'Explain the underlined terms.',
         'rows': [('pt', 0, 3), ('pt', 1, 3, {'note': 0}), ('pt', 2, 3), ('pt', 3, 3)],
         'qfigure': {'page': 6, 'rect': (98, 633, 410, 654),
                     'alt': 'The paper\'s sentence for Q6(d): Every radioactive isotope has a different half-life. The '
                            'words radioactive isotope and half-life are underlined.'},
         'topic': P + '7-6'},
        {'question': 'Give two uses for radioactive substances.', 'rows': [('any', [[4, 5]], 2, [11, 1], {'sep': ','})],
         'note': 'The scheme prices the uses "first corrrect …11, second correct …1".', 'topic': P + '7-8'},
        {'stem': ['Positively-charged particles are emitted during alpha-decay.'],
         'question': 'Which type of nuclear decay emits negatively-charged particles?', 'rows': [('pt', 7, 6)],
         'topic': P + '7-6'},
        {'question': 'Give one way to deflect charged nuclear radiations.',
         'rows': [('any', [8], 1, [3], {'sep': '/'})], 'topic': P + '7-6'}],
        'picture': False},

    # ---------------------------------------------------------------- Q7 --
    # Figure 13 is a photograph of the sign.
    'Q7(a)': {'picture': False},
    'Q7(b)': {'picture': False},
    # The scheme draws the orbital.
    'Q7(c)': {'solution': {'page': 16, 'rect': (240, 236, 470, 300),
                           'alt': 'The marking scheme\'s drawing of a p-orbital: a figure of eight lying on its side, two '
                                  'loops meeting at a point in the middle.'}},
    'Q7(d)': {'rows': [('any', [[0, 1]], 1, [6], {'sep': ','})]},
    'Q7(e)': {'rows': [('any', [[0, 1]], 1, [6], {'sep': ','})],
              'note': 'The scheme adds "[unstable / reference to need to get a full shell allow …6]".', 'topic': P + '8-0'},
    'Q7(f)': {'rows': [('any', [0], 1, [6], {'sep': ','})]},
    'Q7(h)': {'topic': P + '8-5'},
    # Line 0 is the paper's skeleton equation read as a line with the tariff "2×3" as its cell; line 1 is the scheme's
    # completed equation, shown as a crop.
    'Q7(i)': {'question': 'Copy, complete and balance the following reaction.',
              'rows': [('pt', 2, 3), ('crit', 3, 3, {'note': 0})], 'picture': False,
              'qfigure': {'page': 7, 'rect': (98, 484, 400, 508),
                          'alt': 'The paper\'s equation for Q7(i): HCl + ____ → ZnCl2 + ____.'},
              'solution': {'page': 16, 'rect': (70, 672, 400, 687),
                           'alt': 'The marking scheme\'s completed equation: 2HCl + Zn → ZnCl2 + H2.'},
              'topic': P + '8-5'},
    # The metals are listed in the ask.
    'Q7(k)': {'picture': False, 'topic': P + '8-3'},
    'Q7(m)': {'topic': P + '8-3'},
    # The reprint is not found (the scheme sets the formula's subscripts apart): the paper's words.
    'Q7(n)': {'question': 'What is the functional group in ethanol (C2H5OH)?'},

    # ---------------------------------------------------------------- Q8 --
    # The census holds Q8(a) whole. (i) and (ii), priced together "first correct…9, second correct...3" ("9, 3"): one
    # card at the letter, a menu of the two lines the reader reads into Q8(a)(i) and Q8(a)(ii).
    'Q8(a)': {'split': [
        {'question': 'Define (i) atomic number, (ii) mass number.',
         'rows': [('any', [{'unit': 'Q8(a)(i)', 'line': 0}, {'unit': 'Q8(a)(ii)', 'line': 0}], 2, [9, 3])],
         'note': 'The scheme prices the two "first correct…9, second correct...3".'}],
        'picture': False, 'topic': P + '8-0'},
    'Q8(a)(i)': {'skip': 'its answer line is the first option of the Q8(a) card that asks (i) and (ii) together'},
    'Q8(a)(ii)': {'skip': 'its answer line is the second option of the Q8(a) card that asks (i) and (ii) together'},
    # (iii) and (iv), "2×3", each "…3": a card each at its roman ((iv)'s line is read into Q8(a)(iv)). The nuclide's
    # numbers are lost in the paper's text layer: the line is shown.
    'Q8(a)(iii)': {'split': [
        {'stem': [], 'question': 'State (iii) the atomic number,', 'rows': [('pt', 0, 3)], 'roman': 'iii',
         'qfigure': _NUCLIDE},
        {'stem': ['State'], 'question': 'the number of neutrons, in an atom of fluorine, F.',
         'rows': [('any', [{'unit': 'Q8(a)(iv)', 'line': 0}], 1, [3])], 'roman': 'iv',
         'note': 'The scheme adds "[reversed ...3]".', 'qfigure': _NUCLIDE}],
        'picture': False, 'topic': P + '8-0'},
    # The electron configuration ("2×3") and the bonding diagram ("4×3", drawn: its four criteria and the scheme's
    # drawings), a card each, filed at the letter.
    'Q8(a)(iv)': {'split': [
        {'stem': [], 'question': 'Write the electron configuration (s, p) for a fluorine atom.',
         'rows': [('pt', 1, 3), ('pt', 2, 3, {'note': 1})], 'at': 'Q8(a)', 'topic': P + '8-0'},
        {'stem': ['Chemical bonding determines the properties of substances.'],
         'question': 'Use a diagram to show how two atoms of fluorine bond together covalently.',
         'rows': [('crit', 3, 3, {'note': 2}), ('crit', 5, 3), ('crit', 6, 3), ('crit', 7, 3)],
         'note': 'The scheme draws a fluorine atom and two ways of showing the bond, and allows 6 for the two symbols '
                 'with only the shared pair drawn between them; shown below.',
         'solution': {'page': 18, 'rect': (45, 362, 540, 680),
                      'alt': 'The marking scheme\'s drawings. Two fluorine atoms, each a nucleus marked F with two '
                             'circles of electrons drawn as crosses, two in the inner and seven in the outer; then two '
                             'atoms drawn as overlapping circles of dots sharing a pair, or two letters F side by side, '
                             'each with three pairs of dots or crosses, sharing a dot and a cross between them. Below: '
                             'two atoms of fluorine depicted …3, total 14 outer shell electrons …3, two electrons shared '
                             '…3; and two letters F with a dot and a cross between them, allow…6.'},
         'at': 'Q8(a)', 'topic': P + '8-1'}],
        'picture': False},
    # The census holds Q8(b) whole. The classification ("1, 5") and the reason ("9", a list "any one…9"), a card each.
    'Q8(b)': {'split': [
        {'stem': ['Electronegativity values (page 81 of the Formulae and Tables booklet) are used to predict polarity of '
                  'a covalent bond.'],
         'question': 'Classify the bonding in ammonia (NH3) as pure covalent or polar covalent.',
         'rows': [('pt', 0, 1), ('pt', 1, 5, {'note': 0})]},
        {'question': 'Give a reason why the boiling point of ammonia (–33 ºC) is much higher than the boiling point of '
                     'fluorine (–188 ºC).',
         'rows': [('any', [[2, 3, 4]], 1, [9], {'sep': ','})]}],
        'picture': False, 'topic': P + '8-1'},
    # (i) and (ii), "2×3", each "…3": a card each at its roman; Figure 14 shown as a crop. The shape ("9"), printed
    # after (ii), at the letter.
    'Q8(b)(i)': {'stem': ['Figure 14 shows the arrangement of the outer electrons in a molecule of ammonia.'],
                 'question': 'How many (i) bond pairs,', 'rows': [('pt', 0, 3)], 'picture': False, 'qfigure': _FIG14,
                 'topic': P + '8-1'},
    'Q8(b)(ii)': {'split': [
        {'stem': ['Figure 14 shows the arrangement of the outer electrons in a molecule of ammonia.', 'How many'],
         'question': 'lone pairs, of electrons are there in the outer shell of the nitrogen atom in an ammonia molecule?',
         'rows': [('pt', 0, 3)], 'roman': 'ii', 'qfigure': _FIG14},
        {'stem': ['The number of bond pairs and lone pairs of electrons in the outer shell of the central atom in a '
                  'covalent molecule can be used to work out the shape of a molecule.'],
         'question': 'What is the shape of an ammonia molecule?', 'rows': [('pt', 1, 9, {'note': 0})], 'at': 'Q8(b)'}],
        'picture': False, 'topic': P + '8-1'},

    # ---------------------------------------------------------------- Q9 --
    # The census holds Q9(a) whole. (i) and (ii) each print their own "…3" lines (the "4×3" over both): a card each
    # at its roman. The "+" of the hydrogen ion after (i)'s "H" is set as raised type the reader drops (p20): the
    # line's first wording is the row and the line is shown.
    'Q9(a)(i)': {'stem': [], 'question': 'Define (i) an acid,',
                 'rows': [('pt', 0, 3, {'piece': 1, 'sep': ' / ',
                                        'note': 'The scheme also accepts the hydrogen ion, shown below.'}),
                          ('pt', 1, 3, {'note': 0})],
                 'solution': {'page': 20, 'rect': (45, 83, 545, 107),
                              'alt': 'The marking scheme\'s answer to (i): (an acid is a) proton / H⁺ …3, donor …3.'},
                 'topic': P + '8-2'},
    'Q9(a)(ii)': {'stem': ['Define'], 'question': 'a base, according to the Brønsted-Lowry theory.',
                  'rows': [('pt', 0, 3), ('pt', 1, 3, {'note': 0})], 'topic': P + '8-2'},
    # (iii) and (iv), priced together "first correct…6, second correct..3" ("6, 3"): one card at the letter, a menu of
    # the two answers ((iv)'s read into Q9(a)(iv)). The equation, printed after the (9), is shown.
    'Q9(a)(iii)': {'split': [
        {'stem': [], 'question': 'Identify (iii) one base, (iv) one acid-base pair, in the following reaction.',
         'rows': [('any', [1, {'unit': 'Q9(a)(iv)', 'line': 1}], 2, [6, 3])],
         'note': 'The scheme prices the two "first correct…6, second correct..3", and adds "[ignore charges]".',
         'qfigure': {'page': 8, 'rect': (175, 526, 365, 548),
                     'alt': 'The paper\'s equation for Q9(a): NH3 + H2S ⇌ NH4⁺ + HS⁻.'},
         'at': 'Q9(a)'}],
        'picture': False, 'topic': P + '8-2'},
    # The pH ("3") and its value ("3×3"), printed after the equation, a card each at the letter. The scheme's working
    # prints "0.0035" for the paper's 0.035 M.
    'Q9(a)(iv)': {'split': [
        {'stem': [], 'question': 'Define pH.', 'rows': [('pt', 3, 3)], 'at': 'Q9(a)'},
        {'stem': [], 'question': 'What is the pH of a 0.035 M solution of nitric acid (HNO3)?',
         'rows': [('pt', 4, 3, {'note': 'The scheme prints the concentration in this line as 0.0035; its next line '
                                        'works from the question\'s 0.035 M.'}), ('pt', 5, 3), ('pt', 6, 3)],
         'at': 'Q9(a)'}],
        'picture': False, 'topic': P + '8-2'},
    # The census holds Q9(b) whole. (i) and (ii) each print their own "…3" lines: a card each at its roman.
    'Q9(b)(i)': {'stem': [], 'question': 'Explain (i) oxidation,', 'rows': [('pt', 0, 3), ('pt', 1, 3, {'note': 0})],
                 'topic': P + '8-3'},
    'Q9(b)(ii)': {'stem': ['Explain'], 'question': 'reduction, in terms of electron transfer.',
                  'rows': [('pt', 0, 3), ('pt', 1, 3, {'note': 0})],
                  'note': 'The scheme adds "[oxidation and reduction reversed …6] [one reversed …3]".', 'topic': P + '8-3'},
    # (iii) and (iv), priced together "first correct…6, second correct..3": one card at the letter, a menu (the scheme
    # labels both answers "(iii)", p20; the reprint above them prints "(iv) the oxidising agent"). The equation is
    # shown. The electrolysis ("6") and the reason ("6", "any one …6") a card each at the letter.
    'Q9(b)(iii)': {'split': [
        {'stem': ['Oxidation and reduction are used to extract zinc metal from its oxide.'],
         'question': 'Identify (iii) the substance oxidised, (iv) the oxidising agent, in the following reaction.',
         'rows': [('any', [0, 1], 2, [6, 3])],
         'note': 'The scheme prices the two "first correct…6, second correct..3", labels both answers "(iii)", and adds '
                 '"[reversed …..3]".',
         'qfigure': {'page': 8, 'rect': (178, 690, 345, 710),
                     'alt': 'The paper\'s equation for Q9(b): ZnO + C → Zn + CO.'},
         'at': 'Q9(b)'},
        {'stem': [], 'question': 'Name the electrical process used to extract aluminium from its oxide.',
         'rows': [('pt', 3, 6)], 'at': 'Q9(b)'},
        {'stem': [], 'question': 'Why is electricity usually used to extract aluminium from its oxide?',
         'rows': [('any', [[4, 5, 6]], 1, [6], {'sep': '/'})], 'at': 'Q9(b)'}],
        'picture': False, 'topic': P + '8-3'},

    # ---------------------------------------------------------------- Q10 --
    # (c)(i) and (c)(ii), priced together "first correct…9, second correct..3", stay the reader's joint card on the
    # printed 12: (i)'s answer is two lines and a menu option reads one line of another unit.
    'Q10(d)(ii)': {'rows': [('any', [0], 1, [6], {'sep': '/'})]},
    'Q10(e)': {'rows': [('any', [0], 1, [6], {'sep': ','})]},
    # The formula is two stacked fractions the text layer garbles (line 1, "1 2", is their subscripts): the working is
    # shown.
    'Q10(f)(i)': {'rows': [('pt', 0, 3, {'note': 'The scheme writes the formula as two fractions; its working is shown '
                                                 'below.'}),
                           ('pt', 2, 3), ('pt', 3, 3, {'note': 0})],
                  'solution': {'page': 21, 'rect': (45, 648, 545, 726),
                               'alt': 'The marking scheme\'s working: V1M1 over n1 equals V2M2 over n2, or 26.335, …3; '
                                      '24.8 × 0.13 over 1 equals 20 × M2 over 1, …3; (M2 =) 0.16(12) (mole/l) …3; '
                                      '[correct formula, incorrect substitution …6 max].'}},
    'Q10(f)(ii)': {'rows': [('any', [0], 1, [6], {'sep': ','})]},

    # ---------------------------------------------------------------- Q11 --
    # Nine asks, each with its own tariff ("2×6"; "6"; "6"; "6"; "6"; "2×6, 2×3"; "3"; "3"; "6"): a card each. Figure 15
    # (the refinery) and Figure 16 (the test tube) are photographs and a drawing the asks do not need. The use and the
    # test's confirmation point back at the ask before them: that ask is their stem. The structure and the experiment's
    # apparatus are drawn: the scheme's structure is shown.
    'Q11': {'split': [
        {'stem': ['Figure 15 shows an oil refinery where crude oil is used as a source of alkanes.'],
         'question': 'Which elements are found in an alkane?', 'rows': [('pt', 0, 6), ('pt', 1, 6)]},
        {'question': 'Name or give the formula of the first member of the alkanes.', 'rows': [('pt', 2, 6)]},
        {'stem': ['Name or give the formula of the first member of the alkanes.'],
         'question': 'Give one major use for this alkane.', 'rows': [('any', [3], 1, [6], {'sep': ','})]},
        {'stem': ['Alkenes are another family of organic compounds that contain the same elements as the alkanes. '
                  'Alkenes are described as unsaturated compounds while alkanes are saturated.'],
         'question': 'What is meant by the underlined term?', 'rows': [('pt', 5, 6)],
         'qfigure': {'page': 9, 'rect': (70, 552, 382, 596),
                     'alt': 'The paper\'s sentences for Q11: Alkenes are another family of organic compounds that '
                            'contain the same elements as the alkanes. Alkenes are described as unsaturated compounds '
                            'while alkanes are saturated. The words unsaturated compounds are underlined.'}},
        {'question': 'Draw the structural formula for ethene (C2H4).',
         'rows': [('ask', 6, {'note': 'The scheme draws the structure, shown below, and adds "[neither carbon nor '
                                      'hydrogen atoms need be explicitly shown]".'})],
         'solution': {'page': 22, 'rect': (100, 312, 230, 395),
                      'alt': 'The marking scheme\'s structural formula for ethene: two carbon atoms C joined by a double '
                             'line, each joined by a single line to two hydrogen atoms H, one above and one below.'}},
        {'question': 'Describe, with the aid of a diagram, an experiment to produce ethene gas from ethanol.',
         'rows': [('any', [9, 10, 11, 12], 4, [6, 6, 3, 3], {'sep': '§'})],
         'note': 'The scheme prices this "first two correct ...2×6, second two correct ...2×3", and adds "[information '
                 'may be given in labelled diagram or in words, no diagram (–3)]".'},
        {'stem': ['Figure 16 shows a sample of ethene gas being bubbled through a test tube containing a solution of '
                  'bromine (Br2).'],
         'question': 'Describe the appearance of a solution of bromine.', 'rows': [('pt', 14, 3)]},
        {'stem': ['Figure 16 shows a sample of ethene gas being bubbled through a test tube containing a solution of '
                  'bromine (Br2).'],
         'question': 'What is observed as the ethene is bubbled through the bromine?', 'rows': [('pt', 15, 3)]},
        {'stem': ['Figure 16 shows a sample of ethene gas being bubbled through a test tube containing a solution of '
                  'bromine (Br2).', 'What is observed as the ethene is bubbled through the bromine?'],
         'question': 'How will this test confirm that the gas bubbled through is an alkene and not an alkane?',
         'rows': [('pt', [16, 17], 6)]}],
        'picture': False, 'topic': P + '8-4'},

    # ---------------------------------------------------------------- Q12 --
    # Four asks, each with its own tariff ("8, 1", "first correct…8, second correct..1"; "3"; "3"; "6"): a card each.
    # Figure 17 is a photograph of the coal. "Which one of these oxides" points back at the ask before it.
    'Q12(a)': {'split': [
        {'stem': ['Figure 17 shows a piece of coal, a major component of which is the element carbon. Coal often contains '
                  'small quantities of sulfur in the form of iron sulfide (FeS).'],
         'question': 'Name the two oxides of carbon that can be produced when coal is burned.',
         'rows': [('any', [0, 1], 2, [8, 1])],
         'note': 'The scheme prices the two "first correct…8, second correct..1", and adds "[accept formulae]".'},
        {'stem': ['Name the two oxides of carbon that can be produced when coal is burned.'],
         'question': 'Which one of these oxides is acidic?', 'rows': [('pt', 3, 3)]},
        {'question': 'What poisonous gas with a choking smell is produced when coal containing sulfur is burned?',
         'rows': [('pt', 4, 3, {'note': 1})]},
        {'stem': ['What poisonous gas with a choking smell is produced when coal containing sulfur is burned?'],
         'question': 'What effect, if any, does this gas have on the colour of a piece of damp blue litmus paper?',
         'rows': [('pt', 5, 6, {'note': 2})]}],
        'picture': False, 'topic': P + '8-5'},
    # The equation, the data printed after (ii) and "When 84 g ..., calculate" (the letter's asks are not theirs).
    'Q12(a)(i)': {'stem': _FES, 'picture': False, 'topic': P + '8-5'},
    'Q12(a)(ii)': {'stem': _FES, 'question': 'the mass of iron sulfide produced.', 'picture': False, 'topic': P + '8-5'},
    # The census holds Q12(b) whole. (i) and (ii), "6" each: a card each at its roman, Figure 18 shown as a crop. The
    # four asks after (ii) ("6", "2×3", "3", "6") a card each at the letter.
    'Q12(b)(i)': {'stem': ['Figure 18 shows an arrangement for the preparation of oxygen gas using a liquid A and a '
                           'solid black catalyst B.'],
                  'question': 'Name (i) liquid A,', 'picture': False, 'qfigure': _asking(_FIG18, 'A'), 'topic': P + '8-5'},
    'Q12(b)(ii)': {'split': [
        {'stem': ['Figure 18 shows an arrangement for the preparation of oxygen gas using a liquid A and a solid black '
                  'catalyst B.', 'Name'],
         'question': 'catalyst B.', 'rows': [('pt', 0, 6, {'note': 0})], 'roman': 'ii', 'qfigure': _asking(_FIG18, 'B')},
        {'stem': [], 'question': 'What is the purpose of a catalyst?', 'rows': [('pt', 1, 6)], 'at': 'Q12(b)'},
        {'stem': [], 'question': 'Describe a test for oxygen gas.', 'rows': [('pt', 2, 3), ('pt', 3, 3)],
         'at': 'Q12(b)'},
        {'stem': ['Figure 18 shows an arrangement for the preparation of oxygen gas using a liquid A and a solid black '
                  'catalyst B.'],
         'question': 'Identify the second product of this reaction.', 'rows': [('pt', 4, 3)], 'at': 'Q12(b)'},
        {'stem': [], 'question': 'Give one commercial use for oxygen gas.',
         'rows': [('any', [5], 1, [6], {'sep': ','})], 'at': 'Q12(b)'}],
        'picture': False, 'topic': P + '8-5'},
    # Five asks, each with its own tariff ("5, 1"; "2×3"; "2×3"; "3" and "9" for the reaction and the answer explaining
    # it, one card; "3"): a card each.
    'Q12(c)': {'split': [
        {'question': 'Define the heat of combustion of a substance.', 'rows': [('pt', 0, 5), ('pt', 1, 1)]},
        {'question': 'State Hess’s law.', 'rows': [('pt', 2, 3), ('pt', 3, 3)]},
        {'question': 'What is meant by an exothermic reaction?', 'rows': [('pt', 4, 3), ('pt', 5, 3)]},
        {'stem': [_OCTANE], 'question': 'Is this reaction exothermic or endothermic? Explain your answer.',
         'rows': [('pt', 6, 3), ('pt', 7, 9, {'note': 0})]},
        {'stem': [_OCTANE], 'question': 'Calculate the heat of combustion of octane (C8H18).', 'rows': [('pt', 8, 3)]}],
        'picture': False, 'topic': P + '8-5'},
}

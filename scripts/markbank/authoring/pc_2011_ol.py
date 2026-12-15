"""Physics and Chemistry 2011 Ordinary Level: the units the scheme's cells do not settle on their own.

Read against the scheme (2011-ol.pdf, 24 pages, marking pages 3 to 22, the older layout: the question reprinted in
bold with its tariff at the right margin, each answer line priced at its end "…3") and the paper (12 pages, the last
two blank), each region rendered and looked at on 14 December 2026. Every row is a line, or a piece of a line, the
scheme prints; every mark is the scheme's cell.

Parts holding several asks each priced with its own tariff are one card per ask (rulings of 10 Dec 2026): a 'split'
list gives each card's words, lifted from the paper, and its rows. Asks printed after a roman but before its letter's
total are that roman's cards; asks printed after the total are the letter's (or the question's) own ('at').

The census (repaired 14 Dec 2026) holds Q2(i) and Q2(ii) as leaves, with the ask printed after (ii) in (ii)'s words;
Q4 whole, its two runs of romans carded at the question; and Q6(b), Q8 and Q12(c) whole, a roman printed inside their
sentences carded at the roman where the scheme prints that roman's own marks ('roman'). Q7(b)'s two romans each print their own …3 and are separate cards. Q9(b)'s (i) and (ii), priced
"first correct…6, second correct…3", stay together.

Figures and printed lines the typed words cannot carry (underlined terms, equations with drawn arrows, a nuclide) are
crops of the paper; scheme drawings and stacked fractions are crops of the scheme. Each crop was opened and looked at.
"""
P = 'physics-and-chemistry-'

# The scheme sets a few signs as glyphs that carry no character map, so the text layer reports each glyph's id as its
# character. SymbolMT 32 is "=" (read as a space: "12/6 = 2.0 (A)", p10; "14/53.5 × 100 = 26.2%", p14; seventeen in
# the scheme, every one an equals sign). TimesNewRomanPSMT (the text face): 159 the "Ω" of "= 3 + 3 = 6 (Ω)" (p10),
# 302, 533 and 534 the "α", "β" and "γ" of "alpha / α", "beta / β", "gamma / γ" (p13); each id is used once in the
# scheme. Each looked at on its page.
GLYPHS = {'SymbolMT': {32: '='}, 'TimesNewRomanPSMT': {159: 'Ω', 302: 'α', 533: 'β', 534: 'γ'}}

# Paper words used as stems (each lifted from the paper).
_CURL = ('Figure 4 shows a curling stone from a team event in the Winter Olympics. It is thrown along a frozen '
         'horizontal ice track to reach a target. During a practice session on an empty track, a curling stone of mass '
         '18 kg is released with an initial velocity of 2 m s–1 and it eventually stops after moving 25 m.')
_G = '[acceleration due to gravity, g = 9.8 m s–2]'
_BRUSH = ('Team members use special brushes on the ice directly in front of the moving curling stone to smoothen the '
          'surface of the ice.')
_F5S = 'Figure 5 shows two plane mirrors found inside a periscope, a device which is based on the laws of reflection.'
_F6S = 'Figure 6 shows a pin placed 12 cm in front of a concave mirror of focal length 4 cm. F is its focus.'
_EQN = 'A temperature θ on the Celsius scale is calculated using the equation:'

# Paper figures and lines (each crop opened and looked at).
# (The typed text flattens the fraction, "g = GM d²": the crop prints the whole ask and stands for it.)
_Q1C = {'page': 2, 'rect': (98, 216, 345, 254), 'prompt': True,
        'alt': 'The paper\'s line for Q1(c): In the equation g = GM over d squared, set as a fraction, what does d '
               'represent?'}
_FIG1 = {'page': 2, 'rect': (392, 282, 545, 386),
         'alt': 'Figure 1: five parallel rays, each with an arrow, travel to the right and meet a tall lens drawn '
                'bulging outwards on both faces; after the lens the rays close in, cross at a point marked F and '
                'spread out again.'}
_FIG2 = {'page': 2, 'rect': (365, 430, 575, 502),
         'alt': 'Figure 2: two identical waves drawn one above the other, in step with each other; an arrow points '
                'from them to a single wave of the same wavelength and about twice the height.'}
_FIG3 = {'page': 2, 'rect': (433, 608, 548, 724),
         'alt': 'Figure 3: a circuit diagram of two capacitors, each marked 5 μF, in two branches one above the other, '
                'joined at each side to a single wire.'}
_FIG4 = {'page': 3, 'rect': (441, 175, 555, 312),
         'alt': 'Figure 4: a photograph of a curling stone, a round flattened stone with a handle on top; above it an '
                'arrow labelled "direction of motion" points to the right.'}
_FIG5 = {'page': 3, 'rect': (428, 436, 575, 602),
         'alt': 'Figure 5: two plane mirrors drawn as short slanted lines hatched on the back, one at the top and one '
                'at the bottom, facing each other, with the two long upright sides of the periscope between them. An '
                'arrow labelled "light" points to the left towards the top mirror; X is marked to the left of the '
                'bottom mirror.'}
_FIG6 = {'page': 3, 'rect': (422, 628, 590, 722),
         'alt': 'Figure 6: a pin standing upright on a horizontal axis at the left; the axis runs to a concave mirror '
                'at the right, curving towards the pin and hatched on its back; a point marked F lies on the axis '
                'between them, nearer the mirror.'}
# (The typed text loses the equation and the symbols' subscripts: the crop prints the whole ask and stands for it.)
_Q4EQ = {'page': 4, 'rect': (70, 206, 420, 283), 'prompt': True,
         'alt': 'The paper\'s lines for Q4: A temperature θ on the Celsius scale is calculated using the equation: θ '
                'over 100 = (X subscript θ − X subscript 0) over (X subscript 100 − X subscript 0). What do the symbols '
                '(i) X subscript θ, (ii) X subscript 100, represent?'}

_Q5A = {'page': 4, 'rect': (98, 301, 295, 321),
        'alt': 'The paper\'s sentence for Q5(a): Copper is a good electrical conductor. The words electrical conductor '
               'are underlined.'}
_Q5TERMS = {'page': 4, 'rect': (98, 353, 510, 378),
            'alt': 'The paper\'s box of terms for Q5(a): potential difference, current, temperature, proportional.'}
_FIG7 = {'page': 4, 'rect': (372, 434, 524, 531),
         'alt': 'Figure 7: a circuit diagram. A battery marked 12 V in the top wire, and in the bottom wire two lamps '
                'one after the other, each marked 3 Ω.'}
_FIG8 = {'page': 4, 'rect': (357, 620, 522, 723),
         'holes': [(357, 704, 402, 721), (357, 620, 386, 625.6), (492, 620, 522, 625.6)],
         'alt': 'Figure 8: a transformer drawn as a square grey frame with a square hole. A is a line to the wire wound '
                'round the left-hand side of the frame, which has two leads; B is a line to the wire wound round the '
                'right-hand side, with fewer turns and two leads; C is a line to the grey frame at its lower right. '
                'The grey frame is continuous around the coils.',
         'labels': [('A', 'the part on the left-hand side of the frame, between the two leads on the left', True),
                    ('B', 'the part on the right-hand side of the frame, between the two leads on the right', True),
                    ('C', 'the grey frame itself', True)]}
_Q5B = {'page': 4, 'rect': (98, 569, 414, 588),
        'alt': 'The paper\'s sentence for Q5(b), in quotation marks: “Many devices plugged into a mains supply use a '
               'transformer.”'}
_F7S = 'Figure 7 shows a circuit with two lamps each of resistance 3 Ω connected in series to a 12 V battery.'
_F8S = 'Figure 8 shows a transformer.'


def _asking(fig, *letters):
    """A figure whose labels are asked on this card only where the card's question names them."""
    return {**fig, 'labels': [(k, m, k in letters) for k, m, _ in fig['labels']]}
_FIG9 = {'page': 5, 'rect': (160, 174, 382, 306),
         'alt': 'Figure 9: a cartoon of a girl standing with her arms held out, and to her right a dog in the air '
                'leaping towards her; under the dog an arrow points left towards the girl, marked 2 m s⁻¹.'}
_FIG10 = {'page': 5, 'rect': (150, 526, 446, 632),
          'alt': 'Figure 10: a row of five boxes, from left to right: Microwaves, A, Light, B, X-rays.',
          'labels': [('A', 'the region between Microwaves and Light', True),
                     ('B', 'the region between Light and X-rays', True)]}
_FIG11 = {'page': 6, 'rect': (222, 136, 366, 200),
          'alt': 'Figure 11: two small circles side by side with a gap between them, a plus sign in the left one and a '
                 'minus sign in the right one.'}
_Q6D = {'page': 6, 'rect': (98, 392, 496, 412),
        'alt': 'The paper\'s sentence for Q6(d): All radioactive isotopes decay with a certain half-life and emit '
               'nuclear radiation. The words radioactive and half-life are underlined.'}
_F9S = ('In Figure 9 a girl of mass 30 kg, standing still on a smooth horizontal surface, catches her dog of mass 12 kg '
        'moving horizontally through the air towards her at a velocity of 2 m s–1.')
_F10S = 'Figure 10 shows part of the electromagnetic spectrum which classifies regions of waves.'
_F11S = 'Figure 11 shows a pair of isolated and equal opposite charges.'
_FORCE = 'The force between the two charges is 0.80 N.'
_DECAY = 'All radioactive isotopes decay with a certain half-life and emit nuclear radiation.'
# (The nuclide's mass number and atomic number are lost in the typed text: the crop prints the whole ask.)
_Q7B = {'page': 7, 'rect': (98, 176, 402, 199), 'prompt': True,
        'alt': 'The paper\'s line for Q7(b): How many (i) protons, (ii) neutrons, are in an atom of B, written with '
               'mass number 11 and atomic number 5?'}
_Q7L = {'page': 7, 'rect': (110, 594, 410, 616),
        'alt': 'The paper\'s equation for Q7(l): Na2SO3 + HCl, an arrow, NaCl + a blank line + H2O.'}
_FIG12 = {'page': 7, 'rect': (474, 592, 536, 686),
          'alt': 'Figure 12: a structure drawn as a hexagon with a circle inside it, and a line from its top corner '
                 'to the letters OH.'}
_Q8U = {'page': 8, 'rect': (70, 254, 440, 273),
        'alt': 'The paper\'s sentence for Q8: Fluorine is the element with the highest first ionisation energy in its '
               'group. The words first ionisation energy are underlined.'}
_Q9EQ1 = {'page': 8, 'rect': (125, 466, 380, 493),
          'alt': 'The paper\'s reaction for Q9(a): CuSO4(aq) + Mg(s), an arrow, Cu(s) + MgSO4(aq).'}
_Q9EQ2 = {'page': 8, 'rect': (125, 543, 305, 564),
          'alt': 'The paper\'s reaction for Q9(a): CuO + H2, an arrow, a blank + a blank.'}
_FL = 'The element fluorine is located in a group on the right hand side of the periodic table.'
_OXIDES = ('Each of the following elements combines with oxygen to form a stable oxide: calcium (Ca) sulfur (S) '
           'sodium (Na)')
_Q10U = {'page': 9, 'rect': (70, 54, 452, 89),
         'alt': 'The paper\'s sentence for Q10: In a titration experiment, a standard solution of hydrochloric acid '
                '(HCl) was used to find the concentration of a potassium hydroxide (KOH) solution. The words standard '
                'solution are underlined.'}
_FIG13 = {'page': 9, 'rect': (462, 98, 552, 318),
          'alt': 'Figure 13: two upright pieces of glassware. A, on the left, is a narrow tube with a bulb at its '
                 'middle and a mark on the stem above the bulb; B, on the right, is a longer tube with a scale down '
                 'its side and a tap near its foot.',
          'labels': [('A', 'the narrow tube with a bulb at its middle, on the left', True),
                     ('B', 'the long tube with a scale down its side and a tap near its foot, on the right', True)]}
_Q10EQ = {'page': 9, 'rect': (150, 400, 380, 420),
          'alt': 'The paper\'s equation for Q10(vii): HCl + KOH, an arrow, a blank + a blank.'}
_Q11U = {'page': 9, 'rect': (70, 463, 500, 483),
         'alt': 'The paper\'s sentence for Q11: Ethyne (acetylene) (C2H2) is the first member of a homologous series of '
                'hydrocarbons. The words homologous series and the word hydrocarbons are underlined.'}
_FIG14 = {'page': 9, 'rect': (478, 552, 560, 714),
          'alt': 'Figure 14: a funnel with a tap, holding a liquid labelled X, fitted through a stopper into a conical '
                 'flask; drops fall from the funnel on to a dark solid at the bottom of the flask, labelled Y.',
          'labels': [('X', 'the liquid in the funnel above the tap', True),
                     ('Y', 'the dark solid at the bottom of the flask', True)]}
_Q12EQ = {'page': 10, 'rect': (98, 125, 452, 171),
          'alt': 'The paper\'s lines for Q12(a): Sodium and chlorine react together to form sodium chloride as follows: '
                 '2Na + Cl2, an arrow, 2NaCl.'}
_FIG15 = {'page': 10, 'rect': (408, 308, 562, 480),
          'alt': 'Figure 15: a funnel with a bulb, holding a liquid labelled A, fitted through a stopper into a round '
                 'flask, its stem reaching down to pieces of a solid labelled B at the bottom of the flask. A tube '
                 'leads from the side of the flask\'s neck across and down into an upright gas jar on the right.',
          'labels': [('A', 'the liquid in the funnel at the top of the flask', True),
                     ('B', 'the solid pieces at the bottom of the flask', True)]}
_FIG16 = {'page': 10, 'rect': (396, 500, 544, 704),
          'alt': 'Figure 16: a container of liquid with two black rods standing up through its base, the left one '
                 'labelled electrode, joined underneath to a battery. An upturned tube stands over each rod with '
                 'bubbles rising in it: the tube labelled A, on the left, holds more gas above its liquid than the '
                 'tube labelled B, on the right.',
          'labels': [('A', 'the gas collected in the left-hand tube', True),
                     ('B', 'the gas collected in the right-hand tube', True)]}
_TITR = ('In a titration experiment, a standard solution of hydrochloric acid (HCl) was used to find the concentration '
         'of a potassium hydroxide (KOH) solution.')
_F13S = 'Figure 13 shows some items of equipment used.'
_ENDPT = ('In the titration, the end-point was reached when 22.5 cm3 of 0.16 M hydrochloric acid solution reacted with '
          '20.0 cm3 of the potassium hydroxide solution.')
_ETHYNE = 'Ethyne (acetylene) (C2H2) is the first member of a homologous series of hydrocarbons.'
_F14S = 'Figure 14 shows part of the apparatus used to prepare a sample of ethyne gas.'
_OBS = 'What is observed when a sample of ethyne gas'
_DATA12 = '[Na = 23; Cl = 35.5]'
_CALC12 = '34.5 g of sodium was used in this reaction, calculate'
_F15S = 'Figure 15 shows carbon dioxide (CO2) gas being prepared.'
_F16S = 'Figure 16 shows an apparatus used to demonstrate the electrolysis of water.'
_LITMUS = 'What is observed when carbon dioxide is bubbled through a solution of blue litmus?'
LEDGER = {
    # ---------------------------------------------------------------- Q1 --
    # The paper's text layer sets the fraction GM/d² flat: the line is shown. Line 0, "d", is the reprint's fraction.
    'Q1(c)': {'rows': [('pt', 1, 6)], 'picture': False, 'qfigure': _Q1C},
    'Q1(e)': {'picture': False, 'qfigure': _FIG1},
    'Q1(f)': {'topic': P + '5-7'},
    'Q1(h)': {'picture': False, 'qfigure': _FIG2, 'topic': P + '3-1'},
    'Q1(j)': {'topic': P + '6-12'},
    'Q1(k)': {'topic': P + '6-12'},
    # Figure 3 is the two capacitors. The scheme's note on the series formula is set as fractions the text layer
    # flattens ("1 1 2", "5 5 5"): shown.
    'Q1(m)': {'rows': [('pt', 0, 6, {'note': 'The scheme\'s note on using the series formula is shown below.'})],
              'picture': False, 'qfigure': _FIG3,
              'solution': {'page': 4, 'rect': (40, 224.5, 548, 274),
                           'alt': 'The marking scheme\'s working: 5 + 5 = 10 (μF), …6; then its note [1/5 + 1/5 = 2/5 '
                                  '…3 / 2.5 …5][5 × 5 = 25 (μF) or C = Q/V …3].'}},
    'Q1(n)': {'topic': P + '7-8'},

    # ---------------------------------------------------------------- Q2 --
    # The kinetic energy ("2×3 or 6": two wordings side by side, "//" between them, each half "…3", or the formula
    # "…6": a route each) is the question's own ask. "Define (i) weight" ("2×3", six wordings side by side, each line
    # kept whole) is answered in the same unit: the census leaf (i), filed at its roman.
    'Q2': {'split': [
        {'question': 'What is meant by the kinetic energy of a moving object?',
         'rows': [('pt', 0, 3, {'piece': 1, 'route': 'A'}), ('pt', 1, 3, {'piece': 1, 'route': 'A', 'note': 0}),
                  ('pt', 0, 3, {'piece': 2, 'route': 'B'}), ('pt', 1, 3, {'piece': 2, 'route': 'B'}),
                  ('pt', 3, 6, {'route': 'C'})],
         'note': 'The scheme prints two wordings side by side, "//" between them, each half "…3", then "or" and the '
                 'formula, "…6".',
         'topic': P + '0-9'},
        {'stem': [], 'question': 'Define (i) weight,', 'rows': [('pt', 4, 3), ('pt', 5, 3, {'note': 1})],
         'note': 'The scheme prints six wordings side by side, "//" between them, each half "…3".',
         'roman': 'i', 'topic': P + '0-4'}],
        'picture': False},
    # (ii) ("2×3", three wordings, "/" between them, each line kept whole) and "State one of Newton's laws of motion."
    # ("2×3": the three laws, "or" between them, a route each), printed after (ii) before the (24): (ii)'s cards.
    'Q2(ii)': {'split': [
        {'stem': ['Define'], 'question': 'work.', 'rows': [('pt', 0, 3), ('pt', 1, 3)], 'topic': P + '0-8'},
        {'stem': [], 'question': 'State one of Newton’s laws of motion.',
         'rows': [('pt', [2, 3], 3, {'route': 'first law'}), ('pt', 4, 3, {'route': 'first law'}),
                  ('pt', 6, 3, {'route': 'second law'}), ('pt', 7, 3, {'route': 'second law', 'note': 0}),
                  ('pt', 9, 3, {'route': 'third law'}), ('pt', 10, 3, {'route': 'third law', 'note': 1})],
         'note': 'The scheme adds "[Newton’s law of gravitation unacceptable]".',
         'topic': P + '0-2'}],
        'picture': False},
    # Figure 4 is a photograph of the stone; its mass, speed and distance are in the words.
    'Q2(iii)': {'stem': [_CURL, _G, 'Calculate'], 'picture': False, 'topic': P + '0-4'},
    'Q2(iv)': {'stem': [_CURL, 'Calculate'], 'picture': False, 'topic': P + '0-9'},
    # Two methods, "or" between them, each "2×3": a route each (the second method's lines are priced in pairs).
    'Q2(v)': {'stem': [_CURL, 'Calculate'],
              'rows': [('pt', 0, 3, {'route': 'A'}), ('pt', 1, 3, {'route': 'A', 'note': 0}),
                       ('pt', [3, 4], 3, {'route': 'B'}), ('pt', [5, 6], 3, {'route': 'B', 'note': 1})],
              'picture': False, 'topic': P + '0-0'},
    'Q2(vi)': {'stem': [_CURL, 'Calculate'], 'picture': False, 'topic': P + '0-2'},
    # (vii) ("2×3"), then the brushes ("6") and the diagram ("any two 2×3"), printed after (vii)'s (30): the
    # question's own, a card each. The diagram's priced line carries its closing "any two 2×3" glued to its last
    # force (a reader defect, reported): the menu is the three labels of the scheme's drawing, the drawing shown.
    'Q2(vii)': {'split': [
        {'stem': [_CURL, 'Calculate'], 'question': 'the total work done on the curling stone.',
         'rows': [('pt', 0, 3), ('pt', 1, 3, {'note': 0})], 'topic': P + '0-8'},
        {'stem': [_BRUSH], 'question': 'What effect does this have on the horizontal force acting on the curling stone?',
         'rows': [('pt', [2, 3], 6, {'note': 1})], 'at': 'Q2', 'topic': P + '0-2'},
        {'stem': [], 'question': 'Draw a diagram showing two forces acting on the moving curling stone.',
         'rows': [('any', [7, 5, 6], 2, [3, 3], {'note': 2})],
         'note': 'The scheme draws the stone with its forces, shown below, and prices its list of them "any two 2×3"; '
                 'the options here are the labels of its drawing.',
         'qfigure': _FIG4,
         'solution': {'page': 6, 'rect': (40, 639, 548, 800),
                      'alt': 'The marking scheme\'s answer: weight down, (normal reaction) force upwards, (friction) '
                             'force left, any two 2×3; [arrows sufficient][friction arrow can be at an angle but must '
                             'be to left]. Below, its drawing of the stone: an arrow pointing up labelled Force from '
                             'ice, an arrow pointing left labelled Force from ice, friction, and an arrow pointing '
                             'down labelled Weight.'},
         'at': 'Q2', 'topic': P + '0-2'}],
        'picture': False},

    # ---------------------------------------------------------------- Q3 --
    # Six asks, each its own tariff ("2×3, 2×3"; "6, 6", "any two… 2×6"; "4×3", the scheme's completed figure shown;
    # "4×3", the calculation set as fractions the text layer garbles and a scale diagram, "/" between them on each
    # line; "6"; "4×3", two tables, each a menu of printed statements priced any four at 3 marks).
    'Q3': {'split': [
        {'question': 'State the laws of reflection of light.',
         'rows': [('pt', 0, 3), ('pt', 1, 3, {'note': 0}), ('pt', 2, 3), ('pt', 3, 3, {'note': 2})],
         'note': 'The scheme adds "[refraction instead of reflection (–1)]" under each law, and "[Snell’s law …3]".',
         'topic': P + '5-0'},
        {'question': 'Give two properties of the image formed by a plane mirror.',
         'rows': [('any', [[4, 5]], 2, [6, 6], {'sep': ','})]},
        {'stem': [_F5S],
         'question': 'Copy Figure 5 into your answerbook and complete it to show the path of light through the '
                     'periscope to the observer at X.',
         'rows': [('crit', 7, 3), ('crit', 8, 3), ('crit', 9, 3), ('crit', 10, 3, {'note': 5})],
         'note': 'The scheme draws the completed figure, shown below, and adds "[ray between mirrors not vertical '
                 '(–1)]".',
         'qfigure': _FIG5,
         'solution': {'page': 7, 'rect': (398, 298, 523.5, 456),
                      'alt': 'The marking scheme\'s Figure 5 completed: the ray of light travels level to the left and '
                             'strikes the top mirror, is reflected straight down to the bottom mirror, and is '
                             'reflected level to the left towards X; each part of the ray carries an arrow.'},
         'topic': P + '5-0'},
        {'stem': [_F6S], 'question': 'What is the distance of the image of the pin from the concave mirror?',
         'rows': [('pt', 11, 3, {'piece': 2, 'sep': ' / ',
                                 'note': 'Or the first line of the scheme\'s calculation, shown below.'}),
                  ('pt', 13, 3, {'piece': 2, 'sep': ' / ',
                                 'note': 'Or the second line of the scheme\'s calculation, shown below.'}),
                  ('pt', 14, 3, {'piece': 2, 'sep': ' / ',
                                 'note': 'Or the third line of the scheme\'s calculation, shown below.'}),
                  ('pt', 15, 3, {'note': 7})],
         'note': 'The scheme prints two methods side by side, "/" between them, each line "…3": a calculation set as '
                 'fractions, shown below, and a ray diagram on scaled paper.',
         'qfigure': _FIG6,
         'solution': {'page': 7, 'rect': (40, 526, 548, 647),
                      'alt': 'The marking scheme\'s working: 1/u + 1/v = 1/f / ray diagram attempt using scaled paper, '
                             '…3; 1/12 + 1/v = 1/4 / one ray reflected correctly, …3; 1/v = 1/4 − 1/12 = 1/6 / second '
                             'ray reflected correctly, …3; v = 6 (cm) / image located at 6 (cm) on scale, …3; [error '
                             'in fractions, scale if image between F and 2F (–1)].'}},
        {'question': 'Give one use of a concave mirror.',
         'rows': [('any', [[16, 17, 18]], 1, [6], {'sep': ',', 'note': 8})]},
        {'stem': [_F5S, _F6S],
         'question': 'Give two differences between this image formed in the concave mirror and an image of an object '
                     'formed when using a periscope.',
         'rows': [('any',
           [{'page': 8, 'cells': [(43, 133, 166, 147), (43, 146, 262, 160)]},
            {'page': 8, 'cells': [(295, 133, 392, 147), (295, 146, 527, 160)]},
            {'page': 8, 'cells': [(43, 133, 166, 147), (43, 159, 262, 186)]},
            {'page': 8, 'cells': [(295, 133, 392, 147), (295, 159, 527, 186)]},
            {'page': 8, 'cells': [(43, 133, 166, 147), (43, 185, 262, 199)]},
            {'page': 8, 'cells': [(295, 133, 392, 147), (295, 185, 527, 199)]},
            {'page': 8, 'cells': [(43, 133, 166, 147), (43, 198, 262, 212)]},
            {'page': 8, 'cells': [(295, 133, 392, 147), (295, 198, 527, 212)]},
            {'page': 8, 'cells': [(43, 133, 166, 147), (43, 212, 262, 225.5)]},
            {'page': 8, 'cells': [(295, 133, 392, 147), (295, 212, 527, 225.5)]},
            {'page': 8, 'cells': [(43, 133, 166, 147), (43, 225.5, 262, 251)]},
            {'page': 8, 'cells': [(295, 133, 392, 147), (295, 225.5, 527, 251)]},
            {'page': 8, 'cells': [(43, 133, 166, 147), (43, 251, 262, 265)]},
            {'page': 8, 'cells': [(295, 133, 392, 147), (295, 251, 527, 265)]}],
           4,
           [3, 3, 3, 3],
           {'route': 'diagram or real image',
            'note': 'The scheme prices this table “any four …4×3”; each selected printed statement earns 3 marks.'}),
          ('any',
           [{'page': 8, 'cells': [(43, 341, 166, 355), (43, 354.5, 264, 368)]},
            {'page': 8, 'cells': [(295, 341, 392, 355), (295, 354.5, 527, 368)]},
            {'page': 8, 'cells': [(43, 341, 166, 355), (43, 394, 264, 420)]},
            {'page': 8, 'cells': [(295, 341, 392, 355), (295, 394, 527, 420)]},
            {'page': 8, 'cells': [(43, 341, 166, 355), (43, 420, 264, 433.5)]},
            {'page': 8, 'cells': [(295, 341, 392, 355), (295, 420, 527, 433.5)]},
            {'page': 8, 'cells': [(43, 341, 166, 355), (43, 433.5, 264, 447)]},
            {'page': 8, 'cells': [(295, 341, 392, 355), (295, 433.5, 527, 447)]},
            {'page': 8, 'cells': [(43, 341, 166, 355), (295, 341, 392, 355), (270, 368, 305, 381.5)]},
            {'page': 8, 'cells': [(43, 341, 166, 355), (295, 341, 392, 355), (274, 381.5, 302, 394.5)]}],
           4,
           [3, 3, 3, 3],
           {'route': 'use or virtual image',
            'note': 'The scheme gives this alternative reading of “this image”, also “any four …4×3”.'})],
         'solution': {'page': 8, 'rect': (37, 104, 548, 472),
                      'alt': 'The marking scheme\'s two tables, each with the columns Image in concave mirror and '
                             'Image in Periscope. First, where candidate takes ‘this image’ to refer to the diagram or '
                             'a real image: diminished, same size as object; real or can be formed on a screen or '
                             'caused by actual intersection of light rays, virtual, or cannot be formed on a screen or '
                             'caused by apparent intersection of light rays; inverted, upright or erect; laterally '
                             'inverted, no lateral inversion; image not at infinity or close to mirror, image at '
                             'infinity or far away; image and object are at different distances to the concave mirror, '
                             'image and object are equidistant from the plane mirrors; image and object are in same '
                             'horizontal plane, image and object in two different horizontal planes; any four …4×3. '
                             'Or, where candidate takes this image to refer to their use of a concave mirror or a '
                             'virtual image: magnified, same size as object; virtual (across both columns); erect '
                             '(across both columns); image and object are at different distances to the concave '
                             'mirror, image and object are equidistant from the plane mirrors; image not at infinity '
                             'or close to mirror, image at infinity or far away; image and object are in same '
                             'horizontal plane, image and object in two different horizontal planes; any four …4×3.'}}],
        'picture': False, 'topic': P + '5-1'},

    # ---------------------------------------------------------------- Q4 --
    # The census holds Q4 whole (its two runs of romans, each inside one sentence, print (i) and (ii) twice): every
    # ask is filed at Q4, a card each, in printed order. The scheme reads the runs into two units: (i) holds heat
    # ("6") and the first symbol's lines; (ii) temperature ("6") and every ask after it.
    'Q4(i)': {'split': [
        {'stem': [], 'question': 'Explain the terms (i) heat,', 'rows': [('pt', 0, 6)], 'at': 'Q4'}],
        'picture': False, 'topic': P + '2-0'},
    # Temperature ("6"), the Kelvin zero ("3"), the other thermometer ("6"), the calibration ("6, 3, 3": "first correct
    # point…6, any two other points…2×3"), the disadvantage ("6"), the thermometric property ("6") and its example
    # ("9"). The two symbols, "(i) Xθ, (ii) X100", each print "2×3" (read as cells of answer lines, not tariffs) under
    # the paper's one (12): one card on the (12), each symbol's two lines its rows. Their subscripts and the equation
    # are garbled in the paper's text layer: the crop prints the whole ask and stands for it.
    'Q4(ii)': {'split': [
        {'stem': ['Explain the terms'], 'question': 'temperature.', 'rows': [('pt', 0, 6)], 'at': 'Q4',
         'topic': P + '1-0'},
        {'stem': ['The kelvin is the SI unit used to measure temperature.'],
         'question': 'What is the significance of the temperature zero on the Kelvin scale?',
         'rows': [('any', [[1, 2]], 1, [3], {'sep': ',', 'note': 0})], 'at': 'Q4'},
        {'stem': ['A mercury thermometer is a common type of laboratory thermometer.'],
         'question': 'Name one other type of thermometer.',
         'rows': [('any', [3], 1, [6], {'sep': ',', 'note': 1})], 'at': 'Q4'},
        {'stem': [], 'question': 'Describe an experiment to calibrate an unmarked mercury thermometer.',
         'rows': [('any', [4, 5, 6, 7], 3, [6, 3, 3], {'note': 2})],
         'note': 'The scheme prices the points "first correct point…6, any two other points…2×3".', 'at': 'Q4'},
        {'stem': [], 'question': 'Give one disadvantage of a mercury thermometer.',
         'rows': [('any', [[10, 11]], 1, [6], {'sep': ',', 'note': 3})], 'at': 'Q4'},
        {'stem': [], 'question': 'What is meant by a thermometric property?',
         'rows': [('pt', 12, 3), ('pt', 13, 3)], 'at': 'Q4', 'topic': P + '1-1'},
        {'stem': [], 'question': 'Give one example of a thermometric property.',
         'rows': [('any', [14], 1, [9], {'sep': '/'})], 'at': 'Q4', 'topic': P + '1-1'},
        {'stem': [_EQN], 'question': 'What do the symbols (i) X , (ii) X , represent?',
         'rows': [('any', [{'unit': 'Q4(i)', 'line': 3}], 1, [3],
                   {'sep': '/', 'note': 'The scheme prices each symbol "2×3": this row and the next are (i)\'s.'}),
                  ('any', [{'unit': 'Q4(i)', 'line': 4}], 1, [3]),
                  ('any', [21], 1, [3], {'sep': '/', 'note': 'This row and the next are (ii)\'s.'}),
                  ('any', [22], 1, [3], {'sep': '/'})],
         'qfigure': _Q4EQ, 'at': 'Q4', 'by_mark': True}],
        'picture': False, 'topic': P + '1-2'},


    # ---------------------------------------------------------------- Q5 --
    # Two asks, each its own tariff ("3", "4×3"). The underlined term is seen only on the page; the four terms are
    # printed in a box (read as an answer line: not a row), shown as a crop.
    'Q5(a)': {'split': [
        {'stem': ['Copper is a good electrical conductor.'], 'question': 'Explain the underlined term.',
         'rows': [('pt', [0, 1], 3, {'note': 0})], 'qfigure': _Q5A, 'topic': P + '6-10'},
        {'stem': ['The following terms are used in stating Ohm’s law:'],
         'question': 'Using these terms, copy and complete the following statement of Ohm’s law: “The through a '
                     'conductor is to the between its ends at constant”',
         'rows': [('pt', 3, 3), ('pt', 4, 3), ('pt', 5, 3), ('pt', 6, 3, {'note': 1})], 'qfigure': _Q5TERMS}],
        'picture': False, 'topic': P + '6-11'},
    # (i) ("2×3"). Its two bracketed notes are set as stacked fractions the text layer garbles: the working is shown.
    'Q5(a)(i)': {'stem': [_F7S, 'Calculate'],
                 'rows': [('pt', 0, 3),
                          ('pt', 1, 3, {'note': 'The scheme adds two bracketed notes set as fractions; its working is '
                                                'shown below.'})],
                 'picture': False, 'qfigure': _FIG7,
                 'solution': {'page': 10, 'rect': (40, 412, 548, 500),
                              'alt': 'The marking scheme\'s working: R = R1 + R2, …3; = 3 + 3 = 6 (Ω), …3; [V = IR / '
                                     'R = V over I …3 but not if used in (ii)]; [1 over 3 + 1 over 3 = 2 over 3 …3 / '
                                     '1.5 …5].'},
                 'topic': P + '6-11'},
    # (ii) ("2×3"; the formula's second form is a stacked fraction: its first wording is the row, the working shown)
    # and the parallel circuit ("2×3", two priced lines beside the scheme's drawing), printed after (ii) before the
    # (18): (ii)'s cards.
    'Q5(a)(ii)': {'split': [
        {'stem': [_F7S, 'Calculate'], 'question': 'the current in the circuit.',
         'rows': [('pt', 0, 3, {'piece': 1, 'sep': ' / ',
                                'note': 'The scheme also accepts the formula written as a fraction; its working is '
                                        'shown below.'}),
                  ('pt', 1, 3)],
         'qfigure': _FIG7,
         'solution': {'page': 10, 'rect': (40, 528, 548, 595),
                      'alt': 'The marking scheme\'s working: V = IR / I = V over R, …3; = 12 over 6 = 2.0 (A), …3.'}},
        {'stem': [_F7S], 'question': 'Draw a circuit diagram to show how to connect the two lamps in parallel.',
         'rows': [('crit', 2, 3), ('crit', 3, 3)],
         'note': 'The scheme draws the circuit, shown below.',
         'qfigure': _FIG7,
         'solution': {'page': 10, 'rect': (48, 634, 170, 720),
                      'alt': 'The marking scheme\'s circuit: a wire from the left meets a junction and splits into '
                             'two branches, one above the other, with one lamp in each; the branches join again at a '
                             'junction on the right, where a wire leaves.'}}],
        'picture': False, 'topic': P + '6-11'},
    # Five asks, each its own tariff ("6", "6", "3×3", "2×3", "6"). The devices and the differences are lists, one
    # asked for. The lead-in is a quotation: the lift drops the mark it opens with (it starts at the first word), so
    # the sentence is shown as the paper prints it. The formula and substitution of the turns calculation are stacked
    # fractions the text layer garbles (lines 6 to 10): an 'ask' row, the working shown; so is its bracketed note.
    # Figure 8's crop cannot leave out the last word, "supply.", of the paper's sentence set beside its caption.
    'Q5(b)': {'split': [
        {'stem': [], 'question': 'Name one device which uses a transformer.',
         'rows': [('any', [0], 1, [6], {'sep': ','})], 'qfigure': _Q5B},
        {'stem': [], 'question': 'Give one difference between a mains supply and a battery.',
         'rows': [('any', [[1, 2]], 1, [6], {'sep': '/'})], 'qfigure': _Q5B, 'topic': P + '6-17'},
        {'stem': [_F8S], 'question': 'Identify the parts labelled A, B and C.',
         'rows': [('pt', 3, 3), ('pt', 4, 3), ('pt', 5, 3)], 'qfigure': _FIG8},
        {'stem': [_F8S, 'Part A has 345 turns and is connected to a 230 V a.c. supply.'],
         'question': 'If the output voltage is 30 V, calculate the number of turns needed on part B.',
         'rows': [('ask', 3, {'note': 'This row is the scheme\'s formula and substitution, set as fractions, shown '
                                      'below, priced …3.'}),
                  ('pt', 11, 3, {'note': 'The scheme adds a bracketed note set as fractions, shown below.'})],
         'qfigure': _asking(_FIG8),
         'solution': {'page': 11, 'rect': (40, 310, 548, 397),
                      'alt': 'The marking scheme\'s working: Vp over Vs = Np over Ns / 345 over Vs = 230 over 30, …3; '
                             '(Vs =) 45 (V), …3; [Vp over Vs = Ns over Np, (Vs =) 2 645 (V) (–1)].'}},
        {'stem': [], 'question': 'Why does a transformer become warm during use?',
         'rows': [('pt', 16, 6, {'note': 1})]}],
        'picture': False, 'topic': P + '6-18'},


    # ---------------------------------------------------------------- Q6 --
    # Two asks, each its own tariff ("6, 2×3", "6"). The principle is printed as three wordings side by side, "//"
    # between them, over three lines ("…6", "…3", "…3"): the lines as printed (nine rows as routes pass the card's six).
    'Q6(a)': {'split': [
        {'stem': [], 'question': 'State the principle of conservation of momentum.',
         'rows': [('pt', 0, 6), ('pt', 1, 3), ('pt', 2, 3, {'note': 0})],
         'note': 'The scheme prints three wordings side by side, "//" between them, over its three lines. It adds '
                 '"[principle of conservation of energy …6]".'},
        {'stem': [_F9S], 'question': 'Why has the girl no momentum before she catches the dog?',
         'rows': [('pt', 3, 6)], 'qfigure': _FIG9}],
        'picture': False, 'topic': P + '0-3'},
    'Q6(a)(i)': {'stem': [_F9S, 'Calculate'], 'picture': False, 'qfigure': _FIG9, 'topic': P + '0-3'},
    # (ii) ("3×3"): three lines "…3", then the answer on a fourth line with no mark of its own: the three priced lines
    # are the rows, the block shown.
    'Q6(a)(ii)': {'stem': [_F9S, 'Calculate'],
                  'rows': [('pt', 0, 3), ('pt', 1, 3), ('pt', 2, 3)],
                  'note': 'The scheme prints a fourth line, the answer, without a mark, after these three: its lines '
                          'are shown below.',
                  'picture': False, 'qfigure': _FIG9,
                  'solution': {'page': 12, 'rect': (40, 340, 548, 392),
                               'alt': 'The marking scheme\'s lines for (ii): m1u1 + m2u2 = m1v1 + m2v2 / m1u1 + m2u2 '
                                      '= (m1 + m2)v or equivalent, …3; (m1u1 + m2u2 =) (30 × 0) + (12 × 2) = 24, …3; '
                                      '(m1v1 + m2v2 =) 30 v + 12 v (= 42 v) / (m1 + m2)v = (30 + 12) v (= 42 v), …3; '
                                      'v = 24/42 = 0.57 (0.57 – 0.6) (kg m s⁻¹).'},
                  'topic': P + '0-3'},
    # The census holds Q6(b) whole. The property ("6", one of a list) and, at its roman, region A ("6"); region B
    # ("6"), the use ("any one …6") and the detection ("6, 3") are filed from (ii)'s unit, the last two at the letter.
    # The list of uses holds commas inside a bracket ("optical brighteners (in detergents, paper, etc)"), which a cut
    # at its commas would break: it is one row as printed, priced "any one …6". Figure 10 is the strip of regions.
    'Q6(b)': {'split': [
        {'stem': [_F10S], 'question': 'Give one property common to all regions of the electromagnetic spectrum.',
         'rows': [('any', [[0, 1]], 1, [6], {'sep': '/'})], 'qfigure': _asking(_FIG10)},
        {'stem': [_F10S], 'question': 'Name each of the regions labelled (i) A,',
         'rows': [('pt', 0, 6, {'unit': 'Q6(b)(i)', 'note': 0})], 'roman': 'i', 'qfigure': _asking(_FIG10, 'A')}],
        'picture': False, 'topic': P + '5-9'},
    'Q6(b)(ii)': {'split': [
        {'stem': [_F10S, 'Name each of the regions labelled'], 'question': 'B.',
         'rows': [('pt', 0, 6, {'note': 0})], 'qfigure': _asking(_FIG10, 'B')},
        {'stem': [_F10S], 'question': 'Give one use of the electromagnetic waves found at B.',
         'rows': [('pt', [1, 2, 3], 6, {'note': 'The scheme prices this list "any one …6".'})],
         'qfigure': _asking(_FIG10), 'at': 'Q6(b)'},
        {'stem': [_F10S], 'question': 'Describe how you could detect the electromagnetic waves found at A.',
         'rows': [('pt', 5, 6), ('pt', 6, 3)], 'qfigure': _asking(_FIG10), 'at': 'Q6(b)'}],
        'picture': False, 'topic': P + '5-9'},
    # Five cards for six tariffs ("6", "6, 3", "6", "6", "3", "3"): the attraction and its reason, printed on one
    # line, are one card ("6" + "6"). The field pattern is a drawing priced by two criteria: the scheme's is shown.
    'Q6(c)': {'split': [
        {'stem': [], 'question': 'What is an electric field?', 'rows': [('pt', 0, 3), ('pt', 1, 3)]},
        {'stem': [_F11S], 'question': 'Copy the diagram and sketch the electric field pattern around the charges.',
         'rows': [('crit', 2, 6), ('crit', 3, 3)],
         'note': 'The scheme draws the field pattern, shown below.',
         'qfigure': _FIG11,
         'solution': {'page': 13, 'rect': (322, 184, 486, 304),
                      'alt': 'The marking scheme\'s field pattern: a dark sphere marked plus on the left and one marked '
                             'minus on the right; curved lines run from the plus sphere to the minus sphere, bulging '
                             'above and below, with a straight line between them, and further lines run out from the '
                             'plus sphere and in to the minus sphere; the arrows point away from the plus sphere and '
                             'towards the minus sphere.'}},
        {'stem': [_F11S, _FORCE],
         'question': 'Is this an attractive or a repulsive force? Give a reason for your answer.',
         'rows': [('pt', 4, 6, {'note': 0}), ('pt', 5, 6)], 'topic': P + '6-4'},
        {'stem': [_F11S, _FORCE], 'question': 'What is the value of this force if one of the charges is doubled?',
         'rows': [('pt', 6, 3)], 'topic': P + '6-4'},
        {'stem': [_F11S, _FORCE],
         'question': 'What is the effect on the force if the distance between the charges is increased?',
         'rows': [('pt', 7, 3)], 'topic': P + '6-4'}],
        'picture': False, 'topic': P + '6-5'},
    # Four asks, each its own tariff ("4×3", "3×3", "6 or 2×3", "any one…6"). The underlined terms are seen only on
    # the page. The fraction: the answer ("…6") or, after "or", its two lines of working ("…3" each): a route each.
    # The uses are a list, one asked for.
    'Q6(d)': {'split': [
        {'stem': [_DECAY], 'question': 'Explain the underlined terms.',
         'rows': [('pt', 0, 3), ('pt', 1, 3, {'note': 0}), ('pt', 2, 3), ('pt', 3, 3, {'note': 1})],
         'qfigure': _Q6D},
        {'stem': [_DECAY], 'question': 'List the three types of nuclear radiation.',
         'rows': [('pt', 4, 3), ('pt', 5, 3), ('pt', 6, 3)]},
        {'stem': [], 'question': 'What fraction of a radioactive isotope will remain after a period of time equal to '
                                 'four half-lives?',
         'rows': [('pt', 7, 6, {'route': 'A'}), ('pt', 9, 3, {'route': 'B'}), ('pt', [10, 11], 3, {'route': 'B'})]},
        {'stem': [], 'question': 'Give one use of a radioactive isotope.',
         'rows': [('any', [[12, 13]], 1, [6], {'sep': ','})], 'topic': P + '7-8'}],
        'picture': False, 'topic': P + '7-6'},


    # ---------------------------------------------------------------- Q7 --
    # (b): a short item the scheme prices together ("2×3", "(i) 5 …3", "(ii) 6 …3"): one card on the printed 6.
    'Q7(b)': {'picture': False, 'qfigure': _Q7B},
    'Q7(f)': {'topic': P + '8-5'},
    # The paper prints the relative atomic masses under (g): the ask with its data line.
    'Q7(g)': {'question': 'Calculate the percentage of nitrogen by mass in ammonium chloride (NH4Cl). [H = 1; N = 14; '
                          'Cl = 35.5]'},
    'Q7(k)': {'topic': P + '8-0'},
    # The paper's equation holds a drawn arrow and a blank the text layer loses (and the scheme's reprint of it adds a
    # "2" before HCl): the paper's line is shown. The scheme prices three entries "any two…2×3": a menu; its completed
    # equation is shown.
    'Q7(l)': {'question': 'Copy, complete and balance the following equation:',
              'rows': [('any', [0, 1, 2], 2, [3, 3])],
              'picture': False, 'qfigure': _Q7L,
              'solution': {'page': 15, 'rect': (40, 218, 548, 291),
                           'alt': 'The marking scheme\'s completed equation: Na2SO3 + 2HCl → 2NaCl + SO2 + H2O, with '
                                  'the 2 before HCl, the 2NaCl, the SO2 and the H2O in bold. Under it: 2 HCl …3, '
                                  '2 NaCl …3, SO2 …3, any two…2×3.'},
              'topic': P + '8-5'},
    'Q7(m)': {'picture': False, 'topic': P + '8-3'},
    # Two points priced "first correct…5, second correct…1": the reader's menu. Figure 12 is the structure.
    'Q7(o)': {'picture': False, 'qfigure': _FIG12},


    # ---------------------------------------------------------------- Q8 --
    # The census holds Q8 whole. (i) and (ii) each print their own "6": a card each at its roman ((i)'s line is read
    # from the unit the reader opened at "(i) the same group"). The asks after (ii), each its own tariff ("6", "6",
    # "6", "2×3", "6", "2×3", "3, 6, 3", "6"), are filed at the question. The bond diagram is priced by two criteria
    # beside the scheme's two drawings (read as lines 6 to 10: not rows), shown. Neon: its configuration ("…3"), then
    # two of three points ("first correct point …6, second correct point…3") or, after "or", two lines ("…6", "…3"):
    # a route each.
    'Q8': {'split': [
        {'stem': [_FL], 'question': 'Name an element found in (i) the same group,',
         'rows': [('pt', 0, 6, {'unit': 'Q8(i)', 'note': 0})],
         'note': 'The scheme adds "[allow atomic symbols]".', 'roman': 'i'}],
        'picture': False, 'topic': P + '8-0'},
    'Q8(ii)': {'split': [
        {'stem': [_FL, 'Name an element found in'], 'question': 'the same period, as fluorine.',
         'rows': [('pt', 0, 6, {'note': 0})], 'note': 'The scheme adds "[allow atomic symbols]".'},
        {'stem': [_FL], 'question': 'Give a common property of the elements found in this group.',
         'rows': [('any', [1], 1, [6], {'sep': '/'})], 'at': 'Q8'},
        {'stem': [], 'question': 'Give the electronic configuration (s, p) of an atom of fluorine.',
         'rows': [('pt', 2, 3), ('pt', 3, 3)], 'at': 'Q8'},
        {'stem': [], 'question': 'State the type of bond formed when two atoms of fluorine combine.',
         'rows': [('pt', 4, 6, {'note': 2})], 'at': 'Q8', 'topic': P + '8-1'},
        {'stem': ['State the type of bond formed when two atoms of fluorine combine.'],
         'question': 'Describe, with the aid of a diagram, how this bond is formed.',
         'rows': [('crit', 5, 3), ('crit', 11, 3)],
         'note': 'The scheme draws the bond forming in two ways, shown below.',
         'solution': {'page': 16, 'rect': (40, 402, 548, 472),
                      'alt': 'The marking scheme\'s two drawings. On the left, in dots and crosses: an F with seven '
                             'dots around it, a plus sign, an F with seven crosses around it, an arrow, and the two '
                             'F side by side with one dot and one cross between them, each F keeping its other six. '
                             'On the right, in shells: two fluorine atoms, each a nucleus marked F inside two rings '
                             'of electrons, an arrow, and the two atoms with their outer rings overlapping and two '
                             'electrons in the overlap.'},
         'at': 'Q8', 'topic': P + '8-1'},
        {'stem': [], 'question': 'Name another type of bond formed by fluorine in its compounds.',
         'rows': [('any', [12], 1, [6], {'sep': ',', 'note': 3})], 'at': 'Q8', 'topic': P + '8-1'},
        {'stem': ['Fluorine is the element with the highest first ionisation energy in its group.'],
         'question': 'Explain the underlined term.', 'rows': [('pt', 13, 3), ('pt', 14, 3)],
         'qfigure': _Q8U, 'at': 'Q8'},
        {'stem': [], 'question': 'Using the electronic configuration of neon, explain why neon has a higher first '
                                 'ionisation energy value than fluorine.',
         'rows': [('pt', 15, 3),
                  ('any', [17, 18, 19], 2, [6, 3], {'route': 'A'}),
                  ('pt', 22, 6, {'route': 'B'}), ('pt', 23, 3, {'route': 'B'})],
         'note': 'The scheme prices the configuration "…3", "and" then either two of its three points, "first correct '
                 'point …6, second correct point…3", or, after "or", its two lines on the values across a period.',
         'at': 'Q8'},
        {'stem': [], 'question': 'Explain why first ionisation energy values decrease down a group in the periodic '
                                 'table.',
         'rows': [('pt', [24, 25], 6)], 'at': 'Q8'}],
        'picture': False, 'topic': P + '8-0'},

    # ---------------------------------------------------------------- Q9 --
    # Six asks, each its own tariff ("2×3", "6", "6", "6", "6 or 2×3", "3"). The two reactions hold drawn arrows the
    # text layer loses: the paper's lines are shown. The completed reaction ("…6") or its two products ("…3" each): a
    # route each.
    'Q9(a)': {'split': [
        {'stem': [], 'question': 'Define oxidation in terms of electron transfer.',
         'rows': [('pt', 0, 3), ('pt', 1, 3, {'note': 0})]},
        {'stem': [], 'question': 'As well as oxidation, name the other process which occurs during an oxidation '
                                 'reaction.',
         'rows': [('pt', 2, 6)]},
        {'stem': [], 'question': 'Identify the substance oxidised in the following reaction:',
         'rows': [('pt', 3, 6)], 'qfigure': _Q9EQ1},
        {'stem': [], 'question': 'What would you see happening during this reaction?',
         'rows': [('pt', [4, 5], 6)], 'qfigure': _Q9EQ1},
        {'stem': [], 'question': 'Copy and complete the following reaction:',
         'rows': [('pt', 6, 6, {'route': 'A'}), ('pt', 7, 3, {'route': 'B'}), ('pt', 8, 3, {'route': 'B'})],
         'qfigure': _Q9EQ2},
        {'stem': ['Copy and complete the following reaction:'],
         'question': 'Identify the oxidising agent in this reaction.',
         'rows': [('pt', 9, 3)], 'qfigure': _Q9EQ2}],
        'picture': False, 'topic': P + '8-3'},
    # The oxides ("6, 6, 3", "first correct…6, second correct…6, third correct…3"): each element's name line and
    # formula line are one option of a menu of three. (i) and (ii), priced together "first correct…6, second
    # correct…3": one card, a menu, filed at the letter; the test for an acidic oxide ("6, 3") its own card.
    'Q9(b)': {'stem': [_OXIDES],
              'question': 'Give the name and chemical formula of an oxide formed by each element.',
              'rows': [('any', [[0, 1], [2, 3], [4, 5]], 3, [6, 6, 3], {'sep': ' /// '})],
              'note': 'The scheme prints a name line and a formula line for each element, "//" between the oxides it '
                      'accepts, and prices them "first correct…6, second correct…6, third correct…3".',
              'picture': False, 'topic': P + '8-5'},
    'Q9(b)(i)': {'skip': 'its answer line is the first option of the Q9(b) card that asks (i) and (ii) together'},
    'Q9(b)(ii)': {'split': [
        {'stem': [_OXIDES, 'Give the name and chemical formula of an oxide formed by each element.'],
         'question': 'From these oxides, identify (i) an acidic oxide, (ii) a basic oxide.',
         'rows': [('any', [{'unit': 'Q9(b)(i)', 'line': 0}, 0], 2, [6, 3])],
         'note': 'The scheme prices the two "first correct…6, second correct…3".', 'at': 'Q9(b)'},
        {'stem': [], 'question': 'How would you show that an oxide is acidic?',
         'rows': [('pt', 2, 6), ('pt', 3, 3)], 'at': 'Q9(b)'}],
        'picture': False, 'topic': P + '8-2'},


    # ---------------------------------------------------------------- Q10 --
    # The underlined term ("2×3"), printed before the romans. The underline is seen only on the page.
    'Q10': {'stem': [_TITR], 'question': 'Explain the underlined term.', 'picture': False, 'qfigure': _Q10U},
    'Q10(i)': {'stem': [_TITR, _F13S], 'picture': False, 'qfigure': _FIG13},
    # Nine points, "any three…3×3": a menu.
    'Q10(ii)': {'stem': [_TITR, _F13S],
                'rows': [('any', [0, 1, 2, 3, 4, 5, 6, 7, 8], 3, [3, 3, 3], {'note': 0})],
                'picture': False, 'qfigure': _asking(_FIG13)},
    'Q10(iii)': {'stem': [_TITR, _F13S], 'picture': False, 'qfigure': _asking(_FIG13)},
    'Q10(iv)': {'stem': [_TITR], 'picture': False},
    'Q10(v)': {'stem': [_TITR], 'picture': False},
    'Q10(vi)': {'stem': [_TITR, _ENDPT], 'picture': False},
    # The paper's equation holds a drawn arrow and two blanks the text layer loses: the paper's line is shown.
    'Q10(vii)': {'stem': [_TITR, _ENDPT], 'question': 'Copy and complete the equation for the titration reaction:',
                 'picture': False, 'qfigure': _Q10EQ},
    # "3×3". The formula is two stacked fractions the text layer garbles (line 1, "1 2", is their subscripts): the
    # product the scheme accepts in its place ("/ 3.6") is the row, the working shown.
    'Q10(viii)': {'stem': [_TITR, _ENDPT],
                  'rows': [('pt', 0, 3, {'piece': 2, 'sep': ' / ',
                                         'note': 'Or the formula the scheme writes as two fractions; its working is '
                                                 'shown below.'}),
                           ('pt', 2, 3), ('pt', 3, 3, {'note': 0})],
                  'picture': False,
                  'solution': {'page': 19, 'rect': (40, 678, 548, 786),
                               'alt': 'The marking scheme\'s working: V1M1 over n1 = V2M2 over n2 / 3.6, …3; 22.5 × '
                                      '0.16 over 1 = 20.0 × M2 over 1 / 20 M2, …3; (M2 =) 0.18 (mole/l) (0.18 – 0.2 '
                                      '(mole/l)), …3; [correct formula, incorrect substitution …6 max].'}},

    # ---------------------------------------------------------------- Q11 --
    # Six asks before the romans, each its own tariff ("4×3", "6", "6", "6", "6", "2×6"). The underlined terms are
    # seen only on the page; the structure is drawn (its triple bond is lost in the text layer, "H C CH"): the
    # scheme's drawing is shown. "this series" leans on the ask before it: that ask is its stem.
    'Q11': {'split': [
        {'stem': [_ETHYNE], 'question': 'Explain the underlined terms.',
         'rows': [('pt', 0, 3), ('pt', 1, 3), ('pt', 2, 3), ('pt', 3, 3)], 'qfigure': _Q11U},
        {'stem': [], 'question': 'Name the homologous series of which ethyne is a member.', 'rows': [('pt', 4, 6)]},
        {'stem': [], 'question': 'Sketch the structural formula of ethyne.',
         'rows': [('ask', 6, {'note': 'The scheme draws the structure, shown below, and adds "[triple bond, no '
                                      'hydrogens drawn…3]".'})],
         'solution': {'page': 20, 'rect': (300, 256, 364, 280),
                      'alt': 'The marking scheme\'s structure: HC, three parallel lines for a triple bond, CH.'}},
        {'stem': [], 'question': 'Name one other homologous series of hydrocarbons.', 'rows': [('pt', 6, 6)]},
        {'stem': ['Name one other homologous series of hydrocarbons.'],
         'question': 'What is the first member of this series?', 'rows': [('pt', 7, 6, {'note': 1})]},
        {'stem': [_F14S], 'question': 'Name the liquid X and the solid Y.',
         'rows': [('pt', 8, 6), ('pt', 9, 6)], 'qfigure': _FIG14}],
        'picture': False, 'topic': P + '8-4'},
    'Q11(i)': {'stem': [_OBS], 'picture': False},
    # (ii) ("6") and the application ("6"), printed after the (12): the question's own.
    'Q11(ii)': {'split': [
        {'stem': [_OBS], 'question': 'is tested with a bromine water solution?', 'rows': [('pt', 0, 6)]},
        {'stem': ['Ethyne gas burns at a very high temperature with excess oxygen.'],
         'question': 'Give an application of this process.', 'rows': [('pt', 1, 6)], 'at': 'Q11'}],
        'picture': False, 'topic': P + '8-4'},

    # ---------------------------------------------------------------- Q12 --
    'Q12': {'skip': 'the rubric "Answer any two parts.", read as an answer line with its "2×33" as a cell'},
    # Three asks, each its own tariff ("2×3", "2×3", "3"). The mole: three wordings side by side, "//" between them,
    # each half "…3": a route each.
    'Q12(a)': {'split': [
        {'stem': [], 'question': 'Define a mole of a substance.',
         'rows': [('pt', 0, 3, {'piece': 1, 'route': 'A'}), ('pt', 1, 3, {'piece': 1, 'route': 'A'}),
                  ('pt', 0, 3, {'piece': 2, 'route': 'B'}), ('pt', 1, 3, {'piece': 2, 'route': 'B'}),
                  ('pt', 0, 3, {'piece': 3, 'route': 'C'}), ('pt', 1, 3, {'piece': 3, 'route': 'C', 'note': 0})],
         'note': 'The scheme prints three wordings side by side, "//" between them, each half "…3".'},
        {'stem': [], 'question': 'Describe the appearance of sodium and chlorine at room temperature.',
         'rows': [('pt', 2, 3), ('pt', 3, 3)], 'topic': P + '8-0'},
        {'stem': [], 'question': 'Give one use of sodium chloride.', 'rows': [('pt', 4, 3)]}],
        'picture': False, 'topic': P + '8-5'},
    # The reaction holds a drawn arrow the text layer loses: the paper's lines are shown. The relative atomic masses
    # are printed under (ii).
    'Q12(a)(i)': {'stem': [_DATA12, _CALC12], 'picture': False, 'qfigure': _Q12EQ},
    'Q12(a)(ii)': {'stem': [_DATA12, _CALC12], 'picture': False, 'qfigure': _Q12EQ},
    # Five asks, each its own tariff ("2×6", "2×3", "6", "6", "3"). The test: two tests side by side, "//" between
    # them, each half "…3": a route each. "this" leans on the litmus ask: that ask is its stem. The uses are a list,
    # one asked for.
    'Q12(b)': {'split': [
        {'stem': [_F15S], 'question': 'Name the liquid A and the solid B.',
         'rows': [('pt', 0, 6), ('pt', 1, 6)], 'qfigure': _FIG15},
        {'stem': [_F15S], 'question': 'Describe a test to show when the gas jar is full of carbon dioxide.',
         'rows': [('pt', 2, 3, {'piece': 1, 'route': 'A'}), ('pt', 3, 3, {'piece': 1, 'route': 'A'}),
                  ('pt', 2, 3, {'piece': 2, 'route': 'B'}), ('pt', 3, 3, {'piece': 2, 'route': 'B'})],
         'note': 'The scheme prints two tests side by side, "//" between them, each half "…3".',
         'qfigure': _asking(_FIG15)},
        {'stem': [], 'question': _LITMUS, 'rows': [('pt', 4, 6)]},
        {'stem': [_LITMUS], 'question': 'What does this tell you about carbon dioxide?',
         'rows': [('pt', 5, 6, {'note': 0})]},
        {'stem': [], 'question': 'Give one commercial use for carbon dioxide.',
         'rows': [('any', [6], 1, [3], {'sep': '/'})]}],
        'picture': False, 'topic': P + '8-5'},
    # The census holds Q12(c) whole. Electrolysis ("6, 3", "first correct…6, second correct…3": a menu), the metal
    # ("6"), the acid ("3") and, at its roman, gas A ("6"); gas B ("3"), the test ("3") and the rates ("3") are filed
    # from (ii)'s unit, the last two at the letter.
    'Q12(c)': {'split': [
        {'stem': [], 'question': 'What is meant by electrolysis?',
         'rows': [('any', [0, 1], 2, [6, 3], {'note': 0})],
         'note': 'The scheme prices its two points "first correct…6, second correct…3".'},
        {'stem': [_F16S], 'question': 'Name a suitable metal used for the electrodes.',
         'rows': [('pt', 3, 6, {'note': 1})], 'qfigure': _asking(_FIG16)},
        {'stem': [_F16S], 'question': 'Why is a small amount of sulfuric acid usually added to the water?',
         'rows': [('pt', 4, 3)], 'qfigure': _asking(_FIG16)},
        {'stem': [_F16S], 'question': 'Name (i) gas A,',
         'rows': [('pt', 0, 6, {'unit': 'Q12(c)(i)', 'note': 0})], 'roman': 'i', 'qfigure': _asking(_FIG16, 'A')}],
        'picture': False, 'topic': P + '8-3'},
    'Q12(c)(ii)': {'split': [
        {'stem': [_F16S, 'Name'], 'question': 'gas B.', 'rows': [('pt', 0, 3, {'note': 0})],
         'qfigure': _asking(_FIG16, 'B')},
        {'stem': [_F16S], 'question': 'Describe a test to identify gas A.',
         'rows': [('pt', 1, 3, {'note': 1})], 'qfigure': _asking(_FIG16), 'at': 'Q12(c)'},
        {'stem': [_F16S], 'question': 'Explain why one of the gases is produced at twice the rate of the other.',
         'rows': [('pt', 2, 3)], 'qfigure': _asking(_FIG16), 'at': 'Q12(c)'}],
        'picture': False, 'topic': P + '8-3'},
}

# Codex final source-formula review — 14 December 2026.
def _region(page,boxes,marks,**opts):return ('region',page,boxes,marks,opts)
LEDGER['Q3']['split'][1]['rows']=[('any',[{'page':7,'region':b} for b in [[(45,272,78,285)],[(81,272,154,285)],[(155,272,235,285)],[(236,272,371,285),(371,272,470,285),(471,272,523,285),(45,285,95,299)],[(102,285,318,299)],[(325,285,418,299)]]],2,[6,6])]
_w=LEDGER['Q3']['split'][3]
_w['rows']=[_region(7,[(45,525,99,556)],3,route='calculation'),_region(7,[(45,558,99,589)],3,route='calculation'),_region(7,[(45,589,119,622)],3,route='calculation'),('pt',11,3,{'piece':2,'sep':' / ','route':'diagram'}),('pt',13,3,{'piece':2,'sep':' / ','route':'diagram'}),('pt',14,3,{'piece':2,'sep':' / ','route':'diagram'}),('pt',15,3,{'note':7})]
_w.pop('note',None)
# The two symbol headings each print 2×3. Keep the repeated roman run at
# Q4, with one own-ask crop per symbol; each hole removes only its neighbour.
LEDGER['Q4(i)']['split'].append(dict(stem=[],question='What do the symbols (i) X',at='Q4',rows=[('pt',3,3),('pt',4,3)],qfigure=dict(_Q4EQ,holes=[(215,261,263,281)],alt='The equation and the paper’s question asking what Xθ represents.')))
LEDGER['Q4(ii)']['split'][-1]=dict(stem=[],question='X , represent?',at='Q4',rows=[('pt',21,3),('pt',22,3)],qfigure=dict(_Q4EQ,holes=[(177,261,215,281)],alt='The equation and the paper’s question asking what X100 represents.'))
LEDGER['Q5(a)(ii)']['split'][0]['rows'][0]=_region(10,[(44,529,114,559)],3)
LEDGER['Q5(b)']['split'][3]['rows'][0]=_region(11,[(45,309,155,346)],3)
LEDGER['Q5(b)']['split'][3]['rows'][1]=('pt',11,3,{'note':'The answer and its voltage label are retained as printed in the scheme, although the question asks for a number of turns. The scheme’s bracketed alternative working is shown below.'})
_nuclide=dict(page=7,rect=(279,178,393,199),alt='The paper specifies an atom of boron with mass number 11 and atomic number 5.')
LEDGER['Q7(b)']=dict(picture=False,split=[dict(question='How many (i) protons,',roman='i',rows=[('pt',0,3,{'unit':'Q7(b)(i)'})],qfigure=_nuclide),dict(stem=['How many'],question='neutrons, are in an atom of B',roman='ii',rows=[('pt',0,3,{'unit':'Q7(b)(ii)','note':'[reversed …3]'})],qfigure=_nuclide)])
LEDGER['Q10(viii)']['rows'][0]=_region(19,[(45,670,137,709)],3)
LEDGER['Q10(viii)']['rows'][1]=_region(19,[(45,712,205,747)],3)

# Own-context continuation review: retain the source fragment, not its preceding instruction.
_w=LEDGER['Q8(ii)']['split'][4]
assert len(_w['stem'])==1 and _w['stem'][0].startswith('State '), ('Q8(ii)',4,_w['stem'])
_w['stem']=[_w['stem'][0][6:]]
_w=LEDGER['Q9(a)']['split'][5]
assert len(_w['stem'])==1 and _w['stem'][0].startswith('Copy and complete '), ('Q9(a)',5,_w['stem'])
_w['stem']=[_w['stem'][0][18:]]
_w=LEDGER['Q11']['split'][4]
assert len(_w['stem'])==1 and _w['stem'][0].startswith('Name '), ('Q11',4,_w['stem'])
_w['stem']=[_w['stem'][0][5:]]
_w['stem'].insert(0,_ETHYNE)
_w=LEDGER['Q12(b)']['split'][3]
assert len(_w['stem'])==1 and _w['stem'][0].startswith('What is observed when '), ('Q12(b)',3,_w['stem'])
_w['stem']=[_w['stem'][0][22:]]

"""Physics and Chemistry 2010 Ordinary Level: the units the scheme's cells do not settle on their own.

Read against the scheme (2010-ol.pdf, 21 pages, marking pages 4 to 20, the older layout: the question reprinted in
bold with its tariff at the right margin, each answer line priced at its end "…3") and the paper (12 pages), each
region rendered and looked at on 14 December 2026. Every row is a line, or a piece of a line, the scheme prints;
every mark is the scheme's cell.

Parts holding several asks each priced with its own tariff are one card per ask (rulings of 10 Dec 2026): a 'split'
list gives each card's words, lifted from the paper, and its rows. An ask printed after a roman but before the
paper's next mark is that roman's card; asks printed after the mark are the question's or letter's own ('at').
"""
P = 'physics-and-chemistry-'

# Paper words used as stems (each lifted from the paper).
_LIGHT = 'Refraction occurs when light travels from one medium to another.'
_OIL = 'Figure 5 shows a ray of light incident at 80º approaching a beaker containing cooking oil.'
_FOCAL = 'Describe an experiment to measure the focal length of a converging (convex) lens.'
_LENS = 'Figure 6 shows an object O placed 10 cm from a converging lens of focal length 5 cm.'
_IMAGE = 'Copy and complete the diagram to show the formation of the image by the lens.'
_PUMP = ('In Figure 7, a tyre pump contains 180 cm3 of air at a pressure of 100 kPa. The outlet of the pump is '
         'blocked. The handle on the pump is pushed down until the volume of air is reduced to 30 cm3.')
_KT = 'The kinetic theory is used to explain the behaviour of gases.'
_BALLOON = 'Figure 8 represents an ideal gas in a sealed balloon.'
_CHARGES = 'Figure 9 shows a positive and a negative charge at a fixed distance apart.'
_EFFECTS = 'Give two effects of an electric current.'
_TORCH = ('Figure 10 shows a wind-up torch containing a dynamo which is based on the principle of electromagnetic '
          'induction.')
_HANDLE = 'As the handle is turned the bulb in the torch lights.'
_BUMPER = ('Figure 4 shows bumper car A of total mass 250 kg moving on a smooth horizontal surface at velocity of '
           '2 m s–1. Bumper car A collides into a stationary bumper car B of total mass 200 kg. After the collision '
           'bumper car B moves off with a velocity of 1.5 m s–1.')


def _asking(fig, *letters):
    """A figure whose labels are asked on this card only where the card's question names them."""
    return {**fig, 'labels': [(k, m, k in letters) for k, m, _ in fig['labels']]}


# Paper figures and lines (each crop opened and looked at).
_FIG2 = {'page': 2, 'rect': (406, 294, 548, 390),
         'alt': 'Figure 2: a triangular prism with an upright face on the left and its point on the right. A ray '
                'with an arrow comes in level from the left through the upright face to the upper sloping face, near '
                'the point marked X, turns straight down to the lower sloping face, and turns again to leave level '
                'to the left through the upright face.',
         'labels': [('X', 'the place on the upper sloping face of the prism where the ray inside turns', True)]}
_Q1G = {'page': 2, 'rect': (110, 402, 520, 440), 'prompt': True,
        'alt': 'The paper\'s lines for Q1(g): Which one of the following types of radiation has the highest '
               'frequency? Four are listed: radio waves, blue light, ultraviolet light, red light.'}
_Q1I = {'page': 2, 'rect': (110, 478, 468, 512), 'prompt': True,
        'alt': 'The paper\'s line for Q1(i): In the equation for Coulomb\'s law, F = 1 over 4πε times q1 q2 over d '
               'squared, set as fractions, what does d represent?'}
_FIG3 = {'page': 2, 'rect': (438, 503, 570, 612),
         'alt': 'Figure 3: two capacitors, each drawn as two short parallel plates and labelled 4 μF, one in the '
                'upper branch and one in the lower branch of a loop of wire; the branches meet at a dot on each side, '
                'and a wire leads away from the right-hand dot.'}
_FIG4 = {'page': 3, 'rect': (100, 201, 500, 290),
         'alt': 'Figure 4: two drawings of bumper cars A and B on a level surface, A on the left of B. In the drawing '
                'marked before, an arrow above A points right, towards B, and is labelled 2 m s⁻¹; B has no arrow. In '
                'the drawing marked after, an arrow above A points right with no label and an arrow above B points '
                'right, labelled 1.5 m s⁻¹.'}
_Q3S = {'page': 3, 'rect': (82, 502, 420, 522),
        'alt': 'The paper\'s sentence for Q3: Refraction occurs when light travels from one medium to another. The '
               'words Refraction and medium are underlined.'}
_FIG5 = {'page': 3, 'rect': (385, 525, 520, 635),
         'alt': 'Figure 5: a beaker part-filled with a liquid labelled cooking oil. A ray with an arrow comes down from '
                'the upper left to the surface of the liquid and carries on, more steeply, down to the right inside '
                'the liquid. An upright dashed line is drawn through the point where the ray meets the surface; the '
                'angle between the ray and that line is marked 80º above the surface and 42º below it.'}
_FIG6 = {'page': 3, 'rect': (355, 709, 565, 808),
         'alt': 'Figure 6: a converging lens standing upright on a horizontal axis. An object, an upright arrow marked '
                'O, stands on the axis 10 cm to the left of the lens; a point F is marked on the axis between the '
                'object and the lens, 5 cm from the lens.'}
_Q4B = {'page': 4, 'rect': (110, 284, 400, 303),
        'alt': 'The paper\'s sentence for Q4(b): Figure 8 represents an ideal gas in a sealed balloon. The words ideal '
               'gas are underlined.'}
_FIG9 = {'page': 4, 'rect': (440, 484, 530, 527),
         'alt': 'Figure 9: two small circles side by side, the left one holding a plus sign and the right one a minus '
                'sign.'}

LEDGER = {
    # ---------------------------------------------------------------- Q1
    # The paper prints the value of g under the ask; Figure 1 is a picture of the balance, its data in the words.
    'Q1(a)': {'question': 'The mass of a suitcase is 5 kg. What is the weight of the suitcase when it is placed on '
                          'the hook of a newton balance as shown in Figure 1? [acceleration due to gravity, g = 9.8 m '
                          's–2]',
              'rows': [('pt', 0, 5), ('pt', 1, 1)], 'picture': False, 'topic': P + '0-4'},
    # Lists "any one …6", their options cut at "/".
    'Q1(d)': {'rows': [('any', [0], 1, [6], {'sep': '/', 'note': 0})]},
    'Q1(e)': {'picture': False, 'qfigure': _FIG2},
    'Q1(f)': {'rows': [('any', [[0, 1, 2]], 1, [6], {'sep': '/', 'note': 0})]},
    # The scheme sets the ask in regular type (read as line 0) above its answer; the paper's four choices are set
    # across one line: shown.
    'Q1(g)': {'question': 'Which one of the following types of radiation has the highest frequency? radio waves blue '
                          'light ultraviolet light red light',
              'rows': [('pt', 'ultraviolet light', 6, {'note': 0})], 'picture': False, 'qfigure': _Q1G},
    # Line 1 is the top of the formula in (i)'s reprint, line 0 of (i) its foot.
    'Q1(h)': {'rows': [('pt', 'electrons', 6)]},
    'Q1(i)': {'rows': [('pt', 'distance (between', 6)], 'qfigure': _Q1I, 'topic': P + '6-4'},
    # Line 1 is the scheme's bracketed note, its opening bracket lost.
    'Q1(j)': {'rows': [('pt', 0, 6, {'note': 'The scheme adds "[2 (μF) / 0.5 (μF) …3]".'})], 'picture': False,
              'qfigure': _FIG3, 'topic': P + '6-7'},
    'Q1(k)': {'picture': False, 'topic': P + '6-12'},
    'Q1(l)': {'topic': P + '6-18'},
    'Q1(m)': {'rows': [('any', [[0, 1]], 1, [6], {'sep': '/'})]},
    'Q1(o)': {'rows': [('any', [[0, 1, 2, 3]], 1, [6], {'sep': '/'})]},

    # ---------------------------------------------------------------- Q2
    # "Define (i) velocity, (ii) acceleration." Each definition in two wordings side by side, "//" between them, "or"
    # two more (velocity) or the formula (acceleration): a route each, every line its own cell.
    'Q2(i)': {'question': 'velocity,',
              'rows': [('pt', 0, 5, {'piece': 1, 'route': 'A'}), ('pt', 1, 1, {'piece': 1, 'route': 'A'}),
                       ('pt', 0, 5, {'piece': 2, 'route': 'B'}), ('pt', 1, 1, {'piece': 2, 'route': 'B'}),
                       ('pt', 2, 5, {'piece': 1, 'route': 'C'}), ('pt', 3, 1, {'piece': 1, 'route': 'C'}),
                       ('pt', 2, 5, {'piece': 2, 'route': 'D'}), ('pt', 3, 1, {'piece': 2, 'route': 'D'})],
              'note': 'The scheme prints two wordings side by side, "//" between them, "or" two more, each "…5" then '
                      '"…1".',
              'topic': P + '0-0'},
    # (ii)'s definition ("2×3") and the principle ("6, 2×3": two wordings, "or" between them), printed before the
    # paper's (24): (ii)'s cards.
    'Q2(ii)': {'split': [
        {'stem': ['Define'], 'question': 'acceleration.',
         'rows': [('pt', 0, 3, {'piece': 1, 'route': 'A'}), ('pt', 1, 3, {'piece': 1, 'route': 'A'}),
                  ('pt', 0, 3, {'piece': 2, 'route': 'B'}), ('pt', 1, 3, {'piece': 2, 'route': 'B'}),
                  ('pt', 3, 5, {'route': 'C'}), ('pt', 4, 1, {'route': 'C'})],
         'note': 'The scheme prints two wordings side by side, "//" between them, each half "…3", "or" the formula '
                 '"…5" with its letters explained "…1".'},
        {'stem': [], 'question': 'State the principle of conservation of momentum.',
         'rows': [('pt', 5, 6, {'route': 'A'}), ('pt', 6, 3, {'route': 'A'}), ('pt', 7, 3, {'route': 'A'}),
                  ('pt', 9, 3, {'route': 'B'}), ('pt', 10, 3, {'route': 'B'}), ('pt', 11, 6, {'route': 'B'})],
         'note': 'The scheme prints the principle two ways, "or" between them.',
         'topic': P + '0-3'}],
        'picture': False, 'topic': P + '0-0'},
    # The scheme prints the equation of motion in bold under the ask ("…3") and the calculation below it ("…3"),
    # three ways side by side, "//" between them.
    'Q2(iv)': {'question': 'the distance travelled by the bumper car in the first 4 seconds.',
               'rows': [('rp', 1, 3), ('pt', 0, 3, {'note': 0})],
               'note': 'The scheme prints three ways side by side, "//" between them: the equation of motion "…3", '
                       'then its calculation "…3".',
               'topic': P + '0-0'},
    # The formula is printed in bold under the ask ("…3"), the calculation below it ("…3").
    'Q2(v)': {'stem': [_BUMPER, 'Calculate:'], 'question': 'the momentum of bumper car A before the collision',
              'rows': [('rp', 1, 3), ('pt', 0, 3)], 'picture': False, 'qfigure': _FIG4},
    'Q2(vi)': {'stem': [_BUMPER, 'Calculate:'], 'picture': False, 'qfigure': _FIG4},
    # (vii) ("2×3") and the two asks printed after the paper's (21): the question's. Kinetic energy ("2×3") in two
    # wordings side by side, "or" the formula; the last ask ("3") one answer over two lines.
    'Q2(vii)': {'split': [
        {'stem': [_BUMPER, 'Calculate:'], 'question': 'the velocity of bumper car A after the collision.',
         'rows': [('pt', 0, 3), ('pt', 1, 3)], 'qfigure': _FIG4},
        {'stem': [], 'question': 'What is meant by kinetic energy?',
         'rows': [('pt', 2, 3, {'piece': 1, 'route': 'A'}), ('pt', 3, 3, {'piece': 1, 'route': 'A'}),
                  ('pt', 2, 3, {'piece': 2, 'route': 'B'}), ('pt', 3, 3, {'piece': 2, 'route': 'B'}),
                  ('pt', 5, 5, {'route': 'C'}), ('pt', 6, 1, {'route': 'C'})],
         'note': 'The scheme prints two wordings side by side, "//" between them, each half "…3", "or" the formula '
                 '"…5" with its letters explained "…1". Beside the first half it also prints "//example".',
         'at': 'Q2', 'topic': P + '0-9'},
        {'stem': [_BUMPER], 'question': 'Explain why the kinetic energy of bumper car B changes during the collision.',
         'rows': [('pt', [7, 8], 3)], 'qfigure': _FIG4, 'at': 'Q2', 'topic': P + '0-9'}],
        'picture': False, 'topic': P + '0-3'},

    # ---------------------------------------------------------------- Q3
    # Eight asks, each its own tariff. The terms ("3×3": "…6" then "…3"; the underline is seen only on the page: the
    # sentence is shown). The law ("3×3": the first law, then Snell's law in two wordings, side by side, "//" between
    # them: a route each). The refractive index ("3×3"). The devices ("2×3", a list "any two …2×3"). The experiment
    # ("5×3": two apparatus lines "…3" each and three method lines priced together "…3×3") and its accuracy ("3", a
    # list "any one …3"). The lens diagram ("3×3": three criteria, the scheme draws nothing) and the image's
    # properties ("2×3", a list "any two …2×3").
    'Q3': {'split': [
        {'stem': [_LIGHT], 'question': 'Explain each of the underlined terms.',
         'rows': [('pt', 0, 6), ('pt', 1, 3)],
         'note': 'The scheme prints one line for each term, in the paper\'s order: "…6", then "…3".',
         'qfigure': _Q3S},
        {'stem': [], 'question': 'State one of the laws of refraction of light.',
         'rows': [('pt', 2, 3, {'piece': 1, 'route': 'A'}), ('pt', 3, 3, {'piece': 1, 'route': 'A'}),
                  ('pt', 4, 3, {'piece': 1, 'route': 'A'}),
                  ('pt', 2, 3, {'piece': 2, 'route': 'B'}), ('pt', 3, 3, {'piece': 2, 'route': 'B'}),
                  ('pt', 4, 3, {'piece': 2, 'route': 'B'}),
                  ('pt', 2, 3, {'piece': 3, 'route': 'C'}), ('pt', 3, 3, {'piece': 3, 'route': 'C'}),
                  ('pt', 4, 3, {'piece': 3, 'route': 'C'})],
         'note': 'The scheme prints three wordings side by side, "//" between them, each in three parts "…3".'},
        {'stem': [_OIL], 'question': 'If the angle of refraction is 42º, calculate the refractive index of the '
                                     'cooking oil.',
         'rows': [('pt', 5, 3), ('pt', 6, 3), ('pt', 7, 3)], 'qfigure': _FIG5},
        {'stem': ['Lenses make use of the refraction of light.'], 'question': 'Name two devices that use lenses.',
         'rows': [('any', [[8, 9]], 2, [3, 3], {'sep': '/'})], 'topic': P + '5-4'},
        {'stem': [], 'question': _FOCAL,
         'rows': [('crit', 11, 3), ('crit', 12, 3), ('crit', 13, 3), ('crit', 14, 3),
                  ('crit', 15, 3, {'note': 'The scheme prices its three Method lines together, "…3×3".'})],
         'topic': P + '5-4'},
        {'stem': [_FOCAL], 'question': 'Give one way to improve the accuracy of your result.',
         'rows': [('any', [[16, 17, 18]], 1, [3], {'sep': '/'})], 'topic': P + '5-4'},
        {'stem': [_LENS], 'question': _IMAGE,
         'rows': [('crit', 20, 3), ('crit', 21, 3), ('crit', 22, 3)],
         'note': 'The scheme prints three criteria for the drawing and no drawing of its own.',
         'qfigure': _FIG6, 'topic': P + '5-4'},
        {'stem': [_LENS, _IMAGE], 'question': 'Give two properties of the image observed.',
         'rows': [('any', [23], 2, [3, 3], {'sep': ','})], 'qfigure': _FIG6, 'topic': P + '5-4'}],
        'picture': False, 'topic': P + '5-2'},

    # ---------------------------------------------------------------- Q4
    # (a): three asks, each its own tariff ("3×3", "5×3", "3×3"). The experiment's apparatus line runs over two
    # lines and closes "any two listed or labelled on diagram …3"; its Method lines are a list "any three…3×3".
    # Figure 7 is a photograph of the pump; its volumes and pressure are in the words.
    'Q4(a)': {'split': [
        {'stem': [], 'question': 'State Boyle’s law.',
         'rows': [('pt', 0, 3), ('pt', 1, 3), ('pt', 2, 3, {'note': 0})]},
        {'stem': [], 'question': 'Describe an experiment to verify Boyle’s law.',
         'rows': [('crit', [3, 4], 3), ('crit', 5, 3),
                  ('any', [6, 7, 8, 9, 10], 3, [3, 3, 3], {'sep': 'Method:'})]},
        {'stem': [_PUMP], 'question': 'Calculate the new pressure of the air inside the pump.',
         'rows': [('pt', 12, 3), ('pt', 13, 3), ('pt', 14, 3)]}],
        'picture': False, 'topic': P + '1-3'},
    # (b): the assumptions ("9, 3": a list, "1st correct ..9, 2nd correct …3") and the underlined term ("5, 1": two
    # lines, "1st correct ..5, 2nd correct …1"; the underline is seen only on the page: the sentence is shown).
    'Q4(b)': {'split': [
        {'stem': [_KT], 'question': 'Give two assumptions of the kinetic theory of gases.',
         'rows': [('any', [[0, 1]], 2, [9, 3], {'sep': '/'})]},
        {'stem': [_BALLOON], 'question': 'What is meant by the underlined term?',
         'rows': [('any', [3, 4], 2, [5, 1])],
         'note': 'The scheme prints the meaning over two lines and prices them "1st correct ..5, 2nd correct …1".',
         'qfigure': _Q4B}],
        'picture': False, 'topic': P + '1-3'},

    # ---------------------------------------------------------------- Q5
    # Eight asks, each its own tariff. The field ("6, 3": two criteria, the scheme draws nothing). The effects
    # ("9, 3": a list, "1st correct ..9, 2nd correct …3"). The demonstration ("4×3": four lines "…3" each, "or" an
    # appliance "…9" and its operation "…3"). The law ("6, 3": an opening line and the two laws side by side,
    # "1st correct …6, remainder…3"). Faraday ("3"). Why the bulb lights ("3×3"; the paper's sentence above the ask
    # is set in regular type in the scheme and was read as line 16). The energy change ("5, 1") and the device ("6",
    # a list "any one…6").
    'Q5': {'split': [
        {'stem': [_CHARGES], 'question': 'Copy the diagram and show the electric field between the two charges.',
         'rows': [('crit', 0, 6), ('crit', 1, 3)],
         'note': 'The scheme prints two criteria for the drawing and no drawing of its own.',
         'qfigure': _FIG9, 'topic': P + '6-5'},
        {'stem': ['‘A current is a flow of electrical charges.’'], 'question': _EFFECTS,
         'rows': [('any', [2], 2, [9, 3], {'sep': ','})], 'topic': P + '6-12'},
        {'stem': [_EFFECTS], 'question': 'Describe how to demonstrate one of these effects.',
         'rows': [('crit', 4, 3, {'route': 'A'}), ('crit', 5, 3, {'route': 'A'}), ('crit', 6, 3, {'route': 'A'}),
                  ('crit', 7, 3, {'route': 'A'}),
                  ('crit', 9, 9, {'route': 'B'}), ('crit', 10, 3, {'route': 'B'})],
         'note': 'The scheme prints two ways, "or" between them; in the first, its second and fourth lines set an '
                 'answer for each effect side by side, "//" between them.',
         'topic': P + '6-12'},
        {'stem': [_TORCH], 'question': 'State one of the laws of electromagnetic induction.',
         'rows': [('any', [11, 12], 2, [6, 3])],
         'note': 'The scheme prints an opening line, then the two laws side by side, "//" between them, and prices '
                 'the statement "1st correct …6, remainder…3".'},
        {'stem': [], 'question': 'Who discovered electromagnetic induction?', 'rows': [('pt', 'Faraday', 3)]},
        {'stem': [_TORCH, _HANDLE], 'question': 'Explain why the bulb lights as the handle is turned.',
         'rows': [('pt', 'turning handle moves magnet', 3), ('pt', 'relative to coil', 3),
                  ('pt', 'emf induced', 3, {'note': 0})],
         'note': 'The scheme prints its wordings side by side on each line, "//" between them.'},
        {'stem': [_TORCH], 'question': 'What energy change occurs in a wind-up torch?',
         'rows': [('pt', 'kinetic energy /mechanical', 5), ('pt', 'to electrical energy', 1)]},
        {'stem': [_TORCH], 'question': 'Name one other device based on the principle of electromagnetic induction.',
         'rows': [('any', ['alternator, generator'], 1, [6], {'sep': ','})]}],
        'picture': False, 'topic': P + '6-16'},
}

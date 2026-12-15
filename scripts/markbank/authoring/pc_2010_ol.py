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
_FIG2 = {'page': 2, 'rect': (398, 294, 548, 394), 'holes': [(398, 333, 407, 350)],
         'alt': 'Figure 2: a triangular prism with an upright face on the left and its point on the right. A ray '
                'with an arrow comes in level from the left through the upright face to the upper sloping face, near '
                'the point marked X, turns straight down to the lower sloping face, and turns again to leave level '
                'to the left through the upright face.',
         'labels': [('X', 'the place on the upper sloping face of the prism where the ray inside turns', True)]}
_Q1G = {'page': 2, 'rect': (110, 402, 520, 440), 'prompt': True,
        'alt': 'The paper\'s lines for Q1(g): Which one of the following types of radiation has the highest '
               'frequency? Four are listed: radio waves, blue light, ultraviolet light, red light.'}
_Q1I = {'page': 2, 'rect': (110, 478, 473.5, 516), 'prompt': True,
        'alt': 'The paper\'s line for Q1(i): In the equation for Coulomb\'s law, F = 1 over 4πε times q1 q2 over d '
               'squared, set as fractions, what does d represent?'}
_FIG3 = {'page': 2, 'rect': (416, 507, 576, 616), 'holes': [(416, 572, 439, 590), (503, 507, 576, 524), (416, 507, 470, 524)],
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
_FIG6 = {'page': 3, 'rect': (355, 709, 565, 813),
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
         'rows': [('any', [11, 12], 2, [6, 3], {'sep': '`'})],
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

# Codex source-reviewed continuation — 14 December 2026.
LEDGER.update({'Q6(a)': {'split': [{'question': 'Using these terms, copy and complete the following statement of Newton’s '
                                  'law of universal gravitation: “The force between two masses is directly '
                                  'proportional to the . . . . . . . . . . . . . . of the masses and '
                                  'inversely proportional to the . . . . . . . . . . . . . . of the . . . . '
                                  '. . . . . . . . . . . . . . between them.”',
                      'rows': [('pt', 4, 3), ('pt', 5, 3), ('pt', 6, 3, {'note': 0})],
                      'stem': ['The following terms are used in stating Newton’s law of universal '
                               'gravitation:',
                               'distance square product'],
                      'by_mark': True},
                     {'question': 'Describe an experiment to measure the acceleration due to gravity, g.',
                      'rows': [('crit', 7, 3),
                               ('crit', 8, 3),
                               ('crit', 9, 3),
                               ('crit', 10, 3),
                               ('crit', 11, 3),
                               ('crit', 12, 3)],
                      'stem': []},
                     {'question': 'Give one precaution to ensure an accurate result.',
                      'rows': [('any', [13], 1, [6], {'sep': '/'})],
                      'stem': ['Describe an experiment to measure the acceleration due to gravity, g.']}],
           'picture': False,
           'topic': 'physics-and-chemistry-0-4'},
 'Q6(b)': {'split': [{'question': 'Explain the underlined term.',
                      'rows': [('pt', 0, 6)],
                      'stem': ['Figure 11 shows a wavefront of monochromatic light approaching a narrow '
                               'gap.'],
                      'qfigure': {'page': 5,
                                  'rect': (110, 358, 510, 378),
                                  'alt': 'The paper’s sentence about Figure 11, with monochromatic '
                                         'underlined.'}},
                     {'question': 'Name a source of monochromatic light.',
                      'rows': [('any', [1], 1, [6], {'sep': ','})],
                      'stem': []},
                     {'question': 'Copy the diagram and show the path of the wavefront after passing through '
                                  'the gap.',
                      'rows': [('crit', 2, 3), ('crit', 3, 3)],
                      'stem': ['Figure 11 shows a wavefront of monochromatic light approaching a narrow '
                               'gap.'],
                      'qfigure': {'page': 5,
                                  'rect': (240, 420, 375, 597),
                                  'alt': 'Figure 11: five straight parallel wavefronts approach a narrow gap '
                                         'in a barrier. An arrow shows the light travelling towards the '
                                         'gap.'}},
                     {'question': 'Name the phenomenon which occurs at the gap.',
                      'rows': [('pt', 4, 3)],
                      'stem': ['Figure 11 shows a wavefront of monochromatic light approaching a narrow '
                               'gap.'],
                      'qfigure': {'page': 5,
                                  'rect': (240, 420, 375, 597),
                                  'alt': 'Figure 11: five straight parallel wavefronts approach a narrow gap '
                                         'in a barrier. An arrow shows the light travelling towards the '
                                         'gap.'}},
                     {'question': 'Give two measurements which need to be taken during the experiment.',
                      'rows': [('any', [5], 2, [9, 3], {'sep': '/'})],
                      'stem': ['Figure 11 shows a wavefront of monochromatic light approaching a narrow gap.',
                               'This phenomenon can be used to measure the wavelength of monochromatic light '
                               'in an experiment.'],
                      'qfigure': {'page': 5,
                                  'rect': (240, 420, 375, 597),
                                  'alt': 'Figure 11: five straight parallel wavefronts approach a narrow gap '
                                         'in a barrier. An arrow shows the light travelling towards the '
                                         'gap.'}}],
           'picture': False,
           'topic': 'physics-and-chemistry-5-5'},
 'Q6(c)': {'split': [{'question': 'State Ohm’s law.',
                      'rows': [('pt', 0, 3), ('pt', 1, 3), ('pt', 2, 3, {'note': 0})],
                      'stem': []},
                     {'question': 'the voltage (potential difference) across the 12 Ω resistor',
                      'rows': [('pt', 3, 3), ('pt', 4, 3), ('pt', 5, 3)],
                      'stem': ['Figure 12 shows an 8 Ω and a 12 Ω resistor connected in series with a '
                               'battery. The ammeter in the circuit gives a reading of 2.5 A.',
                               'Calculate:'],
                      'roman': 'i',
                      'qfigure': {'page': 6,
                                  'rect': (170, 129, 423, 250),
                                  'alt': 'Figure 12: a battery, ammeter and two resistors marked 8 Ω and 12 '
                                         'Ω form a single series circuit.'}}],
           'picture': False,
           'topic': 'physics-and-chemistry-6-11'},
 'Q6(c)(ii)': {'question': 'the effective resistance of the circuit',
               'stem': ['Figure 12 shows an 8 Ω and a 12 Ω resistor connected in series with a battery. The '
                        'ammeter in the circuit gives a reading of 2.5 A.',
                        'Calculate:'],
               'rows': [('rp', 1, 3), ('pt', 0, 3)],
               'picture': False,
               'qfigure': {'page': 6,
                           'rect': (170, 129, 423, 250),
                           'alt': 'Figure 12: a battery, ammeter and two resistors marked 8 Ω and 12 Ω form '
                                  'a single series circuit.'},
               'topic': 'physics-and-chemistry-6-11'},
 'Q6(c)(iii)': {'split': [{'question': 'the voltage across the battery.',
                           'rows': [('pt', 0, 3)],
                           'stem': ['Figure 12 shows an 8 Ω and a 12 Ω resistor connected in series with a '
                                    'battery. The ammeter in the circuit gives a reading of 2.5 A.',
                                    'Calculate:'],
                           'qfigure': {'page': 6,
                                       'rect': (170, 129, 423, 250),
                                       'alt': 'Figure 12: a battery, ammeter and two resistors marked 8 Ω '
                                              'and 12 Ω form a single series circuit.'}},
                          {'question': 'What does the ammeter read in this new position?',
                           'rows': [('pt', 1, 6)],
                           'stem': ['Figure 12 shows an 8 Ω and a 12 Ω resistor connected in series with a '
                                    'battery. The ammeter in the circuit gives a reading of 2.5 A.',
                                    'The ammeter is now placed between the two resistors.'],
                           'at': 'Q6(c)',
                           'qfigure': {'page': 6,
                                       'rect': (170, 129, 423, 250),
                                       'alt': 'Figure 12: a battery, ammeter and two resistors marked 8 Ω '
                                              'and 12 Ω form a single series circuit.'}}],
                'picture': False,
                'topic': 'physics-and-chemistry-6-11'},
 'Q6(d)': {'split': [{'question': 'Explain the underlined terms.',
                      'rows': [('pt', 0, 3), ('pt', 1, 3), ('pt', 2, 3)],
                      'stem': ['‘Radioactivity is the spontaneous disintegration of unstable nuclei with the '
                               'emission of one or more types of nuclear radiation.’'],
                      'qfigure': {'page': 6,
                                  'rect': (110, 431, 480, 465),
                                  'alt': 'The paper’s statement about radioactivity, with disintegration and '
                                         'nuclei underlined.'}},
                     {'question': 'Name each one of the nuclear radiations, labelled X and Y.',
                      'rows': [('any',
                                [3, 4],
                                2,
                                [6, 3],
                                {'note': 'The answers are printed in the order X, Y; first correct earns 6, '
                                         'second 3.'})],
                      'stem': ['Figure 13 shows a beam from a radioactive sample passing between a pair of '
                               'charged plates.'],
                      'qfigure': {'page': 6,
                                  'rect': (160, 530, 465, 680),
                                  'alt': 'Figure 13: radiation leaves a shielded radioactive sample and '
                                         'passes between a positively charged plate above and a negatively '
                                         'charged plate below. X travels straight; Y bends towards the '
                                         'negative plate.',
                                  'labels': [('X', 'the straight ray', True),
                                             ('Y', 'the ray bending towards the negative plate', True)]}},
                     {'question': 'Give the structure of Y.',
                      'rows': [('pt', 6, 3, {'route': 'A'}),
                               ('pt', 7, 3, {'route': 'A'}),
                               ('pt', 8, 3, {'route': 'A'}),
                               ('pt', 9, 6, {'route': 'B'}),
                               ('pt', 10, 3, {'route': 'B'})],
                      'stem': ['Figure 13 shows a beam from a radioactive sample passing between a pair of '
                               'charged plates.'],
                      'qfigure': {'page': 6,
                                  'rect': (160, 530, 465, 680),
                                  'alt': 'Figure 13: radiation leaves a shielded radioactive sample and '
                                         'passes between a positively charged plate above and a negatively '
                                         'charged plate below. X travels straight; Y bends towards the '
                                         'negative plate.',
                                  'labels': [('X', 'the straight ray', False),
                                             ('Y', 'the ray bending towards the negative plate', True)]}},
                     {'question': 'Give one use of radioactive substances.',
                      'rows': [('any', [[11, 12]], 1, [6], {'sep': '/'})],
                      'stem': []}],
           'picture': False,
           'topic': 'physics-and-chemistry-7-6'},
 'Q7(f)': {'question': 'Calculate the percentage of carbon by mass in carbon monoxide (CO).',
           'stem': ['[C = 12; O = 16]'],
           'rows': [('pt', 1, 3), ('pt', 2, 3)],
           'picture': False,
           'topic': 'physics-and-chemistry-8-5'},
 'Q7(j)': {'question': 'What is the pH of a 0.02 M solution of hydrochloric acid (HCl)?',
           'rows': [('pt',
                     [0, 1],
                     6,
                     {'note': 'The scheme prints this working without individual mark cells. Q7’s equal-mark '
                              'items carry 6 marks each; the two lines are scored together.'})],
           'picture': False,
           'topic': 'physics-and-chemistry-8-2'},
 'Q9(a)': {'split': [{'question': 'an acid,',
                      'rows': [('pt', 0, 3), ('pt', 1, 3, {'note': 0})],
                      'stem': ['Using the Brønsted-Lowry theory, define'],
                      'roman': 'i'},
                     {'question': 'a base.',
                      'rows': [('pt', 2, 3), ('pt', 3, 3, {'note': 1})],
                      'stem': ['Using the Brønsted-Lowry theory, define'],
                      'roman': 'ii'},
                     {'question': 'Give one example of a weak acid.',
                      'rows': [('any', [[4, 5]], 1, [6], {'sep': ',', 'note': 2})],
                      'stem': ['Weak acids only slightly dissociate in solution.']},
                     {'question': 'Identify one acid and one base in the following reaction:',
                      'rows': [('pt', 7, 6), ('pt', 8, 3)],
                      'stem': [],
                      'qfigure': {'page': 8,
                                  'rect': (110, 512, 395, 560),
                                  'alt': 'The paper’s instruction and equilibrium HF + H₂O ⇌ F⁻ + H₃O⁺.',
                                  'prompt': True},
                      'solution': {'page': 16,
                                   'rect': (55, 302, 145, 339),
                                   'alt': 'The scheme’s acid answers HF / H₃O⁺ and base answers H₂O / F⁻.'}},
                     {'question': 'Give one example of a conjugate acid-base pair in the above reaction.',
                      'rows': [('any', [9], 1, [6], {'sep': '/'})],
                      'stem': [],
                      'qfigure': {'page': 8,
                                  'rect': (138, 532, 332, 559),
                                  'alt': 'The printed equilibrium: HF + H₂O ⇌ F⁻ + H₃O⁺.'}}],
           'picture': False,
           'topic': 'physics-and-chemistry-8-2'},
 'Q9(b)': {'split': [{'question': 'Give the name and chemical formula of the product formed in each '
                                  'reaction.',
                      'rows': [('any',
                                [[0, 1], [2, 3], [4, 5]],
                                3,
                                [5, 2, 2],
                                {'note': 'For each of the three substances, claim its first correct name or '
                                         'formula: 5 for the first substance, then 2 each. A name and '
                                         'formula for the same substance count once in this row.'}),
                               ('any',
                                [[0, 1], [2, 3], [4, 5]],
                                3,
                                [1, 1, 1],
                                {'note': 'Claim 1 for the remaining correct name or formula of each '
                                         'substance, after its other answer has been claimed above.'})],
                      'stem': ['Each one of the following elements reacts with hydrogen gas:',
                               'nitrogen sulfur chlorine']},
                     {'question': 'an acidic product,',
                      'rows': [('pt', 8, 6)],
                      'stem': ['Each one of the following elements reacts with hydrogen gas:',
                               'nitrogen sulfur chlorine',
                               'From these products, identify'],
                      'roman': 'i'}],
           'picture': False,
           'topic': 'physics-and-chemistry-8-2'},
 'Q9(b)(ii)': {'stem': ['Each one of the following elements reacts with hydrogen gas:',
                        'nitrogen sulfur chlorine',
                        'From these products, identify'],
               'picture': False,
               'topic': 'physics-and-chemistry-8-2'},
 'Q9(b)(iii)': {'stem': ['Each one of the following elements reacts with hydrogen gas:',
                         'nitrogen sulfur chlorine',
                         'For one of these products:'],
                'picture': False,
                'topic': 'physics-and-chemistry-8-1'},
 'Q9(b)(iv)': {'stem': ['Each one of the following elements reacts with hydrogen gas:',
                        'nitrogen sulfur chlorine',
                        'For one of these products:'],
               'picture': False,
               'topic': 'physics-and-chemistry-8-1'},
 'Q12(b)(i)': {'question': 'Name the solid A and liquid B.',
               'stem': ['Figure 16 shows sulfur dioxide (SO₂) being prepared and collected.'],
               'rows': [('any', [1, 0], 2, [6, 3])],
               'note': 'The scheme reverses solid and liquid in its reprinted question. The paper labels the '
                       'solid A and the liquid B; the answers here follow that order.',
               'picture': False,
               'qfigure': {'page': 10,
                           'rect': (418, 346.5, 580, 531),
                           'alt': 'Figure 16: a heated flask contains solid A and liquid B, with a thistle '
                                  'funnel through its stopper; gas passes through liquid C and into an '
                                  'upright gas jar.',
                           'labels': [('A', 'the solid in the flask', True),
                                      ('B', 'the liquid in the heated flask', True),
                                      ('C', 'the liquid in the wash bottle', False)]}},
 'Q8': {'split': [{'question': 'Explain the underlined terms.',
                   'rows': [('pt', 0, 3, {'note': 0}), ('pt', 1, 3), ('pt', 2, 3, {'note': 1}), ('pt', 3, 3)],
                   'stem': ['A compound of the element boron is used in the manufacture of laboratory '
                            'glassware.'],
                   'qfigure': {'page': 8,
                               'rect': (82, 53, 505, 73),
                               'alt': 'The paper’s sentence about boron, with compound and element '
                                      'underlined.'}},
                  {'question': 'mass number,',
                   'rows': [('pt', 4, 5), ('pt', 5, 1)],
                   'stem': ['Define'],
                   'roman': 'i'}],
        'picture': False,
        'topic': 'physics-and-chemistry-8-0'},
 'Q8(ii)': {'split': [{'question': 'relative atomic mass.',
                       'rows': [('pt', 0, 3), ('pt', 1, 3)],
                       'stem': ['Define']},
                      {'question': 'Copy the following table and complete it by filling in the missing '
                                   'numbers:',
                       'rows': [('cells',
                                 15,
                                 [(134, 341, 160, 363), (198, 317, 282, 337), (232, 343, 247, 363)],
                                 3),
                                ('cells',
                                 15,
                                 [(134, 341, 160, 363), (296, 317, 370, 337), (322, 343, 343, 363)],
                                 3),
                                ('cells',
                                 15,
                                 [(134, 341, 160, 363), (396, 310, 457, 342), (418, 343, 434, 363)],
                                 3),
                                ('cells',
                                 15,
                                 [(134, 372, 160, 395), (198, 317, 282, 337), (232, 374, 247, 394)],
                                 3),
                                ('cells',
                                 15,
                                 [(134, 372, 160, 395), (296, 317, 370, 337), (322, 374, 343, 394)],
                                 3),
                                ('cells',
                                 15,
                                 [(134, 372, 160, 395), (396, 310, 457, 342), (418, 374, 434, 394)],
                                 3)],
                       'stem': [],
                       'qfigure': {'page': 8,
                                   'rect': (107, 145, 489, 247),
                                   'alt': 'The paper’s blank boron table: columns Atom, Atomic number, Mass '
                                          'number, Number of neutrons; rows boron-10 and boron-11.'},
                       'solution': {'page': 15,
                                    'rect': (95, 307, 475, 406),
                                    'alt': 'The scheme’s completed table: boron-10 has atomic number 5, mass '
                                           'number 10 and 5 neutrons; boron-11 has atomic number 5, mass '
                                           'number 11 and 6 neutrons.'},
                       'at': 'Q8'},
                      {'question': 'What name is given to a set of atoms such as ¹⁰ ₅B and ¹¹ ₅ B?',
                       'rows': [('pt', 3, 6)],
                       'stem': [],
                       'qfigure': {'page': 8,
                                   'rect': (82, 265, 377, 289),
                                   'alt': 'The paper asks what name is given to boron-10 and boron-11, both '
                                          'with atomic number 5.',
                                   'prompt': True},
                       'at': 'Q8'},
                      {'question': 'Calculate the relative atomic mass of this sample of boron.',
                       'rows': [('pt', 4, 3), ('pt', 5, 3), ('pt', 6, 3), ('pt', 7, 3)],
                       'stem': ['A sample of boron consists of 20% ¹⁰ ₅B and 80% ¹¹ ₅ B.'],
                       'qfigure': {'page': 8,
                                   'rect': (82, 297, 352, 322),
                                   'alt': 'The paper’s sample consists of 20% boron-10 and 80% boron-11, '
                                          'both with atomic number 5.'},
                       'at': 'Q8'},
                      {'question': 'Give the electronic (s, p) configuration of an atom of boron.',
                       'rows': [('pt', 9, 6, {'piece': 1, 'sep': '/', 'route': 'A'}),
                                ('pt', 11, 3, {'route': 'B'}),
                                ('crit', 12, 3, {'route': 'B'})],
                       'stem': [],
                       'at': 'Q8',
                       'topic': 'physics-and-chemistry-8-0'}],
            'picture': False,
            'topic': 'physics-and-chemistry-8-0'},
 'Q11': {'split': [{'question': 'What is meant by the underlined term?',
                    'rows': [('pt', 0, 3), ('pt', 1, 3)],
                    'stem': ['Ethanol (C₂H₅OH) can be produced by the hydration of ethene (C₂H₄).'],
                    'qfigure': {'page': 9,
                                'rect': (82, 404, 438, 425),
                                'alt': 'The paper’s sentence about ethanol made by hydration of ethene; '
                                       'hydration is underlined.'}},
                   {'question': 'ethanol,',
                    'rows': [('pt', 2, 6)],
                    'stem': ['Sketch the structural formula of'],
                    'roman': 'i'}],
         'picture': False,
         'topic': 'physics-and-chemistry-8-4'},
 'Q11(ii)': {'split': [{'question': 'ethene.',
                        'rows': [('pt', 0, 6)],
                        'stem': ['Sketch the structural formula of']},
                       {'question': 'Name the homologous series to which ethanol belongs.',
                        'rows': [('pt', 1, 6)],
                        'stem': [],
                        'at': 'Q11'},
                       {'question': 'What is the name of the first member of this homologous series?',
                        'rows': [('pt', 2, 3)],
                        'stem': ['Name the homologous series to which ethanol belongs.'],
                        'at': 'Q11'},
                       {'question': 'Explain why ethene is an unsaturated compound.',
                        'rows': [('pt', 3, 5), ('pt', 4, 1)],
                        'stem': [],
                        'at': 'Q11'}],
             'picture': False,
             'topic': 'physics-and-chemistry-8-4'},
 'Q11(iii)': {'question': 'ethanol,',
              'stem': ['Describe the physical appearance, at room temperature, of'],
              'picture': False,
              'topic': 'physics-and-chemistry-8-4'},
 'Q11(iv)': {'split': [{'question': 'sodium.',
                        'rows': [('pt', 0, 3), ('pt', 1, 3)],
                        'stem': ['Describe the physical appearance, at room temperature, of'],
                        'topic': 'physics-and-chemistry-8-5'},
                       {'question': 'How would you show that the gas produced in the above reaction is '
                                    'hydrogen?',
                        'rows': [('pt', 2, 3), ('pt', 3, 6)],
                        'stem': ['Ethanol reacts with sodium according to the following chemical equation: '
                                 '2C₂H₅OH + 2Na → 2C₂H₅ONa + H₂ ΔH = – 270 kJ mol⁻¹'],
                        'at': 'Q11',
                        'topic': 'physics-and-chemistry-8-5'},
                       {'question': 'the quantity of energy released when 1 mole of ethanol reacts with 1 '
                                    'mole of sodium',
                        'rows': [('pt', 4, 3), ('pt', 5, 3)],
                        'stem': ['Ethanol reacts with sodium according to the following chemical equation: '
                                 '2C₂H₅OH + 2Na → 2C₂H₅ONa + H₂ ΔH = – 270 kJ mol⁻¹',
                                 'Calculate:'],
                        'roman': 'v',
                        'topic': 'physics-and-chemistry-8-5'}],
             'picture': False,
             'topic': 'physics-and-chemistry-8-4'},
 'Q11(vi)': {'question': 'the number of moles of hydrogen released when 4 moles of ethanol and 4 moles of '
                         'sodium react.',
             'stem': ['Ethanol reacts with sodium according to the following chemical equation: 2C₂H₅OH + '
                      '2Na → 2C₂H₅ONa + H₂ ΔH = – 270 kJ mol⁻¹',
                      'Calculate:'],
             'picture': False,
             'topic': 'physics-and-chemistry-8-5'},
 'Q10': {'question': 'Explain the underlined terms.',
         'stem': ['A student carried out a titration to standardise a solution of sodium hydroxide (NaOH).'],
         'picture': False,
         'qfigure': {'page': 9,
                     'rect': (82, 53, 510, 73),
                     'alt': 'The paper’s titration sentence, with standardise and solution underlined.'}},
 'Q10(i)': {'stem': ['A student carried out a titration to standardise a solution of sodium hydroxide '
                     '(NaOH).',
                     'Figure 15 shows some equipment which the student used.'],
            'picture': False,
            'qfigure': {'page': 9,
                        'rect': (421, 72, 551, 280),
                        'alt': 'Figure 15: apparatus A is a graduated tube with a tap, B has a central bulb '
                               'marked 20 cm³, and C is a conical vessel.'}},
 'Q10(ii)': {'stem': ['A student carried out a titration to standardise a solution of sodium hydroxide '
                      '(NaOH).',
                      'Figure 15 shows some equipment which the student used.'],
             'picture': False,
             'qfigure': {'page': 9,
                         'rect': (421, 72, 551, 280),
                         'alt': 'Figure 15: apparatus A is a graduated tube with a tap, B has a central bulb '
                                'marked 20 cm³, and C is a conical vessel.'}},
 'Q10(iii)': {'stem': ['A student carried out a titration to standardise a solution of sodium hydroxide '
                       '(NaOH).',
                       'Figure 15 shows some equipment which the student used.'],
              'rows': [('any', [[0, 1]], 2, [6, 3], {'sep': ','})],
              'picture': False,
              'qfigure': {'page': 9,
                          'rect': (421, 72, 551, 280),
                          'alt': 'Figure 15: apparatus A is a graduated tube with a tap, B has a central '
                                 'bulb marked 20 cm³, and C is a conical vessel.'}},
 'Q10(iv)': {'stem': ['A student carried out a titration to standardise a solution of sodium hydroxide '
                      '(NaOH).',
                      'The chemical equation for this titration is: HCl + NaOH → NaCl + H₂O']},
 'Q10(vi)': {'question': 'Calculate the molarity of the sodium hydroxide solution.',
             'stem': ['A student carried out a titration to standardise a solution of sodium hydroxide '
                      '(NaOH).',
                      'The student recorded that 20 cm³ of sodium hydroxide (NaOH) solution was neutralised '
                      'by 18.7 cm³ of 1.5 M hydrochloric acid (HCl) solution.',
                      'The chemical equation for this titration is: HCl + NaOH → NaCl + H₂O'],
             'rows': [('region', 17, [(56, 638, 190, 668)], 3),
                      ('region', 17, [(56, 685, 190, 715)], 3),
                      ('pt', 4, 3)],
             'picture': False,
             'solution': {'page': 17,
                          'rect': (56, 638, 190, 731),
                          'alt': 'The scheme’s three calculation lines: acid quantity, base quantity, and '
                                 '28.05 ÷ 20 = 1.4(025).'}},
 'Q12(a)': {'split': [{'question': 'Define a mole of a substance.',
                       'rows': [('pt', 0, 3), ('pt', 1, 3)],
                       'stem': []},
                      {'question': 'How could you make the hydrogen peroxide decompose faster?',
                       'rows': [('any', [2], 1, [6], {'sep': ','})],
                       'stem': ['Hydrogen peroxide decomposes according to the following chemical equation: '
                                '2H₂O₂ → 2H₂O + O₂']},
                      {'question': 'Describe a test to confirm that the gas produced is oxygen.',
                       'rows': [('pt', 4, 6), ('pt', 5, 3)],
                       'stem': ['Hydrogen peroxide decomposes according to the following chemical equation: '
                                '2H₂O₂ → 2H₂O + O₂']}],
            'picture': False,
            'topic': 'physics-and-chemistry-8-5'},
 'Q12(a)(i)': {'question': 'the number of moles of hydrogen peroxide used',
               'stem': ['Hydrogen peroxide decomposes according to the following chemical equation: 2H₂O₂ → '
                        '2H₂O + O₂',
                        'If 17 g of hydrogen peroxide were used in this reaction, calculate:',
                        '[H=1; O=16]'],
               'picture': False,
               'topic': 'physics-and-chemistry-8-5'},
 'Q12(a)(ii)': {'question': 'the mass of water produced.',
                'stem': ['Hydrogen peroxide decomposes according to the following chemical equation: 2H₂O₂ → '
                         '2H₂O + O₂',
                         'If 17 g of hydrogen peroxide were used in this reaction, calculate:',
                         '[H=1; O=16]'],
                'picture': False,
                'topic': 'physics-and-chemistry-8-5'},
 'Q12(b)(ii)': {'question': 'What is the purpose of liquid C?',
                'stem': ['Figure 16 shows sulfur dioxide (SO₂) being prepared and collected.'],
                'picture': False,
                'qfigure': {'page': 10,
                            'rect': (418, 346.5, 580, 531),
                            'alt': 'Figure 16: a heated flask contains solid A and liquid B, with a thistle '
                                   'funnel through its stopper; gas passes through liquid C and into an '
                                   'upright gas jar.',
                            'labels': [('A', 'the solid in the flask', False),
                                       ('B', 'the liquid in the heated flask', False),
                                       ('C', 'the liquid in the wash bottle', True)]}},
 'Q12(c)': {'split': [{'question': 'Define the underlined words in terms of electron transfer.',
                       'rows': [('pt', 0, 3), ('pt', 1, 3), ('pt', 2, 3), ('pt', 3, 3)],
                       'stem': ['Oxidation and reduction reactions occur in a car battery.'],
                       'qfigure': {'page': 10,
                                   'rect': (110, 553, 391, 573),
                                   'alt': 'The paper’s sentence about a car battery, with Oxidation and '
                                          'reduction underlined.'}},
                      {'question': 'Identify (i) the substance oxidised, (ii) the substance reduced, in the '
                                   'following reaction:',
                       'rows': [('pt', 4, 6), ('pt', 5, 3)],
                       'stem': ['PbO + H₂ → Pb + H₂O']},
                      {'question': 'Describe how the colour of the solution in the beaker changes.',
                       'rows': [('pt', 6, 3), ('pt', 7, 3)],
                       'stem': ['A clean iron nail is placed in a beaker containing a solution of copper '
                                'sulfate.']},
                      {'question': 'Copy and complete the following reaction which occurs in the beaker: Fe '
                                   '+ CuSO₄ → ______ + ______',
                       'rows': [('pt', 8, 3), ('pt', 9, 3)],
                       'stem': ['A clean iron nail is placed in a beaker containing a solution of copper '
                                'sulfate.']}],
            'picture': False,
            'topic': 'physics-and-chemistry-8-3'},
 'Q12(b)(iii)': {'stem': ['Figure 16 shows sulfur dioxide (SO₂) being prepared and collected.']},
 'Q12(b)(iv)': {'stem': ['Figure 16 shows sulfur dioxide (SO₂) being prepared and collected.']},
 'Q12(b)(v)': {'stem': ['Figure 16 shows sulfur dioxide (SO₂) being prepared and collected.']}})

for _label,_suffix in {'Q7(d)':'8-0','Q7(l)':'8-3'}.items():
    LEDGER.setdefault(_label,{})['topic']='physics-and-chemistry-'+_suffix

# Own-context continuation review: retain the source fragment, not its preceding instruction.
_w=LEDGER['Q3']['split'][5]
assert len(_w['stem'])==1 and _w['stem'][0].startswith('Describe '), ('Q3',5,_w['stem'])
_w['stem']=[_w['stem'][0][9:]]
_w=LEDGER['Q5']['split'][2]
assert len(_w['stem'])==1 and _w['stem'][0].startswith('Give two '), ('Q5',2,_w['stem'])
_w['stem']=[_w['stem'][0][9:]]
_w=LEDGER['Q6(a)']['split'][2]
assert len(_w['stem'])==1 and _w['stem'][0].startswith('Describe '), ('Q6(a)',2,_w['stem'])
_w['stem']=[_w['stem'][0][9:]]
_w=LEDGER['Q11(ii)']['split'][2]
assert len(_w['stem'])==1 and _w['stem'][0].startswith('Name '), ('Q11(ii)',2,_w['stem'])
_w['stem']=[_w['stem'][0][5:]]

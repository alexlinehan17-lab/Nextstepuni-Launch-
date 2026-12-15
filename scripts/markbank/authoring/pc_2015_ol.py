"""Physics and Chemistry 2015 Ordinary Level: the units the scheme's cells do not settle on their own.

Read against the scheme (2015-ol.pdf, 28 pages, marking pages 5 to 25, the older layout: the question reprinted in
bold with its tariff at the right margin, each answer line priced at its end "…3") and the paper (12 pages), each
region rendered and looked at on 12 December 2026. Every row is a line, or a piece of a line, the scheme prints;
every mark is the scheme's cell.

Parts holding several asks each priced with its own tariff are one card per ask (rulings of 10 Dec 2026): a 'split'
list gives each card's words, lifted from the paper, and its rows. An ask that only points back ("Give a reason for
your answer.") stays on the card of the ask it explains. Asks the scheme prices together with one closing ("first
correct …9, second correct …3" over two asks; "Two previous parts: first correct …12, second correct max…6") stay one
card. Romans printed inside one sentence of a letter the census holds whole (Q5(b), Q12(b)) are a card each, filed at
the roman, where each prints its own marks; asks printed after them are the letter's own ('at'). Q9(a)'s romans,
which the census counts, are priced together ("9", "first correct...6, second correct...3"): one card on the 9.
"""
P = 'physics-and-chemistry-'

# The scheme's CambriaMath italic capital I (glyph 1835, p6, Q1(k)) comes through as "ܫ": "/ I = P/V" read
# "/ ܫ= P/V". Its italic capitals run from glyph 1827 (A), as 2017 Higher's lower-case run puts b at 1854 and r at
# 1870; looked at on the page at 110 dpi.
GLYPHS = {'CambriaMath': {1835: '𝐼'}}

_FIG4 = ('Figure 4 shows a remote-controlled toy car and an electric car. The mass of the toy car is 650 g and the mass '
         'of the electric car is 1500 kg.')
_TOY = 'The toy car starts from rest and takes 12 s to reach its top speed of 0.75 m s–1.'
_PIN = 'Figure 6 shows a pin placed 6 cm in front of a concave mirror of focal length 3 cm.'
_CALIB = ('A student calibrated the unmarked thermometer shown in Figure 7 by recording the length of the liquid inside '
          'the thermometer (i) in melting ice, (ii) in steam.')
_LENGTHS = 'length of liquid in melting ice = 4.2 cm length of liquid in steam = 26.7 cm'
_CAP = 'Calculate the effective capacitance of two 5 µF capacitors connected'
_FIG10 = ('Figure 10 shows two cans of mass 0.5 kg sliding in the same direction along a smooth worktop. Can A is moving '
          'at 0.6 m s–1 and can B at 0.4 m s–1 before they collide. After the collision can A continues to move in the '
          'same direction at 0.3 m s–1.')
_FIG13 = ('Figure 13 shows a circuit with two lamps in series with a battery. Lamp A has a resistance of 3 Ω and lamp B '
          'has a resistance of 6 Ω. The current in the circuit is 0.4 A.')
_LI = ('In the periodic table the elements are arranged in order of increasing atomic number. Lithium is the first '
       'metallic element and its ions are used in batteries to power mobile electronic devices.')
_LICL = ['Lithium forms an ionic bond with chlorine.', 'In the compound lithium chloride (LiCl), state the charge on']
_MG = ['Figure 17 shows a strip of magnesium ribbon placed in a solution of copper ions.',
       'The following reaction occurs: Mg + Cu2+ → Mg2+ + Cu']
_BIO = ('Biogas digesters that use bacteria to break down organic wastes from animal slurry are shown in the background '
        'in Figure 18. Biogas digesters produce the hydrocarbon gas methane (CH4) which is then used as a fuel.')
_CH4 = 'Methane burns in oxygen according to the following equation. CH4 + 2O2 → CO2 + 2H2O ΔH = – 890 kJ mol–1'
_ISS = ('Figure 19 shows the International Space Station (ISS). The ISS uses lithium hydroxide (LiOH) to absorb the '
        'carbon dioxide breathed out by those on board.')
_LIOH = 'The equation for the reaction is as follows. 2LiOH + CO2 → Li2CO3 + H2O'
_96G = 'When 96 g of lithium hydroxide react completely with carbon dioxide, calculate'
_MASSES = '[H = 1; Li = 7; C = 12; O = 16]'
_SO2 = ('Figure 20 shows an arrangement that was set up in a fume cupboard to prepare, collect and test a small sample '
        'of dry sulfur dioxide (SO2) gas.')



def _asking(fig, *letters):
    """A figure whose labels are asked on this card only where the card's question names them."""
    return {**fig, 'labels': [(k, m, k in letters) for k, m, _ in fig['labels']]}


# Paper figures and lines (each crop opened and looked at).
_F2 = {'page': 2, 'rect': (418, 258, 535, 362),
       'alt': 'Figure 2: a rectangular glass block. A ray of light with an arrowhead comes down from the upper left to '
              'the top face at the point marked X, bends to run more steeply down through the block, and leaves through '
              'the bottom face, going on down to the right.',
       'labels': [('X', 'the point on the top face of the block where the ray enters it', True)]}
_F5 = {'page': 3, 'rect': (420, 428, 488, 557),
       'alt': 'Figure 5: a plane mirror standing upright, hatched on its right side. From a dot marked O to its lower '
              'left, one ray runs up to the mirror and one runs level to the foot of the mirror, each with an '
              'arrowhead.',
       'labels': [('O', 'the dot to the lower left of the mirror, the object', True)]}
_F6 = {'page': 3, 'rect': (330, 590, 540, 705),
       'alt': 'Figure 6: a concave mirror at the right, hatched on its back, on a horizontal axis. A short upright line, '
              'the pin, stands on the axis at the left, and a point marked F lies on the axis between the pin and the '
              'mirror.',
       'labels': [('F', 'the point on the axis between the pin and the mirror, the focus', True)]}
_Q4B = {'page': 4, 'rect': (98, 143, 240, 174),
        'alt': 'The paper\'s sentence for Q4(b): A thermometer is based on a thermometric property. The words '
               'thermometric property are underlined.'}
_F9 = {'page': 4, 'rect': (428, 640, 552, 772),
       'alt': 'Figure 9: a circuit drawn as a rectangle with a battery of two cells in its top wire and a parallel-plate '
              'capacitor, two upright plates marked C, in its bottom wire.',
       'labels': [('C', 'the parallel-plate capacitor in the bottom wire', True)]}
_Q6B = {'page': 5, 'rect': (98, 455, 528, 474),
        'alt': 'The paper\'s sentence for Q6(b): Figure 11 shows a wavefront of monochromatic light approaching a single '
               'narrow slit. The word monochromatic is underlined.'}
_F11 = {'page': 5, 'rect': (322, 488, 445, 630),
        'alt': 'Figure 11: four straight upright lines, the wavefronts, with an arrow running right through them towards '
               'a thick upright barrier on the right, broken in the middle by a narrow gap.'}
_F12 = {'page': 5, 'rect': (178, 691, 455, 754),
        'alt': 'Figure 12: a strip on a black background showing a row of bright upright bands, brightest in the middle '
               'and fading towards each end, with dark gaps between them.'}
_Q6D = {'page': 6, 'rect': (98, 444, 520, 477),
        'alt': 'The paper\'s sentence for Q6(d): Radon–222 is a radioactive isotope. It has a half–life of 4 days and it '
               'emits alpha–particles. The words half–life and alpha–particles are underlined.'}
_Q8 = {'page': 8, 'rect': (70, 57, 520, 103),
       'alt': 'The paper\'s sentences for Q8: In the periodic table the elements are arranged in order of increasing '
              'atomic number. Lithium is the first metallic element and its ions are used in batteries to power mobile '
              'electronic devices. The words elements, atomic number and ions are underlined.'}
_Q8T = {'page': 8, 'rect': (70, 125, 430, 238),
        'alt': 'The paper\'s line and table for Q8: A sample of lithium consists of a mixture of two isotopes, Li with '
               'mass number 6 and atomic number 3 and Li with mass number 7 and atomic number 3. Below, a table with '
               'columns isotope, atomic number, number of neutrons and mass number, a row for each isotope and its other '
               'three cells empty.'}
_Q8A = {'page': 8, 'rect': (70, 256, 450, 288), 'prompt': True,
        'alt': 'The paper\'s lines for Q8: Which of its two isotopes, Li with mass number 6 and atomic number 3 or Li '
               'with mass number 7 and atomic number 3, exists in greater abundance? Give a reason for your answer.'}
_Q8C = {'page': 8, 'rect': (70, 307, 450, 327), 'prompt': True,
        'alt': 'The paper\'s line for Q8: Why do Li with mass number 6 and atomic number 3 and Li with mass number 7 and '
               'atomic number 3 have the same electron configuration?'}
_Q11 = {'page': 9, 'rect': (70, 510, 400, 530),
        'alt': 'The paper\'s sentence for Q11: Methane is the first member of the homologous series of alkanes. The '
               'words homologous series are underlined.'}
_F20 = {'page': 10, 'rect': (376, 224, 565, 505),
        'alt': 'Figure 20: on the left, a funnel with a tap fitted into a stoppered boiling tube held over a Bunsen '
               'burner, a dark lump at the bottom of the tube; a delivery tube runs from it into a second tube and on to '
               'a third tube on the right, marked SO2. B points to the funnel at the top; A points to the lump at the '
               'bottom of the first tube.',
        'labels': [('A', 'the lump at the bottom of the heated tube, below the funnel', True),
                   ('B', 'the liquid in the funnel with a tap, at the top of the heated tube', True)]}
_T12C = {'page': 10, 'rect': (126, 512, 515, 678),
         'alt': 'The paper\'s table for Q12(c): seven descriptions lettered A to G. A, group of atoms chemically combined '
                'together; B, the type of bond where electrons are shared between atoms; C, the subatomic particle with a '
                'negative charge; D, the type of attraction between water molecules; E, located in the nucleus of an '
                'atom; F, a group of electrons not involved in bonding; G, the shape of the methane (CH4) molecule.'}

LEDGER = {
    # ---------------------------------------------------------------- Q1 --
    # Figure 1 is a photograph of the bird; the ask gives its speed.
    'Q1(a)': {'picture': False},
    # Line 0 is the reprint's data, "[acceleration due to gravity ...]", read as a line with the tariff "2×3" as its cell.
    'Q1(c)': {'question': 'Calculate the work done when a person of mass 70 kg climbs 3 m vertically up a rope ladder. '
                          '[acceleration due to gravity, g = 9.8 m s–2]',
              'rows': [('pt', 1, 3), ('pt', 2, 3, {'note': 0})], 'picture': False, 'topic': P + '0-8'},
    # The scheme rewords the ask ("a block of glass", "occuring"); Figure 2 is one of three figures down the page's right
    # side, shown as a crop.
    'Q1(d)': {'question': 'Figure 2 shows a ray of light passing through a glass block. Name the phenomenon occurring at '
                          'X.',
              'picture': False, 'qfigure': _F2, 'topic': P + '5-2'},
    # Figure 3 is a photograph of a magnifying glass; the ask names it.
    'Q1(f)': {'picture': False},
    'Q1(m)': {'topic': P + '6-12'},
    'Q1(n)': {'topic': P + '7-8'},
    # The answer is a drawing: its two criteria ("…5", "…1") and the scheme's drawing.
    'Q1(i)': {'rows': [('crit', 0, 5), ('crit', 1, 1)],
              'solution': {'page': 5, 'rect': (230, 649, 390, 730),
                           'alt': 'The marking scheme\'s drawing: a bar magnet, its left half grey and marked N, its '
                                  'right half white and marked S, with dashed field lines looping from end to end above '
                                  'and below it and lines spreading out from each end; the arrowheads point away from N '
                                  'and towards S.'}},

    # ---------------------------------------------------------------- Q2 --
    # Figure 4 is a photograph of the two cars; the masses are in the words.
    'Q2(i)': {'picture': False, 'topic': P + '0-2'},
    # (ii)'s definition ("6") and the asks printed after it, before (iii), each with its own tariff ("3", "6, 2, 1" closed
    # "first correct ...6, second correct ...2, third correct ...1", "6", "2×3", "6"): a card each.
    'Q2(ii)': {'split': [
        {'stem': ['Define'], 'question': 'acceleration.', 'rows': [('pt', 0, 6, {'note': 0})], 'topic': P + '0-0'},
        {'question': 'Give the SI unit of force.', 'rows': [('pt', 1, 3)], 'topic': P + '0-2'},
        {'question': 'Copy and complete the following statement of Newton’s first law of motion: “An object remains at '
                     '. . . . . . . . . . or at a . . . . . . . . . . velocity unless there is a resultant . . . . . . . . . . '
                     'acting on it.”',
         'rows': [('any', [2, 3, 4], 3, [6, 2, 1])],
         'note': 'The scheme prices the three words "first correct ...6, second correct ...2, third correct ...1".',
         'topic': P + '0-2'},
        {'question': 'What is meant by the kinetic energy of an object?', 'rows': [('pt', 6, 6, {'note': 1})],
         'topic': P + '0-9'},
        {'question': 'List the two quantities that determine the kinetic energy of an object.',
         'rows': [('pt', 7, 3), ('pt', 8, 3)], 'topic': P + '0-9'},
        {'stem': [_FIG4], 'question': 'Convert the mass of the toy car to kilograms (kg).',
         'rows': [('pt', 9, 6, {'note': 2})], 'topic': P + '0-2'}],
        'picture': False},
    'Q2(iii)': {'stem': [_TOY, 'Calculate'], 'picture': False, 'topic': P + '0-0'},
    'Q2(iv)': {'stem': [_FIG4, _TOY, 'Calculate'], 'picture': False, 'topic': P + '0-2'},
    # (v) ("2×3") and the ask printed after it, before the paper's (24) ("6"): a card each.
    'Q2(v)': {'split': [
        {'stem': [_FIG4, _TOY, 'Calculate'], 'question': 'the kinetic energy of the toy car at its top speed.',
         'rows': [('pt', 0, 3), ('pt', 1, 3, {'note': 0})], 'topic': P + '0-9'},
        {'stem': [_FIG4],
         'question': 'Why would a greater force be needed to change the speed of the other car by the same amount in the '
                     'same time?',
         'rows': [('pt', 2, 6, {'note': 1})], 'topic': P + '0-2'}],
        'picture': False},

    # ---------------------------------------------------------------- Q3 --
    # A card per ask: the laws ("9, 3", each law its own line), the plane mirror ("9, 3", two criteria; lines 6 and 7
    # are the scheme's labels "image" and "O"), the curved mirror's use and reason ("9, 3", one closing), the image of
    # the pin and its distance (each "max 6, 2×3", priced together "Two previous parts: first correct …12, second
    # correct max…6" under the paper's (18)) and the virtual image ("9, 3", one closing).
    'Q3': {'split': [
        {'stem': ['When light strikes a shiny surface it reflects.'], 'question': 'State the laws of reflection of light.',
         'rows': [('pt', 0, 9, {'note': 0}), ('pt', 2, 3, {'note': 2})],
         'note': 'The scheme adds "[allow ‘object distance is equal to image distance’ …6]" for the first law and '
                 '"[refraction instead of reflection (–1)]" for the second.',
         'topic': P + '5-0'},
        {'stem': ['A shoe shop uses plane mirrors to allow customers to look at shoes while trying them on.'],
         'question': 'Copy and complete Figure 5 to show how an image of object O is formed by a plane mirror.',
         'rows': [('crit', 3, 9), ('crit', [4, 5], 3)], 'qfigure': _F5,
         'solution': {'page': 8, 'rect': (325, 267, 470, 460),
                      'alt': 'The marking scheme\'s Figure 5 completed: the ray from O meets the mirror and is reflected '
                             'up and away to the upper left; a dotted line runs from where it meets the mirror back '
                             'behind the mirror to a point marked image, level with O.'},
         'topic': P + '5-0'},
        {'stem': ['Curved mirrors are also used in shops.'],
         'question': 'Give one use for a curved mirror in a shop and explain why it is used instead of a plane mirror.',
         'rows': [('any', [8, 9], 2, [9, 3])],
         'note': 'The scheme prints two uses, each with its reason on the same side of the "//" in the next line, and '
                 'prices the use and the reason "first correct ...9, second correct ...3".',
         'topic': P + '5-1'},
        {'stem': [_PIN],
         'question': 'Copy and complete the diagram to show the formation of the image of the pin. How far from the '
                     'concave mirror is the image of the pin located?',
         'rows': [('any', [[11, 13], [14, 15, 16]], 2, [12, 6], {'sep': '§'})], 'by_mark': True,
         'note': 'The scheme prices the two asks together, "Two previous parts: first correct …12, second correct '
                 'max…6": the diagram, two rays "first correct …6, second correct …3" and the image "…3", and the '
                 'calculation, "…6", "…3" and "…3", each shown below. It adds "[no unit or incorrect unit (–1)] '
                 '[calculation need not be shown for full marks to be given ]".',
         'qfigure': _F6,
         'solution': {'page': 9, 'rect': (45, 190, 545, 488),
                      'alt': 'The marking scheme\'s Figure 6 completed and its working. The pin stands at the left, '
                             'beyond F; a ray from its tip runs level to the mirror and is reflected back through F, a '
                             'second passes through F to the mirror and comes back level, and the two cross below the '
                             'axis at the tip of an inverted image the same size as the pin, at the same place. Below: '
                             'two rays reflected correctly, first correct …6, second correct …3; image in correct '
                             'position / same size as object / inverted …3. Then 1/f = 1/u + 1/v …6; 1/3 = 1/6 + 1/v / '
                             '1/v = 1/3 − 1/6 / 1/v = 1/6 …3; (v =) 6 cm …3.'},
         'topic': P + '5-1'},
        {'stem': ['A concave mirror can form real and virtual images.'],
         'question': 'What is meant by a virtual image? Where must an object be placed in front of a concave mirror to '
                     'form a virtual image?',
         'rows': [('any', [17, 18], 2, [9, 3])],
         'note': 'The scheme prices the two asks together, "first correct ...9, second correct ...3", and adds '
                 '"[(formed) behind a mirror / (formed) in front of a lens …(–1)][definition of real image…(–2)]".',
         'topic': P + '5-1'}],
        'picture': False},

    # ---------------------------------------------------------------- Q4 --
    # The assumptions are one list, "/" between them, over four lines ("collisions" / "occur ..." wraps): "first correct
    # …6, second correct…3". The two Brownian motion asks are priced together, "first correct …12, second correct…6".
    'Q4(a)': {'split': [
        {'stem': ['The kinetic theory can be used to describe the motion of molecules in a gas.'],
         'question': 'Give two assumptions of the kinetic theory of gases.',
         'rows': [('any', [[0, 1, 2, 3]], 2, [6, 3], {'sep': '/'})],
         'note': 'The scheme prices the assumptions "first correct …6, second correct…3".'},
        {'stem': ['Brownian motion provides evidence for the kinetic theory of gases.'],
         'question': 'What is Brownian motion? How can Brownian motion be demonstrated?',
         'rows': [('any', [5, [6, 7]], 2, [12, 6], {'sep': '§'})],
         'note': 'The scheme prices the two asks together, "first correct …12, second correct…6".'}],
        'picture': False, 'topic': P + '1-3'},
    # A card per ask, each its own tariff ("6"; "6"; the two calibration asks priced together, "9, 3"; "8"; "6"; "1").
    # Figure 7 is the unmarked thermometer; the lengths are in the words. The underlined term is shown in the
    # paper's sentence.
    'Q4(b)': {'split': [
        {'stem': ['A thermometer is based on a thermometric property.'], 'question': 'Explain the underlined term.',
         'rows': [('pt', 0, 6)], 'qfigure': _Q4B, 'topic': P + '1-1'},
        {'question': 'Name a liquid used in thermometers.', 'rows': [('pt', 1, 6, {'note': 0})]},
        {'stem': [_CALIB, _LENGTHS],
         'question': 'State the temperature difference (in ºC) between melting ice and steam. Find the change in liquid '
                     'levels corresponding to this temperature difference.',
         'rows': [('any', [2, 3], 2, [9, 3])],
         'note': 'The scheme prices the two asks together, "first correct …9, second correct …3".'},
        # (The two "Calculate the change in length of the liquid ..." asks, "8" and "6": a card each; the split reads
        # the second's name further, past their shared first eight words.)
        {'stem': [_CALIB, _LENGTHS],
         'question': 'Calculate the change in length of the liquid for every 1 ºC change in temperature.',
         'rows': [('pt', 5, 8)]},
        {'stem': [_CALIB, _LENGTHS],
         'question': 'Calculate the change in length of the liquid for a change in temperature of 18 ºC.',
         'rows': [('pt', 6, 6, {'note': 1})]},
        {'stem': [_CALIB, _LENGTHS],
         'question': 'What would the actual length of the liquid be when the temperature is 18 ºC?',
         'rows': [('pt', 7, 1)]}],
        'picture': False, 'topic': P + '1-2'},

    # ---------------------------------------------------------------- Q5 --
    # The statement ("5×3", one line of five words, a row each), the condition ("6") and the electroscope's two asks,
    # priced together ("9, 3", "first correct …9, second correct …3"): a card each. Figure 8 is a drawing of the
    # electroscope; the asks name its parts.
    'Q5(a)': {'split': [
        {'stem': ['The following terms are used in stating Coulomb’s law.', 'inversely two product square directly'],
         'question': 'Copy and complete the statement of Coulomb’s law inserting the above terms. “The force between . . '
                     '. . . . . . . . charged particles is . . . . . . . . . . proportional to the . . . . . . . . . . of the '
                     'charges and is . . . . . . . . . . proportional to the . . . . . . . . . . of the distance between '
                     'the charges.”',
         'rows': [('pt', 0, 3, {'piece': k, 'sep': ','}) for k in range(1, 6)],
         'note': 'The scheme gives the five words in order, one for each gap, "…5×3".', 'topic': P + '6-4'},
        {'stem': ['The force between charged particles can be attractive or repulsive.'],
         'question': 'State the necessary condition for the force to be attractive.', 'rows': [('pt', 1, 6)],
         'topic': P + '6-4'},
        {'stem': ['Figure 8 shows a positively-charged electroscope.'],
         'question': 'What happens to the leaf when a positively-charged rod is brought near to its cap? Explain how to '
                     'discharge an electroscope.',
         'rows': [('any', [2, 3], 2, [9, 3])],
         'note': 'The scheme prices the two asks together, "first correct …9, second correct …3".', 'topic': P + '6-3'}],
        'picture': False},
    # The definition ("2×3", three wordings side by side, "//" between them, each half "…3": each a route) and the
    # charges ("3×3", three criteria; lines 2 to 8 are the "+" and "_" of the scheme's completed figure), a card each.
    'Q5(b)': {'split': [
        {'question': 'Define capacitance.',
         'rows': [('pt', 0, 3, {'piece': 1, 'route': 'A'}), ('pt', 1, 3, {'piece': 1, 'route': 'A'}),
                  ('pt', 0, 3, {'piece': 2, 'route': 'B'}), ('pt', 1, 3, {'piece': 2, 'route': 'B'}),
                  ('pt', 0, 3, {'piece': 3, 'route': 'C'}), ('pt', 1, 3, {'piece': 3, 'route': 'C', 'note': 0})]},
        {'stem': ['Figure 9 shows a parallel-plate capacitor, C, connected to a battery.'],
         'question': 'Copy the diagram to show the charges on the plates of the capacitor.',
         'rows': [('crit', 9, 3), ('crit', 10, 3), ('crit', 11, 3)], 'qfigure': _F9,
         'solution': {'page': 11, 'rect': (360, 460, 505, 592),
                      'alt': 'The marking scheme\'s Figure 9 completed: the same circuit, with four plus signs beside the '
                             'left plate of the capacitor and four minus signs beside its right plate.'}}],
        'picture': False, 'topic': P + '6-7'},
    # The sketch ("6", its tariff read as (i)'s lead) is the letter's own ask, printed before the romans; the scheme
    # answers it with a drawing. (i) ("2×3") is printed inside the sentence the census holds whole: its card at (i).
    'Q5(b)(i)': {'split': [
        {'stem': [], 'question': 'Sketch a diagram to show how two capacitors can be connected in parallel to a battery.',
         'rows': [('ask', 6, {'note': 'The scheme answers with a drawing, shown below.'})], 'at': 'Q5(b)',
         'solution': {'page': 12, 'rect': (258, 95, 352, 228),
                      'alt': 'The marking scheme\'s circuit: a battery of two cells in the top wire of a rectangle and, '
                             'in its bottom wire, two capacitors in parallel, one above the other, their branches joined '
                             'on each side.'}},
        {'stem': [], 'question': 'Calculate the effective capacitance of two 5 µF capacitors connected (i) in series',
         'rows': [('pt', 0, 3), ('pt', 1, 3, {'note': 0})], 'roman': 'i'}],
        'picture': False, 'topic': P + '6-7'},
    'Q5(b)(ii)': {'split': [
        {'stem': [_CAP], 'question': 'in parallel.', 'rows': [('pt', 0, 3), ('pt', 1, 3, {'note': 0})], 'roman': 'ii'}],
        'picture': False, 'topic': P + '6-7'},

    # ---------------------------------------------------------------- Q6 --
    # Figure 10 draws the cans before and after; the masses and speeds are in the words.
    'Q6(a)(i)': {'stem': [_FIG10, 'Calculate'], 'rows': [('pt', 0, 3), ('pt', 1, 6, {'note': 0})],
                 'note': 'The scheme deducts the mark for a missing or incorrect unit once only across the momenta '
                         '("*Penalise once only for no unit or incorrect unit for momentum throughout.").',
                 'picture': False},
    'Q6(a)(ii)': {'stem': [_FIG10, 'Calculate'], 'rows': [('pt', 0, 6, {'note': 0})], 'picture': False},
    'Q6(a)(iii)': {'stem': [_FIG10, 'Calculate'], 'picture': False},
    'Q6(a)(iv)': {'stem': [_FIG10, 'Calculate'], 'picture': False},
    # The scheme prints the tariff "2, 1" beside the ask (the paper's (27) for (i)-(v) needs its 3) and "…1" at the end
    # of each line: the rows take the tariff in order, said on the card.
    'Q6(a)(v)': {'stem': [_FIG10, 'Calculate'],
                 'rows': [('pt', 0, 2, {'note': 'The scheme prints the tariff 2, 1 beside this question and …1 at the end '
                                                'of each of its two lines.'}),
                          ('pt', 1, 1, {'note': 0})],
                 'picture': False},
    # A card per ask: the underlined term and the source, priced together ("9, 3", "first correct …9, second correct
    # …3"); the wavefront ("9", the scheme's completed figure shown); the two phenomena ("9, 3").
    'Q6(b)': {'split': [
        {'stem': ['Figure 11 shows a wavefront of monochromatic light approaching a single narrow slit.'],
         'question': 'Explain the underlined term. Identify one source of monochromatic light.',
         'rows': [('any', [0, 1], 2, [9, 3])],
         'note': 'The scheme prices the two asks together, "first correct …9, second correct …3".', 'qfigure': _Q6B},
        {'stem': ['Figure 11 shows a wavefront of monochromatic light approaching a single narrow slit.'],
         'question': 'Copy the diagram and show the path of the wavefront after passing through the slit.',
         'rows': [('crit', 3, 9)], 'qfigure': _F11,
         'solution': {'page': 14, 'rect': (330, 215, 497, 341),
                      'alt': 'The marking scheme\'s Figure 11 completed: the straight wavefronts and arrow on the left of '
                             'the barrier, and three curved wavefronts spreading out from the gap on its right, each an '
                             'arc centred on the gap.'}},
        {'stem': ['Figure 12 shows the light pattern which forms on a screen if the single slit is replaced by a pair of '
                  'narrow slits.'],
         'question': 'Give the names of the two phenomena which lead to the formation of this pattern.',
         'rows': [('any', [4, 5], 2, [9, 3])],
         'note': 'The scheme prices the two names "first correct …9, second correct …3".', 'qfigure': _F12}],
        'picture': False, 'topic': P + '5-5'},
    # Ohm's law in four wordings side by side, "//" between them: the first halves over lines 0-1 ("…3"), the second
    # halves on line 2 ("…3"). Each wording a route.
    'Q6(c)': {'rows': [('pt', [0, 1], 3, {'piece': k, 'route': r}) if j == 0 else
                       ('pt', 2, 3, {'piece': k, 'route': r, **({'note': 0} if k == 4 else {})})
                       for k, r in zip(range(1, 5), 'ABCD') for j in (0, 1)]},
    # Figure 13 draws the circuit; the resistances and current are in the words.
    'Q6(c)(i)': {'stem': [_FIG13, 'Calculate'], 'picture': False},
    # (ii) ("6, 3") and the two asks printed after it, before the paper's (12), the reason pointing back at the lamp
    # ("6", "6"): a card each.
    'Q6(c)(ii)': {'split': [
        {'stem': [_FIG13, 'Calculate'], 'question': 'the voltage (potential difference) across the battery.',
         'rows': [('pt', 0, 6), ('pt', 1, 3, {'note': 0})], 'note': 'The scheme adds "[ 9 ÷ 0.4 = 22.5 ...3]".',
         'topic': P + '6-11'},
        {'stem': [_FIG13], 'question': 'Which lamp will glow brighter? Give a reason for your answer.',
         'rows': [('pt', 2, 6), ('pt', [3, 4], 6)], 'topic': P + '6-12'}],
        'picture': False},
    # A card per ask. The underlined terms ("9, 3", each explanation "max...9"; the alpha-particle also by two of its
    # properties, "first correct …6, second correct …3"): the rows in printed order, each line cut before the scheme's
    # "max", the order rule said on the card. The property and the fraction, priced together "Two previous parts for
    # (12): first correct …9, second correct max…3", one card. The two other radiations ("6, 3").
    'Q6(d)': {'split': [
        {'stem': ['Radon–222 is a radioactive isotope. It has a half–life of 4 days and it emits alpha–particles.'],
         'question': 'Explain the underlined terms.',
         'rows': [('pt', [0, 1], 9, {'piece': 1, 'sep': ' max'}), ('pt', 2, 3, {'piece': 1, 'sep': '//'})],
         'note': 'The scheme prices the two terms "9, 3", each explanation "max...9": the first correct earns 9 and the '
                 'second 3, whichever term comes first. For the alpha-particle it also accepts any two of its '
                 'properties, "first correct …6, second correct …3", shown below.',
         'qfigure': _Q6D,
         'solution': {'page': 16, 'rect': (45, 95, 545, 213),
                      'alt': 'The marking scheme\'s answers: time taken for half (a radioactive sample) to decay / time '
                             'taken for the activity (of a radioactive sample) to halve, max...9. (alpha particle) '
                             'consists of two protons and two neutrons / is a helium nucleus / He-4 //, definition: '
                             'max...9; or has a (relative) charge of +2 / has relative mass of 4 / is deflected in an '
                             'electric field / has low penetration / is very ionising, any two properties: first correct '
                             '…6, second correct …3.'}},
        {'stem': ['Radon–222 is a radioactive isotope. It has a half–life of 4 days and it emits alpha–particles.'],
         'question': 'What property of an alpha–particle causes it to be deflected when it enters a magnetic field? What '
                     'fraction of a given sample of radon–222 remains after 8 days?',
         'rows': [('any', [7, [8, 9]], 2, [9, 3], {'sep': '§'})],
         'note': 'The scheme prices the two asks together, "Two previous parts for (12): first correct …9, second correct '
                 'max…3"; it prices the fraction "…6" for two half-lives and "…3" for ¼ remaining.'},
        {'stem': ['Alpha–particles are one type of nuclear radiation.'],
         'question': 'List two other types of nuclear radiation.', 'rows': [('any', [10], 2, [6, 3], {'sep': ','})],
         'note': 'The scheme prices the two "first correct…6, second correct …3".'}],
        'picture': False, 'topic': P + '7-6'},

    # ---------------------------------------------------------------- Q7 --
    # Figure 14 is a photograph of a diamond and a pencil.
    'Q7(a)': {'picture': False},
    # One line of accepted answers, "any one …6".
    'Q7(c)': {'rows': [('any', [[0, 1]], 1, [6], {'sep': ','})]},
    'Q7(d)': {'rows': [('any', [0], 1, [6], {'sep': ','})]},
    'Q7(f)': {'rows': [('any', [0], 1, [6], {'sep': ','})], 'note': 'The scheme adds "[allow energy or heat …3]".',
              'picture': False},
    # Figure 15 draws the gas bubbling into limewater and labels what is seen, "limewater turns milky": the ask
    # ("... a chemical reaction with limewater as shown in Figure 15") leans on that label, so the card shows it.
    'Q7(g)': {'picture': True},
    # The oxides are printed in the ask.
    'Q7(h)': {'picture': False},
    # Line 0 is the paper's skeleton equation read as a line with the tariff "2×3" as its cell. The scheme prints the
    # balanced equation (line 1, no mark of its own) above "Na / H₂ …3" and "balanced …3": the equation is the row for
    # the balancing.
    'Q7(i)': {'question': 'Copy, complete and balance the following equation. ____ + H2O → NaOH + ____',
              'rows': [('pt', 2, 3), ('pt', 1, 3, {'note': 'The scheme prices the balancing "balanced …3".'})],
              'picture': False},
    # Figure 16 is a photograph of the sachet.
    'Q7(l)': {'picture': False},
    # The scheme draws the structural formula (its letters read as lines 1-4).
    'Q7(n)': {'rows': [('ask', 6, {'note': 'The scheme draws the structural formula, shown below, and adds "[Allow either '
                                           '2 carbon atoms joined together …3 or OH group present …3]".'})],
              'solution': {'page': 18, 'rect': (100, 229, 205, 289),
                           'alt': 'The marking scheme\'s structural formula of ethanol: two carbon atoms joined in a row, '
                                  'the left one bonded to three H atoms, the right one to two H atoms and to an O atom, '
                                  'which is bonded to an H atom.'}},
    # Line 0 is the paper's data, "[Avogadro constant ...]", read as a line with the tariff "2×3" as its cell.
    'Q7(o)': {'question': 'The relative molecular mass of ethyne is 26. Calculate the number of molecules in 13 g of '
                          'ethyne. [Avogadro constant = 6.0 × 1023 mol–1]',
              'rows': [('pt', 1, 3), ('pt', 2, 3)], 'topic': P + '8-5'},

    # ---------------------------------------------------------------- Q8 --
    # Q8's own asks, printed before its romans, a card each: the underlined terms ("2×3, 2×6": element "…3" + "…3",
    # atomic number "…6", ion "…6", the paper's sentences shown); the table ("2×5, 2×3, 2×1", completed in a table the
    # reader does not read as lines: an 'ask' row, the scheme's table shown); the more abundant isotope with its reason
    # ("3", "3"); the configuration ("6"); why it is the same ("6"). The paper's text layer loses the nuclide symbols
    # (each "ۺi"): the lines holding them are shown as the ask.
    'Q8': {'split': [
        {'stem': [_LI], 'question': 'Define the underlined terms.',
         'rows': [('pt', 0, 3), ('pt', 1, 3, {'note': 0}), ('pt', 2, 6, {'note': 1}), ('pt', [3, 4, 5], 6, {'note': 2})],
         'note': 'The scheme adds "[example of ion ….3]".', 'qfigure': _Q8, 'topic': P + '8-0'},
        {'stem': ['A sample of lithium consists of a mixture of two isotopes,'],
         'question': 'Copy and complete the table below, filling in the missing numbers.',
         'rows': [('ask', 18, {'note': 'This row is the table: the scheme\'s completed table is shown below, its six '
                                       'numbers priced "first two correct...2×5, second two correct ...2×3, third two '
                                       'correct ...2×1".'})],
         'qfigure': _Q8T,
         'solution': {'page': 19, 'rect': (98, 330, 490, 401),
                      'alt': 'The marking scheme\'s table completed. Lithium-6: atomic number 3, number of neutrons 3, '
                             'mass number 6. Lithium-7: atomic number 3, number of neutrons 4, mass number 7.'},
         'topic': P + '8-0'},
        {'stem': ['The relative atomic mass of lithium is 6.941.', 'Which of its two isotopes,'],
         'question': 'exists in greater abundance? Give a reason for your answer.',
         'rows': [('pt', 7, 3), ('pt', 8, 3)], 'qfigure': _Q8A, 'topic': P + '8-0'},
        {'question': 'What is the electron configuration of a lithium atom?', 'rows': [('pt', 9, 6)], 'topic': P + '8-0'},
        {'question': 'have the same electron configuration?', 'rows': [('pt', [10, 11], 6)],
         'qfigure': _Q8C, 'topic': P + '8-0'}],
        'picture': False},
    'Q8(i)': {'stem': _LICL, 'picture': False, 'topic': P + '8-1'},
    # (ii) ("3") and the ask printed after it, before the paper's (12) (one line of accepted answers, "any one...6"): a
    # card each.
    'Q8(ii)': {'split': [
        {'stem': _LICL, 'question': 'each chloride ion.', 'rows': [('pt', 0, 3)]},
        {'stem': [], 'question': 'Give one property common to ionic compounds.',
         'rows': [('any', [[1, 2]], 1, [6], {'sep': ','})]}],
        'picture': False, 'topic': P + '8-1'},

    # ---------------------------------------------------------------- Q9 --
    # A card per ask: the explanation ("2×6", two wordings, "or" between them: each a route); (i) and (ii), priced
    # together ("9": "first correct...6, second correct...3"), one card on the 9; the two asks after them ("6", "6").
    # Figure 17 draws the ribbon in the solution; the ask names it.
    'Q9(a)': {'split': [
        {'question': 'In terms of electrons, explain why oxidation and reduction always occur together.',
         'rows': [('pt', 0, 6, {'route': 'A'}), ('pt', 1, 6, {'route': 'A'}),
                  ('pt', 3, 6, {'route': 'B'}), ('pt', 4, 6, {'route': 'B', 'note': 0})]},
        {'stem': _MG, 'question': 'State which species is (i) oxidised, (ii) reduced.',
         'rows': [('any', [5, 6], 2, [6, 3])],
         'note': 'The scheme prices the two together, "first correct...6, second correct...3", and adds "[allow marks for '
                 'reversed if consistent with (a) above]".'},
        {'stem': _MG, 'question': 'Would copper metal react if placed in a solution of magnesium ions (Mg2+)?',
         'rows': [('pt', 8, 6)]},
        {'stem': _MG, 'question': 'Which metal, magnesium or copper, is more easily oxidised?', 'rows': [('pt', 9, 6)]}],
        'picture': False, 'topic': P + '8-3'},
    # A card per ask: the definition ("2×3"), the two acids ("9, 3", "first correct 9, second correct 3"), and two asks
    # each with the reason that points back at it ("3", "3"; "3", "6").
    'Q9(b)': {'split': [
        {'question': 'Define an acid in terms of the Brønsted-Lowry theory.',
         'rows': [('pt', 0, 3), ('pt', 1, 3, {'note': 0})]},
        {'question': 'Identify two acids in the following reaction. HCl + H2O ⇌ H3O+ + Cl–',
         'rows': [('any', [2, 3], 2, [9, 3])],
         'note': 'The scheme prices the two acids "first correct 9, second correct 3", and adds "[if consistent with '
                 'incorrect definition of acid above, two bases …6, one base …3]".'},
        {'stem': ['On the label of a bottle of Irish mineral water is stated ‘pH = 7.2 at source’.'],
         'question': 'Is this water source acidic or basic? Give a reason for your answer.',
         'rows': [('pt', 5, 3), ('pt', 6, 3)]},
        {'question': 'Will the addition of carbon dioxide gas increase or decrease the pH of the water? Give a reason for '
                     'your answer.',
         'rows': [('pt', 7, 3), ('pt', 8, 6)]}],
        'picture': False, 'topic': P + '8-2'},

    # ---------------------------------------------------------------- Q10 --
    # Each apparatus is named ("3") and drawn ("3"), "2×3" with the cell "3, 3": the name a row, the scheme's drawing
    # shown.
    'Q10(a)(i)': {'rows': [('pt', 0, 3), ('ask', 3, {'note': 'The scheme prices the drawing "3" and draws the '
                                                             'apparatus, shown below.'})],
                  'solution': {'page': 21, 'rect': (428, 175, 475, 420),
                               'alt': 'The marking scheme\'s drawing of a pipette: a long thin upright glass tube with '
                                      'a bulb part-way down and a narrow tip at its foot.'},
                  'picture': False},
    'Q10(a)(ii)': {'rows': [('pt', 0, 3), ('ask', 3, {'note': 'The scheme prices the drawing "3" and draws the '
                                                              'apparatus, shown below.'})],
                   'solution': {'page': 21, 'rect': (308, 288, 392, 644),
                                'alt': 'The marking scheme\'s drawing of a burette: a long upright glass tube marked with '
                                       'a scale along its length, a tap near its foot and a narrow tip below the tap.'},
                   'picture': False},
    # The procedure ("6, 2×3", "first correct …6, second two correct …2×3") and the precautions ("9, 3", one list,
    # "first correct ...9, second correct ...3"), a card each.
    'Q10(c)': {'split': [
        {'question': 'Describe how the volume of hydrochloric acid required for neutralisation was found.',
         'rows': [('any', [0, 1, 2, 3, 4], 3, [6, 3, 3])],
         'note': 'The scheme prices the steps "first correct …6, second two correct …2×3".'},
        {'question': 'State two precautions that should be taken to ensure an accurate result.',
         'rows': [('any', [[6, 7]], 2, [9, 3], {'sep': ','})],
         'note': 'The scheme prices the precautions "first correct ...9, second correct ...3".'}]},
    # Line 0 is the scheme's completed equation; the two products are priced "first correct ...6, second correct ...3".
    'Q10(d)': {'rows': [('any', [1, 2], 2, [6, 3])],
               'note': 'The scheme completes the equation, HCl + KOH → KCl + H2O, and prices the two products "first '
                       'correct ...6, second correct ...3".',
               'picture': False},
    # The formula is two stacked fractions the text layer flattens (line 1, "1 2", is their subscripts): the working
    # is shown.
    'Q10(e)': {'rows': [('pt', 0, 3, {'note': 'The scheme\'s formula is set as fractions, shown below.'}), ('pt', 2, 3),
                        ('pt', 3, 3, {'note': 0})],
               'solution': {'page': 22, 'rect': (45, 337, 200, 387),
                            'alt': 'The marking scheme\'s working: V1M1/n1 = V2M2/n2, …3; (18.6 × 0.15)/1 = (20 × '
                                   'M2)/1, …3.'}},
    'Q10(f)': {'rows': [('any', [0], 1, [6], {'sep': ','})]},

    # ---------------------------------------------------------------- Q11 --
    # Q11's own asks, printed before its romans, a card each, each with its own tariff. The scheme prints the tariff
    # "9, 3" beside the two alkanes (the paper's (12)) and closes their list "first correct ...6, second correct ...3":
    # the card takes the tariff, said on it. Figure 18 is a photograph of the digesters.
    'Q11': {'split': [
        {'stem': [_BIO], 'question': 'Why is methane classified as a hydrocarbon?', 'rows': [('pt', 0, 6)]},
        {'stem': [_BIO], 'question': 'Give one other major source of methane gas.',
         'rows': [('any', [1], 1, [6], {'sep': ','})]},
        {'stem': ['Methane is the first member of the homologous series of alkanes.'],
         'question': 'Explain the underlined term.', 'rows': [('any', [[2, 3]], 2, [3, 3], {'sep': ','})],
         'note': 'The scheme prices "any two... 2×3".', 'qfigure': _Q11},
        {'question': 'Give the names of two other members of the alkane homologous series.',
         'rows': [('any', [5], 2, [9, 3], {'sep': ','})],
         'note': 'The scheme prints the tariff 9, 3 beside this question, as the paper\'s (12) gives it, and closes its '
                 'list "first correct ...6, second correct ...3".'},
        {'question': 'What is the structural difference between the members of the alkane homologous series and the '
                     'members of the alkene homologous series?',
         'rows': [('pt', [7, 8], 6)]},
        {'stem': ['Benzene (C6H6) is another hydrocarbon.'],
         'question': 'Why is benzene not classified as an alkane nor an alkene?', 'rows': [('pt', [9, 10], 6)]},
        {'stem': [_CH4],
         'question': 'How does the information given above indicate that burning methane releases heat energy?',
         'rows': [('pt', 11, 6)], 'topic': P + '8-5'},
        {'question': 'What term is used to describe reactions that release heat energy?', 'rows': [('pt', 12, 6)],
         'topic': P + '8-5'}],
        'picture': False, 'topic': P + '8-4'},
    'Q11(i)': {'stem': [_CH4, 'Calculate'], 'picture': False, 'topic': P + '8-5'},
    'Q11(ii)': {'stem': [_CH4, 'Calculate'], 'picture': False, 'topic': P + '8-5'},

    # ---------------------------------------------------------------- Q12 --
    # The properties ("9, 3", one list; the scheme closes it "first correct ...6, second correct ...3", the paper gives
    # the two asks (18)) and the reason ("6"), a card each. Figure 19 is a photograph of the station.
    'Q12(a)': {'split': [
        {'stem': [_ISS, _LIOH], 'question': 'Give two physical properties of carbon dioxide gas.',
         'rows': [('any', [0], 2, [9, 3], {'sep': ','})],
         'note': 'The scheme prints the tariff 9, 3 beside this question, as the paper\'s (18) for this ask and the next '
                 'gives it, closes its list "first correct ...6, second correct ...3", and adds "[allow chemical '
                 'properties ....2×3]".'},
        {'stem': [_ISS], 'question': 'Why must carbon dioxide gas be removed from the atmosphere inside the ISS?',
         'rows': [('pt', 2, 6)]}],
        'picture': False, 'topic': P + '8-5'},
    # The relative atomic masses are printed after (ii); (i) needs them too.
    'Q12(a)(i)': {'stem': [_ISS, _LIOH, _MASSES, _96G], 'picture': False, 'topic': P + '8-5'},
    'Q12(a)(ii)': {'stem': [_ISS, _LIOH, _96G], 'picture': False, 'topic': P + '8-5'},
    # (i) and (ii) are printed inside one sentence the census holds whole, each priced "6": a card each at its roman,
    # Figure 20 shown. The four asks after them, each with its own tariff ("6", "6", "3", "6"), are the letter's own.
    'Q12(b)(i)': {'split': [
        {'stem': [_SO2], 'question': 'Name the (i) solid A,', 'rows': [('pt', 0, 6)], 'roman': 'i',
         'qfigure': _asking(_F20, 'A')}],
        'picture': False, 'topic': P + '8-5'},
    'Q12(b)(ii)': {'split': [
        {'stem': [_SO2, 'Name the'], 'question': 'liquid B.', 'rows': [('pt', 0, 6)], 'roman': 'ii',
         'qfigure': _asking(_F20, 'B')},
        {'stem': [_SO2], 'question': 'Why is the gas collected by the upward displacement of air?',
         'rows': [('pt', 1, 6)], 'at': 'Q12(b)'},
        {'stem': [_SO2], 'question': 'What would happen to moist blue litmus paper in the presence of sulfur dioxide gas?',
         'rows': [('pt', 2, 6)], 'at': 'Q12(b)'},
        {'question': 'Give one industrial use for sulfur dioxide gas.', 'rows': [('any', [3], 1, [3], {'sep': ','})],
         'at': 'Q12(b)'},
        {'stem': [_SO2], 'question': 'Why should this preparation only be carried out in a fume cupboard?',
         'rows': [('any', [4], 1, [6], {'sep': ','})], 'at': 'Q12(b)'}],
        'picture': False, 'topic': P + '8-5'},
    # The matching ("3×6, 3×2": "first three correct ...3×6, second three correct... 3×2", six of the seven priced) and
    # the methane molecule ("9", the scheme's three drawings shown; line 9 is the "/ /" between them), a card each.
    'Q12(c)': {'split': [
        {'stem': ['Consider the descriptions in the table below.'],
         'question': 'In your answerbook match each term below with its corresponding description (A to G). proton '
                     'tetrahedral lone pair covalent molecule electron hydrogen bonding',
         'rows': [('any', [0, 1, 2, 3, 4, 5, 6], 6, [6, 6, 6, 2, 2, 2])],
         'note': 'The scheme prices the matching "first three correct ...3×6, second three correct... 3×2": six of the '
                 'seven matches are marked.',
         'qfigure': _T12C},
        {'question': 'Sketch a diagram to show the arrangement of atoms in a molecule of methane (CH4).',
         'rows': [('crit', 8, 9, {'note': 0})],
         'solution': {'page': 25, 'rect': (65, 515, 545, 668),
                      'alt': 'The marking scheme\'s three drawings of methane, "/" between them: a ball-and-stick model '
                             'with a dark central ball and four white balls around it; a structural formula with C '
                             'joined to four H atoms spread around it; and a diagram of a C circle overlapping four H '
                             'circles, a pair of electrons in each overlap.'}}],
        'picture': False, 'topic': P + '8-1'},
}

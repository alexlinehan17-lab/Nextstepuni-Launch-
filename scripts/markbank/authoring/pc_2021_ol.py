"""Physics and Chemistry 2021 Ordinary Level: the units the scheme's cells do not settle on their own.

Read against the scheme (2021-ol.pdf, 32 pages, marking pages 6 to 29, the older layout: the question reprinted in
bold with its tariff at the right margin, each answer line priced at its end "…3") and the paper (12 pages), each
region rendered and looked at on 10 December 2026. Every row is a line, or a piece of a line, the scheme prints;
every mark is the scheme's cell.

Where the scheme rewords an ask ("How would you detect a magnetic field?" for the paper's "Give one way to detect a
magnetic field."), the ask is lifted from the paper with 'question'. "Explain the underlined term(s)" asks show the
paper's sentence, its underline lost in the text, as a crop.

Reader pass 3 (10 Dec 2026): the reader reads Q2(b)'s closing over (iii)-(v), Q6(b)'s "….3", files the (i)-(ii) joint at
(i) with the letter's own asks apart, and reads Q7(c)'s tariff; the check reads every mark the paper prints, so no
TOTALS. Parts holding several asks each priced with its own tariff are one card per ask (ruling of 10 Dec 2026).

11 Dec 2026: the rest of those parts are split, a card per ask (Q2(a), Q2(c), Q3(d), Q6(a)(ii), Q6(c), Q11(c), Q12(b),
Q12(c)); Q8(c) and Q9(c), whose romans the scheme reprints without numbers, a card per roman ('roman'). Romans printed
inline in one sentence ("Give the S.I. unit of (i) mass, (ii) weight.") stay one card. An ask that only explains the
one before it ("Give a reason for your answer.", Q6(d), Q11(d)) stays on that ask's card (the reader, ruling of 11 Dec).
"""
P = 'physics-and-chemistry-'

# Figure 7, the pin before the concave mirror (paper p3), opened and looked at.
_FIG7 = {'page': 3, 'rect': (385, 632, 565, 730),
         'alt': 'Figure 7: a pin drawn as a short upright line with a dot at its head, standing on the principal axis in '
                'front of a concave mirror on the right. From the head of the pin one ray travels parallel to the axis '
                'and another slopes down to cross the axis at the point marked F.',
         'labels': [('F', 'the point marked on the principal axis between the pin and the mirror', True)]}

# Q6(a)'s statements above its romans (paper p5).
_Q6A = ['Figure 11 shows two shopping trolleys each of mass 30 kg on a smooth horizontal floor.',
        'Trolley A moving at 2.5 m s–1 collides with trolley B which is at rest.',
        'After the collision both trolleys move together in the same direction.']
# Question 8's instruction, above its letters (paper p8).
_Q8 = ['Refer to page 79 of the Formula and Tables booklet when answering this question.']
# Q12(c)'s passage and equation (paper pp10-11).
_Q12C = ['Figure 21 shows an example of skywriting which was first used as an advertising medium in the early twentieth '
         'century and is still occasionally used. One way of making the white ‘smoke’ in the sky is to release TiCl4 '
         'vapour into a plane’s exhaust stream as it manoeuvres to spell out a message.',
         'The TiCl4 reacts with water vapour in the exhaust gases according to the following balanced equation '
         'producing particles of solid TiO2 which form temporary, visible, white trails in the sky. TiCl4 (g) + 2H2O '
         '(g) 4HCl (g) + TiO2 (s)']

LEDGER = {
    # ---------------------------------------------------------------- Q1 --
    'Q1(b)': {'topic': P + '0-2'},
    'Q1(c)': {'topic': P + '0-0'},
    'Q1(d)': {'topic': P + '0-8'},
    # The scheme rewords the ask ("Copy the diagram to show the path of the wavefronts ..."); Figure 2 is one of four
    # figures down the page's right side, so it is shown as a crop.
    'Q1(i)': {'question': 'Figure 2 shows a set of wavefronts approaching a narrow opening. Copy the diagram and show '
                          'the wavefronts after passing through the opening.',
              'rows': [('crit', 0, 6, {'note': 0})],
              'picture': False,
              'qfigure': {'page': 2, 'rect': (445, 368, 552, 488),
                          'alt': 'Figure 2: five parallel vertical lines, the wavefronts, with an arrow above them '
                                 'pointing right towards a barrier drawn as two grey blocks one above the other with '
                                 'a narrow gap between them.'},
              'solution': {'page': 7, 'rect': (335, 95, 495, 215),
                           'alt': 'The marking scheme\'s Figure 2 completed: the same straight wavefronts and barrier, '
                                  'and beyond the gap four curved wavefronts spreading out in arcs centred on the '
                                  'opening.'},
              'topic': P + '3-1'},
    # The scheme prints the ask's tariff "6" and no mark at the end of its one line of accepted answers.
    'Q1(j)': {'rows': [('pt', 0, 6, {'note': 'The scheme prints the tariff 6 beside this question and no mark at the '
                                             'end of its line of accepted answers.'})],
              'topic': P + '5-2'},
    # The scheme rewords the ask ("How would you detect a magnetic field?").
    'Q1(k)': {'question': 'Give one way to detect a magnetic field.', 'topic': P + '6-14'},
    'Q1(m)': {'topic': P + '6-12'},
    # (Visual review, 11 Dec: complete in words and pointing at nothing printed: no page picture.)
    'Q1(e)': {'picture': False},
    # The answer is a drawing: the scheme's two criteria, and its diagram.
    # (Visual review, 11 Dec: complete in words and pointing at nothing printed: no page picture.)
    'Q1(n)': {'rows': [('crit', 0, 3), ('crit', 1, 3)], 'picture': False,
              'solution': {'page': 7, 'rect': (382, 418, 486, 572),
                           'alt': 'The marking scheme\'s diagram: two upright parallel plates, the left marked + all '
                                  'along it and the right marked –, joined by evenly spaced horizontal parallel lines, '
                                  'each with an arrowhead pointing from the + plate towards the – plate.'}},
    'Q1(p)': {'topic': P + '6-12'},
    # The scheme rewords the ask ("... which exists as electromagnetic radiation").
    'Q1(q)': {'question': 'Name the type of nuclear radiation which is a form of electromagnetic radiation.',
              'topic': P + '7-6'},

    # ---------------------------------------------------------------- Q2 --
    # Two asks (scheme p8): the law, "4, 2" (its three forms side by side, "//" between them: a route each, the second
    # line's half 2), and the units, "(i) … 6" and "(ii) … 6", printed inline in one sentence: their card holds both
    # ((ii)'s line is its own unit's, merged into the letter).
    'Q2(a)': {'split': [
        {'question': 'State the law of conservation of energy.',
         'rows': [('pt', 0, 4, {'piece': 1, 'route': 'A'}), ('pt', 1, 2, {'piece': 1, 'route': 'A'}),
                  ('pt', 0, 4, {'piece': 2, 'route': 'B'}), ('pt', 1, 2, {'piece': 2, 'route': 'B'}),
                  ('pt', 0, 4, {'piece': 3, 'route': 'C'}), ('pt', 1, 2, {'piece': 3, 'route': 'C'})]},
        # (i) and (ii), printed inside one sentence, each "6": a card per roman (ruling of 11 Dec (2)).
        {'question': 'Give the S.I. unit of (i) mass,', 'rows': [('pt', 2, 6)], 'roman': 'i'},
        {'stem': ['Give the S.I. unit of'], 'question': 'weight.',
         'rows': [('pt', 0, 6, {'unit': 'Q2(a)(ii)', 'note': 0})], 'roman': 'ii'}]},
    # (Visual review, 11 Dec: complete in words and pointing at nothing printed: no page picture.)
    'Q2(b)(i)': {'topic': P + '0-4', 'picture': False},
    # Line 1's "….3" (an ellipsis and a stop) is its cell, set at the margin and read as part of the line.
    'Q2(b)(ii)': {'rows': [('pt', 0, 3), ('pt', 1, 3, {'piece': 1, 'sep': '….'}), ('pt', 2, 3, {'note': 0})],
                  'topic': P + '0-9', 'picture': False},
    # Two asks (scheme pp8-9): the experiment, "2×3, 6, 3", and the precaution, "6". Three methods side by side, "//"
    # between them: the arrangement ("any two…2×3") is a route per method, each its own items as the scheme lists
    # them, with its procedure ("any one…6"); the measurements ("any one…3") print the pendulum's formulas as
    # fractions the text layer garbles, so the heading is the row and the lines are shown. The precaution is any one
    # of the scheme's four entries ("any one…6"), asked of the experiment above it (its stem). No figure is printed.
    'Q2(c)': {'split': [
        {'question': 'Describe, with the aid of a labelled diagram, an experiment to measure the acceleration due to '
                     'gravity, g.',
         # (Six-row cap, 11 Dec: laid out as the scheme prices it, one row per priced part. The apparatus, "any
         # two…2×3" from one method's items, is a route per method; the procedure, "any one…6", is one menu of the
         # three methods' lines, each line whole; the measurements "any one…3". Five rows, nothing divided or left out.)
         'rows': [('any', [1], 2, [3, 3], {'sep': ',', 'route': 'A'}),
                  ('any', [2], 2, [3, 3], {'sep': ',', 'route': 'B'}),
                  ('any', [3], 2, [3, 3], {'sep': ',', 'route': 'C'}),
                  ('any', [6, 7, 8], 1, [6], {'sep': '§'}),
                  ('crit', 10, 3, {'note': 'The scheme accepts any one of its two ways of finding g from the '
                                           'measurements, shown below: one for the pendulum, one for free fall.'})],
         'note': 'The scheme prices the apparatus "any two…2×3" from one method (a row per method), the procedure '
                 '"any one…6" and the measurements "any one…3". With no diagram it allows 3 marks at most for the '
                 'apparatus.',
         'solution': {'page': 9, 'rect': (45, 124, 545, 232),
                      'alt': 'The marking scheme\'s Measurements / Data handing. Pendulum: find g from formula '
                             'T = 2π√(l/g) or T² = 4π²l/g, or graph of T versus √l or T² versus l and find g from '
                             'slope of graph //. Free fall apparatus or freely falling object: find g using formula '
                             's = ½gt² or graph s versus t² and find g from slope of graph. Any one …3.'}},
        {'stem': ['Describe, with the aid of a labelled diagram, an experiment to measure the acceleration due to '
                  'gravity, g.'],
         'question': 'Give one precaution to ensure an accurate result.',
         'rows': [('any', [[16, 17], [18, 19], [20, 21], 22], 1, [6])],
         'note': 'The scheme accepts "average time for several falls" as the precaution for 3 marks.'}],
              'picture': False, 'topic': P + '0-4'},

    # ---------------------------------------------------------------- Q3 --
    # Two asks (scheme p10): the drawing, "3, 6, 3" ("copy diagram …3, first ray drawn correctly …6, second ray drawn
    # correctly …3" under the two rays), and the pin's position, "6". Figure 7 is one of three figures on the page, so
    # it is shown as a crop on both (the second asks "in terms of F", marked on it).
    'Q3(d)': {'split': [
        {'stem': ['Figure 7 shows a pin placed in front of a concave mirror.'],
         'question': 'Copy and complete the diagram to show the paths of the reflected rays converging at the head of '
                     'the pin’s image.',
         'rows': [('crit', 2, 3, {'piece': 1, 'sep': '…'}), ('any', [0, 1], 2, [6, 3])],
         'note': 'The scheme prices the drawing "copy diagram …3, first ray drawn correctly …6, second ray drawn '
                 'correctly …3".',
         'qfigure': _FIG7,
         'solution': {'page': 10, 'rect': (262, 492, 545, 582),
                      'alt': 'The marking scheme\'s completed figure: the ray from the head of the pin parallel to the '
                             'axis reflects back through F, and the ray through F reflects back parallel to the axis; '
                             'the two reflected rays, with arrowheads, cross below the axis at a dot, the head of the '
                             'image, joined to the axis by a short vertical line.'}},
        {'stem': ['Figure 7 shows a pin placed in front of a concave mirror.'],
         'question': 'Where, in terms of F, must the pin be placed to produce a magnified upright image in the concave '
                     'mirror?',
         'rows': [('pt', 3, 6)],
         'qfigure': _FIG7}],
              'picture': False, 'topic': P + '5-1'},

    # the unit of current ("6") and the two requirements ("2×6"): a card per ask, cut by the reader.
    'Q5(a)': {'split': 'asks'},
    # the liquid and its suitability, the graph and the reading: a card per ask, cut by the reader.
    'Q4(b)': {'split': 'asks'},
    # two assumptions, Brownian motion, the dented ball and the heated ball: a card per ask, cut by the reader.
    # (Visual review, 11 Dec: all but the third, the pressure inside the ball, carry no page picture.)
    'Q4(a)': {'split': 'asks', 'groups': [{'picture': False}, {'picture': False}, {}, {'picture': False}]},
    # the distance ("6") and the difference between the images ("6"): a card per ask, cut by the reader.
    'Q3(c)': {'split': 'asks'},
    # ---------------------------------------------------------------- Q5 --
    # The graph ("5×3", the scheme's graph shown) and the reading from it ("6"), a card each.
    'Q5(b)': {'split': 'asks', 'groups': [{'solution': {'page': 13, 'rect': (100, 360, 470, 542),
                           'alt': 'The marking scheme\'s graph of current, 0 to 6, against time, 0 to 12: five points '
                                  'at (1, 6), (2, 3), (3, 2), (4, 1.5) and (12, 0.5) joined by a smooth curve that '
                                  'falls steeply at first and then levels off.'}}, {}]},
    # The lead-in of (i) and (ii) ("What is the value of the single resistor ... in") is theirs, not (iii)'s or (iv)'s.
    'Q5(c)(iii)': {'stem': ['Figure 10 shows two circuits, X and Y. Each circuit has two 5 Ω resistors connected to '
                            'a 9 V battery.']},
    'Q5(c)(iv)': {'stem': ['Figure 10 shows two circuits, X and Y. Each circuit has two 5 Ω resistors connected to '
                           'a 9 V battery.']},

    # ---------------------------------------------------------------- Q6 --
    # (ii) and the groceries ask the paper prints after it, before the letter's (24), each "3×3" (scheme p15): a card
    # each. "*penalise once only" (line 6) holds for the unit deduction of both. (ii) completes the lead-in
    # "Calculate"; the groceries ask works from the momentum of part (i), whose words lead it in.
    'Q6(a)(ii)': {'split': [
        {'stem': _Q6A + ['Calculate'],
         'question': 'the velocity of the trolleys moving together after the collision.',
         'rows': [('pt', 0, 3), ('pt', 1, 3), ('pt', 2, 3, {'note': 0})],
         'note': 'The scheme deducts the mark for a missing or incorrect unit once only across this answer and the '
                 'groceries answer after it ("*penalise once only").'},
        {'stem': _Q6A + ['Calculate (i) the initial momentum of trolley A'],
         'question': 'If trolley A was loaded with groceries giving it a total mass of 45 kg, what velocity would give '
                     'it the same initial momentum as in part (i)?',
         'rows': [('pt', 3, 3), ('pt', 4, 3), ('pt', 5, 3, {'note': 1})],
         'note': 'The scheme deducts the mark for a missing or incorrect unit once only across this answer and the '
                 'answer to part (ii) ("*penalise once only").'}]},
    # The underlined terms ("4×3": radioactive 3 + 3; half-life 3 + 3, or "ln2/λ" for 6, "or" between them) and the
    # fraction remaining ("2×3"), a card each. Each answer is given with the term its heading names. The composition of
    # the particles is the reader's (i)-(ii) joint card, the deflection its card of (ii)'s own.
    'Q6(b)': {'split': [
        {'stem': ['Uranium has several isotopes, all of which are radioactive, and each isotope has a unique half-life.'],
         'question': 'Explain the underlined terms.',
         'rows': [('pt', [0, 1], 3), ('pt', 2, 3), ('pt', [3, 4], 3, {'route': 'A'}), ('pt', 5, 3, {'route': 'A'}),
                  ('pt', 7, 6, {'route': 'B'})],
         'qfigure': {'page': 5, 'rect': (60, 497, 545, 529),
                     'alt': 'The paper\'s sentence for Q6(b): Uranium has several isotopes, all of which are '
                            'radioactive, and each isotope has a unique half-life. The words radioactive and half-life '
                            'are underlined.'}},
        {'stem': ['Uranium–234 has a half-life of 0.25 million years and it decays to thorium–230 by emitting an '
                  'alpha-particle.'],
         'question': 'What fraction of a given sample of uranium–234 would remain after 0.75 million years?',
         'rows': [('pt', 8, 3), ('pt', 9, 3)]}],
              'topic': P + '7-6'},
    # Four asks (scheme p17), the paper's (12) after the first and (21) after the last: the drawing, "3,6,3"
    # ("[Diagram copied 3, first correct 6, second correct 3]", the two labels the scheme's figure shows, lines 0 and 1;
    # the copy is the reprint's own words "Copy the diagram"), the underlined term "6", a source "3" and the two
    # measurements "2×6". Only the drawing needs Figure 12; the underline is lost in the text, so its sentence is shown.
    'Q6(c)': {'split': [
        {'stem': ['Figure 12 shows a waveform.'],
         'question': 'Copy the diagram and clearly show (i) the amplitude, (ii) the wavelength, of the waveform.',
         'rows': [('rp', 1, 3, {'piece': 1, 'sep': ' and clearly show',
                                'note': 'The scheme prices the drawing "[Diagram copied 3, first correct 6, second '
                                        'correct 3]".'}),
                  ('any', [0, 1], 2, [6, 3])],
         'solution': {'page': 17, 'rect': (160, 255, 505, 392),
                      'alt': 'The marking scheme\'s figure completed: a wave drawn as a smooth curve about a dotted '
                             'horizontal centre line, a double-headed arrow labelled wavelength from one crest to the '
                             'next, and a double-headed arrow labelled amplitude from the centre line down to a '
                             'trough.'}},
        {'stem': ['The wavelength of monochromatic light can be found using a pair of narrow slits.'],
         'question': 'Explain the underlined term.',
         'rows': [('pt', 2, 6)],
         'picture': False,
         'qfigure': {'page': 6, 'rect': (60, 222, 545, 241),
                     'alt': 'The paper\'s sentence for Q6(c): The wavelength of monochromatic light can be found using '
                            'a pair of narrow slits. The word monochromatic is underlined.'}},
        {'stem': ['The wavelength of monochromatic light can be found using a pair of narrow slits.'],
         'question': 'Give an example of a monochromatic light source.',
         'rows': [('pt', 3, 3)],
         'picture': False},
        {'stem': ['The wavelength of monochromatic light can be found using a pair of narrow slits.'],
         'question': 'State two measurements which are recorded during an experiment to find the wavelength of '
                     'monochromatic light with the pair of narrow slits.',
         'rows': [('pt', 4, 6), ('pt', 5, 6)],
         'picture': False}]},
    # (Visual review, 11 Dec: the first card, what electromagnetic induction is, carries no page picture.)
    'Q6(d)': {'topic': P + '6-16', 'groups': [{'picture': False}, {}, {}, {}, {}]},

    # ---------------------------------------------------------------- Q7 --
    'Q7(b)': {'topic': P + '8-0'},
    # (Visual review, 11 Dec: complete in words and pointing at nothing printed: no page picture.)
    'Q7(d)': {'topic': P + '8-0', 'picture': False},
    'Q7(g)': {'qfigure': {'page': 7, 'rect': (60, 305, 500, 352),
                          'alt': 'The paper\'s sentence for Q7(g), with the word isotopes underlined.'}},
    'Q7(h)': {'topic': P + '8-1'},
    # The equation's arrow is not in the paper's text layer: the ask is lifted to its colon and the equation shown.
    # The completed equation (line 0) is priced "formulae …4", "balanced …2".
    'Q7(m)': {'question': 'Hydrochloric acid reacts with magnesium metal to form a salt and hydrogen gas. Copy, '
                          'complete and balance the following equation:',
              'rows': [('pt', 0, 4, {'note': 'The scheme gives these marks for "formulae".'}),
                       ('crit', 2, 2, {'note': 0})],
              'picture': False,
              'qfigure': {'page': 7, 'rect': (95, 566, 285, 584),
                          'alt': 'The paper\'s equation: HCl + Mg, an arrow, MgCl2 + a blank line to fill in.'}},

    # ---------------------------------------------------------------- Q8 --
    'Q8(b)(i)': {'qfigure': {'page': 8, 'rect': (60, 128, 480, 150),
                             'alt': 'The paper\'s sentence for Q8(b): Ions of sodium are present in NaHCO3, a compound '
                                    'found in bread soda. The words Ions and compound are underlined.'}},
    # The paper's (i)-(iii), which the scheme reprints without their numbers and in its own words (scheme p21): "6",
    # "6", "2×3", a card each at its roman. The properties are any two of the scheme's list ("any two…. 2×3"); (iii)
    # asks of "this type of bonding", named in (i): (i)'s words lead it in.
    'Q8(c)': {'split': [
        {'roman': 'i', 'stem': _Q8 + ['Figure 18 represents the structure of sodium metal.'],
         'question': 'What type of bonding is present in sodium metal?', 'rows': [('pt', 0, 6)]},
        {'roman': 'ii', 'stem': _Q8 + ['Figure 18 represents the structure of sodium metal.'],
         'question': 'Which type of subatomic particle moves freely throughout the structure?', 'rows': [('pt', 1, 6)]},
        {'roman': 'iii', 'stem': _Q8 + ['Figure 18 represents the structure of sodium metal.',
                                        'What type of bonding is present in sodium metal?'],
         'question': 'Give two properties characteristic of substances with this type of bonding.',
         'rows': [('any', [2, 3], 2, [3, 3], {'sep': '/'})]}],
              'topic': P + '8-1'},

    # ---------------------------------------------------------------- Q9 --
    # The letter's "Give the formula of:" leads (i) and (ii) only.
    'Q9(b)(iii)': {'stem': ['Many elements react with oxygen to form oxides and with hydrogen to form hydrides.',
                            'Magnesium is oxidised when it reacts with hydrogen to form MgH2.'],
                   'topic': P + '8-3'},
    'Q9(b)(iv)': {'stem': ['Many elements react with oxygen to form oxides and with hydrogen to form hydrides.',
                           'Sulfur is reduced when it reacts with hydrogen.'],
                  'topic': P + '8-3'},
    # The scheme rewords both asks and prints no romans; the paper's (i) "9" and (ii) "6" (scheme p22), a card each at
    # its roman. No figure is printed.
    'Q9(c)': {'split': [
        {'roman': 'i', 'stem': ['Metals corrode when they are oxidised by chemicals in the environment.'],
         'question': 'List the metals iron, magnesium and silver in order of reactivity starting with the metal most '
                     'easily oxidised.',
         'rows': [('pt', 0, 9, {'note': 0})]},
        {'roman': 'ii', 'stem': ['Metals corrode when they are oxidised by chemicals in the environment.'],
         'question': 'Suggest a way, that does not involve a chemical reaction, of preventing corrosion of a metal.',
         'rows': [('pt', 1, 6, {'note': 1})]}],
              'picture': False, 'topic': P + '8-3'},

    # ---------------------------------------------------------------- Q10 --
    'Q10(b)(i)': {'qfigure': {'page': 9, 'rect': (60, 170, 460, 233),
                              'alt': 'The paper\'s sentence for Q10(b), with the words standard solution underlined.'}},
    'Q10(b)(ii)': {'picture': False,
                   'qfigure': {'page': 9, 'rect': (440, 55, 545, 386),
                               'alt': 'Figure 19: two pieces of glassware standing side by side. X, on the left, a '
                                      'long graduated glass tube with a tap near its narrow lower end; Y, on the right, '
                                      'a long thin glass tube with a bulb part-way down and a mark on its upper stem.',
                               'labels': [('X', 'the long graduated tube with a tap near its lower end, on the left',
                                           True),
                                          ('Y', 'the long thin tube with a bulb part-way down, on the right', True)]}},
    # The scheme adds "for use in".
    'Q10(b)(iv)': {'question': 'Suggest a suitable acid-base indicator for this titration.'},
    # Two routes, "or" between them, each "3×3". The first route's formula is a stacked fraction the text layer
    # reads as "(V₁M ₁)/n ⁼ (V₂ M ₂)/n" over "1 2": its substituted form is the row, at the formula's 3 and the
    # substitution's 3, and the working is shown.
    'Q10(c)(iii)': {'rows': [('pt', 2, 6, {'route': 'A',
                                           'note': 'The scheme gives 3 marks for the formula, shown below, and 3 for '
                                                   'these values substituted into it.'}),
                             ('pt', 3, 3, {'route': 'A', 'note': 0}),
                             ('pt', 5, 3, {'route': 'B'}), ('pt', 6, 3, {'route': 'B'}), ('pt', 7, 3, {'route': 'B'})],
                    'solution': {'page': 24, 'rect': (45, 140, 545, 330),
                                 'alt': 'The marking scheme\'s two methods. First: V1M1/n1 = V2M2/n2, …3; (23.6 × '
                                        '0.18)/1 = (25.0 × M2)/1, …3; (M2 =) 0.16992 – 0.17 (mole/l), …3; [correct '
                                        'formula, incorrect substitution …6 max]. Or: moles of HCl used = (23.6 × '
                                        '0.18)/1000, …3; (moles HCl used) = 0.00428, …3; 0.00428 moles of KOH in 25.0 '
                                        'cm3 ⇒ (0.00428 × 1000)/25.0 = 0.16992 (moles/L) [0.16992 – 0.17 M], …3.'}},

    # exothermic, its reason, the energy for 5 moles and saturated or not: a card per ask, cut by the reader.
    'Q11(d)': {'split': 'asks'},
    # the three series ("3×3") and their first members ("3×3"): a card per ask, cut by the reader.
    'Q11(b)': {'split': 'asks'},
    # the two elements ("2×3") and a source ("6"): a card per ask, cut by the reader.
    'Q11(a)': {'split': 'asks'},
    # ---------------------------------------------------------------- Q11 --
    # Three asks (scheme p25), a card each: the definition "6"; the structure "6", which the scheme draws ("Hs need
    # not be shown explicitly"), shown; the test "6, 2, 1", three points (the reagent, bringing them together, the
    # colour change over lines 5 and 6) closed by "first point …6, second correct…2, third correct…1".
    'Q11(c)': {'split': [
        {'question': 'What is an unsaturated hydrocarbon?', 'rows': [('pt', [0, 1], 6)]},
        {'question': 'Sketch the structural formula of propene.',
         'rows': [('ask', 6, {'note': 'The scheme draws the structure, shown below, and adds "Hs need not be shown '
                                      'explicitly".'})],
         'solution': {'page': 25, 'rect': (45, 395, 545, 485),
                      'alt': 'The marking scheme\'s structure of propene, drawn two ways with "or" between them: a '
                             'zigzag skeletal line ending in a double line; and every atom shown, a CH3 group bonded to '
                             'a carbon with one hydrogen, joined by a double bond to a CH2 group. Below: "Hs need not '
                             'be shown explicitly".'}},
        {'question': 'How could you verify that propene is an unsaturated hydrocarbon?',
         'rows': [('any', [3, 4, [5, 6]], 3, [6, 2, 1], {'sep': ';'})],
         'note': 'The scheme prices the test "first point …6, second correct…2, third correct…1".'}],
               'topic': P + '8-4'},

    # ---------------------------------------------------------------- Q12 --
    # The reader's joint card for (ii) and (iii) ("first correct…6, second correct …3"): the drying agent and the
    # method of collection.
    'Q12(a)': {'topic': P + '8-5'},
    # (ii) asks about "the test-tube labelled X": the joint carries the paper's Figure 20 (p10), looked at.
    'Q12(a)(ii)': {'qfigure': {'page': 10, 'rect': (333, 76, 548, 394),
                               'alt': 'Figure 20: a dropping funnel of dilute H2SO4 stands in the stopper of a test-tube '
                                      'holding Na2SO3 crystals, heated from below by a Bunsen burner. A delivery tube '
                                      'runs from it into a second test-tube, labelled X, holding concentrated H2SO4, and '
                                      'on into a third, upright test-tube, open at the top, with a strip of damp litmus '
                                      'paper inside and the word gas at its foot.',
                               'labels': [('X', 'the middle test-tube, holding concentrated H2SO4', True)]}},
    'Q12(a)(iv)': {'topic': P + '8-2'},
    # Three asks (scheme p28), a card each: the matching ("4×4, 3, 1, 1": seven terms, the first four correct 4 each,
    # then 3, 1, 1), before the paper's (21); the water molecule ("9", "v-shaped arrangement shown", the scheme's
    # model shown) and its polar bonds ("3"), before its (12). The scheme's completed table is not read as lines: the
    # matching's options are the paper's seven terms (reprint lines 7 and 8; "lone pairs" and "bond pairs" named by
    # their two words), and the table is shown. The paper's table of descriptions is shown as a crop.
    'Q12(b)': {'split': [
        {'stem': ['Consider the descriptions in the table relating to covalent bonding in chemical compounds.'],
         'question': 'In your answerbook match each term or formula below with its description (A, B, C, D, E, F or G) '
                     'in the table. BF3 electrons linear lone pairs NH3 bond pairs v-shaped',
         'rows': [('rpwords', [(7, 1), (7, 2), (7, 3), (7, 4, 5), (8, 1), (8, 2, 3), (8, 4)], 7,
                   [4, 4, 4, 4, 3, 1, 1])],
         'note': 'The scheme prices the matching "4×4, 3, 1, 1": the first four correct matches 4 marks each, then 3, 1 '
                 'and 1. Its completed table is shown below.',
         'qfigure': {'page': 10, 'rect': (110, 455, 430, 650),
                     'alt': 'The paper\'s table for Q12(b): seven descriptions lettered A to G. A, subatomic particles '
                            'which determine molecular shape; B, pairs of electrons not involved in bonding; C, shared '
                            'pairs of electrons; D, shape of a water (H2O) molecule; E, molecule with a pyramidal '
                            'shape; F, shape of a gaseous beryllium hydride (BeH2) molecule; G, molecule that has a '
                            'bond angle of 120°.'},
         'solution': {'page': 28, 'rect': (70, 327, 545, 440),
                      'alt': 'The marking scheme\'s completed matching, priced 4×4, 3, 1, 1, set out both ways: A '
                             'electrons, B lone pairs, C bond pairs, D v-shaped, E NH3, F linear, G BF3; and BF3 G, '
                             'electrons A, linear F, lone pairs B, NH3 E, bond pairs C, v-shaped D.'}},
        {'question': 'Sketch a diagram of the arrangement of atoms in one molecule of water.',
         'rows': [('crit', 0, 9)],
         'solution': {'page': 28, 'rect': (335, 466, 435, 548),
                      'alt': 'The marking scheme\'s model of a water molecule: a large dark sphere with two smaller '
                             'white spheres attached to its upper left and upper right, at an angle.'}},
        {'question': 'Why is the bonding in a water molecule described as polar covalent?', 'rows': [('pt', 1, 3)]}],
               'picture': False, 'topic': P + '8-1'},
    # The letter's own three asks, each "2×3" (scheme p29), before the paper's (18): a card each, the passage and
    # equation their stem. The data the paper prints at the foot of Q12(c) serve the mass of one mole of TiCl4 too (and
    # (i)-(iii) below). It is lifted with the "(15)" printed before it, which keeps its opening bracket (the lift
    # starts at a word).
    'Q12(c)': {'stem': _Q12C,
               'split': [
                   {'question': 'Name the two elements in the compound TiCl4.', 'rows': [('pt', 0, 3), ('pt', 1, 3)]},
                   # (Three forms side by side, "//" between them, each line's half "…3": a route each.)
                   {'question': 'What is meant by a mole of a substance?',
                    'rows': [('pt', 2, 3, {'piece': 1, 'route': 'A'}), ('pt', 3, 3, {'piece': 1, 'route': 'A'}),
                             ('pt', 2, 3, {'piece': 2, 'route': 'B'}), ('pt', 3, 3, {'piece': 2, 'route': 'B'}),
                             ('pt', 2, 3, {'piece': 3, 'route': 'C'}), ('pt', 3, 3, {'piece': 3, 'route': 'C'})]},
                   {'stem': _Q12C + ['(15) [H = 1; O = 16; Cl = 35.5; Ti = 48]'],
                    'question': 'What is the mass of one mole of TiCl4?', 'rows': [('pt', 4, 3), ('pt', 5, 3)]}]},
}

# (i) to (iii): the passage, the equation and the data, and the lead-in "When 19 g ... calculate" their words complete
# (the letter's own asks are not theirs).
_C = _Q12C + ['(15) [H = 1; O = 16; Cl = 35.5; Ti = 48]', 'When 19 g of TiCl4 reacted completely with water vapour, '
                                                          'calculate']
LEDGER['Q12(c)(i)'] = {'stem': _C}
LEDGER['Q12(c)(ii)'] = {'stem': _C}
# The data bracket (line 3) is the paper's, printed after (iii): in the stem above.
LEDGER['Q12(c)(iii)'] = {'stem': _C, 'rows': [('pt', 0, 3), ('pt', 1, 3), ('pt', 2, 3)]}

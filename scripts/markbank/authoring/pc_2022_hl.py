"""Physics and Chemistry 2022 Higher Level (June): the units the scheme's cells do not settle on their own.

Read against the scheme (2022-hl.pdf, LC023ALP000EV, 36 pages, marking pages 6 to 35) and the paper (12 pages),
each region rendered and looked at on 10 December 2026. Every row is a line, or a piece of a line, the scheme
prints; every mark is the scheme's cell. This is an older ("era A") scheme: the reprint is bold with the ask's
tariff at the right margin, and each answer line is priced at its end ("…3").

Reader pass 3 (10 Dec 2026): the census reads Q4 and Q5 as printed (paper.MISPRINTS), the reader cards Q1(b), Q7(d) and
Q7(o) at the letter (both romans answered under (ii)), reads the bracketed answers of Q6(b)(ii) and Q12(a)(iii),
"second correct….3" (Q5(a)), Q9(a)'s tariff and closing, and numbers Q6(d)'s (v) and (vi) as the paper does. Parts
holding several asks each priced with its own tariff are one card per ask (ruling of 10 Dec 2026).

Final review (11 Dec 2026): Q12(b) one card per ask; an ask that only points back ("Justify your selection.", "Explain
your reasoning.") stays on the card of the ask it explains (ruling of 11 Dec 2026): Q8(b)(v), Q12(d)(ii). Q5(d) stays
one card for the same reason.
"""
# The paper's own words, lifted for stems the reader carries wrongly.
CIRCUITS = ('Consider the circuits shown in Figure 6 and Figure 7 each of which contains twelve identical 14.4 Ω '
            'resistors, a 12.0 V battery and a switch that automatically opens the circuit 600 s after it is switched '
            'on. The total resistance of the connecting wires, battery and switch is negligible in each circuit.')
ZINC = ('When electromagnetic radiation of a certain frequency falls on a freshly sanded zinc plate placed on the cap '
        'of a negatively charged gold leaf electroscope, the leaves collapse.')
BREAD = ['Bread soda is a common household chemical. It is a white powder composed of the weak base NaHCO3 and small '
         'quantities of other non-basic chemicals.',
         'To determine the percentage of NaHCO3 in a bread soda sample, an aqueous solution of the bread soda was '
         'first prepared, and portions of this solution were titrated with a standard solution of sulfuric acid. The '
         'sulfuric acid was added to a number of 25.0 cm3 portions of the NaHCO3 solution in a conical flask to which '
         'a few drops of indicator had been added. On average, 16.5 cm3 of 0.05 M sulfuric acid solution were '
         'required for neutralisation.',
         'The balanced equation for the titration reaction is: H2SO4 + 2NaHCO3 → Na2SO4 + 2H2O + 2CO2']

# Figure 13, the apparatus X every part of Q9(b) names.
FIG13 = {'page': 9, 'rect': (430, 100, 530, 448),
         'alt': 'Figure 13: a long, narrow, upright glass tube marked with a graduated scale along most of its length, '
                'with a tap near its narrow lower end; the letter X is printed beside the upper part of the tube.',
         'labels': [('X', 'the long graduated tube with a tap near its lower end', True)]}

_INGENUITY = ('In April 2021 the tiny Mars helicopter Ingenuity, shown in Figure 1, became the first aircraft to make a '
              'powered controlled flight on a planet other than Earth. The mass of Ingenuity on Earth is 1.80 kg. The '
              'acceleration due to gravity on the surface of Mars is 3.72 m s–2.')

LEDGER = {
    # Q1(b): "What is (i) the mass, (ii) the weight, of Ingenuity on the surface of Mars?  2×3", both answers printed
    # under (ii), the mass's line first ("1.80 (kg) …3") then the weight's ("1.80 × 3.72 = ... (N) …3"): the "2×3"
    # lays one item on each roman, a card per roman (ruling of 11 Dec (2); reader pass 3 had made one card).
    'Q1(b)(ii)': {'split': [
        {'stem': [_INGENUITY], 'question': 'What is (i) the mass,', 'rows': [('pt', 0, 3)], 'roman': 'i'},
        {'stem': [_INGENUITY, 'What is'], 'question': 'the weight, of Ingenuity on the surface of Mars?',
         'rows': [('pt', 1, 3)], 'roman': 'ii'}]},
    # ---------------------------------------------------------------- Q1
    # "2×3, 6": two routes either side of "or", 3 + 3 or 6.
    'Q1(d)': {'rows': [('pt', 0, 3, {'route': 'A'}), ('pt', 1, 3, {'route': 'A'}),
                       ('pt', 3, 6, {'route': 'B', 'note': 0})]},
    'Q1(f)': {'topic': 'physics-and-chemistry-1-1'},     # temperature from a thermometric property
    # The scheme's "(i) What type of ..." is read as (h)(i), so the joint card had only the romans' words.
    'Q1(i)': {'words': 'What type of electromagnetic radiation can be detected (i) using a blackened thermometer bulb, '
                       '(ii) using fluorescent material?',
              'topic': 'physics-and-chemistry-5-9'},
    'Q1(j)': {'picture': False,
              'solution': {'page': 7, 'rect': (300, 272, 500, 395),
                           'alt': 'The marking scheme\'s ray diagram: a convex mirror, an upright object arrow on the '
                                  'principal axis in front of it, two rays from the arrow\'s tip reflected back off '
                                  'the mirror, and dashed lines traced back from them meeting behind the mirror at '
                                  'a smaller upright image.'}},
    'Q1(k)': {'topic': 'physics-and-chemistry-5-7'},     # dispersion
    # "2×3 or 6": the law in words (3 + 3) or as a formula (6). The formulas are stacked fractions and the note's
    # is garbled ("[ F= d² …(–1)]", line 4 "qq" is its numerator): the working is shown.
    'Q1(l)': {'rows': [('pt', 0, 3, {'route': 'A'}), ('pt', 1, 3, {'route': 'A'}),
                       ('pt', 3, 6, {'route': 'B', 'note': 'The scheme deducts 1 mark for one way of writing the '
                                                           'formula, printed in its note below.'})],
              'solution': {'page': 7, 'rect': (50, 485, 550, 582),
                           'alt': 'The marking scheme\'s answer to Q1(l): force between two (point) charges is '
                                  'proportional to the product of the charges / F ∝ Q1Q2 …3, and inversely '
                                  'proportional to the square of the distance separating them / F ∝ 1/d² …3; or F '
                                  'proportional to q1q2 over d squared, or F equal to 1 over 4πε times q1q2 over d '
                                  'squared, …6; and the note [F equal to q1q2 over d squared …(–1)].'}},
    # The scheme draws both arrangements beside its words.
    'Q1(n)': {'picture': False,
              'solution': {'page': 8, 'rect': (50, 84, 545, 207),
                           'alt': 'The marking scheme\'s answer to Q1(n): "three (20 µF) connected in parallel (= 60 '
                                  'µF) /" beside a drawing of three capacitors side by side between the same two '
                                  'leads, and "four (20 µF) connected in parallel (= 5 µF) /" beside a drawing of '
                                  'four capacitors joined one after another in a single line; then "first correct '
                                  '…5, second correct …1".'}},
    'Q1(p)': {'topic': 'physics-and-chemistry-6-15'},    # force on a current-carrying wire

    # The principle ("9"), kinetic and potential energy ("2×3") and the joule ("3"): a card each.
    'Q2(a)': {'split': 'asks'},
    # ---------------------------------------------------------------- Q2
    'Q2(c)(i)': {'topic': 'physics-and-chemistry-0-0'},
    'Q2(c)(ii)': {'topic': 'physics-and-chemistry-0-0'},
    'Q2(c)(iii)': {'topic': 'physics-and-chemistry-0-9'},
    'Q2(c)(v)': {'topic': 'physics-and-chemistry-0-9'},
    # "no // yes" over its two explanations, "//" between them: each answer with its explanation is a route.
    'Q2(c)(vii)': {'rows': [('pt', 0, 3, {'piece': 1, 'route': 'A'}), ('pt', [1, 2], 3, {'piece': 1, 'route': 'A'}),
                            ('pt', 0, 3, {'piece': 2, 'route': 'B'}), ('pt', [1, 2], 3, {'piece': 2, 'route': 'B'})]},
    'Q2(c)(viii)': {'topic': 'physics-and-chemistry-0-9'},

    # ---------------------------------------------------------------- Q3
    # "3, 6" and "first correct …6, second correct …3": the two laws, any order. The second law's ratio of sines is
    # a stacked fraction the text layer garbles ("sini" / "sinr = constant ..."): its words are the option, and the
    # scheme's answer is shown.
    'Q3(a)(i)': {'rows': [('any', [0, [5, 6]], 2, [6, 3])], 'topic': 'physics-and-chemistry-5-2',
                 'note': 'The scheme prices the two laws "first correct …6, second correct …3", accepts the second '
                         'law in either form shown below, and deducts 3 marks for "reflection instead of refraction" '
                         '(once only) and 3 for "sines omitted".',
                 'solution': {'page': 11, 'rect': (50, 69, 545, 245),
                              'alt': 'The marking scheme\'s answer to Q3(a)(i): incident ray, refracted ray and normal '
                                     'in the same plane; [reflection instead of refraction …(–3)]; and sin i over sin '
                                     'r = constant or n or k or μ, or sine of angle of incidence proportional to sine '
                                     'angle of refraction / sin i ∝ sin r; [reflection instead of refraction …(–3) '
                                     'but once only in (i)][sines omitted (–3)]; first correct …6, second correct '
                                     '…3.'}},
    'Q3(a)(iv)': {'picture': False,
                  'solution': {'page': 11, 'rect': (50, 410, 490, 550),
                               'alt': 'The marking scheme\'s drawing: an optic fibre drawn as a bent tube between two '
                                      'grey walls, a ray entering at the left and zig-zagging along inside it, '
                                      'reflecting off the walls, and leaving at the right.'}},
    'Q3(b)(i)': {'topic': 'physics-and-chemistry-5-3',
                 'solution': {'page': 12, 'rect': (50, 190, 545, 265),
                              'alt': 'The marking scheme\'s table for Q3(b)(i): n 1.1, 1.3, 1.5, 1.7, 2.2, 2.4, 2.7; '
                                     'c (°) 65, 50, 42, 36, 27, 25, 22; sin c 0.9063, 0.766, 0.6691, 0.59, 0.4539, '
                                     '0.4226, 0.3746; 1/sin c 1.103387, 1.305483, 1.494545, 1.701259, 2.203128, '
                                     '2.366304, 2.669514.'}},
    # The reprint's "1/sin c" is a stacked fraction; the lift stopped at "n= k".
    'Q3(b)(ii)': {'question': 'Use your graph to find the value of k in the equation n= k 1/(sin c).'},

    # ---------------------------------------------------------------- Q4
    'Q4(a)(ii)': {'topic': 'physics-and-chemistry-1-3'},
    # The scheme strikes through the units that cancel ("mol", "K⁻¹", "mol⁻¹", "K"); the text loses the strike, so the
    # line reads as a repeat: the working is shown as printed.
    'Q4(c)(i)': {'topic': 'physics-and-chemistry-1-3',
                 'solution': {'page': 13, 'rect': (52, 499, 545, 557),
                              'alt': 'The marking scheme\'s answer to Q4(c)(i): pV = nRT ⇒ mol × J K⁻¹ mol⁻¹ × K ⇒ the '
                                     'same units with mol, K⁻¹, mol⁻¹ and K struck through, leaving J /; pV ⇒ Pa × m³ = N '
                                     'm⁻² × m³ ⇒ N m = J /; pV = F/A × V = N/m² × m³ = N m = J …3; [Allow pV is '
                                     'equivalent to work or energy …3].'}},
    'Q4(c)(ii)': {'topic': 'physics-and-chemistry-1-3'},
    # "6×3": the axes line is priced "…2×3".
    'Q4(c)(iii)': {'rows': [('crit', 0, 6, {'note': 1}), ('crit', 1, 3), ('crit', 2, 3), ('crit', 3, 3),
                            ('crit', 4, 3, {'note': 0})], 'topic': 'physics-and-chemistry-1-3',
                   'solution': {'page': 14, 'rect': (150, 185, 440, 365),
                                'alt': 'The marking scheme\'s graph of pV (J), 0 to 140, against temperature (K), 0 to '
                                       '500: seven points from 100 K to 400 K joined by a straight line rising from '
                                       'about 29 J to about 116 J.'}},
    'Q4(c)(iv)': {'topic': 'physics-and-chemistry-1-3'},
    'Q4(c)(v)': {'topic': 'physics-and-chemistry-1-3'},

    # ---------------------------------------------------------------- Q5
    'Q5(b)(i)': {'topic': 'physics-and-chemistry-6-11'},   # Ohm's law
    'Q5(b)(ii)': {'solution': {'page': 15, 'rect': (310, 338, 505, 450),
                               'alt': 'The marking scheme\'s Figure 5 completed: the coil X on the left, a voltmeter '
                                      'marked V connected across it, an ammeter marked A in the top wire beside a '
                                      'resistor, a variable resistor and a battery of cells on the right.'}},
    # Line 2, "current", is the label of the scheme's sketched graph.
    'Q5(b)(iii)': {'rows': [('crit', 0, 3), ('crit', 1, 3)], 'picture': False, 'topic': 'physics-and-chemistry-6-11',
                   'solution': {'page': 15, 'rect': (110, 565, 245, 685),
                                'alt': 'The marking scheme\'s sketch: a straight line rising from the origin, voltage '
                                       'on the vertical axis and current on the horizontal axis.'}},
    'Q5(c)(iii)': {'topic': 'physics-and-chemistry-6-12'},
    # (iv) to (vi) are asked of Figure 7: the lead-in above (i) for Figure 6 is not theirs.
    'Q5(c)(iv)': {'stem': [CIRCUITS, 'In the case of the circuit in Figure 7, calculate']},
    'Q5(c)(v)': {'stem': [CIRCUITS, 'In the case of the circuit in Figure 7, calculate']},
    'Q5(c)(vi)': {'stem': [CIRCUITS, 'In the case of the circuit in Figure 7, calculate'],
                  'topic': 'physics-and-chemistry-6-12'},
    # "first ... // second ..." over its reasons, "//" between them: each circuit with its reason is a route.
    'Q5(d)': {'rows': [('pt', 0, 1, {'piece': 1, 'route': 'A'}), ('pt', [1, 2, 3, 4], 5, {'piece': 1, 'route': 'A'}),
                       ('pt', 0, 1, {'piece': 2, 'route': 'B'}), ('pt', [1, 2, 3, 4], 5, {'piece': 2, 'route': 'B'})],
              'topic': 'physics-and-chemistry-6-12'},

    # ---------------------------------------------------------------- Q6
    # ("A and B" in the stem reads as a figure: there is none.)
    'Q6(a)(i)': {'picture': False}, 'Q6(a)(ii)': {'picture': False}, 'Q6(a)(iii)': {'picture': False},
    'Q6(a)(iv)': {'picture': False}, 'Q6(a)(v)': {'picture': False},
    # Figure 8's slits lead in (i) and (ii) only.
    'Q6(b)(iii)': {'stem': [ZINC], 'topic': 'physics-and-chemistry-7-2'},
    'Q6(b)(iv)': {'stem': [ZINC], 'topic': 'physics-and-chemistry-7-2'},
    'Q6(b)(v)': {'stem': [], 'topic': 'physics-and-chemistry-7-2'},
    'Q6(c)(i)': {'topic': 'physics-and-chemistry-6-16'},
    'Q6(c)(ii)': {'topic': 'physics-and-chemistry-6-16'},
    'Q6(c)(iii)': {'picture': False,
                   'solution': {'page': 20, 'rect': (110, 255, 530, 398),
                                'alt': 'The marking scheme\'s diagram of a transformer: a square core labelled "core '
                                       'or soft iron", a coil wound on its left side labelled "primary or input" and a '
                                       'coil wound on its right side labelled "secondary or output".'}},
    # The note's nuclide symbol is lost in the text layer, its numbers read as a line ("₂H") into (iii)'s cell.
    'Q6(d)(ii)': {'rows': [('pt', 0, 3, {'note': 'The scheme deducts 1 mark for "helium nucleus or He²⁺" or the helium '
                                                 'nuclide symbol, as its note below shows.'})],
                  'solution': {'page': 21, 'rect': (50, 165, 300, 196),
                               'alt': 'The marking scheme\'s answer to Q6(d)(ii): two protons and two neutrons / 2p + '
                                      '2n …3, and its note [helium nucleus or He²⁺ or ⁴₂He …(–1)], the last the '
                                      'helium nuclide symbol with mass number 4 and atomic number 2.'}},
    'Q6(d)(iii)': {'rows': [('pt', 0, 3), ('pt', 1, 3)]},

    # ---------------------------------------------------------------- Q7
    # "first correct …5, second correct …1": the atomic number and "no". The scheme's line "9 / ¹⁹₉X / ⁹₁₉X" holds
    # two nuclide symbols the text layer garbles ("9 / ¹⁹ / 9 X 19 X", the stray "⁹" above it): the option is the
    # number before them (the 'sep' cuts the garbled symbols away) and the scheme's line is shown.
    'Q7(c)': {'rows': [('any', [1, 2], 2, [5, 1], {'sep': ' / ¹⁹ / 9 X 19 X'})],
              'note': 'The scheme prices the two answers "first correct …5, second correct …1", also accepts the '
                      'atomic number written as a nuclide symbol (shown below), and allows "F or fluorine" for the '
                      'atomic number.',
              'solution': {'page': 22, 'rect': (50, 284, 300, 326),
                           'alt': 'The marking scheme\'s answer to Q7(c): 9 / ¹⁹₉X / ⁹₁₉X, two nuclide symbols for an '
                                  'element X, the first with mass number 19 and atomic number 9 and the second with '
                                  'the two numbers the other way round; then "no"; then [Allow F or fluorine for '
                                  'atomic number].'}},
    # "... in a molecule of (i) H2O (ii) NH3?": one sentence, both answers under (ii), "first correct …5, second correct
    # …1": one card at the letter (the reader's).
    'Q7(d)': {'topic': 'physics-and-chemistry-8-1'},
    # The equation is the answer; "formulae…3" and "balancing …3" price it.
    'Q7(i)': {'rows': [('pt', 0, 3, {'piece': 1, 'sep': ' formulae',
                                     'note': 'The scheme prices the equation "formulae…3", "balancing …3".'}),
                       ('crit', 1, 3)]},
    # (i)'s words ("by volume") were lost: (i) has no line of its own, both ratios are printed under (ii).
    'Q7(k)': {'question': 'Hydrogen and oxygen gases are produced by the electrolysis of acidified water in a '
                          'voltameter like that shown in Figure 10. What is the ratio of H2 to O2 produced (i) by '
                          'volume, (ii) by mass?'},
    'Q7(l)': {'topic': 'physics-and-chemistry-8-2'},
    # (i) and (ii) answered together under (ii), "first correct …5, second correct …1": one card at the letter. The
    # scheme reprints "answer book"; the paper's words are lifted.
    'Q7(o)': {'question': 'Copy the diagram into your answerbook and circle the aldehyde functional group. How many '
                          'hydrogen atoms has this molecule?',
              'stem': ['Figure 11 shows the structure of 2-anisaldehyde.'],
              'picture': False, 'topic': 'physics-and-chemistry-8-4',
              'qfigure': {'page': 7, 'rect': (425, 595, 562, 708),
                          'alt': 'Figure 11: the structure of 2-anisaldehyde, a benzene ring drawn as a hexagon with a '
                                 'circle inside; at one corner a carbon atom bonded to an H atom and double-bonded to an O '
                                 'atom, and at the next corner an O atom bonded to a CH3 group.'},
              'solution': {'page': 24, 'rect': (305, 64, 540, 228),
                           'alt': 'The marking scheme\'s Figure 11 completed: the same structure of 2-anisaldehyde, with '
                                  'a circle drawn round the carbon atom at the top bonded to H and double-bonded to O.'}},
    # ---------------------------------------------------------------- Q8
    # ("periodic table" reads as a table: only (c) needs Figure 12.)
    'Q8(a)(i)': {'picture': False}, 'Q8(a)(ii)': {'picture': False},
    'Q8(b)(i)': {'picture': False}, 'Q8(b)(iii)': {'picture': False},
    # (iv) the configuration and why zinc is no transition element: a card per ask.
    'Q8(b)(iv)': {'split': 'asks', 'picture': False},
    # (v) the element ("3") and "Justify your selection." ("2×3"), which only points back at it with no mark printed
    # between them: one card, 9. The scheme's "or" over its note, "[Allow least electronegativity …6]", is that note.
    'Q8(b)(v)': {'rows': [('pt', 0, 3), ('pt', 1, 3), ('pt', 2, 3, {'note': 0})], 'picture': False},
    'Q8(d)(i)': {'picture': False}, 'Q8(d)(ii)': {'picture': False}, 'Q8(d)(iii)': {'picture': False},
    # "3×2 or 6": any three elements (the list is cut at its "/", "Ca /scandium" printed without a space), or the
    # groups named.
    'Q8(b)(ii)': {'rows': [('any', [0, 1], 3, [2, 2, 2], {'sep': '/', 'route': 'A'}), ('pt', 4, 6, {'route': 'B'})],
                  'note': 'The scheme prices any three elements "…3×2" ("[Cancellation applies]"), or the groups '
                          'named "…6".',
                  'picture': False},
    # The menu keeps no note: the scheme's notes are said on the card.
    'Q8(c)(ii)': {'note': 'The scheme allows "symbols explained …8" and does not penalise "ground state given instead '
                          'of second energy level".'},

    # ---------------------------------------------------------------- Q9
    'Q9(b)(i)': {'picture': False, 'qfigure': FIG13},
    'Q9(b)(ii)': {'qfigure': FIG13},
    # "any two …2×3": the procedures, cut at their "/".
    'Q9(b)(iii)': {'rows': [('any', [0, 1], 2, [3, 3], {'sep': '/'})], 'qfigure': FIG13},
    # The scheme reprints "taking a reading"; the paper prints "for taking a reading".
    'Q9(b)(iv)': {'question': 'for taking a reading from X.', 'qfigure': FIG13},
    # The titration's description, printed above (b), is what (d) and (e) are answered from.
    'Q9(d)(i)': {'stem': BREAD},
    'Q9(d)(ii)': {'stem': BREAD},
    'Q9(e)(i)': {'stem': BREAD + ['Calculate the concentration of NaHCO3 in the solution titrated']},
    'Q9(e)(ii)': {'stem': BREAD + ['Calculate the concentration of NaHCO3 in the solution titrated']},
    'Q9(e)(iii)': {'stem': BREAD + ['The bread soda solution used in the titrations contained 5.67 grams of powder '
                                    'per litre.']},

    # ---------------------------------------------------------------- Q10
    # "3×3 or 9": three steps or the formula in one; line 5 ("mass ×F") is the numerator of the last note's
    # formula, which the text layer garbles: the working is shown.
    'Q10(c)(iv)': {'rows': [('pt', 0, 3, {'route': 'A'}), ('pt', 1, 3, {'route': 'A'}),
                            ('pt', 2, 3, {'route': 'A', 'note': 'The scheme deducts 1 mark for no unit or an incorrect '
                                                                'unit, and allows "Q = It ..3 if no other marks '
                                                                'awarded".'}),
                            ('pt', 4, 9, {'route': 'B', 'note': 'The scheme deducts 1 mark for no unit or an incorrect '
                                                                'unit, allows the three steps in any order (…3 each), '
                                                                'and allows 3 marks for the formula alone if no other '
                                                                'marks are awarded (shown below).'})],
                   'solution': {'page': 30, 'rect': (50, 166, 545, 352),
                                'alt': 'The marking scheme\'s working for Q10(c)(iv): (Ar = 7 ⇒ 0.11 over 7 =) 0.0157 '
                                       '(moles Li or moles electrons) …3; 0.0157 × 96485 = 1510 – 1544 C / 0.0157 × 6 × '
                                       '10²³ × 1.6 × 10⁻¹⁹ = 1510 – 1544 C …3; (Q = It ⇒ t =) 3020 – 3088 seconds / 50.3 '
                                       '– 51.5 minutes …3; [no unit or incorrect unit …. (–1)]; [Q = It ..3 if no other '
                                       'marks awarded]; or (t = mass × F over Ar × I = 0.11 × 96485 over 7 × 0.5 =) 3020 '
                                       '– 3088 seconds / 50.3 – 51.5 minutes …9; [no unit or incorrect unit …. (–1)]; '
                                       '[Allow any order of 0.11 divided by 7 (…3) and multiplied by 96485 (…3) and '
                                       'divided by 0.5 (…3)]; [t = mass × F over Ar × I …3 if no other marks '
                                       'awarded].'}},

    # The sacrificial metal ("6") and two reasons ("2, 1"), a card each; "its suitability" is the metal's, so the
    # first ask leads in the second.
    'Q10(b)(iii)': {'split': 'asks', 'groups': [
        {}, {'stem': ['Identify a metal frequently used as a sacrificial anode to protect iron.']}]},
    # The underlines are lost in the text; the paper's lead-in is shown with them.
    'Q10(c)(i)': {'qfigure': {'page': 10, 'rect': (108, 213, 402, 304),
                              'alt': 'The paper\'s lead-in for Q10(c): A coin battery like that shown in Figure 14 '
                                     'contains 0.11 g of lithium usually obtained by the electrolysis of LiCl. Figure 15 '
                                     'shows the electrolysis of molten LiCl using inert electrodes. Some KCl was mixed '
                                     'with the LiCl to lower the melting point of the electrolyte but only the LiCl was '
                                     'electrolysed. The words "electrodes" and "electrolyte" are underlined.'}},
    # ---------------------------------------------------------------- Q11
    # The underline is lost in the text; the paper's sentence is shown with it.
    'Q11(b)(i)': {'qfigure': {'page': 10, 'rect': (105, 466, 450, 486),
                              'alt': 'The paper\'s sentence for Q11(b): Some unsaturated hydrocarbons take part in '
                                     'addition reactions. The words "unsaturated hydrocarbons" are underlined.'}},

    # ---------------------------------------------------------------- Q12
    # Three asks, each priced with its own tariff: the definition ("2×3"), the Hess's law calculation ("4×3") and the
    # catalyst's role ("2×2"), a card each (the paper prints no mark between them). The reader's own cut glues line 5,
    # the rule the scheme draws above the summed equation, onto the last step: the rows are named here. The statement
    # and its equation lead in the calculation, whose data follow its ask; the working is shown as printed.
    'Q12(b)': {'split': [
        {'question': 'Define heat of reaction.', 'rows': [('pt', 0, 3), ('pt', 1, 3)]},
        {'stem': ['In the fertiliser industry ammonia gas is converted to nitrogen(II) oxide gas in the presence of a '
                  'catalyst according to the following balanced equation.', '4NH3 (g) + 5O2 (g) → 4NO (g) + 6H2O (g)'],
         'question': 'Use Hess’s law and the information given below to calculate the heat change for the reaction '
                     'above. ½N2 (g) + 1½H2 (g) → NH3 (g) ΔH = –45.9 kJ H2 (g) + ½O2 (g) → H2O (g) ΔH = –241.8 kJ ½N2 '
                     '(g) + ½O2 (g) → NO (g) ΔH = 90.3 kJ',
         'rows': [('pt', 2, 3), ('pt', 3, 3), ('pt', 4, 3), ('pt', 6, 3)],
         'solution': {'page': 34, 'rect': (130, 244, 545, 322),
                      'alt': 'The marking scheme\'s Hess\'s law working: 4NH3(g) → 2N2(g) + 6H2(g), ΔH = 183.6 kJ …3; '
                             '6H2(g) + 3O2(g) → 6H2O(g), ΔH = –1450.8 kJ …3; 2N2(g) + 2O2(g) → 4NO(g), ΔH = 361.2 kJ …3; '
                             'added below a rule to give 4NH3(g) + 5O2(g) → 4NO(g) + 6H2O(g), ΔH = –906 kJ …3.'}},
        {'question': 'What is the role of a catalyst in a reaction?', 'rows': [('pt', 7, 2), ('pt', 8, 2, {'note': 0})]}],
        'picture': False},
    # The volume ("4") and the unnumbered ask printed after (ii), "Is acid A strong or weak? Explain your reasoning."
    # ("1", "1"), a card each: the reasoning only points back at the answer before it (no mark printed between them),
    # so it stays on that card. (ii) is read from Figure 17 under the lead-in "Use Figure 17 to find".
    'Q12(d)(ii)': {'split': [
        {'stem': ['Figure 17 shows the changes in pH as 30 cm3 of 0.5 M NaOH solution were added to 20 cm3 of a 0.5 M '
                  'solution of monobasic acid A.', 'Use Figure 17 to find'],
         'question': 'the volume of NaOH added when the pH was 9.0.', 'rows': [('pt', 0, 4)]},
        {'stem': ['Figure 17 shows the changes in pH as 30 cm3 of 0.5 M NaOH solution were added to 20 cm3 of a 0.5 M '
                  'solution of monobasic acid A.'],
         'question': 'Is acid A strong or weak? Explain your reasoning.', 'rows': [('pt', 1, 1), ('pt', 2, 1)]}]},
    # pH ("9") and the pH of 0.5 M HCl ("2, 1"): a card each.
    'Q12(d)': {'split': 'asks'},
    # electronegativity ("2×3") and ionic against covalent bonding ("2×2"): a card each.
    'Q12(c)': {'split': 'asks'},
}

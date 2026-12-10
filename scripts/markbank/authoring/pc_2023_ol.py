"""Physics and Chemistry 2023 Ordinary Level: the units the scheme's cells do not settle on their own.

Read against the scheme (LC023GLP000EV, 28 pages, the older layout: the question reprinted in bold with its tariff
at the right margin, each answer line priced at its end "…3") and the paper (12 pages), each region rendered and
looked at on 10 December 2026. Every row is a line, or a piece of a line, the scheme prints; every mark is the
scheme's cell.

Lists closed by "first correct …4, second …2" are the reader's menus and are kept: the first correct answer earns
the first addend, whichever answer it is. Where the scheme reprints an ask in words the paper does not use ("SI"
for the paper's "S.I."), the ask is lifted from the paper with 'question'. Where a roman's lead-in ("Calculate",
"State", "When 15 moles of methane react completely ..., calculate") is printed once above several romans, each
roman under it carries it with 'lead', lifted from the paper.

Not settled here (reader defects, see the helper's report): Q3(b)(iv) and (v) are one jointly priced pair, "9, 3"
beside "State" and "first correct …9, second …3" after (v), so they stay the reader's joint card on 12; its card
cannot be made because the scheme reprints (iv) as "one similarity, and" and the paper has no "and", and a ledger
'question' on a part dissolves the joint. Q7(a)'s closing "any two …4, 2" is printed on the answer line's right and
read into the line, so no menu can be cut from it without two junk options.
"""
TROLLEY_A = ('Figure 11a above shows a trolley A held against spring-loaded trolley B on a smooth level bench. Both '
             'trolleys were initially at rest. Trolley A had a mass of 1.5 kg and spring-loaded trolley B had a mass '
             'of 3.0 kg.')
TROLLEY_B = ('When the spring was released, trolley A moved to the left at a speed of 2.8 m s–1 while trolley B and its '
             'spring moved to the right at a speed of 1.4 m s–1, as shown in Figure 11b below.')
TRACTOR = 'A force of 5,025 N applied by the tractor engine caused this acceleration. Calculate'
CURRENT = 'Identify the type of current, direct or alternating, supplied'
SODIUM = 'Which type of radiation from the decay of sodium–24'
HALF_LIFE = 'The half-life of sodium–24 is 15 hours.'
PHOTO = ('The photoelectric effect was demonstrated using the arrangement shown in Figure 13. The results of the '
         'demonstration are given in the table below:')
METHANE = 'When 15 moles of methane react completely according to the equation above, calculate'
LIMESCALE = 'When 8.1 g of Ca(HCO3)2 decompose completely, calculate'
G_ROUTES = 'The scheme accepts either method, each priced "…3"; its pendulum formulas are printed as fractions, so its answer is shown in the solution.'

LEDGER = {
    # ---------------------------------------------------------------- Q1 --
    # The scheme rewords the paper's ask ("What is the displacement of A from B in Figure 2?"); the reworded reprint
    # finds no page, so Figure 2 is shown as a crop.
    'Q1(c)': {'question': 'In Figure 2, what is the displacement of point A from point B?',
              'qfigure': {'page': 2, 'rect': (400, 255, 562, 382),
                          'alt': 'Figure 2: a vertical line marked 5 m with point A at its top end and point B at its '
                                 'bottom end, beside a compass showing N up, S down, W to the left and E to the '
                                 'right.',
                          'labels': [('A', 'the point at the top end of the line marked 5 m', True),
                                     ('B', 'the point at the bottom end of the line marked 5 m', True)]}},
    'Q1(h)': {'topic': 'physics-and-chemistry-3-1'},
    # "the underlined term" is seen only on the page.
    'Q1(j)': {'picture': True},
    'Q1(m)': {'solution': {'page': 6, 'rect': (238, 96, 402, 218),
                           'alt': 'The marking scheme\'s diagram: two capacitors, each drawn as a pair of short '
                                  'parallel lines, one in the top wire and one in the bottom wire of a rectangle, the '
                                  'two wires joined at a dot on each side with a lead going out from each dot.'}},
    'Q1(p)': {'topic': 'physics-and-chemistry-6-15'},
    # The scheme rewords the paper's ask ("The charge on an electron is –1. ...").
    'Q1(q)': {'question': 'Taking the charge of an electron as –1, what is the charge of an alpha particle?'},

    # ---------------------------------------------------------------- Q2 --
    # The scheme prints "SI" for the paper's "S.I.".
    'Q2(a)(iii)': {'question': 'State the S.I. unit of mass.'},
    # The force is printed once above (iii) and (iv), with "Calculate"; (iv) needs (iii)'s mass.
    'Q2(b)(iv)': {'lead': [TRACTOR], 'topic': 'physics-and-chemistry-0-9'},
    # Three apparatus routes, "or or" between them; "[no diagram max …3]" holds for each.
    'Q2(c)(i)': {'rows': [('crit', [0, 1], 3, {'route': 'A'}), ('crit', 2, 3, {'route': 'A', 'note': 0}),
                          ('crit', [4, 5], 3, {'route': 'B'}), ('crit', 6, 3, {'route': 'B', 'note': 0}),
                          ('crit', [8, 9], 3, {'route': 'C'}), ('crit', 10, 3, {'route': 'C', 'note': 0})],
                 'topic': 'physics-and-chemistry-0-4'},
    'Q2(c)(ii)': {'topic': 'physics-and-chemistry-0-4'},
    # The pendulum line's formulas are stacked fractions the reader splits into a stray line ("2 = 4 2 l 2") and a
    # garbled one ("T π g", "T versus l" for T² versus l): the two routes, "…3" each, are shown as printed.
    # The scheme rewords the paper's ask ("How was a value for g obtained from the measurements taken?").
    'Q2(c)(iii)': {'question': 'How is a value for g obtained from these measurements?',
                   'rows': [('ask', 3, {'note': G_ROUTES})],
                   'solution': {'page': 8, 'rect': (52, 446, 552, 529),
                                'alt': 'The marking scheme\'s answer. Pendulum: find g from formula T = 2π√(l/g) or '
                                       'T² = 4π² l/g or find g from slope of graph of T versus √l or T² versus l, …3. '
                                       'Or, free fall apparatus or freely falling object: find g using formula '
                                       's = ½gt² or find g from slope of graph of s versus t², …3.'},
                   'topic': 'physics-and-chemistry-0-4'},
    'Q2(c)(iv)': {'topic': 'physics-and-chemistry-0-4'},

    # ---------------------------------------------------------------- Q3 --
    # "Explain the underlined term." is also Q6(c)(iv)'s reprint, so the reader finds this card's page as page 6;
    # the paper's own sentence, with "plane mirrors" underlined, is shown instead of a page.
    'Q3(a)(i)': {'picture': False,
                 'qfigure': {'page': 3, 'rect': (108, 370, 395, 418),
                             'alt': 'The paper\'s sentence for Q3(a): Figure 6 shows a mirror ball made of small '
                                    'plane mirrors attached to a spherical structure which rotates while illuminated '
                                    'with a beam of light. The words plane mirrors are underlined.'}},
    # "and and" (line 2) is the scheme's connective between the two laws.
    'Q3(a)(ii)': {'rows': [('pt', 0, 4, {'note': 0}), ('pt', 1, 2, {'note': 2}), ('pt', 3, 6, {'note': 1})]},
    'Q3(a)(iii)': {'solution': {'page': 9, 'rect': (95, 360, 290, 450),
                                'alt': 'The marking scheme\'s diagram: a horizontal plane mirror, hatched underneath. '
                                       'A solid ray labelled incident comes down from the upper right to the mirror '
                                       'with an arrowhead; a dotted ray labelled reflected leaves the same point '
                                       'towards the upper left with an arrowhead; a vertical normal stands at that '
                                       'point, and the angle between the incident ray and the normal is labelled i.'}},
    # The scheme prints "65" for the paper's "65°" and adds "in the plane mirror".
    'Q3(a)(iv)': {'question': 'State the value of the angle of reflection when a ray strikes a plane mirror at an '
                              'angle of incidence of 65°.'},
    # One line priced "…2×6", and the scheme's completed figure.
    'Q3(b)(ii)': {'rows': [('crit', 0, 12, {'note': 'The scheme prices this line "…2×6".'})],
                  'solution': {'page': 10, 'rect': (335, 165, 500, 293),
                               'alt': 'The marking scheme\'s Figure 7 completed: a concave mirror on the left, the '
                                      'principal axis, the focus f and the pin standing on the axis. Two rays from the '
                                      'head of the pin meet the mirror, one travelling parallel to the axis and one '
                                      'striking the mirror where the axis meets it; their reflected rays, drawn dashed '
                                      'with arrowheads, cross back over the axis (the first through f) and meet at a '
                                      'dot directly below the pin, joined to the axis by a dashed line: the inverted '
                                      'image of the pin.'},
                  'picture': True},

    # ---------------------------------------------------------------- Q4 --
    'Q4(a)(i)': {'topic': 'physics-and-chemistry-1-3'},
    # The completed statement, "…4×6" for its four blanks: the four words filled in, in the order printed.
    'Q4(a)(iv)': {'rows': [('pt', 0, 6, {'piece': 2, 'sep': ' ',
                                         'note': 'The scheme prints the completed statement, "‘The volume of a fixed '
                                                 'mass of gas is proportional to the absolute temperature at constant '
                                                 'pressure.’", priced "…4×6" for its four blanks.'}),
                           ('pt', 0, 6, {'piece': 10, 'sep': ' '}),
                           ('pt', 0, 6, {'piece': 14, 'sep': ' '}),
                           ('pt', 1, 6, {'piece': 1, 'sep': '.'})]},
    'Q4(b)(i)': {'solution': {'page': 12, 'rect': (105, 248, 476, 468),
                              'alt': 'The marking scheme\'s graph: volume (cm³) on the y-axis from 0 to 450 against '
                                     'temperature (K) on the x-axis from 0 to 300, with six points at (50, 75), '
                                     '(100, 150), (150, 225), (200, 300), (250, 375) and (300, 450) joined by a '
                                     'straight line.'}},
    # The reprint's first line, the reason's premise, is not read.
    'Q4(b)(iv)': {'question': 'No experimental data could be obtained for the gas at a temperature of 0 K. Suggest a '
                              'reason for this.'},

    # ---------------------------------------------------------------- Q5 --
    'Q5(a)(i)': {'topic': 'physics-and-chemistry-6-12'},
    'Q5(a)(iv)': {'lead': [CURRENT]},
    # Line 1 of (i), "Calculate", is the lead-in printed once above (ii), (iii) and (iv).
    'Q5(b)(i)': {'rows': [('pt', 0, 6)]},
    'Q5(b)(ii)': {'rows': [('pt', 0, 4), ('pt', 1, 2, {'note': 0})], 'lead': ['Calculate'], 'picture': True},
    'Q5(b)(iii)': {'lead': ['Calculate'], 'picture': True},
    'Q5(b)(iv)': {'lead': ['Calculate'], 'picture': True},

    # ---------------------------------------------------------------- Q6 --
    # The scheme prints "SI" for the paper's "S.I.".
    'Q6(a)(ii)': {'question': 'Give the S.I. unit for momentum.'},
    # The trolleys' masses and speeds are printed once above (iii).
    'Q6(a)(iv)': {'lead': [TROLLEY_A, TROLLEY_B], 'picture': True},
    'Q6(a)(v)': {'lead': [TROLLEY_A, TROLLEY_B], 'picture': True},
    'Q6(b)(iii)': {'qfigure': {'page': 5, 'rect': (360, 535, 558, 668),
                               'alt': 'Figure 12: a transformer drawn as a square grey frame with a coil of wire wound '
                                      'round its left side, joined to two leads labelled input, and a coil wound round '
                                      'its right side, joined to two leads labelled output. A points to the left coil, '
                                      'B to the top of the frame and C to the right coil.',
                               'labels': [('A', 'the coil wound round the left side of the frame, on the input side',
                                           True),
                                          ('B', 'the square grey frame that both coils are wound on', True),
                                          ('C', 'the coil wound round the right side of the frame, on the output side',
                                           True)]}},
    'Q6(c)(iii)': {'lead': [SODIUM]},
    # "the underlined term" is seen only on the page. The scheme's note is printed with a stacked fraction the
    # reader reads as "[allow t½ = for …2]" and a stray line "λ".
    'Q6(c)(iv)': {'rows': [('pt', 0, 4), ('pt', 1, 2, {'note': 'The scheme adds "[allow t½ = 0.693/λ for …2]".'})],
                  'picture': True},
    'Q6(c)(v)': {'rows': [('pt', 0, 6), ('pt', 1, 3)], 'lead': [HALF_LIFE]},
    # Line 0, "wavelength", is the label of the scheme's drawn wave.
    'Q6(d)(i)': {'rows': [('crit', 1, 6), ('crit', 2, 6)],
                 'solution': {'page': 16, 'rect': (140, 138, 430, 264),
                              'alt': 'The marking scheme\'s diagram: a wave drawn as a smooth curve with two crests, '
                                     'and a double-headed arrow labelled wavelength drawn from the top of one crest to '
                                     'the top of the next.'}},
    'Q6(d)(iii)': {'topic': 'physics-and-chemistry-7-2'},
    'Q6(d)(iv)': {'lead': [PHOTO], 'topic': 'physics-and-chemistry-7-2'},

    # ---------------------------------------------------------------- Q7 --
    'Q7(f)': {'topic': 'physics-and-chemistry-8-1'},
    'Q7(g)': {'topic': 'physics-and-chemistry-8-0'},
    # Line 0 is the reprint's data bracket ("T = 48", sic) with the tariff "4, 2", read as an answer line.
    'Q7(h)': {'rows': [('pt', 1, 4), ('pt', 2, 2)],
              'question': 'Calculate the percentage by mass of oxygen in titanium dioxide (TiO2). [O = 16; Ti = 48]'},
    # The equation, then "correct products …3" and "balanced …3".
    'Q7(l)': {'rows': [('pt', 0, 3, {'note': 'The scheme prices this equation "correct products …3", then '
                                             '"balanced …3".'}),
                       ('crit', 2, 3)]},
    'Q7(m)': {'topic': 'physics-and-chemistry-8-3'},
    'Q7(r)': {'topic': 'physics-and-chemistry-8-4'},

    # ---------------------------------------------------------------- Q8 --
    'Q8(a)(i)': {'rows': [('pt', 0, 9, {'piece': 1, 'sep': '[',
                                        'note': 'The scheme adds "[if ‘in a neutral atom’ omitted …3]".'})]},
    # Lines 1-3 are the letters of the scheme's three drawings; line 4, "State", is (ii)'s lead-in.
    'Q8(b)(i)': {'rows': [('crit', 0, 6)],
                 'solution': {'page': 19, 'rect': (60, 556, 558, 735),
                              'alt': 'The marking scheme\'s three accepted drawings of BF3, separated by "or": a '
                                     'dot-and-cross diagram with B at the centre and three F atoms around it, each '
                                     'joined to B by a dot and a cross; three circles for F overlapping a central '
                                     'circle for B, with a dot and a cross in each overlap; and a structural formula '
                                     'with B at the centre joined by single lines to three F atoms.'}},
    # The scheme prints "State (ii) the shape," at the foot of page 19 (hidden under its drawings) and again at the
    # top of page 20, so the reader reads (ii) twice. (ii) and (iii) are asked inline after one "State".
    'Q8(b)(ii)': {'rows': [('pt', 0, 3, {'note': 0})], 'question': 'the shape,', 'lead': ['State']},
    'Q8(b)(iii)': {'lead': ['State']},

    # ---------------------------------------------------------------- Q10 --
    'Q10(a)(ii)': {'qfigure': {'page': 9, 'rect': (400, 114, 550, 390),
                               'alt': 'Figure 18: three pieces of apparatus side by side: A, a long upright graduated '
                                      'glass tube with a tap near its narrow lower end; B, a long thin glass tube with '
                                      'a bulb part-way down; C, a plastic bottle with a screw cap and a bent spout.',
                               'labels': [('A', 'the long graduated tube with a tap near its lower end, on the left',
                                           True),
                                          ('B', 'the long thin tube with a bulb part-way down, in the middle', True),
                                          ('C', 'the bottle with a screw cap and a bent spout, on the right', True)]}},
    # Four uses printed with "/" between them, any two.
    'Q10(a)(iii)': {'rows': [('any', [0, 1], 2, [6, 3], {'sep': '/'})]},
    # Two routes, "or or" between them. Line 1 ("1 2") is the subscripts of the formula's stacked fractions; the
    # formula in symbols is garbled, so its substituted form is the row and the working is shown.
    'Q10(b)(ii)': {'rows': [('pt', 0, 6, {'piece': 2, 'sep': ' / ', 'route': 'A',
                                          'note': 'The scheme also accepts the formula written in symbols; its working '
                                                  'is shown below.'}),
                            ('pt', 2, 3, {'route': 'A', 'note': 0}),
                            ('pt', 4, 6, {'route': 'B'}),
                            ('pt', 5, 3, {'route': 'B', 'note': 1})],
                   'solution': {'page': 22, 'rect': (52, 556, 552, 712),
                                'alt': 'The marking scheme\'s two methods. First: V1M1/n1 = V2M2/n2, (13.4 × 0.12)/1 = '
                                       '(25.0 × M2)/1, …6; (M2 =) 0.06432 or 0.06 (mole/l KOH), …3; [correct formula, '
                                       'incorrect substitution …6 max]. Or: moles of HCl used = (13.4 × 0.12)/1000, '
                                       '(moles HCl used) = 0.001608, …6; (0.001608 moles of KOH in 25.0 cm3, '
                                       '(0.001608 × 1000)/25.0 =) 0.06432 or 0.06 (mole/l KOH), …3; [correct formula, '
                                       'incorrect substitution …6 max].'}},

    # ---------------------------------------------------------------- Q11 --
    # The scheme draws the structure; its two criteria are printed beside it.
    'Q11(a)(v)': {'rows': [('crit', 0, 3), ('crit', 1, 3)],
                  'solution': {'page': 24, 'rect': (85, 288, 180, 360),
                               'alt': 'The marking scheme draws the structural formula of ethane: two carbon atoms '
                                      'bonded to each other, each also bonded to three hydrogen atoms.'}},
    'Q11(b)(i)': {'topic': 'physics-and-chemistry-8-5'},
    'Q11(b)(ii)': {'topic': 'physics-and-chemistry-8-5'},
    'Q11(b)(iii)': {'lead': [METHANE], 'topic': 'physics-and-chemistry-8-5'},
    'Q11(b)(iv)': {'topic': 'physics-and-chemistry-8-5'},

    # ---------------------------------------------------------------- Q12 --
    'Q12(a)(ii)': {'rows': [('pt', 0, 3, {'piece': 1, 'sep': 'formulae correct',
                                          'note': 'The scheme prices this equation "formulae correct …3", then '
                                                  '"balanced ...3".'}),
                            ('crit', 1, 3)]},
    # Three asks, one letter: the matching ("9, 6, 3, 3×2", "any six: first correct …9, second …6, third …3,
    # subsequent …3×2"), the two products ("2×3") and the electrode material ("3"). The scheme's completed table is
    # not read as lines, so the matching's options are the seven terms of the paper's list (reprint lines 4 and 5)
    # and the completed table is shown. The paper prints its table between the lead-in and "In your answerbook",
    # so the ask is lifted in the paper's order, table included; the reprint (no table) is not found, so the card
    # has no page and shows the paper's table as a crop.
    'Q12(b)': {'question': 'Consider the descriptions in the table relating to the electrolysis of molten sodium '
                           'chloride (NaCl) using inert electrodes. A Loss of electrons during a reaction B Negative '
                           'electrode C Electrode where oxidation occurs D Species oxidised during the electrolysis E '
                           'Particles that conduct electricity through the molten electrolyte F Gain of electrons '
                           'during a reaction G Species reduced during the electrolysis In your answerbook match each '
                           'term below with its description (A, B, C, D, E, F or G) in the table. cathode anode Na+ '
                           'ions oxidation reduction Cl– What are the two products of the electrolysis of molten '
                           'sodium chloride? Suggest a suitable material for use as the inert electrodes.',
               'qfigure': {'page': 10, 'rect': (130, 444, 490, 640),
                           'alt': 'The paper\'s table for Q12(b): seven descriptions lettered A to G. A, loss of '
                                  'electrons during a reaction; B, negative electrode; C, electrode where oxidation '
                                  'occurs; D, species oxidised during the electrolysis; E, particles that conduct '
                                  'electricity through the molten electrolyte; F, gain of electrons during a reaction; '
                                  'G, species reduced during the electrolysis.'},
               'rows': [('rpwords', [(4, 1), (4, 2), (4, 3), (4, 4), (5, 1), (5, 2), (5, 3)], 6, [9, 6, 3, 2, 2, 2]),
                        ('pt', 2, 3), ('pt', 3, 3), ('pt', 4, 3)],
               'solution': {'page': 26, 'rect': (85, 177, 505, 282),
                            'alt': 'The marking scheme\'s completed table: the seven descriptions, A to G, each with '
                                   'its matching term in a third column: A, loss of electrons during a reaction, '
                                   'oxidation; B, negative electrode, cathode; C, electrode where oxidation occurs, '
                                   'anode; D, species oxidised during the electrolysis, Cl–; E, particles that conduct '
                                   'electricity through the molten electrolyte, ions; F, gain of electrons during a '
                                   'reaction, reduction; G, species reduced during the electrolysis, Na+.'},
               'picture': True},
    # The calculations' lead-in is printed once above (iv); the data bracket is printed after (vi), read as a note.
    'Q12(c)(v)': {'lead': [LIMESCALE]},
    'Q12(c)(vi)': {'rows': [('pt', 0, 4), ('pt', 1, 2)], 'lead': [LIMESCALE],
                   'question': 'the volume of the carbon dioxide formed, measured at s.t.p. [H = 1; C = 12; O = 16; '
                               'Ca = 40; molar volume at s.t.p. = 22.4 litres]'},
}

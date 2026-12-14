"""Physics and Chemistry 2019 Higher Level: the units the scheme's cells do not settle on their own.

Read against the scheme (2019-hl.pdf, 36 pages, marking pages 6 to 35, the older layout: the question reprinted in
bold with its tariff at the right margin, each answer line priced at its end "…3") and the paper (12 pages), each
region rendered and looked at on 11 December 2026. Every row is a line, or a piece of a line, the scheme prints;
every mark is the scheme's cell.

Parts holding several asks each priced with its own tariff are one card per ask (ruling of 10 Dec 2026): 'split':
'asks' where the reader cuts them on its own, a 'split' list where the ledger gives each card's words and rows. An
ask that only points back ("Justify your answer.", "Explain.") stays on the card of the ask it explains (ruling of
11 Dec 2026). Romans the paper prints inside one sentence but the scheme prices each with its own tariff ("Define
(i) atomic number, (ii) mass number.", "3" and "3") are a card each: a ledger entry for each roman keeps it apart.

Reader pass 4 (11 Dec 2026) settled the defects the helper left open: Q6(d)'s "3×3" (read as the reaction line's
cell) and (ii)'s working "(m) = ..." (read as a letter); Q10(c)(iv) (printed "(ii)" again, p28); Q11(b) "(i) X, (ii)
Y ..." under one "4×3" (one card for the span (i)-(ii)); Q11(c)'s note "[Allow dibromobenzene, etc)" and the asks
after it. Asks after inline romans in a letter the census holds whole are the letter's ('at': Q8(d)).
"""
_P = 'physics-and-chemistry-'

# Q3: the statement the paper prints above (b), which (b), (c) and (d) all read from Figure 5.
_FIG5 = 'Figure 5 shows how the volume of a fixed mass of a gas varies with temperature at different pressures, P1, P2 ' \
        'and P3.'

# Q6(d): the two reactions as the paper prints them (page 6); the nuclide notation is lost in the text layer.
_R1 = {'page': 6, 'rect': (80, 603, 345, 642),
       'alt': 'The paper\'s reaction for Q6(d): uranium-235, atomic number 92, plus a neutron, mass number 1 and atomic '
              'number 0, gives xenon-140, atomic number 54, plus X, mass number y and atomic number z, plus 2 neutrons, '
              'plus energy.'}
_R2 = {'page': 6, 'rect': (80, 672, 465, 692),
       'alt': 'The paper\'s second reaction for Q6(d): hydrogen-2, atomic number 1, plus hydrogen-3, atomic number 1, '
              'gives helium-4, atomic number 2, plus a neutron, mass number 1 and atomic number 0, plus energy.'}

# Q9: the titration the paper describes above (c), which (d) and (e) use.
_Q9 = ['A 0.30 M solution of NaOH was titrated against 20.0 cm3 of a solution of acid HX using the apparatus shown in '
       'Figure 16.',
       'The balanced equation for the reaction that occurred is: HX + NaOH → NaX + H2O',
       'A number of pH readings, and the corresponding volumes of NaOH solution added to the acid in the beaker, are '
       'shown in the table.']

_Q11 = 'Consider the hydrocarbons X = C4H10, Y = but-2-ene and Z = C6H6.'

# Figure 12, the three panels Q6(c)(iii)-(v) point into (paper page 6), opened and looked at.
_FIG12 = {'page': 6, 'rect': (407, 342, 527, 644),
          'alt': 'Figure 12: three panels, one above another, each with straight wavefronts drawn as parallel vertical '
                 'bands and an arrow pointing right towards a barrier. In A the waves meet a narrow gap and curved '
                 'wavefronts spread out beyond it. In B they meet a gap and nothing is drawn beyond it. In C they meet '
                 'a barrier with two gaps, an arrow towards each, and nothing is drawn beyond it.'}


def _fig12(*asked):
    return [(k, v, k in asked) for k, v in (('A', 'the top panel, waves passing through a narrow gap'),
                                            ('B', 'the middle panel, waves approaching a gap, nothing drawn beyond'),
                                            ('C', 'the bottom panel, waves approaching a barrier with two gaps'))]


LEDGER = {
    # ---------------------------------------------------------------- Q1
    # Figure 2 is a photograph of a security mirror; the calculation does not need it.
    'Q1(f)': {'picture': False},
    # "circuit" reads as a figure: there is none.
    'Q1(l)': {'picture': False},
    # "6 or 2×3": the reason in words, "…6", or the two power formulas, "…3" each, "or" between them.
    'Q1(m)': {'rows': [('pt', [0, 1], 6, {'route': 'words', 'note': 0}),
                       ('pt', 3, 3, {'route': 'formulas'}), ('pt', 4, 3, {'route': 'formulas'})]},

    # ---------------------------------------------------------------- Q2
    # "2×3": three wordings side by side, "//" between them, each half "…3": each wording is a route. After "or" the
    # scheme gives velocity as two stacked fractions (lines 3 to 5, "s ds", "ₜ /", "dt", which the text layer garbles)
    # with the meaning of s: shown below, not made rows.
    'Q2(a)(i)': {'rows': [('pt', 0, 3, {'piece': 1, 'sep': '//', 'route': 'displacement'}),
                          ('pt', 1, 3, {'piece': 1, 'sep': '//', 'route': 'displacement'}),
                          ('pt', 0, 3, {'piece': 2, 'sep': '//', 'route': 'distance'}),
                          ('pt', 1, 3, {'piece': 2, 'sep': '//', 'route': 'distance'}),
                          ('pt', 0, 3, {'piece': 6, 'sep': '/', 'route': 'speed'}),
                          ('pt', 1, 3, {'piece': 3, 'sep': '//', 'route': 'speed'})],
                 'note': 'The scheme also accepts the answer it prints after "or", shown below, priced 3 and 3.',
                 'solution': {'page': 8, 'rect': (52, 73, 545, 158),
                              'alt': 'The marking scheme\'s answer to Q2(a)(i): rate of change of / change over time in '
                                     '// rate of change of // speed /, …3; displacement // distance (from a point) in a '
                                     'given direction // in a given direction, …3; or s over t / ds over dt, …3; s is '
                                     'displacement or distance (from a point) in a given direction, …3.'}},
    # A drawing of the student's own apparatus: no printed figure is needed.
    'Q2(d)(i)': {'picture': False},
    # "2×3": the three methods side by side, "//" between them, each quantity "…3": each method is a route.
    'Q2(d)(ii)': {'rows': [('pt', 0, 3, {'piece': 1, 'sep': '//', 'route': 'pendulum'}),
                           ('pt', 1, 3, {'piece': 1, 'sep': '//', 'route': 'pendulum', 'note': 0}),
                           ('pt', 0, 3, {'piece': 2, 'sep': '//', 'route': 'free fall'}),
                           ('pt', 1, 3, {'piece': 2, 'sep': '//', 'route': 'free fall'}),
                           ('pt', 0, 3, {'piece': 3, 'sep': '//', 'route': 'light gates'}),
                           ('pt', 1, 3, {'piece': 3, 'sep': '//', 'route': 'light gates'})]},
    # "4, 2", closed by "first correct …4, second correct…2": every precaution the scheme lists, the three methods side
    # by side ("//" between them), each wrapped line joined to its own.
    'Q2(d)(iii)': {'rows': [('any', [0, 1, [2, 3], [4, 5], [6, 7], 8, 9], 2, [4, 2])],
                   'note': 'The scheme adds "[Marks can be awarded for information given clearly in diagram]".'},
    # "any one …3" of the three reasons; the fourth entry is "etc".
    'Q2(d)(v)': {'rows': [('any', [0, 1, 2], 1, [3])],
                 'note': 'The scheme adds "[Allow less percentage error …2]".'},

    # ---------------------------------------------------------------- Q3
    # "any one …3": the reasons the scheme lists, "/" between them.
    'Q3(a)(iii)': {'rows': [('any', [0, 1], 1, [3], {'sep': '/'})],
                   'note': 'The scheme adds "[Allow density low or collisions more elastic or collision time small]".'},
    # (c) and (d) read from Figure 5, printed above (b).
    'Q3(c)': {'stem': [_FIG5], 'picture': True},
    # Lines 0 and 1 are the axis labels of the scheme's sketch; its two criteria are the rows, and the sketch is shown.
    'Q3(d)(i)': {'rows': [('crit', 2, 3), ('crit', 3, 3)], 'stem': [_FIG5], 'picture': False,
                 'solution': {'page': 10, 'rect': (75, 606, 290, 726),
                              'alt': 'The marking scheme\'s sketch: Volume (m³) on the vertical axis against '
                                     'Temperature (K) on the horizontal axis, a straight line rising from the origin, '
                                     'dotted near the origin.'}},
    # "3, 2×3": the law's name, then its statement in words (two halves) or as a formula and its conditions, "or"
    # between them.
    'Q3(d)(ii)': {'picture': False,
                  'rows': [('pt', 0, 3), ('pt', 1, 3, {'route': 'words'}), ('pt', [2, 3], 3, {'route': 'words', 'note': 0}),
                           ('pt', 5, 3, {'route': 'formula'}), ('pt', 6, 3, {'route': 'formula', 'note': 1})]},
    # Line 1 ends on the start of a second route, a ratio of stacked fractions (lines 0 and 2): the row keeps the part
    # before it, and the working is shown.
    'Q3(e)(ii)': {'rows': [('pt', 1, 3, {'piece': 1, 'sep': '/ =',
                                         'note': 'The scheme also accepts the volumes worked as the ratio shown below.'}),
                           ('pt', 3, 3, {'note': 0})],
                  'solution': {'page': 11, 'rect': (52, 395, 545, 438),
                               'alt': 'The marking scheme\'s working for Q3(e)(ii): 50 × 10³ × V = 2.4 × 8.31 × '
                                      '242(.15) / (0.06 × 99 × 10³)/295(.15) = (50 × 10³ V)/242(.15), …3; 0.097 (m³) '
                                      '[0.1 to 0.097 m³], …3.'}},

    # ---------------------------------------------------------------- Q4
    # "Define (i) the refractive index, (ii) the critical angle, of a material.": the scheme prices each, "2×3" and
    # "2×3", a card each.
    'Q4(a)(i)': {'picture': False},
    'Q4(a)(ii)': {'picture': False},
    # Line 1 is the ratio of the sines as stacked fractions, garbled in the text layer; the value after the last
    # fraction is kept and the working is shown.
    'Q4(b)(i)': {'rows': [('pt', 1, 3, {'piece': 2, 'sep': '/ 0.80 /',
                                        'note': 'The scheme gives these 3 marks for the ratio of the sines, which it '
                                                'prints as the fractions shown below.'}),
                          ('pt', 2, 3, {'note': 0})],
                 'solution': {'page': 12, 'rect': (52, 216.5, 545, 252),
                              'alt': 'The marking scheme\'s working for Q4(b)(i): sin i over sin r / sin 53 over sin 35 '
                                     '/ 0.80 over 0.57 // sin i over sin r / sin 35 over sin 53 / 0.57 over 0.80 / '
                                     '0.7125, …3; n = 1.39 – 1.42 // 1/n = 0.7125 ⇒ n = 1.39 – 1.42, …3.'}},
    # The scheme's reprint adds its figure captions; a drawing, so its four lines are what it marks, and its completed
    # figure is shown.
    'Q4(b)(iii)': {'question': 'Copy the diagram and complete it to show the paths of rays R and Q after striking the '
                               'boundary.',
                   'rows': [('crit', 0, 3), ('crit', 1, 3), ('crit', 2, 3), ('crit', 3, 3)],
                   'solution': {'page': 12, 'rect': (85, 385, 450, 508),
                                'alt': 'The marking scheme\'s Figure 6 and Figure 6 completed: rays from the source S '
                                       'in the liquid strike the liquid-air boundary; in the completed figure ray R '
                                       'leaves into the air bent away from the normal, and ray Q is reflected back '
                                       'down into the liquid at the boundary.'}},
    # "6×1": the six sines the scheme prints in its reprint of the table's last row, each "1".
    'Q4(c)(i)': {'question': 'Copy and complete the last row of the table with sin r values correct to two decimal '
                             'places.',
                 'rows': [('rp', 1, 1, {'piece': 3, 'sep': ' ', 'note': 'For r = 14°.'}),
                          ('rp', 1, 1, {'piece': 4, 'sep': ' ', 'note': 'For r = 21°.'}),
                          ('rp', 1, 1, {'piece': 5, 'sep': ' ', 'note': 'For r = 27°.'}),
                          ('rp', 1, 1, {'piece': 6, 'sep': ' ', 'note': 'For r = 34°.'}),
                          ('rp', 1, 1, {'piece': 7, 'sep': ' ', 'note': 'For r = 39°.'}),
                          ('rp', 1, 1, {'piece': 8, 'sep': ' ', 'note': 'For r = 43°.'})],
                 'note': 'The scheme adds "[rounding to other than two decimal places (–3)] [each incorrect rounding '
                         '(–1)] [sines of radians correctly rounded …3]".',
                 'picture': True,
                 'solution': {'page': 13, 'rect': (95, 218, 525, 238),
                              'alt': 'The marking scheme\'s last row of the table: sin r 0, 0.24, 0.36, 0.45, 0.56, '
                                     '0.63, 0.68.'}},
    # The scheme reprints "Plot a graph of sini versus sinr".
    'Q4(c)(ii)': {'question': 'Draw a graph of sin i versus sin r (x-axis).',
                  'rows': [('crit', 0, 3), ('crit', 1, 3), ('crit', 2, 3), ('crit', 3, 3)],
                  'note': 'The scheme adds "[Max mark (9) if not on graph paper] [Max 9 for graph using sines of '
                          'radians from (i) above]".',
                  'picture': True,
                  'solution': {'page': 13, 'rect': (105, 306, 490, 530),
                               'alt': 'The marking scheme\'s graph of sin i, 0 to 1, against sin r, 0 to 0.8: the '
                                      'origin and six plotted points on a straight line through the origin.'}},
    'Q4(c)(iii)': {'question': 'What is the relationship between sin i and sin r shown in your graph?'},
    # "slope / sin i over sin r": the fraction is garbled in the text layer, so it is shown.
    'Q4(c)(iv)': {'question': 'How can the refractive index of the liquid be determined from the graph?',
                  'rows': [('pt', 1, 3, {'piece': 1, 'sep': '/',
                                         'note': 'The scheme also accepts the ratio of the sines, shown below.'})],
                  'solution': {'page': 13, 'rect': (52, 707.5, 545, 731),
                               'alt': 'The marking scheme\'s answer to Q4(c)(iv): slope / sin i over sin r, …3.'}},

    # ---------------------------------------------------------------- Q5
    # Line 0 and the formulas (lines 1 to 3, garbled stacked fractions) share one "…3": the words are the row, the
    # formulas are shown.
    'Q5(d)(ii)': {'rows': [('pt', [0, 2], 3, {'piece': 1, 'sep': '/ E = N',
                                              'note': 'The scheme also accepts any of the formulas shown below.'})],
                  'solution': {'page': 14, 'rect': (52, 631, 545, 668),
                               'alt': 'The marking scheme\'s answer to Q5(d)(ii): an emf or current is induced / '
                                      'electromagnetic induction / E = N dφ/dt / E = −N dφ/dt / E = dφ/dt / E = −dφ/dt '
                                      '/ E ∝ N dφ/dt / E ∝ −N dφ/dt, …3.'}},
    'Q5(d)(iii)': {'rows': [('pt', 0, 3), ('pt', 1, 3, {'note': 0})]},
    # A sketch: the scheme draws the graph and prints only its axis labels.
    'Q5(d)(iv)': {'rows': [('ask', 3, {'note': 'The scheme adds "[Axes need not be labelled]".'})],
                  'solution': {'page': 15, 'rect': (140, 76, 340, 152),
                               'alt': 'The marking scheme\'s graph: voltage against time, a row of four equal arches, '
                                      'each rising from zero to a peak and back to zero, all above the time axis.'}},

    # ---------------------------------------------------------------- Q6
    # "2×3 or 6": the definition in words, each line's "// F ×" and "/ s" being the formula "(W =) Fs" set beside them,
    # or the formula alone, "…6".
    'Q6(a)(i)': {'rows': [('pt', 0, 3, {'piece': 1, 'sep': '//', 'route': 'words'}),
                          ('pt', 1, 3, {'piece': 1, 'sep': '/', 'route': 'words'}),
                          ('pt', 3, 6, {'route': 'formula'})]},
    # (ii) "power" "3", then the letter's unnumbered asks before the paper's (18): the vector quantities "2×3" and the
    # energies "3", a card each. The power's formula is a garbled stacked fraction: shown.
    'Q6(a)(ii)': {'split': [
        {'stem': ['Define'], 'question': 'power.', 'topic': _P + '0-10',
         'rows': [('pt', 0, 3, {'piece': 1, 'sep': '/ P =',
                                'note': 'The scheme also accepts the formula shown below.'})],
         'solution': {'page': 16, 'rect': (52, 204.5, 545, 230),
                      'alt': 'The marking scheme\'s answer to Q6(a)(ii): rate of doing work / rate of using energy / P '
                             '= W/t = E/t, …3.'}},
        {'question': 'Which of the following are vector quantities? displacement mass energy force power',
         'topic': _P + '0-1',
         'rows': [('pt', 2, 3), ('pt', 3, 3, {'note': 0})]},
        {'question': 'As an object falls towards the surface of the Earth, what is the relationship between its '
                     'potential energy and its kinetic energy?',
         'rows': [('pt', [4, 5], 3, {'note': 1})]}],
        'picture': False},
    # Line 0's "F = W" over line 1's "s" is a stacked fraction: the first formula is kept, the working shown.
    'Q6(a)(iv)': {'rows': [('pt', 0, 3, {'piece': 1, 'sep': '/',
                                         'note': 'The scheme also accepts the formula rearranged, shown below.'}),
                           ('pt', 2, 3, {'note': 0})],
                  'solution': {'page': 16, 'rect': (52, 550.5, 545, 592),
                               'alt': 'The marking scheme\'s working for Q6(a)(iv): W = F × s / F = W/s, …3; (F =) '
                                      '117.6 ÷ 0.6 = 196 N, …3.'}},
    # (iii) "1" before the paper's (21); then the two asks the scheme prices together, "9, 3", closed by "first
    # correct…9, second correct …3", before the paper's (12): one card, its two ways of telling the rods apart each a
    # route of the menu.
    'Q6(b)(iii)': {'split': [
        {'stem': ['Describe and explain what happens when each of the following is brought near the cap of a '
                  'positively-charged electroscope like that shown in Figure 11:'],
         'question': 'an uncharged plastic rod.', 'rows': [('pt', [0, 1], 1)]},
        {'question': 'Describe how an electroscope can be used to distinguish between an insulating rod and a '
                     'conducting rod. What happens when a person touches the cap of a positively-charged electroscope?',
         'rows': [('any', [[2, 3, 4], 10], 2, [9, 3], {'route': 'touch'}),
                  ('any', [[6, 7, 8, 9], 10], 2, [9, 3], {'route': 'connect'})],
         'note': 'The scheme prices the two answers "first correct…9, second correct …3", and prints two ways of '
                 'telling the rods apart, "or" between them.',
         'picture': False}]},
    # "Define (i) wavelength, (ii) frequency, of a light wave." then the calculation: "2×3" and "4×3" before the
    # paper's (21), a card each.
    'Q6(c)(ii)': {'split': [
        {'stem': ['Define'], 'question': 'frequency, of a light wave.', 'rows': [('pt', 0, 3), ('pt', 1, 3)]},
        {'question': 'Calculate the wavelength of an ultraviolet wave whose photons have an energy of 2.0 × 10–18 J.',
         'rows': [('pt', 2, 3), ('pt', 3, 3), ('pt', 4, 3), ('pt', 5, 3, {'note': 0})]}]},
    # (iii)-(v) each point into Figure 12's panels A, B and C: the paper's figure (p6), looked at, its letters decoded
    # (the build needs it for (iv)'s "part B").
    'Q6(c)(iii)': {'stem': ['Study Figure 12 and'], 'picture': False, 'qfigure': dict(_FIG12, labels=_fig12('A'))},
    'Q6(c)(iv)': {'stem': ['Study Figure 12 and'], 'rows': [('crit', 0, 3), ('crit', 1, 3)],
                  'picture': False, 'qfigure': dict(_FIG12, labels=_fig12('A', 'B')),
                  'solution': {'page': 18, 'rect': (100, 360, 530, 490),
                               'alt': 'The marking scheme\'s Figure 12 B, incomplete: straight wavefronts and an arrow '
                                      'approaching a gap in a barrier; and Figure 12 B, completed: past the gap the '
                                      'wavefronts spread out as curved arcs.'}},
    'Q6(c)(v)': {'stem': ['Study Figure 12 and'], 'picture': False, 'qfigure': dict(_FIG12, labels=_fig12('C'))},
    # The letter's three asks before the paper's (18), each with its own tariff ("3×3", "3", "6"): a card each, the
    # first two with the reaction they ask about (its nuclides are lost in the text layer: shown as a crop; the paper
    # prints it between the first two asks, so the reader's own cut refuses).
    'Q6(d)': {'split': [
        {'question': 'Identify X, y and z in the nuclear reaction:', 'rows': [('pt', 0, 3), ('pt', 1, 3), ('pt', 2, 3)],
         'qfigure': _R1},
        {'question': 'Identify the type of nuclear reaction involved.', 'rows': [('pt', 3, 3)], 'qfigure': _R1},
        {'question': 'Explain what is meant by mass-energy conservation.', 'rows': [('pt', [4, 5], 6)]}],
        'picture': False},
    # (i) "3×3" and (ii) (no tariff printed; "…3" twice), each on the second reaction, shown as a crop.
    'Q6(d)(i)': {'stem': ['Consider the following nuclear reaction:'], 'picture': False, 'qfigure': _R2},
    'Q6(d)(ii)': {'stem': ['Consider the following nuclear reaction:'], 'picture': False, 'qfigure': _R2},

    # ---------------------------------------------------------------- Q7
    # The scheme reprints "... in 250 cm³."
    'Q7(e)': {'question': 'Calculate the molarity of a sodium carbonate solution containing 13.25 g Na2CO3 in 250 cm3 '
                          'of solution.'},
    # Figure 13 is a photograph of the splint in the flame; neither part needs it.
    'Q7(h)': {'picture': False},
    # The equation (line 0) and the scheme's two criteria under it, "formulae …3" and "balancing …3".
    'Q7(l)': {'rows': [('pt', 0, 3, {'note': 'The scheme gives these 3 marks for the formulae.'}), ('crit', 2, 3)]},
    # "any one …6" of the harms, "/" between them, the wrapped lines joined.
    'Q7(m)': {'rows': [('any', [[0, 1, 2, 3]], 1, [6], {'sep': '/'})]},
    # The name or the structure, "…6": the three structures are drawn, so they are shown.
    'Q7(o)': {'rows': [('pt', 0, 6, {'piece': 1, 'sep': '/', 'note': 0})],
              'note': 'The scheme also accepts the structure drawn in any of the three ways shown below.',
              'solution': {'page': 21, 'rect': (52, 567, 548, 648),
                           'alt': 'The marking scheme\'s answer to Q7(o): methyl ethanoate / the structure H3C–C(=O)–O–'
                                  'CH3 / the same as a skeletal formula / the full structure with every H drawn, …6.'}},

    # ---------------------------------------------------------------- Q8
    # "Define (i) atomic number, (ii) mass number.": the scheme prices each, "3" and "3", a card each.
    'Q8(a)(i)': {'picture': False},
    'Q8(a)(ii)': {'picture': False},
    # "periodic table" reads as a table: there is none.
    'Q8(b)': {'picture': False},
    # "Write the (s, p, etc) electron configuration for (i) neon, (ii) bromine.": "3" and "2×3", a card each; the
    # question after (ii), "How many ...?", "3", is carded with (ii).
    'Q8(d)(i)': {'picture': False},
    'Q8(d)(ii)': {'split': [
        {'stem': ['Write the (s, p, etc) electron configuration for'], 'question': 'bromine.', 'roman': 'ii',
         'rows': [('pt', 0, 3), ('pt', 1, 3, {'note': 0})]},
        # (The census holds Q8(d) whole, (i) and (ii) printed inside its sentence: the ask after them is the letter's.)
        {'question': 'How many atomic orbitals are occupied by electrons in a neon atom?', 'rows': [('pt', 2, 3)],
         'at': 'Q8(d)'}],
        'picture': False},
    # "any one …6" of the reasons, "/" between them, the wrapped lines joined. Figure 15 is a photograph of sodium in
    # water that no part needs.
    'Q8(e)(i)': {'rows': [('any', [[0, 1, 2, 3]], 1, [6], {'sep': '/'})], 'picture': False,
                 'note': 'The scheme adds "[high up electrochemical or activity series ….3]".'},
    'Q8(e)(ii)': {'picture': False},
    'Q8(e)(iii)': {'rows': [('any', [[0, 1, 2]], 1, [3], {'sep': '/'})], 'picture': False,
                   'note': 'The scheme adds "[Accept opposite statements about chlorine.]".'},
    'Q8(e)(iv)': {'picture': False},

    # ---------------------------------------------------------------- Q9
    # Two routes, "or" between them; line 3 ends on a stray "/".
    'Q9(b)(i)': {'rows': [('pt', 0, 3, {'route': 'dissociation'}), ('pt', 1, 3, {'route': 'dissociation'}),
                          ('pt', 3, 3, {'piece': 1, 'sep': ' /', 'route': 'proton'}), ('pt', 4, 3, {'route': 'proton'})]},
    # The scheme reprints "Plot a graph ... 4×3"; the graph is drawn from the paper's table, so its page is shown, and
    # line 2 runs on into line 3's criterion ("/" between them).
    'Q9(d)': {'question': 'Draw a graph of pH (y-axis) against the volume of NaOH added.', 'stem': _Q9,
              'rows': [('crit', 0, 3), ('crit', 1, 3), ('crit', [2, 3], 3), ('crit', 4, 3, {'note': 0})],
              'picture': True,
              'solution': {'page': 25, 'rect': (52, 42, 550, 392),
                           'alt': 'The marking scheme\'s graph of pH, 0 to 14, against Volume NaOH (cm³), 0 to 40: the '
                                  'pH rises slowly from 2.6 to about 6, rises steeply near 21 cm³ to about 11, then '
                                  'levels off near 13; beside it the table of volumes and pH values, the seven rows '
                                  'from 20.0 to 23.0 cm³ shaded.'}},
    'Q9(e)(ii)': {'stem': _Q9 + ['The end point of the titration corresponds to the sharp rise in pH on the graph.']},

    # ---------------------------------------------------------------- Q10
    # The equation is in the stem; there is no figure.
    'Q10(a)(i)': {'picture': False},
    'Q10(a)(ii)': {'picture': False},
    'Q10(a)(iii)': {'picture': False},
    # The answer, "Fe₂O₃ …3", is set in the reprint's type (read as its second line).
    'Q10(a)(iv)': {'question': 'Identify the oxidising agent in the reaction.', 'rows': [('rp', 1, 3)],
                   'picture': False},
    'Q10(b)(i)': {'picture': False},
    # "these metals" are the list in (i).
    'Q10(b)(ii)': {'stem': ['List Cu, Pb, Al, Fe, K and Au in order of decreasing ease of oxidation.'], 'picture': False},
    # Each line ends on the dotted leader before its mark ("no …").
    'Q10(b)(iii)': {'rows': [('pt', 0, 3, {'piece': 1, 'sep': '…'}), ('pt', [1, 2], 3, {'piece': 1, 'sep': '…', 'note': 0})]},
    # A drawing: the scheme's two criteria are the rows, its diagram is shown.
    'Q10(c)(i)': {'picture': False, 'rows': [('crit', 0, 3), ('crit', 1, 3, {'note': 0})],
                  'solution': {'page': 28, 'rect': (412, 80, 505, 250),
                               'alt': 'The marking scheme\'s diagram: a crucible of molten lead bromide heated by a '
                                      'Bunsen burner, two electrodes dipping into it, wired through a battery and a '
                                      'bulb.'}},
    # (iii) and (iv) (the scheme prints (iv) as "(ii)" again, p28; read as (iv) since reader pass 4) work from the
    # current the paper states above (iii).
    'Q10(c)(iii)': {'stem': ['A current of 1.5 A flowed for 12 minutes through a sample of molten PbBr2.']},
    'Q10(c)(iv)': {'stem': ['A current of 1.5 A flowed for 12 minutes through a sample of molten PbBr2.']},

    # ---------------------------------------------------------------- Q11
    'Q11(a)(i)': {'split': 'asks'},
    # "2×3", "3", "3": the names of X and Z, the structure of Y (drawn: lines 2's "(Y =)" is its label), and why Z
    # should not be used, a card each.
    'Q11(a)(ii)': {'split': [
        {'question': 'Give the IUPAC names for X and Z.', 'rows': [('pt', 0, 3), ('pt', 1, 3)]},
        {'question': 'Draw a structure for Y.', 'rows': [('ask', 3)],
         'solution': {'page': 29, 'rect': (180, 226, 490, 306),
                      'alt': 'The marking scheme\'s structures for Y, but-2-ene, joined by "/": two skeletal formulas '
                             'with the double bond drawn, one trans and one cis; CH3CHCHCH3; and H3C–CH=CH–CH3.'}},
        {'question': 'Why should Z not be used in a school laboratory?', 'rows': [('pt', 3, 3)]}]},
    # "(i) X, (ii) Y" are printed inside the sentence and priced together, "4×3" (four items for two romans: not laid
    # one to one), one card for the span (i)-(ii), with the paper's words.
    'Q11(b)(i)': {'question': 'A few drops of dilute, acidified KMnO4 are shaken in a test-tube containing (i) X, (ii) Y. '
                              'State and explain what is observed in each case.',
                  'stem': [_Q11]},
    'Q11(c)(i)': {'rows': [('pt', 0, 5, {'note': 0})]},
    # (ii)'s product ("5") and the three asks the paper prints after it, each with its own tariff: the classification
    # ("2×3", its answers labelled "(i):" and "(ii):"), the reaction that needs a catalyst ("1"; the scheme rewords the
    # paper's "occurs only very slowly without a catalyst") and the catalyst ("1"). A card each; the last three are
    # asked of both reactions.
    'Q11(c)(ii)': {'split': [
        {'question': 'Br2 and C6H6.', 'rows': [('pt', 0, 5, {'note': 0})]},
        {'stem': [_Q11, 'Name the main organic product of the reaction between (i) Br2 and but‐2‐ene, (ii) Br2 and '
                           'C6H6.'],
         'question': 'Classify each of these reactions as an addition or a substitution reaction.',
         'rows': [('pt', 1, 3), ('pt', 2, 3)]},
        {'stem': [_Q11, 'Name the main organic product of the reaction between (i) Br2 and but‐2‐ene, (ii) Br2 and '
                           'C6H6.'],
         'question': 'Which one of these reactions occurs only very slowly without a catalyst?',
         'rows': [('pt', 3, 1)]},
        {'stem': [_Q11, 'Name the main organic product of the reaction between (i) Br2 and but‐2‐ene, (ii) Br2 and '
                           'C6H6.', 'Which one of these reactions occurs only very slowly without a catalyst?'],
         'question': 'Identify the catalyst involved.', 'rows': [('pt', 4, 1)]}]},
    # Three asks, each with its own tariff ("3", "2×3", "2×3"), before the paper's (15): a card each. Lines 11 to 15
    # are the labels of the drawing, shown.
    'Q11(d)': {'split': [
        {'stem': [], 'question': 'What is a functional group?', 'rows': [('pt', [0, 1], 3)]},
        {'stem': [], 'question': 'What is a homologous series?', 'rows': [('any', [2, 3, 4, 5, 6, 7], 2, [3, 3])]},
        {'stem': [], 'question': 'Draw the structure of the second member of the aldehyde homologous series showing '
                                 'all of its bonds.',
         'rows': [('crit', 9, 3), ('crit', 10, 3)],
         'note': 'The scheme adds "[Hs need not be shown explicitly.][incorrect aldehyde …3]".',
         'solution': {'page': 30, 'rect': (52, 278, 300, 385),
                      'alt': 'The marking scheme\'s structure of ethanal: a carbon with three H atoms bonded to '
                             'it, joined to a second carbon bonded to an H and double-bonded to an O.'}}]},

    # ---------------------------------------------------------------- Q12
    # The underline is lost in the text; the paper's sentence is shown with it. Figure 17 is a photograph of smog.
    'Q12(a)(i)': {'picture': False,
                  'qfigure': {'page': 11, 'rect': (80, 75, 395, 92),
                              'alt': 'The paper\'s sentence for Q12(a): Ozone (O3) and oxygen (O2) are allotropes. The '
                                     'word allotropes is underlined.'}},
    'Q12(a)(ii)': {'picture': False},
    'Q12(a)(iii)': {'picture': False},
    'Q12(a)(iv)': {'picture': False},
    # Five asks, "2", "2×4", "2×2", "2×2", then "2" and "2" for the conductor and its "Explain.", which only explains
    # it: five cards. The first card shows the paper's sentence with "transition element" underlined.
    'Q12(b)': {'split': 'asks', 'picture': False,
               'groups': [{'topic': _P + '8-0',
                           'qfigure': {'page': 11, 'rect': (80, 304, 535, 322),
                                       'alt': 'The paper\'s sentence for Q12(b): Nickel is a transition element; its '
                                              'metallic crystalline structure is shown in Figure 18. The words '
                                              'transition element are underlined.'}},
                          {'topic': _P + '8-0'}, {}, {}, {}]},
    # "3×2", "4×3", "2", "2": Hess's law, the calculation, exothermic or endothermic, and a use for the hydrogen, a card
    # each.
    'Q12(c)': {'split': 'asks', 'picture': False, 'groups': [{}, {}, {}, {'topic': _P + '8-5'}]},
    # "3", "4, 2", "2", "2×1": the polarity, the dot and cross diagram (drawn, shown), the non-polar molecule, and the
    # solubility with its reason, a card each. Line 10 is "Blank Page".
    'Q12(d)(ii)': {'split': [
        {'stem': ['Explain how electronegativity values can be used to predict'],
         'question': 'the polarity of a single covalent bond formed between two atoms.',
         'rows': [('pt', [0, 1, 2], 3)]},
        {'question': 'Draw a dot and cross diagram to show the bonding in a molecule of tetrachloromethane (CCl4).',
         'rows': [('crit', 3, 4), ('crit', 4, 2)],
         'solution': {'page': 34, 'rect': (70, 262, 420, 380),
                      'alt': 'The marking scheme\'s two dot and cross diagrams of CCl4, joined by "/": a central C '
                             'circle overlapping four Cl circles, a dot and a cross in each overlap; and C with four Cl '
                             'atoms around it, each sharing a dot and a cross with C, each Cl with three more pairs.'}},
        {'question': 'Why is the CCl4 molecule non-polar while the C–Cl bonds it contains are slightly polar?',
         'rows': [('pt', [5, 6], 2)]},
        {'question': 'Explain whether you would expect CCl4 to be water soluble.',
         'rows': [('pt', 7, 1), ('pt', [8, 9], 1)]}],
        'picture': False},
}

# Topics the vocabulary files plainly wrong (by the ask's own words).
_TOPICS = {
    'Q1(b)': '0-9',         # kinetic energy
    'Q1(f)': '5-1',         # a convex mirror
    'Q1(g)': '1-3',         # Brownian motion
    'Q1(m)': '6-12',        # power lost in the cables
    'Q2(d)(i)': '0-4', 'Q2(d)(ii)': '0-4', 'Q2(d)(iii)': '0-4', 'Q2(d)(iv)': '0-4', 'Q2(d)(v)': '0-4',  # measuring g
    'Q3(c)': '1-3', 'Q3(d)(i)': '1-3', 'Q3(d)(ii)': '1-3', 'Q3(e)(i)': '1-3', 'Q3(e)(ii)': '1-3',     # the gas laws
    'Q5(a)': '6-11',        # Ohm's law
    'Q5(c)(i)': '6-8',      # the current in a bulb
    'Q6(a)(i)': '0-8', 'Q6(a)(iv)': '0-8',                         # work
    'Q6(a)(v)': '0-4',      # the mass from its weight
    'Q6(c)(iii)': '3-1', 'Q6(c)(iv)': '3-1', 'Q6(c)(v)': '3-1',    # diffraction and interference of waves
    'Q7(f)': '8-1',         # the shapes of molecules
    'Q7(h)': '8-0',         # flame tests
    'Q7(j)': '8-2',         # limewater, a base
    'Q10(a)(i)': '8-3', 'Q10(a)(ii)': '8-3', 'Q10(a)(iii)': '8-3', 'Q10(a)(iv)': '8-3',  # oxidation and reduction
    'Q10(b)(iii)': '8-3', 'Q10(b)(v)': '8-3',                       # displacement, corrosion
    'Q12(a)(i)': '8-1',     # allotropes
}
for _k, _v in _TOPICS.items():
    LEDGER.setdefault(_k, {})['topic'] = _P + _v

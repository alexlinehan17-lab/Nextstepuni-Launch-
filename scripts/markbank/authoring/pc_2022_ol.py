"""Physics and Chemistry 2022 Ordinary Level: the units the scheme's cells do not settle on their own.

Read against the scheme (2022-ol.pdf, 36 pages, marking pages 6 to 32, the older layout: the question reprinted in
bold with its tariff at the right margin, each answer line priced at its end "…3") and the paper (12 pages), each
region rendered and looked at on 10 December 2026. Every row is a line, or a piece of a line, the scheme prints;
every mark is the scheme's cell.

Lists closed by "first correct …5, second correct …1" are the reader's menus and are kept: the first correct answer
earns the first addend, whichever it is. Where the scheme prints two or three wordings side by side, "//" between
them, and prices each half at a fixed mark ("…4", "…3"), each wording is a route.

Reader pass 3 (10 Dec 2026): Q3(a)'s second law, Q4(c), Q7(q) and Q9(a) are read by the reader now, and the check
reads every mark the paper prints, so no TOTALS. Parts holding several asks each priced with its own tariff are one
card per ask (ruling of 10 Dec 2026): 'split': 'asks' where the reader cuts them on its own, a 'split' list where the
ledger gives each card's words and rows.
"""
# Q12(c)'s opening, the soda bread and its equation: the stem of each of its asks.
_BREAD = ['Figure 24 shows a loaf of Irish soda bread made from a recipe which includes the ingredients bread soda and '
          'buttermilk.',
          'Lactic acid (C3H6O3) in the buttermilk reacts with the sodium hydrogencarbonate (NaHCO3) in the bread soda '
          'according to the following balanced equation: C3H6O3 + NaHCO3 → C3H5O3Na + H2O + CO2',
          'The carbon dioxide produced in the reaction above is trapped in the unbaked bread dough in small bubbles.']

_MOMENTUM = 'The scheme adds "[rate of change of momentum proportional to applied force, allow …6]" and ' \
            '"[principle of conservation of energy, allow …(6)]".'

LEDGER = {
    # ---------------------------------------------------------------- Q1 --
    # Figure 1 is a photograph of the kettlebell; the ask does not need it.
    'Q1(c)': {'picture': False},
    # The scheme draws the diffraction; the paper prints no figure for (d).
    'Q1(d)': {'picture': False,
              'solution': {'page': 6, 'rect': (320, 338, 455, 438),
                           'alt': 'The marking scheme\'s diagram: straight parallel wavefronts with an arrow '
                                  'travelling right towards a barrier with a narrow gap; past the gap the waves '
                                  'spread out as curved wavefronts centred on the gap.'}},
    # The statement's two blanks, "first correct …5, second correct …1"; lines 0 and 1 are the statement reprinted.
    'Q1(l)': {'question': 'Copy and complete the following statement of Coulomb’s law: “The force between two point '
                          'charges is proportional to the . . . . . . . . . . of the charges and inversely proportional '
                          'to the square of the . . . . . . . . . . between them.”',
              'rows': [('any', [2, 3], 2, [5, 1])],
              'note': 'The scheme adds "[Formula …3]".'},
    'Q1(o)': {'solution': {'page': 7, 'rect': (240, 534, 522, 652),
                           'alt': 'The marking scheme\'s Figure 3 completed: the bar magnet, N on the left and S on '
                                  'the right, with curved field lines looping from the N end round to the S end above '
                                  'and below the magnet, and lines spreading out from each end, arrows pointing away '
                                  'from N and towards S.'}},
    # Line 2, "[Allow 25% ….6][Allow T1/2 = ln2/λ ....5]", is the scheme's allowances (a formula among them): shown.
    'Q1(q)': {'rows': [('pt', 0, 5), ('pt', 1, 1, {'note': 'The scheme\'s allowances, printed under its answer, are '
                                                           'shown below.'})],
              'solution': {'page': 8, 'rect': (52, 84, 545, 130),
                           'alt': 'The marking scheme\'s answer to Q1(q): (16 days =) 2 half-lives …5; one quarter '
                                  '…1; then its allowances: allow 25% for 6 marks, and allow the half-life written as '
                                  'ln 2 over lambda for 5 marks.'}},

    # ---------------------------------------------------------------- Q2 --
    # The menu's note is not carried by the reader.
    'Q2(a)(i)': {'note': 'The scheme adds "[change of speed or getting faster ….3]".'},
    # Figure 4 is a photograph of the hippopotamus and her calf; no part needs it.
    'Q2(b)(i)': {'picture': False},
    'Q2(b)(ii)': {'picture': False},
    'Q2(b)(iii)': {'picture': False},
    # Figure 4 is a photograph of the hippopotamus and her calf; no part needs it. (iv): the kinetic energy ("5, 1") and
    # why it increased ("6"), a card each.
    'Q2(b)(iv)': {'split': 'asks', 'picture': False},
    # "Did these two animals have the same kinetic energy ...?" ("3") and its reason ("6"), a card each.
    'Q2(c)(ii)': {'split': 'asks'},
    # Q3(a): "What is meant by the underlined term?" ("5, 1", a menu) and "State the laws of refraction of light." ("2×3,
    # 6": Snell's law in two routes, 3 + 3 each, and the same-plane law, 6), a card each. Route A's "sin i / sin r" is a
    # stacked fraction the text layer sets as two lines ("sini", "sinr"): its row joins them and the scheme is shown.
    'Q3(a)': {'split': [
        {'question': 'What is meant by the underlined term?', 'rows': [('any', [0, 1], 2, [5, 1])],
         'stem': ['Figure 5 shows a pair of convex lenses in reading glasses being used to magnify text. Reading '
                  'glasses are an application of the refraction of light.'],
         'note': 'The scheme adds "[Reflection instead of refraction …3]".',
         'qfigure': {'page': 3, 'rect': (105, 396, 380, 428),
                     'alt': 'The paper\'s sentence for Q3(a): Reading glasses are an application of the refraction of '
                            'light. The words refraction of light are underlined.'}},
        {'question': 'State the laws of refraction of light.',
         'rows': [('pt', [3, 4], 3, {'route': 'A', 'note': 'The scheme writes sin i over sin r, shown below.'}),
                  ('pt', 5, 3, {'route': 'A'}),
                  ('pt', 7, 3, {'route': 'B'}), ('pt', 8, 3, {'route': 'B', 'note': 1}), ('pt', 10, 6, {'note': 2})],
         'solution': {'page': 11, 'rect': (52, 178, 545, 395),
                      'alt': 'The marking scheme\'s laws of refraction: sin i over sin r = constant / = k or n or µ or '
                             'constant, …3 …3; or sine of angle of incidence proportional to // sin i is proportional to '
                             'sine angle of refraction // sin r, …3 …3; its notes; and the incident ray or beam, the '
                             'refracted ray or beam and the normal in the same plane, …6, with its notes.'}}],
        'picture': False, 'topic': 'physics-and-chemistry-5-2'},
    # ---------------------------------------------------------------- Q3 --
    # The redrawn rays ("5, 1", the scheme's drawing shown), the point X ("6") and the experiment ("3×3"), a card each.
    'Q3(b)': {'split': 'asks', 'groups': [{'solution': {'page': 11, 'rect': (300, 462, 508, 552),
                           'alt': 'The marking scheme\'s Figure 6 completed: five parallel rays with arrowheads '
                                  'travel right into the convex lens, then converge to the point X beyond it and '
                                  'spread out again.'}}, {}, {}]},
    # The completed Figure 7 ("2×3", the scheme's drawing shown) and the difference between the images ("9").
    'Q3(c)': {'split': 'asks', 'groups': [{'solution': {'page': 12, 'rect': (312, 106, 550, 184),
                           'alt': 'The marking scheme\'s Figure 7 completed: an upright object arrow at O on the '
                                  'principal axis, left of a convex lens, with a point X marked on the axis right of '
                                  'the lens. A ray from the arrow\'s tip runs parallel to the axis to the lens and is '
                                  'refracted down through X; a second ray from the tip passes straight through the '
                                  'centre of the lens. They meet below the axis on the right, where a dotted line '
                                  'down from the axis marks the inverted, larger image.'}}, {}]},
    # ---------------------------------------------------------------- Q4 --
    # Figure 9 is a photograph of the two thermometers; no part needs it. The Kelvin temperature ("6") and a disadvantage
    # of mercury ("6"), a card each.
    'Q4(a)': {'split': 'asks', 'picture': False},
    'Q4(b)': {'picture': False},
    # Q4(c) is left as a PROBLEM: "first correct …9, second correct …9, third correct …6" prices (i)'s "0", (ii)'s
    # "100" and the difference "8.2 cm" together, and the reader's joint card is refused because (ii)'s further ask
    # ("Calculate the length ...", "5, 1") is counted in the parts' tariffs. A ledger row cannot reach two units.

    # ---------------------------------------------------------------- Q5 --
    # Figure 10 is a photograph of an mcb and a fuse; the asks do not need it. Two other effects ("6, 3") and how the fuse
    # works ("5, 1"), a card each.
    'Q5(a)': {'split': 'asks', 'picture': False},
    # Lines 0 and 1 are the table reprinted; the five criteria are "5×3", the reading "3". The scheme draws the graph.
    'Q5(b)': {'rows': [('crit', 2, 3), ('crit', 3, 3), ('crit', 4, 3), ('crit', 5, 3),
                       ('crit', 6, 3, {'note': 'The scheme adds "[Allow 9 (max) if graph paper not used.]" and "[No '
                                               'penalty if axes reversed]."'}),
                       ('pt', 7, 3, {'note': 'The scheme adds "[Allow …3 for correct use of graph at 15 minutes '
                                             'without giving numerical reading from energy axis]" and "[no unit or '
                                             'incorrect unit (–1)]".'})],
              'solution': {'page': 14, 'rect': (236, 308, 486, 657),
                           'alt': 'The marking scheme\'s graph: energy (kW h) on the y-axis from 0 to 2.4 against '
                                  'time (minutes) on the x-axis from 0 to 60, with six points at (0, 0), (10, 0.4), '
                                  '(20, 0.8), (30, 1.2), (45, 1.8) and (60, 2.4) joined by a straight line.'}},

    # ---------------------------------------------------------------- Q6 --
    # Three wordings side by side, each half "…4": each is a route.
    'Q6(a)': {'rows': [('pt', 0, 4, {'piece': 1, 'route': 'A'}), ('pt', 1, 4, {'piece': 1, 'route': 'A'}),
                       ('pt', 0, 4, {'piece': 2, 'route': 'B'}), ('pt', 1, 4, {'piece': 2, 'route': 'B'}),
                       ('pt', 0, 4, {'piece': 3, 'route': 'C'}), ('pt', 1, 4, {'piece': 3, 'route': 'C'}),
                       ('pt', 2, 1, {'note': _MOMENTUM})]},
    # "Calculate" is printed once above (i) after Figure 12; the reader's lift of the lead-in stops before it.
    'Q6(a)(i)': {'lead': ['Calculate']},
    'Q6(a)(ii)': {'lead': ['Calculate']},
    'Q6(a)(iii)': {'lead': ['Calculate']},
    'Q6(a)(iv)': {'lead': ['Calculate']},
    # The matching ("10, 6, 5×1": "first correct …10, second correct …6, others correct …5×1") and the demonstration
    # ("2×5, 2×1"), a card each. The scheme's completed table is not read as lines, so the matching's options are the
    # seven terms of the paper's list (reprint lines 10 and 11), shown with the paper's table and the scheme's answer.
    'Q6(c)': {'split': [
        {'stem': ['Consider the descriptions in the table about electromagnetic induction.'],
         'question': 'In your answerbook match each term below with its description (A, B, C, D, E, F or G) in the '
                     'table. alternating direct dynamo farad negative transformer volt',
         'rows': [('rpwords', [(10, 1), (10, 2), (10, 3), (10, 4), (11, 1), (11, 2), (11, 3)], 7,
                   [10, 6, 1, 1, 1, 1, 1])],
         'note': 'The scheme prices the matching "first correct …10, second correct …6, others correct …5×1".',
         'qfigure': {'page': 6, 'rect': (98, 70, 540, 279),
                     'alt': 'The paper\'s table for Q6(c): seven descriptions lettered A to G. A, S.I. unit named after '
                            'the scientist who discovered electromagnetic induction; B, a device that uses '
                            'electromagnetic induction to change the size of an alternating voltage; C, type of current '
                            'in a wire that gives rise to a steady magnetic field; D, type of charge on a subatomic '
                            'particle carrying a current in a metallic conductor; E, S.I. unit used to measure the size '
                            'of an induced voltage; F, a device that converts mechanical energy into electrical energy; '
                            'G, type of current which is detected by the oscillation of a galvanometer needle.'},
         'solution': {'page': 18, 'rect': (80, 388, 462, 491),
                      'alt': 'The marking scheme\'s completed matching, as two tables. By letter: A farad, B '
                             'transformer, C direct, D negative, E volt, F dynamo, G alternating. By term: alternating '
                             'G, direct C, dynamo F, farad A, negative D, transformer B, volt E.'}},
        {'question': 'Describe how you could demonstrate electromagnetic induction.',
         'rows': [('pt', 1, 5),
                  ('pt', 2, 5, {'piece': 1, 'route': 'A'}), ('pt', 3, 1, {'piece': 1, 'route': 'A'}),
                  ('pt', 2, 5, {'piece': 2, 'route': 'B'}), ('pt', 3, 1, {'piece': 2, 'route': 'B'}),
                  ('pt', 4, 1, {'note': 0})], 'picture': False}],
        'topic': 'physics-and-chemistry-6-16'},
    # (d): the diagram ("2×6"), the test for a negative rod ("5, 1"), the charge on X ("6") and why ("3"), the charge
    # on Y after earthing ("6"): a card each, cut by the reader.
    'Q6(d)': {'split': 'asks'},
    # ---------------------------------------------------------------- Q7 --
    'Q7(a)': {'rows': [('crit', 0, 6, {'note': 0})],
              'solution': {'page': 20, 'rect': (426, 80, 476, 186),
                           'alt': 'The marking scheme\'s drawing of a p-orbital: a dumbbell, two shaded lobes meeting '
                                  'at a point, one above the other.'}},
    # Figure 15 is a picture of graphene; the ask does not need it.
    'Q7(b)': {'picture': False},
    # The list is printed in the ask's own words.
    'Q7(c)': {'picture': False},
    'Q7(g)': {'picture': False},
    # One line of accepted answers, "any one…. 6".
    'Q7(h)': {'rows': [('pt', 0, 6, {'note': 'The scheme prices this "any one…. 6".'})]},
    # The scheme reprints "in terms of electron transfer"; the lift stopped at "transfer".
    'Q7(j)': {'question': 'Define reduction in terms of transfer of electrons.'},
    # The scheme prints the completed equation, then "SO2 …4" and "balanced …2".
    'Q7(k)': {'rows': [('pt', 1, 4), ('pt', 0, 2, {'note': 'The scheme gives these marks for "balanced".'})]},
    # Q7(q) is left as a PROBLEM: its second answer, "(both have an) OH or hydroxyl (group)", opens and closes in round
    # brackets and is read as a note, so the "first correct…5, second correct...1" menu has one option.

    # ---------------------------------------------------------------- Q8 --
    # Three asks: the underlined terms (priced "2×3 and 5, 1 or 6", a tariff glued into the reprint: the card follows
    # the paper's (12) after the ask), the protons and neutrons ("9, 3") and the electron configuration ("2×3"). The
    # nuclide and the underlining are on the paper only: its sentence is shown.
    'Q8(a)': {'split': [
        {'stem': ['Cl is the most abundant of the isotopes of the element chlorine.'],
         'question': 'Explain the underlined terms.', 'by_mark': True,
         'rows': [('pt', [1, 2], 3), ('pt', 3, 3),
                  ('pt', [4, 5], 5, {'route': 'A'}), ('pt', 6, 1, {'route': 'A'}),
                  ('pt', [4, 8, 9], 6, {'route': 'B', 'note': 0})],
         'qfigure': {'page': 8, 'rect': (108, 52, 442, 76),
                     'alt': 'The paper\'s sentence for Q8(a): chlorine-35 written as Cl with mass number 35 above and '
                            'atomic number 17 below, then "is the most abundant of the isotopes of the element '
                            'chlorine", the words isotopes and element underlined.'}},
        {'stem': ['Cl is the most abundant of the isotopes of the element chlorine.'],
         'question': 'State the number of (i) protons, (ii) neutrons, found in an atom of this isotope.',
         'rows': [('any', [10, 11], 2, [9, 3])],
         'qfigure': {'page': 8, 'rect': (108, 52, 442, 76),
                     'alt': 'The paper\'s sentence for Q8(a): chlorine-35 written as Cl with mass number 35 above and '
                            'atomic number 17 below, then "is the most abundant of the isotopes of the element '
                            'chlorine", the words isotopes and element underlined.'}},
        {'question': 'Write the electron configuration (s, p) for an atom of chlorine.',
         'rows': [('pt', 13, 3), ('pt', 14, 3, {'note': 1})]}],
        'picture': False},
    # "Tables booklet" is no figure. The definition ("5, 1") and the bonding in HBr ("6"), a card each.
    'Q8(b)': {'split': 'asks', 'picture': False,
              'groups': [{'note': 'The scheme adds "[relative or measure of omitted … (–1)]" to the definition.'}, {}]},
    'Q8(b)(i)': {'solution': {'page': 23, 'rect': (285, 130, 522, 256),
                              'alt': 'The marking scheme\'s Figure 18 completed: the HBr molecule drawn as a small '
                                     'circle H overlapping a larger circle Br, with H labelled (partial) positive and '
                                     'Br labelled (partial) negative.'}},
    'Q8(b)(ii)': {'solution': {'page': 23, 'rect': (285, 130, 522, 256),
                               'alt': 'The marking scheme\'s Figure 18 completed: the HBr molecule drawn as a small '
                                      'circle H overlapping a larger circle Br, with H labelled (partial) positive and '
                                      'Br labelled (partial) negative.'}},
    # "Would you expect HBr to be soluble in water?" ("3") and "Explain your answer." ("3"), a card each.
    'Q8(b)(iii)': {'split': 'asks'},
    # The scheme drops "At room temperature,"; "no …3" and the reason "…3", a card each.
    'Q8(b)(iv)': {'split': [
        {'question': 'At room temperature, would you expect HBr to be a crystalline solid with a high melting point?',
         'rows': [('pt', 0, 3)]},
        {'stem': ['At room temperature, would you expect HBr to be a crystalline solid with a high melting point?'],
         'question': 'Explain your answer.', 'rows': [('pt', 1, 3)]}]},
    # ---------------------------------------------------------------- Q9 --
    # Q9(a) is left as a PROBLEM: the scheme prints no "(a)" (units Q9 and Q9(ii)), and "first correct …9, second
    # correct …6, third correct ……3, fourth correct 3" prices four answers under both units (read as 9 + 6 only).
    # (b): the definitions are printed inline, "(i) an acid, (ii) a base."; the reader's units are (i) and the rest of
    # the letter. The opening of Q9(a) is no stem of (b).
    'Q9(b)': {'stem': [], 'question': 'State the Brønsted‐Lowry definition of (i) an acid,'},
    # (ii) a base "2×3"; a weak acid "2×3" (two wordings, "//"); the two acids "2, 1"; what pH tells "6"; the pH "5, 1":
    # a card each (the paper's (21) after the two acids, (12) after the pH).
    'Q9(b)(ii)': {'split': [
        {'stem': ['State the Brønsted‐Lowry definition of'], 'question': 'a base.',
         'rows': [('pt', 0, 3), ('pt', 1, 3, {'note': 0})]},
        {'question': 'What is meant by a weak acid?',
         'rows': [('pt', 2, 3, {'piece': 1, 'route': 'A'}), ('pt', 3, 3, {'piece': 1, 'route': 'A'}),
                  ('pt', 2, 3, {'piece': 2, 'route': 'B'}), ('pt', 3, 3, {'piece': 2, 'route': 'B'})]},
        {'question': 'Identify two acids in the following equation: NH3 + H2S ⇌ NH4+ + HS–',
         'rows': [('any', [4, 5], 2, [2, 1])]},
        {'question': 'What information does the pH value of a solution give about it?', 'rows': [('pt', [7, 8], 6)]},
        {'question': 'Calculate the pH of a 0.039 M solution of nitric acid (HNO3).',
         'rows': [('pt', 9, 5), ('pt', 10, 1)]}]},
    # ---------------------------------------------------------------- Q10 --
    # Two routes, "or" between them. Route A's formula is two stacked fractions whose subscripts the text loses (line
    # 1, "1 2", is the subscripts): its working is shown.
    'Q10(b)(iv)': {'rows': [('pt', 0, 6, {'route': 'A', 'note': 'The scheme prints this formula as two stacked '
                                                                 'fractions, shown below.'}),
                            ('pt', 2, 2, {'route': 'A'}),
                            ('pt', 3, 1, {'route': 'A', 'note': 0}),
                            ('pt', 5, 6, {'route': 'B'}), ('pt', 6, 2, {'route': 'B'}), ('pt', 7, 1, {'route': 'B'})],
                   'solution': {'page': 27, 'rect': (52, 83.5, 552, 252),
                                'alt': 'The marking scheme\'s two methods. First: V1M1 over n1 equals V2M2 over n2, '
                                       '…6; (22.9 × 1.13)/1 = (25.0 × M2)/1, …2; (M2 =) 1.035 – 1.04 (mole/l) NaOH, '
                                       '…1; [correct formula, incorrect substitution …6 max]. Or: moles of HCl used = '
                                       '(22.9 × 1.13)/1000, …6; (moles HCl used) = 0.025877, …2; 0.025877 moles of NOH '
                                       'in 25.0 cm3, (0.025877 × 1000)/25.0 = 1.035 (moles/L) [1.035 – 1.04 M], …1.'}},

    # ---------------------------------------------------------------- Q11 --
    # Figure 22 is a photograph of the heater; only (a)'s underlined term is on the page.
    'Q11(a)(iv)': {'picture': False},
    'Q11(b)(i)': {'picture': False},
    # The structures are drawn; line 0 ends in the scheme's "or or" between its three forms.
    'Q11(b)(ii)': {'rows': [('any', [0, 1], 2, [9, 3], {'sep': 'or'})],
                   'note': 'The scheme draws each structure in three ways, shown below, and adds "[Hs need not be '
                           'shown explicitly]".',
                   'solution': {'page': 28, 'rect': (52, 436, 545, 650),
                                'alt': 'The marking scheme\'s structures. Propane: CH3CH2CH3, or a zig-zag skeletal '
                                       'line of three carbons, or the full structure of three carbons with eight '
                                       'hydrogens. 2-chloropropane: CH3CHClCH3, or a skeletal line with Cl on the '
                                       'middle carbon, or the full structure with a Cl in place of one hydrogen.'},
                   'picture': False},
    'Q11(b)(iii)': {'picture': False},
    'Q11(c)(i)': {'picture': False},
    'Q11(c)(ii)': {'picture': False},

    # ---------------------------------------------------------------- Q12 --
    # Three asks, a card each: the difference ("6, 3"), the table ("9, 5, 4×1", answered in a drawn table its reader does
    # not read as lines: an 'ask' row, the completed table shown) and the sketch ("2×3").
    'Q12(b)': {'split': [
        {'stem': ['The valence electrons around a central atom in a molecule determine its shape.'],
         'question': 'Explain the difference between a bonding pair of electrons and a lone pair of electrons in a '
                     'molecule.', 'rows': [('any', [0, 1], 2, [6, 3])]},
        {'question': 'Copy and complete the following table:',
         'rows': [('ask', 18, {'note': 'This row is the table: the scheme\'s completed table is shown below, its six '
                                       'answers priced "first correct …9, second correct …5, remaining 4×1".'})],
         'picture': True,
         'solution': {'page': 31, 'rect': (52, 330, 545, 490),
                      'alt': 'The marking scheme\'s completed table: H2S, 2 bonding pairs, 2 lone pairs, V or planar; '
                             'BF3, 3 bonding pairs, 0 lone pairs, trigonal (allow triangular); NH3, 3 bonding pairs, 1 '
                             'lone pair, pyramidal; then "first correct …9, second correct …5, remaining 4×1".'}},
        {'question': 'Sketch a diagram to show the arrangement of any bonding pairs and lone pairs in the valence shell '
                     'of nitrogen in a molecule of ammonia (NH3).',
         'rows': [('crit', 4, 3), ('crit', 5, 3, {'note': 0})],
         'solution': {'page': 31, 'rect': (52, 520, 545, 742),
                      'alt': 'The marking scheme\'s sketch of ammonia, 1 lone pair …3 and 3 bond pairs …3, drawn two '
                             'ways: overlapping circles for N and three H atoms with a shared pair in each overlap and a '
                             'lone pair on N, or H, N, H in a row with a third H below N, a dot and cross between N and '
                             'each H and a lone pair of crosses above N.'}}],
        'topic': 'physics-and-chemistry-8-1'},
    # Two asks, a card each: the mole (three wordings side by side, each half "…3": each a route) and the molar mass
    # ("2×3"). The opening is their stem; the data for the molar mass is printed after the ask's total.
    'Q12(c)': {'split': [
        {'stem': _BREAD, 'question': 'What is meant by a mole of a substance?',
         'rows': [('pt', 0, 3, {'piece': 1, 'route': 'A'}), ('pt', 1, 3, {'piece': 1, 'route': 'A'}),
                  ('pt', 0, 3, {'piece': 2, 'route': 'B'}), ('pt', 1, 3, {'piece': 2, 'route': 'B'}),
                  ('pt', 0, 3, {'piece': 3, 'route': 'C'}), ('pt', 1, 3, {'piece': 3, 'route': 'C'})]},
        {'stem': _BREAD + ['[H = 1, C = 12, O = 16, Na = 23]'],
         'question': 'Find the mass of one mole of sodium hydrogencarbonate (NaHCO3).',
         'rows': [('pt', 3, 3), ('pt', 4, 3)]}],
        'picture': False, 'topic': 'physics-and-chemistry-8-5'},
    # Figure 24 is a photograph of the bread; no part needs it.
    'Q12(c)(i)': {'picture': False},
    'Q12(c)(ii)': {'picture': False},
    # (iii) the volume ("5, 1"), its data printed after it, and the oven's unnumbered ask ("3"), a card each.
    'Q12(c)(iii)': {'split': [
        {'question': 'the volume of CO2 gas produced, measured in litres at s.t.p. [Avogadro constant = 6.0 × 1023 '
                     'mol–1; molar volume at s.t.p. = 22.4 litres]', 'rows': [('pt', 0, 5), ('pt', 1, 1)]},
        {'stem': _BREAD, 'question': 'What would you expect the effect on the bubbles of CO2 to be, if the bread dough '
                                     'mixture is put in a pre‐heated oven?', 'rows': [('pt', 2, 3)]}],
        'picture': False, 'topic': 'physics-and-chemistry-8-5'},
}

# Topics the vocabulary files plainly wrong (by the ask's own words).
_TOPICS = {
    'Q1(b)': '0-0',        # speed
    'Q1(c)': '0-4',        # weight, g
    'Q1(e)': '5-7',        # dispersion of white light
    'Q1(i)': '1-3',        # kinetic theory of gases
    'Q1(l)': '6-4',        # Coulomb's law
    'Q1(p)': '7-6',        # detecting nuclear radiation
    'Q1(q)': '7-6',        # half-life
    'Q1(r)': '7-7',        # E = mc²
    'Q2(a)(ii)': '0-0',    # unit of acceleration
    'Q3(b)': '5-4', 'Q3(c)': '5-4',
    'Q4(b)': '1-1',        # thermometric property
    'Q5(b)': '6-13',       # electrical energy in kW h
    'Q6(c)': '6-16',       # electromagnetic induction
    'Q7(c)': '8-0',        # noble gases
    'Q7(g)': '8-3',        # ease of oxidation
    'Q7(h)': '8-1',        # metallic crystals
    'Q11(c)(i)': '8-5', 'Q11(c)(ii)': '8-5',                          # heat of reaction, moles from an equation
    'Q12(b)': '8-1',       # shapes of molecules
    'Q12(c)': '8-5', 'Q12(c)(i)': '8-5', 'Q12(c)(ii)': '8-5', 'Q12(c)(iii)': '8-5',   # the mole
}
for _k, _v in _TOPICS.items():
    LEDGER.setdefault(_k, {})['topic'] = 'physics-and-chemistry-' + _v

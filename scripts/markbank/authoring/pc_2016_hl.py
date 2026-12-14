"""Physics and Chemistry 2016 Higher Level: the units the scheme's cells do not settle on their own.

Read against the scheme (32 pages, marking pages 3 to 27 as printed, 5 to 29 in the file) and the paper (12 pages),
each region rendered and looked at on 11 December 2026. Every row is a line, or a piece of a line, the scheme prints;
every mark is the scheme's cell. This is an older ("era A") scheme: the reprint is bold with the ask's tariff at the
right margin, and each answer line is priced at its end ("…3").

One card per ask the scheme prices with its own tariff (rulings of 10 and 11 Dec 2026): letters that print several
asks, each with its own tariff, are split ('split'); romans printed inside one sentence and priced one each ("2×3"
over two romans, "3" and "3×3") are a card per roman ('roman'); an ask that only points back ("Justify your answer.",
"Explain.") stays with the ask it explains. Romans one closing prices "first correct …4, second correct …2" (Q1(h),
Q7(g)) stay the reader's joint card on the printed total. Pictures are kept only where the ask needs a printed
figure, table or list; photographs no part needs (Figures 9, 10, 12, 13, 14, 15, 17, 22) are not shown.
"""
# The scheme's CambriaMath subset reports some glyphs as their neighbours (text and position both read; each glyph
# cropped at 200 dpi and looked at, 11 Dec 2026): the bold digits of "1/10 = 1/15" in Q1(e) (p5) and "0.9 / 0.5" in
# Q3(c)(ii) (p9) read "𝟏"; the "a" of Na and the "g" of Mg in Q6(d)(iv) (p18) read "N" and "M"; the "m" of "2πm" in
# Q2(b)(iv)'s note (p7) reads "π"; the "l" of "R = ρl/A" in Q5(b)(vi) (p14) reads "ρ". Each id sits in the font's own
# glyph order (𝐴 1827 ... 𝑍 1852, 𝑎 1853 ...; 𝟎 2777 ... 𝟗 2786; second subset 𝐴 3002 ... 𝑙 3039).
GLYPHS = {'CambriaMath': {2777: '𝟎', 2782: '𝟓', 1853: '𝑎', 1859: '𝑔', 1865: '𝑚', 3039: '𝑙'}}

P = 'physics-and-chemistry-'
_UNDERLINE = 'The paper\'s sentence for {}, with the {} underlined.'

# ---------------------------------------------------------------- paper crops (each opened and looked at)
_LIST = {'page': 2, 'rect': (110, 313, 525, 332),
         'alt': 'The paper\'s list for Q1(f): gamma rays, microwaves, ultraviolet rays, x-rays.'}
_FIG8 = {'page': 5, 'rect': (380, 40, 560, 155),
         'alt': 'Figure 8: two axes meeting at the origin, neither labelled, and a straight line rising from the '
                'origin.'}
_FIG11 = {'page': 6, 'rect': (425, 228, 565, 418),
          'alt': 'Figure 11: two drawings, each of straight parallel wavefronts with an arrow labelled A or B moving '
                 'towards a barrier with a gap in it. The wavefronts of A are spaced further apart than those of B; '
                 'the two gaps are the same width.'}
_Q9U = {'page': 8, 'rect': (52, 388, 352, 433), 'alt': _UNDERLINE.format('Q9', 'word "anhydrous"')}
_Q10EQ = {'page': 9, 'rect': (195, 74, 420, 92),
          'alt': 'The paper\'s equation for Q10(a): PbO + H2 → Pb + H2O.'}
_Q11U = {'page': 9, 'rect': (80, 463, 382, 520),
         'alt': _UNDERLINE.format('Q11(a)', 'words "hydrocarbon" and "unsaturated"')}
_Q12U = {'page': 10, 'rect': (80, 340, 392, 359), 'alt': _UNDERLINE.format('Q12(b)', 'word "amphoteric"')}

# ---------------------------------------------------------------- lead-ins a card needs, lifted from the paper
_Q1F = ['Select from the list that follows the type of electromagnetic radiation that has']
_FLEMING = ('Fleming’s left hand rule for the force on a current-carrying conductor in a magnetic field is shown in '
            'Figure 2.')
_FOREFINGER = 'If the forefinger indicates the direction of the magnetic field, what quantity is represented by'
_Q2B = ['A student in Ireland carried out experiments to measure g, the acceleration due to gravity at the surface of '
        'the Earth.']
_Q6A = ['High-diving made its debut at the World Aquatic Championships in Barcelona in 2013. Men dive from a 27 m '
        'high platform and women from a 20 m platform, as shown in Figure 10.']
_Q6C = ['State three effects of an electric current.', 'Which of these effects']
_CFL = ['A 100 W filament bulb can be replaced by a 25 W CFL (compact fluorescent lamp), like that shown in Figure 12, '
        'without any reduction in the brightness of the light emitted.']
_CURRENT = 'Assuming a 230 V mains supply, calculate the current flowing'
_Q12A = ['C (s) + O2 (g) → CO2 (g) ΔH = – 393.5 kJ mol–1', 'H2 (g) + ½O2 (g) → H2O (l) ΔH = – 285.8 kJ mol–1',
         '6C (s) + 6H2 (g) + 3O2 (g) → C6H12O6 (s) ΔH = – 1271.0 kJ mol–1',
         'Use the information above to calculate the energy change when one mole (180 g) of glucose (C6H12O6) is made '
         'by plant photosynthesis according to the following balanced equation.',
         '6CO2 (g) + 6H2O (l) → C6H12O6 (s) + 6O2 (g)']
_Q12C = ['The breathing equipment used by the rescue worker shown in Figure 22 contains potassium dioxide (KO2) that '
         'acts as a source of oxygen and absorbs carbon dioxide as follows:', '4KO2 + 2CO2 → 2K2CO3 + 3O2']
_Q12D = ['The shape of a molecule is determined by the number of bonding pairs and the number of lone pairs of '
         'electrons in the valence shell of the central atom. These electron pairs take up positions to minimise '
         'repulsions between them.']

LEDGER = {
    # ---------------------------------------------------------------- Q1
    # "2×3", (i) momentum and (ii) kinetic energy …3 each, printed inside one sentence: a card per roman (ruling of 11
    # Dec (2)).
    'Q1(b)': {'split': [
        {'question': 'State the property of a body of mass m moving with velocity v defined by (i) mv,',
         'rows': [('pt', 0, 3, {'unit': 'Q1(b)(i)'})], 'roman': 'i'},
        {'stem': ['State the property of a body of mass m moving with velocity v defined by'], 'question': '½mv².',
         'rows': [('pt', 0, 3, {'unit': 'Q1(b)(ii)', 'note': 0})], 'roman': 'ii'}]},
    # "2×3" at (i) prices (i) and (ii), …3 each. The reprint runs (ii)'s words and the list into (i); each roman is
    # asked in its own words, and the list is shown.
    'Q1(f)(i)': {'stem': _Q1F, 'question': 'the longest wavelength,', 'picture': False, 'qfigure': _LIST},
    'Q1(f)(ii)': {'stem': _Q1F, 'question': 'photons of the greatest energy.', 'picture': False, 'qfigure': _LIST},
    # "2×3", (i) and (ii) …3 each: a card per roman, on Figure 2's arrows (the page).
    # ((ii)'s lift, "Y", loses the paper's "?": reader defect, reported.)
    'Q1(l)(i)': {'stem': [_FLEMING, _FOREFINGER], 'question': 'arrow (i) X,', 'rows': [('pt', 0, 3)],
                 'picture': True, 'topic': P + '6-15'},
    'Q1(l)(ii)': {'stem': [_FLEMING, _FOREFINGER + ' arrow'], 'question': 'Y?', 'rows': [('pt', 0, 3, {'note': 0})],
                  'picture': True, 'topic': P + '6-15'},
    # "2×3" at (ii) prices (i) and (ii), …3 each. Figure 3 is a photograph of a transformer that neither needs.
    'Q1(m)(i)': {'picture': False},
    'Q1(m)(ii)': {'rows': [('pt', 0, 3, {'note': 0})], 'picture': False},

    # ---------------------------------------------------------------- Q2
    # "4", "4" and "2, 2": (i) mass and (ii) weight, printed inside one sentence, a card each; the classifying its own
    # card, the definitions its stem ("these quantities").
    'Q2(a)': {'split': [
        {'question': 'Define (i) mass,', 'rows': [('pt', 0, 4, {'unit': 'Q2(a)(i)'})], 'roman': 'i'},
        {'stem': ['Define'], 'question': 'weight.', 'rows': [('pt', 0, 4, {'unit': 'Q2(a)(ii)'})], 'roman': 'ii'},
        {'stem': ['Define (i) mass, (ii) weight.'],
         'question': 'Classify each of these quantities as a vector or as a scalar.',
         'rows': [('pt', 1, 2, {'unit': 'Q2(a)(ii)'}), ('pt', 2, 2, {'unit': 'Q2(a)(ii)'})]}]},
    'Q2(b)(i)': {'picture': False},
    'Q2(b)(ii)': {'note': 'The scheme adds "[allow mark for l, s or d if drawn or shown on diagram]".'},
    'Q2(b)(iii)': {'picture': False},
    # Line 0 holds the superscripts of line 1's formulas, which the text layer sets apart ("2 = 4π 2 2"): line 1's
    # first formula is the row, the scheme's two lines shown.
    'Q2(b)(iv)': {'rows': [('pt', 1, 3, {'piece': 1, 'sep': ' / T (2',
                                         'note': 'The scheme\'s whole line for these 3 marks is shown below.'}),
                           ('pt', 2, 3, {'note': 0})],
                  'picture': False,
                  'solution': {'page': 7, 'rect': (52, 512, 545, 578),
                               'alt': 'The marking scheme\'s answer to Q2(b)(iv): T = 2π√(l/g) / T² = 4π² l/g // s = '
                                      '½gt² // v² = 2gs // find slope m, …3; g = 4π²/m / √g = 2π/m // g = 2 × m // g '
                                      '= ½ × m, …3; [allow g = 4π²m / √g = 2πm // g = 2 × 1/m // g = ½ × 1/m if '
                                      'consistent with graph in (iii)].'}},
    # (v) needs the letter's opening only (the graph's lead-in is (iii)'s and (iv)'s); Figure 4 is shown.
    'Q2(b)(v)': {'stem': _Q2B},
    # Figure 5 is a sketch of the car's path that no part needs: the data are in the words.
    'Q2(c)(i)': {'picture': False},
    # The graph's three criteria, and the scheme's graph.
    'Q2(c)(ii)': {'rows': [('crit', 0, 3), ('crit', 1, 3), ('crit', 2, 3)], 'picture': False,
                  'solution': {'page': 8, 'rect': (125, 222, 450, 428),
                               'alt': 'The marking scheme\'s velocity-time graph: velocity (meters per second), 0 to '
                                      '30, against time (seconds), 0 to 70. The line rises from 5 at 0 s to 25 at 8 '
                                      's, stays at 25 until 28 s, then falls in a straight line to 0 at 58 s.'}},
    'Q2(c)(iii)': {'picture': False},

    # ---------------------------------------------------------------- Q3
    # (i) and (ii), printed inside one sentence, each "2×3": a card per roman. Line 0 of (i) opens on the scheme's own
    # "(i)" marker, cut away.
    'Q3(b)': {'split': [
        {'question': 'Define (i) refractive index,',
         'rows': [('pt', 0, 3, {'unit': 'Q3(b)(i)', 'piece': 2, 'sep': '(i)'}), ('pt', 1, 3, {'unit': 'Q3(b)(i)'})],
         'roman': 'i'},
        {'stem': ['Define'], 'question': 'critical angle.',
         'rows': [('pt', 0, 3, {'unit': 'Q3(b)(ii)'}), ('pt', 1, 3, {'unit': 'Q3(b)(ii)', 'note': 0})],
         'roman': 'ii'}]},
    # Figure 6 (the graph) is needed for (i) to (iii) only.
    'Q3(c)(iv)': {'picture': False},
    'Q3(c)(v)': {'picture': False},
    # Figure 7 shows which lens is which, needed for (i) only.
    'Q3(d)(ii)': {'picture': False},
    'Q3(d)(iii)': {'picture': False},
    'Q3(d)(iv)': {'picture': False},

    # ---------------------------------------------------------------- Q4
    # The law "3×3" and the axes "2×3", a card each; the axes card shows Figure 8.
    'Q4(a)': {'split': 'asks', 'picture': False, 'groups': [{}, {'qfigure': _FIG8}]},
    'Q4(b)': {'split': [
        {'stem': ['Consider a fixed mass of gas at constant pressure.'],
         'question': 'Name and state the law (B) governing the changes that take place in its volume as the gas is '
                     'heated.',
         'rows': [('pt', 0, 3), ('pt', 1, 3), ('pt', 2, 3)]},
        {'stem': ['Consider a fixed mass of gas at constant pressure.'],
         'question': 'Make another copy of Figure 8 in your answerbook and label the axes so that it now represents a '
                     'graph verifying law B.',
         'rows': [('pt', 3, 3), ('pt', 4, 3, {'note': 0})], 'qfigure': _FIG8}],
        'picture': False},
    # "5, 1" (the ideal gas or the real gas described, "or" between: two routes), "4, 2" (any two of the three
    # assumptions the scheme lists, "/" between them) and "3": a card each.
    'Q4(c)': {'split': [
        {'question': 'Distinguish between a real gas and the ideal gas.',
         'rows': [('pt', 0, 5, {'route': 'A'}), ('pt', 1, 1, {'route': 'A'}),
                  ('pt', 3, 5, {'route': 'B'}), ('pt', 4, 1, {'route': 'B'})]},
        {'question': 'State two assumptions of the kinetic theory that hold true for the ideal gas but not for a real '
                     'gas.',
         'rows': [('any', [5, 6], 2, [4, 2], {'sep': '/'})]},
        {'question': 'Under what conditions of pressure does a real gas most resemble the ideal gas?',
         'rows': [('pt', 8, 3)]}]},
    # Figure 9 is a photograph of an airplane's tyres that no part needs.
    'Q4(d)(i)': {'picture': False},
    # Lines 0 and 2 are the superscripts and subscripts of line 1's stacked fractions, garbled in the text layer: line
    # 1's first working is the row, the scheme's working shown.
    'Q4(d)(ii)': {'rows': [('pt', 1, 3, {'piece': 1, 'sep': ' / (P',
                                         'note': 'The scheme also accepts the second working shown below for these '
                                                 '3 marks.'}),
                           ('pt', 3, 3, {'note': 0})],
                  'picture': False,
                  'solution': {'page': 12, 'rect': (52, 196.5, 545, 230),
                               'alt': 'The marking scheme\'s working for Q4(d)(ii): PV = nRT ⇒ P × 0.35 = 248 × 8.31 × '
                                      '255 / P1 × V1 over T1 = P2 × V2 over T2 / (⇒) 1.6 × 10⁶ × 0.38 over 295 = P2 × '
                                      '0.35 over 255, …3.'}},
    # "the change in conditions from (i) to (ii) above": the two asks that set those conditions are its stem.
    'Q4(d)(iii)': {'picture': False, 'stem': [
        'Airplane tyres must perform through a broader temperature range and withstand different types of stresses '
        'compared to the tyres on road vehicles, e.g. the sudden increase in pressure on landing, as in Figure 9. For '
        'safety reasons airplane tyres are often filled with nitrogen gas instead of air.',
        'Calculate the number of moles of nitrogen gas occupying a volume of 0.380 m3 at a pressure of 1.60 × 106 Pa '
        'inside an airplane tyre on the ground where the temperature is 295 K.',
        'Calculate the pressure of the gas inside this tyre at high altitude where the temperature of the gas in the '
        'tyre has decreased by 40 ºC and the volume occupied has decreased to 0.350 m3.']},

    # ---------------------------------------------------------------- Q5
    # The definition "2×3" and the unit "3", a card each. After "or" the scheme gives V as a stacked fraction (lines 3
    # to 5) with its terms explained: shown, not made rows.
    'Q5(a)': {'split': [
        {'question': 'Define electrical potential difference (V) between two points.',
         'rows': [('pt', 0, 3), ('pt', 1, 3)],
         'note': 'The scheme also accepts the answer it prints after "or", shown below, priced 3 and 3.',
         'solution': {'page': 13, 'rect': (52, 70, 545, 165),
                      'alt': 'The marking scheme\'s answer to Q5(a)\'s definition: the work done (against the electric '
                             'field), …3; in moving unit charge or a charge of one coulomb from one point to the other, '
                             '…3; or V = W over q, …3; V, W, q explained, …3.'}},
        {'question': 'What is the SI unit of potential difference?', 'rows': [('pt', 7, 3)]}]},
    # The table of data is in the stem; only the plot needs it as printed.
    'Q5(b)(i)': {'picture': False},
    'Q5(b)(ii)': {'rows': [('crit', 0, 3), ('crit', 1, 3), ('crit', 2, 3), ('crit', 3, 3)],
                  'solution': {'page': 13, 'rect': (147, 455, 483, 659),
                               'alt': 'The marking scheme\'s graph of V (units or V), 0 to 7, against I (A), 0 to 5: '
                                      'eight points, the origin among them, on a straight line through the origin '
                                      'that reaches about 6.4 at 4.5 A.'}},
    'Q5(b)(iii)': {'picture': False},
    'Q5(b)(iv)': {'picture': False},
    # The slope "2×3" and the property "3"; the change in m "3" with its "Justify your answer." "3", and the high
    # voltage "6": a card each.
    'Q5(b)(v)': {'split': 'asks', 'picture': False, 'groups': [{}, {'topic': P + '6-11'}]},
    'Q5(b)(vi)': {'split': 'asks', 'picture': False, 'groups': [{'topic': P + '6-11'}, {}]},

    # ---------------------------------------------------------------- Q6
    # Figure 10 is a photograph of the diving platform that no part needs.
    'Q6(a)(iii)': {'picture': False},
    'Q6(a)(iv)': {'picture': False},
    # The time "2×3" and the mass's effect with its "Explain." "2×3": a card each.
    'Q6(a)(v)': {'split': 'asks', 'picture': False,
                 'groups': [{'stem': _Q6A + ['Calculate'], 'topic': P + '0-0'}, {'stem': _Q6A, 'topic': P + '0-4'}]},
    # The letter's own asks, before its romans: the phenomenon "3" (the paper's (3)) and the diagram "3×3" (the
    # paper's (9)), a card each. The diagram's first line is priced "…2×3", the line never divided; the scheme's
    # completed diagrams are shown.
    'Q6(b)': {'split': [
        {'question': 'What phenomenon is defined as the spreading of waves into the geometrical shadow of an obstacle?',
         'rows': [('pt', 0, 3)]},
        {'stem': ['Figure 11 represents waves A and B approaching gaps of equal width.'],
         'question': 'Copy and complete the diagram in your answerbook to show the waves having passed through the '
                     'gaps.',
         'rows': [('crit', 1, 6, {'note': 'The scheme prices this line "…2×3".'}), ('crit', 2, 3)],
         'qfigure': _FIG11,
         'solution': {'page': 16, 'rect': (68, 133, 462, 262),
                      'alt': 'The marking scheme\'s two completed diagrams: in each, straight wavefronts meet the '
                             'barrier and three curved wavefronts spread out beyond the gap; the wavefronts on the left '
                             'are spaced further apart than those on the right.'}}],
        'picture': False},
    # The scheme numbers the paper's (iii) and (iv) a second (i) and (ii); the census holds them (paper.py
    # INLINE_SENTENCE_MARKERS) and the reader reads them under the paper's numbers. A card each; the cost "6" and the
    # benefit "3", printed after (iv) before the paper's (18), are filed at the letter. Figure 12 is a photograph of a
    # CFL that no part needs.
    'Q6(c)(i)': {'stem': _Q6C, 'topic': P + '6-12', 'picture': False},
    'Q6(c)(ii)': {'stem': _Q6C, 'topic': P + '6-12', 'picture': False},
    'Q6(c)(iii)': {'stem': _CFL + [_CURRENT], 'question': 'through (iii) a 100 W filament bulb,',
                   'rows': [('pt', 0, 3), ('pt', 1, 3, {'note': 0})], 'picture': False},
    'Q6(c)(iv)': {'split': [
        {'stem': _CFL + [_CURRENT + ' through'], 'question': 'a 25 W CFL.', 'rows': [('pt', 0, 3, {'note': 0})]},
        {'stem': _CFL, 'question': 'Calculate the cost saving in a week when a 100 W bulb in use for 5 hours a day is '
                                   'replaced by a 25 W bulb. Take the cost of a unit of electricity (1 kW h) as 20 '
                                   'cent.',
         'rows': [('pt', 1, 6, {'note': 1})], 'at': 'Q6(c)', 'topic': P + '6-13',
         'note': 'The scheme adds "[Attempt involving conversion of W to kW …3]" and "[fail to subtract …(–1)]".'},
        {'stem': _CFL, 'question': 'Suggest a benefit to the environment of switching to CFLs.',
         'rows': [('pt', [2, 3], 3)], 'at': 'Q6(c)', 'topic': P + '6-13'}],
        'picture': False},
    # The graph's four criteria, and the scheme's graph.
    'Q6(d)(ii)': {'rows': [('crit', 0, 3), ('crit', 1, 3), ('crit', 2, 3), ('crit', 3, 3)],
                  'solution': {'page': 18, 'rect': (130, 444, 505, 649),
                               'alt': 'The marking scheme\'s graph of mass (mg), 0 to 450, against time (hours), 0 to '
                                      '80: eight points joined by a smooth curve that falls from 400 at 0 hours, ever '
                                      'less steeply, to about 13 at 70 hours.'}},
    # The nuclides' numbers are set as stacked scripts: the scheme's line is shown too.
    'Q6(d)(iv)': {'picture': False,
                  'solution': {'page': 18, 'rect': (52, 299, 545, 330),
                               'alt': 'The marking scheme\'s equation: sodium-24, atomic number 11, gives magnesium-24, '
                                      'atomic number 12, plus an electron, mass number 0 and atomic number –1; …6.'}},
    'Q6(d)(v)': {'picture': False},

    # ---------------------------------------------------------------- Q7
    # "2×3", (i) and (ii) …3 each, printed inside one sentence: a card per roman.
    'Q7(a)': {'split': [
        {'question': 'How many (i) electrons,', 'rows': [('pt', 0, 3, {'unit': 'Q7(a)(i)'})], 'roman': 'i'},
        {'stem': ['How many'], 'question': 'protons, are there in an Al3+ ion?',
         'rows': [('pt', 0, 3, {'unit': 'Q7(a)(ii)'})], 'roman': 'ii'}]},
    'Q7(b)': {'note': 'The scheme adds "[average omitted (–1)][ 1/12th omitted (–1)][taking isotope abundances into '
                      'account omitted (–1)]".'},
    # Figure 13 is a picture of graphene that the ask does not need.
    'Q7(c)': {'picture': False},
    # "2×3" at (ii) prices (i) and (ii), …3 each, printed inside one sentence: a card per roman.
    'Q7(e)(i)': {'rows': [('pt', 0, 3)]},
    'Q7(e)(ii)': {'rows': [('pt', 0, 3)]},
    # The list is in the ask.
    'Q7(f)': {'picture': False},
    # Figures 14 and 15 are photographs that the asks do not need.
    'Q7(h)': {'picture': False},
    'Q7(k)': {'note': 'The scheme adds "[when ions are free to move…3 marks]".'},
    'Q7(l)': {'picture': False},

    # ---------------------------------------------------------------- Q8
    # (i) "3" and (ii) "3×3", printed inside one sentence: a card per roman.
    'Q8(a)': {'split': [
        {'question': 'Define (i) atomic number,', 'rows': [('pt', 0, 3)], 'roman': 'i'},
        {'stem': ['Define'], 'question': 'the first ionisation energy of an element.',
         'rows': [('pt', 0, 3, {'unit': 'Q8(a)(ii)'}), ('pt', 1, 3, {'unit': 'Q8(a)(ii)'}),
                  ('pt', 2, 3, {'unit': 'Q8(a)(ii)', 'note': 0})], 'roman': 'ii'}]},
    # The graph's criteria ("6, 3×3"), and the scheme's graph; the values are in the Formulae and Tables booklet.
    'Q8(b)': {'rows': [('crit', 0, 6), ('crit', 1, 3), ('crit', 2, 3), ('crit', 3, 3, {'note': 0})],
              'picture': False,
              'solution': {'page': 21, 'rect': (69, 286, 530, 570),
                           'alt': 'The marking scheme\'s graph of ionisation energy (kJ/mol), 0 to 2500, against '
                                  'atomic number, its ten points numbered 1 to 10 along the axis and joined by '
                                  'straight lines: about 520, 900, 800, 1090, 1400, 1310, 1680, 2080, 500 and 740.'}},
    'Q8(b)(i)': {'picture': False},
    'Q8(b)(ii)': {'picture': False},
    'Q8(b)(iii)': {'picture': False},
    # Figure 17 is a photograph of a television.
    'Q8(c)(i)': {'picture': False},
    'Q8(c)(ii)': {'picture': False},
    'Q8(c)(iii)': {'picture': False},
    # "2×3", "3" and "3": a card each.
    'Q8(d)': {'split': 'asks'},

    # ---------------------------------------------------------------- Q9
    # The underline is lost in the text: the paper's opening is shown with it.
    'Q9(a)(i)': {'qfigure': _Q9U},
    # The equation is in the stem.
    'Q9(d)(i)': {'picture': False},
    'Q9(d)(ii)': {'picture': False},
    # NOT SETTLED (reader defect, reported 11 Dec): the paper's second line of this ask, "0.08 M sodium carbonate
    # solution." (p8, y0 762.4, inside the bottom 80 pt band), is dropped as page furniture by pc_scheme.page_segments:
    # FURNITURE's "\d{1,2}\b" matches its "0" before ".08". So neither the scheme's reprint nor the paper's whole ask
    # can be lifted (the census, read by paper.py, has it). Left as the reader's PROBLEM; once the line is read, the
    # reprint should lift (else add 'question' with the paper's words).
    'Q9(d)(iii)': {'picture': False},
    'Q9(d)(iv)': {'picture': False},

    # ---------------------------------------------------------------- Q10
    # (i) "3", (ii) "3" and (iii)-(iv) "2×3", printed inside two sentences: a card per roman, the equation shown.
    'Q10(a)': {'split': [
        {'question': 'Define (i) reduction,', 'rows': [('pt', 0, 3)], 'roman': 'i'},
        {'stem': ['Define'], 'question': 'reducing agent, in terms of electron transfer.',
         'rows': [('pt', 0, 3, {'unit': 'Q10(a)(ii)', 'note': 0})], 'roman': 'ii'},
        {'question': 'Identify (iii) the substance reduced,', 'rows': [('pt', 1, 3, {'unit': 'Q10(a)(ii)'})],
         'roman': 'iii', 'qfigure': _Q10EQ},
        {'stem': ['Identify'], 'question': 'the reducing agent, in the following balanced equation.',
         'rows': [('pt', 2, 3, {'unit': 'Q10(a)(ii)'})], 'roman': 'iv', 'qfigure': _Q10EQ}],
        'picture': False},
    # Figure 19 is needed only where the ask names its electrodes X and Y.
    'Q10(d)(i)': {'picture': False},
    'Q10(d)(ii)': {'picture': False},
    'Q10(d)(iv)': {'picture': False},
    'Q10(d)(vi)': {'picture': False},
    'Q10(d)(vii)': {'picture': False},
    'Q10(d)(viii)': {'picture': False},

    # ---------------------------------------------------------------- Q11
    # "4×3": each term's two halves …3. Line 2 ends on the "H H" of the scheme's ethene drawing beside it.
    'Q11(a)(i)': {'rows': [('pt', 0, 3), ('pt', 1, 3), ('pt', 2, 3, {'piece': 1, 'sep': ' H H'}), ('pt', 3, 3)],
                  'qfigure': _Q11U},
    # A drawing, "6": the scheme draws it (its letters are read as lines).
    'Q11(a)(ii)': {'rows': [('ask', 6, {'note': 'The scheme\'s structure is shown below.'})],
                   'solution': {'page': 27, 'rect': (330, 150, 455, 240),
                                'alt': 'The marking scheme\'s structure of ethene: two carbon atoms joined by a double '
                                       'bond, each carrying two hydrogen atoms.'}},
    # (i) "2×3" and (ii) "2×3" share one drawing; the scheme prices it in four lines under (ii): the two structures …3
    # each, the two circles …3 each. (i) has no lines of its own: its answer is the drawing, shown.
    'Q11(b)(i)': {'rows': [('ask', 6, {'note': 'The scheme draws the two structures, shown below, and gives 3 marks for '
                                               '"correct ethanol structure" and 3 for "correct ethanoic acid '
                                               'structure".'})],
                  'solution': {'page': 27, 'rect': (52, 478, 545, 553),
                               'alt': 'The marking scheme\'s structures: ethanol written CH3CH2OH with the OH circled, '
                                      'then "/" and ethanol drawn in full, two carbon atoms each with its hydrogen '
                                      'atoms and an OH on the second, the OH circled; ethanoic acid drawn in full, a '
                                      'carbon with three hydrogen atoms joined to a carbon with a double-bonded O and '
                                      'an OH, that group circled, then "/" and CH3COOH with the COOH circled.'}},
    'Q11(b)(ii)': {'rows': [('crit', 4, 3), ('crit', 5, 3)]},

    # ---------------------------------------------------------------- Q12
    # The term "6", the energy change "4×3" (two routes, "or" between; the second route's lines "3×3" and "3") and the
    # mass "2×2": a card each. The equations are in the stem.
    'Q12(a)': {'split': 'asks', 'picture': False,
               'groups': [{}, {'note': 'The scheme calls the three equations above A, B and C, in the order printed.'},
                          {'stem': _Q12A}]},
    # Four asks, "3" each: a card each. The reaction is printed in the ask; the underline is shown.
    'Q12(b)(iii)': {'split': 'asks', 'picture': False,
                    'groups': [{}, {},
                               {'stem': ['Identify a species acting as an acid in the following reaction.',
                                         'H2O + HF ⇌ H3O+ + F–']},
                               {'stem': ['Water may be described as amphoteric.'], 'qfigure': _Q12U}]},
    # "2×3" and "4", "2×3" and "2×3": a card each, the earlier ask in the later one's stem. Figure 22 is a photograph.
    'Q12(c)(i)': {'split': 'asks', 'picture': False,
                  'groups': [{}, {'stem': _Q12C + ['What volume of carbon dioxide at s.t.p. reacts with 0.8 moles of '
                                                   'potassium dioxide?']}]},
    'Q12(c)(ii)': {'split': 'asks', 'picture': False,
                   'groups': [{}, {'stem': _Q12C + ['How many moles of oxygen are produced in the reaction of 0.8 '
                                                    'moles of potassium dioxide?']}]},
    # "2" and "2": a card each, the comparison in the second's stem.
    'Q12(d)(ii)': {'split': 'asks',
                   'groups': [{}, {'stem': _Q12D + ['Compare the magnitude of the repulsion between two lone pairs and '
                                                    'the repulsion between two bonding pairs of electrons.']}]},
    # The reprint runs into the table's headings; the table is on the page.
    'Q12(d)(iii)': {'question': 'Supply the pieces of information A to E omitted from the columns of the table below.',
                    'picture': True},
}

# Topics the automatic filing gets plainly wrong (by the ask's own words).
_TOPICS = {
    'Q1(j)': '6-4',                                     # Coulomb's law
    'Q2(c)(i)': '0-0',                                  # a car's velocity
    'Q3(c)(iv)': '5-3', 'Q3(c)(v)': '5-3',              # the critical angle, total internal reflection
    'Q4(a)': '1-3', 'Q4(b)': '1-3',                     # Boyle's and Charles' laws
    'Q4(d)(i)': '1-3', 'Q4(d)(ii)': '1-3', 'Q4(d)(iii)': '1-3',   # pV = nRT, kinetic theory
    'Q6(a)(ii)': '0-8',                                 # work
    'Q6(c)': '6-12',                                    # the effects of an electric current
    'Q6(d)(v)': '7-8',                                  # radiation safety
    'Q7(e)(ii)': '8-0',                                 # electrons in a d subshell
    'Q7(f)': '8-1', 'Q7(i)': '8-1', 'Q7(k)': '8-1',     # crystals, dipoles, ionic conduction
    'Q9(a)(i)': '8-2', 'Q9(a)(ii)': '8-2', 'Q9(a)(iii)': '8-2',   # a primary standard solution
}
for _k, _v in _TOPICS.items():
    LEDGER.setdefault(_k, {})['topic'] = P + _v

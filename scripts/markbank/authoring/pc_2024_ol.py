"""Physics and Chemistry 2024 Ordinary Level: the units the scheme's cells do not settle on their own.

Read against the scheme (2024-ol.pdf, 32 pages, marking pages 5 to 29) and the paper (16 pages), each region
rendered and looked at on 10 December 2026. Every row is a line, or a piece of a line, the scheme prints; every
mark is the scheme's cell.

This scheme glues its cell onto the "any one" words at the end of an answer line ("... / etc any one use[6]",
"... any 2[4 + 2]"): the reader keeps the glued words in the line and finds no cell. The rows below keep the
answer's own piece of the line. A list closed "etc" is one row: the scheme pays one answer from it.
A line that names no answer ("one law", "two uses", "one precaution") is an unprinted row quoting it, as pc_all
does for "any correct example".
A list of interchangeable answers ("Name two ...", a matching table) is a menu: the first correct answer earns the
first addend (the SEC's own words for this item type in the older Ordinary schemes, "first three correct ...3×7,
second three correct ...3×2", 2017 Q5(d)).
Page 27 (Q12(a)) is set in three overlapping strips: its text layer repeats letters at the strip edges
("litm mus", "u niversal"); the page itself prints clean.
"""
_P4 = '[accept partial answer for 4]'
FIG10 = ('Figure 10 shows the electric field between the plates of a parallel‐plate capacitor when connected to a '
         'd.c. power supply unit (PSU).')
FIG11 = 'Figure 11 shows two arrangements of capacitors.'
TITRE = ('The titration was completed when 17.8 cm3 of 0.12 M hydrochloric acid reacted with 20.0 cm3 of the sodium '
         'hydroxide solution.')
SO2 = 'Figure 23 shows laboratory apparatus used in the preparation of sulphur dioxide (SO2) gas.'
STAGE1 = 'In stage I, a dilute form of liquid B is used in the preparation of the gas.'
STAGE2 = 'In stage II, a concentrated form of liquid B is used in the separation of a pure sample of the gas.'
STAGE3 = 'In stage III, samples of the gas are collected.'
FIG23 = {'page': 13, 'rect': (418, 98, 545, 368),
         'alt': 'Figure 23: three upright tubes joined by bent glass tubing, headed Stage I, Stage II and Stage III '
                'from left to right. A tap funnel labelled B sits in the top of the left-hand tube, which holds a '
                'solid labelled A at its bottom and stands over a Bunsen burner. The middle tube holds a liquid '
                'labelled B; the right-hand tube is labelled SO2.'}
_A, _AM = 'A', 'the solid at the bottom of the left-hand tube, at stage I'
_B, _BM = 'B', 'the liquid in the tap funnel above the left-hand tube, and the liquid in the middle tube, at stage II'


def _only(words, cell, extra=''):
    return f'The scheme prints only "{words}" for this part, priced "{cell}".' + (' ' + extra if extra else '')


def _list(cell):
    return f'The scheme ends this list "etc" and prints "{cell}". {_P4}'


LEDGER = {
    # ---------------------------------------------------------------- Q1 --
    # "one law" names no answer; "[accept F=ma]" is printed under it.
    'Q1(c)': {'rows': [('unprinted', 6, _only('one law', '[6]', 'It adds "[accept F=ma]". ' + _P4))]},
    # Five lines of "/" alternatives, then "any one [6]" on a line of its own.
    'Q1(f)': {'rows': [('pt', [0, 1, 2, 3, 4], 6, {'piece': 1, 'sep': ', etc.', 'note': _list('any one [6]')})]},
    'Q1(h)': {'rows': [('pt', 0, 6, {'piece': 1, 'sep': '/ etc', 'note': _list('any one use[6]')})]},
    # Two criteria on one line, "[4 + 2]" in the order printed.
    'Q1(k)': {'rows': [('crit', 0, 4, {'piece': 1, 'sep': ','}),
                       ('crit', 0, 2, {'piece': 2, 'sep': ',', 'note': '[incorrect direction …( -1 )]; ' + _P4})]},
    # "List two items": three printed, "any 2[4 + 2]" glued to the line, so no menu can be cut from it; one row on
    # the cell's total.
    'Q1(n)': {'rows': [('pt', 0, 6, {'piece': 1, 'sep': ' any 2',
                                     'note': 'The scheme prices any two of these three items "[4 + 2]".'})]},
    # Faraday's law or Lenz's law in words, or the law as a formula (a stacked fraction the text layer splits).
    'Q1(o)': {'rows': [('pt', [0, 1], 6, {'note': 'The scheme prices any one law "[6]", and also accepts the law as '
                                                   'the formula shown below. ' + _P4})],
              'solution': {'page': 6, 'rect': (98, 670.5, 148, 693),
                           'alt': 'The marking scheme\'s formula: E equals minus d phi over d t.'}},
    'Q1(p)': {'rows': [('crit', 0, 4, {'piece': 1, 'sep': ','}),
                       ('crit', 0, 2, {'piece': 2, 'sep': ',', 'note': '[incorrect direction…( -1 )]; ' + _P4})]},
    # The list closes "..etc", then "Any one method" on a line of its own.
    'Q1(q)': {'rows': [('pt', [0, 1], 6, {'piece': 1, 'sep': '..etc', 'note': _list('Any one method [6]')})]},
    'Q1(r)': {'rows': [('any', [0], 2, [4, 2], {'sep': ','})]},

    # ---------------------------------------------------------------- Q2 --
    # The scheme prints (ii)'s ask, "Define (ii) work", as a line under (i)'s answer and opens no unit for (ii): the
    # letter stays the reader's joint card on [9+6+3], without that line.
    'Q2(a)': {'drop': ['Define (ii) work'],
              'note': 'The scheme prints part (ii) as "Define (ii) work" and its answer "force × distance /Fxs", and '
                      'prices (i), (ii) and (iii) with one cell, "[9+6+3]", printed after (iii).'},
    # One line of working priced "[4+2]": one row on the cell's total.
    'Q2(b)(i)': {'rows': [('pt', 0, 6, {'note': 'The scheme prices this line "[4+2]". [no unit or incorrect unit '
                                                '(-1)] ' + _P4})]},
    'Q2(b)(iii)': {'rows': [('pt', 0, 6, {'note': 'The scheme prices this line "[4+2]". [no unit or incorrect unit '
                                                  '(-1)] ' + _P4})]},
    'Q2(b)(iv)': {'rows': [('crit', 0, 4, {'piece': 1, 'sep': ','}),
                           ('crit', 0, 2, {'piece': 2, 'sep': ',', 'note': 0})]},
    'Q2(b)(v)': {'rows': [('any', [0], 2, [4, 2], {'sep': ','})]},
    # The scheme fills the statement's three blanks in its reprint, the words in bold: "[6+2+1]".
    'Q2(c)(i)': {'rows': [('rpwords', [(1, 12), (2, 7), (2, 10)], 3, [6, 2, 1])]},
    # G and M in the order asked: "[4 + 2]".
    'Q2(c)(ii)': {'rows': [('pt', 0, 4, {'piece': 1, 'sep': ','}), ('pt', 0, 2, {'piece': 2, 'sep': ',', 'note': 0})],
                  'picture': True},

    # ---------------------------------------------------------------- Q3 --
    # (ii)'s "any one law[6]" is glued to its last line, so the reader ran (ii) on into (iii)'s [4+2].
    'Q3(a)(ii)': {'rows': [('pt', [0, 1, 2], 6, {'note': 'The scheme prices any one law "[6]". [reflection instead of '
                                                         'refraction..(-1)] ' + _P4})]},
    # "//": the pins method or the ray-box method, each [4+2].
    'Q3(a)(iii)': {'rows': [('pt', 0, 4, {'piece': 1, 'sep': '//', 'route': 'pins'}),
                            ('pt', 1, 2, {'piece': 1, 'sep': '//', 'route': 'pins'}),
                            ('pt', 0, 4, {'piece': 2, 'sep': '//', 'route': 'ray-box'}),
                            ('pt', 1, 2, {'piece': 2, 'sep': '//', 'route': 'ray-box', 'note': 0})]},
    'Q3(c)(iii)': {'rows': [('unprinted', 9, _only('two uses', '[6+3]', _P4))]},

    # ---------------------------------------------------------------- Q4 --
    'Q4(a)(ii)': {'rows': [('unprinted', 4, _only('any other example of a thermometric property', '[4]',
                                                  '[accept partial answer for 2]'))]},
    # "Identify the two fixed points": either first.
    'Q4(a)(iii)': {'rows': [('any', [0, 1], 2, [6, 2])]},
    'Q4(b)(i)': {'rows': [('crit', 0, 3), ('crit', 1, 6), ('crit', 2, 6)]},
    'Q4(c)': {'skip': 'the stem\'s five terms, read as an answer line'},
    # The scheme fills the five blanks in its reprint, the words in bold: "[6+2+2+2+2]". The fifth, "temperature",
    # falls on the line after the reprint's, so it is its own row; the other four are the menu.
    'Q4(c)(i)': {'rows': [('rpwords', [(1, 2), (1, 6), (1, 10), (1, 14)], 4, [6, 2, 2, 2]),
                          ('pt', 0, 2, {'piece': 1, 'sep': '.',
                                        'note': 'The scheme fills the five blanks and prices them "[6+2+2+2+2]".'})],
                 'question': 'Copy and complete the following statement of Boyle’s law in your answerbook: “The '
                             '. . . . . . . . . . . . of a fixed . . . . . . . . . . . . of gas is . . . . . . . . . . . . '
                             'proportional to the . . . . . . . . . . . . at constant . . . . . . . . . . . . .”',
                 # Its reprint is the scheme's completed statement, so the paper page is not found from it: the
                 # paper's list of terms is cropped instead.
                 'qfigure': {'page': 5, 'rect': (105, 345, 455, 367),
                             'alt': 'The paper\'s list of five terms: temperature, pressure, mass, volume, '
                                    'inversely.'}},

    # ---------------------------------------------------------------- Q5 --
    'Q5(a)(ii)': {'rows': [('crit', 0, 3), ('crit', 1, 3), ('crit', 2, 6, {'note': 0}), ('crit', 3, 3, {'note': 1})]},
    # Line 0 and the end of line 1 are the stacked fractions charge/voltage and Q/V, shown as printed.
    'Q5(b)(i)': {'rows': [('pt', 1, 6, {'piece': 1, 'sep': '/',
                                        'note': 'The scheme also accepts the definition written as a fraction, shown '
                                                'below. ' + _P4})],
                 'solution': {'page': 13, 'rect': (243, 480, 300, 510),
                              'alt': 'The marking scheme\'s fractions: charge over voltage, or Q over V.'}},
    'Q5(b)(iii)': {'lead': [FIG10], 'picture': True},
    'Q5(b)(iv)': {'lead': [FIG10], 'picture': True},
    'Q5(b)(vi)': {'lead': [FIG11], 'picture': True},

    # ---------------------------------------------------------------- Q6 --
    # The statement in words opens and closes with a bracket, so the reader filed it as a note; it is the row's
    # note here, beside the equation.
    'Q6(a)(i)': {'rows': [('pt', 0, 6, {'note': 0})]},
    'Q6(b)(ii)': {'rows': [('pt', 0, 6, {'piece': 1, 'sep': '/ etc', 'note': _list('Any one source [6]')})]},
    'Q6(b)(iv)': {'rows': [('any', [0], 2, [6, 3], {'sep': ','})]},
    # The matching table: each term printed against its description, "[6+6+2+2+2]".
    'Q6(c)(i)': {'rows': [('any', [0, 1, 2, 3, 4], 5, [6, 6, 2, 2, 2])]},
    'Q6(d)(vi)': {'rows': [('unprinted', 6, _only('one precaution', '[6]', _P4))]},

    # ---------------------------------------------------------------- Q7 --
    # The list to choose from is printed on the paper below the ask.
    'Q7(c)': {'rows': [('any', [0], 2, [4, 2], {'sep': ','})],
              'question': 'Select two alkali metals from the following list: potassium magnesium nitrogen lithium '
                          'argon'},
    # The answers are set in the reprint's type, so the reader read them as part of the question.
    'Q7(e)': {'rows': [('rp', 1, 6, {'piece': 1, 'sep': '..etc', 'note': _list('Any one characteristic [6]')})],
              'question': 'State one characteristic of metallic bonding.'},
    'Q7(g)': {'rows': [('pt', 0, 6, {'note': 'The scheme prices any one substance "[6]". ' + _P4})]},
    'Q7(h)': {'question': 'Calculate the percentage by mass of oxygen in beryllium oxide (BeO). [Be = 9, O = 16]'},
    # Line 0 is the reprint's equation with its blanks.
    'Q7(l)': {'rows': [('pt', 1, 6, {'note': 0})]},
    'Q7(n)': {'rows': [('any', [0], 2, [4, 2], {'sep': ','})]},
    'Q7(o)': {'rows': [('pt', 0, 6, {'note': 'The scheme prices any one test "[6]". ' + _P4})]},
    # Line 0 is the end of the ask, "(C2H2)?".
    'Q7(p)': {'rows': [('pt', 1, 6, {'note': 0})],
              'question': 'How many electrons are present in the triple bond between the two carbon atoms in ethyne '
                          '(C2H2)?'},
    'Q7(r)': {'rows': [('pt', 0, 6, {'piece': 1, 'sep': ' etc', 'note': _list('any one property[6]')})]},

    # ---------------------------------------------------------------- Q8 --
    # Three definitions, the molecule's wrapped over two lines: "[9+6+3]" in the order printed.
    'Q8(a)(i)': {'rows': [('pt', 0, 9), ('pt', [1, 2], 6), ('pt', 3, 3)]},
    # Hydrogen's and helium's group numbers in the order asked: "[4+2]".
    'Q8(a)(ii)': {'rows': [('pt', 0, 4, {'piece': 1, 'sep': ' and '}),
                           ('pt', 0, 2, {'piece': 2, 'sep': ' and ',
                                         'note': 'The scheme prints "1 and 18/8/0" and prices it "[4+2]".'})]},
    # The answer is set in the reprint's (regular) type, so the reader read it as part of the question; no menu can
    # be cut from it, so one row on the cell's total.
    'Q8(b)(ii)': {'rows': [('rp', 1, 6, {'piece': 1, 'sep': '..etc',
                                         'note': 'The scheme ends this list "etc" and prices two properties "[4+2]". '
                                                 + _P4})],
                  'question': 'State two properties of this type of bonding.'},
    'Q8(b)(iii)': {'rows': [('pt', 0, 6, {'piece': 1, 'sep': '..etc', 'note': _list('Any one use [6]')})]},
    'Q8(b)(v)': {'rows': [('pt', 0, 6, {'piece': 1, 'sep': '..etc', 'note': _list('any one use[6]')})]},

    # ---------------------------------------------------------------- Q9 --
    # The two blanks of the equation: "[6 + 6]".
    'Q9(a)(iii)': {'rows': [('pt', 0, 6, {'piece': 1, 'sep': ','}), ('pt', 0, 6, {'piece': 2, 'sep': ',', 'note': 0})]},
    # "from part (iii)": the equation is printed on the page.
    'Q9(a)(iv)': {'picture': True},
    # The reaction is set on its own line after the ask.
    'Q9(b)(ii)': {'rows': [('any', [0], 2, [6, 6], {'sep': ','})],
                  'question': 'Identify the two bases in the following reaction: NH4+ + OH– ⇌ NH3 + H2O'},
    # "in this reaction": (ii)'s equation, printed on the page.
    'Q9(b)(iii)': {'picture': True},

    # --------------------------------------------------------------- Q10 --
    # Rinsing, filling, emptying: three steps set apart by "//" and wrapped over four lines, "[6+2+1]" in order.
    'Q10(ii)': {'rows': [('pt', [0, 1, 2, 3], 6, {'piece': 1, 'sep': '//'}),
                         ('pt', [0, 1, 2, 3], 2, {'piece': 2, 'sep': '//'}),
                         ('pt', [0, 1, 2, 3], 1, {'piece': 3, 'sep': '//'})]},
    'Q10(v)': {'rows': [('pt', 0, 6, {'piece': 1, 'sep': '.. etc', 'note': _list('one precaution [6]')})]},
    # "Or": the titration formula (maths-font fractions, shown as printed) or the moles; each line [3]. The moles
    # route is the rows; the formula route is the solution crop. "0.1188 M" under the reprint carries no mark.
    'Q10(viii)': {'rows': [('pt', 4, 3, {'piece': 1, 'sep': '['}), ('pt', 5, 3, {'piece': 1, 'sep': '['}),
                           ('pt', 6, 3, {'piece': 1, 'sep': '[',
                                         'note': 'The scheme also accepts the titration formula, its values '
                                                 'substituted and the answer, shown below, each line priced [3].'})],
                  'question': 'Calculate the concentration of the sodium hydroxide solution.',
                  'lead': [TITRE],
                  'solution': {'page': 24, 'rect': (65, 108, 560, 218),
                               'alt': 'The marking scheme\'s first route: M1V1/n1 = M2V2/n2; 17.8 x 0.12 over 1 = '
                                      '20 x M2 over 1; M2 = 0.107 moles per litre; each line [3].'}},
    'Q10(ix)': {'rows': [('unprinted', 12, _only('two precautions', '[6 + 6]', _P4))]},

    # --------------------------------------------------------------- Q11 --
    # The scheme draws two structures either side of "Or", then "structural formula shown [6]".
    'Q11(a)(ii)': {'rows': [('ask', 6, {'note': 'The scheme draws the structure, shown below, and prices it '
                                                '"structural formula shown [6]". ' + _P4})],
                   'solution': {'page': 25, 'rect': (70, 220, 180, 348),
                                'alt': 'The marking scheme\'s two structures, either side of "Or": a straight chain '
                                       'of four carbon atoms with ten hydrogen atoms; and a chain of three carbon '
                                       'atoms with a CH3 group on the middle one.'}},
    'Q11(a)(iii)': {'rows': [('pt', 0, 6, {'note': 'The scheme prices any one other use "[6]". ' + _P4})]},
    'Q11(b)(ii)': {'rows': [('pt', 0, 6, {'note': 'The scheme prices any one "[6]". ' + _P4})]},
    'Q11(c)': {'skip': 'the stem\'s equation, read as an answer line'},
    'Q11(c)(i)': {'rows': [('pt', 0, 6, {'note': 0})], 'picture': True},
    'Q11(c)(ii)': {'picture': True},
    'Q11(c)(iii)': {'picture': True},

    # --------------------------------------------------------------- Q12 --
    # (i) and (iii) carry no reprint the paper's page can be found from, so Figure 23 is cropped from the paper.
    # Line 0 of (i) is its ask.
    'Q12(a)(i)': {'rows': [('pt', 1, 6, {'note': 0})], 'question': 'Identify solid A used in stage I.',
                  'lead': [SO2, STAGE1], 'qfigure': dict(FIG23, labels=[(_A, _AM, True), (_B, _BM, False)])},
    'Q12(a)(ii)': {'picture': True},
    # Line 0 is the end of the ask; line 2 is (iv)'s lead-in.
    'Q12(a)(iii)': {'rows': [('pt', 1, 6, {'note': 0})],
                    'question': 'Which product in the reaction is removed by liquid B in stage II?',
                    'lead': [STAGE2], 'qfigure': dict(FIG23, labels=[(_A, _AM, False), (_B, _BM, True)])},
    # " r" is a letter of the reprint's strip read into the line.
    'Q12(a)(iv)': {'rows': [('pt', 0, 6, {'piece': 1, 'sep': ' r', 'note': _P4})],
                   'lead': [STAGE3], 'picture': True},
    # The text layer repeats letters at the strip edges ("litm mus", "u niversal"): the answer is shown as printed.
    'Q12(a)(v)': {'rows': [('ask', 6, {'note': 'The scheme\'s answer, shown below, is priced "[6]". ' + _P4})],
                  'solution': {'page': 27, 'rect': (95, 454, 560, 469),
                               'alt': 'The marking scheme\'s answer: (It turns moist) blue litmus paper red / (mix '
                                      'with water and add) universal indicator.'}},
    # Line 1, "evel", is the page footer's "Level".
    'Q12(a)(vi)': {'rows': [('pt', 0, 3)], 'lead': [SO2]},
    'Q12(b)': {'skip': 'the stem\'s equation, read as an answer line'},
    'Q12(b)(i)': {'rows': [('pt', 0, 6, {'note': 0})]},
    # The scheme glues "Li2O2reacted", so the reprint is not found.
    'Q12(b)(iii)(a)': {'question': 'the number of moles of Li2O2 reacted,'},
    # The answer opens and closes with a bracket, so the reader filed it as a note: shown as printed.
    'Q12(b)(iv)': {'rows': [('ask', 6, {'note': 'The scheme\'s answer, shown below, is priced "[6]". ' + _P4})],
                   'solution': {'page': 28, 'rect': (95, 458, 300, 478),
                                'alt': 'The marking scheme\'s answer: (It provides) oxygen (to breathe).'}},
    # The completed table: the six answers set in bold among the three entries the paper gives. No menu can be cut
    # from its lines (the two-word names), so the table is shown as printed on the cell's total.
    'Q12(c)(i)': {'rows': [('ask', 21, {'note': 'The scheme completes the table, shown below, and prices the six '
                                                'entries "[6+6+3+2+2+2]".'})],
                  'question': 'Copy and complete the following table showing the hydrides formed:',
                  'picture': True,
                  'solution': {'page': 29, 'rect': (70, 104, 530, 214),
                               'alt': 'The marking scheme\'s completed table: for nitrogen, chlorine and sulfur, the '
                                      'formulas NH3, HCl and H2S; the names ammonia, hydrogen chloride and hydrogen '
                                      'sulfide; the shapes pyramidal, linear and v-shaped.'}},
    # "//" sets the two criteria side by side: "[4+2]" in the order printed. Lines 1-20 are the file's print record.
    'Q12(c)(iii)': {'rows': [('crit', 0, 4, {'piece': 1, 'sep': '//'}),
                             ('crit', 0, 2, {'piece': 2, 'sep': '//', 'note': 0})]},
}

# Topics the vocabulary files plainly wrong (an ask's own subject outvoted by a word of its stem or answer).
for _k, _t in {'Q1(a)': '0-9',          # the unit of energy, not speed
               'Q1(c)': '0-2',          # Newton's laws of motion
               'Q1(f)': '1-3',          # the kinetic theory of gases, not momentum
               'Q1(q)': '7-6',          # detecting nuclear radiation, not the electroscope topic
               'Q2(b)(i)': '0-4',       # weight, not work
               'Q2(b)(iv)': '0-2',      # the forces on the ball, not work
               'Q6(b)(ii)': '5-5',      # a source of monochromatic light, not cells and batteries
               'Q7(c)': '8-0',          # alkali metals in the periodic table
               'Q7(e)': '8-1',          # metallic bonding
               'Q7(k)': '8-5',          # Hess's law, heat of reaction
               'Q11(c)(iii)': '8-5'}.items():  # moles from a heat of reaction
    LEDGER.setdefault(_k, {})['topic'] = 'physics-and-chemistry-' + _t

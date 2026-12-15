"""What a reader cannot decide for a sitting: each unit's topic (with its reason), crop
overrides, and what the paper or scheme prints wrongly (recorded, never corrected).

Topics are jc-mathematics curriculum topics (curriculum.ts). Each unit is filed by what
ITS parts ask (CARD-STANDARD 1, R9), never by the question above it; a second topic is
listed only when the unit's own parts need both. The reason is twelve words or fewer, the
way the Leaving Cert readers record theirs (standard-model/stage1/READING.md).

Unit keys are the card suffix: 'q1-a', 'q1-b' (all romans of (b)), 'q2-a-i-ii', 'q11-c-d', 'q13'.
"""

SITTINGS = {
    (2026, 'hl'): {
        'general_notes': [3, 4, 6],
        # "On the grid below, draw ..." -- the 1 cm grids are what the student draws on
        'keep_boxes': [(18, 200), (18, 500)],
        # Alex, 15 Dec 2026 (JC-LANE.md "Which parts go on one card"): a part that needs what the student
        # made in an earlier part goes on one card with it; each part keeps its own printed scale.
        'joins': [
            {'units': ['q7-a-ii', 'q7-b-i'],
             'why': '(b)(i) shows the equations from the Venn diagram completed in (a)(ii); its three missing values are the student\'s.'},
            {'units': ['q8-a', 'q8-b', 'q8-c'],
             'why': '(b) reads estimates from the graph drawn in (a)(ii); (c) names the pattern in the table filled in (a)(i).'},
        ],
        # p19: the prism (its length (h + 4) cm) is printed after Q10(b)(i)'s box and is what (b)(ii) needs.
        'contexts': [(10, 'b', 'i', 'This triangle forms the ends')],
        'topics': {
            'q1-a': ('4-0', None, 'Lists every outcome of spinner and die in a sample-space table.'),
            'q1-b': ('4-1', None, 'Probability of single and combined equally likely outcomes.'),
            'q2-a-i-ii': ('4-3', None, 'Draws a histogram from a grouped table and reads it.'),
            'q2-a-iii': ('4-4', None, 'Estimates a mean from grouped data using mid-interval values.'),
            'q2-b': ('4-3', None, 'Completes a pie chart from a frequency table.'),
            'q3-a': ('1-6', ['1-4'], 'Currency conversion, then a charge written as a percentage.'),
            'q3-b-i-ii': ('1-6', None, 'Income tax at two rates, tax credits and net income.'),
            'q3-b-iii': ('1-6', None, 'Works back from a net pay rise to gross income.'),
            'q4-a': ('2-5', None, 'Reads co-ordinates of points from the co-ordinate diagram.'),
            'q4-b': ('2-5', None, 'Finds the intercept of a line through a given point.'),
            'q4-c': ('2-5', None, 'Uses the distance formula to test whether a triangle is isosceles.'),
            'q4-d': ('2-6', None, 'Draws the image of a triangle under central symmetry.'),
            'q5-a': ('1-5', None, 'Divides an amount in a given ratio.'),
            'q5-b': ('1-8', None, 'Time from distance and speed, converted to minutes.'),
            'q6-a': ('3-6', None, 'Completes a mapping diagram for a linear function.'),
            'q6-b': ('3-6', None, 'Decides which mapping diagram is not a function, with reason.'),
            'q7-a-i': ('1-7', None, 'Describes the students in one region of a three-set Venn diagram.'),
            'q7-a-ii-b-i': ('1-7', ['3-1'], 'Completes a three-set Venn diagram, then forms equations from it.'),
            'q7-b-ii': ('3-3', None, 'Solves a pair of simultaneous linear equations.'),
            'q8-a-b-c': ('3-6', ['3-0'], 'Tabulates, graphs and reads an exponential function; names its pattern.'),
            'q8-d': ('1-1', ['1-3'], 'Evaluates the function and writes it in scientific notation.'),
            'q9-a': ('3-3', None, 'Solves a quadratic equation to two decimal places.'),
            'q9-b': ('3-2', None, 'Combines two algebraic fractions into a single fraction.'),
            'q9-c': ('3-6', None, 'Finds coefficients of a quadratic function from its intercepts.'),
            'q10-a': ('2-1', None, 'Draws shapes with a given perimeter and area on a grid.'),
            'q10-b-i': ('2-1', None, 'Uses the area of a triangle to find its base.'),
            'q10-b-ii': ('2-2', ['3-3'], 'Volume of a triangular prism leads to a quadratic in h.'),
            'q11-a': ('2-4', ['2-5'], 'Slope as a ratio of sides of a right-angled triangle.'),
            'q11-b': ('2-4', None, 'Finds the length of the incline with the theorem of Pythagoras.'),
            'q11-c-d': ('2-4', None, 'Finds an angle and a side using trigonometric ratios.'),
            'q12-a': ('2-3', None, 'Finds angles using circle and triangle theorems.'),
            'q12-b': ('2-3', None, 'Constructs a triangle from one side and two angles.'),
            'q13': ('2-2', ['2-4'], 'Cylinder net is a rectangle; Pythagoras gives the radius.'),
        },
        'misprints': [
            'Scheme p7: Q1 headed "Model Solution – 10 marks"; its scales are 5C (p7) and 10D (p7), 15 marks.',
            'Scheme p10-11: Q3 headed "Model Solution – 25 marks"; its scales are 15D, 10D and 5C, 30 marks.',
            'Scheme p20-21: Q9 headed "Model Solution – 25 marks"; its scales are 5C, 5C and 10D, 20 marks.',
            'Scheme p24-25: Q11 headed "Model Solution – 25 marks"; its scales are 5C, 5C and 10D, 20 marks.',
            'Both sets of totals add to the paper\'s 270 marks (cover, p1). Cards carry the scale each unit is marked on.',
        ],
    },
    (2026, 'ol'): {
        'general_notes': [3, 4, 6],
        'keep_boxes': [],
        'topics': {
            'q1-a': ('1-0', None, 'Addition, multiplication and division with brackets.'),
            'q1-b-c': ('1-2', ['1-0'], 'Midpoint of two numbers, then a lowest common multiple.'),
            'q2-a': ('1-6', None, 'Totals a shopping bill and works out the change.'),
            'q2-b': ('4-0', None, 'Lists and counts the possible meal choices.'),
            'q3-a': ('4-3', None, 'Tallies data into a frequency table and a line plot.'),
            'q3-b': ('4-4', ['4-2'], 'Mode as the measure of centre; bias from survey timing.'),
            'q3-c': ('4-3', None, 'Measures pie chart angles and finds a frequency from one.'),
            'q4-a-i-ii': ('1-8', None, 'Reads distance and stopped time from a distance-time graph.'),
            'q4-a-iii': ('1-8', ['2-0'], 'Adds the race duration from the graph to a start time.'),
            'q4-a-iv': ('1-8', None, 'Fastest stage judged by the steepness of the graph.'),
            'q4-b': ('1-8', ['1-4'], 'Minutes as a fraction of an hour, then average speed.'),
            'q5-a-b': ('2-1', None, 'Area of a square; side length from the perimeter.'),
            'q5-c': ('3-2', None, 'Multiplies out two binomials for the area of a rectangle.'),
            'q5-d': ('2-3', None, 'Finds angles using the triangle and straight-angle theorems.'),
            'q6-a-b': ('3-0', None, 'Continues a pattern of sticks and tabulates the terms.'),
            'q6-c-d': ('3-0', None, 'Next term of a linear pattern and its type, with reason.'),
            'q6-e': ('3-0', ['3-3'], 'Uses the nth term 2n + 1, forwards and backwards.'),
            'q7-a': ('4-3', None, 'Reads totals and class boundaries from a grouped frequency table.'),
            'q7-b': ('4-4', None, 'Mean and median of five weights.'),
            'q7-c': ('1-6', None, 'Removes a fee from a total and shares the rest equally.'),
            'q7-d': ('1-6', None, 'Converts euro to sterling at a given exchange rate.'),
            'q8-a': ('2-5', None, 'Reads co-ordinates of points from the co-ordinate diagram.'),
            'q8-b-c': ('2-6', None, 'Axes of symmetry and the image under axial symmetry.'),
            'q8-d': ('2-1', None, 'Area of a triangle drawn on the co-ordinate grid.'),
            'q8-e': ('2-5', None, 'Equation of a line from its slope and a point.'),
            'q9-a-b-c': ('1-6', None, 'Gross tax, tax credit, net tax and net income.'),
            'q10-a-b': ('1-7', None, 'Completes a two-set Venn diagram and reads a region.'),
            'q10-c-d': ('1-7', ['4-1'], 'Interprets set difference; probability from the Venn diagram.'),
            'q11-a': ('2-2', None, 'Radius from diameter, then the volume of a cylinder.'),
            'q11-b': ('2-2', None, 'Length of a box of candles, then its volume.'),
            'q12-a-b': ('3-2', None, 'Simplifies by collecting like terms; factorises a quadratic.'),
            'q12-c': ('3-6', None, 'Completes a mapping diagram for a linear function.'),
            'q13-a': ('2-4', None, 'Finds a side with the theorem of Pythagoras.'),
            'q13-b': ('2-4', None, 'Writes tan A as a fraction and finds the angle.'),
        },
        'misprints': [
            'Scheme p7: Q1 headed "Model Solution – 20 marks"; its scales are 10C and 5D, 15 marks.',
            'Scheme p12: Q5 headed "Model Solution – 25 marks"; its scales are 10D, 10C and 10D, 30 marks.',
            'Scheme p15-16: Q8 headed "Model Solution – 25 marks"; its scales are four 5C, 20 marks.',
            'Scheme p21: Q13 headed "Model Solution – 15 marks"; its scales are 10C and 10C, 20 marks.',
            'Both sets of totals add to the paper\'s 270 marks (cover, p1). Cards carry the scale each unit is marked on.',
            'Scheme p6 prints the 5-mark B scale as 0, 2, 5; Q4(a)(iv) (p11) and Q7(d) (p14) print Scale 5B (0, 3, 5). Cards use the ladder printed with the unit.',
        ],
    },
}

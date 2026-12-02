"""Encode the completed manual 2018 Higher reading before the ask reader runs."""
from pathlib import Path
from datetime import datetime, timezone
import hashlib
import json
import shutil

HERE = Path(__file__).resolve().parent
assert not (HERE / 'existing-reader.json').exists()
assert not (HERE / 'reading.json').exists()
# Manually transcribed printed marks and scheme PDF start pages.
topics = {
    1: [([35, 15], [4, 5]), ([40, 10], [5, 6]), ([20, 20, 10], [6, 7, 8]), ([50], [8])],
    2: [([35, 15], [9, 9]), ([35, 15], [9, 10]), ([30, 20], [11, 11]), ([50], [12])],
    3: [([50], [12]), ([50], [13]), ([40, 10], [13, 13]), ([35, 15], [14, 14])],
    4: [([50], [14]), ([35, 15], [15, 15]), ([50], [16]), ([50], [16])],
    5: [([25, 25], [17, 17]), ([50], [17]), ([50], [18]), ([30, 20], [19, 20])],
    6: [([15, 35], [20, 21]), ([50], [21]), ([50], [22]), ([50], [23])],
    7: [([50], [23]), ([50], [24]), ([50], [25]), ([30, 20], [26, 26])],
    8: [([5, 5, 30, 10], [26, 26, 26, 27]), ([5, 15, 30], [27]*3),
        ([10, 5, 20, 15], [27, 27, 27, 28]), ([10, 10, 30], [28]*3)],
    9: [([30, 20], [29, 29]), ([50], [30]), ([20, 20, 10], [30, 30, 31]), ([20, 15, 15], [31, 32, 32])],
    10: [([15, 25, 10], [32, 32, 33]), ([10, 10, 15, 15], [33]*4),
         ([30, 10, 10], [34]*3), ([5, 20, 25], [34, 34, 35])],
}
paper_pages = {1: 2, 2: 2, 3: 3, 4: 3, 5: 4, 6: 4, 7: 5, 8: 6, 9: 7, 10: 8}
romans = ['i', 'ii', 'iii', 'iv']
printed, asks, groups, totals, boundaries = [], [], [], [], []


def address(topic, question, part):
    return f'T{topic} Q({romans[question-1]})' + (f'({part})' if part != 'whole' else '')


for topic, questions in topics.items():
    for question, (marks, pages) in enumerate(questions, 1):
        assert sum(marks) == 50 and len(marks) == len(pages)
        totals.append(dict(topic=topic, question=question, expectedMarks=50, paperPage=paper_pages[topic]))
        for i, (mark, scheme_page) in enumerate(zip(marks, pages)):
            part = 'whole' if len(marks) == 1 else chr(ord('a')+i)
            row = dict(address=address(topic, question, part), topic=topic, question=question,
                       questionLabel=romans[question-1], sourcePart=part, paperPage=paper_pages[topic],
                       schemePage=scheme_page, marks=mark)
            printed.append(row)
            asks.append(dict(row, part=part))


def split(topic, question, part, suffixes, *, each=None, point_marks=None, reason):
    original = address(topic, question, part)
    i = next(i for i, a in enumerate(asks) if a['address'] == original)
    old = asks[i]
    rows = [dict(old, address=address(topic, question, part+'-'+suffix),
                 part=part+'-'+suffix, marks=each) for suffix in suffixes]
    if each is None:
        group = dict(id=original, topic=topic, question=question, paperPage=old['paperPage'],
                     schemePage=old['schemePage'], totalMarks=old['marks'],
                     addresses=[r['address'] for r in rows], reason=reason,
                     independentBoundaryReviewRequired=True)
        if point_marks is not None:
            assert sum(point_marks) == old['marks']
            group['unassignedPointMarks'] = point_marks
        else:
            group['sourceDoesNotGiveIndividualAllocations'] = True
        groups.append(group)
        for row in rows:
            row['sharedMarkingGroup'] = original
    else:
        assert each * len(rows) == old['marks']
        for row in rows:
            row['allocationInterpretation'] = reason
    boundaries.append(dict(address=original, delta=len(rows)-1, paperPage=old['paperPage'],
                           schemePage=old['schemePage'], reason=reason))
    asks[i:i+1] = rows


split(8, 2, 'b', ['a', 'b', 'c', 'd', 'e'], each=3,
      reason='Five fixed theatre labels, with three marks for each in the scheme.')
split(8, 3, 'a', ['type', 'use'], each=5,
      reason='Vase type and use are separately requested and answered with 5+5.')
split(8, 4, 'a', ['E', 'F'], each=5,
      reason='Two specified statue types with 5+5 in the scheme.')
split(8, 4, 'b', ['E', 'F'],
      reason='Two specified statue periods are requested and answered, but only ten overall is printed. First-reader two-request interpretation; no individual allocation is invented. Independent review required.')
split(8, 4, 'c', ['E', 'F'], point_marks=[8, 7, 8, 7],
      reason='Scheme explicitly requests two points on each statue, 8+7 and 8+7. First-reader two-response interpretation within the comparison; shared thirty retained pending independent boundary review.')
split(9, 1, 'a', ['sea-captain', 'large-animal'], each=15,
      reason='Scheme explicitly assigns fifteen to the summary of each named simile.')
split(9, 1, 'b', ['sea-captain', 'large-animal'], each=10,
      reason='Scheme requires explanation of both named similes with 10+10. First-reader one-award-per-simile interpretation requires independent review.')
split(10, 1, 'a', ['c', 'd', 'e', 'g', 'k'], each=3,
      reason='Five fixed Trier plan labels, each with three marks in the scheme.')
split(10, 2, 'a', ['event', 'monument'], each=5,
      reason='Event and monument are separately requested and answered with 5+5.')

continuations = {'T1 Q(ii)(a)': [6], 'T1 Q(iii)(a)': [7], 'T2 Q(ii)(a)': [10],
                 'T4 Q(i)': [15], 'T5 Q(ii)': [18], 'T5 Q(iii)': [19],
                 'T6 Q(i)(a)': [21], 'T6 Q(ii)': [22], 'T7 Q(i)': [24],
                 'T7 Q(ii)': [25], 'T9 Q(iii)(b)': [31]}
figures = {(8, 1): ([1], ['A']), (8, 2): ([2], ['B', 'C']), (8, 3): ([3], ['D']),
           (8, 4): ([4], ['E', 'F']), (10, 1): ([5], ['G']), (10, 2): ([6], ['H']),
           (10, 3): ([6], ['I']), (10, 4): ([7], ['J'])}
for row in asks:
    original = address(row['topic'], row['question'], row['sourcePart'])
    if original in continuations:
        row['schemeContinuationPages'] = continuations[original]
    if (row['topic'], row['question']) in figures:
        row['paperXPages'], row['paperXFigures'] = figures[row['topic'], row['question']]

counts = {t: sum(a['topic'] == t for a in asks) for t in range(1, 11)}
assert len(printed) == 78 and len(asks) == len({a['address'] for a in asks}) == 93
assert list(counts.values()) == [8, 7, 6, 5, 6, 5, 5, 22, 11, 18]
conflicts = [dict(address='T8 Q(iii)(b)', paperPage=6, schemePage=27, paperMarks=5, schemeMarks=5,
                  schemePointMarks=[10], schemePointMarksSum=10,
                  note='Scheme point line prints ten; both printed totals give five. Preserve all values.')]
source_issues = [dict(address='T10 Q(ii)(d)', paperPage=8, schemePage=33, paperXPage=6,
                      note='Scheme mentions Titus chariot; the supplied H is the spoils/menorah procession. Apparent panel mix-up requires independent review.'),
                 dict(address='T1 Q(iv)', paperPage=2, schemePage=8,
                      note='Agreement/disagreement labels appear reversed against the quoted objection. Preserve wording; independent interpretation review required.'),
                 dict(address='T6 Q(i)(a)', paperPage=4, schemePage=20,
                      note='Scheme says fled Tyre, then warned to leave Carthage, then arrived in Carthage. Internal place-name inconsistency retained.'),
                 dict(address='T6 Q(iv)', paperPage=4, schemePage=23,
                      note='Scheme opening says Aeneid or Odyssey; paper specifies Aeneid. Do not broaden the printed question.'),
                 dict(address='T5 Q(iv)(b)', paperPage=4,
                      note='Paper prints Do you thing. Question wording retained.')]
ledger = dict(sitting='2018-hl', readAt=datetime.now(timezone.utc).isoformat(),
              method='Independent visual paper reading and full scheme-text cross-check, saved before existing-reader output',
              paperStructure='Ten topics, four fifty-mark questions each; six questions from four topics across three groups for 300 candidate marks, 2000 offered marks.',
              printedPartsCount=78, asksCounted=93, newCardsAuthored=0,
              questionPagesInspected=list(range(1, 9)), paperXPagesInspected=list(range(1, 9)),
              schemePagesInspected=list(range(1, 41)), individualQuestionRendersInspected=list(range(2, 9)),
              individualIllustrationRendersInspected=list(range(1, 8)),
              individualWrittenSchemeRendersInspected=[8, 20, 23, 27, 28, 29, 33, 36, 37],
              inspectionNote='Complete texts and source overviews inspected; all question-bearing and illustrated pages inspected individually. Paper X 8 and scheme 38-39 are blank; scheme 40 is the back cover. First reading only.',
              sharedMarkingGroups=groups, responseBoundaries=boundaries, printedMarkConflicts=conflicts,
              sourceConflicts=source_issues,
              independentReviewRequired=['T8 Q(iv)(b) two periods with only shared ten',
                                         'T8 Q(iv)(c) two response groups within a comparison',
                                         'T9 Q(i)(b) simile-to-ten-mark mapping',
                                         'T10 Q(ii)(c) retained as one use-of-relief commentary',
                                         'All split/retained boundaries and recorded source issues'],
              markTotalChecks=totals, printedParts=printed, asks=asks)
(HERE / 'reading.json').write_text(json.dumps(ledger, ensure_ascii=False, indent=2)+'\n')
proof = dict(at=datetime.now(timezone.utc).isoformat(),
             readingSha256=hashlib.sha256((HERE / 'reading.json').read_bytes()).hexdigest(),
             readingNoteSha256=hashlib.sha256((HERE / 'READING.md').read_bytes()).hexdigest(),
             asks=93, readerRunYet=False)
(HERE / 'before-reader.json').write_text(json.dumps(proof, indent=2)+'\n')
renders = Path.cwd() / 'tmp/pdfs/classical-2018-hl'
evidence = HERE / 'source-images'
evidence.mkdir()
for name in ['paper-02.png', 'paper-04.png', 'paper-06.png', 'paper-07.png', 'paper-08.png',
             'scheme-08.png', 'scheme-20.png', 'scheme-23.png', 'scheme-27.png', 'scheme-28.png',
             'scheme-29.png', 'scheme-33.png', 'scheme-36.png', 'scheme-37.png',
             'illustrations-02.png', 'illustrations-04.png', 'illustrations-05.png', 'illustrations-06.png']:
    shutil.copy2(renders / name, evidence / name)
print(json.dumps(dict(printedParts=78, asks=93, byTopic=counts, readerRunYet=False)))

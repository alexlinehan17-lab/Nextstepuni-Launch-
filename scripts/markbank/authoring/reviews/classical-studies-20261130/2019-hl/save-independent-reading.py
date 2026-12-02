"""Encode the manual 2019 Higher reading before the existing ask reader runs."""
from pathlib import Path
from datetime import datetime, timezone
import hashlib
import json
import shutil

HERE = Path(__file__).resolve().parent
assert not (HERE / 'existing-reader.json').exists()
assert not (HERE / 'reading.json').exists()
# Transcribed from the inspected paper and scheme, not an ask parser.
# Each question lists printed part marks and corresponding scheme start pages.
topics = {
    1: [([40, 10], [4, 5]), ([40, 10], [5, 5]), ([10, 10, 30], [5, 5, 5]), ([50], [6])],
    2: [([30, 20], [6, 7]), ([25, 10, 15], [7, 8, 8]), ([20, 30], [8, 8]), ([50], [9])],
    3: [([30, 20], [10, 10]), ([50], [10]), ([50], [11]), ([30, 20], [12, 12])],
    4: [([50], [12]), ([40, 10], [13, 13]), ([50], [13]), ([50], [14])],
    5: [([50], [15]), ([50], [15]), ([35, 15], [16, 16]), ([40, 10], [16, 17])],
    6: [([35, 15], [17, 18]), ([50], [18]), ([35, 15], [19, 19]), ([50], [19])],
    7: [([35, 15], [20, 20]), ([50], [20]), ([30, 10, 10], [21, 21, 21]), ([30, 20], [21, 22])],
    8: [([5, 5, 10, 30], [22]*4), ([5, 5, 10, 30], [22]*4), ([5, 5, 30, 10], [23]*4), ([10, 5, 5, 30], [23]*4)],
    9: [([15, 25, 10], [24]*3), ([25, 25], [25]*2), ([25, 10, 15], [25, 26, 26]), ([40, 10], [26]*2)],
    10: [([15, 10, 10, 15], [27]*4), ([5, 10, 35], [27]*3), ([40, 10], [28]*2), ([15, 15, 20], [28, 28, 29])],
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
        assert sum(point_marks) == old['marks']
        groups.append(dict(id=original, topic=topic, question=question, paperPage=old['paperPage'],
                           schemePage=old['schemePage'], totalMarks=old['marks'],
                           addresses=[r['address'] for r in rows], unassignedPointMarks=point_marks,
                           reason=reason, independentBoundaryReviewRequired=True))
        for row in rows:
            row['sharedMarkingGroup'] = original
    else:
        assert each * len(rows) == old['marks']
        for row in rows:
            row['allocationInterpretation'] = reason
    boundaries.append(dict(address=original, delta=len(rows)-1, paperPage=old['paperPage'],
                           schemePage=old['schemePage'], reason=reason))
    asks[i:i+1] = rows


split(3, 1, 'b', ['corn', 'house'], each=10,
      reason='Two specified examples, with a reason for agreement/disagreement for both and 10+10 in the scheme.')
split(8, 4, 'a', ['standing-figure', 'infant'], each=5,
      reason='Two separately identified figures on Paper X, with 5+5 in the scheme.')
split(10, 1, 'a', ['a', 'd', 'e', 'ff', 'gg'], each=3,
      reason='Five fixed plan labels; the scheme explicitly gives three marks to each named label.')
split(10, 2, 'c', ['titus', 'constantine', 'differences'], point_marks=[5, 5, 4, 5, 5, 4, 4, 3],
      reason='Paper requests both descriptions and their differences; scheme separates 5+5+4, 5+5+4 and 4+3. First-reader three-response interpretation requires independent review. Shared thirty-five retained without assigning groups to responses.')

continuations = {'T1 Q(iii)(c)': [6], 'T2 Q(iii)(b)': [9], 'T3 Q(ii)': [11],
                 'T3 Q(iii)': [12], 'T4 Q(i)': [13], 'T4 Q(iii)': [14],
                 'T5 Q(ii)': [16], 'T5 Q(iv)(a)': [17], 'T6 Q(i)(a)': [18],
                 'T7 Q(ii)': [21], 'T9 Q(iii)(a)': [26]}
figures = {(8, 1): ([1], ['A']), (8, 2): ([2], ['B', 'C']), (8, 3): ([3], ['D']),
           (8, 4): ([3], ['E']), (10, 1): ([4], ['F']), (10, 2): ([5], ['G', 'H']),
           (10, 3): ([6], ['I']), (10, 4): ([6], ['J'])}
for row in asks:
    original = address(row['topic'], row['question'], row['sourcePart'])
    if original in continuations:
        row['schemeContinuationPages'] = continuations[original]
    if (row['topic'], row['question']) in figures:
        row['paperXPages'], row['paperXFigures'] = figures[row['topic'], row['question']]

counts = {t: sum(a['topic'] == t for a in asks) for t in range(1, 11)}
assert len(printed) == 85 and len(asks) == len({a['address'] for a in asks}) == 93
assert list(counts.values()) == [8, 8, 7, 5, 6, 6, 8, 17, 10, 18]
conflicts = [dict(address=a, paperPage=7, schemePage=p, paperMarks=25, schemeMarks=25,
                  schemePointMarks=[9, 9, 8], schemePointMarksSum=26,
                  note='Paper and scheme total print twenty-five; scheme components add to twenty-six. Preserve both.')
             for a, p in [('T9 Q(ii)(b)', 25), ('T9 Q(iii)(a)', 26)]]
ledger = dict(sitting='2019-hl', readAt=datetime.now(timezone.utc).isoformat(),
              method='Independent visual paper reading and full scheme-text cross-check, saved before existing-reader output',
              paperStructure='Ten topics, four fifty-mark questions each; six questions from four topics across three groups for 300 candidate marks, 2000 offered marks.',
              printedPartsCount=85, asksCounted=93, newCardsAuthored=0,
              questionPagesInspected=list(range(1, 9)), paperXPagesInspected=list(range(1, 9)),
              schemePagesInspected=list(range(1, 33)), individualQuestionRendersInspected=list(range(2, 9)),
              individualIllustrationRendersInspected=list(range(1, 7)),
              individualWrittenSchemeRendersInspected=[9, 10, 22, 23, 24, 25, 26, 27, 30, 31],
              inspectionNote='All paper and scheme text and source overviews inspected; all question-bearing pages and six illustrated Paper X pages inspected individually. Paper X 7-8 have no examination material. Scheme 30-31 is Appendix 1; 32 is the back cover. First reading only.',
              sharedMarkingGroups=groups, responseBoundaries=boundaries, printedMarkConflicts=conflicts,
              independentReviewRequired=['T10 Q(ii)(c) three-response boundary and group mapping',
                                         'T9 Q(i)(a) kept as one account: two point marks do not assign one to each story category',
                                         'All recorded split/choice judgments under the normal independent review'],
              markTotalChecks=totals, printedParts=printed, asks=asks)
(HERE / 'reading.json').write_text(json.dumps(ledger, ensure_ascii=False, indent=2)+'\n')
note = HERE / 'READING.md'
proof = dict(at=datetime.now(timezone.utc).isoformat(),
             readingSha256=hashlib.sha256((HERE / 'reading.json').read_bytes()).hexdigest(),
             readingNoteSha256=hashlib.sha256(note.read_bytes()).hexdigest(), asks=93, readerRunYet=False)
(HERE / 'before-reader.json').write_text(json.dumps(proof, indent=2)+'\n')
renders = Path.cwd() / 'tmp/pdfs/classical-2019-hl'
evidence = HERE / 'source-images'
evidence.mkdir()
for name in ['paper-03.png', 'paper-06.png', 'paper-07.png', 'paper-08.png', 'scheme-09.png',
             'scheme-10.png', 'scheme-22.png', 'scheme-23.png', 'scheme-24.png', 'scheme-25.png',
             'scheme-26.png', 'scheme-27.png', 'scheme-30.png', 'scheme-31.png', 'illustrations-04.png',
             'illustrations-05.png']:
    shutil.copy2(renders / name, evidence / name)
print(json.dumps(dict(printedParts=85, asks=93, byTopic=counts, readerRunYet=False)))

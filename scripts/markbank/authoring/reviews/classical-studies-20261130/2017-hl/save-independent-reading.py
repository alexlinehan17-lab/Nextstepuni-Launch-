"""Encode the completed manual 2017 Higher reading before the ask reader runs."""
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
    1: [([50],[4]), ([20,20,10],[5,5,5]), ([25,15,10],[5,6,6]), ([35,15],[6,7])],
    2: [([40,10],[8,8]), ([20,20,10],[9,9,9]), ([35,15],[10,10]), ([50],[10])],
    3: [([40,10],[11,11]), ([30,10,10],[12,12,12]), ([25,15,10],[12,12,13]), ([40,10],[13,13])],
    4: [([35,15],[14,14]), ([20,15,15],[14,14,15]), ([50],[15]), ([30,20],[15,16])],
    5: [([25,25],[16,16]), ([20,30],[17,17]), ([50],[18]), ([25,25],[18,19])],
    6: [([50],[19]), ([50],[20]), ([40,10],[20,21]), ([50],[21])],
    7: [([30,20],[22,22]), ([35,15],[23,23]), ([50],[24]), ([50],[24])],
    8: [([10,5,20,15],[25]*4), ([10,5,10,25],[25,25,25,26]), ([5,5,10,30],[26]*4), ([5,10,20,15],[26,26,26,27])],
    9: [([20,15,15],[27,27,28]), ([30,20],[28,29]), ([35,15],[29,30]), ([50],[30])],
    10: [([15,25,10],[30,30,31]), ([30,10,10],[31]*3), ([25,25],[32,32]), ([5,10,30,5],[32,32,32,33])],
}
paper_pages = {1:2,2:2,3:3,4:3,5:4,6:4,7:5,8:6,9:7,10:8}
romans = ['i','ii','iii','iv']
printed, asks, groups, totals, boundaries = [], [], [], [], []


def address(topic, question, part):
    return f'T{topic} Q({romans[question-1]})' + (f'({part})' if part != 'whole' else '')


for topic, questions in topics.items():
    for question, (marks, pages) in enumerate(questions, 1):
        assert sum(marks) == 50 and len(marks) == len(pages)
        totals.append(dict(topic=topic, question=question, expectedMarks=50, paperPage=paper_pages[topic]))
        for i, (mark, scheme_page) in enumerate(zip(marks, pages)):
            part = 'whole' if len(marks) == 1 else chr(ord('a')+i)
            row = dict(address=address(topic,question,part), topic=topic, question=question,
                       questionLabel=romans[question-1], sourcePart=part, paperPage=paper_pages[topic],
                       schemePage=scheme_page, marks=mark)
            printed.append(row)
            asks.append(dict(row,part=part))


def split(topic, question, part, suffixes, *, allocated=None, point_marks=None, reason):
    original = address(topic,question,part)
    i = next(i for i,a in enumerate(asks) if a['address'] == original)
    old = asks[i]
    rows = [dict(old,address=address(topic,question,part+'-'+s),part=part+'-'+s,marks=None) for s in suffixes]
    if allocated is None:
        assert sum(point_marks) == old['marks']
        groups.append(dict(id=original,topic=topic,question=question,paperPage=old['paperPage'],
                           schemePage=old['schemePage'],totalMarks=old['marks'],
                           addresses=[r['address'] for r in rows],unassignedPointMarks=point_marks,
                           reason=reason,independentBoundaryReviewRequired=True))
        for row in rows:
            row['sharedMarkingGroup'] = original
    else:
        assert len(allocated) == len(rows) and sum(allocated) == old['marks']
        for row, mark in zip(rows,allocated):
            row['marks'] = mark
            row['allocationInterpretation'] = reason
    boundaries.append(dict(address=original,delta=len(rows)-1,paperPage=old['paperPage'],schemePage=old['schemePage'],reason=reason))
    asks[i:i+1] = rows


split(2,2,'b',['account','explanation'],allocated=[15,5],
      reason='Explicit account fifteen (5,5,5) and explanation five. Internal scene/detail points do not create extra asks.')
split(5,4,'b',['Oedipus','Tiresias'],point_marks=[7,6,6,6],
      reason='Both named men must be treated, at least one point each. Two responses share twenty-five; the four point awards are not assigned to a man or expanded to four asks.')
split(6,3,'b',['hospitality','gift-giving'],allocated=[5,5],
      reason='Scheme requires both practices with two five-mark points. First-reader mapping requires independent review; part a remains holistic.')
split(7,1,'b',['Paulus','Varro'],allocated=[10,10],
      reason='Attitudes to both named commanders, with two ten-mark point awards. First-reader mapping requires independent review.')
split(8,1,'a',['identity','use'],allocated=[5,5],
      reason='Two requested facts answered with 5+5. Source identity issue remains unresolved.')
split(8,1,'c',['scenes','decoration'],allocated=[15,5],
      reason='Scheme explicitly labels three scene elements at five each and decoration at five; the three scene elements form one response.')
split(8,3,'c',['Atlas','Herakles','Athene'],point_marks=[4,3,3],
      reason='Scheme explicitly requires roles of all three characters. Preserve whole event context and shared ten; no character assigned four. Boundary review required.')
split(8,3,'d',['style','quality'],allocated=[15,15],
      reason='Scheme explicitly separates artistic style (8,7) from artistic quality (8,7).')
split(10,1,'a',['aa','b','c','f','g'],allocated=[3]*5,
      reason='Five fixed labels with five three-mark awards. aa is one feature; g figure/scheme mismatch remains unresolved.')
split(10,1,'b',['description','difference'],allocated=[18,7],
      reason='Explicit description (6,6,6) and difference seven.')
split(10,3,'a',['Commodus','Philip'],point_marks=[7,6,6,6],
      reason='Two points on the character of each man. Two responses share twenty-five; point values unassigned between men, not four asks.')
split(10,4,'c',['description','quality'],allocated=[20,10],
      reason='Explicit description (7,7,6) and artistic quality ten.')

continuations = {'T1 Q(iii)(a)':[6], 'T1 Q(iv)(a)':[7], 'T1 Q(iv)(b)':[8],
                 'T3 Q(iii)(b)':[13], 'T4 Q(iv)(a)':[16], 'T5 Q(i)(b)':[17], 'T5 Q(iv)(a)':[19],
                 'T6 Q(i)':[20], 'T6 Q(iii)(a)':[21], 'T6 Q(iv)':[22], 'T7 Q(i)(b)':[23],
                 'T8 Q(iv)(c)':[27], 'T9 Q(i)(b)':[28], 'T9 Q(ii)(a)':[29], 'T9 Q(iii)(a)':[30],
                 'T10 Q(iv)(c)':[33]}
figures = {(8,1):([1],['A']), (8,2):([2],['B','C']), (8,3):([3],['D']), (8,4):([4],['E']),
           (10,1):([5],['F']), (10,2):([6],['G','H']), (10,3):([7],['I','J']), (10,4):([7],['K'])}
for row in asks:
    original = address(row['topic'],row['question'],row['sourcePart'])
    if original in continuations:
        row['schemeContinuationPages'] = continuations[original]
    group = (row['topic'],row['question'])
    if group in figures:
        row['paperXPages'],row['paperXFigures'] = figures[group]
    if group == (6,4):
        row['choice'] = dict(kind='same-grid-alternative',choose=1,options=['Homer’s Odyssey','Virgil’s Aeneid'],
                             fixedComparison='Status and role of women in the Táin',
                             note='One fifty-mark comparison with both alternatives retained.')
counts = {t:sum(a['topic']==t for a in asks) for t in range(1,11)}
assert len(printed)==89 and len(asks)==len({a['address'] for a in asks})==105
assert list(counts.values())==[9,9,10,8,8,6,7,21,8,19]
assert len(boundaries)==12 and sum(b['delta'] for b in boundaries)==16
issues = [dict(address='T8 Q(i)(a)',paperPage=6,schemePage=25,paperXPage=1,
               note='Scheme calls A an amphora used for carrying wine and later names the François Vase. Photo shows wide flaring mouth and curled upright handles. Preserve source answer pending independent identity/use review.'),
          dict(address='T8 Q(i)(b)',schemePage=25,note='Ergotimos and Keitias printed; either name accepted. Retain exact wording.'),
          dict(address='T10 Q(i)(a)',schemePage=30,paperXPage=5,
               note='Scheme identifies g as surrounding ditch; figure g appears directed at wall and h at outer ditch. Possible g/h mismatch; preserve both, no substitute answer.'),
          dict(address='T7 Q(ii)(a)',paperPage=5,schemePage=23,
               note='Thirty-five-mark rubric mislabelled (b), before actual fifteen-mark (b). Preserve paper a=35 and b=15.'),
          dict(address='T5 Q(ii)(a)',schemePage=17,note='Three developed points printed in order (8,4,8), sum twenty; preserve order.')]
review = ['All twelve split boundaries and award mappings; three unallocated shared groups',
          'T2 Q(iii)(a) two accounts retained as one explanation',
          'T6 Q(i)/(iii)(a)/(iv) holistic comparisons/descriptions and retained either-work choice',
          'T7 Q(iii)/(iv) two extracts and love/morality discussions retained under whole rubrics',
          'T8 Q(i)(d) technique comparison and T8 Q(ii)(c) open materials slots',
          'T10 Q(ii)(a) baths comparison without separately labelled subtotals',
          'T10 Q(iii)(b) general portrait features kept together',
          'All source wording/identity issues, possible g/h mismatch and figure mappings']
ledger = dict(sitting='2017-hl',readAt=datetime.now(timezone.utc).isoformat(),
              method='Independent visual paper reading and full scheme-text cross-check, saved before existing-reader output',
              paperStructure='Ten topics, four fifty-mark questions each; six questions from four topics across three groups for 300 candidate marks, 2000 offered marks.',
              printedPartsCount=89,asksCounted=105,newCardsAuthored=0,
              questionPagesInspected=list(range(1,9)),paperXPagesInspected=list(range(1,9)),schemePagesInspected=list(range(1,37)),
              individualQuestionRendersInspected=list(range(2,9)),individualIllustrationRendersInspected=list(range(1,8)),
              individualWrittenSchemeRendersInspected=[9,17,19,21,23,25,26,30,31,32,33,34],
              inspectionNote='Complete texts and overviews inspected; all question-bearing and illustrated pages inspected individually. Paper X 8 and scheme 35 are labelled blank; scheme 36 is the back cover. First reading only.',
              sharedMarkingGroups=groups,responseBoundaries=boundaries,printedMarkConflicts=[],sourceConflicts=issues,
              independentReviewRequired=review,markTotalChecks=totals,printedParts=printed,asks=asks)
(HERE/'reading.json').write_text(json.dumps(ledger,ensure_ascii=False,indent=2)+'\n')
proof = dict(at=datetime.now(timezone.utc).isoformat(),readingSha256=hashlib.sha256((HERE/'reading.json').read_bytes()).hexdigest(),
             readingNoteSha256=hashlib.sha256((HERE/'READING.md').read_bytes()).hexdigest(),asks=105,readerRunYet=False)
(HERE/'before-reader.json').write_text(json.dumps(proof,indent=2)+'\n')
renders = Path.cwd()/'tmp/pdfs/classical-2017-hl'
evidence = HERE/'source-images'
evidence.mkdir()
for name in ['paper-02.png','paper-04.png','paper-05.png','paper-06.png','paper-08.png',
             'scheme-09.png','scheme-17.png','scheme-19.png','scheme-21.png','scheme-23.png','scheme-25.png',
             'scheme-26.png','scheme-30.png','scheme-31.png','scheme-32.png','scheme-33.png','scheme-34.png',
             'illustrations-01.png','illustrations-03.png','illustrations-05.png','illustrations-06.png','illustrations-07.png']:
    shutil.copy2(renders/name,evidence/name)
(HERE/'reading-in-progress.json').unlink()
print(json.dumps(dict(printedParts=89,asks=105,byTopic=counts,readerRunYet=False)))

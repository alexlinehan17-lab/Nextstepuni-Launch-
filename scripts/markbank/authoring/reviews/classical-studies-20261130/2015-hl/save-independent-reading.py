"""Encode the completed manual 2015 Higher reading before the ask reader runs."""
from pathlib import Path
from datetime import datetime, timezone
import hashlib
import json
import shutil

HERE = Path(__file__).resolve().parent
assert 'Visual reading is pending.' not in (HERE/'READING.md').read_text(), 'Finish visual reading before freezing'
assert not (HERE / 'existing-reader.json').exists()
assert not (HERE / 'reading.json').exists()
# Manual printed-mark vectors and scheme PDF start pages, not reader output.
topics = {
 1:[([35,15],[4,4]),([30,20],[4,4]),([35,15],[4,5]),([35,15],[5,5])],
 2:[([50],[6]),([15,25,10],[6,6,7]),([20,20,10],[7]*3),([50],[7])],
 3:[([20,30],[8,8]),([50],[8]),([20,30],[8,9]),([30,10,10],[9]*3)],
 4:[([35,15],[9,10]),([50],[10]),([50],[10]),([30,10,10],[10,11,11])],
 5:[([50],[11]),([50],[11]),([50],[12]),([50],[12])],
 6:[([50],[13]),([50],[13]),([35,15],[13,13]),([50],[14])],
 7:[([30,20],[14,14]),([50],[14]),([50],[14]),([15,35],[15,15])],
 8:[([10,5,5,30],[15]*4),([10,10,30],[16]*3),([10,30,10],[16]*3),([10,5,35],[16]*3)],
 9:[([15,25,10],[17]*3),([25,15,10],[17]*3),([50],[17]),([25,25],[18,18])],
 10:[([15,15,20],[19]*3),([10,20,20],[19]*3),([15,25,10],[19,19,20]),([25,15,10],[20]*3)],
}
paper_pages = {1:2,2:2,3:3,4:3,5:4,6:4,7:5,8:5,9:6,10:6}
romans = ['i','ii','iii','iv']
printed, asks, groups, totals, boundaries = [], [], [], [], []


def address(topic, question, part):
    return f'T{topic} Q({romans[question-1]})' + (f'({part})' if part != 'whole' else '')


for topic, questions in topics.items():
    for question, (marks, pages) in enumerate(questions, 1):
        assert sum(marks) == 50 and len(marks) == len(pages)
        totals.append(dict(topic=topic,question=question,expectedMarks=50,paperPage=paper_pages[topic]))
        for i, (mark, scheme_page) in enumerate(zip(marks,pages)):
            part = 'whole' if len(marks)==1 else chr(ord('a')+i)
            row = dict(address=address(topic,question,part),topic=topic,question=question,
                       questionLabel=romans[question-1],sourcePart=part,paperPage=paper_pages[topic],
                       schemePage=scheme_page,marks=mark)
            printed.append(row)
            asks.append(dict(row,part=part))


def split(topic, question, part, suffixes, *, allocated=None, point_marks=None, conflict_marks=None, reason):
    original = address(topic,question,part)
    i = next(i for i,a in enumerate(asks) if a['address']==original)
    old = asks[i]
    rows = [dict(old,address=address(topic,question,part+'-'+s),part=part+'-'+s,marks=None) for s in suffixes]
    if allocated is None:
        assert (point_marks is None) != (conflict_marks is None)
        if point_marks is not None:
            assert sum(point_marks)==old['marks']
        else:
            assert sum(conflict_marks)!=old['marks']
        groups.append(dict(id=original,topic=topic,question=question,paperPage=old['paperPage'],
                           schemePage=old['schemePage'],totalMarks=old['marks'],
                           addresses=[r['address'] for r in rows],**({'unassignedPointMarks':point_marks} if point_marks is not None else {'printedPointMarksInConflict':conflict_marks}),
                           reason=reason,independentBoundaryReviewRequired=True))
        for row in rows:
            row['sharedMarkingGroup']=original
    else:
        assert len(allocated)==len(rows) and sum(allocated)==old['marks']
        for row, mark in zip(rows,allocated):
            row['marks']=mark
            row['allocationInterpretation']=reason
    boundaries.append(dict(address=original,delta=len(rows)-1,paperPage=old['paperPage'],schemePage=old['schemePage'],reason=reason))
    asks[i:i+1]=rows


split(8,1,'a',['identity','location'],conflict_marks=[8,2,3],reason='Identity and location expressly requested; source prices Parthenon 8, Acropolis 2 and Athens 3 beside a total of ten. Two responses share ten pending resolution of the contradictory component prices. No corrected allocation invented; independent boundary/source review required.')
split(8,2,'a',['identity','use'],allocated=[5,5],reason='Oinochoe identity and wine use explicitly priced five each.')
split(8,3,'a',['type','era'],allocated=[5,5],reason='Kore type and late archaic era explicitly priced five each.')
split(8,4,'a',['identity','place'],allocated=[5,5],reason='Dying Gaul identity and Pergamon sculpting location explicitly priced five each.')
split(10,1,'a',['a','d','e','ff','gg'],allocated=[3]*5,reason='Five fixed plan features explicitly priced three each; paired ff and gg labels each refer to one road.')
split(10,1,'b',['type','location-reason'],point_marks=[8,7],reason='Town type and reason for location are separately requested. Two points share fifteen; no unequal award assigned by name. Independent boundary/mapping review required.')
split(10,3,'a',['battle','Alexander','Darius'],allocated=[5,5,5],reason='Battle and two principal identities separately requested and explicitly priced five each.')

continuations={'T1 Q(iii)(a)':[5], 'T2 Q(ii)(b)':[7], 'T2 Q(iv)':[8],
               'T3 Q(iii)(a)':[9], 'T4 Q(iv)(a)':[11], 'T5 Q(ii)':[12],
               'T7 Q(iii)':[15], 'T9 Q(iii)':[18], 'T10 Q(iii)(b)':[20]}
figures={(8,1):([1],['A']), (8,2):([2],['B']), (8,3):([3],['C']), (8,4):([3],['D']),
         (10,1):([4],['E']), (10,2):([4],['F']), (10,3):([5],['G']), (10,4):([5],['H'])}
for row in asks:
    original=address(row['topic'],row['question'],row['sourcePart'])
    if original in continuations:
        row['schemeContinuationPages']=continuations[original]
    group=(row['topic'],row['question'])
    if group in figures:
        row['paperXPages'],row['paperXFigures']=figures[group]
    if original=='T7 Q(i)(b)':
        row['choiceNote']='Open favourite-poem choice with reasons, one twenty-mark task; no fixed printed list or any-N pool.'
    if original=='T8 Q(i)(c)':
        row['alternativeMarkRoutes']=[[3,2],[3,2]]
        row['allocationNote']='Building marble three plus roof material two OR foundation limestone two instead of roof. Preserve alternative, never add both twos.'
    if original=='T10 Q(ii)(a)':
        row['pricedComponents']=[dict(component='Titus',marks=3),dict(component='conquest of Judaea',marks=7)]
        row['boundaryNote']='One historical-event identification, with priced answer components. Paper does not independently ask for emperor and conquest; retain one response for review.'
counts={t:sum(a['topic']==t for a in asks) for t in range(1,11)}
assert len(printed)==80 and len(asks)==len({a['address'] for a in asks})==91
assert list(counts.values())==[8,8,8,7,4,5,6,17,9,19]
assert len(boundaries)==7 and sum(b['delta'] for b in boundaries)==11
issues=[dict(address='T8 Q(i)(a)',schemePage=15,paperPage=5,note='Parthenon 8 + Acropolis 2 + Athens 3 totals thirteen beside the printed ten. No explicit alternative marker; preserve conflict and shared ten without inventing allocation.'),
        dict(address='T10 Q(iv)(c)',schemePage=20,paperPage=6,note='Paper asks for one difference but scheme awards two points 5,5. Retain one ten-mark task and the original discrepancy.'),
        dict(address='T7 Q(iv)(b)',schemePage=15,paperPage=5,note='Right-hand scheme total is visually incomplete in rendered source. Extracted source text gives 35; visible criteria 14/14/7 and paper thirty-five confirm the total. Preserve image and extraction.')]
review=['All seven split decisions, especially Parthenon conflicting awards and town type/location sharing fifteen',
        'T1 Q(ii)(b), T2 Q(ii)(a), T4 Q(i)(a) comparisons retained under generic point awards',
        'T2 Q(i) all three influences under one global rubric; T2 Q(ii)(c) consequences for both protagonists under one ten-mark task',
        'Whole Topic 5 essays, T6 Ferdia/Turnus and love/justice discussions, T7 multi-theme/text discussions',
        'Open Ovid choice and multi-poem coverage are not finite choice pools',
        'T8 materials alternative route and stylisation/naturalism explanation retained',
        'T9 story categories, yes/no explanation and Rulers/Auxiliaries process retained without invented category prices',
        'T10 Q(ii)(a) one event with Titus/conquest priced components versus expressly separate mosaic battle/people requests',
        'T10 perspective/frontality and personality/drama responses retained; one-difference/two-points discrepancy',
        'Coherent explanation/impression/process awards below thirty have no invented equal point prices; appendix is criteria, no band ladder',
        'All source issues, context requirements and figure mappings']
ledger=dict(sitting='2015-hl',readAt=datetime.now(timezone.utc).isoformat(),
            method='Independent visual paper reading and full scheme-text cross-check, saved before existing-reader output',
            paperStructure='Ten topics, four fifty-mark questions each; six questions from four topics across three groups for 300 candidate marks, 2000 offered marks.',
            printedPartsCount=80,asksCounted=91,newCardsAuthored=0,
            questionPagesInspected=list(range(1,9)),paperXPagesInspected=list(range(1,9)),schemePagesInspected=list(range(1,25)),
            individualQuestionRendersInspected=list(range(2,7)),individualIllustrationRendersInspected=list(range(1,6)),
            individualWrittenSchemeRendersInspected=[6,7,9,15,16,17,19,20,21],
            inspectionNote='Complete source texts and overviews inspected. All question-bearing and illustrated pages individually inspected. Paper 7–8, Paper X 6–8 and scheme 22–23 labelled blank; scheme 24 back cover. First reading only.',
            sharedMarkingGroups=groups,responseBoundaries=boundaries,printedMarkConflicts=[],sourceConflicts=issues,
            independentReviewRequired=review,markTotalChecks=totals,printedParts=printed,asks=asks)
(HERE/'reading.json').write_text(json.dumps(ledger,ensure_ascii=False,indent=2)+'\n')
proof=dict(at=datetime.now(timezone.utc).isoformat(),readingSha256=hashlib.sha256((HERE/'reading.json').read_bytes()).hexdigest(),
           readingNoteSha256=hashlib.sha256((HERE/'READING.md').read_bytes()).hexdigest(),asks=91,readerRunYet=False)
(HERE/'before-reader.json').write_text(json.dumps(proof,indent=2)+'\n')
renders=Path.cwd()/'tmp/pdfs/classical-2015-hl'; evidence=HERE/'source-images'; evidence.mkdir()
for name in ['paper-02.png','paper-03.png','paper-04.png','paper-05.png','paper-06.png',
             'scheme-06.png','scheme-07.png','scheme-09.png','scheme-15.png','scheme-16.png',
             'scheme-17.png','scheme-19.png','scheme-20.png','scheme-21.png',
             'illustrations-01.png','illustrations-02.png','illustrations-03.png','illustrations-04.png','illustrations-05.png']:
    shutil.copy2(renders/name,evidence/name)
print(json.dumps(dict(printedParts=80,asks=91,byTopic=counts,readerRunYet=False)))

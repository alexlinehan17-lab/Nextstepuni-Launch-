"""Encode the completed manual 2016 Higher reading before the ask reader runs."""
from pathlib import Path
from datetime import datetime, timezone
import hashlib
import json
import shutil

HERE = Path(__file__).resolve().parent
assert not (HERE / 'existing-reader.json').exists()
assert not (HERE / 'reading.json').exists()
# Manual printed-mark vectors and scheme PDF start pages, not reader output.
topics = {
 1:[([35,15],[4,4]),([30,10,10],[5,5,5]),([35,15],[5,6]),([50],[6])],
 2:[([50],[7]),([30,5,15],[7,7,7]),([50],[8]),([20,30],[8,8])],
 3:[([25,25],[9,9]),([50],[9]),([30,20],[10,10]),([30,20],[10,10])],
 4:[([30,20],[11,11]),([40,10],[11,11]),([40,10],[12,12]),([50],[12])],
 5:[([50],[13]),([50],[13]),([50],[14]),([50],[15])],
 6:[([30,20],[16,17]),([40,10],[17,17]),([10,40],[18,18]),([50],[18])],
 7:[([40,10],[19,19]),([35,15],[20,20]),([20,30],[20,21]),([50],[21])],
 8:[([10,5,20,15],[22]*4),([5,10,20,15],[22,22,22,23]),([5,10,35],[23]*3),([10,5,35],[24]*3)],
 9:[([25,25],[24,25]),([40,10],[25,25]),([25,15,10],[25,26,26]),([20,20,10],[27]*3)],
 10:[([15,30,5],[27,27,28]),([10,15,25],[28]*3),([5,10,35],[29]*3),([20,15,15],[29,29,30])],
}
paper_pages = {1:2,2:2,3:3,4:3,5:4,6:4,7:5,8:6,9:7,10:8}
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


def split(topic, question, part, suffixes, *, allocated=None, point_marks=None, reason):
    original = address(topic,question,part)
    i = next(i for i,a in enumerate(asks) if a['address']==original)
    old = asks[i]
    rows = [dict(old,address=address(topic,question,part+'-'+s),part=part+'-'+s,marks=None) for s in suffixes]
    if allocated is None:
        assert sum(point_marks)==old['marks']
        groups.append(dict(id=original,topic=topic,question=question,paperPage=old['paperPage'],
                           schemePage=old['schemePage'],totalMarks=old['marks'],
                           addresses=[r['address'] for r in rows],unassignedPointMarks=point_marks,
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


split(8,1,'a',['identity','use'],allocated=[5,5],reason='Kylix identity and use separately priced five each.')
split(8,2,'b',['location','order'],allocated=[5,5],reason='Temple location and architectural order separately priced five each.')
split(8,2,'d',['period','reasons'],allocated=[5,10],reason='Period explicitly five; two reason points five each remain one ten-mark explanation.')
split(8,3,'b',['D','E'],allocated=[5,5],reason='Periods of fixed statues D and E separately priced five each; source period/figure mapping requires review.')
split(8,3,'c',['D','E'],point_marks=[9,9,9,8],reason='Two developed points on each statue explicitly required. Two figure responses share thirty-five; no unequal figure subtotal assigned. Retain whole development/comparison context; independent boundary review required.')
split(8,4,'a',['identity','location'],allocated=[5,5],reason='Nike identity and original location separately priced five each.')
split(10,1,'a',['bb','c','g','f','n'],allocated=[3]*5,reason='Five fixed plan features explicitly priced three each; bb is one cardo.')
split(10,2,'a',['H','I'],allocated=[5,5],reason='Two fixed amphitheatre identities explicitly priced five each.')
split(10,4,'a',['K','L'],allocated=[10,10],reason='Two fixed paintings require two detailed descriptions, ten each.')

continuations={'T1 Q(iii)(a)':[6], 'T5 Q(ii)':[14], 'T5 Q(iii)':[15], 'T5 Q(iv)':[16],
               'T6 Q(i)(a)':[17], 'T6 Q(ii)(b)':[18], 'T6 Q(iv)':[19],
               'T9 Q(i)(a)':[25], 'T9 Q(iii)(a)':[26], 'T10 Q(i)(b)':[28], 'T10 Q(ii)(c)':[29]}
figures={(8,1):([1],['A']), (8,2):([2],['B','C']), (8,3):([3],['D','E']), (8,4):([4],['F']),
         (10,1):([4],['G']), (10,2):([5],['H','I']), (10,3):([6],['J']), (10,4):([7],['K','L'])}
for row in asks:
    original=address(row['topic'],row['question'],row['sourcePart'])
    if original in continuations:
        row['schemeContinuationPages']=continuations[original]
    group=(row['topic'],row['question'])
    if group in figures:
        row['paperXPages'],row['paperXFigures']=figures[group]
    if original=='T4 Q(i)(b)':
        row['choice']=dict(kind='anyN',choose=1,options=['Drusus dealing with the mutiny in Pannonia','Germanicus dealing with the mutiny in Germany'],
                           marksPerChosenResponse=20,note='Same topic and marking grid; retain both alternatives in one task.')
    if original=='T2 Q(iv)(a)':
        row['answerSlots']=4
        row['pointMarks']=[5]*4
        row['slotNote']='Any four accepted examples; unnamed open slots retained within one response.'
counts={t:sum(a['topic']==t for a in asks) for t in range(1,11)}
assert len(printed)==83 and len(asks)==len({a['address'] for a in asks})==95
assert list(counts.values())==[8,7,7,7,4,7,7,20,10,18]
assert len(boundaries)==9 and sum(b['delta'] for b in boundaries)==12
issues=[dict(address='T8 Q(iii)',schemePage=23,note='Scheme b prints Early Archaic 660–580 BC and Late Archaic 540–480 BC; c names New York kouros and Kritios Boy. Preserve period labels pending independent primary-source figure/period review.'),
        dict(address='T5 Q(iii)',schemePage=15,note='Prometheus’s advice appears where question and surrounding answer concern Oceanus advising Prometheus; apparent name slip retained.'),
        dict(address='T7 Q(iv)',paperPage=5,note='Paper prints love is a like a war; preserve wording.'),
        dict(address='T10 Q(iii)(c)',schemePage=29,note='Scheme prints 100 foot (38 mtrs.), inconsistent units; preserve both figures.'),
        dict(address='Appendix 1',schemePage=31,note='Heading says greater than thirty marks but table includes thirty. Six-mark D-band cell is blank; preserve rather than fill it or replace question-specific rubrics.')]
review=['All nine split decisions and allocations, especially D/E development responses sharing thirty-five',
        'T4 grievances/demands, Agrippina across reigns and Sejanus rise/fall retained under whole-task awards',
        'T6 Q(i)(b) Suitors/maidservants judgment retained: two generic reasons have no per-group allocation',
        'Topic 5 whole essays and Topic 7 multi-text discussions remain whole rubric tasks',
        'T8 Q(i)(c) scene/artistic quality under generic points; T8 Q(iv)(c) drapery comparison retained',
        'T9 Q(iv)(b) relationship summary retained; T10 Q(ii)(c) architecture and T10 Q(iv)(b) paintings under generic points',
        'Drusus/Germanicus same-grid choice, open answer slots, all source issues and figure mappings']
ledger=dict(sitting='2016-hl',readAt=datetime.now(timezone.utc).isoformat(),
            method='Independent visual paper reading and full scheme-text cross-check, saved before existing-reader output',
            paperStructure='Ten topics, four fifty-mark questions each; six questions from four topics across three groups for 300 candidate marks, 2000 offered marks.',
            printedPartsCount=83,asksCounted=95,newCardsAuthored=0,
            questionPagesInspected=list(range(1,9)),paperXPagesInspected=list(range(1,9)),schemePagesInspected=list(range(1,33)),
            individualQuestionRendersInspected=list(range(2,9)),individualIllustrationRendersInspected=list(range(1,8)),
            individualWrittenSchemeRendersInspected=[11,15,17,22,23,24,27,28,29,31],
            inspectionNote='Complete source texts and overviews inspected. All question-bearing and illustrated pages individually inspected. Paper X 8 labelled blank; scheme 32 back cover. First reading only.',
            sharedMarkingGroups=groups,responseBoundaries=boundaries,printedMarkConflicts=[],sourceConflicts=issues,
            independentReviewRequired=review,markTotalChecks=totals,printedParts=printed,asks=asks)
(HERE/'reading.json').write_text(json.dumps(ledger,ensure_ascii=False,indent=2)+'\n')
proof=dict(at=datetime.now(timezone.utc).isoformat(),readingSha256=hashlib.sha256((HERE/'reading.json').read_bytes()).hexdigest(),
           readingNoteSha256=hashlib.sha256((HERE/'READING.md').read_bytes()).hexdigest(),asks=95,readerRunYet=False)
(HERE/'before-reader.json').write_text(json.dumps(proof,indent=2)+'\n')
renders=Path.cwd()/'tmp/pdfs/classical-2016-hl'; evidence=HERE/'source-images'; evidence.mkdir()
for name in ['paper-02.png','paper-03.png','paper-04.png','paper-05.png','paper-06.png','paper-07.png','paper-08.png',
             'scheme-11.png','scheme-15.png','scheme-17.png','scheme-22.png','scheme-23.png','scheme-24.png',
             'scheme-27.png','scheme-28.png','scheme-29.png','scheme-31.png',
             'illustrations-03.png','illustrations-04.png','illustrations-05.png','illustrations-07.png']:
    shutil.copy2(renders/name,evidence/name)
print(json.dumps(dict(printedParts=83,asks=95,byTopic=counts,readerRunYet=False)))

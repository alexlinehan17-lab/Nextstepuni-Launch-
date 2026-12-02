"""Encode the completed manual 2017 Ordinary reading before the ask reader runs."""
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
    1: [([15,25,10],[4]*3), ([30,20],[4,5]), ([20,20,10],[5,5,6]), ([20,30],[6,7])],
    2: [([40,10],[8,8]), ([10,25,15],[9]*3), ([50],[9]), ([10,20,20],[10]*3)],
    3: [([35,15],[11,11]), ([40,10],[11,11]), ([35,15],[12,12]), ([15,35],[12,12])],
    4: [([20,15,15],[13]*3), ([50],[13]), ([40,10],[14,14]), ([20,30],[14,15])],
    5: [([30,20],[15,15]), ([30,20],[16,16]), ([35,15],[16,16]), ([25,10,15],[16,17,17])],
    6: [([30,20],[17,17]), ([20,20,10],[17,18,18]), ([10,25,15],[18,18,19]), ([10,25,15],[19]*3)],
    7: [([25,25],[19,20]), ([20,30],[20,20]), ([40,10],[20,21]), ([30,10,10],[21]*3)],
    8: [([10,10,10,20],[22]*4), ([10,10,30],[22]*3), ([10,10,10,20],[23]*4), ([10,10,15,15],[23]*4)],
    9: [([40,10],[24,24]), ([25,25],[24,24]), ([40,10],[25,25]), ([35,15],[25,25])],
    10: [([20,20,10],[26]*3), ([10,10,10,20],[26]*4), ([30,10,10],[27]*3), ([10,10,30],[27]*3)],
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


split(4,3,'b',['Antony','Cleopatra'],allocated=[5,5],
      reason='Deaths of two fixed named people answered with two five-mark point awards; first-reader mapping needs independent review.')
split(6,3,'b',['how','why'],point_marks=[13,12],
      reason='Two requested responses, how and why. Shared twenty-five retained; thirteen and twelve are not assigned to either response. Boundary/mapping review required.')
split(8,1,'b',['identity','location'],allocated=[5,5],
      reason='Building identity and location are separately requested and answered with 5+5.')
split(9,1,'a',['names','roles'],allocated=[15,25],
      reason='Scheme explicitly separates Names (5,5,5) and Roles (9,8,8). Two tasks retain three answer slots each; no nine-mark role assigned to a named class. Question supplies no fixed class labels; independent boundary review required.')
split(10,2,'b',['high-relief','low-relief'],allocated=[5,5],
      reason='Two fixed terms separately requested and answered with two five-mark point awards; independent mapping review required.')

choices = {(2,3): ['Bucephalas (Alexander’s horse)','Callisthenes (philosopher)','Parmenio (general)'],
           (4,2): ['Agrippa (Augustus’s right-hand man)','Julia (Augustus’s daughter)','Sejanus (Praetorian Prefect)']}
continuations = {'T2 Q(iii)':[10], 'T4 Q(ii)':[14], 'T4 Q(iv)(a)':[15],
                 'T7 Q(i)(a)':[20], 'T7 Q(iii)(a)':[21]}
figures = {(8,1):([1],['A']), (8,2):([2],['B']), (8,3):([2],['C']), (8,4):([3],['D']),
           (10,1):([4],['E']), (10,2):([4],['F']), (10,3):([5],['G']), (10,4):([5],['H'])}
for row in asks:
    original = address(row['topic'],row['question'],row['sourcePart'])
    if original in continuations:
        row['schemeContinuationPages']=continuations[original]
    group=(row['topic'],row['question'])
    if group in figures:
        row['paperXPages'],row['paperXFigures']=figures[group]
    if group in choices:
        row['choice']=dict(kind='anyN',choose=2,options=choices[group],marksPerChosenResponse=25,
                           note='One fifty-mark task; retain all three options and two answer slots.')
    if row['address']=='T2 Q(i)(a)':
        row['requiredGuidelines']=dict(labels=['Parmenio’s advice','Alexander’s tactics','the course of the battle','the saving of Alexander’s life','the aftermath'],pointMarks=[8]*5,
                                       note='One narrative using required headings, not a printed selection; retained boundary requires review.')
    if row['address']=='T9 Q(i)(a-names)':
        row['answerSlots']=3
        row['pointMarks']=[5,5,5]
    if row['address']=='T9 Q(i)(a-roles)':
        row['answerSlots']=3
        row['unassignedPointMarksWithinTask']=[9,8,8]
counts={t:sum(a['topic']==t for a in asks) for t in range(1,11)}
assert len(printed)==100 and len(asks)==len({a['address'] for a in asks})==105
assert list(counts.values())==[10,9,8,9,9,12,9,16,9,14]
assert len(boundaries)==5 and sum(b['delta'] for b in boundaries)==5
issues=[dict(address='T8 Q(iv)',paperPage=6,schemePage=23,note='Scheme empty b then c/d/e correspond to paper b/c/d (10/15/15). Map by answer content; no fifth question.'),
        dict(address='T6 Q(ii)(c)',schemePage=18,note='At least one thing from each episode but One point, ten marks. Retain one combined answer; no invented five per episode.'),
        dict(address='T2 Q(i)(a)',schemePage=8,note='Five guideline awards but no explicit rescue account for saving Alexander; part b mentions narrow escape only. Apparent answer gap requires current-source R4 verification; no replacement answer invented.'),
        dict(address='T7 Q(ii)(a)',paperPage=5,schemePage=20,note='Paper names The Bore and mouse poem; scheme account refers only to the mouse poem. Preserve both sources for coverage review.')]
review=['All five split decisions and award mappings, including the names/roles task-level distinction and shared Venus allocation',
        'T1 Q(ii)(a)/(iv)(b) states/qualities kept together against generic point lines',
        'T2 Q(i)(a) required narrative guidelines with five eights retained as one task under repository rule',
        'T2 Q(ii)(b) both Gordian Knot versions retained without invented selection or per-version prices',
        'T5 Q(i)(a) causal account; T6 Q(ii)(c) both episodes under one ten-mark point',
        'T7 Q(ii)(a) common opinion across poems; T7 Q(iv)(a) coherent twice-lost account',
        'T8 Q(i)(c) materials and T9 Q(i)(a) class entries treated as unnamed answer slots',
        'Both any-two pools, all source issues and Paper X mappings']
ledger=dict(sitting='2017-ol',readAt=datetime.now(timezone.utc).isoformat(),
            method='Independent visual paper reading and full scheme-text cross-check, saved before existing-reader output',
            paperStructure='Ten topics, four fifty-mark questions each; six questions from four topics across three groups for 300 candidate marks, 2000 offered marks.',
            printedPartsCount=100,asksCounted=105,newCardsAuthored=0,
            questionPagesInspected=list(range(1,9)),paperXPagesInspected=list(range(1,9)),schemePagesInspected=list(range(1,33)),
            individualQuestionRendersInspected=list(range(2,9)),individualIllustrationRendersInspected=list(range(1,6)),
            individualWrittenSchemeRendersInspected=[8,9,14,18,20,22,23,24,26,27,28],
            inspectionNote='Complete source texts and overviews inspected. All question-bearing and illustrated pages individually inspected. Paper X 6–8 and scheme 29–31 labelled blank; scheme 32 is back cover. First reading only.',
            sharedMarkingGroups=groups,responseBoundaries=boundaries,printedMarkConflicts=[],sourceConflicts=issues,
            independentReviewRequired=review,markTotalChecks=totals,printedParts=printed,asks=asks)
(HERE/'reading.json').write_text(json.dumps(ledger,ensure_ascii=False,indent=2)+'\n')
proof=dict(at=datetime.now(timezone.utc).isoformat(),readingSha256=hashlib.sha256((HERE/'reading.json').read_bytes()).hexdigest(),
           readingNoteSha256=hashlib.sha256((HERE/'READING.md').read_bytes()).hexdigest(),asks=105,readerRunYet=False)
(HERE/'before-reader.json').write_text(json.dumps(proof,indent=2)+'\n')
renders=Path.cwd()/'tmp/pdfs/classical-2017-ol'; evidence=HERE/'source-images'; evidence.mkdir()
for name in ['paper-02.png','paper-03.png','paper-04.png','paper-05.png','paper-06.png','paper-07.png','paper-08.png',
             'scheme-08.png','scheme-09.png','scheme-14.png','scheme-18.png','scheme-20.png','scheme-22.png',
             'scheme-23.png','scheme-24.png','scheme-26.png','scheme-27.png','scheme-28.png',
             'illustrations-02.png','illustrations-03.png','illustrations-04.png','illustrations-05.png']:
    shutil.copy2(renders/name,evidence/name)
print(json.dumps(dict(printedParts=100,asks=105,byTopic=counts,readerRunYet=False)))

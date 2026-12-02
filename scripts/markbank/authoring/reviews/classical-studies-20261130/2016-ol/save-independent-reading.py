"""Encode the completed manual 2016 Ordinary reading before the ask reader runs."""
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
 1:[([30,20],[4,4]),([50],[4]),([35,15],[5,5]),([50],[5])],
 2:[([20,15,15],[5,6,6]),([15,15,20],[6,6,7]),([50],[7]),([25,25],[8,8])],
 3:[([20,30],[8,8]),([40,10],[9,9]),([17,17,16],[9]*3),([35,15],[9,10])],
 4:[([35,15],[10,10]),([35,15],[10,10]),([50],[11]),([50],[11])],
 5:[([35,15],[12,12]),([35,15],[13,13]),([40,10],[13,13]),([35,15],[13,14])],
 6:[([20,20,10],[14]*3),([15,20,15],[14,14,15]),([25,25],[15,15]),([30,20],[15,15])],
 7:[([15,20,15],[16]*3),([25,15,10],[16]*3),([35,15],[16,17]),([5,25,20],[17]*3)],
 8:[([10,25,15],[17,17,18]),([10,20,10,10],[18]*4),([5,10,10,5,20],[18,18,18,18,19]),([10,10,10,20],[19]*4)],
 9:[([30,20],[19,19]),([35,15],[20,20]),([40,10],[20,20]),([35,15],[20,21])],
 10:[([10,20,20],[21]*3),([10,15,25],[21,21,22]),([30,20],[22,22]),([20,20,10],[22,22,23])],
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


split(6,2,'a',['Scylla','Charybdis'],point_marks=[8,7],reason='Two fixed named entities separately requested and answered with two points. Shared fifteen retained without assigning eight to a named entity; independent boundary/mapping review required.')
split(8,1,'a',['identity','location'],allocated=[5,5],reason='Theatre identity and Epidaurus location explicitly priced five each.')
split(8,3,'b',['figure-1','figure-2','figure-3'],point_marks=[4,3,3],reason='Three fixed visible figures in Photograph D and three named gods in scheme. Shared ten retained; four-mark award not assigned to a named god. Independent fixed-figure versus open-slot boundary review required.')
split(10,4,'a',['Achilles','Diomedes','Odysseus','scene'],allocated=[4,3,3,10],reason='Three principal identities explicitly allocated 4,3,3 by name, then ten for scene explanation. Full painting context retained; figure-to-field mapping requires independent review.')

continuations={'T2 Q(i)(a)':[6], 'T4 Q(ii)(b)':[11], 'T4 Q(iv)':[12], 'T5 Q(iv)(a)':[14],
               'T6 Q(ii)(b)':[15], 'T7 Q(iii)(a)':[17], 'T9 Q(i)(b)':[20], 'T9 Q(iv)(a)':[21]}
figures={(8,1):([1],['A']), (8,2):([2],['B','C']), (8,3):([3],['D']), (8,4):([4],['E']),
         (10,1):([5],['F','G']), (10,2):([6],['H']), (10,3):([6],['I']), (10,4):([7],['J'])}
choices={(1,2):['Cleon (the Athenian general)','Gylippus (the Spartan general)','Alcibiades (the Athenian politician)'],
         (2,3):['Cleitus (Alexander’s general)','Porus (Indian king)','Bessus (Persian commander)'],
         (4,4):['Livia (wife of Augustus)','Julia (daughter of Augustus)','Germanicus (nephew of Tiberius)']}
for row in printed+asks:
    if (row['topic'],row['question'])==(3,3):
        row['paperIndividualMarks']=None
        row['paperSharedTotalMarks']=50
        row['markBasis']='Scheme PDF page 9 explicitly assigns Lover 17, Friend 17, Brother 16 to the three printed lettered parts; not individual paper marks.'
for row in asks:
    original=address(row['topic'],row['question'],row['sourcePart'])
    if original in continuations:
        row['schemeContinuationPages']=continuations[original]
    group=(row['topic'],row['question'])
    if group in figures:
        row['paperXPages'],row['paperXFigures']=figures[group]
    if group in choices:
        row['choice']=dict(kind='anyN',choose=2,options=choices[group],marksPerChosenResponse=25,
                           note='One fifty-mark task with all three options and two answer slots retained.')
counts={t:sum(a['topic']==t for a in asks) for t in range(1,11)}
assert len(printed)==94 and len(asks)==len({a['address'] for a in asks})==101
assert list(counts.values())==[6,9,9,6,8,11,11,19,8,14]
assert len(boundaries)==4 and sum(b['delta'] for b in boundaries)==7
issues=[dict(address='T1 Q(iv)',schemePage=5,otherSchemePage=4,note='Alcibiades not allowed to go and standing trial conflicts apparently with earlier account of deserting Athenian fleet. Preserve both for primary-source verification.'),
        dict(address='T6 Q(i)(a)',schemePage=14,note='Oedipus appears where paper and surrounding answer name Odysseus; apparent name slip retained.'),
        dict(address='T6 Q(i)(b)',schemePage=14,note='Shipwreck, loss of all men and Calypso arrival attributed to Poseidon. Flag attribution/sequence for prescribed-text verification; no replacement narrative asserted.'),
        dict(address='T7 Q(iv)(b)',schemePage=17,paperPage=5,note='Scheme discusses enjoyment but paper asks for a summary. Full wording retained for source-task review.'),
        dict(address='T8 Q(ii)(b)',schemePage=18,note='Pheidias named as Olympia west-pediment sculptor; attribution retained pending authoritative verification.')]
review=['All four split decisions and mappings, including shared unequal monster and fixed-frieze-figure marks',
        'Three lettered Catullus opinions with explicitly named 17/17/16 allocations versus required-heading rule',
        'T2 leadership comparison and Philip/Alexander speech, T3 Caesar/Cato contrast retained as whole tasks',
        'T6 two-monster encounter and Aeneas/descendant accounts retained; no category awards printed',
        'T7 Q(i)(c) one simile account despite leaves/birds source examples; T7 chosen poem stays contextual',
        'Eirene/Ploutos sculpture identity and relationship comment retained without invented figure prices',
        'Aqueduct comparison, portrait opinion and baths description retain generic-point totals; plan labels are not separately asked',
        'Three any-two pools, all source issues and figure mappings']
ledger=dict(sitting='2016-ol',readAt=datetime.now(timezone.utc).isoformat(),
            method='Independent visual paper reading and full scheme-text cross-check, saved before existing-reader output',
            paperStructure='Ten topics, four fifty-mark questions each; six questions from four topics across three groups for 300 candidate marks, 2000 offered marks.',
            printedPartsCount=94,paperMarkBearingBlocksCount=92,asksCounted=101,newCardsAuthored=0,
            questionPagesInspected=list(range(1,9)),paperXPagesInspected=list(range(1,9)),schemePagesInspected=list(range(1,25)),
            individualQuestionRendersInspected=list(range(2,9)),individualIllustrationRendersInspected=list(range(1,8)),
            individualWrittenSchemeRendersInspected=[5,9,14,17,18,19,21,22],
            inspectionNote='Complete source texts and overviews inspected. All question-bearing and illustrated pages individually inspected. Paper X 8 labelled blank; scheme 24 back cover; no appendix in supplied scheme. First reading only.',
            sharedMarkingGroups=groups,responseBoundaries=boundaries,printedMarkConflicts=[],sourceConflicts=issues,
            independentReviewRequired=review,markTotalChecks=totals,printedParts=printed,asks=asks)
(HERE/'reading.json').write_text(json.dumps(ledger,ensure_ascii=False,indent=2)+'\n')
proof=dict(at=datetime.now(timezone.utc).isoformat(),readingSha256=hashlib.sha256((HERE/'reading.json').read_bytes()).hexdigest(),
           readingNoteSha256=hashlib.sha256((HERE/'READING.md').read_bytes()).hexdigest(),asks=101,readerRunYet=False)
(HERE/'before-reader.json').write_text(json.dumps(proof,indent=2)+'\n')
renders=Path.cwd()/'tmp/pdfs/classical-2016-ol'; evidence=HERE/'source-images'; evidence.mkdir()
for name in ['paper-02.png','paper-03.png','paper-04.png','paper-05.png','paper-06.png','paper-07.png','paper-08.png',
             'scheme-05.png','scheme-09.png','scheme-14.png','scheme-17.png','scheme-18.png','scheme-19.png','scheme-21.png','scheme-22.png',
             'illustrations-01.png','illustrations-02.png','illustrations-03.png','illustrations-04.png','illustrations-05.png','illustrations-06.png','illustrations-07.png']:
    shutil.copy2(renders/name,evidence/name)
print(json.dumps(dict(printedParts=94,paperMarkBearingBlocks=92,asks=101,byTopic=counts,readerRunYet=False)))

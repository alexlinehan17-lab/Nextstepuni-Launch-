"""Encode the completed manual 2015 Ordinary reading before the ask reader runs."""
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
 1:[([40,10],[4,4]),([25,15,10],[4,4,4]),([35,15],[5,5]),([20,30],[5,6])],
 2:[([35,15],[6,6]),([15,15,20],[6,6,6]),([30,20],[6,7]),([30,10,10],[7,7,7])],
 3:[([35,15],[7,7]),([50],[7]),([15,35],[8,8]),([25,25],[8,8])],
 4:[([20,20,10],[9,9,9]),([30,20],[9,9]),([20,30],[9,10]),([30,20],[10,10])],
 5:[([35,15],[10,11]),([15,20,15],[11,11,11]),([25,25],[11,11]),([35,15],[11,12])],
 6:[([20,20,10],[12,12,12]),([15,20,15],[12,12,12]),([15,25,10],[12,13,13]),([25,15,10],[13,13,13])],
 7:[([15,10,15,10],[13,14,14,14]),([25,25],[14,14]),([20,30],[14,14]),([35,15],[15,15])],
 8:[([10,10,30],[15,15,15]),([10,10,10,20],[15,15,15,15]),([10,10,10,20],[15,15,15,16]),([10,10,5,10,15],[16]*5)],
 9:[([30,20],[16,16]),([25,25],[16,17]),([50],[17]),([40,10],[17,17])],
 10:[([10,15,15,10],[18]*4),([10,15,15,10],[18]*4),([10,10,10,20],[18,18,18,19]),([10,30,10],[19,19,19])],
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


split(8,1,'a',['identity','location'],allocated=[5,5],reason='Erechtheion identity and Athenian Acropolis location explicitly priced five each.')
split(8,3,'a',['Lapith','Centaur'],allocated=[5,5],reason='Two fixed metope figures explicitly priced five each. Retain the complete image without pre-reveal identity captions.')

continuations={'T2 Q(iii)(a)':[7], 'T3 Q(ii)':[8], 'T3 Q(iv)(b)':[9],
               'T5 Q(i)(a)':[11], 'T5 Q(iv)(a)':[12], 'T9 Q(ii)(a)':[17]}
figures={(8,1):([1],['A']), (8,2):([2],['B']), (8,3):([2],['C']), (8,4):([3],['D']),
         (10,1):([4],['E']), (10,2):([4],['F']), (10,3):([5],['G']), (10,4):([6],['H'])}
for row in asks:
    original=address(row['topic'],row['question'],row['sourcePart'])
    if original in continuations:
        row['schemeContinuationPages']=continuations[original]
    group=(row['topic'],row['question'])
    if group in figures:
        row['paperXPages'],row['paperXFigures']=figures[group]
    if original=='T10 Q(ii)(d)':
        row['schemePrintedMarks']=15
        row['markConflict']='Paper ten; scheme fifteen. Ledger follows printed paper without erasing the scheme value.'
    if original=='T8 Q(ii)(d)':
        row['boundaryNote']='Supported period identification with two ten-mark reasons, no separate period allocation. Keep one twenty-mark task.'
    if original=='T10 Q(iii)(c)':
        row['choiceNote']='One open piece of army information, not a finite paper choice list; scheme examples are alternatives.'
counts={t:sum(a['topic']==t for a in asks) for t in range(1,11)}
assert len(printed)==104 and len(asks)==len({a['address'] for a in asks})==106
assert list(counts.values())==[9,10,7,9,9,12,10,18,7,15]
assert len(boundaries)==2 and sum(b['delta'] for b in boundaries)==2
conflicts=[dict(address='T10 Q(ii)(d)',paperPage=6,schemePage=18,paperMarks=10,schemeMarks=15,
                note='Paper ten retained; scheme fifteen would make question fifty-five. No silent rescaling.')]
issues=[dict(address='T8 Q(ii)(b)',paperPage=5,schemePage=15,note='Paper asks location; scheme answers A grave marker. Preserve location/function wording mismatch.'),
        dict(address='T3 Q(i)',schemePage=7,note='Pompeii in death narrative where question concerns Pompey. Burial attribution and preceding cavalry description flagged for prescribed-text review, without replacement account.'),
        dict(address='T4 Q(i)(b)',paperPage=3,schemePage=9,note='Answer includes pre-accession events despite question about Tiberius reign; retain source scope for review.'),
        dict(address='T4 Q(ii)(a)',schemePage=9,note='Recall from Nola wording retained for primary-text direction/chronology verification.'),
        dict(address='T5 Q(ii)(c)',schemePage=11,note='Repeated as if to sword as if to wording preserved.'),
        dict(address='T6 Q(iii)(c)',schemePage=13,note='Answer says carrying Ascanius out of Troy; preceding b names Anchises carried on back. Verify son mode of escape against prescribed text; no substitution asserted.'),
        dict(address='T8 Q(ii)(d)',schemePage=15,note='Stele period label requires authoritative object verification.'),
        dict(address='T8 Q(iv)(e)',schemePage=16,note='Claim that bronze casting begins around Early Classical period requires authoritative technique verification.'),
        dict(address='T9 Q(iii)',schemePage=17,note='No social mobility/class change claim requires prescribed-text verification; retain source wording.')]
review=['Both explicit five-plus-five boundaries and figure mappings',
        'Catullus whole global essay and Briton appearance/clothing/warfare under generic points',
        'Agrippina/children treatment retained; no family-member awards',
        'Oedipus/Jocasta discovery effects and Creon/Glauce deaths retained under whole narrative awards with unnamed unequal points',
        'Sirens identity/danger and Anchises signs remain whole single-point explanations',
        'Cacus crime/concealment and defeat/killing retain connected narratives under generic 8,7 points',
        'Stele supported period identification has twenty for two reasons and no separate period price',
        'Music types/explanation, movement/drama, personality and supported opinions retained as whole tasks',
        'Open entertainment/attribute/rule/information slots are not fixed finite choice pools',
        'Unallocated point prices, actual appendix, ten/fifteen conflict and all source issues/context requirements']
ledger=dict(sitting='2015-ol',readAt=datetime.now(timezone.utc).isoformat(),
            method='Independent visual paper reading and full scheme-text cross-check, saved before existing-reader output',
            paperStructure='Ten topics, four fifty-mark questions each; six questions from four topics across three groups for 300 candidate marks, 2000 offered marks.',
            printedPartsCount=104,asksCounted=106,newCardsAuthored=0,
            questionPagesInspected=list(range(1,9)),paperXPagesInspected=list(range(1,9)),schemePagesInspected=list(range(1,25)),
            individualQuestionRendersInspected=list(range(2,7)),individualIllustrationRendersInspected=list(range(1,7)),
            individualWrittenSchemeRendersInspected=[7,8,9,11,12,13,15,16,17,18,20],
            inspectionNote='Complete source texts and overviews inspected. All question-bearing and illustrated pages individually inspected. Paper and Paper X 7–8, scheme 21–23 labelled blank; scheme 24 back cover. First reading only.',
            sharedMarkingGroups=groups,responseBoundaries=boundaries,printedMarkConflicts=conflicts,sourceConflicts=issues,
            independentReviewRequired=review,markTotalChecks=totals,printedParts=printed,asks=asks)
(HERE/'reading.json').write_text(json.dumps(ledger,ensure_ascii=False,indent=2)+'\n')
proof=dict(at=datetime.now(timezone.utc).isoformat(),readingSha256=hashlib.sha256((HERE/'reading.json').read_bytes()).hexdigest(),
           readingNoteSha256=hashlib.sha256((HERE/'READING.md').read_bytes()).hexdigest(),asks=106,readerRunYet=False)
(HERE/'before-reader.json').write_text(json.dumps(proof,indent=2)+'\n')
renders=Path.cwd()/'tmp/pdfs/classical-2015-ol'; evidence=HERE/'source-images'; evidence.mkdir()
names=[f'paper-{n:02}.png' for n in range(2,7)]+[f'illustrations-{n:02}.png' for n in range(1,7)]+[f'scheme-{n:02}.png' for n in [7,8,9,11,12,13,15,16,17,18,20]]
for name in names:
    shutil.copy2(renders/name,evidence/name)
print(json.dumps(dict(printedParts=104,asks=106,byTopic=counts,readerRunYet=False)))

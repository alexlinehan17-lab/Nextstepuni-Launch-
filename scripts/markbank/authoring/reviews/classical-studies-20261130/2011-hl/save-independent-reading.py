"""Encode the completed manual 2011 Higher reading before the ask reader runs."""
from pathlib import Path
from datetime import datetime, timezone
import hashlib
import json
import shutil

HERE = Path(__file__).resolve().parent
assert (HERE/'READING.md').exists()
assert not (HERE/'existing-reader.json').exists()
assert not (HERE/'reading.json').exists()
# Independently read paper marks and scheme PDF start pages.
topics = {
 1:[([35,15],[3,3]),([40,10],[3,4]),([50],[4]),([50],[4])],
 2:[([50],[5]),([30,20],[5,5]),([10,40],[5,6]),([20,30],[6,6])],
 3:[([30,20],[6,7]),([50],[7]),([15,25,10],[7]*3),([50],[7])],
 4:[([35,15],[8,8]),([50],[8]),([40,10],[8,9]),([50],[9])],
 5:[([20,30],[9,10]),([50],[10]),([50],[10]),([50],[10])],
 6:[([30,20],[11,11]),([25,25],[11,11]),([50],[12]),([50],[12])],
 7:[([35,15],[12,12]),([50],[13]),([35,15],[13,13]),([25,25],[13,13])],
 8:[([10,5,15,20],[14]*4),([5,5,20,20],[14]*4),([5,25,5,15],[15]*4),([5,5,5,20,15],[15]*5)],
 9:[([25,10,15],[16]*3),([50],[16]),([15,20,15],[16,17,17]),([35,15],[17,17])],
 10:[([15,15,20],[17]*3),([5,20,15,10],[18]*4),([5,10,20,15],[18]*4),([15,15,20],[19]*3)],
}
paper_pages={1:2,2:2,3:3,4:3,5:4,6:4,7:5,8:5,9:6,10:6}
romans=['i','ii','iii','iv']
printed,asks,totals,boundaries,shared=[],[],[],[],[]


def address(topic,question,part):
    return f'T{topic} Q({romans[question-1]})'+(f'({part})' if part!='whole' else '')


for topic,questions in topics.items():
    for question,(marks,pages) in enumerate(questions,1):
        assert sum(marks)==50 and len(marks)==len(pages)
        totals.append(dict(topic=topic,question=question,expectedMarks=50,paperPage=paper_pages[topic]))
        for i,(mark,scheme_page) in enumerate(zip(marks,pages)):
            part='whole' if len(marks)==1 else chr(ord('a')+i)
            row=dict(address=address(topic,question,part),topic=topic,question=question,
                     questionLabel=romans[question-1],sourcePart=part,paperPage=paper_pages[topic],schemePage=scheme_page,marks=mark)
            printed.append(row);asks.append(dict(row,part=part))


def split(topic,question,part,suffixes,marks,reason,unassigned=None):
    original=address(topic,question,part); i=next(i for i,a in enumerate(asks) if a['address']==original); old=asks[i]
    assert len(suffixes)==len(marks)
    rows=[dict(old,address=address(topic,question,part+'-'+s),part=part+'-'+s,marks=m,allocationInterpretation=reason) for s,m in zip(suffixes,marks)]
    if unassigned is None:
        assert sum(marks)==old['marks']
    else:
        assert all(m is None for m in marks) and sum(unassigned)==old['marks']
        gid=f't{topic}-q{question}-{part}'
        for row in rows: row['sharedMarkingGroup']=gid
        shared.append(dict(id=gid,topic=topic,question=question,totalMarks=old['marks'],addresses=[a['address'] for a in rows],unassignedPointMarks=unassigned,reason=reason))
    boundaries.append(dict(address=original,delta=len(rows)-1,paperPage=old['paperPage'],schemePage=old['schemePage'],reason=reason))
    asks[i:i+1]=rows


split(8,1,'a',['type','function'],[5,5],'Vase type and function are independently requested and separately priced, five each.')
split(8,2,'c',['Skene','Orchestra','Parados','Theatron'],[5]*4,'Four fixed terms, five each. Preserve paper Parados and scheme parodos literally, without silent standardisation.')
split(10,1,'a',['a','b','c','d','e'],[3]*5,'Five fixed plan targets, three each. Retain complete shaded plan and pointers; independently review scheme mapping without answer labels in the prompt.')

continuations={'T1 Q(ii)(a)':[4],'T3 Q(i)(a)':[7],'T3 Q(iv)':[8],
               'T4 Q(iii)(a)':[9],'T5 Q(iv)':[11],'T7 Q(iv)(b)':[14],'T8 Q(iv)(e)':[16]}
figures={(8,1):([1],['A']),(8,2):([2],['B']),(8,3):([3],['C']),(8,4):([3],['D']),
         (10,1):([4],['E']),(10,2):([4],['F']),(10,3):([5],['G']),(10,4):([5],['H'])}
retained={
 'T1 Q(ii)(a)':'Single battle account with named stage criteria 10/20/10. Stages are not separately requested tasks; retain whole forty and independently review boundary.',
 'T1 Q(iii)':'One discussion of Nicias responsibility and quotation claim about the enterprise itself, generic 13/13/12/12.',
 'T2 Q(i)':'One assessment requiring Olympias and suggesting two/three other women. No printed finite pool; keep whole fifty.',
 'T2 Q(ii)(b)':'One death account under generic 10/10; both or either source account accepted. No compulsory two-route split.',
 'T2 Q(iii)(b)':'One explanation of genius, not merely narrative, under 14/13/13.',
 'T3 Q(ii)':'One discussion of love and loss under 15/15/10/10; scheme expressly permits unequal theme coverage. No per-theme allocations.',
 'T3 Q(iii)(c)':'Two open qualities under generic fives; not separately fixed targets.',
 'T3 Q(iv)':'One discussion of factors under generic points; paper Plutarch scope preserved despite additional Sallust guidance in scheme.',
 'T4 Q(ii)':'One better-ruler judgment under one fifty-mark grid/topic; both emperors required. At least three reasons for preferred ruler and one point on other, no per-ruler tariff.',
 'T4 Q(iii)(a)':'At least one point on each emperor within four generic tens; no twenty/twenty split.',
 'T5 Q(ii)':'Characters and chorus both required under 18/17/15; no separate allocation to each.',
 'T5 Q(iii)':'One character analysis with at least four open qualities, generic 13/13/12/12.',
 'T5 Q(iv)':'One discussion of characters views, generic 17/17/16; scheme mistakenly labels this iii.',
 'T6 Q(i)(a)':'One thirty-mark account with three suggested episodes; no printed finite choice.',
 'T6 Q(ii)(b)':'Whole fathers discussion, generic 9/8/8. Do not import preceding part Books 2–6 limitation.',
 'T6 Q(iii)':'Whole comparison/difference under 12/12/12/14 with parenthetical 4+3/4+3 and cumulative minor-point credit; no per-hero or per-operation allocation.',
 'T6 Q(iv)':'Whole primary-epic comparison, four open features, both epics required.',
 'T7 Q(i)(a)':'Three poems chosen as evidence for one attitude discussion, not three fixed poem cards.',
 'T7 Q(i)(b)':'At least two poems for one humour discussion, generic 8/7.',
 'T7 Q(ii)':'At least three extracts for one qualities discussion, generic 13/13/12/12.',
 'T7 Q(iii)(a)':'One journey narrative under 9/9/9/8; no fixed individually requested episodes.',
 'T7 Q(iv)(b)':'One mood comparison with at least three other poems chosen as evidence, generic 9/8/8.',
 'T8 Q(i)(c)':'Description and artistic comment under three generic fives, at least one artistic comment. No fixed 10/5 or 5/10 assignment; independently review whole fifteen boundary.',
 'T8 Q(i)(d)':'Whole black-figure process, generic 7/7/6.',
 'T8 Q(ii)(d)':'Whole suitability explanation, generic 7/7/6.',
 'T8 Q(iii)(b)':'Whole stele description, generic 9/8/8.',
 'T8 Q(iii)(d)':'Three open typical features under generic fives; no fixed list of targets.',
 'T8 Q(iv)(a)':'Whole five-mark statue identity. Preserve bronze charioteer (3), Charioteer = 2 and complete Delphi answer; partial routes not additive, no separate location question.',
 'T8 Q(iv)(e)':'Whole hollow-casting process, generic fives.',
 'T9 Q(ii)':'Open supported character opinion with assessment criteria, not automatically a missing model answer under R4.',
 'T10 Q(i)(b)':'One earlier-to-later development explanation under generic 8/7; no individually requested stages.',
 'T10 Q(i)(c)':'One activities account, open examples under 7/7/6.',
 'T10 Q(ii)(c)':'One Greek/Roman theatre comparison under generic 8/7.',
 'T10 Q(ii)(d)':'One awning-evidence account under 7/3, not explicitly assigned to holes/corbels; independently review whole ten boundary.',
 'T10 Q(iii)(b)':'Lion skin and club support one Hercules-association explanation under one developed ten.',
 'T10 Q(iii)(c)':'Whole character interpretation under generic 7/7/6; distinguish scheme judgments from observable facts.',
 'T10 Q(iii)(d)':'One paired-portrait comparison under 8/7.',
 'T10 Q(iv)(c)':'One judgment requiring three paintings chosen as evidence, not three fixed painting cards.',
}
for row in asks:
    original=address(row['topic'],row['question'],row['sourcePart'])
    if original in continuations: row['schemeContinuationPages']=continuations[original]
    if (row['topic'],row['question']) in figures:
        row['paperXPages'],row['paperXFigures']=figures[(row['topic'],row['question'])]
    if original in retained: row['boundaryNote']=retained[original]
    if original=='T1 Q(ii)(a)':row['criterionAllocations']={'line-up':10,'progress':20,'conclusion':10}
    if original=='T6 Q(iii)':row['sourceGridNotation']='12,12,12,14 (4+3/4+3); accumulation of minor points also merits marks'
counts={t:sum(a['topic']==t for a in asks) for t in range(1,11)}
assert len(printed)==84 and len(asks)==len({a['address'] for a in asks})==92
assert list(counts.values())==[6,7,7,6,5,6,7,21,9,18]
assert len(boundaries)==3 and sum(b['delta'] for b in boundaries)==8 and len(shared)==0
issues=[]
for addr,page,note in [
 ('T1 Q(iii)',4,'Nicias sea/land escape and eclipse chronology requires primary-text verification.'),
 ('T1 Q(iv)',4,'Persian navy assertion and Persian fleet destroyed at Aegospotami require primary-text verification.'),
 ('T2 Q(ii)(b)',5,'Possible Alexander/Darius encounter before death attributed to Plutarch requires primary-text verification.'),
 ('T2 Q(iii)(b)',6,'Aornos earthwork described as 600 feet high in one day requires source verification.'),
 ('T3 Q(iv)',8,'Paper asks for Plutarch; scheme additionally cites Sallust. Preserve both source scopes without rewriting prompt.'),
 ('T5 Q(iv)',10,'Scheme repeats iii for Prometheus question; paper is iv. Creator-of-humans assertion needs textual verification.'),
 ('T6 Q(iii)',12,'No disharmony on Trojan voyages assertion requires verification; preserve unusual source grid notation.'),
 ('T7 Q(iii)(a)',13,'Journey itinerary, companions, food and illness details require primary-text verification.'),
 ('T8 Q(i)(b)',14,'Amasis versus Amasis Painter attribution requires authoritative object-source review.'),
 ('T8 Q(ii)(c)',14,'Paper Parados and scheme parodos spellings differ; preserve each literally.'),
 ('T8 Q(iii)(c)',15,'Stele date/period range needs authoritative object-source comparison.'),
 ('T8 Q(iv)(a)',15,'Partial-credit punctuation and complete Delphi identity need review; do not infer additive location allocation.'),
 ('T10 Q(ii)(b)/(c)',18,'Roman orchestra described as horseshoe shaped requires architectural source review.'),
 ('T10 Q(iii)(c)',18,'Highly evaluative physiognomic/character reading; distinguish scheme author judgments from facts established by image.')]:
    issues.append(dict(address=addr,schemePage=page,note=note))
partial=[]
for addr,page,mark,condition in [
 ('T8 Q(ii)(b)',14,3,'Polykleitos alone instead of Polykleitos the Younger for five'),
 ('T8 Q(iii)(c)',15,2,'Archaic alone instead of Middle Archaic for five'),
 ('T8 Q(iv)(a)',15,3,'Source notation bronze charioteer (3); retain exact wording alongside full Delphi identity for five'),
 ('T8 Q(iv)(a)',15,2,'Charioteer alone; not additive with the three-mark partial answer'),
 ('T8 Q(iv)(c)',15,2,'Classical alone instead of Early Classical for five'),
 ('T10 Q(ii)(a)',18,2,'Any reference to stage/auditorium instead of scaenae frons for five')]:
    partial.append(dict(address=addr,schemePage=page,marks=mark,condition=condition))
scheme_renders=[3,4,5,6,8,10,12,13,14,15,17,18]
ledger=dict(sitting='2011-hl',readAt=datetime.now(timezone.utc).isoformat(),
            method='Independent visual paper reading and full scheme-text cross-check, saved before existing-reader output',
            paperStructure='Ten topics, four fifty-mark questions each; six questions from four topics across three groups for 300 candidate marks, 2000 offered marks.',
            printedPartsCount=84,asksCounted=92,newCardsAuthored=0,
            questionPagesInspected=list(range(1,9)),paperXPagesInspected=list(range(1,9)),schemePagesInspected=list(range(1,21)),
            individualQuestionRendersInspected=list(range(2,7)),individualIllustrationRendersInspected=list(range(1,6)),individualWrittenSchemeRendersInspected=scheme_renders,
            inspectionNote='Complete source texts and all overviews read; all question and illustrated pages individually inspected. Paper 7–8 and X6–8 blank notices; scheme2 blank, scheme20 pink back cover. No appendix. First reading only.',
            sharedMarkingGroups=shared,responseBoundaries=boundaries,printedMarkConflicts=[],sourceConflicts=issues,sourceCaps=[],
            sourcePartialCredits=partial,selectionPools=[],
            globalRubric='Candidates may make other valid points beyond those listed. T6(iii) additionally permits accumulation of minor points.',
            independentReviewRequired=['All three response boundaries and five plan-label mappings',
                'Whole Mantinea account with 10/20/10 named stages, vase description/comment and awning-evidence boundary',
                'Better-ruler judgment, Catullus themes, Livia two emperors, characters/chorus and poem/example minimums',
                'Unusual voyage grid, six partial-credit routes including charioteer identity notation',
                'Source flags, Prometheus heading correction, literal spellings and cross-part/image context'],
            markTotalChecks=totals,printedParts=printed,asks=asks)
(HERE/'reading.json').write_text(json.dumps(ledger,ensure_ascii=False,indent=2)+'\n')
proof=dict(at=datetime.now(timezone.utc).isoformat(),readingSha256=hashlib.sha256((HERE/'reading.json').read_bytes()).hexdigest(),readingNoteSha256=hashlib.sha256((HERE/'READING.md').read_bytes()).hexdigest(),asks=92,readerRunYet=False)
(HERE/'before-reader.json').write_text(json.dumps(proof,indent=2)+'\n');shutil.copy2(HERE/'READING.md',HERE/'READING-before-reader.md')
renders=Path.cwd()/'tmp/pdfs/classical-2011-hl';evidence=HERE/'source-images';evidence.mkdir()
for role,pages in [('paper',range(2,7)),('illustrations',range(1,6)),('scheme',scheme_renders)]:
    for page in pages:
        name=f'{role}-{page:02}.png';shutil.copy2(renders/name,evidence/name)
print(json.dumps(dict(printedParts=84,asks=92,byTopic=counts,readerRunYet=False)))

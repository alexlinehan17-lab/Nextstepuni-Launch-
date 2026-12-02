"""Encode the completed manual 2012 Higher reading before the ask reader runs."""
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
 1:[([40,10],[4,4]),([50],[4]),([50],[4]),([30,20],[5,5])],
 2:[([20,30],[5,6]),([15,25,10],[6]*3),([25,15,10],[6,6,7]),([50],[7])],
 3:[([20,30],[7,7]),([25,15,10],[7,8,8]),([50],[8]),([50],[8])],
 4:[([20,15,15],[9]*3),([20,30],[9,9]),([50],[10]),([50],[10])],
 5:[([25,25],[10,11]),([50],[11]),([50],[11]),([50],[12])],
 6:[([10,15,25],[12]*3),([50],[12]),([50],[13]),([50],[13])],
 7:[([20,15,15],[14]*3),([25,25],[14,14]),([30,20],[15,15]),([50],[15])],
 8:[([10,20,20],[16]*3),([10,20,20],[16]*3),([10,5,30,5],[17]*4),([5,5,20,20],[17,17,17,18])],
 9:[([30,10,10],[18]*3),([50],[18]),([50],[18]),([20,20,10],[19]*3)],
 10:[([15,25,10],[19,19,20]),([5,25,10,10],[20]*4),([25,25],[20,21]),([5,15,30],[21]*3)],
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


split(1,1,'a',['Cleon','Diodotus'],[20,20],'Two named speech summaries, twenty each; two generic ten-mark points per speech do not become extra asks.')
split(8,1,'a',['type','use'],[5,5],'Vase type and use are independently requested facts, five each.')
split(10,1,'a',['aa','c','f','g','k'],[3]*5,'Five fixed labelled targets, three each. Two a labels mark the single aa street feature; retain full plan.')
split(10,1,'b',['stage-one','stage-two'],[None,None],'Two expressly requested main stages, two points 13/12. Preserve shared twenty-five without attaching unequal awards to named stages. Additional baths may earn some credit but have no third allocated tariff; independent boundary/mapping review required.',[13,12])

continuations={'T1 Q(iii)':[5],'T3 Q(iv)':[9],'T4 Q(ii)(b)':[10],
               'T5 Q(iii)':[12],'T6 Q(ii)':[13],'T8 Q(ii)(c)':[17],
               'T9 Q(iii)':[19],'T10 Q(i)(b)':[20]}
figures={(8,1):([1],['A']),(8,2):([2],['B']),(8,3):([2],['C']),(8,4):([3],['D']),
         (10,1):([3],['E']),(10,2):([4],['F']),(10,3):([4],['G']),(10,4):([5],['H'])}
retained={
 'T2 Q(iii)(c)':'One supported comparison judgment; 7/3 not explicitly mapped to opinion/reasons. Both texts required.',
 'T3 Q(iii)':'One discussion, four generic points 13/13/12/12; at least one per person but unequal treatment expressly allowed.',
 'T3 Q(iv)':'One judgment requiring both writers; generic points, no per-writer tariff.',
 'T5 Q(i)(a)':'One causal explanation of urgent need for a poet. Named 5/5/15 criteria retained within answer; independently review this boundary.',
 'T6 Q(i)(b)':'One account under generic 10/5, no per-episode assignment.',
 'T6 Q(ii)':'One comparative account, no separately priced hero or text.',
 'T6 Q(iii)':'One character comparison, no per-hero tariff.',
 'T6 Q(iv)':'One discussion supported by open scenes/books, no fixed individually priced list.',
 'T7 Q(i)(a)':'War and death may expressly be conflated under two generic tens; retain whole twenty.',
 'T7 Q(ii)(b)':'Each of two 13/12 points must compare both consuls; do not assign a tariff to each person.',
 'T7 Q(iii)(a)':'Nature/countryside may be conflated; at least two extracts, three generic tens, open evidence.',
 'T7 Q(iv)':'Both storytelling and moral purpose required within one discussion, no separate named allocations.',
 'T8 Q(i)(b)':'One scene description, four generic fives covering both registers; no upper/lower tariff.',
 'T8 Q(i)(c)':'One supported period identification, seven plus 5/4/4 for supporting features; independent review required.',
 'T8 Q(ii)(a)':'Whole ten: either designer or period earns full ten, broader Classical earns seven. Preserve compound paper wording and alternative route, never invent two fives or add two tens.',
 'T8 Q(ii)(c)':'Whole sculptural-decoration description, 7/7/6; named pediments/metopes with additional statue credit. Paper does not ask three separately named tasks; independent review required.',
 'T8 Q(iii)(a)':'One supported god identification with identifying cue under 5/5; independent review required.',
 'T9 Q(i)(b)':'One diet account, two open aspects five each.',
 'T9 Q(i)(c)':'One supported opinion, 7/3 not assigned to named operations by order.',
 'T9 Q(iii)':'One refutation, four generic points; similes are support, not separately compulsory accounts.',
 'T10 Q(ii)(b)':'One building description, five open features five each.',
 'T10 Q(ii)(c)':'One uses account, two open examples five each.',
 'T10 Q(iii)(b)':'Two other portraits chosen openly, one discussion under 13/12. Both range and vitality required.',
 'T10 Q(iv)(b)':'One fifteen-mark process, no separately priced steps.'}
for row in asks:
    original=address(row['topic'],row['question'],row['sourcePart'])
    if original in continuations: row['schemeContinuationPages']=continuations[original]
    if (row['topic'],row['question']) in figures:
        row['paperXPages'],row['paperXFigures']=figures[(row['topic'],row['question'])]
    if original in retained: row['boundaryNote']=retained[original]
    if original=='T5 Q(i)(a)':row['criterionAllocations']={'immediate danger':5,'politicians':5,'poet influence':15}
    if original=='T8 Q(ii)(a)':row['alternativeCreditRoutes']=[{'answer':'Libon of Elis','marks':10},{'answer':'Early Classical','marks':10},{'answer':'Classical','marks':7}]
counts={t:sum(a['topic']==t for a in asks) for t in range(1,11)}
assert len(printed)==82 and len(asks)==len({a['address'] for a in asks})==89
assert list(counts.values())==[7,9,7,7,5,6,8,15,8,17]
assert len(boundaries)==4 and sum(b['delta'] for b in boundaries)==7 and len(shared)==1
issues=[]
for addr,page,note in [
 ('T2 Q(iv)',7,'Scheme mislabels commander essay (iii); paper clearly (iv).'),
 ('T3 Q(iv)',8,'Scheme mislabels Cicero assessment (i); paper clearly (iv).'),
 ('T10 Q(iv)',21,'Scheme mislabels painting question (iii); paper clearly (iv).'),
 ('T1 Q(ii)',4,'Naval-power account and Persian contribution wording need primary-text verification.'),
 ('T1 Q(iii)',5,'Alcibiades/Samos political episode requires primary-text verification.'),
 ('T3 Q(ii)(c)',8,'Invasion dating and claim all Crassus men died require primary-text verification.'),
 ('T3 Q(iii)',8,'Pompey marriage/relationship to Sulla and father allegiance need primary-text verification.'),
 ('T4 Q(i)',9,'Augustus building patronage and temple number require primary-source verification.'),
 ('T4 Q(iii)',10,'Corbulo chronology, prior Parthian victory and province require primary-source verification.'),
 ('T4 Q(iv)',10,'Tacitus name appears where surrounding discussion concerns Tiberius motives; retain literal wording and review.'),
 ('T5 Q(iv)',12,'Medea securing Nurse silence requires primary-text verification.'),
 ('T6 Q(i)(b)',12,'Phaeacian ship punishment timing relative to journey needs primary-text verification.'),
 ('T6 Q(ii)',12,'Absolute no-Odyssey-parallel claim for Dido encounter requires review against texts.'),
 ('T8 Q(ii)(c)',17,'Metope described as shown is absent from this Paper X; establish intended textbook reference.'),
 ('T8 Q(iv)(a)',17,'Frieze location wording needs authoritative verification.'),
 ('T10 Q(i)(b)',19,'Lepcis chronology, measurements and architectural account need authoritative source verification.')]:
    issues.append(dict(address=addr,schemePage=page,note=note))
scheme_renders=[4,7,8,10,14,16,17,19,21]
ledger=dict(sitting='2012-hl',readAt=datetime.now(timezone.utc).isoformat(),
            method='Independent visual paper reading and full scheme-text cross-check, saved before existing-reader output',
            paperStructure='Ten topics, four fifty-mark questions each; six questions from four topics across three groups for 300 candidate marks, 2000 offered marks.',
            printedPartsCount=82,asksCounted=89,newCardsAuthored=0,
            questionPagesInspected=list(range(1,9)),paperXPagesInspected=list(range(1,9)),schemePagesInspected=list(range(1,25)),
            individualQuestionRendersInspected=list(range(2,7)),individualIllustrationRendersInspected=list(range(1,6)),individualWrittenSchemeRendersInspected=scheme_renders,
            inspectionNote='Complete source texts and all overviews read; all question and illustrated pages individually inspected. Paper 7–8 and X6–8 blank notices; scheme22 only printed20, scheme23 blank, scheme24 back cover. First reading only.',
            sharedMarkingGroups=shared,responseBoundaries=boundaries,printedMarkConflicts=[],sourceConflicts=issues,sourceCaps=[],
            sourcePartialCredits=[{'address':'T8 Q(ii)(a)','schemePage':16,'marks':7,'condition':'Classical instead of Early Classical; alternative designer route independently earns ten.'}],globalRubric=None,
            independentReviewRequired=['All four boundaries, especially two-stage history and its unassigned 13/12',
                'Whole Frogs explanation under named 5/5/15 criteria, supported identity tasks and Olympia sculptural-description boundary',
                'Olympia designer/date alternative full-credit routes under one printed ten',
                'Conflatable categories, paired consuls, Sulla two careers, open examples and remaining whole responses',
                'Scheme heading corrections, source flags, literal wording, figure mappings and cross-part context'],markTotalChecks=totals,printedParts=printed,asks=asks)
(HERE/'reading.json').write_text(json.dumps(ledger,ensure_ascii=False,indent=2)+'\n')
proof=dict(at=datetime.now(timezone.utc).isoformat(),readingSha256=hashlib.sha256((HERE/'reading.json').read_bytes()).hexdigest(),readingNoteSha256=hashlib.sha256((HERE/'READING.md').read_bytes()).hexdigest(),asks=89,readerRunYet=False)
(HERE/'before-reader.json').write_text(json.dumps(proof,indent=2)+'\n');shutil.copy2(HERE/'READING.md',HERE/'READING-before-reader.md')
renders=Path.cwd()/'tmp/pdfs/classical-2012-hl';evidence=HERE/'source-images';evidence.mkdir()
for role,pages in [('paper',range(2,7)),('illustrations',range(1,6)),('scheme',scheme_renders)]:
    for page in pages:
        name=f'{role}-{page:02}.png';shutil.copy2(renders/name,evidence/name)
print(json.dumps(dict(printedParts=82,asks=89,byTopic=counts,readerRunYet=False)))

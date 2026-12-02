"""Encode the completed manual 2013 Ordinary reading before the ask reader runs."""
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
 1:[([35,15],[3,3]),([25,25],[3,3]),([30,20],[4,4]),([50],[4])],
 2:[([35,15],[5,5]),([10,30,10],[5,6,6]),([25,25],[6,6]),([50],[6])],
 3:[([50],[7]),([35,15],[7,8]),([25,15,10],[8]*3),([15,35],[8,8])],
 4:[([40,10],[9,9]),([50],[9]),([50],[10]),([50],[10])],
 5:[([15,35],[10,11]),([15,15,20],[11]*3),([25,25],[11,12]),([35,15],[12,12])],
 6:[([40,10],[12,13]),([35,15],[13,13]),([50],[14]),([35,15],[14,14])],
 7:[([35,15],[15,15]),([10,10,30],[15]*3),([30,10,10],[16]*3),([15,25,10],[16,17,17])],
 8:[([15,25,10],[17]*3),([10,10,10,20],[18]*4),([10,10,10,20],[18]*4),([10,15,15,10],[18,18,18,19])],
 9:[([35,15],[19,19]),([15,25,10],[19,19,20]),([15,35],[20,20]),([50],[20])],
 10:[([10,10,30],[21]*3),([5,10,35],[21]*3),([10,30,10],[21,21,22]),([10,10,30],[22]*3)],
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


split(5,2,'c',['revelation','response'],[10,10],'Two requests, what was learned and resulting action, with two ten-mark points. Retain the whole compound prophecy in the first; independent mapping review required.')
split(7,1,'a',['horrors','monsters'],[None,None],'Both categories expressly required under 18+17. Preserve shared thirty-five without assigning unequal values by order; review category overlap.',[18,17])
split(7,2,'a',['request-one','request-two'],[5,5],'Two fixed requests five each; keep recipient with its request, no separate recipient tariff.')
split(8,1,'a',['identity','location'],[None,None],'Building name and location under 10+5 printed before combined answer; no individually attached values. Preserve shared fifteen.',[10,5])
split(8,1,'b',['order-one-identity','order-one-features','order-two-identity','order-two-features'],[None]*4,'Identify and describe two orders with paired 5+8 and 5+7; four responses share twenty-five. Do not infer named order, operation or positional award mapping.',[5,8,5,7])
shared[-1]['printedPairedValues']=[[5,8],[5,7]]

continuations={'T1 Q(ii)(b)':[4],'T1 Q(iv)':[5],'T2 Q(iv)':[7],'T3 Q(iv)(b)':[9],
               'T7 Q(ii)(c)':[16],'T7 Q(iv)(a)':[17]}
figures={(8,1):([1],['A']),(8,2):([2],['B']),(8,3):([3],['C']),(8,4):([4],['D']),
         (10,1):([4],['E']),(10,2):([5],['F']),(10,3):([6],['G']),(10,4):([7],['H'])}
pools={(1,4):['Gylippus, the Spartan general','Agis, the Spartan king','Pericles, the Athenian politician'],
       (2,4):['Olympias, Alexander’s mother','Roxane, Alexander’s wife','Parmenio, Alexander’s general'],
       (4,4):['Livia, wife of Augustus','Cleopatra, Queen of Egypt','Agrippina, wife of Claudius']}
retained={
 'T1 Q(iii)(a)':'One letter account under generic 15+15.',
 'T2 Q(iii)(a)':'One speech under generic arguments 9/8/8; no separate named allocation.',
 'T2 Q(iii)(b)':'One speech under two generic elements 13/12; no named category allocations.',
 'T3 Q(i)':'One personality essay under generic 17/17/16, no finite poem list or named trait prices.',
 'T4 Q(i)(b)':'One narrative of two deaths, impression ten, no per-person price.',
 'T5 Q(iii)(a)':'One set of accusations under two generic reasons 13/12, not named prices for ingratitude/betrayal.',
 'T7 Q(ii)(c)':'One supported happiness judgment under 15+15, open poem evidence.',
 'T7 Q(iv)(b)':'One role/account under generic 13/12.',
 'T8 Q(iv)(c)':'One impression response fifteen; any two open features, no separately priced named tasks.',
 'T9 Q(ii)(a)':'Open story types/examples, generic 8/7, no finite required story list.',
 'T9 Q(iii)(b)':'Two generic arguments 18/17; named similes are optional support, not separately required accounts.',
 'T9 Q(iv)':'One shared way-of-life account under 17/17/16; no ruler/auxiliary prices.'}
for row in asks:
    original=address(row['topic'],row['question'],row['sourcePart'])
    if original in continuations: row['schemeContinuationPages']=continuations[original]
    if (row['topic'],row['question']) in figures:
        row['paperXPages'],row['paperXFigures']=figures[(row['topic'],row['question'])]
    if original in retained: row['boundaryNote']=retained[original]
    if (row['topic'],row['question']) in pools:
        row['choiceNote']='One any-two-of-three task, two twenty-five-mark slots; at least two significant points per chosen person, no per-point prices.'
        row['printedOptions']=pools[(row['topic'],row['question'])];row['answerSlots']=2;row['marksPerChosenResponse']=25;row['printedMarkLabel']='25,25'
    if row['topic']==6:
        row['boundaryNote']='Whole narrative, role or supported opinion; no separately priced books, family members, helpers or events.'
counts={t:sum(a['topic']==t for a in asks) for t in range(1,11)}
assert len(printed)==90 and len(asks)==len({a['address'] for a in asks})==97
assert list(counts.values())==[7,8,8,5,10,7,13,19,8,12]
assert len(boundaries)==5 and sum(b['delta'] for b in boundaries)==7 and len(shared)==3
issues=[]
for addr,page,note in [
 ('T4 Q(iv)',10,'Paper specifies Agrippina wife of Claudius; scheme describes wife of Germanicus/mother of Caligula. Preserve option and missing matching guidance.'),
 ('T1 Q(iii)(a)',4,'Gylippus king designation conflicts with general elsewhere in paper/scheme.'),
 ('T2 Q(iv)',7,'Extra Bessus biography not a paper option; never add a fourth choice.'),
 ('T2 Q(i)(b)',5,'Darius/Hephaestion mistaken identity wording and mother royal-burial attribution need primary-text verification.'),
 ('T2 Q(iii)',6,'Hyphasis/Opis speech material and Coenus battle reference need primary-text verification.'),
 ('T2 Q(iv)',7,'Roxane son infancy claim needs primary-source verification.'),
 ('T4 Q(i)',9,'Caesar/emperor terminology and Antony/Cleopatra death sequence need verification.'),
 ('T4 Q(iii)',10,'Tiberius family relationships need verification.'),
 ('T4 Q(iv)',10,'Livia pregnancy and Agrippina death-date claims need verification.'),
 ('T5 Q(ii)(b)',11,'Exposure instruction attributed to oracle needs primary-text verification.'),
 ('T5 Q(iv)(a)',12,'Burial location and Jason awareness need primary-text verification.'),
 ('T6 Q(i)(a)',12,'Sicily location needs primary-text verification.'),
 ('T6 Q(ii)(a)',13,'Helpers and weapons provenance need primary-text verification.'),
 ('T6 Q(iv)',14,'Household-gods carrier and Creusa explanation need primary-text verification.'),
 ('T7 Q(i)(a)',15,'Underworld/Tartarus scope requires primary-text verification.'),
 ('T7 Q(ii)(a)',15,'Requests and recipient attribution require primary-text verification.'),
 ('T7 Q(iv)(c)',17,'Tribune number requires primary-text verification.'),
 ('T10 Q(i)(c)',21,'Column/pilaster terminology needs authoritative verification against image.')]:
    issues.append(dict(address=addr,schemePage=page,note=note))
scheme_renders=[4,5,6,7,9,10,11,12,14,15,17,21]
ledger=dict(sitting='2013-ol',readAt=datetime.now(timezone.utc).isoformat(),
            method='Independent visual paper reading and full scheme-text cross-check, saved before existing-reader output',
            paperStructure='Ten topics, four fifty-mark questions each; six questions from four topics across three groups for 300 candidate marks, 2000 offered marks.',
            printedPartsCount=90,asksCounted=97,newCardsAuthored=0,
            questionPagesInspected=list(range(1,9)),paperXPagesInspected=list(range(1,9)),schemePagesInspected=list(range(1,25)),
            individualQuestionRendersInspected=list(range(2,7)),individualIllustrationRendersInspected=list(range(1,8)),individualWrittenSchemeRendersInspected=scheme_renders,
            inspectionNote='Complete source texts and all overviews read; all question and illustrated pages individually inspected. Paper 7–8, Paper X 8 and scheme 23 blank; scheme 24 back cover. First reading only.',
            sharedMarkingGroups=shared,responseBoundaries=boundaries,printedMarkConflicts=[],sourceConflicts=issues,sourceCaps=[],globalRubric=None,
            independentReviewRequired=['All five boundaries and three unassigned shared groups',
                'Oedipus revelation/response and compound prophecy, horrors/monsters overlap, paired column identification/description values',
                'All three whole any-two pools, especially wrong Agrippina biography and extra unasked Bessus',
                'Retained generic speeches, personality essays, supported judgments, narrative accounts and optional simile examples',
                'All source flags, literal wording, image mappings and cross-part context'],markTotalChecks=totals,printedParts=printed,asks=asks)
(HERE/'reading.json').write_text(json.dumps(ledger,ensure_ascii=False,indent=2)+'\n')
proof=dict(at=datetime.now(timezone.utc).isoformat(),readingSha256=hashlib.sha256((HERE/'reading.json').read_bytes()).hexdigest(),readingNoteSha256=hashlib.sha256((HERE/'READING.md').read_bytes()).hexdigest(),asks=97,readerRunYet=False)
(HERE/'before-reader.json').write_text(json.dumps(proof,indent=2)+'\n');shutil.copy2(HERE/'READING.md',HERE/'READING-before-reader.md')
renders=Path.cwd()/'tmp/pdfs/classical-2013-ol';evidence=HERE/'source-images';evidence.mkdir()
for role,pages in [('paper',range(2,7)),('illustrations',range(1,8)),('scheme',scheme_renders)]:
    for page in pages:
        name=f'{role}-{page:02}.png';shutil.copy2(renders/name,evidence/name)
print(json.dumps(dict(printedParts=90,asks=97,byTopic=counts,readerRunYet=False)))

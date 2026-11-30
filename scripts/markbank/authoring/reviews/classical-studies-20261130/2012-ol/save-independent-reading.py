"""Encode the completed manual 2012 Ordinary reading before the ask reader runs."""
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
 1:[([30,20],[4,4]),([10,40],[4,4]),([20,20,10],[4,5,5]),([50],[5])],
 2:[([15,25,10],[5,5,5]),([20,20,10],[5,6,6]),([50],[6]),([15,35],[6,6])],
 3:[([10,30,10],[6]*3),([30,20],[6,6]),([50],[6]),([40,10],[7,7])],
 4:[([35,15],[7,7]),([40,10],[7,7]),([35,15],[7,7]),([50],[7])],
 5:[([25,25],[8,8]),([30,20],[8,8]),([30,20],[8,8]),([50],[8])],
 6:[([15,25,10],[9]*3),([15,25,10],[9]*3),([40,10],[9,9]),([15,10,25],[9]*3)],
 7:[([35,15],[10,10]),([30,10,10],[10]*3),([50],[10]),([50],[10])],
 8:[([10,25,15],[10]*3),([10,10,30],[10]*3),([10,10,10,20],[11]*4),([15,25,10],[11]*3)],
 9:[([25,15,10],[11]*3),([40,10],[11,11]),([35,15],[11,11]),([25,25],[11,11])],
 10:[([10,30,10],[12]*3),([10,10,30],[12]*3),([10,20,20],[12]*3),([20,20,10],[12]*3)],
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


split(6,4,'c',['own-future','descendants-future'],[None,None],'Two expressly requested futures named in scheme with 13/12. Preserve shared twenty-five without attaching unequal awards by order. Subsequent guidance chiefly concerns descendants; review source support for each response.',[13,12])
split(8,1,'c',['a','b','c'],[5,5,5],'Three fixed labels, five each. Image arrows and scheme agree; keep letters and full image without answer labels.')
split(8,3,'a',['adult','child'],[5,5],'Two gods, five each. Preserve whole statue and independently verify adult/child mapping without naming answers in the prompt.')
split(9,1,'b',['class-one','class-two','class-three'],[5,5,5],'Three fixed classes and their roles, five each. Scheme prints marks only; verify source version and retain missing role guidance under R4, without filling it from memory.')
split(10,3,'a',['figure-one','figure-two'],[5,5],'Two main figures, five each. Scheme accepts Achilles and Diomedes or Odysseus. Review positional mapping in full painting; accepted alternative is not a third ask.')

continuations={'T3 Q(iii)':[7]}
figures={(8,1):([1],['A']),(8,2):([2],['B']),(8,3):([2],['C']),(8,4):([3],['D']),
         (10,1):([3],['E']),(10,2):([4],['F']),(10,3):([4],['G']),(10,4):([5],['H'])}
pools=[
 dict(address='T1 Q(iv)',choose=2,options=['Demosthenes','Brasidas','Archidamus'],marksPerChosenOption=25,pointMarksWithinOption=[13,12],note='One fifty-mark any-two pool; all options preserved.'),
 dict(address='T3 Q(iii)',choose=2,options=['Methods of warfare','Geography','Physical appearance and clothing'],marksPerChosenOption=25,pointMarksWithinOption=[13,12],note='One fifty-mark any-two pool. Paper a/b/c are option labels, not three compulsory parts.'),
]
retained={
 'T2 Q(i)(b)':'Two Gordian-knot methods required for high marks, but one undivided twenty-five and Arrian reference. No per-method tariff or actual methods supplied.',
 'T2 Q(ii)(b)':'Crossing and battle within generic 7/7/6; minimum one point each but no separate category prices.',
 'T2 Q(iv)(a)':'One causal explanation with two named causes under generic 8/7. No explicit separate requests or allocations; independently review retained boundary.',
 'T2 Q(iv)(b)':'Both Philip and Alexander within generic 12/12/11; no per-person price.',
 'T3 Q(ii)(a)':'One explanation under three generic tens, security and morality categories not individually priced.',
 'T4 Q(ii)(a)':'Paper forty; scheme fifty for (a) and (b) combined. Keep paper forty plus separate ten, not fifty plus ten.',
 'T4 Q(ii)(b)':'Paper and scheme ten within combined fifty for (a)/(b). Keep separate printed part.',
 'T4 Q(iii)(b)':'Life and/or character flexible guidance, one fifteen; no choice-pool expansion.',
 'T5 Q(i)(a)':'One impression twenty-five for reaction and accusation, no per-category tariff.',
 'T5 Q(iii)(a)':'One explanation of blinding rather than suicide; generic 15/15 reasons, not separately fixed tasks.',
 'T5 Q(iv)':'One impression fifty; at least three characters chosen openly, not a finite choice pool.',
 'T6 Q(i)(a)':'Two pieces of advice under undivided impression fifteen; one response.',
 'T7 Q(ii)(a)':'Two losses of Eurydice under undivided thirty; one narrative.',
 'T7 Q(iii)':'One impression fifty, women and Cynthia both required; capped at thirty-five if either omitted. No equal split.',
 'T7 Q(iv)':'One impression fifty, life and death both required; capped at thirty-five if either omitted. No equal split.',
 'T8 Q(ii)(c)':'Any three correct features under generic tens, no fixed individually requested list.',
 'T8 Q(iv)(a)':'One scene identity: Gaul killing himself and wife, whole fifteen.',
 'T9 Q(i)(c)':'One preferred-class choice with reason under one ten-mark grid and topic; no expansion.',
 'T9 Q(ii)(a)':'Food, housing and property all required within impression forty; no individual prices.',
 'T9 Q(iii)(a)':'Cave account whole thirty-five; retain separately printed fifteen-mark interpretation.',
 'T10 Q(iv)(a)':'Overall theatre description twenty; preserve source overlap-credit instruction with separate back-scene part.',
 'T10 Q(iv)(b)':'Back-scene description twenty; source allows overlap credit with overall description, not merging parts.',
}
for row in asks:
    original=address(row['topic'],row['question'],row['sourcePart'])
    if original in continuations: row['schemeContinuationPages']=continuations[original]
    if (row['topic'],row['question']) in figures:
        row['paperXPages'],row['paperXFigures']=figures[(row['topic'],row['question'])]
    if original in retained: row['boundaryNote']=retained[original]
    for pool in pools:
        if original==pool['address']: row['selectionRule']=pool
counts={t:sum(a['topic']==t for a in asks) for t in range(1,11)}
assert len(printed)==91 and len(asks)==len({a['address'] for a in asks})==98
assert list(counts.values())==[8,9,8,7,7,12,7,16,11,13]
assert len(boundaries)==5 and sum(b['delta'] for b in boundaries)==7 and len(shared)==1
issues=[]
for addr,page,note in [
 ('T4 Q(i)(a)',7,'Julia island-death wording and order of listed marriages need verification; preserve source wording.'),
 ('T4 Q(iii)(a)',7,'Widow/widower three-year grace-period claim needs primary verification.'),
 ('T6 Q(i)(b)',9,'Laocoon and his son singular wording requires source verification.'),
 ('T7 Q(iii)',10,'Scheme adds (a) to an unlettered essay and prints the title Cynthia\'s is Dead; preserve literal text and correct paper address.'),
 ('T10 Q(ii)(c)',12,'Column material, ashes of Trajan and wife, and emperor present in all scenes need authoritative verification.'),
 ('T10 Q(iii)(a)',12,'Painting has several figures; scheme names Achilles and Diomedes or Odysseus. Independently review targets and alternative identity before authoring.')]:
    issues.append(dict(address=addr,schemePage=page,note=note))
sparse=[]
for addr,page,note in [
 ('T2 Q(i)(b)',5,'Arrian Book 2 paragraph 3 reference and two-method criterion; actual methods absent.'),
 ('T2 Q(ii)(c)',6,'One valid point only; actual Porus treatment answer absent.'),
 ('T2 Q(iv)(b)',6,'Both Philip and Alexander required; speech content not supplied.'),
 ('T7 Q(i)(b)',10,'Impression fifteen only; interpretive response criteria, not automatically a missing model answer.'),
 ('T8 Q(ii)(c)',10,'Any three correct features; no features listed.'),
 ('T9 Q(i)(a)',11,'All important myth elements required; actual myth not supplied.'),
 ('T9 Q(i)(b)',11,'Only 5,5,5; no roles supplied for the three classes.'),
 ('T9 Q(ii)(a)',11,'All three elements required under impression forty; actual arrangements not supplied.'),
 ('T9 Q(ii)(b)',11,'One valid point only; actual reason not supplied.'),
 ('T9 Q(iii)(a)',11,'All important cave elements required; actual account not supplied.'),
 ('T9 Q(iii)(b)',11,'Clear understanding required; actual explanation not supplied.'),
 ('T9 Q(iv)(a)',11,'Clear explanation required; actual origin-of-society account not supplied.')]:
    sparse.append(dict(address=addr,schemePage=page,note=note,status='Current archive/version verification still required under R4; supplied sixteen-page file fully read, no appendix. Do not invent scheme content.'))
scheme_renders=list(range(5,13))
ledger=dict(sitting='2012-ol',readAt=datetime.now(timezone.utc).isoformat(),
            method='Independent visual paper reading and full scheme-text cross-check, saved before existing-reader output',
            paperStructure='Ten topics, four fifty-mark questions each; six questions from four topics across three groups for 300 candidate marks, 2000 offered marks.',
            printedPartsCount=91,asksCounted=98,newCardsAuthored=0,
            questionPagesInspected=list(range(1,9)),paperXPagesInspected=list(range(1,9)),schemePagesInspected=list(range(1,17)),
            individualQuestionRendersInspected=list(range(2,7)),individualIllustrationRendersInspected=list(range(1,6)),individualWrittenSchemeRendersInspected=scheme_renders,
            inspectionNote='Complete source texts and all overviews read; all question and illustrated pages individually inspected. Paper 7–8 and X6–8 blank notices; scheme13/14 only printed11/12, scheme15 blank, scheme16 back cover. First reading only.',
            sharedMarkingGroups=shared,responseBoundaries=boundaries,printedMarkConflicts=[],sourceConflicts=issues,sourceGuidanceGaps=sparse,
            selectionPools=pools,
            sourceCombinedAwards=[dict(address='T4 Q(ii)',schemePage=7,paperMarks={'a':40,'b':10},combinedSchemeMarks=50,note='Scheme fifty for (a) and (b) combined, then ten for (b); preserve forty/ten and source notation.')],
            sourceCaps=[dict(address='T7 Q(iii)',schemePage=10,marks=35,condition='Either women or Cynthia omitted'),dict(address='T7 Q(iv)',schemePage=10,marks=35,condition='Either life or death omitted'),dict(address='T10 Q(ii)(c)',schemePage=12,marks=20,condition='Continuous not addressed')],
            sourcePartialCredits=[dict(address='T8 Q(ii)(b)',schemePage=10,marks=7,condition='Archaic instead of Early Archaic, which earns ten.')],
            globalRubric='Additional less-developed points may cumulatively earn credit when the prescribed number of developed points is not met; retain scheme introduction.',
            independentReviewRequired=['All five response boundaries, especially unassigned futures, three class roles and figure mappings',
                'Both any-two pools, especially T3 option labels versus compulsory parts',
                'T2 Opis causes retained boundary, whole impressions, open features and narrative responses',
                'T4 combined fifty notation and separate printed forty/ten, three caps and general cumulative-credit rule',
                'Source-version verification for sparse guidance, source flags, literal wording and cross-part/image context'],
            markTotalChecks=totals,printedParts=printed,asks=asks)
(HERE/'reading.json').write_text(json.dumps(ledger,ensure_ascii=False,indent=2)+'\n')
proof=dict(at=datetime.now(timezone.utc).isoformat(),readingSha256=hashlib.sha256((HERE/'reading.json').read_bytes()).hexdigest(),readingNoteSha256=hashlib.sha256((HERE/'READING.md').read_bytes()).hexdigest(),asks=98,readerRunYet=False)
(HERE/'before-reader.json').write_text(json.dumps(proof,indent=2)+'\n');shutil.copy2(HERE/'READING.md',HERE/'READING-before-reader.md')
renders=Path.cwd()/'tmp/pdfs/classical-2012-ol';evidence=HERE/'source-images';evidence.mkdir()
for role,pages in [('paper',range(2,7)),('illustrations',range(1,6)),('scheme',scheme_renders)]:
    for page in pages:
        name=f'{role}-{page:02}.png';shutil.copy2(renders/name,evidence/name)
print(json.dumps(dict(printedParts=91,asks=98,byTopic=counts,readerRunYet=False)))

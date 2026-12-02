"""Encode the completed manual 2010 Higher reading before the ask reader runs."""
from pathlib import Path
from datetime import datetime, timezone
import hashlib
import json
import shutil

HERE = Path(__file__).resolve().parent
assert (HERE/'READING.md').exists()
assert not (HERE/'existing-reader.json').exists()
assert not (HERE/'reading.json').exists()
# Independently read allocations and scheme PDF start pages. T2(iv)(c)'s
# twenty is printed in the scheme only, explicitly identified below.
topics = {
 1:[([50],[3]),([35,15],[3,4]),([35,15],[4,4]),([50],[4])],
 2:[([30,20],[5,5]),([50],[5]),([15,35],[6,6]),([10,20,20],[6,7,7])],
 3:[([50],[7]),([40,10],[8,8]),([35,15],[8,8]),([35,15],[8,9])],
 4:[([35,15],[9,9]),([50],[9]),([40,10],[10,10]),([30,20],[10,10])],
 5:[([50],[11]),([25,25],[11,11]),([35,15],[11,12]),([50],[12])],
 6:[([50],[13]),([50],[13]),([50],[13]),([50],[14])],
 7:[([25,25],[14,14]),([30,20],[14,15]),([35,15],[15,15]),([30,20],[15,16])],
 8:[([5,10,15,20],[16]*4),([15,5,30],[16]*3),([5,10,15,20],[16,16,16,17]),([20,25,5],[17]*3)],
 9:[([35,15],[17,17]),([20,20,10],[18]*3),([25,25],[18,18]),([50],[18])],
 10:[([15,15,20],[19]*3),([5,15,30],[19]*3),([5,5,25,15],[19]*4),([5,30,5,10],[20]*4)],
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
                     questionLabel=romans[question-1],sourcePart=part,paperPage=paper_pages[topic],schemePage=scheme_page,marks=mark,
                     paperPrintedMarks=mark,markAuthority='paper and scheme')
            if (topic,question,part)==(2,4,'c'):
                row.update(paperPrintedMarks=None,markAuthority='scheme PDF page 7 only; no mark printed beside part on paper PDF page 2')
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


split(2,2,'whole',['preparations','course','consequences'],[15,25,10],'Three fixed printed headings priced 15/25/10 in order; preparations for both leaders stay one fifteen, without a per-leader allocation.')
split(8,2,'a',['figure','sculptor'],[None,None],'Two fixed identity requests share fifteen with 8/7 unassigned to the named responses.',[8,7])
split(8,3,'b',['purpose','location'],[5,5],'Purpose and location separately requested and priced five each.')
split(8,3,'d',['period','evidence'],[5,15],'Period is explicitly five and evidence 8/7; latter remains one supported-evidence response. Preserve ambiguous Classical partial-credit wording.')
split(8,4,'b',['description','unusual'],[15,10],'Two requested tasks explicitly priced description fifteen and why unusual ten; preserve overlapping/inclusive marking instruction in both tasks and independently review this boundary.')
split(10,1,'a',['B','C','D','E','F'],[3]*5,'Five specified map labels, three each; retain complete labelled plan and do not add unrequested A.')

continuations={'T1 Q(ii)(a)':[4],'T1 Q(iv)':[5],'T2 Q(ii)':[6],'T3 Q(iv)(a)':[9],
               'T5 Q(iii)(a)':[12],'T6 Q(iii)':[14]}
figures={(8,1):([1],['A']),(8,2):([2],['B']),(8,3):([2],['C']),(8,4):([3],['D']),
         (10,1):([3],['E']),(10,2):([4],['F']),(10,3):([5],['G']),(10,4):([6],['H'])}
retained={
 'T1 Q(i)':'One supported help/hinder judgment under whole fifty; no different topic or separate grids.',
 'T1 Q(ii)(a)':'One connected career account under 12/12/11; five suggested events are not five separately requested tasks.',
 'T1 Q(iii)(a)':'One continuous battle account under whole thirty-five.',
 'T2 Q(i)(a)':'Connected deaths under one thirty-mark impression; greater emphasis on Philotas but Parmenio required. No named allocation.',
 'T2 Q(iv)(b)':'Open influence evidence under generic tens, not two fixed responses.',
 'T2 Q(iv)(c)':'Open lifelong-interest evidence under generic tens. Twenty is scheme-only.',
 'T3 Q(i)':'One career account; relationships with three men are criteria, not separately priced printed targets.',
 'T3 Q(ii)(a)':'One analysis using open examples. Source 20/20 conflicts with guidance to know any three; no printed fixed finite pool or invented per-example values.',
 'T4 Q(i)(a)':'One life/death narrative with required marriages, no separate per-stage allocation.',
 'T4 Q(ii)':'One discussion of accuracy and bias under whole fifty, both aspects required without separate tariffs.',
 'T4 Q(iii)(a)':'Continuous downfall/death narrative under forty; no stage tariffs.',
 'T5 Q(i)':'One supported agree/disagree analysis, whole fifty.',
 'T5 Q(iii)(a)':'One defence-of-charges account under thirty-five; accusations are not separately priced.',
 'T5 Q(iv)':'Role and character both required under one fifty; no allocation to each.',
 'T6 Q(i)':'One justice assessment, both suitors and maids required; thirty-five cap for missing maids is not a 35/15 allocation.',
 'T6 Q(ii)':'One paired-role comparison under fifty, not two biographies.',
 'T6 Q(iii)':'One gods discussion under fifty; named gods are suggested evidence, not a fixed selection.',
 'T6 Q(iv)':'One Tain comparison with either Odyssey or Aeneid under same topic/fifty-mark grid; keep both choices and one response.',
 'T7 Q(ii)(b)':'Dramatic and moving may overlap and be covered generally under twenty; no component marks.',
 'T7 Q(iii)(a)':'Death and brevity explicitly linked; one thirty-five-mark discussion with open poems as evidence.',
 'T7 Q(iv)(a)':'One account comparing treatment of two consuls under thirty, without per-consul marks.',
 'T8 Q(i)(c)':'Scene and decoration use three generic fives, not separate named allocations; preserve five-mark deduction for missing appropriateness.',
 'T8 Q(i)(d)':'One process explanation under generic 10/10; no two fixed targets in question.',
 'T8 Q(ii)(c)':'One analysis using three open typical features under generic tens.',
 'T8 Q(iii)(c)':'One temple description using at least three open features under generic fives.',
 'T8 Q(iv)(a)':'One Doric-order description using open features under four generic fives.',
 'T9 Q(i)(a)':'Wealth/poverty views whole thirty-five; no per-condition tariff.',
 'T9 Q(iv)':'Supported opinion under whole fifty, not a missing-answer/no-scheme card.',
 'T10 Q(i)(b)':'One features account under generic 8/7.',
 'T10 Q(i)(c)':'Temple/enclosure description whole twenty, three open features under 7/7/6; no named allocations.',
 'T10 Q(ii)(c)':'One supported opinion under generic 8/8/7/7.',
 'T10 Q(iii)(c)':'Continuous-style description/how it works explicitly need not be separate; whole twenty-five.',
 'T10 Q(iv)(d)':'Open supported painting choice, whole ten, no fixed finite selection or name/reason allocation.',
}
for row in asks:
    original=address(row['topic'],row['question'],row['sourcePart'])
    if original in continuations: row['schemeContinuationPages']=continuations[original]
    if (row['topic'],row['question']) in figures:
        row['paperXPages'],row['paperXFigures']=figures[(row['topic'],row['question'])]
    if original in retained: row['boundaryNote']=retained[original]
    if row['topic']==7 and row['question']==1: row['overlapRule']='Man and lover may use conflated references, but emphasis must be clear for each separately priced response.'
counts={t:sum(a['topic']==t for a in asks) for t in range(1,11)}
assert len(printed)==82 and len(asks)==len({a['address'] for a in asks})==92
assert list(counts.values())==[6,10,7,7,6,4,8,18,8,18]
assert len(boundaries)==6 and sum(b['delta'] for b in boundaries)==10 and len(shared)==1
issues=[]
for addr,page,note in [
 ('T2 Q(iii)(a)',6,'Refusal to cross into India wording requires geographic/primary-text check; no silent correction.'),
 ('T2 Q(iv)(c)',7,'Hide-parable attribution to Calanus requires primary-text verification.'),
 ('T3 Q(i)',7,'Repeated tribunacies and Pompeia mistress assertion require primary-text/context verification.'),
 ('T3 Q(ii)(a)',8,'20/20 beside instruction to know any three examples; retain conflict without creating three priced tasks.'),
 ('T4 Q(ii)',9,'Sweeping accuracy/no-suppression assertions are scheme interpretations, not established historical findings.'),
 ('T4 Q(iii)(a)',10,'Tacitus chapter 9 may refer to a particular edition/extract arrangement; verify before correcting citation.'),
 ('T8 Q(i)(b)/(c)',16,'Vase use, scene and Athena identification require authoritative object-source verification.'),
 ('T8 Q(iii)(d)',17,'Classical full-answer wording and any mention of Classical three-mark route overlap ambiguously.'),
 ('T9 Q(iv)',18,'Class immobility and no family life generalisations require primary-text verification.')]:
    issues.append(dict(address=addr,schemePage=page,note=note))
caps=[dict(address='T6 Q(i)',schemePage=13,maxMarks=35,condition='No treatment of maids'),
      dict(address='T8 Q(i)(c)',schemePage=16,deduction=5,maxMarksAfterDeduction=10,condition='No mention of appropriateness of scene')]
partial=[dict(address='T8 Q(iii)(d-period)',schemePage=17,marks=3,condition='Any mention of Classical; ambiguous beside full-answer Classical period wording; retain for review'),
         dict(address='T8 Q(iv)(c)',schemePage=17,marks=3,condition='Classical instead of Early Classical for five')]
scheme_renders=[5,7,8,13,14,15,16,17,19]
ledger=dict(sitting='2010-hl',readAt=datetime.now(timezone.utc).isoformat(),
            method='Independent visual paper reading and full scheme-text cross-check, saved before existing-reader output',
            paperStructure='Ten topics, four fifty-mark questions each; answer two questions from each of four topics across three groups for 400 candidate marks, 2000 offered marks.',
            printedPartsCount=82,asksCounted=92,newCardsAuthored=0,
            questionPagesInspected=list(range(1,9)),paperXPagesInspected=list(range(1,9)),schemePagesInspected=list(range(1,22)),
            individualQuestionRendersInspected=list(range(2,7)),individualIllustrationRendersInspected=list(range(1,7)),individualWrittenSchemeRendersInspected=scheme_renders,
            inspectionNote='Complete source texts and all overviews read; all question and illustrated pages individually inspected. Paper 7–8 and X7–8 blank notices; scheme2 blank, scheme21 pink back cover. No appendix. First reading only.',
            sharedMarkingGroups=shared,responseBoundaries=boundaries,
            printedMarkConflicts=[dict(address='T2 Q(iv)(c)',paperPage=2,paperPrintedMarks=None,schemePage=7,schemeMarks=20,note='Paper visibly omits part tariff; scheme explicitly supplies twenty. Ledger marks use scheme, not a fictitious paper mark.')],
            sourceConflicts=issues,sourceCaps=caps,sourcePartialCredits=partial,selectionPools=[],
            globalRubric='Answers may contain valid points other than those listed.',
            independentReviewRequired=['All six boundaries, especially inclusive overlapping temple description/unusual features',
                'Shared unassigned 8/7 identities; five map labels; scheme-only twenty and Classical partial-credit ambiguity',
                'Whole named-person/compound responses, Cicero example mismatch, Tain choice and two caps',
                'Source flags and cross-part/image context'],
            markTotalChecks=totals,printedParts=printed,asks=asks)
(HERE/'reading.json').write_text(json.dumps(ledger,ensure_ascii=False,indent=2)+'\n')
proof=dict(at=datetime.now(timezone.utc).isoformat(),readingSha256=hashlib.sha256((HERE/'reading.json').read_bytes()).hexdigest(),readingNoteSha256=hashlib.sha256((HERE/'READING.md').read_bytes()).hexdigest(),asks=92,readerRunYet=False)
(HERE/'before-reader.json').write_text(json.dumps(proof,indent=2)+'\n');shutil.copy2(HERE/'READING.md',HERE/'READING-before-reader.md')
renders=Path.cwd()/'tmp/pdfs/classical-2010-hl';evidence=HERE/'source-images';evidence.mkdir()
for role,pages in [('paper',range(2,7)),('illustrations',range(1,7)),('scheme',scheme_renders)]:
    for page in pages:
        name=f'{role}-{page:02}.png';shutil.copy2(renders/name,evidence/name)
print(json.dumps(dict(printedParts=82,asks=92,byTopic=counts,readerRunYet=False)))

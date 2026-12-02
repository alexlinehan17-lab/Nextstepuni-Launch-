"""Encode the completed manual 2010 Ordinary reading before the ask reader runs."""
from pathlib import Path
from datetime import datetime, timezone
import hashlib
import json
import shutil

HERE = Path(__file__).resolve().parent
assert (HERE/'READING.md').exists()
assert not (HERE/'existing-reader.json').exists()
assert not (HERE/'reading.json').exists()
# Independently read paper allocations and scheme PDF start pages.
topics = {
 1:[([35,15],[3,3]),([35,15],[3,3]),([35,15],[3,4]),([50],[4])],
 2:[([25,15,10],[4,4,4]),([35,15],[5,5]),([10,30,10],[5,5,5]),([50],[5])],
 3:[([50],[6]),([35,15],[6,6]),([40,10],[7,7]),([50],[7])],
 4:[([35,15],[8,8]),([15,35],[8,8]),([25,25],[9,9]),([50],[9])],
 5:[([40,10],[10,10]),([50],[10]),([50],[10]),([35,15],[11,11])],
 6:[([10,30,10],[11]*3),([40,10],[12,12]),([15,35],[12,12]),([25,15,10],[12,12,13])],
 7:[([40,10],[13,13]),([35,15],[13,14]),([40,10],[14,14]),([10,20,10,10],[14]*4)],
 8:[([10,5,25,10],[15]*4),([10,30,10],[15]*3),([5,15,20,10],[15]*4),([10,20,10,10],[16]*4)],
 9:[([25,10,15],[16]*3),([30,20],[16,17]),([20,30],[17,17]),([35,15],[17,17])],
 10:[([30,10,10],[18]*3),([5,5,15,25],[18]*4),([5,10,25,10],[18]*4),([10,10,15,15],[18]*4)],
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


split(3,4,'whole',['lover','friend','brother'],[25,15,10],'Three fixed printed roles explicitly priced 25/15/10 in the scheme.')
split(4,1,'b',['Germanicus','Agrippina'],[None,None],'Two fixed named relationships share fifteen with 8/7 unassigned. Scheme narrative reverses paper order; do not attach unequal tariffs to either relationship.',[8,7])
split(8,1,'a',['identity','location'],[5,5],'Temple identity and location explicitly priced five each; Acropolis and Athens are alternative answers to the one location request.')
split(8,4,'b',['period','reasons'],[5,15],'Period is explicitly five and reasons fifteen (8/7); reasons remain one evidence response.')
split(10,2,'d',['variety','depth'],[15,10],'Variety and depth explicitly priced fifteen and ten respectively.')
split(10,4,'b',['chariot-figure','horseman-near-tree'],[5,5],'Two fixed positional identity requests priced five each. Paper asks chariot then horseman; scheme names Alexander then Darius. Preserve full image and positional targets.')

continuations={'T1 Q(iii)(a)':[4],'T2 Q(i)(c)':[5],'T2 Q(iv)':[6],'T5 Q(iii)':[11]}
figures={(8,1):([1],['A']),(8,2):([2],['B']),(8,3):([3],['C']),(8,4):([3],['D']),
         (10,1):([4],['E']),(10,2):([4],['F']),(10,3):([5],['G']),(10,4):([5],['H'])}
pools=[
 dict(address='T1 Q(iv)',choose=2,options=['Nicias (the Athenian general)','Brasidas (the Spartan general)','Archidamus (the Spartan king)'],marksPerChosenOption=25,pointMarksWithinOption=[13,12],note='One fifty-mark any-two pool, all three printed options retained.'),
 dict(address='T4 Q(iv)',choose=2,options=['Julia (daughter of Augustus)','Quinctilius Varus (Augustus’ general)','Marcus Agrippa'],marksPerChosenOption=25,note='One fifty-mark any-two pool, all three printed options and complete scheme criteria retained.'),
]
retained={
 'T2 Q(i)(b)':'Open reasons for one journey under generic 8/7; no fixed individually requested pair.',
 'T2 Q(iv)':'One supported greatness judgment under impression fifty, open evidence not a finite choice pool.',
 'T3 Q(i)':'At least two significant accusations under generic 25/25, one open account without a fixed printed list.',
 'T3 Q(iii)(b)':'One supported judgment under ten, not separate opinion/reason tariffs.',
 'T4 Q(ii)(a)':'Open examples of simplicity under generic 8/7; suggested categories are not fixed separate tasks.',
 'T4 Q(ii)(b)':'At least two open achievements under generic 18/17 with reasons; no fixed printed pool.',
 'T4 Q(iii)(a)':'Two open reasons under generic 13/12, one departure explanation.',
 'T5 Q(ii)':'One fifty-mark evidence account of temper, no separately priced scenes.',
 'T5 Q(iii)':'All three named men required but not necessarily at equal length; whole fifty, no per-man tariff.',
 'T6 Q(ii)(a)':'One forty-mark reunion narrative; Athena essential for full marks but no numerical cap/deduction given.',
 'T6 Q(iii)(a)':'Any two reasons under 8/7; no finite printed option pool.',
 'T6 Q(iii)(b)':'Feelings/actions and some comment required under whole thirty-five; no per-category tariff.',
 'T6 Q(iv)(b)':'Moving details under generic 8/7, one evidence response.',
 'T7 Q(i)(a)':'General knowledge of all three poems sufficient without attributing advice individually; whole forty, no per-poem tariff.',
 'T7 Q(ii)(a)':'One personality discussion supported by named poems; direct attribution unnecessary, whole thirty-five.',
 'T7 Q(iii)(a)':'Open changes under generic 14/13/13, one account; no fixed printed selection.',
 'T7 Q(iii)(b)':'One suggestion of saviour identity, ten; scheme alternatives not separate tasks.',
 'T8 Q(i)(c)':'Four open architectural features under 7/6/6/6, one description.',
 'T8 Q(ii)(b)':'Three open typical features under generic tens, not three fixed asks.',
 'T8 Q(iii)(b)':'One high/low relief comparison under fifteen; photograph expressly unnecessary.',
 'T8 Q(iii)(c)':'Any two supported visual points under generic tens, one movement analysis.',
 'T9 Q(ii)(a)':'One summary of Cephalus on old age, generic 15/15 does not identify two fixed asks.',
 'T9 Q(iii)(b)':'Wealth and poverty both addressed under one thirty, no per-condition tariff.',
 'T10 Q(i)(a)':'Whole theatre description with optional sketch; three generic tens and four suggested features are not four priced tasks.',
 'T10 Q(i)(c)':'Two open differences in design or function, one ten; no fixed selection or per-category tariff.',
 'T10 Q(iii)(c)':'Three open differences under generic 9/8/8, one comparison.',
 'T10 Q(iii)(d)':'Open brief entertainment account with generic 5/5; two scheme examples are not fixed separately requested tasks.',
 'T10 Q(iv)(c)':'One process account, base preparation and tesserae laying unpriced components of fifteen.',
 'T10 Q(iv)(d)':'Both tumult and terror required in one supported judgment, no allocation of the fifteen between them.',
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
assert len(printed)==94 and len(asks)==len({a['address'] for a in asks})==101
assert list(counts.values())==[7,9,8,8,6,10,10,17,9,17]
assert len(boundaries)==6 and sum(b['delta'] for b in boundaries)==7 and len(shared)==1
issues=[]
for addr,page,note in [
 ('T2 Q(ii)(b)',5,'Seer persuasion and king above right/wrong attribution needs primary-text verification; no silent change.'),
 ('T3 Q(iii)(a)',7,'Tullia marriage/children counterfactual needs comparison with Sulpicius letter and prescribed extract.'),
 ('T4 Q(i)(b)',8,'Germanicus recall and years of little success are scheme interpretations; retain source attribution and verify context.'),
 ('T9 Q(i)(a)',16,'Class movement is broad wording; verified Higher note distinguishes childhood class assignment from free adult occupational mobility.')]:
    issues.append(dict(address=addr,schemePage=page,note=note))
sparse=[]
for addr,page,note in [
 ('T7 Q(iv)(b)',14,'Clear narrative criterion only, no actual Menenius fable.'),
 ('T8 Q(iii)(b)',15,'Clear comparison criterion and photo-not-needed instruction, but no actual high/low relief explanation.'),
 ('T10 Q(i)(c)',18,'Any two differences in design or function, but no actual differences.'),
 ('T10 Q(iii)(c)',18,'Three significant differences and 9/8/8 only, no actual differences.'),
 ('T10 Q(iv)(c)',18,'Base preparation and tesserae laying required but no worked process; distinguish sparse criteria from no answer.')]:
    sparse.append(dict(address=addr,schemePage=page,note=note,status='Current official archive/version check required under R4 before any missing-answer label; no invented model answer.'))
partial=[dict(address='T8 Q(ii)(a)',schemePage=15,marks=7,condition='Archaic or Late Archaic rather than Middle Archaic for ten'),
         dict(address='T8 Q(iv)(a)',schemePage=16,marks=7,condition='Nike rather than Nike of Samothrace for ten'),
         dict(address='T10 Q(iv)(a)',schemePage=18,marks=8,condition='Gaugamela rather than Issus for ten')]
scheme_renders=[4,7,8,9,10,12,13,14,15,16,18]
ledger=dict(sitting='2010-ol',readAt=datetime.now(timezone.utc).isoformat(),
            method='Independent visual paper reading and full scheme-text cross-check, saved before existing-reader output',
            paperStructure='Ten topics, four fifty-mark questions each; answer two questions from each of four topics across three groups for 400 candidate marks, 2000 offered marks.',
            printedPartsCount=94,asksCounted=101,newCardsAuthored=0,
            questionPagesInspected=list(range(1,9)),paperXPagesInspected=list(range(1,9)),schemePagesInspected=list(range(1,20)),
            individualQuestionRendersInspected=list(range(1,7)),individualIllustrationRendersInspected=list(range(1,6)),individualWrittenSchemeRendersInspected=scheme_renders,
            inspectionNote='Complete source texts and all overviews read; all question and illustrated pages individually inspected. Paper7–8 and X6–8 blank notices; scheme2 blank, scheme19 blue back cover. No appendix. First reading only.',
            sharedMarkingGroups=shared,responseBoundaries=boundaries,printedMarkConflicts=[],sourceConflicts=issues,sourceGuidanceGaps=sparse,
            sourceCaps=[],sourceRequirementsWithoutNumericalCaps=[dict(address='T6 Q(ii)(a)',schemePage=12,condition='Athena part essential for full marks; no numerical cap/deduction supplied')],
            sourcePartialCredits=partial,selectionPools=pools,
            globalRubric='Answers may contain valid points other than those listed.',
            independentReviewRequired=['All six boundaries, especially unassigned relationships and positional figure identities',
                'Both any-two pools, unsplit named-poem/three-men responses and open entertainment examples',
                'Three partial-credit routes, Athena requirement without numerical cap and five guidance gaps',
                'Source flags and cross-part/image context'],
            markTotalChecks=totals,printedParts=printed,asks=asks)
(HERE/'reading.json').write_text(json.dumps(ledger,ensure_ascii=False,indent=2)+'\n')
proof=dict(at=datetime.now(timezone.utc).isoformat(),readingSha256=hashlib.sha256((HERE/'reading.json').read_bytes()).hexdigest(),readingNoteSha256=hashlib.sha256((HERE/'READING.md').read_bytes()).hexdigest(),asks=101,readerRunYet=False)
(HERE/'before-reader.json').write_text(json.dumps(proof,indent=2)+'\n');shutil.copy2(HERE/'READING.md',HERE/'READING-before-reader.md')
renders=Path.cwd()/'tmp/pdfs/classical-2010-ol';evidence=HERE/'source-images';evidence.mkdir()
for role,pages in [('paper',range(1,7)),('illustrations',range(1,6)),('scheme',scheme_renders)]:
    for page in pages:
        name=f'{role}-{page:02}.png';shutil.copy2(renders/name,evidence/name)
print(json.dumps(dict(printedParts=94,asks=101,byTopic=counts,readerRunYet=False)))

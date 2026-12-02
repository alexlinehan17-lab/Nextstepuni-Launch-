"""Encode the completed manual 2014 Higher reading before the ask reader runs."""
from pathlib import Path
from datetime import datetime, timezone
import hashlib
import json
import shutil

HERE = Path(__file__).resolve().parent
assert (HERE/'READING.md').exists()
assert not (HERE/'existing-reader.json').exists()
assert not (HERE/'reading.json').exists()
# Manual printed marks and scheme PDF start pages, not reader output.
topics = {
 1:[([30,20],[4,4]),([40,10],[4,4]),([10,10,30],[5]*3),([35,15],[5,5])],
 2:[([35,15],[6,6]),([15,25,10],[7]*3),([30,20],[7,7]),([50],[8])],
 3:[([35,15],[8,8]),([40,10],[9,9]),([35,15],[9,10]),([40,10],[10,10])],
 4:[([40,10],[10,11]),([50],[11]),([40,10],[11,12]),([40,10],[12,13])],
 5:[([50],[13]),([30,20],[13,14]),([40,10],[14,14]),([35,15],[15,15])],
 6:[([40,10],[16,16]),([35,15],[16,17]),([50],[17]),([35,15],[18,18])],
 7:[([35,15],[18,19]),([50],[19]),([35,15],[19,20]),([25,25],[20,20])],
 8:[([10,10,5,25],[21]*4),([5,10,10,25],[22]*4),([10,5,10,25],[22]*4),([10,5,35],[23]*3)],
 9:[([25,25],[23,24]),([30,20],[24,24]),([15,35],[25,25]),([35,15],[25,26])],
 10:[([15,20,15],[26]*3),([5,30,15],[27]*3),([5,5,10,30],[27,27,27,28]),([5,15,25,5],[28]*4)],
}
paper_pages = {1:2,2:2,3:3,4:3,5:4,6:4,7:5,8:5,9:6,10:6}
romans = ['i','ii','iii','iv']
printed, asks, totals, boundaries = [], [], [], []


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


def split(topic, question, part, suffixes, marks, reason):
    original = address(topic,question,part)
    i = next(i for i,a in enumerate(asks) if a['address']==original)
    old = asks[i]
    assert len(suffixes)==len(marks) and sum(marks)==old['marks']
    rows = [dict(old,address=address(topic,question,part+'-'+s),part=part+'-'+s,
                 marks=m,allocationInterpretation=reason) for s,m in zip(suffixes,marks)]
    boundaries.append(dict(address=original,delta=len(rows)-1,paperPage=old['paperPage'],
                           schemePage=old['schemePage'],reason=reason))
    asks[i:i+1]=rows


split(1,1,'b',['Athens','Sparta'],[10,10],'Scheme explicitly requires one reason from each side, ten each, for the two named sides resuming war. Contrast generic three reasons in part a.')
split(8,1,'a',['identity','use'],[5,5],'Vase type and purpose separately requested with two five-mark awards.')
split(8,3,'a',['D','E'],[5,5],'Period of each of the two fixed metopes, five each.')
split(8,3,'c',['D','E'],[5,5],'Event in each of the two fixed metopes, five each. The figures within each event are not further priced tasks.')
split(8,4,'a',['identity','sculptor'],[5,5],'Statue identity and sculptor separately requested, five each.')
split(9,1,'a',['wealth','poverty'],[13,12],'Scheme explicitly assigns Wealth effect thirteen and Poverty effect twelve. Preserve the combined twenty-mark cap if the potter is absent; do not invent its allocation across the split.')
split(10,1,'a',['c','d','e','g','h'],[3]*5,'Five fixed labeled plan features, three marks each.')
split(10,1,'c',['description','purpose'],[10,5],'Description ten and original purpose five are separately named in the scheme.')

continuations = {'T2 Q(iii)(b)':[8], 'T3 Q(i)(b)':[9], 'T4 Q(i)(a)':[11],
                 'T4 Q(iii)(a)':[12], 'T5 Q(iii)(b)':[15], 'T6 Q(ii)(a)':[17],
                 'T6 Q(iii)':[18], 'T7 Q(i)(a)':[19], 'T7 Q(iii)(a)':[20],
                 'T7 Q(iv)(b)':[21], 'T8 Q(iii)(d)':[23], 'T9 Q(i)(a)':[24],
                 'T9 Q(ii)(b)':[25]}
figures = {(8,1):([1],['A']), (8,2):([2],['B','C']), (8,3):([3],['D','E']),
           (8,4):([4],['F']), (10,1):([4],['G']), (10,2):([5],['H']),
           (10,3):([5],['I']), (10,4):([6],['J'])}
retained = {
 'T1 Q(i)(a)':'Three generic reasons, ten each, but no named allocation to each side; retain one thirty-mark response.',
 'T8 Q(i)(b)':'Two identities plus activity, but only unlabeled 5/5 awards. Mapping ambiguous: retain whole ten for independent review, with no invented assignment.',
 'T8 Q(ii)(b)':'One materials-identification question with two five-mark answer slots, no separately named structural components; retain whole ten.',
 'T8 Q(iii)(b)':'Both metopes share one location answer and one five-mark award.',
 'T8 Q(iii)(d)':'One comparative development response under three generic points 9/8/8.',
 'T9 Q(ii)(a)':'One coherent simile description, three generic ten-mark points.',
 'T9 Q(ii)(b)':'One meaning explanation, two generic ten-mark elements.',
 'T9 Q(iv)(a)':'Training stages are one programme account under generic 12/12/11, not five priced tasks.'
}
for row in asks:
    original=address(row['topic'],row['question'],row['sourcePart'])
    if original in continuations:
        row['schemeContinuationPages']=continuations[original]
    if (row['topic'],row['question']) in figures:
        row['paperXPages'],row['paperXFigures']=figures[(row['topic'],row['question'])]
    if original in retained:
        row['boundaryNote']=retained[original]
    if original=='T6 Q(iii)':
        row['choiceNote']='One Táin comparison with Odyssey OR Aeneid, same topic and global fifty-mark grid; retain both choices on one card.'
    if original=='T10 Q(iv)(d)':
        row['choiceNote']='One open example, no finite list printed. Scheme alternatives are guidance, not a printed any-N pool.'
    if original=='T9 Q(i)(a)':
        row['linkedCondition']='Original combined twenty-five-mark answer capped at twenty if potter absent. Five-mark reduction has no stated per-side allocation.'
counts={t:sum(a['topic']==t for a in asks) for t in range(1,11)}
assert len(printed)==90 and len(asks)==len({a['address'] for a in asks})==101
assert list(counts.values())==[10,8,8,7,7,7,7,19,9,19]
assert len(boundaries)==8 and sum(b['delta'] for b in boundaries)==11
issues = [
 dict(address='T1 Q(iv)(a)',schemePage=5,paperPage=2,note='Three points 10/10/10 total thirty beside final thirty-five; paper also thirty-five. Preserve component mismatch.'),
 dict(address='T1 Q(iv)(b)',schemePage=5,paperPage=2,note='Two reasons 10/10 total twenty beside final fifteen; paper also fifteen. Preserve component mismatch.'),
 dict(address='T7 Q(i)(b)',schemePage=19,paperPage=5,note='Visibly printed Two points. (87.) beside fifteen; do not silently insert a comma or treat as eighty-seven marks.'),
 dict(address='T4 Q(ii)',schemePage=11,paperPage=3,note='Paper specifies Suetonius; scheme repeatedly names Tacitus. Preserve source-attribution mismatch.'),
 dict(address='T2 Q(iii)',schemePage=7,paperPage=2,note='Coronation location and lifetime horned-coin attribution require primary-source verification; not corrected here.'),
 dict(address='T4 Q(i)(a)',schemePage=10,paperPage=3,note='Treaty/date and proscriptions chronology, later campaign wording and account continuing beyond requested Actium endpoint require review; continuation page eleven.'),
 dict(address='T4 Q(iii)(a)',schemePage=12,paperPage=3,note='Verginius imperial-claim account needs primary-source verification.'),
 dict(address='T4 Q(iv)',schemePage=12,paperPage=3,note='Julia/Antony family relationships and Scribonia first-wife wording on page thirteen need primary-source verification.'),
 dict(address='T6 Q(iii)',schemePage=17,paperPage=4,note='Categorical warfare/chariot claims and only-three-allies wording require primary-text review; do not silently replace.'),
 dict(address='T6 Q(iv)(a)',schemePage=18,paperPage=4,note='First person in Ithaca to meet returned Odysseus wording needs review against the Athena encounter and intended human-retainer context.'),
 dict(address='T8 Q(i)(b)',schemePage=21,paperPage=5,note='Unlabeled 5/5 for two names plus action; chess wording also requires historical verification.'),
 dict(address='T9 Q(iii)',schemePage=25,paperPage=6,note='Visit numbering, enslavement location, repeated Dionysus/Dionysius spelling and final capture/death attribution need primary-text review.'),
 dict(address='T10 Q(i)',schemePage=26,paperPage=6,note='Independently verify all five plan labels and broad historical claims; source image and scheme are preserved.'),
]
caps = [dict(address='T2 Q(iii)(a)',schemePage=7,maximum=20,condition='Siwah only'),
        dict(address='T6 Q(i)(a)',schemePage=16,condition='At least one latter-part relationship aspect for full marks; no numerical cap printed'),
        dict(address='T7 Q(iii)(a)',schemePage=20,maximum=24,condition='No treatment of collapsing centre'),
        dict(address='T9 Q(i)(a)',schemePage=24,maximum=20,originalMarks=25,condition='No mention of potter; combined condition, no per-side reduction allocation'),
        dict(address='T10 Q(iv)(c)',schemePage=28,maximum=20,condition='No focus on four brightly coloured Trojans')]
scheme_renders=[4,5,11,17,19,21,22,23,24,25,26,28,29]
ledger=dict(sitting='2014-hl',readAt=datetime.now(timezone.utc).isoformat(),
            method='Independent visual paper reading and full scheme-text cross-check, saved before existing-reader output',
            paperStructure='Ten topics, four fifty-mark questions each; six questions from four topics across three groups for 300 candidate marks, 2000 offered marks.',
            printedPartsCount=90,asksCounted=101,newCardsAuthored=0,
            questionPagesInspected=list(range(1,9)),paperXPagesInspected=list(range(1,9)),schemePagesInspected=list(range(1,33)),
            individualQuestionRendersInspected=list(range(2,7)),individualIllustrationRendersInspected=list(range(1,7)),
            individualWrittenSchemeRendersInspected=scheme_renders,
            inspectionNote='Complete source texts and overview images read. All question-bearing and illustrated pages individually inspected. Paper/Paper X 7–8 blank; scheme 30–31 blank, 32 back cover. First reading only.',
            sharedMarkingGroups=[],responseBoundaries=boundaries,printedMarkConflicts=[],sourceConflicts=issues,
            sourceCaps=caps,globalRubric=dict(schemePage=29,weights=[40,40,20],marks=[20,20,10],
                literalBandRows={'20':['20–17','14','11','8','7–0'],'10':['10–9','7','6','4','3–0']},note='Literal printed values retained, no invented intermediate ranges.'),
            independentReviewRequired=['All eight boundaries and retained compounds, particularly T8 figure/activity allocation and materials response',
                'Named wealth/poverty 13/12 and original combined cap, preserving no invented reduction assignment',
                'Whole comparisons, multi-poem answers, narrative and training-stage responses under generic grids',
                'Táin either-epic choice kept one, open examples and overall examination selection classified',
                'All caps, actual appendix, source arithmetic, attribution and historical flags, figure mappings and cross-part context'],
            markTotalChecks=totals,printedParts=printed,asks=asks)
(HERE/'reading.json').write_text(json.dumps(ledger,ensure_ascii=False,indent=2)+'\n')
proof=dict(at=datetime.now(timezone.utc).isoformat(),readingSha256=hashlib.sha256((HERE/'reading.json').read_bytes()).hexdigest(),
           readingNoteSha256=hashlib.sha256((HERE/'READING.md').read_bytes()).hexdigest(),asks=101,readerRunYet=False)
(HERE/'before-reader.json').write_text(json.dumps(proof,indent=2)+'\n')
shutil.copy2(HERE/'READING.md',HERE/'READING-before-reader.md')
renders=Path.cwd()/'tmp/pdfs/classical-2014-hl'; evidence=HERE/'source-images'; evidence.mkdir()
for role,pages in [('paper',range(2,7)),('illustrations',range(1,7)),('scheme',scheme_renders)]:
    for page in pages:
        name=f'{role}-{page:02}.png';shutil.copy2(renders/name,evidence/name)
print(json.dumps(dict(printedParts=90,asks=101,byTopic=counts,readerRunYet=False)))

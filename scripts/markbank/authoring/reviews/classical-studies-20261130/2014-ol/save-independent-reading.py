"""Encode the completed manual 2014 Ordinary reading before the ask reader runs."""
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
 1:[([40,10],[4,4]),([50],[4]),([40,10],[4,5]),([40,10],[5,5])],
 2:[([30,20],[5,6]),([35,15],[6,6]),([50],[6]),([40,10],[7,7])],
 3:[([15,35],[8,8]),([35,15],[8,9]),([40,10],[9,9]),([50],[9])],
 4:[([30,20],[9,10]),([25,25],[10,10]),([30,20],[10,10]),([40,10],[11,11])],
 5:[([15,35],[11,11]),([15,15,20],[12]*3),([15,15,20],[12]*3),([25,15,10],[13]*3)],
 6:[([40,10],[13,13]),([20,15,15],[14]*3),([35,15],[14,14]),([20,15,15],[14,15,15])],
 7:[([35,15],[15,15]),([40,10],[16,16]),([40,10],[16,16]),([40,10],[16,17])],
 8:[([10,10,10,20],[17]*4),([10,10,10,20],[17,17,17,18]),([15,10,10,15],[18]*4),([20,10,20],[18,18,19])],
 9:[([35,15],[19,19]),([30,20],[19,19]),([30,10,10],[20]*3),([30,20],[20,20])],
 10:[([10,15,10,15],[21]*4),([5,10,20,15],[21]*4),([15,20,15],[22]*3),([20,30],[22,22])],
}
paper_pages = {1:2,2:2,3:3,4:3,5:4,6:4,7:5,8:5,9:6,10:6}
romans = ['i','ii','iii','iv']
printed, asks, totals, boundaries, groups = [], [], [], [], []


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
            if (topic,question) in [(1,2),(2,3)]:
                row['printedMarkLabels']=[25,25]
            printed.append(row)
            asks.append(dict(row,part=part))


def split(topic, question, part, suffixes, marks, reason, unassigned_points=None):
    original = address(topic,question,part)
    i = next(i for i,a in enumerate(asks) if a['address']==original)
    old = asks[i]
    assert len(suffixes)==len(marks)
    rows = [dict(old,address=address(topic,question,part+'-'+s),part=part+'-'+s,
                 marks=m,allocationInterpretation=reason) for s,m in zip(suffixes,marks)]
    if None in marks:
        assigned=sum(m for m in marks if m is not None)
        assert assigned+sum(unassigned_points or [])==old['marks']
        group=dict(id=original,topic=topic,question=question,paperPage=old['paperPage'],
                   schemePage=old['schemePage'],totalMarks=old['marks'],addresses=[x['address'] for x in rows],
                   reason=reason,independentBoundaryReviewRequired=True)
        if unassigned_points is not None:
            group['unassignedPointMarks']=unassigned_points
        else:
            group['missingAllocationAddresses']=[x['address'] for x in rows if x['marks'] is None]
        groups.append(group)
        for row in rows:
            row['sharedMarkingGroup']=original
    else:
        assert sum(marks)==old['marks']
    boundaries.append(dict(address=original,delta=len(rows)-1,paperPage=old['paperPage'],
                           schemePage=old['schemePage'],reason=reason))
    asks[i:i+1]=rows


split(8,3,'d',['poses','drapery'],[None,None],
      'Two separately requested treatments, poses and drapery, share fifteen with two point values 8/7. No unequal price is assigned by name; independent boundary/mapping review required.',[8,7])
split(8,4,'a',['scene','identity'],[10,10],
      'Scene explanation and central figure identification are separately requested, with two ten-mark awards. Preserve full image and source explanation.')
split(9,3,'a',['wisdom','courage','self-discipline','justice'],[10,10,10,None],
      'Paper stem names four qualities; scheme gives three ten-mark treatments for wisdom, courage and self-discipline only. Justice location remains an unallocated request under the original shared thirty. Never invent zero or a fourth ten, or merge the separate definition in part b.')
split(10,2,'b',['chariot','horse-rider'],[5,5],
      'Two fixed pictured figures, five marks each. Source names are listed without positional mapping, so verify their correspondence rather than copying list order.')
split(10,4,'a',['a','b','c','d','j'],[4]*5,
      'Five fixed plan features, four marks each; repeated c labels represent one requested feature type.')

continuations = {'T2 Q(i)(a)':[6], 'T2 Q(iii)':[7]}
figures = {(8,1):([1],['A','B']), (8,2):([1],['C']), (8,3):([2],['D']), (8,4):([2],['E']),
           (10,1):([3],['F','G']), (10,2):([4],['H']), (10,3):([4],['I','J']), (10,4):([5],['K'])}
choices=[dict(address='T1 Q(ii)',take=2,options=['Alcibiades','Brasidas','Nicias'],slotMarks=[25,25],
              perSlotPointMarks=[13,12],paperPage=2,schemePages=[4],schemeOptions=['Alcibiades','Cleon','Agis'],
              sourceConflict='Two printed options lack matching guidance; do not rename printed options or relabel other biographies.'),
         dict(address='T2 Q(iii)',take=2,options=['Philip','Hephaestion','Darius'],slotMarks=[25,25],
              perSlotPointMarks=[13,12],paperPage=2,schemePages=[6,7])]
retained = {
 'T2 Q(i)(b)':'City/inhabitants aftermath is one connected explanation under generic 10/10 points, no separately named allocations.',
 'T3 Q(iv)':'Open selection of relevant poems, three treatments 17/17/16; no finite list printed, keep one fifty-mark task.',
 'T5 Q(ii)(c)':'One supported attitude under one developed twenty-mark point.',
 'T5 Q(iii)(b)':'One well-explained reason for shared reaction, fifteen; not separate prices for Oedipus and Jocasta.',
 'T5 Q(iv)(a)':'Four named victims but scheme says account of both deaths with unnamed 13/12. Keep whole twenty-five pending independent boundary review; no victim or episode allocation invented.',
 'T6 Q(ii)(a)':'One relationship response under two generic points, not one card per person.',
 'T6 Q(iii)(a)':'One coherent courage/loyalty account under generic 12/12/11.',
 'T6 Q(iv)(a)':'One connected love narrative under generic 10/10.',
 'T7 Q(i)(a)':'One unhappy/jealous assessment with three supported generic reasons.',
 'T8 Q(i)(d)':'Temple and decoration form one description under three generic 7/7/6 points.',
 'T10 Q(i)(a)':'Several materials under one undivided ten; no per-material marks.',
 'T10 Q(ii)(c)':'One artistic-effect discussion of drama/emotion under generic 10/10 points.',
 'T10 Q(ii)(d)':'One production description marked by impression fifteen; no equal stages invented.'
}
for row in asks:
    original=address(row['topic'],row['question'],row['sourcePart'])
    if original in continuations:
        row['schemeContinuationPages']=continuations[original]
    if (row['topic'],row['question']) in figures:
        row['paperXPages'],row['paperXFigures']=figures[(row['topic'],row['question'])]
    if original in retained:
        row['boundaryNote']=retained[original]
    for choice in choices:
        if original==choice['address']:
            row['choice']=choice
    if original=='T2 Q(ii)(a)':
        row['choiceNote']='One open chosen episode, Impression 35. Cleitus example does not restrict the printed choice.'
    if original in ['T7 Q(ii)(b)','T8 Q(ii)(a)']:
        row['choiceNote']='Scheme accepts alternative answers; this is not a printed finite selection pool or extra card.'
counts={t:sum(a['topic']==t for a in asks) for t in range(1,11)}
assert len(printed)==95 and len(asks)==len({a['address'] for a in asks})==105
assert list(counts.values())==[7,7,7,8,11,10,8,17,12,18]
assert len(boundaries)==5 and sum(b['delta'] for b in boundaries)==10 and len(groups)==2
issues=[
 dict(address='T1 Q(ii)',paperPage=2,schemePage=4,note='Paper choices Alcibiades/Brasidas/Nicias conflict with scheme biographies Alcibiades/Cleon/Agis. Two missing corresponding answers. Preserve complete printed pool and source conflict.'),
 dict(address='T1 Q(ii)',paperPage=2,schemePage=4,note='Categorical Alcibiades Hermae participation wording needs primary-text verification; not corrected here.'),
 dict(address='T2 Q(iv)(a)',paperPage=2,schemePage=7,note='Gaugamela left/right direction needs primary-text verification.'),
 dict(address='T5 Q(ii)',paperPage=4,schemePage=12,note='Opening Chorus/first-among-men wording needs comparison with priest/prologue attribution.'),
 dict(address='T5 Q(iii)(b)',paperPage=4,schemePage=12,note='Broken-heart reassurance explanation requires primary-text review.'),
 dict(address='T5 Q(iv)(a)',paperPage=4,schemePage=13,note='Both deaths with 13/12 is ambiguous against four named victims; no per-victim or episode mark assignment invented.'),
 dict(address='T7 Q(ii)(b)',paperPage=5,schemePage=16,note='Two saviour identifications preserved as source alternatives; historical/textual attribution not independently verified.'),
 dict(address='T8 Q(iv)(a)',paperPage=5,schemePage=18,note='Laocoon punishment attribution to Poseidon and Athene requires source review.'),
 dict(address='T9 Q(i)(a)',paperPage=6,schemePage=19,note='Scheme supplies meaning/commentary rather than a full narrative of the Powerful Animal simile; review scope against primary text.'),
 dict(address='T9 Q(ii)(b)',paperPage=6,schemePage=19,note='Wealth guidance focuses on character and relative poverty; check coverage of requested benefits against Cephalus text.'),
 dict(address='T9 Q(iii)(a)',paperPage=6,schemePage=20,note='Four qualities in stem, three ten-mark answers in scheme; justice location unallocated/unanswered in a. Separate justice definition b remains ten, not transferred.'),
 dict(address='T9 Q(iv)',paperPage=6,schemePage=20,note='Painting analogy as reality answer and broad class/family claims require primary-text scope review.'),
 dict(address='T10 Q(ii)(b)',paperPage=6,schemePage=21,note='Paper positional order is chariot then rider; scheme lists Alexander then Darius without positional labels. Verify figure mapping, do not assume sequence.'),
 dict(address='T10 Q(ii)(d)',paperPage=6,schemePage=21,note='Mosaic manufacturing description requires technical source verification before any correction; source text preserved.')]
scheme_renders=[4,6,9,13,18,19,20,21,22]
ledger=dict(sitting='2014-ol',readAt=datetime.now(timezone.utc).isoformat(),
            method='Independent visual paper reading and full scheme-text cross-check, saved before existing-reader output',
            paperStructure='Ten topics, four fifty-mark questions each; six questions from four topics across three groups for 300 candidate marks, 2000 offered marks.',
            printedPartsCount=95,asksCounted=105,newCardsAuthored=0,
            questionPagesInspected=list(range(1,9)),paperXPagesInspected=list(range(1,9)),schemePagesInspected=list(range(1,25)),
            individualQuestionRendersInspected=list(range(2,7)),individualIllustrationRendersInspected=list(range(1,6)),
            individualWrittenSchemeRendersInspected=scheme_renders,
            inspectionNote='Complete source texts and overview images read; all question and illustrated pages individually inspected. Paper 7–8, Paper X 6–8 and scheme 23 blank; scheme 24 back cover. No appendix. First reading only.',
            sharedMarkingGroups=groups,responseBoundaries=boundaries,printedMarkConflicts=[],sourceConflicts=issues,
            printedChoices=choices,sourceCaps=[],
            independentReviewRequired=['All five split boundaries, both shared groups and source mappings',
                'Four-quality stem versus three priced answers; preserve justice request without assigning zero or reusing part b marks',
                'Both any-two pools, especially wrong source biographies and missing Brasidas/Nicias guidance',
                'Whole Medea account with ambiguous both-deaths wording; city aftermath, love narrative, relationship and artistic-effect responses',
                'Open Catullus poem treatments 17/17/16, open episodes/examples and alternative accepted identities',
                'Source flags, possible scope gaps, literal wording, all figures including paired views and duplicated plan c, cross-part context'],
            markTotalChecks=totals,printedParts=printed,asks=asks)
(HERE/'reading.json').write_text(json.dumps(ledger,ensure_ascii=False,indent=2)+'\n')
proof=dict(at=datetime.now(timezone.utc).isoformat(),readingSha256=hashlib.sha256((HERE/'reading.json').read_bytes()).hexdigest(),
           readingNoteSha256=hashlib.sha256((HERE/'READING.md').read_bytes()).hexdigest(),asks=105,readerRunYet=False)
(HERE/'before-reader.json').write_text(json.dumps(proof,indent=2)+'\n')
shutil.copy2(HERE/'READING.md',HERE/'READING-before-reader.md')
renders=Path.cwd()/'tmp/pdfs/classical-2014-ol'; evidence=HERE/'source-images'; evidence.mkdir()
for role,pages in [('paper',range(2,7)),('illustrations',range(1,6)),('scheme',scheme_renders)]:
    for page in pages:
        name=f'{role}-{page:02}.png';shutil.copy2(renders/name,evidence/name)
print(json.dumps(dict(printedParts=95,asks=105,byTopic=counts,readerRunYet=False)))

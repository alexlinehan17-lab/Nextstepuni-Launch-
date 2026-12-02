"""Encode the completed manual 2013 Higher reading before the ask reader runs."""
from pathlib import Path
from datetime import datetime, timezone
import hashlib
import json
import shutil

HERE = Path(__file__).resolve().parent
assert (HERE/'READING.md').exists()
assert not (HERE/'existing-reader.json').exists()
assert not (HERE/'reading.json').exists()
# Independently read printed mark vectors and scheme PDF start pages.
topics = {
 1:[([15,25,10],[3,3,4]),([50],[4]),([20,20,10],[5,6,6]),([40,10],[6,7])],
 2:[([20,15,15],[8]*3),([35,15],[8,9]),([10,25,15],[9]*3),([20,30],[10]*2)],
 3:[([25,25],[10]*2),([50],[11]),([35,15],[11]*2),([35,15],[11]*2)],
 4:[([15,35],[12]*2),([50],[12]),([15,35],[12,13]),([30,20],[13]*2)],
 5:[([50],[14]),([50],[14]),([50],[15]),([10,25,15],[15,15,16])],
 6:[([50],[16]),([50],[16]),([50],[17]),([50],[17])],
 7:[([35,15],[17,18]),([50],[18]),([50],[18]),([30,10,10],[19]*3)],
 8:[([5,10,10,25],[19]*4),([10,30,10],[20]*3),([10,5,20,15],[20]*4),([5,10,5,30],[21]*4)],
 9:[([30,20],[21]*2),([20,15,15],[22]*3),([30,20],[22]*2),([40,10],[23]*2)],
 10:[([15,15,10,10],[24]*4),([30,10,10],[24,24,25]),([20,30],[25]*2),([15,10,25],[25,25,26])],
}
paper_pages = {1:2,2:2,3:3,4:3,5:4,6:4,7:5,8:5,9:6,10:6}
romans = ['i','ii','iii','iv']
printed, asks, totals, boundaries, shared = [], [], [], [], []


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


def split(topic, question, part, suffixes, marks, reason, unassigned=None):
    original = address(topic,question,part)
    i = next(i for i,a in enumerate(asks) if a['address']==original)
    old = asks[i]
    assert len(suffixes)==len(marks)
    rows = [dict(old,address=address(topic,question,part+'-'+s),part=part+'-'+s,
                 marks=m,allocationInterpretation=reason) for s,m in zip(suffixes,marks)]
    if unassigned is None:
        assert sum(marks)==old['marks']
    else:
        assert all(m is None for m in marks) and sum(unassigned)==old['marks']
        group_id=f't{topic}-q{question}-{part}'
        for row in rows:
            row['sharedMarkingGroup']=group_id
        shared.append(dict(id=group_id,topic=topic,question=question,totalMarks=old['marks'],
                           addresses=[r['address'] for r in rows],unassignedPointMarks=unassigned,
                           reason=reason))
    boundaries.append(dict(address=original,delta=len(rows)-1,paperPage=old['paperPage'],
                           schemePage=old['schemePage'],reason=reason))
    asks[i:i+1]=rows


split(1,4,'a',['Nicias','Alcibiades'],[20,20],'Separate supported character assessments with explicitly named twenty-mark totals.')
split(2,3,'b',['Philip','Alexander'],[None,None],'Two parts of speech expressly required at 10+15; no named assignment of the unequal values. Retain shared twenty-five pending independent boundary/mapping review.',[10,15])
split(3,2,'whole',['love','friendship','family'],[None]*3,'Three named treatments with scheme answer labels a/b/c and 17/17/16; do not assign sixteen by order.',[17,17,16])
split(3,4,'a',['monarchy','oligarchy','democracy'],[None]*3,'Criticism of each of three fixed government forms with 12/12/11; do not assign eleven by order.',[12,12,11])
split(5,1,'whole',['funny','serious'],[30,20],'Scheme explicitly assigns funny thirty and serious twenty, two supporting points each; preserve permission for uneven emphasis.')
split(7,2,'whole',['Journey-to-Brundisium','Bore','Town-Mouse-and-Country-Mouse'],[None]*3,'Three fixed compulsory pieces, two examples on each, 17/17/16 without named assignment. Shared fifty and unequal emphasis retained.',[17,17,16])
split(8,2,'a',['identity','location'],[5,5],'Building identity and Athens location explicitly five each.')
split(8,3,'c',['composition','perspective'],[10,10],'Two requested treatments and two ten-mark points; independently review boundary interpretation.')
split(9,1,'a',['Sea-Captain','Large-and-Powerful-Animal'],[15,15],'Two fixed simile accounts at fifteen each. Source role/scope flags retained.')
split(10,1,'a',['aa','d','e','f','g'],[3]*5,'Five fixed plan features three each; repeated a/d spatial markers do not add asks.')

continuations = {'T1 Q(i)(b)':[4], 'T1 Q(ii)':[5], 'T1 Q(iii)(a)':[6],
                 'T1 Q(iv)(a)':[7], 'T2 Q(ii)(a)':[9], 'T4 Q(iii)(a)':[13],
                 'T4 Q(iv)(b)':[14], 'T7 Q(i)(a)':[18], 'T10 Q(iv)(b)':[26]}
figures = {(8,1):([1],['A']), (8,2):([2],['B']), (8,3):([2],['C']),
           (8,4):([3],['D']), (10,1):([4],['E']), (10,2):([4],['F','G']),
           (10,3):([5],['H','I']), (10,4):([6],['J'])}
retained = {
 'T2 Q(i)(b)':'Leniency/ruthlessness are covered by impression fifteen, not separate priced tasks.',
 'T2 Q(ii)(b)':'During/after conduct supported judgment uses three generic fives.',
 'T2 Q(iv)(b)':'Joint judgment of both authors, four points 8/8/7/7 and examples from each, no named author prices.',
 'T3 Q(iv)(b)':'Preferred government and justification remain one supported fifteen-mark answer.',
 'T7 Q(i)(a)':'Horror/bleakness whole under three generic points, with max thirty without bleakness.',
 'T7 Q(iii)':'One comparison, four generic points with 3+1 comparison/contrast requirement; no separate printed response to detach.',
 'T8 Q(ii)(b)':'Three open aspects of design/decoration, not named prices for each.',
 'T8 Q(ii)(c)':'Any two materials five each, no fixed requested component list.',
 'T8 Q(iii)(a)':'One scene account ten, goddess four is partial credit not another task.',
 'T10 Q(i)(c)':'Open housing types account with two generic five-mark points.',
 'T10 Q(ii)(a)':'One comparative response at 15+15; not separately requested descriptions. Independent boundary review required.',
 'T10 Q(ii)(b)':'Coherent heating-system explanation ten; term hypocaust three is partial credit, not a separately asked definition.',
 'T10 Q(iii)(a)':'One stylistic comparison, two generic tens.',
 'T10 Q(iii)(b)':'Open portrait examples three generic tens, not fixed printed choices.',
 'T10 Q(iv)(c)':'Action/drama one artistic-effect response under three generic points.'
}
for row in asks:
    original=address(row['topic'],row['question'],row['sourcePart'])
    if original in continuations:
        row['schemeContinuationPages']=continuations[original]
    if (row['topic'],row['question']) in figures:
        row['paperXPages'],row['paperXFigures']=figures[(row['topic'],row['question'])]
    if original in retained:
        row['boundaryNote']=retained[original]
    if row['topic']==6:
        row['boundaryNote']='One supported epic essay under generic point grid; no separately priced characters, epics, episodes or qualities.'
    if row['topic']==5 and row['question']==4:
        row['sourceNumberingNote']='Paper omits (iv); scheme explicitly supplies (iv). Logical question address preserved without changing source.'
counts={t:sum(a['topic']==t for a in asks) for t in range(1,11)}
assert len(printed)==86 and len(asks)==len({a['address'] for a in asks})==102
assert list(counts.values())==[10,11,11,7,7,4,9,17,10,16]
assert len(boundaries)==10 and sum(b['delta'] for b in boundaries)==16 and len(shared)==4
issues=[]
for addr,page,note in [
 ('T5 Q(iv)',15,'Paper page four omits numeral iv; scheme labels it explicitly. Logical addressing must not merge these parts with Medea.'),
 ('T1 Q(iv)(a)',7,'Alcibiades/Spartan alliance wording needs primary-text verification.'),
 ('T2 Q(i)(a)',8,'News of Philip death during northern campaign needs chronology verification.'),
 ('T2 Q(ii)(a)',9,'Issus wing directions need primary-text verification.'),
 ('T4 Q(iii)(a)',13,'Accession payment of 1500 sesterces needs primary-text verification.'),
 ('T5 Q(iii)',15,'Chorus described as women of Thebes needs primary-text verification.'),
 ('T5 Q(iv)(c)',16,'Physical violence against Tiresias needs primary-text verification.'),
 ('T6 Q(iii)',17,'Hanging-maids fish simile needs primary-text verification.'),
 ('T9 Q(i)(a)',21,'Captain/navigator roles and abbreviated animal account need primary-text scope review.'),
 ('T9 Q(iii)(a)',22,'First Syracuse visit explained by young ruler and Dion invitation; visit chronology needs primary-text verification.'),
 ('T9 Q(iv)(a)',23,'Harpsichord terminology requires source verification.'),
 ('T10 Q(i)',24,'Plan assignments and broad housing/history assertions need authoritative verification.'),
 ('T10 Q(iii)(b)',25,'Novelty claim for realistic portraiture needs authoritative verification.')]:
    issues.append(dict(address=addr,schemePage=page,note=note))
caps=[dict(address=a,schemePage=p,maximum=m,condition=c) for a,p,m,c in [
 ('T2 Q(i)(a)',8,17,'No mention of failure to close gates'),
 ('T2 Q(iii)(a)',9,7,'No mention of epigonoi'),
 ('T5 Q(iii)',15,40,'Treatment of Medea only'),
 ('T5 Q(iv)(b)',15,17,'No prediction'),
 ('T6 Q(iv)',17,45,'Voyage only'),
 ('T7 Q(i)(a)',17,30,'No reference to bleakness'),
 ('T10 Q(iv)(a)',25,10,'Without names')]]
scheme_renders=[6,7,8,9,11,14,15,17,18,20,21,22,24,25]
ledger=dict(sitting='2013-hl',readAt=datetime.now(timezone.utc).isoformat(),
            method='Independent visual paper reading and full scheme-text cross-check, saved before existing-reader output',
            paperStructure='Ten topics, four fifty-mark questions each; six questions from four topics across three groups for 300 candidate marks, 2000 offered marks.',
            printedPartsCount=86,asksCounted=102,newCardsAuthored=0,
            questionPagesInspected=list(range(1,9)),paperXPagesInspected=list(range(1,9)),schemePagesInspected=list(range(1,29)),
            individualQuestionRendersInspected=list(range(1,7)),individualIllustrationRendersInspected=list(range(1,7)),
            individualWrittenSchemeRendersInspected=scheme_renders,
            inspectionNote='Complete source texts and all overviews read; all question and illustration pages individually inspected. Paper/Paper X 7–8 blank; scheme 27 blank, 28 back cover. Paper X credit line omits I/J. First reading only.',
            sharedMarkingGroups=shared,responseBoundaries=boundaries,printedMarkConflicts=[],sourceConflicts=issues,
            sourceCaps=caps,globalRubric=None,
            partialCredit=[dict(address='T8 Q(iii)(a)',schemePage=20,marks=4,condition='A goddess'),
                           dict(address='T10 Q(ii)(b)',schemePage=24,marks=3,condition='Term hypocaust')],
            independentReviewRequired=['All ten boundaries and four unassigned shared groups',
                'Opis speech split, Catullus three treatments, each government form, three compulsory Horace pieces',
                'Composition/perspective split versus retained baths comparison and other joint judgments',
                'Missing paper numeral iv and scheme-confirmed logical numbering',
                'All seven caps, partial credits, historical flags, source wording, figures and cross-part context'],
            markTotalChecks=totals,printedParts=printed,asks=asks)
(HERE/'reading.json').write_text(json.dumps(ledger,ensure_ascii=False,indent=2)+'\n')
proof=dict(at=datetime.now(timezone.utc).isoformat(),readingSha256=hashlib.sha256((HERE/'reading.json').read_bytes()).hexdigest(),
           readingNoteSha256=hashlib.sha256((HERE/'READING.md').read_bytes()).hexdigest(),asks=102,readerRunYet=False)
(HERE/'before-reader.json').write_text(json.dumps(proof,indent=2)+'\n')
shutil.copy2(HERE/'READING.md',HERE/'READING-before-reader.md')
renders=Path.cwd()/'tmp/pdfs/classical-2013-hl'; evidence=HERE/'source-images'; evidence.mkdir()
for role,pages in [('paper',range(2,7)),('illustrations',range(1,7)),('scheme',scheme_renders)]:
    for page in pages:
        name=f'{role}-{page:02}.png';shutil.copy2(renders/name,evidence/name)
print(json.dumps(dict(printedParts=86,asks=102,byTopic=counts,readerRunYet=False)))

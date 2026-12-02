"""Encode the completed manual 2018 Ordinary reading before the ask reader runs."""
from pathlib import Path
from datetime import datetime, timezone
import hashlib
import json
import shutil

HERE = Path(__file__).resolve().parent
assert not (HERE / 'existing-reader.json').exists()
assert not (HERE / 'reading.json').exists()
# Manually transcribed printed marks and scheme PDF start pages.
topics = {
    1: [([30,20],[4,4]), ([40,10],[4,4]), ([10,20,20],[5,5,5]), ([50],[5])],
    2: [([10,30,10],[7,7,7]), ([50],[7]), ([25,25],[8,8]), ([25,25],[8,9])],
    3: [([25,15,10],[9,9,9]), ([35,15],[9,10]), ([25,25],[10,10]), ([25,25],[10,11])],
    4: [([15,15,20],[11,11,11]), ([35,15],[12,12]), ([50],[12]), ([25,25],[13,13])],
    5: [([5,20,25],[14,14,14]), ([15,15,20],[14,14,15]), ([30,20],[15,15]), ([35,15],[15,15])],
    6: [([30,10,10],[16,16,16]), ([10,15,15,10],[16,16,16,17]), ([30,20],[17,17]), ([15,10,25],[18,18,18])],
    7: [([30,20],[18,19]), ([35,15],[19,19]), ([30,20],[20,20]), ([20,15,15],[20,20,20])],
    8: [([5,5,30,10],[21]*4), ([5,15,10,20],[21]*4), ([10,10,15,15],[22]*4), ([15,10,15,10],[22,22,23,23])],
    9: [([15,20,15],[23]*3), ([35,15],[24,24]), ([35,15],[24,24]), ([30,20],[25,25])],
    10: [([10,15,25],[25]*3), ([5,30,15],[25,25,26]), ([20,20,10],[26]*3), ([15,10,25],[26]*3)],
}
paper_pages = {1:2,2:2,3:3,4:3,5:4,6:4,7:5,8:6,9:7,10:8}
romans = ['i','ii','iii','iv']
printed, asks, groups, totals, boundaries = [], [], [], [], []


def address(topic, question, part):
    return f'T{topic} Q({romans[question-1]})' + (f'({part})' if part != 'whole' else '')


for topic, questions in topics.items():
    for question, (marks, pages) in enumerate(questions, 1):
        assert sum(marks) == 50 and len(marks) == len(pages)
        totals.append(dict(topic=topic, question=question, expectedMarks=50, paperPage=paper_pages[topic]))
        for i, (mark, scheme_page) in enumerate(zip(marks, pages)):
            part = 'whole' if len(marks) == 1 else chr(ord('a')+i)
            row = dict(address=address(topic,question,part), topic=topic, question=question,
                       questionLabel=romans[question-1], sourcePart=part, paperPage=paper_pages[topic],
                       schemePage=scheme_page, marks=mark)
            printed.append(row)
            asks.append(dict(row,part=part))


def split(topic, question, part, suffixes, *, each=None, point_marks=None, reason):
    original = address(topic,question,part)
    i = next(i for i,a in enumerate(asks) if a['address'] == original)
    old = asks[i]
    rows = [dict(old,address=address(topic,question,part+'-'+s),part=part+'-'+s,marks=each) for s in suffixes]
    if each is None:
        assert sum(point_marks) == old['marks']
        groups.append(dict(id=original, topic=topic, question=question, paperPage=old['paperPage'],
                           schemePage=old['schemePage'], totalMarks=old['marks'],
                           addresses=[r['address'] for r in rows], unassignedPointMarks=point_marks,
                           reason=reason, independentBoundaryReviewRequired=True))
        for row in rows:
            row['sharedMarkingGroup'] = original
    else:
        assert each * len(rows) == old['marks']
        for row in rows:
            row['allocationInterpretation'] = reason
    boundaries.append(dict(address=original,delta=len(rows)-1,paperPage=old['paperPage'],schemePage=old['schemePage'],reason=reason))
    asks[i:i+1] = rows


split(1,3,'a',['identity','importance'],each=5,
      reason='Two requested facts, both answered with 5+5. First-reader mapping requires independent review.')
split(4,4,'b',['Drusus','Germanicus'],point_marks=[13,12],
      reason='Two named leaders responses to separate mutinies, with two point awards. Shared twenty-five retained; neither thirteen nor twelve is assigned to a leader. Boundary/mapping review required.')
split(7,4,'a',['crime','concealment'],each=10,
      reason='Two requested facts, both answered with 10+10. First-reader mapping requires independent review.')
split(8,4,'a',['identity','scene'],point_marks=[8,7],
      reason='Figure name and event are separately requested. Shared fifteen retained with eight and seven unassigned to either response; independent review required.')
split(9,1,'a',['food','housing'],point_marks=[8,7],
      reason='Two specified fields, both answered under two point awards. Shared fifteen retained with eight and seven unassigned. Independent boundary review required.')
split(10,1,'a',['identity','location'],each=5,
      reason='Arch identity and location are separately requested and answered with 5+5.')
split(10,3,'a',['G','H'],each=10,
      reason='Descriptions of both fixed busts; scheme explicitly accompanies description of both statues with 10+10.')

choices = {(1,4): ['Agis, the Spartan king','Demosthenes, the Athenian general','Nicias, the Athenian general'],
           (2,2): ['Philip, father of Alexander','Cleitus, commander in Alexander\u2019s army','Hephaestion, Alexander\u2019s companion'],
           (4,3): ['Cleopatra, queen of Egypt','Marcus Agrippa, Augustus\u2019s general','Agrippina, wife of Claudius']}
continuations = {'T1 Q(iv)':[6], 'T2 Q(ii)':[8], 'T2 Q(iv)(a)':[9], 'T3 Q(ii)(a)':[10],
                 'T3 Q(iv)(a)':[11], 'T4 Q(i)(c)':[12], 'T4 Q(iii)':[13], 'T4 Q(iv)(b)':[14],
                 'T6 Q(ii)(c)':[17], 'T7 Q(i)(a)':[19], 'T8 Q(ii)(d)':[22]}
figures = {(8,1):([1],['A']), (8,2):([2],['B']), (8,3):([3],['C']), (8,4):([4],['D']),
           (10,1):([5],['E']), (10,2):([5],['F']), (10,3):([6],['G','H']), (10,4):([7],['I'])}
for row in asks:
    original = address(row['topic'],row['question'],row['sourcePart'])
    if original in continuations:
        row['schemeContinuationPages'] = continuations[original]
    group = (row['topic'],row['question'])
    if group in figures:
        row['paperXPages'],row['paperXFigures'] = figures[group]
    if group in choices:
        row['choice'] = dict(kind='anyN',choose=2,options=choices[group],marksPerChosenResponse=25,
                             note='One printed fifty-mark task; keep all options and two answer slots.')
counts = {t:sum(a['topic']==t for a in asks) for t in range(1,11)}
assert len(printed)==101 and len(asks)==len({a['address'] for a in asks})==108
assert list(counts.values())==[9,8,9,9,10,12,10,17,10,14]
issues = [dict(address='T2 Q(iv)(b)',schemePage=9,note='Hephaestus is printed here; the earlier scheme account at page 8 names Hephaestion. Apparent typo retained.'),
          dict(address='T5 Q(ii)(c)',schemePage=15,note='Two points. (20) does not print separate ten-mark awards; preserve the total.'),
          dict(address='T8 Q(ii)(a)',paperPage=6,schemePage=21,note='Paper asks name only for five. Scheme says Two points. (5.) and adds bronze material. Keep one five-mark ask.'),
          dict(address='T9 Q(ii)(a)',paperPage=7,schemePage=24,note='Four qualities named, three points 12+12+11 printed. Retain one thirty-five-mark response and all four qualities; do not invent four prices or an any-three choice.')]
review = ['All seven split boundaries and award mappings', 'T5 Q(i)(c) explained change in attitude kept together',
          'T5 Q(ii)(a) common explanation for two people kept together', 'T7 Q(iii)(a) three poems in one advice response',
          'T9 Q(ii)(a) four qualities retained in one response against three scheme points',
          'T10 Q(iii)(b)/(c) general portrait features and supported opinion kept together',
          'All three any-two choice pools and all source wording issues']
ledger = dict(sitting='2018-ol',readAt=datetime.now(timezone.utc).isoformat(),
              method='Independent visual paper reading and full scheme-text cross-check, saved before existing-reader output',
              paperStructure='Ten topics, four fifty-mark questions each; six questions from four topics across three groups for 300 candidate marks, 2000 offered marks.',
              printedPartsCount=101,asksCounted=108,newCardsAuthored=0,
              questionPagesInspected=list(range(1,9)),paperXPagesInspected=list(range(1,9)),schemePagesInspected=list(range(1,29)),
              individualQuestionRendersInspected=list(range(2,9)),individualIllustrationRendersInspected=list(range(1,8)),
              individualWrittenSchemeRendersInspected=[5,9,13,14,15,20,21,22,23,24,25,26],
              inspectionNote='Complete texts and overviews inspected; all question-bearing and illustrated pages inspected individually. Paper X 8 and scheme 27 are labelled blank; scheme 28 is the back cover. First reading only.',
              sharedMarkingGroups=groups,responseBoundaries=boundaries,printedMarkConflicts=[],sourceConflicts=issues,
              independentReviewRequired=review,markTotalChecks=totals,printedParts=printed,asks=asks)
(HERE/'reading.json').write_text(json.dumps(ledger,ensure_ascii=False,indent=2)+'\n')
proof = dict(at=datetime.now(timezone.utc).isoformat(),readingSha256=hashlib.sha256((HERE/'reading.json').read_bytes()).hexdigest(),
             readingNoteSha256=hashlib.sha256((HERE/'READING.md').read_bytes()).hexdigest(),asks=108,readerRunYet=False)
(HERE/'before-reader.json').write_text(json.dumps(proof,indent=2)+'\n')
renders = Path.cwd()/'tmp/pdfs/classical-2018-ol'
evidence = HERE/'source-images'
evidence.mkdir()
for name in ['paper-02.png','paper-03.png','paper-04.png','paper-05.png','paper-06.png','paper-07.png','paper-08.png',
             'scheme-05.png','scheme-09.png','scheme-13.png','scheme-14.png','scheme-15.png','scheme-20.png',
             'scheme-21.png','scheme-22.png','scheme-23.png','scheme-24.png','scheme-25.png','scheme-26.png',
             'illustrations-04.png','illustrations-05.png','illustrations-06.png']:
    shutil.copy2(renders/name,evidence/name)
print(json.dumps(dict(printedParts=101,asks=108,byTopic=counts,readerRunYet=False)))

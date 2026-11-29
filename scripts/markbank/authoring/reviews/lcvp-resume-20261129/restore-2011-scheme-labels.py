"""Retain paper questions and restore the scheme's own quoted row labels."""
from pathlib import Path
import copy
import datetime
import hashlib
import json
import re
import fitz

root = Path(__file__).resolve().parent
out = root/'answer-source-review/2011-paper-scheme-differences'
out.mkdir(exist_ok=True)
source = root/'singleton-ruling-2100/candidate-905.json'
before = json.loads(source.read_text())
after = copy.deepcopy(before)
originals = {c['id']:c for c in json.loads((root/'answer-source-review/2011-question-labels/before-two-cards.json').read_text())}
manifest = json.loads((root/'ledger-source-census/original-pdf-hashes.json').read_text())
paper_key = 'paper-trail-corpus/exampapers/2011/LC462CLP000EV.pdf'
scheme_key = 'paper-trail-corpus/markingschemes/2011/LC462CLP000EV.pdf'
paths = {}
for key in [paper_key,scheme_key]:
    path = Path(manifest[key]['verifiedLocalPath'])
    assert hashlib.sha256(path.read_bytes()).hexdigest() == manifest[key]['sha256']
    paths[key] = path
normalize = lambda x:re.sub(r'\s+',' ',x).strip()
changes = []
with fitz.open(paths[paper_key]) as paper, fitz.open(paths[scheme_key]) as scheme:
    for cid, pp, sp in [('lcvp-2011-cl-b2ii',10,7),('lcvp-2011-cl-b3ii',11,9)]:
        card = next(c for c in after if c['id']==cid)
        old = card['rows'][0]['verbatim']
        new = originals[cid]['rows'][0]['verbatim']
        assert normalize(card['questionText']) in normalize(paper[pp-1].get_text())
        assert normalize(new) in normalize(scheme[sp-1].get_text())
        assert normalize(old) not in normalize(scheme[sp-1].get_text())
        card['rows'][0]['verbatim'] = new
        changes.append({'id':cid,'pointer':'/rows/0/verbatim','before':old,'after':new,
                        'paperQuestion':card['questionText'],'paperPhysicalPage':pp,
                        'schemeLabelPhysicalPage':sp,'schemeAnswersPhysicalPage':sp+1,
                        'questionTextUnchanged':True,'totalMarksUnchanged':card['totalMarks']})
        name=f'scheme-page-{sp}'
        scheme[sp-1].get_pixmap(matrix=fitz.Matrix(1.5,1.5),alpha=False).save(out/(name+'.png'))
        (out/(name+'.txt')).write_text(scheme[sp-1].get_text())
    for a,b in zip(before,after):
        adjusted=copy.deepcopy(b)
        if b['id'] in originals: adjusted['rows'][0]['verbatim']=a['rows'][0]['verbatim']
        assert adjusted==a, b['id']
write=lambda name,value:(out/name).write_text(json.dumps(value,ensure_ascii=False,indent=2)+'\n')
write('candidate-905.json',after)
write('before-two-cards.json',[c for c in before if c['id'] in originals])
write('after-two-cards.json',[c for c in after if c['id'] in originals])
write('review.json',{'at':datetime.datetime.now(datetime.timezone.utc).isoformat(),
    'reason':'The original paper and scheme themselves word these questions differently. Earlier review wrongly classified the scheme row quotations as copy errors by comparing them only with the paper.',
    'changes':changes,'other903CardsIdentical':True,'allOtherFieldsIdentical':True,
    'combinedMarksUnchanged':14,'sourceSha256':{k:manifest[k]['sha256'] for k in paths},
    'applicationChanged':False,'visualInspection':'Pending; native source assertions passed.',
    'supersedes':'The two row-label changes in answer-source-review/2011-question-labels; the paper question text and all other repairs remain.'})
(out/'README.md').write_text('''# 2011: the paper and scheme word two questions differently

The earlier label review compared these answer-row labels only with the paper. That was an error: both old row labels are literal quotations from the original scheme, which differs from the paper.

| Card | Paper question | Scheme quotation retained in answer row |
|---|---|---|
| B2(ii) | “Information and Communication Technology” (paper page 10) | “Information and Communications Technology” (scheme physical page 7) |
| B3(ii) | “must plan for” (paper page 11) | “must consider for” (scheme physical page 9) |

The front question remains the exact paper question. Only the two row labels return to the scheme's exact wording; the 14 marks, every answer point, ID, concept and other field remain unchanged. The other 903 cards are identical. This supersedes the two earlier row-label changes, while retaining the singleton ruling and all other repairs. No live card or shared code is changed. Native source assertions check both quotations; original scheme images are supplied for visual verification. A complete builder rerun is separate evidence.
''')
print(json.dumps({'restoredSchemeLabels':2,'sameMarks':14,'otherCardsIdentical':903,'imagesAwaitingInspection':2}))

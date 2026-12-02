from pathlib import Path
import fitz, json, hashlib, re, datetime
from PIL import Image, ImageDraw

out=Path(__file__).parent
corpus=Path('/Users/alexlinehan/Documents/Nextstepuni-Maths-Launch-Integration-20261030/paper-trail-corpus')
paper=corpus/'exampapers/2010/LC008ALP000EV.pdf';scheme=corpus/'markingschemes/2010/LC008ALP000EV.pdf'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
records=[]
def crop(name,path,page,region):
    doc=fitz.open(path);p=doc[page-1];rect=fitz.Rect(region[0]*p.rect.width,region[1]*p.rect.height,region[2]*p.rect.width,region[3]*p.rect.height)
    target=out/(name+'.png');p.get_pixmap(matrix=fitz.Matrix(2.2,2.2),clip=rect).save(target)
    text=p.get_text('text',clip=rect);(out/(name+'.txt')).write_text(text)
    records.append(dict(name=name,file=target.name,source=str(path),sourceSha256=sha(path),page=page,region=region,sha256=sha(target),actuallyViewed=False))
    return text

tasks=[
 ('t1i',50,[.13,.1488,.97,.1991],[(3,[.13,.1786,.88,.7802])]),
 ('t1iia',35,[.13,.2059,.97,.2399],[(3,[.13,.8241,.88,.9446]),(4,[.18,.0907,.88,.2308])]),
 ('t1iib',15,[.17,.2463,.97,.2669],[(4,[.18,.2418,.88,.4110])]),
 ('t1iiia',35,[.17,.3026,.97,.3230],[(4,[.12,.4386,.88,.5585])]),
 ('t1iiib',15,[.17,.3326,.97,.3530],[(4,[.18,.5695,.88,.6897])]),
 ('t1iv',50,[.13,.3624,.97,.4266],[(4,[.12,.7170,.88,.9027]),(5,[.18,.0913,.88,.2442])]),
]
contracts=[]
for ident,marks,question_region,schemes in tasks:
    question=crop(ident+'-question',paper,2,question_region)
    question=re.sub(r'^\s*(?:\([ivx]+\)\s*)?(?:\([a-z]\)\s*)?','',question)
    question=re.sub(r'\s*\('+str(marks)+r'\)\s*$','',question)
    parts=[];names=[]
    for i,(page,region) in enumerate(schemes):
        name=ident+'-scheme-'+str(i+1);parts.append(crop(name,scheme,page,region));names.append(name)
    combined='\n'.join(parts);m=re.search(r'\b'+str(marks)+r' [Mm]arks\.',combined);assert m,(ident,combined)
    guidance=combined[m.start():]
    contracts.append(dict(id=ident,futureCardId='clas-2010-hl-'+ident,marks=marks,question=' '.join(question.split()),
                          completeOwnPrintedGuidance=guidance,questionSourceNames=[ident+'-question'],schemeSourceNames=names,
                          schemePages=[p for p,_ in schemes],proposedContract='whole-response reference' if ident in ['t1i','t1iiia','t1iiib','t1iv'] else 'Explicit allocation requires independent contract; no whole-total shortcut'))
context=crop('battle-context',paper,2,[.13,.2807,.60,.3011]);context=re.sub(r'^\s*\(iii\)\s*','',context)
p=fitz.open(paper)[1];phrase='Alcibiades, the Athenian statesman and general,';hits=p.search_for(phrase);assert len(hits)==1
r=hits[0];crop('alcibiades-named-context',paper,2,[r.x0/p.rect.width-.001,r.y0/p.rect.height-.001,r.x1/p.rect.width+.001,r.y1/p.rect.height+.001])
crop('general-valid-points',scheme,3,[.13,.09,.9,.123])
for c in contracts:
    if c['id']=='t1iib':c['namedContext']=phrase.rstrip(',');c['questionSourceNames'].insert(0,'alcibiades-named-context')
    if c['id'] in ['t1iiia','t1iiib']:c['namedContext']=' '.join(context.split());c['questionSourceNames'].insert(0,'battle-context')
    c['schemeSourceNames'].append('general-valid-points')
    if c['id']=='t1iia':c['publishedAllocation']=[12,12,11];c['allocationConcern']='All five events required; second/third/fourth may flow together. Never any3of5 or arbitrary sentence prices. Two own scheme pages retain the complete qualification.'
    if c['id']=='t1iib':c['publishedAllocation']=[8,7];c['allocationConcern']='Either stance allowed with evidence; complete positive and negative guidance. Concrete two-response contract must not force a stance or split compound source phrases.'
sheets=[]
for c in contracts:
    names=c['questionSourceNames']+c['schemeSourceNames'][:-1]
    pics=[Image.open(out/(n+'.png')).convert('RGB') for n in names]
    sheet=Image.new('RGB',(max(i.width for i in pics)+24,sum(i.height+36 for i in pics)+12),'white');draw=ImageDraw.Draw(sheet);y=10
    for name,pic in zip(names,pics):draw.text((12,y),name,fill='black');sheet.paste(pic,(12,y+20));y+=pic.height+36
    path=out/(c['id']+'-review.png');sheet.save(path);sheets.append(dict(id=c['id'],file=path.name,sourceNames=names,sha256=sha(path),unscaledAndUncroppedComposition=True,actuallyViewed=False))
now=datetime.datetime.now(datetime.timezone.utc).isoformat()
(out/'own-crops.json').write_text(json.dumps(dict(at=now,records=records,sheets=sheets,status='CROPS_PREPARED_ACTUAL_INSPECTION_PENDING',originalPagesActuallyViewed=[dict(path=str(paper),pages=[2],sha256=sha(paper)),dict(path=str(scheme),pages=[3,4,5],sha256=sha(scheme))]),indent=2)+'\n')
(out/'assessment-contracts.json').write_text(json.dumps(dict(at=now,tasks=contracts,printedAsks=6,optionalPracticeMarks=200,originalExamTotal=100,originalExamChoice='Answer any two of four fifty-mark questions.',runtimeAuthored=False),ensure_ascii=False,indent=2)+'\n')
print('Prepared six own-source pairs/17unique crops; actual crop inspection pending',flush=True)

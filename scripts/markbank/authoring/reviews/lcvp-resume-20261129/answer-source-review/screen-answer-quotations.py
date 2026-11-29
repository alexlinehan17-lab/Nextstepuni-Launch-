"""Screen answer quotations against their own original scheme pages.

Unmatched text is an inspection list, not a finding that a card is wrong.
No card, answer, mark, source count, exclusion or filing is changed.
"""
from pathlib import Path
import collections,datetime,hashlib,json,re,unicodedata
import fitz

P=Path(__file__).resolve().parent
R=P.parent
def read(p):return json.loads(p.read_text())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def norm(s):
    s=unicodedata.normalize('NFKC',s).replace('\u00ad','')
    s=s.translate(str.maketrans({'’':"'",'‘':"'",'“':'"','”':'"','‐':'-','‑':'-','–':'-','−':'-','\uf0b7':'•'}))
    return re.sub(r'\s+',' ',s).strip().casefold()

candidate=R/'ask-coverage-review/candidate-905-with-term-order-fix.json'
cards=read(candidate)
bindings=read(R/'ask-coverage-review/bindings-with-term-order-fix.json')
by_id={b['cardId']:b for b in bindings['bindings']}
manifest=read(R/'ledger-source-census/original-pdf-hashes.json')
documents={}
pages={}
def scheme_pages(binding):
    rel=binding['scheme']['path']
    if rel not in documents:
        src=Path(manifest[rel]['verifiedLocalPath'])
        assert sha(src)==binding['scheme']['sha256']==manifest[rel]['sha256']
        documents[rel]=fitz.open(src)
    text=[]
    for number in binding['schemePhysicalPages']:
        key=(rel,number)
        if key not in pages:
            page=documents[rel][number-1]
            pages[key]=(page.get_text(sort=False),page.get_text(sort=True))
        text.extend(pages[key])
    return text

markers=['Complete original wording, models and allocation:','Complete printed support notes and allocation:','Printed support notes and allocation:','Complete original guidance:','Complete original models:','Complete original example pool:','Full original guidance:','Full table:','Original guidance:']
fixed='The scheme prints no answer for this part.'
rows=[]
for card in cards:
    b=by_id[card['id']]
    originals=scheme_pages(b)
    haystacks=[norm(s) for s in originals]
    atoms=[]
    def walk(value,pointer):
        if isinstance(value,dict):
            for k,v in value.items():
                key=pointer+'/'+k
                if k=='verbatim' and isinstance(v,str):atoms.append((key,v,'row-or-part'))
                elif k=='contextNote' and isinstance(v,str):
                    for marker in markers:
                        if marker in v:
                            atoms.append((key,v.split(marker,1)[1].strip(),'labelled-source-guidance'))
                            break
                elif k=='options' and isinstance(v,list):
                    for i,option in enumerate(v):
                        if isinstance(option,str):atoms.append((key+'/'+str(i),option,'answer-option'))
                        else:walk(option,key+'/'+str(i))
                elif isinstance(v,(dict,list)):walk(v,key)
        elif isinstance(value,list):
            for i,v in enumerate(value):walk(v,pointer+'/'+str(i))
    walk(card['rows'],'/rows')
    for pointer,text,kind in atoms:
        needle=norm(text)
        if text==fixed:status='fixed notice; appropriateness checked separately'
        elif re.fullmatch(r'Response \d+',text):status='numbered scoring control; not answer content'
        elif any(needle in h for h in haystacks):status='continuous normalized text on a cited scheme page'
        elif text==card['questionText']:status='exact question label; answer content checked separately'
        elif ' | ' in text and all(any(norm(part) in h for h in haystacks) for part in text.split(' | ')):status='explicit pipe-separated source quotations on cited pages'
        else:status='needs page inspection'
        rows.append(dict(cardId=card['id'],pointer=pointer,kind=kind,text=text,status=status,scheme=b['scheme'],schemePhysicalPages=b['schemePhysicalPages']))
counts=collections.Counter(x['status'] for x in rows)
pending=[x for x in rows if x['status']=='needs page inspection']
summary=dict(at=datetime.datetime.now(datetime.timezone.utc).isoformat(),candidateSha256=sha(candidate),cards=len(cards),textAtoms=len(rows),statusCounts=dict(counts),pendingAtoms=len(pending),pendingCards=len({x['cardId'] for x in pending}),schemePdfsHashVerified=len(documents),physicalSchemePagesRead=len(pages),applicationChanged=False,limits=['This is a screening inventory, not an answer-correctness or completion pass.','Text comparison normalizes glyph variants, whitespace and case. It does not validate reading order, completeness, scoring or linkage.','Unmatched text can reflect table layouts, joins, headings or extraction faults; original pages must be inspected before any correction.','No exclusions or confidence holds were introduced. All printed asks remain in scope.','Free-form control notes without a recognized quotation marker are not treated as source quotations in this first screen.'])
for name,value in [('all-text-atoms.json',rows),('page-inspection-list.json',pending),('summary.json',summary)]:
    (P/name).write_text(json.dumps(value,ensure_ascii=False,indent=2)+'\n')
for d in documents.values():d.close()
print(json.dumps(summary,ensure_ascii=False))

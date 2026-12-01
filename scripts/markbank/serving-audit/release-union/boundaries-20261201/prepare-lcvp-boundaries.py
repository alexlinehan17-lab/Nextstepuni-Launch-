import pathlib,json,re,collections,pymupdf,hashlib
root=pathlib.Path.cwd();outline=json.load(open(str(pathlib.Path(__file__).resolve().parent/'lcvp-boundary-outline.json')));cards={c['id']:c for c in json.load(open(root/'scripts/markbank/authored/lcvp.json'))}
deps=json.load(open(str(pathlib.Path(__file__).resolve().parent/'lcvp-context-dependencies.json')))
for cid in ['lcvp-2010-cl-c4b','lcvp-2010-cl-c4c','lcvp-2010-cl-c4di','lcvp-2010-cl-c4dii','lcvp-2013-cl-c4d','lcvp-2011-cl-c1d','lcvp-2011-cl-c2di','lcvp-2010-cl-c1c','lcvp-2010-cl-c1d','lcvp-2010-cl-c2c','lcvp-2010-cl-c2d']:deps.pop(cid,None)
top_repairs=json.load(open(str(pathlib.Path(__file__).resolve().parent/'lcvp-top-edge-repairs.json')))
out={'rule':'CARD-STANDARD section 11: own printed question and necessary shared context only','reviewStatus':'PREPARED: visual/semantic boundary review pending, do not release','pdfs':{},'cards':{}}
for sitting,v in outline.items():
 doc=pymupdf.open(v['pdf']);heads=v['heads'];rows=v['rows']
 def pos(h):
  y=h['bbox'][1];prior=[l['bbox'][3] for l in rows if l['p']==h['p'] and l['bbox'][1]<y-2 and l['bbox'][3]<=y+.5]
  edge=y if prior and max(prior)>y-4 else y-2
  return h['p'],edge
 out['pdfs'][v['pdf']]=v['sha256']
  # The completed authored inventory bounds the task pages before back matter.
 last_task_page=max(p for card in cards.values() if card['year']==int(sitting[:4]) and ('deferred' in card['id'])==('deferred' in sitting) for source in [card.get('sourceMaterial',{}),*card.get('additionalSourceMaterials',[])] for p in source.get('pages',[]))
 def descendant(key,parent):return all(y is None or x==y for x,y in zip(key,parent))
 def head(key):
  hs=[h for h in heads if h['key']==list(key)];assert len(hs)==1,(sitting,key,len(hs));return hs[0]
 def after(h,children=False):
  return next((pos(x) for x in heads if pos(x)>pos(h) and (children or not descendant(x['key'],h['key']))),(last_task_page,v['bottoms'][str(last_task_page)]))
 def regions(start,end):
  sp,sy=start;ep,ey=end;rs=[]
  if sitting=='2013-main' and start==pos(head(('C',3,'a',None))):ep,ey=20,315
  # The combined next-section instruction leaves are not prior-task context.
  excluded_pages={9,15} if sitting=='2022-deferred' else set()
  for pn in range(sp,ep+1):
   if pn in excluded_pages:continue
   page=doc[pn-1];lo=max(25,sy if pn==sp else 25);hi=min(ey if pn==ep else v['bottoms'][str(pn)],v['bottoms'][str(pn)])
   content=[l['bbox'] for l in rows if l['p']==pn and l['bbox'][1]>=lo-.1 and l['bbox'][1]<hi-.1 and not re.search(r'^Section [ABC].*marks|^Office Use|^Only$|^Examiner$|^page running$|^Don Oifig$|^Part \d+$|^1 2$',l['text'],re.I)]
   content += [im['bbox'] for im in page.get_image_info() if im['bbox'][1]>=lo and im['bbox'][3]<=hi]
   if not content:continue
   content += [list(d['rect']) for d in page.get_drawings() if len(d['items'])>5 and d['rect'].y0>=lo and d['rect'].y1<=hi and d['rect'].height>8]
   if not content:continue
   low=max(lo,min(b[1] for b in content)-2);high=min(hi,max(b[3] for b in content)+2)
   for fix in top_repairs:
    if fix['pdf']==v['pdf'] and fix['page']==pn and abs(low/page.rect.height-fix['top'])<.00001:low+=fix['shiftPoints']
   rs.append({'p':pn,'r':[0,round(low/page.rect.height,6),1,round(high/page.rect.height,6)]})
  return rs
 def whole(key):
  h=head(key);return regions(pos(h),after(h))
 def stem(key):
  h=head(key);kids=[x for x in heads if x is not h and descendant(x['key'],key) and x['type']=='part'];end=min([pos(x) for x in kids],default=after(h))
  body=' '.join(l['text'] for l in rows if pos(h)<=pos(l)<end)
  meaningful=re.sub(r'^Q\.?\s*\d+|\b\d+\s*marks?\b|\b[12]\b|\b(?:Examiner|only|Office Use|page running)\b','',body,flags=re.I).strip()
  return regions(pos(h),end) if end>pos(h) and len(meaningful)>6 else []
 def own(key):
  result=[]
  if key[2] is not None or key[3] is not None:result+=stem((key[0],key[1],None,None))
  if key[2] is not None and key[3] is not None:result+=stem((key[0],key[1],key[2],None))
  result+=whole(key)
  return result
 for cid in v['cards']:
  c=cards[cid];m=re.search(r'Section ([ABC]) Q(\d+)(?:\(([a-h]|[ivx]+)\))?(?:\(([ivx]+)\))?',c['questionRef']);section,q,a,b=m.groups();letter=a if a and a in 'abcdefgh' else None;roman=b or (a if a and not letter else None);key=(section,int(q),letter,roman)
  results=[]
  for ix,s in enumerate([c['sourceMaterial'],*c.get('additionalSourceMaterials',[])]):
   title=s['title'].lower()
   if 'audiovisual' in title:
    rs=[]
    for pn in s['pages']:rs+=regions((pn,25),(pn,v['bottoms'][str(pn)]))
    reason='Dedicated original audiovisual instructions; no other task.'
   elif 'career and qualification context' in title:
    rs=whole((section,int(q),'a',None));reason='Required career/qualification named in preceding part (a).'
   elif s['kind']=='source-text' and section=='B':
    rs=[]
    for pn in s['pages']:
     end=min([pos(h) for h in heads if h['p']==pn and h['type']=='question'],default=(pn,v['bottoms'][str(pn)]))
     rs+=regions((pn,25),end)
    reason='Complete common case study, excluding subsequent questions.'
   elif s['kind']=='source-text':
    rs=stem((section,int(q),None,None));reason='Required common advertisement/stem, before the first part.'
   else:
    rs=own(key);reason='Own printed part and its common stem; no unrelated sibling parts.'
    for dep in deps.get(cid,[]):rs=own(tuple(dep['key']))+rs
    if deps.get(cid):reason+=' Required prior task: '+repr([d['key'] for d in deps[cid]])
   assert rs,(cid,s)
   unique=[]
   for r in rs:
    if r not in unique:unique.append(r)
   results.append({'index':ix,'title':s['title'],'kind':s['kind'],'pages':sorted({r['p'] for r in unique}),'regions':unique,'reason':reason})
  out['cards'][cid]={'key':key,'pdf':v['pdf'],'originalSourcePages':[s['pages'] for s in [c['sourceMaterial'],*c.get('additionalSourceMaterials',[])]],'printedPartRegions':whole(key),'sharedStemRegions':[r for r in own(key) if r not in whole(key)],'bindings':results,'dependencies':deps.get(cid,[])}
json.dump(out,open(str(pathlib.Path(__file__).resolve().parent/'lcvp-source-boundaries.json'),'w'),ensure_ascii=False,indent=2)
print(len(out['cards']),'cards',sum(len(c['bindings']) for c in out['cards'].values()),'bindings')

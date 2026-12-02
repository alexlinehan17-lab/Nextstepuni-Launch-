import sys,pathlib,json,re,hashlib,pymupdf,collections
sys.path.insert(0,'scripts/markbank/authoring');import ara_paper as A,ara_text as T
root=pathlib.Path.cwd();folder=root/'scripts/markbank/serving-audit/release-union/boundaries-20261201';folder.mkdir(exist_ok=True)
authored=json.load(open(root/'scripts/markbank/authored/arabic.json'));draft=json.load(open(folder/'arabic-2024-ol-draft-input.json'))
review_ids=set(json.load(open(folder/'arabic-source-boundaries.json'))['cards'])
candidates=[c for c in authored if c['id'] in review_ids]+draft
out={'rule':'CARD-STANDARD section 11 (1 December 2026): own task plus required shared context only','pdfs':{},'cards':{},'reviewStatus':'Prepared from exact printed heads; every final source region requires visual inspection before release.'}
for (year,level),cards in __import__('itertools').groupby(sorted(candidates,key=lambda c:(c['year'],c['level'])),key=lambda c:(c['year'],c['level'])):
 cards=list(cards);lev={'higher':'hl','ordinary':'ol'}[level];path=root/f'examiner-reports/arabic/papers/{year}-{lev}-paper.pdf';doc=pymupdf.open(path);paper=A.AraPaper(year,lev);lines=[]
 for pn,page in enumerate(doc,1):
  for line in T.page_lines(page):lines.append({**line,'p':pn})
 asks={};structure=[];partheads={};sectionheads={}
 for line in lines:
  text=line['text'];pn=line['p'];y=line['bbox'][1]
  if pn<3:continue
  pm=A.PART_HEAD.match(text)
  if pm:
   part=A.PART_NO[pm.group(1)];partheads[part]=line;structure.append(line);continue
  sm=re.match(r'^القسم\s+(الأول|الثاني|الثالث)',text)
  if sm:sectionheads[{'الأول':7,'الثاني':8,'الثالث':9}[sm.group(1)]]=line;structure.append(line);continue
  qm=A.QHEAD.match(text)
  if not qm:continue
  n=A.arabic_int(qm.group(1));letter=A.PARTHEAD.match(qm.group(2).strip());key=(n,A.LETTERS[letter.group(1)] if letter else None)
  expected=next((a for a in paper.asks if a.key==key and a.page==pn),None)
  # Grammar subheads are not involved; composition titles are not new asks.
  if expected and (n<7 or 7<=n<=9 and key[1] or n in [10,11,12,13,14,15]):
   assert key not in asks,(year,lev,key,text)
   asks[key]=line;structure.append(line)
 structure.sort(key=lambda l:(l['p'],l['bbox'][1]));bottoms={}
 for pn,page in enumerate(doc,1):
  candidates_footer=[line['bbox'][1] for line in lines if line['p']==pn and line['bbox'][1]>page.rect.height*.88 and (line['text'].startswith(('Leaving','Arabic')) or re.fullmatch(r'\d{1,2}',line['text'].strip()))]
  bottoms[pn]=min(candidates_footer)-4 if candidates_footer else page.rect.height*.96
 def pos(line):return line['p'],line['bbox'][1]-3
 def regions_between(start,end):
  sp,sy=start;ep,ey=end;rs=[]
  for pn in range(sp,ep+1):
   lo=max(0,sy if pn==sp else 30);hi=min(ey if pn==ep else bottoms[pn],bottoms[pn]);page=doc[pn-1]
   content=[l['bbox'] for l in lines if l['p']==pn and l['bbox'][3]>lo and l['bbox'][1]<hi]
   content += [im['bbox'] for im in page.get_image_info() if im['bbox'][3]>lo and im['bbox'][1]<hi]
   if content:
    lo=max(lo,min(b[1] for b in content)-3);hi=min(hi,max(b[3] for b in content)+3)
    if hi-lo>4:rs.append({'p':pn,'r':[0,round(lo/page.rect.height,6),1,round(hi/page.rect.height,6)]})
  return rs
 for card in cards:
  m=re.search(r'-q(\d+)(?:-([abc]))?$',card['id']);q=int(m.group(1));letter=m.group(2);own=asks[(q,letter)];after=next((l for l in structure if pos(l)>pos(own)),None)
  # Q15 owns all six printed titles and its following source photograph.
  own_end=pos(after) if after else (max(card['sourceMaterial']['pages']),bottoms[max(card['sourceMaterial']['pages'])])
  pieces=[]
  if q<=6:
   first=asks[(1,None)];stop=first
   if q>=5:
    rubrics=[l for l in lines if l['p']>=partheads[1]['p'] and pos(l)<pos(first) and A.MCQ_RUBRIC in l['text']]
    if rubrics:stop=rubrics[-1]
   pieces+=regions_between(pos(partheads[1]),pos(stop))
  elif q in [7,8,9]:
   pieces+=regions_between(pos(partheads[2] if q==7 else sectionheads[q]),pos(asks[(q,'a')]))
  elif q==15:own=partheads[4]
  pieces+=regions_between(pos(own),own_end)
  merged=[]
  for r in pieces:
   if merged and merged[-1]['p']==r['p'] and r['r'][1]<=merged[-1]['r'][3]+0.000002:
    merged[-1]['r'][3]=max(merged[-1]['r'][3],r['r'][3])
   else:merged.append(r)
  out['cards'][card['id']]={'pages':list(dict.fromkeys(r['p'] for r in merged)),'regions':merged,'ownHead':{'page':asks[(q,letter)]['p'],'text':asks[(q,letter)]['text']},'pdf':str(path.relative_to(root))}
 out['pdfs'][str(path.relative_to(root))]=hashlib.sha256(path.read_bytes()).hexdigest()
(folder/'arabic-source-boundaries.json').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n')
print('Prepared',len(out['cards']),'source bindings from',len(out['pdfs']),'original PDFs')

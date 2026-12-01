import json,pathlib,hashlib,copy,pymupdf
ROOT=pathlib.Path.cwd(); OUT=ROOT/'scripts/markbank/serving-audit/release-union/boundaries-20261201'
inv=json.loads((OUT/'russian-original-source-pages.json').read_text()); baseline=json.loads(__import__('subprocess').check_output(['git','show','62e424122:scripts/markbank/authored/russian-reviewed.json'])); cards={c['id']:c for c in baseline if c['id'] in inv['cards']}
D={f:pymupdf.open(ROOT/f) for f in inv['pdfs']}
for f,d in inv['pdfs'].items(): assert hashlib.sha256((ROOT/f).read_bytes()).hexdigest()==d['sha256']
# Coordinates are original PDF points, checked against original full pages.
recipes={}
def put(cid,rects,reason): recipes[cid]={'rects':rects,'reason':reason}
# p, y0, y1; optional x0/x1 for the photograph beside the last paragraph.
la10={'ru-2010-hl-la1':[(5,399,451)],'ru-2010-hl-la1-1-ii':[(5,399,417),(5,460,492)],'ru-2010-hl-la1-2-i':[(5,515,567)],'ru-2010-hl-la1-2-ii':[(5,515,534),(5,590,622)],'ru-2010-hl-la1-3':[(5,645,698)],'ru-2010-hl-la1-4':[(5,720,773)]}
for cid,own in la10.items():put(cid,[(2,127,795),(5,371,390)]+own,'Complete shared story; own named section and grammar prompt only.')
put('ru-2010-hl-l1-1-i',[(2,26,252)],'Listening instructions and complete first ask; excludes later questions.')
put('ru-2010-ol-la1',[(2,164,798),(3,26,437),(4,587,745)],'Complete two-page holiday text and own language-awareness task.')
for cid,rects in {'ru-2011-hl-c2':[(6,26,784)],'ru-2011-hl-c2-2':[(6,101,217),(7,26,791)],'ru-2011-hl-c2-3':[(6,101,217),(8,26,572)],'ru-2011-hl-c2-4':[(6,101,217),(8,580,787),(9,39,295)]}.items():put(cid,rects,'Common summary-writing instructions, own complete paragraph and ask. Fourth paragraph restored from preceding page where missing.')
put('ru-2011-ol-ir1-i',[(2,147,807),(3,27,105)],'Festival publicity and first date/time question only; removes unrelated question pages.')
put('ru-2011-ol-la2',[(6,109,799),(7,575,740)],'Complete Kaliningrad publicity and own four-word task.')
put('ru-2012-hl-c1-2-ii',[(2,137,797),(3,26,59),(3,426,512)],'Complete story, common answer language, and only the wife-feelings ask.')
for cid,ys in [('ru-2012-hl-la1',(587,627)),('ru-2012-hl-la1-ii',(628,668)),('ru-2012-hl-la1-iii',(670,710))]:put(cid,[(4,366,578),(4,*ys)],'Shared paragraph and common grammar instruction, with only this case prompt.')
put('ru-2012-hl-la2-1',[(6,26,245),(6,432,644),(7,26,183),(7,446,534,20,426),(7,434,587,428,556),(8,42,262)],'All four travel paragraphs, photographs and glossary, excluding interleaved comprehension asks; own five-word task.')
for suffix,own in [('a',[(4,454,694)]),('b',[(5,26,266)]),('c',[(5,274,487)]),('d',[(5,495,598)])]:put('ru-2012-ol-ir1-iv-'+suffix,[(2,152,800),(3,26,801),(4,385,445)]+own,'Complete restaurant information and menu/prices; common course/drink choice plus own complete subtask.')
put('ru-2012-ol-la2',[(6,82,764),(7,580,788)],'Complete AVOR advertisement and own language-awareness task.')
put('ru-2013-hl-ca1',[(5,388,510)],'Whole cultural-awareness choice task only; excludes separate verbs exercise.')
put('ru-2013-ol-ir1-iii',[(2,167,795),(3,18,211),(4,290,615)],'Restore restaurant publicity needed for chosen-restaurant booking; retain entire own form and exclude other asks.')
put('ru-2013-ol-la1',[(2,167,795),(3,18,211),(5,42,342)],'Complete restaurant publicity plus own adjective/noun task and printed example.')
put('ru-2014-hl-ca1',[(5,319,761)],'Whole cultural-awareness choice task only; excludes nominative-form exercise.')
result={'baseline':'62e424122','pdfs':inv['pdfs'],'reviewStatus':'PREPARED_FOR_CROP_INSPECTION','originalPagesVisuallyInspected':52,'cards':{}}
for cid,c in cards.items():
 f=inv['cards'][cid]['pdf'];doc=D[f]
 if cid not in recipes:
  assert c['section'] in ['SE','GW','SA','EW','CA1'],(cid,c['section'])
  result['cards'][cid]={'pdf':f,'disposition':'ACCEPTED_WHOLE_TASK','reason':'Every attached page contains this one complete composition/cultural-awareness task, including its allowed alternatives. All original pages inspected.','pages':c['sourceMaterial']['pages']}
  continue
 rec=recipes[cid];regions=[]
 for r in rec['rects']:
  p,y0,y1,*xs=r;w,h=doc[p-1].rect.width,doc[p-1].rect.height;x0,x1=xs or [20,w-18]
  regions.append({'p':p,'r':[round(x0/w,6),round(y0/h,6),round(x1/w,6),round(y1/h,6)]})
 after=copy.deepcopy(c['sourceMaterial']);after['pages']=sorted(set(r['p'] for r in regions));after['regions']=regions
 result['cards'][cid]={'pdf':f,'disposition':'REPAIR_SOURCE_BINDING','reason':rec['reason'],'pointRecipes':rec['rects'],'before':c['sourceMaterial'],'after':after}
(OUT/'russian-source-boundaries.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
print('reviewed',len(cards),'repair',len(recipes),'accepted',len(cards)-len(recipes))

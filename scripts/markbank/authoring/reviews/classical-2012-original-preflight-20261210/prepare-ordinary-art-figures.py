#!/usr/bin/env python3
"""Bind complete original PaperX figures, including vector labels and split bitmaps."""
import pathlib,json,hashlib,fitz,datetime
r=pathlib.Path(__file__).resolve().parent
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
pdf=pathlib.Path('/Users/alexlinehan/Documents/Nextstepuni-Classical-Studies-20261130/paper-trail-corpus/exampapers/2012/LC008GLP004EV.pdf')
assert sha(pdf)=='8d3fbdb58539f5bac1a4fdcaaac91ee1c0c053811016476191f804464486e702'
doc=fitz.open(pdf)
boxes={'A':(1,[52,163,547,457]),'B':(2,[63,20,364,403]),'C':(2,[98,414,414,794]),'D':(3,[45,38,466,546]),'E':(3,[36,572,520,751]),'F':(4,[26,27,408,332]),'G':(4,[55,344,466,793]),'H':(5,[54,42,474,323])}
figures={}
for letter,(n,coords) in boxes.items():
 page=doc[n-1];rect=fitz.Rect(coords)
 label,=page.search_for(letter+'.');assert rect.contains(label)
 images=[fitz.Rect(item['bbox']) for item in page.get_image_info() if rect.intersects(fitz.Rect(item['bbox']))]
 assert images and all(rect.contains(image) for image in images)
 if letter=='A':
  for mark in ['a','b','c']:
   labels=page.search_for(mark,quads=False)
   assert any(rect.contains(label) for label in labels)
 figures[letter]={'label':'paperX-figure-'+letter,'kind':'paperX','region':{'p':n,'x0':rect.x0/page.rect.width,'y0':rect.y0/page.rect.height,'x1':rect.x1/page.rect.width,'y1':rect.y1/page.rect.height},'expectedText':'Complete original Photograph '+letter+' including its printed label'+(' and vector a/b/c labels/arrows' if letter=='A' else ''),'wholeOriginalImageComponentsContained':True,'bitmapComponentCount':len(images),'actuallyViewedAsCrop':False}
prepared=r/'ordinary-art-philosophy-source-regions-text-only.json';j=json.loads(prepared.read_text());contracts=json.loads((r/'ordinary-art-philosophy-source-contracts.json').read_text())
for task,c in zip(j['tasks'],contracts['contracts']):
 assert task['sourceKey']==c['sourceKey'];letter=c['requiredPaperXFigure'];task['paperX']=[dict(figures[letter],label=task['sourceKey']+'-paperX-'+letter)] if letter else []
j.update({'at':datetime.datetime.now(datetime.timezone.utc).isoformat(),'textOnlyRegionSha256':sha(prepared),'figureScriptSha256':sha(pathlib.Path(__file__)),'paperX':{'path':str(pdf),'sha256':sha(pdf)},'figureDefinitions':figures})
j['counts']['paperXRegions']=sum(len(t['paperX']) for t in j['tasks']);assert j['counts']['paperXRegions']==25
p=r/'ordinary-art-philosophy-source-regions-prepared.json';assert not p.exists();p.write_text(json.dumps(j,ensure_ascii=False,indent=2)+'\n');print(json.dumps({'sha256':sha(p),**j['counts']}))

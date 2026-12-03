from pathlib import Path
import json, fitz, hashlib
r=Path(__file__).parent
corpus=Path('/Users/alexlinehan/Documents/Nextstepuni-Classical-Studies-20261130/paper-trail-corpus')
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
items=[]
for key,y0,y1 in [('ia',328,341.9),('ib',341.95,367.1),('ic',367.15,381),('iia',417.8,430.35),('iib',430.4,443.05),('iic',443.1,455.7),('iid',455.8,482),('iiia',530,544.25),('iiib',544.3,556.9),('iiic',556.95,569.55),('iiid',569.6,583),('iva',631,645.45),('ivb',645.5,670.75),('ivc',670.8,697)]:
 items.append(('t10'+key+'-question','paper',6,(61,y0,595.219970703125,y1)))
for key,y0,y1 in [('i',302,318),('ii',403,417.7),('iii',504,521),('iv',606,622)]:items.append(('t10'+key+'-stem','paper',6,(35,y0,595.219970703125,y1)))
items += [('general-valid-points','scheme',3,(102,71,514,108))]
for key,page,y0,y1 in [('ia',17,447,528),('ib',17,537,644),('ic',17,653,735),('iia',18,72,90),('iib',18,98,180),('iic',18,188,283),('iid',18,291,361),('iiia',18,382,399),('iiib',18,408,477),('iiic',18,487,582),('iiid',18,590,698),('iva',19,72,142),('ivb',19,149,271),('ivc',19,278,626)]:items.append(('t10'+key+'-scheme','scheme',page,(102,y0,514,y1)))
items += [('photo-E','paperx',4,(24,20,563,365)),('photo-F','paperx',4,(24,434,544,741)),('photo-G','paperx',5,(168,61,399,337)),('photo-H','paperx',5,(24,392,479,703)),('photo-attribution','paperx',5,(24,741.4,522,758))]
assert len(items)==38
assert not (r/'regions.json').exists(),'Do not overwrite actual inspection records'
rows=[]
for key,kind,n,xy in items:
 fid='LC008ALP004EV' if kind=='paperx' else 'LC008ALP000EV';p=corpus/('markingschemes' if kind=='scheme' else 'exampapers')/'2011'/f'{fid}.pdf'
 with fitz.open(p) as doc:
  page=doc[n-1];rect=fitz.Rect(*xy);region=[round(rect.x0/page.rect.width,8),round(rect.y0/page.rect.height,8),round(rect.x1/page.rect.width,8),round(rect.y1/page.rect.height,8)]
  assert 0<=region[0]<region[2]<=1 and 0<=region[1]<region[3]<=1
  recon=fitz.Rect(region[0]*page.rect.width,region[1]*page.rect.height,region[2]*page.rect.width,region[3]*page.rect.height)
  text=page.get_text(clip=rect);assert text==page.get_text(clip=recon),key
  if key.startswith('photo-') and key!='photo-attribution':
   letter=key[-1];assert text.strip()==letter+'.',(key,text)
   boxes=[fitz.Rect(b['bbox']) for b in page.get_text('dict')['blocks'] if b['type']==1 and rect.intersects(fitz.Rect(b['bbox']))]
   assert len(boxes)==1 and rect.contains(boxes[0]),(key,boxes)
  else:assert ' '.join(text.split())==' '.join(page.get_text(clip=fitz.Rect(0,rect.y0,page.rect.width,rect.y1)).split()),key
  png=r/(key+'.png');page.get_pixmap(matrix=fitz.Matrix(2.2,2.2),clip=rect,alpha=False).save(png);(r/(key+'.txt')).write_text(text)
  rows.append({'key':key,'kind':kind,'fileid':fid,'pdfPage':n,'pageSize':[page.rect.width,page.rect.height],'pdfRect':list(rect),'region':region,'coordinateContract':'Normalized x0,y0,x1,y1','sourcePath':str(p),'sourceSha256':sha(p),'imagePath':str(png),'imageSha256':sha(png),'text':text,'normalizedReconstructionTextExact':True,'fullHorizontalTextExact':not(key.startswith('photo-') and key!='photo-attribution'),'fullOwnImageAndOnlyOwnLabel':key.startswith('photo-') and key!='photo-attribution','actuallyInspected':False})
(r/'regions.json').write_text(json.dumps(rows,indent=2,ensure_ascii=False)+'\n')
print('Created38 exact positive-endpoint crops; text reconstruction and complete source/image boundaries pass. Actual inspection pending.')

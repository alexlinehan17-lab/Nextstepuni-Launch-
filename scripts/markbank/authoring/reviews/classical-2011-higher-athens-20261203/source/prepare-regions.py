from pathlib import Path
import json,fitz,hashlib,datetime
root=Path(__file__).parent;corpus=Path('/Users/alexlinehan/Documents/Nextstepuni-Classical-Studies-20261130/paper-trail-corpus');sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
items=[('plague-quotation','paper',2,(35,97,595.219970703125,128)),('t1ia-question','paper',2,(35,134,565,154)),('t1ib-question','paper',2,(61,159,565,179)),('t1iia-question','paper',2,(35,199,565,220)),('t1iib-question','paper',2,(61,225,565,245)),('t1iii-question','paper',2,(35,260,565,330)),('t1iv-question','paper',2,(35,354,565,374)),('general-valid-points','scheme',3,(102,71,514,108)),('t1ia-scheme','scheme',3,(102,157,514,512)),('t1ib-scheme','scheme',3,(102,544,514,667)),('t1iia-scheme-1','scheme',3,(102,686,514,742)),('t1iia-scheme-2','scheme',4,(102,71,514,130)),('t1iib-scheme','scheme',4,(102,148,514,220)),('t1iii-scheme','scheme',4,(102,238,514,479)),('t1iv-scheme','scheme',4,(102,497,514,659))]
rows=[]
for key,kind,n,xy in items:
 path=corpus/('exampapers' if kind=='paper' else 'markingschemes')/'2011/LC008ALP000EV.pdf';doc=fitz.open(path);page=doc[n-1];rect=fitz.Rect(*xy)
 region=[round(rect.x0/page.rect.width,8),round(rect.y0/page.rect.height,8),round(rect.x1/page.rect.width,8),round(rect.y1/page.rect.height,8)]
 assert 0<=region[0]<region[2]<=1 and 0<=region[1]<region[3]<=1
 reconstructed=fitz.Rect(region[0]*page.rect.width,region[1]*page.rect.height,region[2]*page.rect.width,region[3]*page.rect.height)
 text=page.get_text(clip=rect);assert text==page.get_text(clip=reconstructed)
 png=root/(key+'.png');page.get_pixmap(matrix=fitz.Matrix(2.2,2.2),clip=rect,alpha=False).save(png);(root/(key+'.txt')).write_text(text)
 rows.append({'key':key,'kind':kind,'pdfPage':n,'pdfRect':list(rect),'region':region,'coordinateContract':'Normalized x0,y0,x1,y1','sourcePath':str(path),'sourceSha256':sha(path),'imagePath':str(png),'imageSha256':sha(png),'text':text,'normalizedReconstructionTextExact':True,'actuallyInspected':False})
(root/'regions.json').write_text(json.dumps(rows,indent=2,ensure_ascii=False)+'\n')
print('Created15 source crops with validated endpoint coordinates; actual crop inspection pending',flush=True)

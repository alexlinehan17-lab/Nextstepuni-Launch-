import fitz,json,hashlib,shutil
from pathlib import Path
O=Path(__file__).resolve().parent
B=Path('/Users/alexlinehan/Documents/Nextstepuni-Classical-Studies-20261130/paper-trail-corpus')
assert shutil.disk_usage(O).free>=8*1024**3
sources=[];pages=[]
for kind,folder,nums in [('paper','exampapers',[17,18,24]),('scheme','markingschemes',[3,12,13,14])]:
 p=B/folder/'2026/LC008ALP000EV.pdf';d=fitz.open(p);h=hashlib.sha256(p.read_bytes()).hexdigest();sources.append(dict(kind=kind,path=str(p),sha256=h,pages=nums))
 for n in nums:
  out=O/f'{kind}-{n:02d}.png';d[n-1].get_pixmap(matrix=fitz.Matrix(1.7,1.7),alpha=False).save(out);pages.append(dict(kind=kind,pdfPage=n,sourceSha256=h,imagePath=str(out),imageSha256=hashlib.sha256(out.read_bytes()).hexdigest(),text=d[n-1].get_text(),actuallyInspected=False))
(O/'source-inputs.json').write_text(json.dumps(sources,indent=2)+'\n');(O/'source-pages.json').write_text(json.dumps(pages,indent=2)+'\n')
print('Rendered seven original2026Higher sourcepages; actualinspection pending')

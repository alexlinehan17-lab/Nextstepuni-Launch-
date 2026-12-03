import fitz,json,hashlib,shutil
from pathlib import Path
O=Path(__file__).resolve().parent
B=Path('/Users/alexlinehan/Documents/Nextstepuni-Classical-Studies-20261130/paper-trail-corpus')
assert shutil.disk_usage(O).free>=8*1024**3
specs=[('higher-paper','exampapers','LC008ALP000EV',[9,12]),('higher-scheme','markingschemes','LC008ALP000EV',[3,8,9]),('higher-images','exampapers','LC008ALP004BV',[4,5]),('ordinary-paper','exampapers','LC008GLP000EV',[5]),('ordinary-scheme','markingschemes','LC008GLP000EV',[6,7])]
sources=[];pages=[]
for kind,folder,fileid,nums in specs:
 p=B/folder/'2025'/(fileid+'.pdf');d=fitz.open(p);h=hashlib.sha256(p.read_bytes()).hexdigest();sources.append(dict(kind=kind,path=str(p),sha256=h,pages=nums))
 for n in nums:
  t=O/f'{kind}-{n:02d}.png';d[n-1].get_pixmap(matrix=fitz.Matrix(1.5,1.5),alpha=False).save(t);pages.append(dict(kind=kind,pdfPage=n,sourceSha256=h,imagePath=str(t),imageSha256=hashlib.sha256(t.read_bytes()).hexdigest(),text=d[n-1].get_text(),actuallyInspected=False))
(O/'source-inputs.json').write_text(json.dumps(sources,indent=2)+'\n');(O/'source-pages.json').write_text(json.dumps(pages,indent=2)+'\n')
print('Rendered ten source pages; visual inspection pending')

#!/usr/bin/env python3
import os,sys,pathlib,json,hashlib,fitz,datetime
assert os.environ.get('GITHUB_ACTIONS')=='true','Remote-only source render'
r=pathlib.Path(__file__).resolve().parent;out=pathlib.Path(sys.argv[1]);out.mkdir(parents=True,exist_ok=True)
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
regions=r/'ordinary-art-philosophy-source-regions-guardians-v2.json';j=json.loads(regions.read_text());e=next(t for t in j['tasks'] if t['sourceKey']=='t9iib')['paper'][0]
pdf=r/'exampapers-LC008GLP000EV.pdf';assert sha(pdf)=='259ba704998431fb09e453a43c23774e06c816f9ef61d58c1b34f2df24c37531'
d=fitz.open(pdf);c=e['region'];page=d[c['p']-1];rect=fitz.Rect(c['x0']*page.rect.width,c['y0']*page.rect.height,c['x1']*page.rect.width,c['y1']*page.rect.height)
p=out/'corrected-t9iib-guardians-context.png';pix=page.get_pixmap(matrix=fitz.Matrix(2,2),clip=rect,alpha=False);pix.save(p)
assert p.stat().st_size<200000
receipt={'at':datetime.datetime.now(datetime.timezone.utc).isoformat(),'head':os.environ['GITHUB_SHA'],'file':p.name,'sha256':sha(p),'bytes':p.stat().st_size,'sourcePdfSha256':sha(pdf),'regionsSha256':sha(regions),'region':c,'expectedText':e['expectedText'],'width':pix.width,'height':pix.height,'actuallyViewed':False}
(out/'correction-manifest.json').write_text(json.dumps(receipt,indent=2)+'\n');print(json.dumps(receipt))

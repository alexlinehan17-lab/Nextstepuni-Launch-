from pathlib import Path
import json,hashlib,datetime,sys
r=Path(__file__).parent;p=r/'ordinary-visual-manifest.json';m=json.loads(p.read_text());prefix=sys.argv[1];lo=int(sys.argv[2]);hi=int(sys.argv[3]);finding=sys.argv[4]
for i in range(lo,hi+1):
 name=f'{prefix}-{i:03}.png';s=next(s for s in m['sheets'] if Path(s['file']).name==name)
 assert not s['actuallyViewed'],name
 assert hashlib.sha256(Path(s['file']).read_bytes()).hexdigest()==s['sha256']
 s.update(actuallyViewed=True,viewedAt=datetime.datetime.now(datetime.timezone.utc).isoformat(),finding=finding)
p.write_text(json.dumps(m,indent=2)+'\n');print(sum(s['actuallyViewed'] for s in m['sheets']),'of',len(m['sheets']),'actually viewed')

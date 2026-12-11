import json,os,hashlib,subprocess,zipfile,io,datetime,stat
from pathlib import Path,PurePosixPath
from PIL import Image
pin=json.loads(Path(__file__).with_name('pin.json').read_bytes()); out=Path(os.environ['RUNNER_TEMP'])/'classical2012-native-preflight';out.mkdir(exist_ok=True)
sha=lambda b:hashlib.sha256(b).hexdigest()
reports=[]
for p in pin['packs']:
 endpoint=f"repos/{pin['repository']}/actions/artifacts/{p['artifactId']}"
 meta=json.loads(subprocess.check_output(['gh','api',endpoint]));assert meta['workflow_run']['id']==p['run'] and meta['workflow_run']['head_sha']==pin['qaHead'] and not meta['expired'];assert meta['size_in_bytes']==p['archiveBytes'];assert meta['digest']=='sha256:'+p['archiveSha256']
 raw=subprocess.check_output(['gh','api',endpoint+'/zip']);assert len(raw)==p['archiveBytes'] and sha(raw)==p['archiveSha256']
 z=zipfile.ZipFile(io.BytesIO(raw));assert sum(i.file_size for i in z.infolist())<64*1024**2
 for i in z.infolist():
  path=PurePosixPath(i.filename);assert not path.is_absolute() and '..' not in path.parts;assert not stat.S_ISLNK(i.external_attr>>16)
 mbytes=z.read('visual-manifest.json');assert sha(mbytes)==p['manifestSha256'];m=json.loads(mbytes);res=z.read('results.json');assert sha(res)==m['resultsSha256'];j=json.loads(res);assert not j['errors'] and not j['writes'];assert len(j['results'])==m['batch']['expectedCases']
 unique={}
 for s in m['sheets']:
  b=z.read(s['file']);assert sha(b)==s['sha256']
  with Image.open(io.BytesIO(b)) as image:
   for c in s['images']:
    assert c['scale']==1 and c['file'] not in unique
    pix=image.crop((c['x'],c['y'],c['x']+c['width'],c['y']+c['height'])).convert('RGB');assert sha(pix.tobytes())==c['rgbPixelSha256'];unique[c['file']]=c['sha256']
 for d in m['exactDuplicates']:assert d['sha256']==unique[d['identicalTo']]
 assert len(unique)==m['distinctImages'];assert len(unique)+len(m['exactDuplicates'])==m['rawImages']
 reports.append({**p,'resultsSha256':m['resultsSha256'],'canonicalHead':m['canonicalHead'],'batch':m['batch'],'nativeSheets':len(m['sheets']),'distinctImages':len(unique),'rawImages':m['rawImages'],'allNativeCellPixelsExact':True,'exactAliasesValid':True,'errors':[]})
v={'at':datetime.datetime.now(datetime.timezone.utc).isoformat(),'status':'PASS_OFFICIAL_ARCHIVES_ALL_NATIVE_PIXELS_AND_ALIASES','harnessHead':os.environ['GITHUB_SHA'],'sourceRuns':sorted(set(x['run'] for x in pin['packs'])),'pinSha256':sha(Path(__file__).with_name('pin.json').read_bytes()),'packs':reports,'actualVisualAcceptance':False};(out/'preflight.json').write_text(json.dumps(v,indent=2)+'\n');print(json.dumps({'status':v['status'],'packs':len(reports),'nativeSheets':sum(x['nativeSheets'] for x in reports)}))

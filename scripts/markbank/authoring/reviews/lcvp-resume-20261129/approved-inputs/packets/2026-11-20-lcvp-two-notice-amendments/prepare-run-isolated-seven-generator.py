#!/usr/bin/env python3
"""Prepared only. Run --execute exclusively through the shared tools/heavy.sh.
Writes copied pinned code, seven-card fixture and outputs below this REVIEW folder.
Never imports or edits code inside an actual lane. No downloads or npm commands.
"""
from pathlib import Path
import argparse,datetime,hashlib,json,os,re,shutil,subprocess,sys,uuid
U=Path(__file__).resolve().parent;P=U.parent.parent;R=U.parent
REPO=Path('/Users/alexlinehan/Documents/Nextstepuni-Russian-Release-20261119')
LCVP=Path('/Users/alexlinehan/Documents/Nextstepuni-LCVP-Release-20261119')
PIN='749f2609bfe556888c4a36bf698e5fc199e6b103'
SHA=lambda b:hashlib.sha256(b).hexdigest()
INPUTS={
 str(R/'2026-11-20-lcvp-five-2026-notices-supported/proposed-cards.json'):'e2d694170d4532935603c6dcdfa537843f39289453a82cf596e17c3b500e8c37',
 str(U/'proposed-cards.json'):'60f8e48f343ada070377df13d792f4623ed15cbf7375f305eebafb58b135556b',
}
EXPECTED_IDS={'lcvp-2026-cl-a8','lcvp-2026-cl-b2ii','lcvp-2026-cl-c2b','lcvp-2026-cl-c4c','lcvp-2026-cl-c4d','lcvp-2015-cl-c5d','lcvp-2024-cl-c4dii'}
ENV={**os.environ,'GIT_OPTIONAL_LOCKS':'0','PYTHONDONTWRITEBYTECODE':'1'}
def command(argv,**kw):return subprocess.run([str(x) for x in argv],env=ENV,check=True,stdout=subprocess.PIPE,stderr=subprocess.PIPE,**kw)
def git(path,*args):return command(['git','-C',path,*args]).stdout
def guard(stage):
 text=command(['pmset','-g','batt']).stdout.decode();m=re.search(r'(\d+)%',text);assert m,text
 percent=int(m.group(1));free=shutil.disk_usage(U).free
 assert percent>25, f'{stage}: battery {percent}% is not above25%'
 assert free>=10*1024**3,f'{stage}: less than10GiB free'
 return {'stage':stage,'at':datetime.datetime.now(datetime.timezone.utc).isoformat(),'batteryText':text,'batteryPercent':percent,'freeBytes':free}
def require_heavy_ancestor():
 lock=Path('/private/tmp/claude-501/nsu-heavy.lock/pid');assert lock.exists(),'Use P/tools/heavy.sh; no lock present'
 holder=int(lock.read_text().strip());pid=os.getppid();chain=[]
 for _ in range(32):
  chain.append(pid)
  if pid<=1:break
  pid=int(command(['ps','-o','ppid=','-p',str(pid)]).stdout.decode().strip())
 assert holder in chain, 'The shared heavy lock is held by another process; do not bypass queue'
 return {'holder':holder,'ancestorChain':chain}
def snapshot(repo):
 index=Path(git(repo,'rev-parse','--git-path','index').decode().strip())
 if not index.is_absolute():index=repo/index
 return {'head':git(repo,'rev-parse','HEAD').decode().strip(),'indexSha256':SHA(index.read_bytes()),'diffSha256':SHA(git(repo,'diff','--binary','HEAD')),'statusSha256':SHA(git(repo,'status','--porcelain=v1','--untracked-files=all'))}
def input_cards():
 cards=[]
 for name,h in INPUTS.items():
  b=Path(name).read_bytes();assert SHA(b)==h,name;cards+=json.loads(b)
 assert len(cards)==7 and {c['id'] for c in cards}==EXPECTED_IDS
 assert sum(c['totalMarks'] for c in cards)==51
 assert all(c['subjectId']=='lcvp' and c['level']=='common' and not c.get('figureKey') and not c.get('labelKey') and 'deferred' not in c['id'] for c in cards)
 return cards
# The ledger callback is intentionally not provisioned: it is a separate full-deck
# reconciliation, and cannot certify a seven-card fixture. build-deck's own card
# validation and source resolution run unchanged. Log its unavailable line plainly.
def sandbox_profile(root):
 esc=str(root).replace('\\','\\\\').replace('"','\\"')
 return f'(version 1) (allow default) (deny network*) (deny file-write*) (allow file-write* (subpath "{esc}"))'
def main():
 ap=argparse.ArgumentParser();ap.add_argument('--execute',action='store_true');args=ap.parse_args()
 if not args.execute:
  print('Prepared only. Read GENERATOR-ISOLATION-PLAN.md. Use tools/heavy.sh with --execute after root schedules it.');return
 lock=require_heavy_ancestor();guards=[guard('after-lock-before-preparation')]
 inventory=U/'seven-generator-input-inventory.json';iv=json.loads(inventory.read_text());assert iv['pin']==PIN
 cards=input_cards();snap={str(x):snapshot(x) for x in [REPO,LCVP]}
 run=U/'generator-isolation'/('run-'+datetime.datetime.now(datetime.timezone.utc).strftime('%Y%m%dT%H%M%SZ')+'-'+uuid.uuid4().hex[:8]);run.mkdir(parents=True);scratch=run/'scratch';scratch.mkdir()
 result={'at':datetime.datetime.now(datetime.timezone.utc).isoformat(),'scope':'Seven-candidate source-generator review only, not app/Atlas/whole-deck clearance.','pin':PIN,'inputHashes':INPUTS,'inventorySha256':SHA(inventory.read_bytes()),'lock':lock,'guards':guards,'laneBefore':snap,'executed':False,'success':False}
 failure=None
 try:
  for info in iv['files']:
   relative=Path(info['path']);assert not relative.is_absolute() and '..' not in relative.parts
   b=git(REPO,'show',PIN+':'+info['path']);assert SHA(b)==info['sha256'] and len(b)==info['bytes']
   target=scratch/relative;target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes(b)
  assert all(not x.is_symlink() for x in scratch.rglob('*'))
  assert json.loads((scratch/'scripts/markbank/card-corrections.json').read_text()).get('lcvp',{})=={}
  assert json.loads((scratch/'scripts/markbank/card-source-bindings.json').read_text()).get('lcvp',{})=={}
  fixture=scratch/'review-seven-cards.json';fixture.write_text(json.dumps(cards,ensure_ascii=False,indent=2)+'\n')
  output=scratch/'components/MarkBank/cards/lcvp';assert not output.exists();output.mkdir(parents=True)
  beforeFiles={str(x.relative_to(scratch)):SHA(x.read_bytes()) for x in scratch.rglob('*') if x.is_file()}
  sandbox=Path('/usr/bin/sandbox-exec');assert sandbox.is_file(),'No OS write/network sandbox available; stop, no weaker fallback.'
  profile=sandbox_profile(scratch);(run/'sandbox-profile.sb').write_text(profile+'\n')
  node=shutil.which('node');assert node,'Node is required';result['node']=command([node,'--version']).stdout.decode().strip()
  guards.append(guard('before-generator'))
  proc=subprocess.run([str(sandbox),'-p',profile,node,str(scratch/'scripts/markbank/build-deck.mjs'),str(fixture)],cwd=scratch,env=ENV,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=120)
  result['executed']=True;(run/'generator.stdout.log').write_bytes(proc.stdout);(run/'generator.stderr.log').write_bytes(proc.stderr);result['generatorExit']=proc.returncode
  assert proc.returncode==0,'Generator command failed; retain logs, no retry.'
  log=proc.stderr.decode();assert 'built 7 cards, dropped 0' in log,log
  assert not any(s in log for s in ['DROPPED ','CORRECTED ','REPAIRED ','OVER CAP ','no paper in the Paper Trail index']),log
  assert 'LEDGER unavailable' in log,'Unexpected whole-deck ledger behavior: inspect before claiming success.'
  module=output/'common.ts';assert module.is_file()
  guards.append(guard('before-generated-output-verification'))
  # Node's own TypeScript stripping; no package installation and no QA overrides.
  js="""const fs=require('node:fs'); const vm=require('node:vm'); const m=require('node:module'); if(typeof m.stripTypeScriptTypes!=='function') throw Error('Node TypeScript stripper unavailable'); const src=fs.readFileSync(process.argv[1],'utf8'); const code=m.stripTypeScriptTypes(src,{mode:'strip'}).replace('export const CARDS','const CARDS'); process.stdout.write(vm.runInNewContext(code+'\\nJSON.stringify(CARDS)',Object.create(null),{timeout:1000}));"""
  check=subprocess.run([str(sandbox),'-p',profile,node,'-e',js,str(module)],cwd=scratch,env=ENV,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=20)
  (run/'output-verification.stderr.log').write_bytes(check.stderr);assert check.returncode==0,check.stderr.decode();generated=json.loads(check.stdout);assert {c['id'] for c in generated}==EXPECTED_IDS and len(generated)==7
  by={c['id']:c for c in generated}
  for c in cards:
   g=by[c['id']]
   for key in ['id','conceptId','topicId','questionText','questionRef','year','level','section','totalMarks','rows','tariffModel']:
    assert g[key]==c[key],(c['id'],key)
   assert g.get('stem','')==c.get('stem','')
   assert g['paperFileid'],c['id']
  (run/'generated-seven-cards.json').write_bytes(check.stdout+b'\n')
  afterFiles={str(x.relative_to(scratch)):SHA(x.read_bytes()) for x in scratch.rglob('*') if x.is_file()}
  changed={n for n in set(beforeFiles)|set(afterFiles) if beforeFiles.get(n)!=afterFiles.get(n)}
  assert changed=={'components/MarkBank/cards/lcvp/common.ts','components/MarkBank/cards/sizes.json'},changed
  oldSizes=json.loads(git(REPO,'show',PIN+':components/MarkBank/cards/sizes.json'));newSizes=json.loads((scratch/'components/MarkBank/cards/sizes.json').read_text())
  assert newSizes['lcvp']=={'common':7};assert {k:v for k,v in oldSizes.items() if k!='lcvp'}=={k:v for k,v in newSizes.items() if k!='lcvp'}
  result.update(success=True,built=7,dropped=0,marks=51,generatedFieldsExactlyMatchCandidate=True,allPaperBindingsPresent=True,scratchWrites=sorted(changed),generatorMetadataNote='Generator emits its existing fixed QA metadata; this review does not grant runtime/Atlas/production clearance.',wholeDeckLedger='Intentionally unavailable in minimal seven-card fixture. Not a reconciliation pass.')
 except BaseException as exc:
  failure=exc;result['failure']=repr(exc)
 finally:
  result['laneAfter']={str(x):snapshot(x) for x in [REPO,LCVP]};result['laneSnapshotsUnchanged']=result['laneAfter']==snap
  result['inputHashesUnchanged']=all(SHA(Path(n).read_bytes())==h for n,h in INPUTS.items())
  if not result['laneSnapshotsUnchanged'] or not result['inputHashesUnchanged']:
   result['success']=False;result['preservationFailure']='Observed input/lane snapshot difference. Do not restore or retry automatically; report to root.'
  (run/'result.json').write_text(json.dumps(result,indent=2)+'\n')
  print(json.dumps({'result':str(run/'result.json'),'success':result['success'],'failure':result.get('failure'),'preservationFailure':result.get('preservationFailure')}))
 if failure is not None:raise failure
 assert result['success']
if __name__=='__main__':main()

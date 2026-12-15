"""Generate a review-only app worktree. This branch is never a release branch."""
import copy,hashlib,json,os,shutil,subprocess,sys
from pathlib import Path
O=Path(__file__).parent
cfg=json.loads((O/'isolated-preview.json').read_text());R=Path(cfg['root']);os.chdir(R)
assert R.name=='pc-live-preview-20261215'
assert subprocess.check_output(['git','branch','--show-current'],text=True).strip()==cfg['branch']
assert subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip()==cfg['base']
S=O/'preview-generation';S.mkdir(exist_ok=True)
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def run(name,args):
 assert shutil.disk_usage(R).free>=8*1024**3
 marker=S/(name+'.done.json')
 if marker.exists(): print('Retained completed',name,flush=True);return
 print('Starting',name,flush=True)
 with (S/(name+'.log')).open('w') as f:subprocess.run(args,stdout=f,stderr=subprocess.STDOUT,check=True)
 marker.write_text(json.dumps({'command':args,'logSha256':sha(S/(name+'.log'))},indent=2)+'\n')
accept=json.loads((O/'live-source-trial-accepted.json').read_text())
if not (S/'patches.done.json').exists():
 for name,expected in accept['files'].items():assert sha(R/name)==expected['beforeSha256'],name
 for patch in ['reader-live-repairs.patch','live-repair-ledgers.patch']:
  subprocess.run(['git','apply','--check',str(O/patch)],check=True)
 for patch in ['reader-live-repairs.patch','live-repair-ledgers.patch']:
  subprocess.run(['git','apply',str(O/patch)],check=True)
 for name,expected in accept['files'].items():assert sha(R/name)==expected['afterSha256'],name
 (S/'patches.done.json').write_text(json.dumps(accept['files'],indent=2)+'\n')
for year in [2025,2026]:
 for level in ['hl','ol']:run(f'writer-{year}-{level}',[sys.executable,'scripts/markbank/authoring/pc_all.py',str(year),level,'--write'])
auth='scripts/markbank/authored/physics-and-chemistry.json'
base={c['id']:c for c in json.loads(subprocess.check_output(['git','show','HEAD:'+auth]))}
actual={c['id']:c for c in json.loads((R/auth).read_text())}
expected={**base,**{c['id']:c for c in json.loads((O/'ledger-trial-cards.json').read_text())}}
assert actual==expected,'Actual source writer differs from the accepted trial'
assert len(actual)==4209
changed={k for k in actual if actual[k]!=base[k]};assert len(changed)==101,len(changed)
for cid in changed:
 for k in ['id','conceptId','rows','totalMarks','tariffModel']:assert actual[cid][k]==base[cid][k]
fig_receipt=json.loads((O/'formula-figure-review/receipt.json').read_text())
for cid,v in fig_receipt.items():
 image=R/'public/exam-figures/physics-and-chemistry/markbank'/('physics-and-chemistry-'+cid[3:]+'-paper.png')
 assert sha(image)==v['imageSha256'],('Source figure differs',cid)
run('deck',['node','scripts/markbank/build-deck.mjs',auth])
choices_file=R/'scripts/markbank/pictures/page-choices.json'
if not (S/'choices.done.json').exists():
 choices=json.loads(choices_file.read_text());props=json.loads((O.parent/'live-cut-review/accepted-proposals.json').read_text())
 removals=json.loads((O.parent/'live-cut-review/picture-removal-plan.json').read_text())
 assert len(props)==61 and len(removals)==41 and not set(props)&set(removals)
 choices.update(props)
 for cid in set(removals)|set(fig_receipt):choices.pop(cid,None)
 choices_file.write_text(json.dumps(choices,indent=2,ensure_ascii=False)+'\n')
 (S/'choices.done.json').write_text(json.dumps({'sha256':sha(choices_file),'replacements':61,'removalTargets':41},indent=2)+'\n')
run('pictures',[sys.executable,'scripts/markbank/pictures/build.py','--subject','physics-and-chemistry','--jobs','1','--report',str(S/'picture-report.json')])
run('picture-verify',[sys.executable,'scripts/markbank/pictures/verify.py'])
def expanded(d):
 return {cid:{'printedWords':cid in d.get('printedWords',[]),'entries':[[e[0],[d['cuts'][i] for i in e[1]],{p:d['previews'][i] for p,i in e[2].items()} if len(e)>2 else {}] for e in entries]} for cid,entries in d['cards'].items()}
cut_path='components/MarkBank/cards/pictures/physics-and-chemistry.json'
before=expanded(json.loads(subprocess.check_output(['git','show','HEAD:'+cut_path])));after=expanded(json.loads((R/cut_path).read_text()))
capture=json.loads((O.parent/'capture-samples/PCLIVE.json').read_text());targets={v['card'] for v in capture['cards']}
unexpected=[cid for cid in set(before)|set(after) if cid not in targets and before.get(cid)!=after.get(cid)]
(S/'cut-comparison.json').write_text(json.dumps({'unexpectedChanges':unexpected,'beforeStacks':len(before),'afterStacks':len(after)},indent=2)+'\n')
assert not unexpected,unexpected
paths=[auth,'components/MarkBank/cards/physics-and-chemistry/higher.ts','components/MarkBank/cards/physics-and-chemistry/ordinary.ts',cut_path,'components/MarkBank/figures-physics-and-chemistry.json']
(S/'generation-complete.json').write_text(json.dumps({'purpose':'Local app review only; never merge preview branch','cards':4209,'sourceRepairs':101,'otherCardsUnchanged':4108,'sourceHashes':{p:sha(R/p) for p in paths},'unexpectedCutChanges':unexpected,'bookletAccessPending':True,'independentFilingPending':True},indent=2)+'\n')
print('Isolated preview generation complete. App review and release work remain.',flush=True)

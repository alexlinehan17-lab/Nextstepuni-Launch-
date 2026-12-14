import pathlib,subprocess,json,hashlib,datetime,re
root=pathlib.Path('.');out=root/'scripts/markbank/audit-20261130/combined-release-20261203'
athens='37894721286229b67030d0c8714ca5fb57105e65';business='65979e789a1ac25ef560b84886d71999b5baf035'
sha=lambda b:hashlib.sha256(b).hexdigest();git=lambda ref,p:subprocess.check_output(['git','show',ref+':'+p]);bindings=[]
def reverse_exact_patch(current,commit,path):
 patch=subprocess.check_output(['git','diff',commit+'^',commit,'--',path],text=True)
 hunks=[];active=None
 for line in patch.splitlines(keepends=True):
  if line.startswith('@@'):active=[];hunks.append(active)
  elif active is not None and line[:1] in [' ','+','-']:active.append(line)
 for hunk in hunks:
  old=''.join(l[1:] for l in hunk if l[:1] in [' ','-']);new=''.join(l[1:] for l in hunk if l[:1] in [' ','+'])
  assert current.count(new)==1,(path,'exact complete hunk',new[:100]);current=current.replace(new,old,1)
 return current,sha(patch.encode()),len(hunks)
for path,commit in [('components/MarkBank/SessionScreen.tsx','8caf5f6b0104aac414e985fb748b0cac5ac87565'),('scripts/markbank/build-deck.mjs','0b3f27654f4041ab89508e761b7686ebab6798ac'),('types/markBank.ts','9056fd6612b82689a29d0ed19ec1d7c4d30f71a3')]:
 current=(root/path).read_bytes();reverted,patchHash,hunks=reverse_exact_patch(current.decode(),commit,path)
 assert reverted.encode()==git(athens,path),path
 bindings.append({'path':path,'sha256':sha(current),'exactReviewedAthensPlusPatch':commit,'patchSha256':patchHash,'exactHunks':hunks})
for path in ['components/MarkBank/BusinessRubricPanel.tsx','components/MarkBank/businessRubric.ts','components/MarkBank/cards/business/rubric.ts','components/MarkBank/cards/business/rubric-authored.json','components/MarkBank/cards/business/deferred-authored.json']:
 b=(root/path).read_bytes();assert b==git(business,path);bindings.append({'path':path,'sha256':sha(b),'exactReviewedHead':business})
for commit,paths in [('0b3f27654f4041ab89508e761b7686ebab6798ac',['scripts/markbank/sourceMaterialRegions.mjs','test/markBankSourceRegions.test.ts']),('07da2672e07dfffc98aaa58bed8f5ef6cd2f444a',['.github/workflows/markbank-serving.yml','scripts/markbank/serving-audit/approved-data-overlay-validation-20261203.json','scripts/markbank/serving-audit/approved-provenance.test.mjs','scripts/markbank/serving-audit/prepare-atlas-approved-design.mjs']),(athens,['utils/markBankPublishedAllocations.mjs','test/fixtures/classicalPublishedAllocations2011.json'])]:
 for path in paths:
  b=(root/path).read_bytes();assert b==git(commit,path);bindings.append({'path':path,'sha256':sha(b),'exactReviewedHead':commit})
frame=json.loads(git(athens,'scripts/markbank/authoring/reviews/classical-2011-higher-athens-allocations-20261203/canonical-to-approved-fixtures.json'))['productionFrameUnchanged'];frames=[]
for f in frame:
 p=f['file']
 if f['presentInProductionBase']:assert (root/p).read_bytes()==git(athens,p)
 else:assert not (root/p).exists()
 frames.append({'path':p,'present':f['presentInProductionBase'],'exactReviewedProduction':True})
receipt={'at':datetime.datetime.now(datetime.timezone.utc).isoformat(),'status':'PASS_EXACT_DISJOINT_REVIEWED_IMPLEMENTATIONS_AND_FRAME','athens':athens,'business':business,'bindings':bindings,'frame':frames,'scope':'Merged Session has only exact reviewed Music hunk atop exact reviewed314 Athens implementation; merged types only reviewed Business extension; compiler only reviewed crop guard atop current Classical compiler. No CSS/frame changes or QA/design branch merged. Whole source/runtime and CI remain separate.'}
(out/'component-provenance.json').write_text(json.dumps(receipt,indent=2)+'\n');print(json.dumps({'bindings':len(bindings),'frames':len(frames),'sha256':sha((out/'component-provenance.json').read_bytes())}))

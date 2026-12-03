from pathlib import Path
import subprocess,json,hashlib,datetime
root=Path('/Users/alexlinehan/Documents/Nextstepuni-Classical-2023-Labels-20261203')
ext=Path(__file__).parent; review=root/'scripts/markbank/authoring/reviews/classical-2011-higher-athens-allocations-20261203'
qa='d087747320e45c020759a496e2ad38faa4116b2d';source='31472fa911ddff66b4f76e8c5f96884cc948c650';base='15743d043ea063f4662ceb4dc4f322bb800184b6'
get=lambda spec:subprocess.check_output(['git','show',spec],cwd=root)
sha=lambda b:hashlib.sha256(b).hexdigest()
i=json.loads(get(qa+':conditional-review-inputs/integration.json'));assert sha(get(qa+':conditional-review-inputs/integration.json'))=='11d05dbcebba171d6b2c71b8936d611d3bf9f07bb1e71ecb3734cb928082bf0c'
expected=json.loads(get(qa+':conditional-review-inputs/cards.json'));assert sha(get(qa+':conditional-review-inputs/cards.json'))==i['cardsSha256']
js="const fs=require('node:fs'),vm=require('node:vm'),ts=require(process.cwd()+'/node_modules/typescript');const exports={};vm.runInNewContext(ts.transpileModule(fs.readFileSync('components/MarkBank/cards/classical-studies/higher.ts','utf8'),{compilerOptions:{module:ts.ModuleKind.CommonJS,target:ts.ScriptTarget.ES2022}}).outputText,{exports});process.stdout.write(JSON.stringify(exports.CARDS));"
actual=json.loads(subprocess.check_output(['node','-e',js],cwd=root));selected=[]
for card in expected:
 c=next(x for x in actual if x['id']==card['id']);assert c==card,card['id'];selected.append(c)
assert len(selected)==5
product=[]
for p in ['components/MarkBank/SessionScreen.tsx','utils/markBankPublishedAllocations.mjs','test/fixtures/classicalPublishedAllocations2011.json']:
 assert sha((root/p).read_bytes())==i['source'][p];assert (root/p).read_bytes()==get(source+':'+p);product.append({'file':p,'sha256':sha((root/p).read_bytes()),'exactImplementation314':True})
# Preserve later main's unrelated scheme-owned unpriced-section support.
p='types/markBank.ts';prior=get(base+':'+p).decode();changed=prior.replace('Reviewed complete-account split, without a price for each event in its','Reviewed complete-response split, without a price for each example in its').replace('Parts quote the three printed maxima; their integer choices are','Parts quote two to four printed maxima; their integer choices are').replace('unpriced and above all three controls.','unpriced and above all allocation controls.')
assert changed.encode()==(root/p).read_bytes();assert all(not c.get('unpricedSection')for c in selected)
product.append({'file':p,'sha256':sha((root/p).read_bytes()),'exactCurrentBasePlusThreeReviewedCommentReplacements':True,'differenceFrom314':'Only previously accepted main unpricedSection allocationSource scheme support; none of these five canonical cards uses unpricedSection.'})
for p,h in i['frame'].items():assert sha(get(qa+':'+p))==h
for p,h in i['application'].items():assert sha(get(qa+':'+p))==h
productionFrame=[]
for p in i['frame']:
 present=bool(subprocess.check_output(['git','ls-tree',base,'--',p],cwd=root).strip())
 if present:
  b=(root/p).read_bytes() if (root/p).is_file() else get('HEAD:'+p)
  assert b==get(base+':'+p),p+' production frame altered'
 else:
  assert not(root/p).exists() and not subprocess.check_output(['git','ls-tree','HEAD','--',p],cwd=root).strip()
 productionFrame.append({'file':p,'presentInProductionBase':present,'unchanged':True})
sourceOverlay=json.loads(get(qa+':conditional-review-inputs/published-allocation-overlay.json'))
for p in ['components/MarkBank/SessionScreen.tsx','types/markBank.ts']:
 b=get(i['qaBaseline']+':'+p).decode()
 for h in sourceOverlay['hunks']:
  if h['file']==p:assert b.count(h['old'])==1;b=b.replace(h['old'],h['new'])
 assert b.encode()==get(qa+':'+p)
proof={'at':datetime.datetime.now(datetime.timezone.utc).isoformat(),'status':'EXACT_FIVE_CANONICAL_FIXTURES_AND_SHARED_IMPLEMENTATION_BIND_TO_ACCEPTED_APPROVED_UI','base':base,'sharedImplementation':source,'approvedQa':qa,'approvedFrame':i['approvedFrame'],'canonicalFixtures':[{ 'id':c['id'],'completeObjectExact':True}for c in selected],'applicationBinding':product,'approvedFrameFilesVerified':24,'productionFrameUnchanged':productionFrame,'exactApprovedOverlayHunks':len(sourceOverlay['hunks']),'approvedOwnerWholeSha256':'727f245e170184c207827895339c62a4c221a925ff5490589d880dd2a8e83db7','independentWholeSha256':'735d264bc63e7432d28135c2a22a06c099c7fed20d3897e6dd63f2bcd08f7d87','scope':'All four imported canonical cards plus unchanged2010 control are complete-object identical to accepted40-case artifact. All1434captures/190owner actual sheets/32peeractualcaptures already rehashed. No new screenshot or own wholevisual inspection claimed; accepted shared-owner whole evidence is inherited by exact card/control/frame binding.','remaining':'Immutable integration commit binding, independent runtime/approved evidence reconciliation, final carrier latestmain/CI/production andowner+peer live.'}
(review/'canonical-to-approved-fixtures.json').write_text(json.dumps(proof,indent=2)+'\n')
(review/'canonical-five-fixtures.json').write_text(json.dumps(selected,ensure_ascii=False,indent=2)+'\n')
print(json.dumps(proof,indent=2))

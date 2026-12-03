from pathlib import Path
import subprocess, json, hashlib, shutil, datetime

root=Path('/Users/alexlinehan/Documents/Nextstepuni-Classical-Source-Contracts-20261203')
external=Path(__file__).parent
review=root/'scripts/markbank/authoring/reviews/classical-2011-higher-athens-20261203'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
base='8b4e075be6359d1dea6a24157b0956c31d063fc6'
assert subprocess.check_output(['git','rev-parse','HEAD'],cwd=root,text=True).strip()==base
initial=external/'checks/initial';successor=external/'checks/preservation-successor'
first=[json.loads(line) for line in (initial/'union-check-exits.jsonl').read_text().splitlines()]
second=[json.loads(line) for line in (successor/'union-check-exits.jsonl').read_text().splitlines()]
assert len(first)==7 and [x['exitCode'] for x in first]==[0,0,0,0,120,0,1]
assert len(second)==4 and [x['exitCode'] for x in second]==[0,0,0,2]
dependency=external/'checks/dependency-successor'
third=[json.loads(line) for line in (dependency/'union-check-exits.jsonl').read_text().splitlines()]
assert len(third)==2 and all(x['exitCode']==0 for x in third)
assert '3 failed | 889 passed | 1 skipped (893)' in (initial/'union-tests.log').read_text()
assert '138 passed (138)' in (successor/'union-tests.log').read_text()
assert '1 passed (1)' in (successor/'union-tests.log').read_text()
for folder in [initial,successor]:
    aliases=json.loads((folder/'runtime-fixtures-union.json').read_text())['aliases']
    assert all(not Path(x['local']).is_symlink() for x in aliases)
    assert json.loads((folder/'sparse-alias-restoration.json').read_text())['restoredSparseFlags']>0
measure=json.loads((initial/'union-measurement.json').read_text())
assert (measure['cards'],measure['covered'],measure['excluded'],measure['open'])==(733,767,9,1823)
assert not measure['orphans'] and not measure['unparsed']
proof=json.loads((review/'preservation-proof.json').read_text())
assert proof['allPreviousCompleteObjectsAndOrderExact'] and proof['previousFilingsPreserved']==731 and proof['exactSourceAdditions']==2
for item in json.loads((review/'source-manifest.json').read_text()):assert sha(review/item['file'])==item['sha256']
guard='test/markBankCardPreservation.test.ts'
old=subprocess.check_output(['git','show',base+':'+guard],cwd=root,text=True)
expected=old.replace('const classicalReviewedAdditionIds = new Set([','const classicalReviewedAdditionIds = new Set([\n  \'clas-2011-hl-t1iia\', \'clas-2011-hl-t1iib\',',1).replace('expect(CLAS_HIGHER).toHaveLength(333);','expect(CLAS_HIGHER).toHaveLength(335);',1)
assert (root/guard).read_text()==expected
unchanged=['components/MarkBank/SessionScreen.tsx','types/markBank.ts','utils/markBankPublishedAllocations.mjs','utils/markBankConditionalMarks.mjs','components/MarkBank/cards/classical-studies/ordinary.ts','scripts/markbank/build-deck.mjs']
for path in unchanged:assert (root/path).read_bytes()==subprocess.check_output(['git','show',base+':'+path],cwd=root),path
destination=review/'local-checks';destination.mkdir(exist_ok=False)
for folder in [initial,successor,dependency]:shutil.copytree(folder,destination/folder.name)
logs=[{'file':str(p.relative_to(destination)),'sha256':sha(p)}for p in sorted(destination.rglob('*.log'))]
assert len(logs)==13
receipt={'at':datetime.datetime.now(datetime.timezone.utc).isoformat(),'status':'LOCAL_SOURCE_RUNTIME_CHECKS_PASS_PENDING_INDEPENDENT_AND_VISUAL','base':base,'canonicalCards':733,'higher':335,'ordinary':398,'sourceAdditions':2,'all731PreviousFullObjectsOrderAndFilingsExact':True,'allOtherDecksUnchanged':True,'sharedControlsAndFrameUnchanged':unchanged,'tests':{'distinctPassed':892,'suites':31,'existingSkipped':1,'initialPassed':889,'initialFailed':3,'affectedSuccessorPassed':138,'atlasPresenceSeparatePassed':1},'failureReconciliation':'Only three preservation expectations failed because the two reviewed new IDs had not been added to the existing explicit additions allowlist. Added precisely those two IDs and updated Higher count333 to335; all historical identity hashes and frozen counts remain exact. No product/source change. Initial raw failure retained; affected138 pass.','environmentCorrection':'Reused worktree lacked Functions node_modules. Thirteen TS2307 module errors retained; identical functions package/lock verified against original installed worktree, local dependency symlink restored. No source/dependency manifest change; onlytesttypes/lint rerun.', 'applicationTypes':'PASS8GiB','testTypes':'PASS12GiB','lint':'PASS','dropped':0,'orphans':0,'unparsed':0,'coverage':{'covered':767,'excluded':9,'open':1823},'sourceArtifactsRehashed':64,'sourceAcceptedSha256':'22da3637d9ef10160b398f1e639a6bd3c071c7a4b5f525a3fb1c5ea0440c192f','rawLogs':logs,'remaining':'Independent runtime, approved full four-mode visual review, finalmain/latestCI and serialized live. Four other2011 allocations absent pending sharedcontrol extension.'}
(destination/'acceptance.json').write_text(json.dumps(receipt,indent=2)+'\n')
shutil.copy2(__file__,destination/'finalize-local.py')
print(json.dumps({'acceptanceSha256':sha(destination/'acceptance.json'),'rawLogs':len(logs),'tests':892,'suites':31,'skipped':1},indent=2))

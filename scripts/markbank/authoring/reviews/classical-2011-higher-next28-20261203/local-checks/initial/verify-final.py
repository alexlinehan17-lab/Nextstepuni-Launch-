from pathlib import Path
import json,subprocess,hashlib,datetime,shutil
root=Path('/Users/alexlinehan/Documents/Nextstepuni-Classical-2023-Labels-20261203')
base=Path(__file__).parent
external=Path('/Users/alexlinehan/Documents/NextStepUni-MarkBank-Lanes-20261104/REVIEW/classical-additions-release-20261202')
review=root/'scripts/markbank/authoring/reviews/classical-2011-higher-next28-20261203'
assert shutil.disk_usage(root).free>=8*1024**3
battery=subprocess.check_output(['pmset','-g','batt'],text=True)
import re
assert 'AC Power' in battery or int(re.search(r'(\d+)%',battery).group(1))>=25, 'Battery below shared heavy-work guard'

tree=subprocess.check_output(['git','ls-files','-s','examiner-reports','public/exam-figures','public/paper-anchors'],cwd=root,text=True)
blobs={line.split('\t',1)[1]:line.split()[1] for line in tree.splitlines()}
restored=[];aliases=[]
proc=subprocess.Popen(['git','cat-file','--batch'],cwd=root,stdin=subprocess.PIPE,stdout=subprocess.PIPE)
def restore(name):
    p=root/name;oid=blobs[name]
    if p.is_file():
        data=p.read_bytes();assert hashlib.sha1(b'blob '+str(len(data)).encode()+b'\0'+data).hexdigest()==oid,name
        return
    assert not p.exists() and not p.is_symlink(),name
    proc.stdin.write((oid+'\n').encode());proc.stdin.flush();head=proc.stdout.readline().decode().split();assert head[1]=='blob';size=int(head[2]);data=proc.stdout.read(size);assert proc.stdout.read(1)==b'\n'
    assert hashlib.sha1(b'blob '+str(len(data)).encode()+b'\0'+data).hexdigest()==oid
    p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(data);restored.append({'path':name,'gitBlob':oid,'bytes':size})
for entry in json.loads((external/'temples-local-fixtures.json').read_text())['aliases']:
    rel=Path(entry['local']).relative_to('/Users/alexlinehan/Documents/Nextstepuni-Classical-2010-Higher-20261202');local=root/rel;target=Path(entry['target'])
    if local!=target and not local.exists() and not local.is_symlink():
        validTarget = target.is_dir()
        for item in entry['verifiedFiles']:
            name=item['path'];candidate=target/Path(name).relative_to(rel)
            if not candidate.is_file():validTarget=False;break
            data=candidate.read_bytes()
            if hashlib.sha1(b'blob '+str(len(data)).encode()+b'\0'+data).hexdigest()!=blobs[name]:validTarget=False;break
        if not validTarget:
            for item in entry['verifiedFiles']:restore(item['path'])
            continue
        local.parent.mkdir(parents=True,exist_ok=True);local.symlink_to(target,target_is_directory=True);aliases.append({'local':str(local),'target':str(target),'verifiedFiles':len(entry['verifiedFiles'])})
    else:
        for item in entry['verifiedFiles']:restore(item['path'])
paperTarget=Path('/Users/alexlinehan/Documents/Nextstepuni-Classical-Ordinary-Grid-20261201/examiner-reports/classical-studies/papers').resolve()
paperLocal=root/'examiner-reports/classical-studies/papers'
for entry in json.loads((Path('/Users/alexlinehan/Documents/NextStepUni-MarkBank-Lanes-20261104/REVIEW/classical-authorized-repairs-20261202/paper-fixture-snapshot.json')).read_text())['files']:
 assert hashlib.sha256((paperTarget/entry['name']).read_bytes()).hexdigest()==entry['sha256']
assert not paperLocal.exists() and not paperLocal.is_symlink()
paperLocal.parent.mkdir(parents=True,exist_ok=True);paperLocal.symlink_to(paperTarget,target_is_directory=True)
aliases.append({'local':str(paperLocal),'target':str(paperTarget),'verifiedFiles':len(list(paperTarget.iterdir()))})
restore('examiner-reports/README.md')
for name in json.loads((external/'local-dcg-anchor-restoration.json').read_text())['restoredPaths']:restore(name)
restore('public/exam-figures/agricultural-science/markbank/agricultural-science-2025-HL-q1a-only-20261201.png')
proc.stdin.close();assert proc.wait()==0
(base/'runtime-fixtures-union.json').write_text(json.dumps({'at':datetime.datetime.now(datetime.timezone.utc).isoformat(),'aliases':aliases,'restoredRegularFiles':restored,'allCurrentGitBlobVerified':True},indent=2)+'\n')
print('Verified fixtures:',len(aliases),'aliases;',len(restored),'exactGitfiles;',sum(x['bytes'] for x in restored),'bytes',flush=True)

tests=['test/agriculturalScienceAuditSources.test.tsx', 'test/agriculturalScienceBreedsBoundary.test.tsx', 'test/classicalSourceApproved2023To2025.test.tsx', 'test/conditionalAssessment.test.tsx', 'test/markBankCardPreservation.test.ts', 'test/curriculumRegistry.test.ts', 'test/markBankDeck.test.ts', 'test/classical2023OrdinaryGuidance.test.tsx', 'test/classical2023OrdinaryLabels.test.tsx', 'test/classicalStudiesExamTopics.test.ts', 'test/markBankCoverage.test.ts', 'test/numericAssessmentCompleteness.test.tsx', 'test/classicalNumericAssessmentCompleteness.test.tsx', 'test/markBankPublishedAllocations.test.tsx', 'test/listeningStudioMarkBank.test.tsx', 'test/atlasQuestionAliases.test.tsx', 'test/listeningStudio.smoke.test.tsx', 'test/markBankMediaAvailability.test.tsx', 'test/constructionMixedCredit.test.tsx', 'test/germanRouteLocks.test.tsx', 'test/languagePointCredit.test.tsx', 'test/politicsOwnQuestions.test.tsx', 'test/russianVisibleGuidance.test.tsx', 'test/classical2010HigherAthens.test.tsx']
tests=sorted(set(tests+['test/markBankPublishedAllocations2011.test.tsx','test/classical2011HigherAthensAllocations.test.tsx']+[str(p.relative_to(root)) for p in (root/'test').glob('classical*.test.*')]+['test/classical2011HigherAthens.test.tsx','test/classicalSourceApprovedSixteen.test.tsx','test/conditionalUnitCountYears.test.tsx','test/classicalSourceApprovedFollowup.test.tsx','test/conditionalAssessment2024.test.tsx','test/conditionalUnitCount.test.tsx','test/studyclixQuestionParity.test.ts']))
steps=[('deck',['node','scripts/markbank/build-deck.mjs','scripts/markbank/authored/classical-studies.json'],[0]),('atlas',['node','scripts/atlas-model/build-ask-topics.mjs','classical-studies'],[0]),('showcase',['node','scripts/build-subject-showcase.mjs'],[0]),('baseline',['python3','scripts/markbank/authoring/reconcile.py','classical-studies','--baseline','write','--json',str(base/'union-measurement.json')],[120]),('atlas-presence',['env','ATLAS_MISSES_WRITE=1','npx','--no-install','vitest','run','test/atlasModelChecks.test.ts','-t','runs both checks across every subject','--maxWorkers=1'],[0]),('parity-regenerate',['env','STUDYCLIX_MODEL_DIFFERENCES_WRITE=1','STUDYCLIX_MODEL_REFILED=classical-studies','npx','--no-install','vitest','run','test/studyclixQuestionParity.test.ts','--maxWorkers=1'],[0,1]),('tests',['npx','--no-install','vitest','run',*tests,'--maxWorkers=1'],[0]),('application-types',['env','NODE_OPTIONS=--max-old-space-size=8192','npm','run','typecheck'],[0]),('test-types',['env','NODE_OPTIONS=--max-old-space-size=12288','npm','run','typecheck:test'],[0]),('lint',['npx','--no-install','eslint','test/classical2011HigherNextBatch.test.tsx','test/classical2011HigherAthensAllocations.test.tsx','test/markBankPublishedAllocations2011.test.tsx','types/markBank.ts','utils/markBankPublishedAllocations.mjs','test/classical2011HigherAthens.test.tsx','test/classicalSourceApprovedSixteen.test.tsx','test/conditionalUnitCountYears.test.tsx','test/classicalSourceApprovedFollowup.test.tsx','test/conditionalAssessment2024.test.tsx','test/conditionalUnitCount.test.tsx','test/classicalSourceApproved2023To2025.test.tsx','test/conditionalAssessment.test.tsx','components/MarkBank/SessionScreen.tsx','utils/markBankConditionalMarks.mjs'],[0])]
steps.insert(3, ('full-object-proof',['node','scripts/markbank/authoring/reviews/classical-2011-higher-next28-20261203/verify-preservation.cjs','db678e832810f2e8ba4e488feb3af84127b40e0b'],[0]))

try:
 for name,cmd,allowed in steps:
    assert shutil.disk_usage(root).free>=8*1024**3
    log=base/('union-'+name+'.log')
    with log.open('w') as stream:result=subprocess.run(cmd,cwd=root,stdout=stream,stderr=subprocess.STDOUT)
    with (base/'union-check-exits.jsonl').open('a') as stream:stream.write(json.dumps({'at':datetime.datetime.now(datetime.timezone.utc).isoformat(),'step':name,'exitCode':result.returncode})+'\n')
    print(name,result.returncode,flush=True)
    if name == 'deck': assert re.search(r'dropped[^\n]*\b0\b',log.read_text(),re.I), 'Compiler dropped a card'
    if result.returncode not in allowed:
        print(log.read_text()[-7000:],flush=True);raise SystemExit(result.returncode)
finally:
 for entry in aliases:
    p=Path(entry['local']);assert p.is_symlink() and p.resolve()==Path(entry['target']).resolve();p.unlink()
 print('Removed only',len(aliases),'own temporary aliases; targets retained',flush=True)

 # Reinstate the sparse state of only the verified temporary source aliases.
 prefixes=[str(Path(entry['local']).relative_to(root))+'/' for entry in aliases]
 missing=[name for name in blobs if any(name.startswith(prefix) for prefix in prefixes) and not (root/name).exists()]
 if missing:
  subprocess.run(['git','update-index','--skip-worktree','--stdin'],input='\n'.join(missing)+'\n',text=True,cwd=root,check=True)
 (base/'sparse-alias-restoration.json').write_text(json.dumps({'restoredSparseFlags':len(missing),'scope':'Only absent files beneath own temporary alias paths; target bytes were verified against original index blobs before all checks.'},indent=2)+'\n')

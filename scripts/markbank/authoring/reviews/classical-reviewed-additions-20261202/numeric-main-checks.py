from pathlib import Path
import subprocess,json,shutil,datetime,sys
r=Path('scripts/markbank/authoring/reviews/classical-reviewed-additions-20261202')
main='809a31e063b3a1290edac3d853408610e9dcdea5'
assert shutil.disk_usage('.').free >= 8*1024**3, 'below 8GiB guard'
steps=[('canonical',['python3',str(r/'run-generation.py'),main,'numeric-main']),('tests',['npx','--no-install','vitest','run','test/markBankCardPreservation.test.ts','test/curriculumRegistry.test.ts','test/classicalStudiesExamTopics.test.ts','test/markBankCoverage.test.ts','test/subjectShowcase.test.ts','test/japaneseAnswerServing.test.ts','test/lithuanianAnswerServing.test.ts','test/markBankAssessmentStates.test.tsx','test/markBankNoticeRow.test.tsx','--maxWorkers=1']),('types',['npm','run','typecheck:test']),('final-source',['node',str(r/'verify.mjs'),'--baseline-ref',main])]
for name,cmd in steps:
 if '--retry-types' in sys.argv and name in ['canonical','tests']: continue
 if '--retry-types' in sys.argv: name += '-retry'
 with (r/('numeric-main-check-'+name+'.log')).open('w') as f: p=subprocess.run(cmd,stdout=f,stderr=subprocess.STDOUT)
 with (r/'numeric-main-checks-exits.jsonl').open('a') as f:f.write(json.dumps({'at':datetime.datetime.now(datetime.timezone.utc).isoformat(),'step':name,'exitCode':p.returncode})+'\n')
 print(name,p.returncode,flush=True)
 if p.returncode: print((r/('numeric-main-check-'+name+'.log')).read_text()[-6000:]);raise SystemExit(p.returncode)
changed=subprocess.check_output(['git','diff','--name-only','723187026853809ae985a90e939676ff634baa01',main],text=True).splitlines()
for p in changed:
 assert subprocess.check_output(['git','show',main+':'+p])==Path(p).read_bytes(),p
receipt={'at':datetime.datetime.now(datetime.timezone.utc).isoformat(),'main':main,'incomingFilesExactMain':changed,'all625AuthoredRuntimeAndJoinsExactReviewedSources':True,'all516OriginalFullObjectsPreserved':True,'checks':'numeric-main-checks-exits.jsonl','releaseAcceptance':False,'liveVerified':False}
(r/'numeric-main-integration.json').write_text(json.dumps(receipt,indent=2)+'\n')

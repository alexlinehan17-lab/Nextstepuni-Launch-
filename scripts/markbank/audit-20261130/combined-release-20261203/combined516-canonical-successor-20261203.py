import pathlib,subprocess,json,hashlib,datetime,shutil,time,re
root=pathlib.Path('/Users/alexlinehan/Nextstepuni-MarkBank-Business-Release-20261203');out=root/'scripts/markbank/audit-20261130/combined-release-20261203';logs=out/'canonical';logs.mkdir(exist_ok=True)
assert shutil.disk_usage(root).free>8*1024**3
steps=[('classical-deck',['node','scripts/markbank/build-deck.mjs','scripts/markbank/authored/classical-studies.json'],[0]),('business-deck',['node','scripts/markbank/build-deck.mjs','scripts/markbank/authored/business.json','--allow-incomplete-business-review'],[0]),('atlas',['node','scripts/atlas-model/build-ask-topics.mjs','classical-studies','business'],[0]),('showcase',['node','scripts/build-subject-showcase.mjs'],[0]),('classical-baseline',['python3','scripts/markbank/authoring/reconcile.py','classical-studies','--baseline','write','--json',str(logs/'classical-measurement.json')],[120]),('business-baseline',['python3','scripts/markbank/authoring/reconcile.py','business','--baseline','write','--json',str(logs/'business-measurement.json')],[0]),('atlas-presence',['env','ATLAS_MISSES_WRITE=1','node','--max-old-space-size=6144','node_modules/vitest/vitest.mjs','run','test/atlasModelChecks.test.ts','-t','runs both checks across every subject','--maxWorkers=1'],[0]),('parity',['env','STUDYCLIX_MODEL_DIFFERENCES_WRITE=1','STUDYCLIX_MODEL_REFILED=classical-studies','node','--max-old-space-size=6144','node_modules/vitest/vitest.mjs','run','test/studyclixQuestionParity.test.ts','--maxWorkers=1'],[0])]
results=json.loads((out/'canonical-checks.json').read_text())['results']
# Preserve completed steps; original missing-paper failure is retained separately.
(out/'canonical-missing-paper-third.json').write_text(json.dumps(results,indent=2)+'\n')
results=results[:4]
for name,cmd,allowed in steps[4:]:
 start=time.time();p=logs/(name+'.log')
 with p.open('wb') as f:r=subprocess.run(cmd,cwd=root,stdout=f,stderr=subprocess.STDOUT)
 row={'name':name,'command':cmd,'exitCode':r.returncode,'seconds':round(time.time()-start,2),'log':str(p.relative_to(root)),'sha256':hashlib.sha256(p.read_bytes()).hexdigest()};results.append(row)
 (out/'canonical-checks.json').write_text(json.dumps({'at':datetime.datetime.now(datetime.timezone.utc).isoformat(),'results':results},indent=2)+'\n');print(name,r.returncode,flush=True)
 if r.returncode not in allowed:print(p.read_text()[-7000:],flush=True);raise SystemExit(r.returncode)
 if name.endswith('-deck'):assert re.search(r'dropped[^\n]*\b0\b',p.read_text(),re.I)

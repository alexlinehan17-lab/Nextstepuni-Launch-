"""One required local check pass, invoked through heavy.sh after generation."""
import json,shutil,subprocess,sys,os
from pathlib import Path
ROOT=Path('/Users/alexlinehan/nsu-design-work/physics-chemistry');OUT=Path(__file__).parent
assert (OUT/'pr6-generation-complete.json').exists()
results={}
if not (OUT/'pr6-final-filing-complete.json').exists():
    r=subprocess.run([sys.executable,str(OUT/'pr6-final-filing.py')],cwd=ROOT)
    assert r.returncode==0,'Final filing generation needs attention'
if not (OUT/'pr6-photo-corrections-complete.json').exists():
    r=subprocess.run([sys.executable,str(OUT/'pr6-photo-corrections.py')],cwd=ROOT)
    assert r.returncode==0,'App review corrections need attention'
jobs=[('subject-suite',['npx','vitest','run','test/markBankDeck','test/markBankPicturesOnCard','test/markBankCoverage','test/atlasModelLink','test/atlasModelChecks','test/markBankServing','test/studyclixQuestionParity','test/physicsChemistry2012Brownian']),
      ('typecheck',['npm','run','typecheck']),('typecheck-test',['npm','run','typecheck:test']),('lint',['npm','run','lint'])]
for name,args in jobs:
    if shutil.disk_usage(ROOT).free<8*1024**3:raise SystemExit(75)
    print(name,flush=True)
    with (OUT/f'pr6-{name}.log').open('w') as f:r=subprocess.run(args,cwd=ROOT,stdout=f,stderr=subprocess.STDOUT)
    results[name]=r.returncode
    (OUT/'pr6-local-check-results.json').write_text(json.dumps(results,indent=2))
print(results,flush=True)

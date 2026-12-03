import copy, hashlib, importlib.util, json, traceback
from datetime import datetime, timezone
from pathlib import Path
root=Path('/Users/alexlinehan/Documents/NextStepUni-MarkBank-Lanes-20261104/REVIEW/accounting-priced-20261203')
lab=root/'compiler-lab';checks=root/'compiler-checks'
spec=importlib.util.spec_from_file_location('accounting_boundary_build',lab/'scripts/markbank/accounting/build.py')
module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
original_read=module.read
target=lab/'scripts/markbank/accounting/reviewed/2010-higher.json'
review=original_read(target);first=review['tasks'][0];pages=first['paperPages'];assert pages==[2]
good={'p':2,'r':[0.1,0.1,0.9,0.9]}
cases={
 'empty':[],
 'wrong-reviewed-page':[dict(good,p=3)],
 'zero-page':[dict(good,p=0)],
 'page-beyond-paper':[dict(good,p=1000)],
 'zero-width':[dict(good,r=[0.1,0.1,0.1,0.9])],
 'inverted-height':[dict(good,r=[0.1,0.9,0.9,0.1])],
 'out-of-bounds':[dict(good,r=[0.1,0.1,1.1,0.9])],
 'nonfinite':[dict(good,r=[0.1,0.1,float('nan'),0.9])],
 'invalid-rotation':[dict(good,rotate=45)],
 'wrong-coordinate-arity':[dict(good,r=[0.1,0.1,0.9])],
}
paths=list(json.loads((checks/'baseline-generated-files.json').read_text()))+['components/MarkBank/cards/accounting/authored.json']
digest=lambda: {p:hashlib.sha256((lab/p).read_bytes()).hexdigest() for p in paths}
before=digest();results=[]
for name,value in cases.items():
 def read(path):
  obj=original_read(path)
  if path==target:
   obj=copy.deepcopy(obj);obj['tasks'][0]['paperRegions']=value
  return obj
 module.read=read
 try:
  module.build()
 except (AssertionError,ValueError) as error:
  log=checks/f'boundary-negative-{name}.log';log.write_text(traceback.format_exc())
  assert digest()==before,name+': wrote generated output before rejecting first malformed task'
  results.append({'case':name,'rejected':True,'errorType':type(error).__name__,'log':log.name,'sha256':hashlib.sha256(log.read_bytes()).hexdigest(),'allGeneratedOutputsUnchanged':True})
 else:raise AssertionError(name+': malformed paperRegions accepted')
 finally:module.read=original_read
receipt={'at':datetime.now(timezone.utc).isoformat(),'status':'PASS_ACTUAL_CANONICAL_BUILD_REJECTS_MALFORMED_PAPER_BOUNDARIES_BEFORE_WRITES','implementationSha256':hashlib.sha256((lab/'scripts/markbank/accounting/build.py').read_bytes()).hexdigest(),'firstTask':'acc-2010-hl-q1(a)','method':'Invoke actual canonical build with read-only in-memory mutation of the first reviewed task; no source input file modification. Full output hashes checked after each rejection.','cases':results,'valid24Build':'twentyfour-boundary-canonical-preservation.json'}
p=checks/'twentyfour-boundary-negative-checks.json';p.write_text(json.dumps(receipt,indent=2)+'\n');print('PASS',len(results),'malformed real-build cases, no generated writes',hashlib.sha256(p.read_bytes()).hexdigest())

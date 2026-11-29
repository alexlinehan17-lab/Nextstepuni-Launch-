from pathlib import Path
import json,sys,subprocess,hashlib
root=Path.cwd(); out=Path(__file__).resolve().parent
pin='98fe2418c11aea96a560b38b4ea35c7d0a258b35'
for path in ['scripts/markbank/authoring/reconcile.py','scripts/markbank/authoring/paper_census.py']:
 assert (root/path).read_bytes()==subprocess.check_output(['git','show',pin+':'+path])
sys.path.insert(0,str(root/'scripts/markbank/authoring'))
import reconcile as R
cards=json.loads((out.parent/'2023-deferred-corrected-inputs/candidate-52.json').read_text())
card=next(c for c in cards if c['id']=='lcvp-2023-cl-deferred-a1')
main_cards=json.loads(subprocess.check_output(['git','show',pin+':scripts/markbank/authored/lcvp.json']))
june=next(c for c in main_cards if c['id']=='lcvp-2023-cl-a1')
# Only source/card inputs are substituted; the real parse, matching and reconciliation code runs unchanged.
R.shipped_cards=lambda subject:[(card['id'],card['questionRef'])]
R.load_exclusions=lambda subject:[]
def paper(name,text):
 return {'year':2023,'level':'cl','paper':name,'leaves':[{'key':['A',1,None,None],'label':'Section A Q1','text':text}],'flags':[]}
results=[]
for name,papers in [('june-only',[paper(None,june['questionText'])]),('both-sittings',[paper(None,june['questionText']),paper('Deferred',card['questionText'])])]:
 census={'subject':'lcvp','mode':'sections','papers':papers}
 actual=R.reconcile_subject('lcvp',census)
 results.append({'case':name,'inputCensus':census,'actual':actual})
assert results[0]['actual']['covered']==1 and not results[0]['actual']['orphans']
assert results[1]['actual']['covered']==2 and not results[1]['actual']['open']
proof={'pin':pin,'scope':'Actual unchanged reconciler with one real deferred card and source question inputs; no full subject run or application change','card':card,'juneQuestion':june,'parsedDeferredReference':R.parse_ref(card['questionRef']),'results':results,'faultReproduced':True,'expected':'A deferred card covers only its deferred ask, never June; without its deferred paper it must be an orphan.'}
(out/'deferred-cross-coverage-result.json').write_text(json.dumps(proof,ensure_ascii=False,indent=2)+'\n')
print(json.dumps({'faultReproduced':True,'juneOnlyFalseCoverage':1,'bothSittingsFalseCoverage':2,'actualCards':1}),flush=True)

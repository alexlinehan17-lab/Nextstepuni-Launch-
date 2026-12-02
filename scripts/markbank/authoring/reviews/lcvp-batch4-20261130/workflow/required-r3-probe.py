"""Required R3 check of the actual shared predicate. Failure remains explicit."""
from pathlib import Path
import datetime,hashlib,json,subprocess,sys
root=Path.cwd();out=root/'scripts/markbank/authoring/reviews/lcvp-batch4-20261130/shared-scoring';out.mkdir(exist_ok=True)
scratch=root/'tmp/lcvp-batch4/r3';scratch.mkdir(parents=True,exist_ok=True)
entry=scratch/'entry.ts';entry.write_text("export { CARDS } from '../../../components/MarkBank/cards/lcvp/common';\nexport { isConfidenceReviewCard } from '../../../types/markBank';\n")
js="const e=require('esbuild'),f=require('fs');e.buildSync({entryPoints:[process.argv[1]],bundle:true,platform:'node',format:'cjs',outfile:process.argv[2]});const x=require(process.argv[2]);f.writeFileSync(process.argv[3],JSON.stringify(x.CARDS.filter(c=>c.year>=2017&&c.year<=2020&&c.tariffModel.kind==='questionTotal').map(c=>({id:c.id,marks:c.totalMarks,confidenceOnly:x.isConfidenceReviewCard(c),requiredConfidenceOnly:false})),null,2)+'\\n');"
r=subprocess.run(['node','-e',js,str(entry),str(scratch/'bundle.cjs'),str(out/'actual-predicate.json')]);assert r.returncode==0
actual=json.loads((out/'actual-predicate.json').read_text());assert {c['id'] for c in actual}=={'lcvp-2018-cl-c6c','lcvp-2019-cl-c6b','lcvp-2020-cl-c3a','lcvp-2020-cl-c5ai'}
passed=all(c['confidenceOnly'] is False for c in actual);result={'at':datetime.datetime.now(datetime.timezone.utc).isoformat(),'head':subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),'requirement':'R3 prohibits confidence-only holds for these printed-mark cards.','passed':passed,'actual':actual,'typesSha256':hashlib.sha256((root/'types/markBank.ts').read_bytes()).hexdigest(),'scope':'Execution of the actual shared predicate, not browser verification. Shared code untouched.'};(out/'required-r3-result.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result));sys.exit(0 if passed else 1)

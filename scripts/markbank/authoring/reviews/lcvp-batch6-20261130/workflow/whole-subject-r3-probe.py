"""Run the actual scoring predicate on every card in the exact submitted union."""
from pathlib import Path
import datetime,hashlib,json,runpy,subprocess
root=Path.cwd()
helpers=Path('/Users/alexlinehan/Documents/NextStepUni-MarkBank-Lanes-20261104/codex-resume-20261129/lcvp-batch6')
scope=runpy.run_path(str(helpers/'combined-source-check.py'))
cards=list(scope['union'].values());assert len(cards)==905
scratch=root/'tmp/lcvp-batch6/whole-r3';scratch.mkdir(parents=True,exist_ok=True)
(scratch/'cards.json').write_text(json.dumps(cards,ensure_ascii=False)+'\n')
entry=scratch/'entry.ts';entry.write_text("export { isConfidenceReviewCard } from '../../../types/markBank';\n")
js=r"const e=require('esbuild'),f=require('fs');e.buildSync({entryPoints:[process.argv[1]],bundle:true,platform:'node',format:'cjs',outfile:process.argv[2]});const x=require(process.argv[2]),cards=JSON.parse(f.readFileSync(process.argv[3],'utf8'));f.writeFileSync(process.argv[4],JSON.stringify(cards.filter(c=>x.isConfidenceReviewCard(c)).map(c=>({id:c.id,marks:c.totalMarks,questionRef:c.questionRef,questionText:c.questionText,confidenceOnly:true,requiredConfidenceOnly:false})),null,2)+'\n');"
subprocess.run(['node','-e',js,str(entry),str(scratch/'bundle.cjs'),str(scratch/'cards.json'),str(scratch/'actual.json')],check=True)
actual=json.loads((scratch/'actual.json').read_text());out=root/'scripts/markbank/authoring/reviews/lcvp-batch6-20261130/shared-scoring';out.mkdir(exist_ok=True)
report={'at':datetime.datetime.now(datetime.timezone.utc).isoformat(),'head':subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),'cardsChecked':len(cards),'passed':not actual,'failures':actual,'typesSha256':hashlib.sha256((root/'types/markBank.ts').read_bytes()).hexdigest(),'inputs':scope['inputs'],'scope':'The real shared predicate executed on all 905 runtime cards from the exact submitted commits. Read-only, not merged or browser evidence. R3 requires no confidence-only holds.'}
(out/'whole-subject-r3-result.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
print(json.dumps({'cardsChecked':len(cards),'passed':not actual,'failures':actual}),flush=True)
raise SystemExit(bool(actual))

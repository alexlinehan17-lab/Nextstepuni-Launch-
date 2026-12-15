import {readFileSync, writeFileSync} from 'node:fs';
import {dirname, join} from 'node:path';
import {fileURLToPath, pathToFileURL} from 'node:url';
import assert from 'node:assert/strict';

const lane=dirname(fileURLToPath(import.meta.url));
const ts=await import(pathToFileURL(join(process.cwd(),'node_modules/typescript/lib/typescript.js')));
const source=readFileSync('components/MarkBank/languageScoring.ts','utf8');
const compiled=ts.default.transpileModule(source,{compilerOptions:{target:ts.default.ScriptTarget.ES2022,module:ts.default.ModuleKind.ESNext}}).outputText;
// languageScoring imports types only. Execute the actual scoring module;
// no duplicate implementation or renderer stub supplies the result.
const {languageMarks,languageGroupId,languageScoreId,languageFlagId}=await import('data:text/javascript;base64,'+Buffer.from(compiled).toString('base64'));
const cards=[...JSON.parse(readFileSync(join(lane,'modern-cap-candidates.json'),'utf8')),
  ...JSON.parse(readFileSync(join(lane,'remaining-reviewed-preview/published-cap-candidates.json'),'utf8'))];
const report=[];
for(const card of cards){
  assert.equal(languageMarks(card,{}),0);
  const scores={};
  for(const group of card.rubric.groups){
    scores[languageGroupId(group.id)]=1;
    for(const criterion of group.criteria) scores[languageScoreId(criterion.id)]=criterion.maxMarks;
  }
  assert.equal(languageMarks(card,scores),card.totalMarks);
  const capped={...scores,[languageFlagId('source-cap-applies')]:1};
  const maximum=card.rubric.allocationCap.limits[0].maxMarks;
  assert.equal(languageMarks(card,capped),maximum);
  assert.equal(languageMarks(card,{...capped,[languageFlagId('source-cap-applies')]:0}),card.totalMarks);
  assert.equal(languageMarks(card,{[languageFlagId('source-cap-applies')]:1}),0);
  if(card.totalMarks===6){
    for(const [placed,normal,limited] of [[6,6,3],[4,4,3],[2,2,2],[0,0,0],[3,0,0]]){
      const state={...scores,[languageScoreId('response-1-quality')]:placed};
      assert.equal(languageMarks(card,state),normal);
      assert.equal(languageMarks(card,{...state,[languageFlagId('source-cap-applies')]:1}),limited);
    }
  }else{
    const first=card.rubric.groups[0].criteria[0];
    const partial={...capped,[languageScoreId(first.id)]:0};
    // The reviewed strategy controls can put either remaining full response
    // into a seven-mark column; the original7/7/6 ordering is not fixed to
    // the response positions. The exhaustive ordering proof also covers this.
    const strategy=card.id==='clas-2025-hl-q7a'||card.id==='clas-2025-hl-q7b';
    assert.equal(languageMarks(card,partial),strategy?14:Math.min(card.totalMarks-first.maxMarks,maximum));
  }
  report.push({id:card.id,fullTotal:card.totalMarks,conditionalCap:maximum,untouchedZero:true,clearingConditionRestoresPlacement:true});
}
writeFileSync(join(lane,'modern-cap-scoring-proof.json'),JSON.stringify({cases:report,authoredWritten:false,sourceGateAccepted:false,visualAccepted:false,releaseReady:false},null,2)+'\n');
console.log(`PASS: existing scoring applies all ${cards.length} printed whole-response caps without invented requirements.`);

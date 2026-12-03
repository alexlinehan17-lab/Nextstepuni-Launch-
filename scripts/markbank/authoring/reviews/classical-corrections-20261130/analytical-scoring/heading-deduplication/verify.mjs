import assert from 'node:assert/strict';
import {readFileSync,writeFileSync} from 'node:fs';
import {execFileSync} from 'node:child_process';
import {transformSync} from 'esbuild';
import {runInNewContext} from 'node:vm';
const dir='scripts/markbank/authoring/reviews/classical-corrections-20261130/analytical-scoring/heading-deduplication/';
const changes=JSON.parse(readFileSync(dir+'changes.json','utf8'));
const runtime=text=>{const module={exports:{}};runInNewContext(transformSync(text,{loader:'ts',format:'cjs'}).code,{module,exports:module.exports});return JSON.parse(JSON.stringify(module.exports.CARDS));};
let unchanged=0,total=0;
for(const path of ['scripts/markbank/authored/classical-studies.json','components/MarkBank/cards/classical-studies/higher.ts','components/MarkBank/cards/classical-studies/ordinary.ts']){
 const parse=path.endsWith('.json')?JSON.parse:runtime;
 const before=parse(execFileSync('git',['show',`${changes.base}:${path}`],{encoding:'utf8',maxBuffer:8*1024*1024}));
 const after=parse(readFileSync(path,'utf8'));assert.deepEqual(after.map(c=>c.id),before.map(c=>c.id));
 for(let i=0;i<before.length;i++){
  const expected=structuredClone(before[i]);const record=changes.records.find(r=>r.id===expected.id);
  if(record){assert.equal(expected.rows[0].verbatim,record.sourceHeadingRetained);assert.equal(expected.rows[0].contextNote,record.beforeContext);assert.equal(record.beforeContext,record.sourceHeadingRetained+' '+record.afterContext);expected.rows[0].contextNote=record.afterContext;}
  else if(path.endsWith('.ts'))unchanged++;
  assert.deepEqual(after[i],expected,expected.id);
 }
 if(path.endsWith('.ts'))total+=after.length;
}
assert.equal(total,516);assert.equal(unchanged,514);
const report={base:changes.base,total,unchangedFullRuntimeObjects:unchanged,changedOnlyRepeatedContextHeading:changes.records.map(r=>r.id),allOtherFieldsAndAllocationGuidanceExact:true};
writeFileSync(dir+'integrity.json',JSON.stringify(report,null,2)+'\n');console.log(JSON.stringify(report));

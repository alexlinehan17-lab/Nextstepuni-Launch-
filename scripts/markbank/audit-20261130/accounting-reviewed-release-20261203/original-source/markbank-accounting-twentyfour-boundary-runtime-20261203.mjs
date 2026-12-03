import assert from 'node:assert/strict';
import { createRequire } from 'node:module';
import { readFile, writeFile } from 'node:fs/promises';
import { createHash } from 'node:crypto';
const source='/Users/alexlinehan/Nextstepuni-MarkBank-Audit-Fixes-20261130';
const out='/Users/alexlinehan/Documents/NextStepUni-MarkBank-Lanes-20261104/REVIEW/accounting-priced-20261203';
const { build }=createRequire(source+'/package.json')('esbuild');
const read=async p=>JSON.parse(await readFile(p,'utf8'));
const hash=b=>createHash('sha256').update(b).digest('hex');
const contract=await read(out+'/compiler-checks/twentyfour-boundary-canonical-preservation.json');
const ids=new Set(contract.changes.map(c=>c.id));
const records={};
for(const variant of ['before','after']){
 const overrides={
  [source+'/components/MarkBank/cards/accounting/factory.ts']:out+(variant==='before'?'/compiler-before/factory.ts':'/compiler-lab/components/MarkBank/cards/accounting/factory.ts'),
  [source+'/components/MarkBank/cards/accounting/authored.json']:out+(variant==='before'?'/compiler-before/authored.json':'/compiler-lab/components/MarkBank/cards/accounting/authored.json'),
 };
 const bundle=out+'/compiler-checks/twentyfour-runtime-'+variant+'.cjs';
 await build({stdin:{contents:`import { CARDS as h } from './components/MarkBank/cards/accounting/higher'; import { CARDS as o } from './components/MarkBank/cards/accounting/ordinary'; export default [...h,...o];`,resolveDir:source,sourcefile:'accounting-preservation.ts',loader:'ts'},bundle:true,platform:'node',format:'cjs',outfile:bundle,logLevel:'silent',plugins:[{name:'exact-owned-boundary-inputs',setup(b){b.onLoad({filter:/accounting\/(?:factory\.ts|authored\.json)$/},async args=>overrides[args.path]?{contents:await readFile(overrides[args.path],'utf8'),loader:args.path.endsWith('.ts')?'ts':'json',resolveDir:source+'/components/MarkBank/cards/accounting'}:null)}}]});
 records[variant]=JSON.parse(JSON.stringify(createRequire(import.meta.url)(bundle).default));
 await writeFile(out+'/compiler-checks/twentyfour-runtime-'+variant+'.json',JSON.stringify(records[variant],null,2)+'\n');
}
assert.equal(records.before.length,1442);assert.equal(records.after.length,1442);
assert.deepEqual(records.before.map(c=>c.id),records.after.map(c=>c.id));
const changed=[];
for(let i=0;i<records.before.length;i++){
 const old=records.before[i],card=records.after[i];
 if(JSON.stringify(old)===JSON.stringify(card))continue;
 assert.ok(ids.has(card.id),card.id);
 const restored=structuredClone(card);
 if(old.sourceMaterial.regions===undefined)delete restored.sourceMaterial.regions;else restored.sourceMaterial.regions=old.sourceMaterial.regions;
 restored.schemeCitation=old.schemeCitation;restored.schemeRegion=old.schemeRegion;
 restored.rubric.solution.pages=old.rubric.solution.pages;restored.rubric.solution.regions=old.rubric.solution.regions;
 assert.deepEqual(restored,old,card.id+': all non-boundary fields exact');
 assert.deepEqual(card.rubric.rows,old.rubric.rows);
 changed.push({id:card.id,totalMarks:card.totalMarks,rows:card.rubric.rows?.length??0});
}
assert.equal(changed.length,24);
const receipt={at:new Date().toISOString(),status:'ISOLATED_RUNTIME_PRESERVATION_PASS_APPROVED_UI_PENDING',cards:1442,changed,unchangedFullObjects:1418,allScoringQuestionIdentityFilingsAndOrderPreserved:true,canonicalReceiptSha256:hash(await readFile(out+'/compiler-checks/twentyfour-boundary-canonical-preservation.json')),beforeSha256:hash(await readFile(out+'/compiler-checks/twentyfour-runtime-before.json')),afterSha256:hash(await readFile(out+'/compiler-checks/twentyfour-runtime-after.json'))};
await writeFile(out+'/compiler-checks/twentyfour-boundary-runtime-preservation.json',JSON.stringify(receipt,null,2)+'\n');
console.log(JSON.stringify(receipt));

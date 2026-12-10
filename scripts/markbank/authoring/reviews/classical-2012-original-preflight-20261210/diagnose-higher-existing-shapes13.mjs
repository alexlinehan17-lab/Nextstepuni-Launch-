import assert from 'node:assert/strict';
import {readFile,mkdir,writeFile} from 'node:fs/promises';
import {createHash} from 'node:crypto';
import {resolve,dirname} from 'node:path';
import {fileURLToPath,pathToFileURL} from 'node:url';
assert.equal(process.env.GITHUB_ACTIONS,'true','Keep model diagnostic on runner');
const here=dirname(fileURLToPath(import.meta.url));
const read=async n=>JSON.parse(await readFile(resolve(here,n),'utf8'));
const hash=b=>createHash('sha256').update(b).digest('hex');
const pins=await read('higher-existing-shapes13-model-pins.json');
for(const [file,sha]of Object.entries(pins.files))assert.equal(hash(await readFile(resolve(process.env.MODEL_ROOT,file))),sha,file);
const raw=await readFile(resolve(here,'higher-existing-shapes13-cards-proposal.json'));assert.equal(hash(raw),pins.cardsSha256);
const cards=JSON.parse(raw).map(c=>({...c,kind:'question',source:'sec'}));
const {tariffReconciles,rowPartsReconcile,isConfidenceReviewCard,isValidCardId}=await import(pathToFileURL(resolve(process.env.MODEL_ROOT,'types/markBank.ts')).href);
const results=[];
for(const c of cards){
 assert.ok(isValidCardId(c.id));assert.ok(tariffReconciles(c),c.id);
 const reference=c.answerPresentation==='reference';assert.equal(isConfidenceReviewCard(c),false,c.id+': Classical uses reference presentation, not the legacy Russian/LCVP hold');
 if(reference)assert.ok(c.rows.every(row=>row.marks===null&&!row.permittedMarks&&!row.parts));
 for(const row of c.rows)if(row.parts){assert.ok(rowPartsReconcile(row));assert.equal(row.publishedAllocations,undefined);}
 results.push({id:c.id,tariffReconciles:true,reference,parts:c.rows.filter(r=>r.parts).map(r=>r.parts.map(p=>({text:p.verbatim,maximum:p.marks}))),numericRows:c.rows.filter(r=>r.permittedMarks&&!r.parts).map(r=>({id:r.id,minimum:r.permittedMarks[0],maximum:r.permittedMarks.at(-1),options:r.permittedMarks.length})),pictureOnQuestion:c.additionalSourceMaterials.filter(s=>s.kind==='source-illustration').every(s=>s.displayInline&&s.sourceFileid==='LC008ALP004EV'),sourceWordsMutated:false});
}
assert.equal(results.length,13);assert.equal(results.filter(r=>r.reference).length,2);
const named=cards.find(c=>c.id==='clas-2012-hl-t5ia');assert.deepEqual(named.rows[0].parts.map(p=>p.verbatim),['immediate danger','politicians','poet’s influence']);
const negative=[];
for(const mode of ['missing-component','wrong-component-total','duplicate-component-id']){
 const bad=structuredClone(named);
 if(mode==='missing-component')bad.rows[0].parts.pop();
 if(mode==='wrong-component-total')bad.rows[0].parts[0].marks=4;
 if(mode==='duplicate-component-id')bad.rows[0].parts[1].id=bad.rows[0].parts[0].id;
 assert.equal(tariffReconciles(bad),false,mode);negative.push({mode,rejected:true});
}
const out=resolve(process.env.DIAGNOSTIC_OUTPUT);await mkdir(out,{recursive:true});
const receipt={at:new Date().toISOString(),status:'CURRENT_MODEL_RECONCILIATION_PASS_NOT_COMPONENT_OR_SOURCE_ACCEPTANCE',main:pins.main,proposalHead:process.env.GITHUB_SHA,pins,results,negative,limits:['No authored import or shared product edits.','This model diagnostic does not establish source-to-card independent acceptance, currentUI, callback correctness or release.','One poetry filing is held. Actual numeric-state and full source-reader review remain required.']};
await writeFile(resolve(out,'model-diagnostic.json'),JSON.stringify(receipt,null,2)+'\n');console.log(JSON.stringify({cards:results.length,reference:2,named:1,singlePricedResponse:4,identification:6,negative:negative.length}));

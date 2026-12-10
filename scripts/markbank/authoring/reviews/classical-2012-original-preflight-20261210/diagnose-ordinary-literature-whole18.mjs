import assert from 'node:assert/strict';
import {readFile,mkdir,writeFile} from 'node:fs/promises';
import {createHash} from 'node:crypto';
import {resolve,dirname} from 'node:path';
import {fileURLToPath,pathToFileURL} from 'node:url';
assert.equal(process.env.GITHUB_ACTIONS,'true');
const here=dirname(fileURLToPath(import.meta.url));const hash=b=>createHash('sha256').update(b).digest('hex');
const pins=JSON.parse(await readFile(resolve(here,'ordinary-literature-whole18-model-pins.json')));
for(const [file,sha]of Object.entries(pins.files))assert.equal(hash(await readFile(resolve(process.env.MODEL_ROOT,file))),sha,file);
const raw=await readFile(resolve(here,'ordinary-literature-whole18-cards-proposal.json'));assert.equal(hash(raw),pins.cardsSha256);
const cards=JSON.parse(raw).map(c=>({...c,kind:'question',source:'sec'}));assert.equal(cards.length,18);
const {tariffReconciles,isConfidenceReviewCard}=await import(pathToFileURL(resolve(process.env.MODEL_ROOT,'types/markBank.ts')).href);
const results=[];
for(const c of cards){
 assert.ok(tariffReconciles(c),c.id);assert.equal(c.answerPresentation,'reference');assert.equal(isConfidenceReviewCard(c),false);
 assert.ok(c.rows.every(r=>r.marks===null&&!r.parts&&!r.permittedMarks));assert.match(c.rows[1].verbatim,/cumulative scale/);
 const bad=structuredClone(c);bad.rows[0].marks=5;assert.equal(tariffReconciles(bad),false,c.id+': reject invented per-row split');
 results.push({id:c.id,tariffReconciles:true,referencePresentation:true,legacyConfidenceHold:false,inventedRowMarkRejected:true,cumulativeCreditGuidancePresent:true});
}
const out=resolve(process.env.DIAGNOSTIC_OUTPUT);await mkdir(out,{recursive:true});
const receipt={at:new Date().toISOString(),status:'CURRENT_MODEL_RECONCILIATION_PASS_NOT_COMPONENT_OR_SOURCE_ACCEPTANCE',main:pins.main,proposalHead:process.env.GITHUB_SHA,pins,results,limits:['No authored import or shared product edits.','Actual currentUI/readers/0-0 reference callbacks and release checks remain unexecuted.']};
await writeFile(resolve(out,'ordinary18-model-diagnostic.json'),JSON.stringify(receipt,null,2)+'\n');console.log(JSON.stringify({referenceCandidates:18,inventedMarkNegativeCases:18}));

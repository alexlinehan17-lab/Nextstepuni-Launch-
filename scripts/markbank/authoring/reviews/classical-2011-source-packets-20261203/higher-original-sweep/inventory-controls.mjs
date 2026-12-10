import fs from 'node:fs/promises';
import path from 'node:path';
import {createHash} from 'node:crypto';
import assert from 'node:assert/strict';
import {isPublishedAllocationRow} from '/Users/alexlinehan/Documents/Nextstepuni-Classical-2023-Labels-20261203/utils/markBankPublishedAllocations.mjs';
const root='/Users/alexlinehan/Documents/NextStepUni-MarkBank-Lanes-20261104/REVIEW';
const topics=['athens','alexander','republic','historians','drama','epic','augustan','greek-art','philosophy','roman-art'];
const hash=b=>createHash('sha256').update(b).digest('hex');
const helper='/Users/alexlinehan/Documents/Nextstepuni-Classical-2023-Labels-20261203/utils/markBankPublishedAllocations.mjs';
assert.equal(hash(await fs.readFile(helper)),'c6ead3cf8ebd39b7d810996d83dd89a21f7e19357b303f387791b74e177139b2');
const inputs=[],cards=[];
for(const topic of topics){
 const filename=path.join(root,`classical-2011-higher-${topic}-next-20261203/cards-source-proposal.json`);
 const bytes=await fs.readFile(filename),source=JSON.parse(bytes);inputs.push({topic,file:filename,sha256:hash(bytes),tasks:source.length});
 for(const c of source){
  const rows=c.rows.filter(r=>r.publishedAllocations===true);
  cards.push({id:c.id,topic,totalMarks:c.totalMarks,questionSha256:hash(JSON.stringify({questionText:c.questionText,stem:c.stem,sourceMaterial:c.sourceMaterial,additionalSourceMaterials:c.additionalSourceMaterials})),wholeSourceProposalSha256:hash(JSON.stringify(c)),answerPresentation:c.answerPresentation??null,tariffModel:c.tariffModel,controlFamily:rows.length?'published-allocations':c.answerPresentation==='reference'?'whole-question-reference':c.rows.some(r=>r.kind==='criterion')?'whole-criterion':'fixed-point-rows',rows:c.rows.map(r=>({id:r.id,kind:r.kind,marks:r.marks,permittedMarks:r.permittedMarks??null,firstGuidanceLine:r.verbatim.split('\n')[0],fullGuidanceSha256:hash(r.verbatim),publishedAllocations:r.publishedAllocations===true,allocationVector:r.parts?.map(p=>p.marks)??null,currentHelperRecognizes:r.publishedAllocations===true?isPublishedAllocationRow(r):null})),scope:topic==='athens'?'Six accepted source fixtures in combined516; release still pending.':'Source proposal only; structural helper recognition is not source, shared-control, runtime or approved-design acceptance.'});
 }
}
assert.equal(cards.length,84);assert.equal(new Set(cards.map(c=>c.id)).size,84);
const counts={cards:cards.length,publishedAllocationCards:cards.filter(c=>c.controlFamily==='published-allocations').length,currentHelperRecognizes:cards.filter(c=>c.rows.some(r=>r.currentHelperRecognizes===true)).length,currentHelperRejects:cards.filter(c=>c.rows.some(r=>r.currentHelperRecognizes===false)).length,wholeReference:cards.filter(c=>c.controlFamily==='whole-question-reference').length,wholeCriterion:cards.filter(c=>c.controlFamily==='whole-criterion').length,fixedPointRows:cards.filter(c=>c.controlFamily==='fixed-point-rows').length};
const out={at:new Date().toISOString(),status:'SOURCE_CONTROL_INVENTORY_NOT_ACCEPTANCE',helper:{path:helper,sha256:hash(await fs.readFile(helper)),acceptedImplementation:'31472fa911ddff66b4f76e8c5f96884cc948c650'},inputs,counts,cards,limitations:['Only the six Athens fixtures have the source/control/approved-design acceptance carried in combined516.','Recognized numeric grammar does not establish semantic or UI acceptance of another card.','Rejected variants must not be silently rewritten, coerced to another tariff or imported with unsupported controls.','Epic voyage notation and five-part/descriptor cases require exact source-backed shared-owner decisions.','No canonical/application/generated mutation and no independent or live acceptance claimed.']};
const target=path.join(root,'classical-2011-higher-original-sweep-20261203/assessment-control-inventory.json');await fs.writeFile(target,JSON.stringify(out,null,2)+'\n');
console.log(JSON.stringify({counts,sha256:hash(await fs.readFile(target)),unsupported:cards.filter(c=>c.rows.some(r=>r.currentHelperRecognizes===false)).map(c=>({id:c.id,lines:c.rows.filter(r=>r.publishedAllocations).map(r=>r.firstGuidanceLine)}))}));

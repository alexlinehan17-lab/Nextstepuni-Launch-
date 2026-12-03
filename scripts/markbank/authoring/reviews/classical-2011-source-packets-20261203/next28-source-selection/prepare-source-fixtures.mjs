import fs from 'node:fs/promises';
import path from 'node:path';
import assert from 'node:assert/strict';
import {createHash} from 'node:crypto';
import {isPublishedAllocationRow} from '/Users/alexlinehan/Documents/Nextstepuni-Classical-2023-Labels-20261203/utils/markBankPublishedAllocations.mjs';

const root='/Users/alexlinehan/Documents/NextStepUni-MarkBank-Lanes-20261104/REVIEW';
const out=path.dirname(new URL(import.meta.url).pathname);
const hash=b=>createHash('sha256').update(b).digest('hex');
const read=async p=>JSON.parse(await fs.readFile(p,'utf8'));
const helper='/Users/alexlinehan/Documents/Nextstepuni-Classical-2023-Labels-20261203/utils/markBankPublishedAllocations.mjs';
assert.equal(hash(await fs.readFile(helper)),'c6ead3cf8ebd39b7d810996d83dd89a21f7e19357b303f387791b74e177139b2');
const candidateFile=path.join(root,'classical-2011-higher-original-sweep-20261203/next20-review-candidates.json');
assert.equal(hash(await fs.readFile(candidateFile)),'edebff568df1f556bbe5963363143e56638cb4e995ffcca93f046f5033f3729e');
const initial=await read(candidateFile);
const inventory=await read(path.join(root,'classical-2011-higher-original-sweep-20261203/assessment-control-inventory.json'));
const philosophyIds=['t9ia','t9ib','t9ic','t9iiia','t9iiib','t9iiic','t9iva','t9ivb'].map(x=>'clas-2011-hl-'+x);
const batches=[...initial.batches,{topic:'philosophy',sourceReconciliationSha256:'9e3488584d7e7f5e8ddd832e1fc412cfd6f64a8548e1d3c5f9b25ae511376bf3',filingFreezeSha256:'94bf66b4533852dad6464ddde9f23b66c4e7577a7763fd93436d05954cdfaa05',candidates:philosophyIds.map(id=>inventory.cards.find(c=>c.id===id))}];
const cards=[],filings=[],contracts=[],pins=[],eligibility=[];
for(const batch of batches){
 const folder=path.join(root,`classical-2011-higher-${batch.topic}-next-20261203`);
 const source=await read(path.join(folder,'cards-source-proposal.json'));
 const filing=await read(path.join(folder,'author-filings-frozen.json'));
 const assessment=await read(path.join(folder,'assessment-contracts.json'));
 assert.equal(hash(await fs.readFile(path.join(folder,'author-filings-frozen.json'))),batch.filingFreezeSha256);
 for(const name of ['cards-source-proposal.json','assessment-contracts.json','author-boundaries-frozen.json','author-filings-frozen.json','audit-25-source-checks.json','regions.json'])pins.push({path:path.join(folder,name),sha256:hash(await fs.readFile(path.join(folder,name)))});
 for(const candidate of batch.candidates){
  assert(candidate);
  const c=source.find(c=>c.id===candidate.id),f=filing.filings.find(f=>f.id===candidate.id),a=assessment.find(a=>a.id===candidate.id);
  assert(c&&f&&a);assert.equal(hash(JSON.stringify(c)),candidate.wholeSourceProposalSha256);
  assert(f.headings.length>0);assert.equal(c.topicId,f.topicId);
  assert.equal(c.totalMarks,a.totalMarks);
  const allocationRows=c.rows.filter(r=>r.publishedAllocations===true);
  if(allocationRows.length){
   assert.equal(allocationRows.length,1);assert(isPublishedAllocationRow(allocationRows[0]));
   assert.equal(allocationRows[0].marks,c.totalMarks);
  }else if(c.answerPresentation==='reference'){
   assert.equal(c.tariffModel.kind,'questionTotal');assert(c.rows.every(r=>r.marks===null));
  }else{
   assert.equal(c.id,'clas-2011-hl-t2iiia');assert.equal(c.rows.length,1);
   assert.equal(c.rows[0].marks,10);assert.equal(c.rows[0].kind,'criterion');
  }
  cards.push(c);filings.push(f);contracts.push(a);
  eligibility.push({id:c.id,topic:batch.topic,wholeSourceProposalSha256:hash(JSON.stringify(c)),totalMarks:c.totalMarks,controlFamily:candidate.controlFamily,allocationVector:allocationRows[0]?.parts.map(p=>p.marks)??null,sourceReconciliationSha256:batch.sourceReconciliationSha256,sourceContract:a.sourceContract,sharedControlAcceptance:false,ownUiAcceptance:false});
 }
}
assert.equal(cards.length,28);assert.equal(new Set(cards.map(c=>c.id)).size,28);
assert.equal(eligibility.filter(x=>x.controlFamily==='published-allocations').length,24);
assert.equal(cards.filter(c=>c.answerPresentation==='reference').length,3);
const files={'cards-source-fixture.json':cards,'filings-source-fixture.json':filings,'assessment-source-fixture.json':contracts};
for(const [name,value] of Object.entries(files))await fs.writeFile(path.join(out,name),JSON.stringify(value,null,2)+'\n',{flag:'wx'});
const result={at:new Date().toISOString(),status:'EXACT_SOURCE_FIXTURES_FOR_SHARED_ELIGIBILITY_AND_OWN_UI_REVIEW_ONLY',tasks:28,publishedAllocationTasks:24,wholeReferenceTasks:3,wholeCriterionTasks:1,sourceProposalChanges:0,filingChanges:0,helperSha256:hash(await fs.readFile(helper)),priorCandidateSha256:hash(await fs.readFile(candidateFile)),pins,fixtures:Object.keys(files).map(name=>({file:name,sha256:hash(JSON.stringify(files[name],null,2)+'\n')})),eligibility,excluded:['Republic Catullus and all other unresolved discovery filings','All descriptor/five-allocation rows not recognized by the unchanged314 helper','Epic voyage notation and unresolved assessment semantics','Greek/Roman Art photographs and partial-tier contracts requiring separate proof'],remaining:['Explicit shared-owner eligibility review of these exact28 fixtures; accepted Athens fixtures do not grant approval to these tasks.','Canonical import and complete source/runtime preservation checks.','Own current approved phone/laptop light/dark normal and Study review, all full content, exact source readers and numeric/pending/save behaviour.','Current main integration, required CI, serialized production and both owner and independent live verification.'],priority:'Combined516 production closure first. No additional runtime branch or app changes in this preparation.'};
await fs.writeFile(path.join(out,'source-fixture-preparation.json'),JSON.stringify(result,null,2)+'\n',{flag:'wx'});
console.log(JSON.stringify({tasks:28,allocation:24,reference:3,criterion:1,preparationSha256:hash(await fs.readFile(path.join(out,'source-fixture-preparation.json'))),fixtures:result.fixtures}));

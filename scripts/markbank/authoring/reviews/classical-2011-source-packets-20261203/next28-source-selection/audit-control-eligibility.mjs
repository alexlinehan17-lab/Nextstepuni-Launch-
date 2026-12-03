import fs from 'node:fs';
import crypto from 'node:crypto';
import assert from 'node:assert/strict';
import { fileURLToPath } from 'node:url';
import path from 'node:path';
import { isPublishedAllocationRow, publishedAllocationInstruction, publishedAllocationLabel } from '/Users/alexlinehan/Nextstepuni-MarkBank-Business-Release-20261203/utils/markBankPublishedAllocations.mjs';

const root = path.dirname(fileURLToPath(import.meta.url));
const release = '/Users/alexlinehan/Nextstepuni-MarkBank-Business-Release-20261203';
const read = p => JSON.parse(fs.readFileSync(p, 'utf8'));
const sha = value => crypto.createHash('sha256').update(value).digest('hex');
const preparation = read(path.join(root, 'source-fixture-preparation.json'));
const sourceReviews = read(path.join(root, 'source-review-pins.json'));
const checked = [];
for (const pin of [...preparation.pins, ...preparation.fixtures.map(p => ({path:path.join(root,p.file),sha256:p.sha256})), ...sourceReviews.independentSourceReceipts]) {
  assert.equal(sha(fs.readFileSync(pin.path)), pin.sha256, pin.path);
  checked.push({path:pin.path,sha256:pin.sha256});
}
const helper = path.join(release, 'utils/markBankPublishedAllocations.mjs');
assert.equal(sha(fs.readFileSync(helper)), preparation.helperSha256);
const cards = read(path.join(root, 'cards-source-fixture.json'));
const contracts = read(path.join(root, 'assessment-source-fixture.json'));
assert.equal(cards.length, 28);
const rows = cards.map(card => {
  const expected = preparation.eligibility.find(x => x.id === card.id);
  const contract = contracts.find(x => x.id === card.id);
  assert(expected && contract, card.id);
  assert.equal(sha(JSON.stringify(card)), expected.wholeSourceProposalSha256, card.id);
  assert.equal(card.totalMarks, expected.totalMarks);
  const row = card.rows[0];
  if (expected.controlFamily === 'published-allocations') {
    assert.equal(card.rows.length, 1);
    assert(isPublishedAllocationRow(row), card.id);
    assert.deepEqual(row.parts.map(x => x.marks), expected.allocationVector);
    assert.deepEqual(contract.publishedAllocations, expected.allocationVector);
    assert.equal(row.marks, card.totalMarks);
    assert(row.contextNote.includes('Candidates may make valid points'));
    assert(publishedAllocationInstruction(row).includes('not prices for individual examples'));
    assert(row.parts.every((_,i) => /published allocation$/.test(publishedAllocationLabel(i))));
  } else if (expected.controlFamily === 'whole-criterion') {
    assert.equal(card.id, 'clas-2011-hl-t2iiia');
    assert.equal(card.rows.length, 1);
    assert.equal(row.verbatim, 'One developed point');
    assert.deepEqual(row.permittedMarks, Array.from({length:11},(_,i)=>i));
    assert.equal(row.marks,10);
    assert.equal(row.parts,undefined);
    assert(row.contextNote.startsWith('10 marks One developed point'));
  } else {
    assert.equal(expected.controlFamily,'whole-question-reference');
    assert.equal(card.answerPresentation,'reference');
    assert.equal(card.tariffModel.kind,'questionTotal');
    assert(card.rows.every(x => x.marks === null && !x.parts && !x.permittedMarks));
    assert(!card.rows.some(isPublishedAllocationRow));
  }
  return {id:card.id,totalMarks:card.totalMarks,controlFamily:expected.controlFamily,allocationVector:expected.allocationVector,wholeSourceProposalSha256:expected.wholeSourceProposalSha256,eligibility:'FITS_EXISTING_CONTROL_FAMILY',ownComponentAndUiAcceptance:false};
});
assert.equal(rows.filter(x=>x.controlFamily==='published-allocations').length,24);
assert.equal(rows.filter(x=>x.controlFamily==='whole-criterion').length,1);
assert.equal(rows.filter(x=>x.controlFamily==='whole-question-reference').length,3);
const result = {
  at:new Date().toISOString(), status:'PASS_EXACT_28_CONTROL_FAMILY_ELIGIBILITY_OWN_COMPONENT_AND_UI_PROOF_PENDING',
  preparationSha256:sha(fs.readFileSync(path.join(root,'source-fixture-preparation.json'))),
  verifierSha256:sha(fs.readFileSync(fileURLToPath(import.meta.url))),
  sourceAndFixtureAndPeerPinsChecked:checked,
  unchangedHelper:{path:helper,sha256:preparation.helperSha256},
  sessionScreen:{path:path.join(release,'components/MarkBank/SessionScreen.tsx'),sha256:sha(fs.readFileSync(path.join(release,'components/MarkBank/SessionScreen.tsx')))},
  rows,
  decision:'These exact frozen fixtures fit existing control families without a shared-code extension. They may enter an isolated canonical preparation and own QA branch after release priority; no shared source/component change is requested or approved by this receipt.',
  semanticConditions:[
    'All24 allocation cards retain the complete original guidance before neutral allocation controls, every published maximum, all required analysis/opinion/coverage instructions, and the general allowance for other valid points. Intermediate integers are manual self-assessments, never SEC-published bands or named-example prices.',
    'Aornos(a) retains the one developed-point criterion, complete source context and manual0..10 placement. The source peer explicitly accepts this proposed assessment interpretation; no invented partial-band descriptions.',
    'Tacitus/Livia10, myth-opinion15 and Ideal-State-opinion15 remain whole-question references with exact totals, complete opinion/explanation/Impression guidance and manual final grade. No child prices, binary one-fact awards, numeric award fabrication or false unscored label.'
  ],
  remaining:[
    'Own exact28 component tests for untouched/pending, deliberate zero, each allocation partial/full, invalid values and restore/save behavior. References require own completion behavior and no accidental numerical claim.',
    'Own approved normal and Study phone/laptop light/dark review of all content, source-reader regions/tails, accessible controls and callback/persistence behavior.',
    'Canonical import, exact whole-object/source/filing preservation, generated rebuild, current-main integration and latest required CI.',
    'Serialized deployment followed by both owner and independent live verification.'
  ],
  excluded:preparation.excluded,
  limits:'Eligibility only. No new UI capture, native-device run, source re-reading, runtime import, production deployment or whole-batch acceptance claimed. Independent source decisions are explicitly inherited only through the six verified receipts.',
  productionPriority:'Combined516 remains sole current release until production and both live gates close.'
};
const output=path.join(root,'audit-control-eligibility.json');
fs.writeFileSync(output,JSON.stringify(result,null,2)+'\n');
console.log(JSON.stringify({status:result.status,tasks:rows.length,pins:checked.length,output,sha256:sha(fs.readFileSync(output))}));

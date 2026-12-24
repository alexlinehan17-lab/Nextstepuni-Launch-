// Subject-local adapter to the merged shared source gates. No fallback or
// local copy of the shared implementation permits an unreviewed rubric.
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {resolve, dirname} from 'node:path';
import {fileURLToPath} from 'node:url';
import {classicalScoringContractFault} from '../classicalScoringContracts.mjs';
import {comparableScheme, claimMatches} from '../schemeText.mjs';
import {isPublishedAllocationRow} from '../../../utils/markBankPublishedAllocations.mjs';

const root = resolve(dirname(fileURLToPath(import.meta.url)), '../../..');
const cards = JSON.parse(readFileSync(0, 'utf8'));
for (const card of cards) {
  assert.equal(card.subjectId, 'classical-studies');
  const tag = `${card.year}-${card.level === 'higher' ? 'hl' : 'ol'}`;
  const scheme = comparableScheme(readFileSync(resolve(root, 'examiner-reports/classical-studies/schemes', `${tag}.md`), 'utf8'));
  if (card.kind === 'rubric') {
    assert.equal(classicalScoringContractFault(card, scheme), null, card.id);
  } else {
    assert.equal(card.id, 'clas-2019-hl-t10iic');
    assert.deepEqual(card.tariffModel, {kind: 'fixed'});
    assert.equal(card.answerPresentation, undefined);
    assert.equal(card.rows.length, 1);
    const row = card.rows[0];
    assert.equal(card.totalMarks, row.marks);
    assert(isPublishedAllocationRow(row), `${card.id}: unsupported printed allocation`);
    assert(claimMatches(scheme, row.verbatim), `${card.id}: original guidance absent`);
  }
}
process.stdout.write(JSON.stringify({accepted: cards.length}));

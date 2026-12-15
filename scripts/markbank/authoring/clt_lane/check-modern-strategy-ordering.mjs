// New ordering diagnostic only; the already-passed cap tests are not repeated.
import assert from 'node:assert/strict';
import {readFileSync, writeFileSync, existsSync} from 'node:fs';
import {dirname, join, resolve} from 'node:path';
import {fileURLToPath, pathToFileURL} from 'node:url';
import {createHash} from 'node:crypto';

const lane = dirname(fileURLToPath(import.meta.url));
const ts = (await import(pathToFileURL(resolve('node_modules/typescript/lib/typescript.js')))).default;
const compiled = ts.transpileModule(readFileSync('components/MarkBank/languageScoring.ts', 'utf8'),
  {compilerOptions: {target: ts.ScriptTarget.ES2022, module: ts.ModuleKind.ESNext}}).outputText;
const {languageMarks, languageGroupId, languageScoreId, languageFlagId} = await import('data:text/javascript;base64,' + Buffer.from(compiled).toString('base64'));
const originalCandidates = join(lane, existsSync(join(lane, 'modern-cap-candidates-before-ordering.json'))
  ? 'modern-cap-candidates-before-ordering.json' : 'modern-cap-candidates.json');
const cards = JSON.parse(readFileSync(originalCandidates, 'utf8'))
  .filter(c => c.id.endsWith('q7a') || c.id.endsWith('q7b'));
assert.equal(cards.length, 2);
const cases = [];
for (const card of cards) {
  const guidance = card.rubric.taskRequirements.join('\n\n');
  assert(guidance.includes('7+7+6, in any order'));
  const examples = [];
  for (const otherQuality of ['partial', 'basic']) {
    const outcomes = [];
    for (let fullAt = 0; fullAt < 3; fullAt++) {
      const state = {};
      card.rubric.groups.forEach((group, i) => {
        state[languageGroupId(group.id)] = 1;
        const criterion = group.criteria[0];
        state[languageScoreId(criterion.id)] = i === fullAt ? criterion.maxMarks : otherQuality === 'partial' ? 4 : 2;
      });
      outcomes.push({fullResponsePosition: fullAt + 1, marks: languageMarks(card, state)});
    }
    const observed = outcomes.map(x => x.marks);
    assert.deepEqual(observed, otherQuality === 'partial' ? [15, 15, 14] : [11, 11, 10]);
    examples.push({qualities: ['full', otherQuality, otherQuality], outcomes,
      bestPrintedAssignment: Math.max(...observed), responseOrderInvariant: false});
  }
  cases.push({id: card.id, guidanceSha256: createHash('sha256').update(guidance).digest('hex'), examples});
}
writeFileSync(join(lane, 'modern-strategy-ordering-diagnostic.json'), JSON.stringify({
  status: 'Existing cap behaviour is correct; independent strategy slots still need the printed ordering contract.',
  cases, sharedSourceAcceptance: false, authoredWritten: false, releaseReady: false,
}, null, 2) + '\n');
console.log('CONFIRMED: both strategy drafts can under-award the same assessed answers by one mark when their order changes.');

// Test the coordinator's exact replacement in this same queued run. The
// original diagnostic and successful cap proofs remain intact.
const coordinator = join(lane, '../coordinator-20261214');
const fixturesPath = join(coordinator, 'modern-strategy-equivalent-fixtures.json');
const fixtures = JSON.parse(readFileSync(fixturesPath, 'utf8'));
const sourceProof = JSON.parse(readFileSync(join(coordinator, 'modern-strategy-equivalence-proof.json'), 'utf8'));
assert.equal(createHash('sha256').update(readFileSync(originalCandidates)).digest('hex'), sourceProof.sourceCandidateSha256);
assert.deepEqual(sourceProof.failures, []);
const typeFile = resolve('types/markBank.ts');
const typeModule = ts.transpileModule(readFileSync(typeFile, 'utf8'), {compilerOptions: {target: ts.ScriptTarget.ES2022, module: ts.ModuleKind.ESNext}}).outputText
  .replace(/from (['"])(\.[^'"]+)\1/g, (_, quote, specifier) => 'from ' + JSON.stringify(pathToFileURL(resolve(dirname(typeFile), specifier)).href));
const {tariffReconciles} = await import('data:text/javascript;base64,' + Buffer.from(typeModule).toString('base64'));
assert.equal(fixtures.length, 2);
let states = 0;
for (const card of fixtures) {
  const expected = structuredClone(cards.find(c => c.id === card.id));
  expected.notes = card.notes;
  expected.rubric.markingGuideNote = card.rubric.markingGuideNote;
  expected.rubric.groups[2].criteria[0].maxMarks = 7;
  expected.rubric.groups[2].criteria[0].permittedMarks = [0,1,2,3,4,5,6,7];
  assert.deepEqual(card, expected, 'Only the reviewed third assessment range and app notes may change');
  assert(tariffReconciles(card), card.id);
  for (let a = 0; a <= 7; a++) for (let b = 0; b <= 7; b++) for (let c = 0; c <= 7; c++) {
    const values = [a,b,c];
    const best = Math.max(...[0,1,2].map(lowSlot => values.reduce((sum, value, i) => sum + Math.min(value, i === lowSlot ? 6 : 7), 0)));
    const scores = {};
    card.rubric.groups.forEach((group, i) => {
      scores[languageGroupId(group.id)] = 1;
      scores[languageScoreId(group.criteria[0].id)] = values[i];
    });
    assert.equal(languageMarks(card, scores), best);
    assert.equal(languageMarks(card, {...scores, [languageFlagId('source-cap-applies')]: 1}), Math.min(best, 14));
    states += 2;
  }
  const unselected = Object.fromEntries(card.rubric.groups.map(group => [languageScoreId(group.criteria[0].id), 7]));
  assert.equal(languageMarks(card, unselected), 0);
}
writeFileSync(join(lane, 'modern-strategy-equivalent-runtime-proof.json'), JSON.stringify({
  candidates: 2, placementsPerCandidate: 512, checkedConditionalStates: states,
  fixtureSha256: createHash('sha256').update(readFileSync(fixturesPath)).digest('hex'),
  numericSourceOracleMatchesActualScorer: true, tariffsReconcile: true,
  originalSourceAndMetadataPreserved: true, unselectedAwardsZero: true,
  sourceGateAccepted: false, visualAccepted: false, authoredWritten: false, releaseReady: false,
}, null, 2) + '\n');
console.log(`PASS: proposed strategy controls match the printed assignment across ${states} actual scorer states; no shared or authored change.`);

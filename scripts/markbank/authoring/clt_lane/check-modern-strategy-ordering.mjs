// New ordering diagnostic only; the already-passed cap tests are not repeated.
import assert from 'node:assert/strict';
import {readFileSync, writeFileSync} from 'node:fs';
import {dirname, join, resolve} from 'node:path';
import {fileURLToPath, pathToFileURL} from 'node:url';
import {createHash} from 'node:crypto';

const lane = dirname(fileURLToPath(import.meta.url));
const ts = (await import(pathToFileURL(resolve('node_modules/typescript/lib/typescript.js')))).default;
const compiled = ts.transpileModule(readFileSync('components/MarkBank/languageScoring.ts', 'utf8'),
  {compilerOptions: {target: ts.ScriptTarget.ES2022, module: ts.ModuleKind.ESNext}}).outputText;
const {languageMarks, languageGroupId, languageScoreId} = await import('data:text/javascript;base64,' + Buffer.from(compiled).toString('base64'));
const cards = JSON.parse(readFileSync(join(lane, 'modern-cap-candidates.json'), 'utf8'))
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

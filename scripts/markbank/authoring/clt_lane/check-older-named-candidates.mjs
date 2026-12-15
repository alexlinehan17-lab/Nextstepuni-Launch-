import assert from 'node:assert/strict';
import {readFileSync, writeFileSync, statfsSync} from 'node:fs';
import {execFileSync} from 'node:child_process';
import {dirname, join, resolve} from 'node:path';
import {fileURLToPath, pathToFileURL} from 'node:url';

const lane = dirname(fileURLToPath(import.meta.url));
const preview = join(lane, 'remaining-reviewed-preview');
const disk = statfsSync('/');
const battery = execFileSync('pmset', ['-g', 'batt'], {encoding: 'utf8'});
const percent = battery.match(/(\d+)%;/);
assert(disk.bavail * disk.bsize >= 8 * 1024 ** 3 && (battery.includes('AC Power') || !percent || Number(percent[1]) >= 30), 'Resource hold at acquisition');
const ts = (await import(pathToFileURL(resolve('node_modules/typescript/lib/typescript.js')))).default;
async function sourceModule(path) {
  const filename = resolve(path);
  const compiled = ts.transpileModule(readFileSync(filename, 'utf8'), {compilerOptions: {target: ts.ScriptTarget.ES2022, module: ts.ModuleKind.ESNext}}).outputText
    .replace(/from (['"])(\.[^'"]+)\1/g, (_, quote, specifier) => 'from ' + JSON.stringify(pathToFileURL(resolve(dirname(filename), specifier)).href));
  return import('data:text/javascript;base64,' + Buffer.from(compiled).toString('base64'));
}
const {tariffReconciles} = await sourceModule('types/markBank.ts');
const {languageMarks, languageGroupId, languageScoreId, languageRowId} = await sourceModule('components/MarkBank/languageScoring.ts');
const {comparableScheme, claimMatches} = await import(pathToFileURL(resolve('scripts/markbank/schemeText.mjs')));
const cards = JSON.parse(readFileSync(join(preview, 'older-named-candidates.json'), 'utf8'));
assert.equal(cards.length, 6);
const reports = [];
for (const card of cards) {
  const tag = card.year + '-' + (card.level === 'higher' ? 'hl' : 'ol');
  const original = JSON.parse(readFileSync(join(preview, tag + '-cards.json'), 'utf8')).find(c => c.id === card.id);
  for (const key of ['id', 'subjectId', 'level', 'year', 'section', 'topicId', 'conceptId', 'questionRef', 'questionText', 'totalMarks', 'coversAsks', 'stem', 'sourceMaterial']) {
    assert.deepEqual(card[key], original[key], card.id + ': ' + key);
  }
  assert.deepEqual(card.rubric.taskRequirements, original.rows.map(row => row.verbatim));
  const scheme = comparableScheme(readFileSync(resolve('examiner-reports/classical-studies/schemes', tag + '.md'), 'utf8'));
  for (const text of card.rubric.taskRequirements) assert(claimMatches(scheme, text), card.id + ': guidance');
  assert(tariffReconciles(card), card.id + ': tariff');
  assert.equal(languageMarks(card, {}), 0);
  const scores = {};
  if (card.rubric.system === 'language-writing') {
    for (const criterion of card.rubric.criteria) scores[languageScoreId(criterion.id)] = criterion.maxMarks;
    assert.equal(languageMarks(card, scores), card.totalMarks);
    for (const criterion of card.rubric.criteria) {
      assert.equal(languageMarks(card, {...scores, [languageScoreId(criterion.id)]: 0}), card.totalMarks - criterion.maxMarks);
    }
  } else {
    const group = card.rubric.groups[0];
    scores[languageGroupId(group.id)] = 1;
    for (const row of group.rows) {
      assert(claimMatches(scheme, row.text), card.id + ': factual row');
      scores[languageRowId(group.id, row.id)] = 1;
    }
    for (const criterion of group.criteria) scores[languageScoreId(criterion.id)] = criterion.maxMarks;
    assert.equal(languageMarks(card, scores), 25);
    assert.equal(languageMarks(card, {...scores, [languageGroupId(group.id)]: 0}), 0);
    assert.equal(languageMarks(card, {...scores, [languageScoreId('poet-influence')]: 0}), 10);
    for (const row of group.rows) assert.equal(languageMarks(card, {...scores, [languageRowId(group.id, row.id)]: 0}), 20);
  }
  reports.push({id: card.id, tariffReconciles: true, sourceTraced: true, metadataAndGuidancePreserved: true, scoringChecked: true});
}
writeFileSync(join(preview, 'older-named-check.json'), JSON.stringify({cases: reports, sourceGateAccepted: false, authoredWritten: false, visualAccepted: false, releaseReady: false}, null, 2) + '\n');
console.log('PASS: six older named/mixed candidates preserve metadata/guidance and pass source, tariff and actual scoring checks.');

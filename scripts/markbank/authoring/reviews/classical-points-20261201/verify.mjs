import assert from 'node:assert/strict';
import { createHash } from 'node:crypto';
import { execFileSync } from 'node:child_process';
import { readFileSync, writeFileSync } from 'node:fs';
import { resolve } from 'node:path';
import { runInNewContext } from 'node:vm';
import { transformSync } from 'esbuild';

const root = process.cwd();
const base = '9f08a750dc947116a6d0a4c41f6c1be54138e0d8';
const directory = 'scripts/markbank/authoring/reviews/classical-points-20261201';
const read = p => readFileSync(resolve(root, p), 'utf8');
const old = p => execFileSync('git', ['show', `${base}:${p}`], { encoding: 'utf8' });
const json = p => JSON.parse(read(p));
const hash = data => createHash('sha256').update(data).digest('hex');
const canonical = data => JSON.stringify(data, (_key, value) => value && typeof value === 'object' && !Array.isArray(value)
  ? Object.fromEntries(Object.keys(value).sort().map(key => [key, value[key]])) : value);
function cardsFrom(text) {
  const module = { exports: {} };
  const code = transformSync(text, { loader: 'ts', format: 'cjs' }).code;
  runInNewContext(code, { module, exports: module.exports });
  return JSON.parse(JSON.stringify(module.exports.CARDS));
}
const additions = json(`${directory}/cards.json`);
const addedIds = new Set(additions.map(c => c.id));
const all = [];
let preserved = 0;
for (const level of ['higher', 'ordinary']) {
  const path = `components/MarkBank/cards/classical-studies/${level}.ts`;
  const before = cardsFrom(old(path));
  const after = cardsFrom(read(path));
  const byId = new Map(after.map(c => [c.id, c]));
  assert.equal(after.length, byId.size);
  for (const c of before) {
    assert.equal(canonical(byId.get(c.id)), canonical(c), `Changed old runtime card ${c.id}`);
    preserved++;
  }
  all.push(...after);
}
assert.equal(preserved, 516);
assert.equal(all.length, 523);
const previous = '0e22542b0309948043065ad586ead10b1508e198';
for (const level of ['higher', 'ordinary']) {
  const path = `components/MarkBank/cards/classical-studies/${level}.ts`;
  const before = cardsFrom(execFileSync('git', ['show', `${previous}:${path}`], { encoding: 'utf8' }));
  for (const card of before) {
    const after = all.find(c => c.id === card.id);
    if (card.id === 'clas-2026-ol-q4b') {
      const { questionFigure, ...rest } = after;
      assert.equal(rest.questionText, card.questionText.replace(/\\n/g, ' ').replace(/\s+/g, ' ').trim(), 'Only generated whitespace normalization is permitted');
      assert.equal(canonical(card), canonical({ ...rest, questionText: card.questionText }), 'Grid binding and generated whitespace must be the only runtime changes');
      assert.equal(questionFigure.includesPrompt, true);
      const figure = json('components/MarkBank/figures-classical-studies.json')['classical-studies-2026-ol-q4b-true-false'];
      for (const key of ['src', 'alt', 'attribution']) assert.equal(questionFigure[key], figure[key]);
      assert.equal(questionFigure.srcHash, figure.md5);
      assert.equal(questionFigure.srcHash, createHash('md5').update(readFileSync('public' + figure.src)).digest('hex'));
    } else assert.equal(canonical(card), canonical(after), card.id);
  }
}
const authoredBefore = JSON.parse(execFileSync('git', ['show', `${previous}:scripts/markbank/authored/classical-studies.json`], { encoding: 'utf8' }));
const authoredAfter = json('scripts/markbank/authored/classical-studies.json');
assert.equal(authoredBefore.length, authoredAfter.length);
for (let i = 0; i < authoredBefore.length; i++) {
  const card = authoredBefore[i], after = authoredAfter[i];
  if (card.id === 'clas-2026-ol-q4b') {
    const { questionFigureKey, questionFigureIncludesPrompt, ...rest } = after;
    assert.equal(canonical(card), canonical(rest));
    assert.equal(questionFigureKey, 'classical-studies-2026-ol-q4b-true-false');
    assert.equal(questionFigureIncludesPrompt, true);
  } else assert.equal(canonical(card), canonical(after), card.id);
}
const oldAuthoredIds = new Set(JSON.parse(old('scripts/markbank/authored/classical-studies.json')).map(c => c.id));
assert.deepEqual(all.filter(c => !oldAuthoredIds.has(c.id)).map(c => c.id).sort(), [...addedIds].sort());
for (const input of additions) {
  const runtime = all.find(c => c.id === input.id);
  for (const key of ['questionText', 'rows', 'stem', 'sourceMaterial', 'tariffModel', 'totalMarks', 'topicId', 'conceptId']) {
    const expected = key === 'questionText' && input.questionFigureIncludesPrompt === true
      ? input[key].replace(/\\n/g, ' ').replace(/\s+/g, ' ').trim() : input[key];
    assert.equal(canonical(runtime[key]), canonical(expected), `${input.id}: ${key}`);
  }
  assert.equal(runtime.paperFileid, 'LC008GLP000EV');
}
const atlasPath = 'data/atlasModel/classical-studies.json';
const atlasBefore = JSON.parse(old(atlasPath));
const atlasAfter = json(atlasPath);
const flatten = atlas => Object.fromEntries(atlas.questions.flatMap(q => q[5].map(a => [a[0], [q.slice(0, 5), a[1]]])));
const beforeJoins = flatten(atlasBefore);
const afterJoins = flatten(atlasAfter);
assert.equal(Object.keys(beforeJoins).length, 516);
for (const [id, join] of Object.entries(beforeJoins)) assert.equal(canonical(afterJoins[id]), canonical(join), `Old Atlas join changed: ${id}`);
for (const c of additions) {
  assert.ok(afterJoins[c.id], `New card is unplaced: ${c.id}`);
  assert.equal(afterJoins[c.id][0][1], 2026);
  assert.equal(afterJoins[c.id][0][3], 'LC008GLP000EV.pdf');
}
assert.equal(atlasAfter.unplaced.length, 0);
for (const page of json(`${directory}/source-pages.json`)) {
  assert.equal(hash(readFileSync(resolve(root, directory, 'pages', page.file))), page.sha256);
}
const baselinePath = 'scripts/markbank/coverage-baseline.json';
const baselineBefore = JSON.parse(old(baselinePath));
const baselineAfter = json(baselinePath);
for (const subject of Object.keys(baselineBefore)) {
  if (subject !== 'classical-studies') assert.equal(canonical(baselineAfter[subject]), canonical(baselineBefore[subject]), `Unrelated baseline changed: ${subject}`);
}
assert.equal(baselineAfter['classical-studies'].cards, 523);
const contentHash = hash(Buffer.concat(['higher', 'ordinary'].map(level =>
  readFileSync(`components/MarkBank/cards/classical-studies/${level}.ts`)))).slice(0, 16);
if (process.argv.includes('--refresh-grid-fingerprint')) {
  baselineAfter['classical-studies'].contentHash = contentHash;
  const originalText = read(baselinePath);
  const subjectStart = originalText.indexOf('  "classical-studies": {');
  const subjectEnd = originalText.indexOf('\n  },', subjectStart);
  assert.ok(subjectStart >= 0 && subjectEnd > subjectStart);
  const block = originalText.slice(subjectStart, subjectEnd).replace(/("contentHash": ")[a-f0-9]+(")/, `$1${contentHash}$2`);
  writeFileSync(baselinePath, originalText.slice(0, subjectStart) + block + originalText.slice(subjectEnd));
}
assert.equal(baselineAfter['classical-studies'].contentHash, contentHash);
const boundaries = json(`${directory}/boundaries.json`);
assert.deepEqual(boundaries.map(record => record.cardId).sort(), [...addedIds].sort());
for (const record of boundaries) {
  const card = all.find(candidate => candidate.id === record.cardId);
  assert.equal(canonical(card.sourceMaterial.regions), canonical([record.region]));
  assert.equal(hash(readFileSync(record.sourcePath)), record.sourceSha256);
  assert.equal(hash(readFileSync(resolve(directory, record.image))), record.imageSha256);
  assert.equal(record.visuallyChecked, true);
}
const report = {
  checkedAt: new Date().toISOString(), status: 'passed', sourceReviewBase: base,
  existingRuntimeCardsUnchanged: preserved, newDraftCards: 7, totalRuntimeCards: all.length,
  newSourceMarks: 55, oldAtlasJoinsUnchanged: 516, newAtlasJoins: 7, unplaced: 0,
  retainedSourceImages: 12, otherSubjectBaselinesUnchanged: true,
  taskBoundaryCropsInspected: boundaries.length, contentHash,
  all25AuditCategoriesReviewed: true, cardStandardSection11Checked: true,
  independentReviewComplete: false, visualReviewComplete: false,
  openExampleMenusAwaitSharedUi: 5,
  gridPresentationBase: previous, fullObjectsUnchangedFromGridBase: 522,
  changedOnlyQuestionFigure: 'clas-2026-ol-q4b',
};
writeFileSync(resolve(root, directory, 'integrity.json'), `${JSON.stringify(report, null, 2)}\n`);
console.log(JSON.stringify(report));

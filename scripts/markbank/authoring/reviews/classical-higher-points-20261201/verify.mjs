import assert from 'node:assert/strict';
import { createHash } from 'node:crypto';
import { execFileSync } from 'node:child_process';
import { readFileSync, writeFileSync } from 'node:fs';
import { runInNewContext } from 'node:vm';
import { transformSync } from 'esbuild';

const base = '993682d35afc6770d737c0aa2fd21daec70162fe';
const dir = 'scripts/markbank/authoring/reviews/classical-higher-points-20261201/';
const read = p => readFileSync(p, 'utf8');
const json = p => JSON.parse(read(p));
const old = p => execFileSync('git', ['show', `${base}:${p}`], { encoding: 'utf8', maxBuffer: 8 * 1024 * 1024 });
const hash = data => createHash('sha256').update(data).digest('hex');
const canonical = data => JSON.stringify(data, (_key, v) => v && typeof v === 'object' && !Array.isArray(v)
  ? Object.fromEntries(Object.keys(v).sort().map(key => [key, v[key]])) : v);
const runtime = text => {
  const module = { exports: {} };
  runInNewContext(transformSync(text, { loader: 'ts', format: 'cjs' }).code, { module, exports: module.exports });
  return JSON.parse(JSON.stringify(module.exports.CARDS));
};
const additions = json(dir + 'cards.json'), added = new Set(additions.map(c => c.id));
const all = [], counts = {};
for (const level of ['higher', 'ordinary']) {
  const p = `components/MarkBank/cards/classical-studies/${level}.ts`;
  const before = runtime(old(p)), after = runtime(read(p));
  const byId = new Map(after.map(c => [c.id, c]));
  assert.equal(after.length, byId.size);
  for (const card of before) assert.equal(canonical(card), canonical(byId.get(card.id)), card.id);
  counts[level] = { preserved: before.length, total: after.length, idHash: hash(after.map(c => c.id).sort().join('\n')) };
  all.push(...after);
}
assert.equal(all.length, 522);
const previousHead = '9e1eb6c9e11c90b50ab6a6d113c8ab09b929ac3f';
const previousHigher = runtime(execFileSync('git', ['show', `${previousHead}:components/MarkBank/cards/classical-studies/higher.ts`], { encoding: 'utf8' }));
for (const card of previousHigher) {
  const after = all.find(c => c.id === card.id);
  if (card.id === 'clas-2026-hl-q3b') {
    const { questionFigure, ...beforeRest } = card;
    const { figure, questionFigure: imageC, ...afterRest } = after;
    assert.equal(canonical(beforeRest), canonical(afterRest), card.id);
    const { includesPrompt, ...beforeFigure } = questionFigure;
    assert.equal(includesPrompt, false);
    assert.equal(canonical(beforeFigure), canonical(figure), 'Only table placement changes');
    assert.equal(canonical(imageC), canonical(all.find(c => c.id === 'clas-2026-hl-q3a').questionFigure), 'Required Image C stays inline');
  } else assert.equal(canonical(card), canonical(after), card.id);
}
assert.deepEqual(all.filter(c => added.has(c.id)).map(c => c.id).sort(), [...added].sort());
assert.equal(canonical(json('scripts/markbank/authored/classical-studies.json')),
  canonical([...JSON.parse(old('scripts/markbank/authored/classical-studies.json')), ...additions]));
for (const input of additions) {
  const card = all.find(c => c.id === input.id);
  for (const k of ['questionText', 'rows', 'stem', 'sourceMaterial', 'tariffModel', 'totalMarks', 'topicId', 'conceptId']) {
    assert.equal(canonical(card[k]), canonical(input[k]), `${card.id}/${k}`);
  }
  assert.equal(card.paperFileid, 'LC008ALP000EV');
  for (const [inputField, outputField] of [['questionFigureKey', 'questionFigure'], ['figureKey', 'figure']]) {
    if (!input[inputField]) { assert.equal(card[outputField], undefined); continue; }
    const runtimeFigure = card[outputField];
    if (inputField === 'questionFigureKey') assert.equal(runtimeFigure.includesPrompt, false);
    else assert.equal(runtimeFigure.solution, undefined);
    const figure = json('components/MarkBank/figures-classical-studies.json')[input[inputField]];
    for (const key of ['src', 'alt', 'attribution']) assert.equal(runtimeFigure[key], figure[key]);
    assert.equal(runtimeFigure.srcHash, figure.md5);
    assert.equal(runtimeFigure.srcHash, createHash('md5').update(readFileSync('public' + runtimeFigure.src)).digest('hex'));
  }
}
const joins = atlas => Object.fromEntries(atlas.questions.flatMap(q => q[5].map(a => [a[0], [q.slice(0, 5), a[1]]])));
const path = 'data/atlasModel/classical-studies.json';
const beforeJoins = joins(JSON.parse(old(path))), atlas = json(path), afterJoins = joins(atlas);
assert.equal(Object.keys(beforeJoins).length, 516);
for (const [id, join] of Object.entries(beforeJoins)) assert.equal(canonical(join), canonical(afterJoins[id]), id);
for (const card of additions) {
  assert.equal(afterJoins[card.id][0][1], 2026);
  assert.equal(afterJoins[card.id][0][3], 'LC008ALP000EV.pdf');
  const topic = { 'classical-studies-3-0': 'mythology', 'classical-studies-3-1': 'temples', 'classical-studies-0-3': 'world-of-heroes' }[card.topicId];
  assert.deepEqual(afterJoins[card.id][1].map(i => atlas.topics[i].id ?? atlas.topics[i]), [`classical-studies-higher-${topic}`]);
}
assert.equal(atlas.unplaced.length, 0);
for (const region of json(dir + 'regions.json')) {
  assert.equal(region.visuallyChecked, true);
  assert.equal(hash(readFileSync(region.sourcePath)), region.sourceSha256);
  assert.equal(hash(readFileSync(region.src ? 'public' + region.src : region.reviewPath)), region.imageSha256);
}
const baselinePath = 'scripts/markbank/coverage-baseline.json';
const baseline = json(baselinePath), oldBaseline = JSON.parse(old(baselinePath));
for (const subject of Object.keys(oldBaseline)) if (subject !== 'classical-studies') {
  assert.equal(canonical(oldBaseline[subject]), canonical(baseline[subject]), subject);
}
const contentHash = hash(Buffer.concat(['higher', 'ordinary'].map(level => readFileSync(`components/MarkBank/cards/classical-studies/${level}.ts`)))).slice(0, 16);
assert.equal(baseline['classical-studies'].cards, 522);
assert.equal(baseline['classical-studies'].contentHash, contentHash);
// Refresh only after every old full card and Atlas join has been proved equal.
if (process.argv.includes('--refresh-preservation-pin')) {
  const p = 'test/markBankCardPreservation.test.ts';
  const previous = "['classical-studies:higher', CLAS_HIGHER, 242, '726c2fcc5e8d446be5a80096448b24b28e52cfb94312ad06b472b838b082c15d']";
  const replacement = `['classical-studies:higher', CLAS_HIGHER, 246, '${counts.higher.idHash}']`;
  const text = read(p);
  assert.ok(text.includes(previous) || text.includes(replacement));
  writeFileSync(p, text.replace(previous, replacement));
}
const report = { checkedAt: new Date().toISOString(), base, counts, priorFullObjectsAndJoinsPreserved: 516,
  previousHead, previousHeadFullObjectsPreserved: 517, previousHeadChangedOnlyTablePlacement: 'clas-2026-hl-q3b',
  newCards: 6, newMarks: 12, unplaced: 0, contentHash, sourceRegionsInspected: 4,
  independentReview: false, approvedDesignVisualAcceptance: false, liveVerified: false };
writeFileSync(dir + 'integrity.json', JSON.stringify(report, null, 2) + '\n');
console.log(JSON.stringify(report));

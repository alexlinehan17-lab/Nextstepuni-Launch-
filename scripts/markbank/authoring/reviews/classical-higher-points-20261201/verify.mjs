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
assert.equal(all.length, 518);
assert.deepEqual(all.filter(c => added.has(c.id)).map(c => c.id).sort(), [...added].sort());
assert.equal(canonical(json('scripts/markbank/authored/classical-studies.json')),
  canonical([...JSON.parse(old('scripts/markbank/authored/classical-studies.json')), ...additions]));
for (const input of additions) {
  const card = all.find(c => c.id === input.id);
  for (const k of ['questionText', 'rows', 'stem', 'sourceMaterial', 'tariffModel', 'totalMarks', 'topicId', 'conceptId']) {
    assert.equal(canonical(card[k]), canonical(input[k]), `${card.id}/${k}`);
  }
  assert.equal(card.paperFileid, 'LC008ALP000EV');
  assert.equal(card.questionFigure.includesPrompt, false);
  const figure = json('components/MarkBank/figures-classical-studies.json')[input.questionFigureKey];
  for (const key of ['src', 'alt', 'attribution']) assert.equal(card.questionFigure[key], figure[key]);
  assert.equal(card.questionFigure.srcHash, figure.md5);
  assert.equal(card.questionFigure.srcHash, createHash('md5').update(readFileSync('public' + card.questionFigure.src)).digest('hex'));
}
const joins = atlas => Object.fromEntries(atlas.questions.flatMap(q => q[5].map(a => [a[0], [q.slice(0, 5), a[1]]])));
const path = 'data/atlasModel/classical-studies.json';
const beforeJoins = joins(JSON.parse(old(path))), atlas = json(path), afterJoins = joins(atlas);
assert.equal(Object.keys(beforeJoins).length, 516);
for (const [id, join] of Object.entries(beforeJoins)) assert.equal(canonical(join), canonical(afterJoins[id]), id);
for (const card of additions) {
  assert.equal(afterJoins[card.id][0][1], 2026);
  assert.equal(afterJoins[card.id][0][3], 'LC008ALP000EV.pdf');
  assert.deepEqual(afterJoins[card.id][1].map(i => atlas.topics[i].id ?? atlas.topics[i]), ['classical-studies-higher-mythology']);
}
assert.equal(atlas.unplaced.length, 0);
for (const region of json(dir + 'regions.json')) {
  assert.equal(region.visuallyChecked, true);
  assert.equal(hash(readFileSync(region.sourcePath)), region.sourceSha256);
  assert.equal(hash(readFileSync('public' + region.src)), region.imageSha256);
}
const baselinePath = 'scripts/markbank/coverage-baseline.json';
const baseline = json(baselinePath), oldBaseline = JSON.parse(old(baselinePath));
for (const subject of Object.keys(oldBaseline)) if (subject !== 'classical-studies') {
  assert.equal(canonical(oldBaseline[subject]), canonical(baseline[subject]), subject);
}
const contentHash = hash(Buffer.concat(['higher', 'ordinary'].map(level => readFileSync(`components/MarkBank/cards/classical-studies/${level}.ts`)))).slice(0, 16);
assert.equal(baseline['classical-studies'].cards, 518);
assert.equal(baseline['classical-studies'].contentHash, contentHash);
// Refresh only after every old full card and Atlas join has been proved equal.
if (process.argv.includes('--refresh-preservation-pin')) {
  const p = 'test/markBankCardPreservation.test.ts';
  const previous = "['classical-studies:higher', CLAS_HIGHER, 240, 'c7ef8e6be63fdd3108213d5f94333eff67b067893036821eb3164bbedffe0c66']";
  const replacement = `['classical-studies:higher', CLAS_HIGHER, 242, '${counts.higher.idHash}']`;
  const text = read(p);
  assert.ok(text.includes(previous) || text.includes(replacement));
  writeFileSync(p, text.replace(previous, replacement));
}
const report = { checkedAt: new Date().toISOString(), base, counts, priorFullObjectsAndJoinsPreserved: 516,
  newCards: 2, newMarks: 6, unplaced: 0, contentHash, sourceRegionsInspected: 2,
  independentReview: false, approvedDesignVisualAcceptance: false, liveVerified: false };
writeFileSync(dir + 'integrity.json', JSON.stringify(report, null, 2) + '\n');
console.log(JSON.stringify(report));

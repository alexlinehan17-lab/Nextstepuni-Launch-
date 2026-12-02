import assert from 'node:assert/strict';
import { readFileSync, writeFileSync } from 'node:fs';
import { execFileSync } from 'node:child_process';
import { createHash } from 'node:crypto';
import { transformSync } from 'esbuild';
import { runInNewContext } from 'node:vm';

const dir = 'scripts/markbank/authoring/reviews/classical-2010-ordinary-roman-20261202/';
const main = '3239605362342327df026204d2abb7a2f20f3e8f';
const eightHead = 'dd131994cb9b97ac5629cc2585a716c63de62ad7';
const canonical = value => JSON.stringify(value, (_k, v) => v && typeof v === 'object' && !Array.isArray(v)
  ? Object.fromEntries(Object.keys(v).sort().map(k => [k, v[k]])) : v);
const old = (commit, path) => execFileSync('git', ['show', `${commit}:${path}`], { encoding: 'utf8', maxBuffer: 8 * 1024 * 1024 });
const hash = data => createHash('sha256').update(data).digest('hex');
const runtime = text => {
  const module = { exports: {} };
  runInNewContext(transformSync(text, { loader: 'ts', format: 'cjs' }).code, { module, exports: module.exports });
  return JSON.parse(JSON.stringify(module.exports.CARDS));
};
const five = JSON.parse(readFileSync(dir + 'draft-cards.json', 'utf8')).map(c => c.id);
const eight = JSON.parse(readFileSync('scripts/markbank/authoring/reviews/classical-2010-ordinary-temples-20261202/draft-cards.json', 'utf8')).map(c => c.id);
const additions = new Set([...eight, ...five]);
assert.equal(additions.size, 13);
const all = [], mainCards = [], eightCards = [];
for (const level of ['higher', 'ordinary']) {
  const path = `components/MarkBank/cards/classical-studies/${level}.ts`;
  all.push(...runtime(readFileSync(path, 'utf8')));
  mainCards.push(...runtime(old(main, path)));
  eightCards.push(...runtime(old(eightHead, path)));
}
assert.equal(all.length, 644);
assert.equal(mainCards.length, 631);
assert.equal(canonical(all.filter(c => !additions.has(c.id))), canonical(mainCards));
assert.equal(canonical(all.filter(c => eight.includes(c.id))), canonical(eightCards.filter(c => eight.includes(c.id))));
assert.equal(all.filter(c => additions.has(c.id)).reduce((n, c) => n + c.totalMarks, 0), 125);
const path = 'data/atlasModel/classical-studies.json';
const atlas = JSON.parse(readFileSync(path, 'utf8')), mainAtlas = JSON.parse(old(main, path));
const joins = file => Object.fromEntries(file.questions.flatMap(q => q[5].map(([id, topics]) => [id, topics])));
const currentJoins = joins(atlas), mainJoins = joins(mainAtlas);
assert.equal(canonical(atlas.topics), canonical(mainAtlas.topics));
assert.equal(canonical(atlas.groups), canonical(mainAtlas.groups));
for (const [id, value] of Object.entries(mainJoins)) assert.equal(canonical(currentJoins[id]), canonical(value));
assert.equal(Object.keys(currentJoins).length, 644);
assert.deepEqual(atlas.unplaced, []);
const receipt = {
  at: new Date().toISOString(), mainBase: main, acceptedEightHead: eightHead,
  sourceHead: execFileSync('git', ['rev-parse', 'HEAD'], { encoding: 'utf8' }).trim(),
  cards: all.length, priorMainFullObjectsAndOrderExact: mainCards.length,
  priorMainJoinsExact: Object.keys(mainJoins).length, addedIds: [...additions], addedPrintedPracticeMarks: 125,
  acceptedEightFullObjectsExact: true, acceptedEightObjectSha256: hash(canonical(all.filter(c => eight.includes(c.id)))),
  runtimeFullObjectsSha256: hash(canonical(all)), unplaced: 0,
  releaseScope: 'Thirteen-card union integrated with actual main after495; final-headCI and serialized live release still required.',
  romanVisualAcceptance: false, productionAcceptance: false,
};
writeFileSync(dir + 'release-union.json', JSON.stringify(receipt, null, 2) + '\n');
console.log(JSON.stringify(receipt));

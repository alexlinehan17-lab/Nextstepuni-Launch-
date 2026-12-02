import assert from 'node:assert/strict';
import { createHash } from 'node:crypto';
import { execFileSync } from 'node:child_process';
import { readFileSync, writeFileSync } from 'node:fs';
import { runInNewContext } from 'node:vm';
import { transformSync } from 'esbuild';

const base = '6379618bbbbb8660db2d5fa808049b752242d125';
const dir = 'scripts/markbank/authoring/reviews/classical-2024-higher-guidance-20261202/';
const read = p => readFileSync(p, 'utf8');
const json = p => JSON.parse(read(p));
const old = p => execFileSync('git', ['show', `${base}:${p}`], { encoding: 'utf8', maxBuffer: 8 * 1024 * 1024 });
const hash = data => createHash('sha256').update(data).digest('hex');
const canonical = data => JSON.stringify(data, (_key, v) => v && typeof v === 'object' && !Array.isArray(v)
  ? Object.fromEntries(Object.keys(v).sort().map(key => [key, v[key]])) : v);
const equal = (a, b, label) => assert.equal(canonical(a), canonical(b), label);
const runtime = text => {
  const module = { exports: {} };
  runInNewContext(transformSync(text, { loader: 'ts', format: 'cjs' }).code, { module, exports: module.exports });
  return JSON.parse(JSON.stringify(module.exports.CARDS));
};
const additions = json(dir + 'cards.json'), added = new Set(additions.map(c => c.id));
equal([...added].sort(), ['clas-2024-hl-q1b', 'clas-2024-hl-q7a', 'clas-2024-hl-q9b']);
const all = [], counts = {}, cardHashes = {};
for (const level of ['higher', 'ordinary']) {
  const p = `components/MarkBank/cards/classical-studies/${level}.ts`;
  const before = runtime(old(p)), after = runtime(read(p));
  const byId = new Map(after.map(c => [c.id, c]));
  assert.equal(after.length, byId.size);
  for (const card of before) equal(card, byId.get(card.id), card.id);
  equal(after.filter(c => !added.has(c.id)).map(c => c.id), before.map(c => c.id), `${level} original order`);
  counts[level] = { preserved: before.length, total: after.length,
    idHash: hash(after.map(c => c.id).sort().join('\n')), fileSha256: hash(readFileSync(p)) };
  for (const card of after) cardHashes[card.id] = hash(canonical(card));
  all.push(...after);
}
assert.equal(all.length, 602);
assert.equal(counts.higher.preserved + counts.ordinary.preserved, 599);
assert.equal(counts.higher.total, 275); assert.equal(counts.ordinary.total, 327);
equal(all.filter(c => added.has(c.id)).map(c => c.id).sort(), [...added].sort());
const authoredPath = 'scripts/markbank/authored/classical-studies.json';
equal(json(authoredPath), [...JSON.parse(old(authoredPath)), ...additions], 'all 599 authored objects and order');
const figuresPath = 'components/MarkBank/figures-classical-studies.json';
const figures = json(figuresPath), oldFigures = JSON.parse(old(figuresPath));
assert.equal(Object.keys(figures).length, Object.keys(oldFigures).length + 2);
for (const [key, figure] of Object.entries(oldFigures)) equal(figures[key], figure, key);
for (const [key, figure] of Object.entries(figures)) {
  const bytes = readFileSync('public' + figure.src);
  assert.equal(createHash('md5').update(bytes).digest('hex'), figure.md5, key);
  if (oldFigures[key]) {
    const oldBytes = execFileSync('git', ['show', `${base}:public${figure.src}`], { maxBuffer: 8 * 1024 * 1024 });
    assert.equal(hash(bytes), hash(oldBytes), `${key} original pixels`);
  }
}
for (const input of additions) {
  const card = all.find(c => c.id === input.id);
  for (const key of ['questionText', 'rows', 'stem', 'sourceMaterial', 'tariffModel', 'totalMarks', 'topicId', 'conceptId']) {
    equal(card[key], input[key], `${card.id}/${key}`);
  }
  assert.equal(card.paperFileid, 'LC008ALP000EV'); assert.equal(card.year, 2024);
  assert.equal(card.figure, undefined);
  if (!input.questionFigureKey) assert.equal(card.questionFigure, undefined);
  else {
    const figure = figures[input.questionFigureKey];
    for (const key of ['src', 'alt', 'attribution']) assert.equal(card.questionFigure[key], figure[key]);
    assert.equal(card.questionFigure.srcHash, figure.md5);
    assert.equal(card.questionFigure.includesPrompt, input.questionFigureIncludesPrompt);
  }
  for (const region of card.sourceMaterial.regions) {
    const coordinates = Array.isArray(region) ? region : region.r;
    assert.equal(coordinates.length, 4);
    assert.ok(coordinates.every(n => typeof n === 'number' && n >= 0 && n <= 1));
    assert.ok(coordinates[0] < coordinates[2] && coordinates[1] < coordinates[3]);
    if (!Array.isArray(region)) assert.ok(card.sourceMaterial.pages.includes(region.p));
  }
}
const filingPath = 'scripts/atlas-model/filings/classical-studies.json';
const previousFilings = JSON.parse(old(filingPath)), currentFilings = json(filingPath);
for (const key of Object.keys(previousFilings).filter(k => k !== 'asks')) equal(currentFilings[key], previousFilings[key], key);
for (const [id, filing] of Object.entries(previousFilings.asks)) equal(currentFilings.asks[id], filing, id);
assert.equal(Object.keys(currentFilings.asks).length, Object.keys(previousFilings.asks).length + 3);
const joins = atlas => Object.fromEntries(atlas.questions.flatMap(q => q[5].map(a => [a[0], [q.slice(0, 5), a[1]]])));
const atlasPath = 'data/atlasModel/classical-studies.json';
const previousAtlas = JSON.parse(old(atlasPath)), atlas = json(atlasPath);
const previousJoins = joins(previousAtlas), currentJoins = joins(atlas);
assert.equal(Object.keys(previousJoins).length, 599); assert.equal(Object.keys(currentJoins).length, 602);
equal(atlas.topics, previousAtlas.topics, 'unchanged canonical topic registry');
for (const [id, join] of Object.entries(previousJoins)) equal(currentJoins[id], join, id);
const topicByCard = { 'clas-2024-hl-q1b': 'power-and-identity', 'clas-2024-hl-q7a': 'mythology', 'clas-2024-hl-q9b': 'world-of-heroes' };
for (const card of additions) {
  assert.equal(currentJoins[card.id][0][1], 2024);
  assert.equal(currentJoins[card.id][0][3], 'LC008ALP000EV.pdf');
  equal(currentJoins[card.id][1].map(i => atlas.topics[i].id ?? atlas.topics[i]), [`classical-studies-higher-${topicByCard[card.id]}`]);
}
assert.equal(atlas.unplaced.length, 0);
const exclusionsPath = 'scripts/markbank/authoring/exclusions/classical-studies.json';
const refs = new Set(additions.map(c => c.questionRef));
equal(json(exclusionsPath), JSON.parse(old(exclusionsPath)).filter(e => !refs.has(e.ref)), 'only three superseded exclusions removed');
const fullPages = json(dir + 'full-pages.json'), regions = json(dir + 'regions.json');
assert.equal(fullPages.length, 9); assert.equal(regions.length, 13);
for (const item of [...fullPages, ...regions]) {
  assert.equal(item.visuallyChecked, true); assert.ok(item.checkedAt);
  assert.equal(hash(readFileSync(item.sourcePath)), item.sourceSha256);
  assert.equal(hash(readFileSync(item.reviewPath)), item.imageSha256);
  if (item.src) assert.equal(hash(readFileSync('public' + item.src)), item.imageSha256);
}
const baselinePath = 'scripts/markbank/coverage-baseline.json';
const baseline = json(baselinePath), oldBaseline = JSON.parse(old(baselinePath));
for (const subject of Object.keys(oldBaseline)) if (subject !== 'classical-studies') equal(baseline[subject], oldBaseline[subject], subject);
const contentHash = hash(Buffer.concat(['higher', 'ordinary'].map(level => readFileSync(`components/MarkBank/cards/classical-studies/${level}.ts`)))).slice(0, 16);
assert.equal(baseline['classical-studies'].cards, 602); assert.equal(baseline['classical-studies'].contentHash, contentHash);
// Every previous full object, order, filing, asset and Atlas join is verified before changing pins.
if (process.argv.includes('--refresh-preservation-pin')) {
  const p = 'test/markBankCardPreservation.test.ts';
  const previous = "['classical-studies:higher', CLAS_HIGHER, 272, '66b24d9533bb428e901df25bcd20945f3e623e5632cf98ea6b047d48e79b6596']";
  const replacement = `['classical-studies:higher', CLAS_HIGHER, 275, '${counts.higher.idHash}']`;
  let text = read(p); assert.ok(text.includes(previous) || text.includes(replacement)); text = text.replace(previous, replacement);
  for (const prefix of ['+ peDeferredTotal', '+ russianAdditionIds.size']) {
    assert.ok(text.includes(prefix + ' + 83') || text.includes(prefix + ' + 86'));
    text = text.replace(prefix + ' + 83', prefix + ' + 86');
  }
  writeFileSync(p, text);
}
const report = { checkedAt: new Date().toISOString(), base, counts, priorFullObjectsOrderAndJoinsPreserved: 599,
  newCards: 3, newMarks: 28, unplaced: 0, contentHash, sourceFullPagesInspected: 9, sourceRegionsInspected: 13,
  cardHashes, independentReview: false, approvedDesignVisualAcceptance: false, liveVerified: false };
writeFileSync(dir + 'integrity.json', JSON.stringify(report, null, 2) + '\n');
console.log(JSON.stringify({ ...report, cardHashes: `${Object.keys(cardHashes).length} complete runtime hashes recorded` }));

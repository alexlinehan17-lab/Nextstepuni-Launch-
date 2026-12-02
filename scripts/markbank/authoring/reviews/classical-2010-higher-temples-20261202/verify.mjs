import assert from 'node:assert/strict';
import { readFileSync, writeFileSync } from 'node:fs';
import { execFileSync } from 'node:child_process';
import { createHash } from 'node:crypto';
import { transformSync } from 'esbuild';
import { runInNewContext } from 'node:vm';
const dir = 'scripts/markbank/authoring/reviews/classical-2010-higher-temples-20261202/';
const inputs = JSON.parse(readFileSync(dir + 'inputs.json', 'utf8'));
const drafts = JSON.parse(readFileSync(dir + 'draft-cards.json', 'utf8'));
const ids = new Set(drafts.map(c => c.id));
const canonical = value => JSON.stringify(value, (_k, v) => v && typeof v === 'object' && !Array.isArray(v)
  ? Object.fromEntries(Object.keys(v).sort().map(k => [k, v[k]])) : v);
const old = path => execFileSync('git', ['show', `${inputs.base}:${path}`], { encoding: 'utf8', maxBuffer: 8 * 1024 * 1024 });
const runtime = text => {
  const module = { exports: {} };
  runInNewContext(transformSync(text, { loader: 'ts', format: 'cjs' }).code, { module, exports: module.exports });
  return JSON.parse(JSON.stringify(module.exports.CARDS));
};
let count = 0, oldCount = 0;
const runtimeNew = [];
for (const path of ['scripts/markbank/authored/classical-studies.json', 'components/MarkBank/cards/classical-studies/higher.ts', 'components/MarkBank/cards/classical-studies/ordinary.ts']) {
  const parse = path.endsWith('.json') ? JSON.parse : runtime;
  const before = parse(old(path)), after = parse(readFileSync(path, 'utf8'));
  assert.equal(new Set(after.map(c => c.id)).size, after.length, path);
  assert.equal(canonical(after.filter(c => !ids.has(c.id))), canonical(before), 'All625previous full objects and relative order exact');
  if (path.endsWith('.json')) assert.equal(canonical(after.filter(c => ids.has(c.id))), canonical(drafts));
  else { count += after.length; oldCount += before.length; runtimeNew.push(...after.filter(c => ids.has(c.id))); }
}
assert.equal(count, 631); assert.equal(oldCount, 625); assert.equal(runtimeNew.length, 6);
for (const c of runtimeNew) {
  const source = drafts.find(d => d.id === c.id);
  for (const key of ['id', 'subjectId', 'level', 'year', 'topicId', 'conceptId', 'questionRef', 'questionText', 'stem', 'rows', 'tariffModel', 'totalMarks', 'sourceMaterial', 'additionalSourceMaterials']) {
    assert.equal(canonical(c[key]), canonical(source[key]), `${c.id}:${key}`);
  }
  assert.equal(c.questionFigure.includesPrompt, false);
  assert.equal(c.questionFigure.src, `/exam-figures/classical-studies/${source.questionFigureKey}.png`);
  const scheme = c.additionalSourceMaterials.at(-1);
  assert.equal(scheme.documentKind, 'scheme');
  assert.equal(scheme.kind, 'marking-scheme');
  assert.equal(scheme.sourceFileid, 'LC008ALP000EV');
}
const figurePath = 'components/MarkBank/figures-classical-studies.json';
const beforeFigures = JSON.parse(old(figurePath)), figures = JSON.parse(readFileSync(figurePath, 'utf8'));
for (const [key, value] of Object.entries(beforeFigures)) assert.equal(canonical(figures[key]), canonical(value));
const addedFigures = Object.keys(figures).filter(key => !(key in beforeFigures));
assert.deepEqual(addedFigures.sort(), [...inputs.newFigures].sort());
for (const key of addedFigures) assert.equal(createHash('md5').update(readFileSync('public' + figures[key].src)).digest('hex'), figures[key].md5);
const filingPath = 'scripts/atlas-model/filings/classical-studies.json';
const beforeFilings = JSON.parse(old(filingPath)), filings = JSON.parse(readFileSync(filingPath, 'utf8'));
for (const [id, value] of Object.entries(beforeFilings.asks)) assert.equal(canonical(filings.asks[id]), canonical(value));
for (const id of ids) assert.deepEqual(filings.asks[id], [['classical-studies-higher-temples'], 'r2']);
assert.equal(canonical(filings.groups), canonical(beforeFilings.groups));
const atlasPath = 'data/atlasModel/classical-studies.json';
const beforeAtlas = JSON.parse(old(atlasPath)), atlas = JSON.parse(readFileSync(atlasPath, 'utf8'));
assert.equal(canonical(atlas.groups), canonical(beforeAtlas.groups));
assert.equal(canonical(atlas.topics), canonical(beforeAtlas.topics));
const joins = file => Object.fromEntries(file.questions.flatMap(q => q[5].map(([id, topics]) => [id, topics])));
const beforeJoins = joins(beforeAtlas), afterJoins = joins(atlas);
assert.equal(Object.keys(afterJoins).length, 631); assert.equal(atlas.unplaced.length, 0);
for (const [id, value] of Object.entries(beforeJoins)) assert.equal(canonical(afterJoins[id]), canonical(value));
for (const id of ids) assert.deepEqual(afterJoins[id].map(i => atlas.topics[i].id), ['classical-studies-higher-temples']);
if (process.argv.includes('--refresh-preservation-pin')) {
  const p = 'test/markBankCardPreservation.test.ts';
  let text = readFileSync(p, 'utf8');
  const cards = runtime(readFileSync('components/MarkBank/cards/classical-studies/higher.ts', 'utf8'));
  const digest = createHash('sha256').update(cards.map(c => c.id).sort().join('\n')).digest('hex');
  const oldPin = "['classical-studies:higher', CLAS_HIGHER, 275, '7e7bc7c07a925379f8953eeccbc9557fe4173af1d5b3d2201668c91ba44059ca']";
  const newPin = `['classical-studies:higher', CLAS_HIGHER, 281, '${digest}']`;
  assert.ok(text.includes(oldPin) || text.includes(newPin));
  text = text.replace(oldPin, newPin);
  for (const [from, to] of [['+ peDeferredTotal + 109);', '+ peDeferredTotal + 115);'], ['+ russianAdditionIds.size + 109', '+ russianAdditionIds.size + 115']]) {
    assert.ok(text.includes(from) || text.includes(to));
    text = text.replace(from, to);
  }
  text = text.replace('One hundred and nine source-checked Classical Higher and Ordinary additions, 2 Dec 2026.', 'One hundred and nine released Classical additions plus six independently reviewed 2010 temple tasks, 2 Dec 2026.');
  writeFileSync(p, text);
}
if (process.argv.includes('--final')) {
  const p = 'scripts/markbank/coverage-baseline.json';
  const before = JSON.parse(execFileSync('git', ['show', `1a91cba0c743cc22c38bbfaba1e614e944b6ccdc:${p}`], { encoding: 'utf8' })), after = JSON.parse(readFileSync(p, 'utf8'));
  for (const key of Object.keys(before)) if (key !== 'classical-studies') assert.equal(canonical(after[key]), canonical(before[key]), key);
  const measured = JSON.parse(readFileSync(dir + 'measurement.json', 'utf8'));
  assert.equal(measured.cards, 631); assert.deepEqual(measured.orphans, []); assert.deepEqual(measured.unparsed, []);
  assert.equal(after['classical-studies'].cards, 631); assert.equal(after['classical-studies'].covered, measured.covered);
  assert.equal(after['classical-studies'].open, measured.open);
  assert.ok(measured.covered > before['classical-studies'].covered && measured.open < before['classical-studies'].open);
  const digest = createHash('sha256');
  for (const level of ['higher', 'ordinary']) digest.update(readFileSync(`components/MarkBank/cards/classical-studies/${level}.ts`));
  assert.equal(after['classical-studies'].contentHash, digest.digest('hex').slice(0, 16));
}
const sourceProof = JSON.parse(readFileSync(dir + 'source-proof.json', 'utf8'));
const accepted = new Map();
for (const packet of sourceProof.acceptedPacketInputs) {
  const data = readFileSync(dir + packet.file);
  assert.equal(createHash('sha256').update(data).digest('hex'), packet.sha256);
  const receipt = JSON.parse(readFileSync(dir + packet.independentReceipt, 'utf8'));
  assert.equal(packet.sha256, receipt[packet.receiptKey]);
  for (const card of JSON.parse(data)) accepted.set(card.id, card);
}
for (const draft of drafts) assert.equal(canonical(draft), canonical(accepted.get(draft.id)), draft.id + ': exact independent accepted source');
let ownRegions = 0;
for (const draft of drafts) for (const source of [draft.sourceMaterial, ...draft.additionalSourceMaterials]) {
  for (const region of source.regions) {
    const bindings = sourceProof.ownSourceRegionBindings.filter(b => b.id === draft.id && b.label === source.label
      && b.sourceFileid === source.sourceFileid && b.page === region.p && canonical(b.region) === canonical(region.r));
    assert.equal(bindings.length, 1, draft.id + ':' + source.label);
    const binding = bindings[0];
    assert.equal(binding.documentKind, source.documentKind === 'scheme' ? 'markingschemes' : 'exampapers');
    assert.equal(createHash('sha256').update(readFileSync(dir + binding.file)).digest('hex'), binding.sha256);
    ownRegions++;
  }
}
assert.equal(ownRegions, 22);
const report = { base: inputs.base, cards: count, previousFullObjectsExact: oldCount, additions: [...ids], sourceFieldsExact: true, acceptedSourceObjects: 6, ownSourceRegionsReplayed: ownRegions,
  atlasJoins: 631, unplaced: 0, previousJoinsExact: 625, addedFigures, independentSourceAndFilingsAccepted: true,
  visualAcceptance: false, released: false };
writeFileSync(dir + 'integrity.json', JSON.stringify(report, null, 2) + '\n');
console.log(JSON.stringify(report));

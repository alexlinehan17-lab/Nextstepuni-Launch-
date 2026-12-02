import assert from 'node:assert/strict';
import { createHash } from 'node:crypto';
import { execFileSync } from 'node:child_process';
import { readFileSync, writeFileSync } from 'node:fs';
import { runInNewContext } from 'node:vm';
import { transformSync } from 'esbuild';

const dir = 'scripts/markbank/authoring/reviews/classical-reviewed-additions-20261202/';
const read = p => readFileSync(p, 'utf8');
const json = p => JSON.parse(read(p));
const inputs = json(dir + 'inputs.json');
const flag = process.argv.indexOf('--baseline-ref');
const baselineRef = flag >= 0 ? process.argv[flag + 1] : inputs.mainHead;
const old = (ref, p) => execFileSync('git', ['show', `${ref}:${p}`], { encoding: 'utf8', maxBuffer: 32 * 1024 * 1024 });
const hash = data => createHash('sha256').update(data).digest('hex');
const canonical = data => JSON.stringify(data, (_key, v) => v && typeof v === 'object' && !Array.isArray(v)
  ? Object.fromEntries(Object.keys(v).sort().map(key => [key, v[key]])) : v);
const exact = (a, b, label) => assert.equal(canonical(a), canonical(b), label);
const runtime = text => {
  const module = { exports: {} };
  runInNewContext(transformSync(text, { loader: 'ts', format: 'cjs' }).code, { module, exports: module.exports });
  return JSON.parse(JSON.stringify(module.exports.CARDS));
};
const sourcePath = 'scripts/markbank/authored/classical-studies.json';
const authored = json(sourcePath), byId = new Map(authored.map(c => [c.id, c]));
assert.equal(authored.length, 625);
assert.equal(byId.size, 625);
const expected = new Map();
for (const ref of [inputs.ordinaryHead, inputs.higherHead]) {
  for (const card of JSON.parse(old(ref, sourcePath))) {
    if (expected.has(card.id)) exact(card, expected.get(card.id), card.id);
    expected.set(card.id, card);
  }
}
assert.equal(expected.size, 625);
for (const [id, card] of expected) exact(byId.get(id), card, id);
const original = JSON.parse(old(inputs.mainHead, sourcePath));
assert.equal(original.length, 516);
for (const card of original) exact(byId.get(card.id), card, `Original ${card.id}`);

const all = [], counts = {};
for (const [level, ref, expectedCount] of [['higher', inputs.higherHead, 275], ['ordinary', inputs.ordinaryHead, 350]]) {
  const p = `components/MarkBank/cards/classical-studies/${level}.ts`;
  const before = runtime(old(ref, p)), after = runtime(read(p));
  exact(after, before, `${level}: every source full runtime object and order`);
  assert.equal(after.length, expectedCount);
  counts[level] = { total: after.length, idHash: hash(after.map(c => c.id).sort().join('\n')), runtimeSha256: hash(read(p)) };
  all.push(...after);
}

const joins = atlas => Object.fromEntries(atlas.questions.flatMap(q => q[5].map(a => [a[0], [q.slice(0, 5), a[1]]])));
const atlasPath = 'data/atlasModel/classical-studies.json';
const atlas = json(atlasPath), allJoins = joins(atlas);
assert.equal(Object.keys(allJoins).length, 625);
assert.equal(atlas.unplaced.length, 0);
for (const ref of [inputs.ordinaryHead, inputs.higherHead]) {
  for (const [id, join] of Object.entries(joins(JSON.parse(old(ref, atlasPath))))) exact(allJoins[id], join, `Atlas ${id}`);
}
const figuresPath = 'components/MarkBank/figures-classical-studies.json';
const figures = json(figuresPath), expectedFigures = {};
const assets = [];
for (const ref of [inputs.ordinaryHead, inputs.higherHead]) {
  for (const [key, figure] of Object.entries(JSON.parse(old(ref, figuresPath)))) {
    if (expectedFigures[key]) exact(figure, expectedFigures[key], key);
    expectedFigures[key] = figure;
    const p = `public${figure.src}`;
    const originalBytes = execFileSync('git', ['show', `${ref}:${p}`], { maxBuffer: 16 * 1024 * 1024 });
    assert.ok(readFileSync(p).equals(originalBytes), `${key}: exact reviewed pixels`);
  }
}
exact(figures, expectedFigures, 'All source figures retained exactly');
for (const [key, figure] of Object.entries(figures)) assets.push({ key, path: `public${figure.src}`, sha256: hash(readFileSync(`public${figure.src}`)) });

const coverage = json('scripts/markbank/coverage-baseline.json');
const priorCoverage = JSON.parse(old(baselineRef, 'scripts/markbank/coverage-baseline.json'));
for (const [subject, value] of Object.entries(priorCoverage)) if (subject !== 'classical-studies') exact(coverage[subject], value, subject);
assert.equal(coverage['classical-studies'].cards, 625);
const contentHash = hash(Buffer.concat(['higher', 'ordinary'].map(level => readFileSync(`components/MarkBank/cards/classical-studies/${level}.ts`)))).slice(0, 16);
assert.equal(coverage['classical-studies'].contentHash, contentHash);

// Only after proving every source full card, source asset and join unchanged.
if (process.argv.includes('--refresh-preservation-pin')) {
  const p = 'test/markBankCardPreservation.test.ts';
  let text = read(p);
  for (const [level, variable] of [['higher', 'CLAS_HIGHER'], ['ordinary', 'CLAS_ORDINARY']]) {
    const pattern = new RegExp(`\\['classical-studies:${level}', ${variable}, \\d+, '[a-f0-9]+'\\]`, 'g');
    assert.equal([...text.matchAll(pattern)].length, 1);
    text = text.replace(pattern, `['classical-studies:${level}', ${variable}, ${counts[level].total}, '${counts[level].idHash}']`);
  }
  for (const [pattern, replacement] of [
    [/\+ peDeferredTotal(?: \+ \d+)?\);/g, '+ peDeferredTotal + 109);'],
    [/\+ russianAdditionIds\.size(?: \+ \d+)?(?=\s*(?:\/\/[^\n]*)?\n)/g, '+ russianAdditionIds.size + 109'],
  ]) {
    assert.equal([...text.matchAll(pattern)].length, 1);
    text = text.replace(pattern, replacement);
  }
  text = text.replace(/(?:Eighty-three independently source-checked Classical Higher and Ordinary additions|One hundred and nine source-checked Classical Higher and Ordinary additions), 2 Dec 2026\./g, 'One hundred and nine source-checked Classical Higher and Ordinary additions, 2 Dec 2026.');
  writeFileSync(p, text);
}
const report = {
  checkedAt: new Date().toISOString(), inputs, baselineRef,
  authored: 625, unchangedOriginalFullObjects: 516, sourceAdditions: 109, independentlyReviewedAdditions: inputs.independentlyReviewedAdditions, independentReviewPending: inputs.independentReviewPending, visualReviewPending: inputs.visualReviewPending,
  higherAdditions: 35, ordinaryAdditions: 74, counts, contentHash,
  exactRuntimeObjects: 625, exactAtlasJoins: 625, unplaced: 0, assets,
  authoredHashes: Object.fromEntries(authored.map(c => [c.id, hash(canonical(c))])),
  releaseAcceptance: false, liveVerified: false,
};
writeFileSync(dir + 'integrity.json', JSON.stringify(report, null, 2) + '\n');
console.log(JSON.stringify({ authored: 625, unchangedOriginal: 516, additions: 109, counts, exactRuntimeAndJoins: true, exactAssets: assets.length }));

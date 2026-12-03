import assert from 'node:assert/strict';
import { readFileSync, writeFileSync } from 'node:fs';
import { execFileSync } from 'node:child_process';
import { createHash } from 'node:crypto';
import { transformSync } from 'esbuild';
import vm from 'node:vm';

const dir = 'scripts/markbank/authoring/reviews/classical-corrections-20261130/question-boundaries/';
const read = path => readFileSync(path, 'utf8');
const json = path => JSON.parse(read(path));
const review = json(dir + 'corrections.json');
const git = (ref, path) => execFileSync('git', ['show', `${ref}:${path}`], { encoding: 'utf8', maxBuffer: 8 * 1024 * 1024 });
const canonical = value => JSON.stringify(value, (_key, v) => v && typeof v === 'object' && !Array.isArray(v)
  ? Object.fromEntries(Object.keys(v).sort().map(key => [key, v[key]])) : v);
const hash = data => createHash('sha256').update(data).digest('hex');
const modulePath = level => `components/MarkBank/cards/classical-studies/${level}.ts`;
const runtime = ref => ['higher', 'ordinary'].flatMap(level => {
  const module = { exports: {} };
  vm.runInNewContext(transformSync(ref ? git(ref, modulePath(level)) : read(modulePath(level)),
    { loader: 'ts', format: 'cjs' }).code, { module, exports: module.exports });
  return JSON.parse(JSON.stringify(module.exports.CARDS));
});
const before = runtime(review.base), after = runtime();
const manifestPath = 'scripts/markbank/authored/classical-studies.json';
const oldManifest = JSON.parse(git(review.base, manifestPath)), manifest = json(manifestPath);
const ids = review.cards.map(record => record.id).sort();
for (const [oldCards, newCards] of [[before, after], [oldManifest, manifest]]) {
  assert.equal(newCards.length, 516);
  assert.deepEqual(newCards.map(card => card.id), oldCards.map(card => card.id));
  assert.deepEqual(newCards.filter((card, i) => canonical(card) !== canonical(oldCards[i])).map(card => card.id).sort(), ids);
  for (let i = 0; i < oldCards.length; i++) {
    const record = review.cards.find(record => record.id === oldCards[i].id);
    const expected = structuredClone(oldCards[i]);
    for (const field of record?.changedFields ?? []) expected[field] = structuredClone(record.after[field]);
    assert.equal(canonical(newCards[i]), canonical(expected), oldCards[i].id);
    for (const field of ['id', 'conceptId', 'questionText', 'questionRef', 'topicId', 'totalMarks', 'rows', 'tariffModel']) {
      assert.equal(canonical(newCards[i][field]), canonical(oldCards[i][field]), field + ': ' + oldCards[i].id);
    }
  }
}
const regions = json(dir + 'regions.json');
assert.equal(regions.images.length, 12);
assert.deepEqual(regions.cards.map(card => card.cardId).sort(), ids);
for (const region of regions.images) {
  assert.equal(hash(readFileSync(region.sourcePath)), region.sourceSha256);
  assert.equal(hash(readFileSync(dir + region.image)), region.imageSha256);
  assert.equal(region.visuallyChecked, true);
}
for (const record of review.cards) {
  assert.equal(canonical(oldManifest.find(card => card.id === record.id)), canonical(record.before));
  assert.equal(canonical(manifest.find(card => card.id === record.id)), canonical(record.after));
  const image = regions.images.find(image => image.image === regions.cards.find(card => card.cardId === record.id).image);
  assert.equal(canonical(image.region), canonical(record.region));
  assert.equal(image.pdfPage, record.pdfPage);
}
for (const path of ['test/markBankCardPreservation.test.ts', 'scripts/atlas-model/filings/classical-studies.json', 'data/atlasModel/classical-studies.json']) {
  assert.equal(read(path), git(review.base, path), path);
}
const baselinePath = 'scripts/markbank/coverage-baseline.json';
const oldBaseline = JSON.parse(git(review.base, baselinePath)), baseline = json(baselinePath);
const oldHash = oldBaseline['classical-studies'].contentHash;
const contentHash = hash(Buffer.concat(['higher', 'ordinary'].map(level => readFileSync(modulePath(level))))).slice(0, 16);
oldBaseline['classical-studies'].contentHash = baseline['classical-studies'].contentHash;
assert.equal(canonical(baseline), canonical(oldBaseline), 'Only this subject content hash may change');
if (process.argv.includes('--update-content-hash')) {
  const raw = read(baselinePath);
  const previous = `"contentHash": "${baseline['classical-studies'].contentHash}"`;
  assert.equal(raw.split(previous).length, 2, 'Fingerprint replacement must be unique');
  baseline['classical-studies'].contentHash = contentHash;
  writeFileSync(baselinePath, raw.replace(previous, `"contentHash": "${contentHash}"`));
}
assert.equal(baseline['classical-studies'].contentHash, contentHash);
const main = runtime('cd09d2ef4d7e42557aaf396ae381ad9d1b4c7c7d');
assert.equal(main.filter((card, i) => canonical(card) === canonical(after[i])).length, 488);
const report = {
  checkedAt: new Date().toISOString(), base: review.base,
  runtimeCards: 516, authoredCards: 516, changedSourceBindings: 23, unchangedFromPriorHead: 493,
  cumulativeChangedFromMain: 28, unchangedFromMain: 488, allQuestionTextRowsTotalsAndIdentitiesPreserved: true,
  visuallyInspectedDistinctRegions: 12, oldContentHash: oldHash, contentHash,
  fingerprints: review.cards.map(record => ({ id: record.id,
    auditBaselineFingerprint: hash(canonical({ ...main.find(card => card.id === record.id), _subject: 'classical-studies', _level: record.before.level })),
    currentRuntimeFingerprint: hash(canonical(after.find(card => card.id === record.id))) })),
  independentReview: false, approvedDesignVisualAcceptance: false, liveVerified: false,
};
writeFileSync(dir + 'integrity.json', JSON.stringify(report, null, 2) + '\n');
console.log(JSON.stringify({ changed: 23, preserved: 493, total: 516, contentHash, sourceRegions: 12 }));

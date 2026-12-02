import { readFileSync, writeFileSync } from 'node:fs';
import { execFileSync } from 'node:child_process';
import { createHash } from 'node:crypto';
import { transformSync } from 'esbuild';
import vm from 'node:vm';
import assert from 'node:assert/strict';

const dir = 'scripts/markbank/authoring/reviews/classical-corrections-20261130/audit-four/';
const review = JSON.parse(readFileSync(dir + 'corrections.json', 'utf8'));
const git = (ref, path) => execFileSync('git', ['show', `${ref}:${path}`], { encoding: 'utf8', maxBuffer: 8 * 1024 * 1024 });
const canonical = value => JSON.stringify(sort(value));
function sort(value) {
  if (Array.isArray(value)) return value.map(sort);
  if (value && typeof value === 'object') return Object.fromEntries(Object.keys(value).sort().map(key => [key, sort(value[key])]));
  return value;
}
const hash = data => createHash('sha256').update(data).digest('hex');
const load = code => {
  const module = { exports: {} };
  vm.runInNewContext(transformSync(code, { loader: 'ts', format: 'cjs' }).code, { module, exports: module.exports });
  return JSON.parse(JSON.stringify(module.exports.CARDS));
};
const cardsAt = ref => ['higher', 'ordinary'].flatMap(level => {
  const path = `components/MarkBank/cards/classical-studies/${level}.ts`;
  return load(ref ? git(ref, path) : readFileSync(path, 'utf8'));
});
const manifestPath = 'scripts/markbank/authored/classical-studies.json';
const original = JSON.parse(git(review.base, manifestPath));
const current = JSON.parse(readFileSync(manifestPath, 'utf8'));
const before = cardsAt(review.base), after = cardsAt();
const ids = review.cards.map(r => r.id).sort();
for (const [name, oldCards, newCards] of [['authored', original, current], ['runtime', before, after]]) {
  assert.equal(oldCards.length, 516);
  assert.deepEqual(newCards.map(c => c.id), oldCards.map(c => c.id));
  const changes = newCards.filter((c, i) => canonical(c) !== canonical(oldCards[i])).map(c => c.id).sort();
  assert.deepEqual(changes, ids, name);
  for (let i = 0; i < oldCards.length; i++) {
    for (const field of ['id', 'conceptId', 'questionRef', 'topicId', 'totalMarks']) assert.equal(newCards[i][field], oldCards[i][field], field);
  }
}
for (const record of review.cards) {
  assert.equal(canonical(original.find(c => c.id === record.id)), canonical(record.before));
  assert.equal(canonical(current.find(c => c.id === record.id)), canonical(record.after));
  const expected = structuredClone(before.find(c => c.id === record.id));
  for (const field of record.changedFields.filter(field => field !== 'notes')) expected[field] = structuredClone(record.after[field]);
  if (expected.sourceMaterial?.sourceLabel) delete expected.sourceMaterial.sourceLabel;
  assert.equal(canonical(after.find(c => c.id === record.id)), canonical(expected), record.id + ' served fields');
}
const pages = JSON.parse(readFileSync(dir + 'source-pages.json', 'utf8'));
for (const page of pages) {
  assert.equal(hash(readFileSync(page.sourcePath)), page.sourceSha256);
  assert.equal(hash(readFileSync(dir + page.image)), page.imageSha256);
  assert.equal(hash(readFileSync(dir + page.text)), page.textSha256);
  assert.equal(page.visuallyChecked, true);
}
const main = cardsAt(review.auditBaseline);
const fingerprints = review.cards.map(record => {
  const sourceCard = main.find(c => c.id === record.id);
  return { id: record.id,
    auditBaselineFingerprint: hash(canonical({ ...sourceCard, _subject: 'classical-studies', _level: sourceCard.level })),
    priorHeadFingerprint: hash(canonical(before.find(c => c.id === record.id))),
    repairedFingerprint: hash(canonical(after.find(c => c.id === record.id))) };
});
const auditRecords = JSON.parse(readFileSync(dir + 'audit-records.json', 'utf8'));
for (const record of auditRecords.records) {
  assert.equal(fingerprints.find(r => r.id === record.id).auditBaselineFingerprint, record.fingerprint,
    record.id + ' pinned audit fingerprint');
}
const unchangedPaths = ['test/markBankCardPreservation.test.ts', 'scripts/atlas-model/filings/classical-studies.json', 'data/atlasModel/classical-studies.json'];
for (const path of unchangedPaths) assert.equal(readFileSync(path, 'utf8'), git(review.base, path), path);
const oldBaseline = JSON.parse(git(review.base, 'scripts/markbank/coverage-baseline.json'));
const newBaseline = JSON.parse(readFileSync('scripts/markbank/coverage-baseline.json', 'utf8'));
const oldHash = oldBaseline['classical-studies'].contentHash;
const newHash = hash(Buffer.concat(['higher', 'ordinary'].map(level => readFileSync(`components/MarkBank/cards/classical-studies/${level}.ts`)))).slice(0, 16);
assert.equal(newBaseline['classical-studies'].contentHash, newHash, 'content fingerprint matches rebuilt runtime modules');
oldBaseline['classical-studies'].contentHash = newBaseline['classical-studies'].contentHash;
assert.equal(canonical(newBaseline), canonical(oldBaseline), 'only scoped content fingerprint may change');
const report = { checkedAt: new Date().toISOString(), base: review.base, authoredCards: 516, runtimeCards: 516,
  changedIds: ids, unchangedFromPriorHead: 509,
  unchangedFromMain: main.filter((c, i) => canonical(c) === canonical(after[i])).length,
  sourcePages: pages.length, exactAuthoredAndServedObjectsVerified: true, identitiesTotalsAndAtlasPreserved: true,
  fingerprints, previousContentHash: oldHash, newContentHash: newHash, independentReview: false,
  approvedDesignVisualAcceptance: false, liveVerified: false };
writeFileSync(dir + 'integrity.json', JSON.stringify(report, null, 2) + '\n');
console.log(JSON.stringify({ changed: ids.length, preserved: 509, sourcePages: pages.length, oldHash, newHash }));

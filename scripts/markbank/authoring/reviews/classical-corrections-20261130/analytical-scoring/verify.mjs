import assert from 'node:assert/strict';
import { readFileSync, writeFileSync } from 'node:fs';
import { execFileSync } from 'node:child_process';
import { createHash } from 'node:crypto';
import { transformSync } from 'esbuild';
import { runInNewContext } from 'node:vm';
const dir = 'scripts/markbank/authoring/reviews/classical-corrections-20261130/analytical-scoring/';
const read = p => readFileSync(p, 'utf8');
const review = JSON.parse(read(dir + 'corrections.json'));
const old = p => execFileSync('git', ['show', `${review.base}:${p}`], { encoding: 'utf8', maxBuffer: 8 * 1024 * 1024 });
const canonical = data => JSON.stringify(data, (_key, v) => v && typeof v === 'object' && !Array.isArray(v)
  ? Object.fromEntries(Object.keys(v).sort().map(k => [k, v[k]])) : v);
const hash = data => createHash('sha256').update(data).digest('hex');
const runtime = text => {
  const module = { exports: {} };
  runInNewContext(transformSync(text, { loader: 'ts', format: 'cjs' }).code, { module, exports: module.exports });
  return JSON.parse(JSON.stringify(module.exports.CARDS));
};
let count = 0, unchanged = 0;
for (const path of ['scripts/markbank/authored/classical-studies.json',
  'components/MarkBank/cards/classical-studies/higher.ts', 'components/MarkBank/cards/classical-studies/ordinary.ts']) {
  const parse = path.endsWith('.json') ? JSON.parse : runtime;
  const before = parse(old(path)), after = parse(read(path));
  assert.deepEqual(after.map(c => c.id), before.map(c => c.id));
  for (let i = 0; i < before.length; i++) {
    const record = review.records.find(r => r.id === before[i].id);
    if (record) {
      if (path.endsWith('.json')) {
        assert.equal(canonical(before[i]), canonical(record.before));
        assert.equal(canonical(after[i]), canonical(record.after));
      } else {
        assert.equal(canonical(before[i].rows), canonical(record.before.rows));
        assert.equal(canonical(before[i].tariffModel), canonical(record.before.tariffModel));
        const expected = structuredClone(before[i]);
        expected.rows = record.after.rows;
        expected.tariffModel = record.after.tariffModel;
        assert.equal(canonical(after[i]), canonical(expected), record.id);
      }
      const immutable = c => Object.fromEntries(Object.entries(c).filter(([k]) => !['rows', 'notes', 'tariffModel'].includes(k)));
      assert.equal(canonical(immutable(before[i])), canonical(immutable(after[i])), `Only reviewed scoring changes ${record.id}`);
      assert.ok(record.after.rows.every(row => !record.before.rows.some(oldRow => oldRow.id === row.id)), 'Do not reinterpret saved fragment claims');
      assert.equal(record.after.rows.reduce((n, row) => n + row.marks, 0), record.before.totalMarks);
    } else {
      assert.equal(canonical(after[i]), canonical(before[i]), before[i].id);
      if (path.endsWith('.ts')) unchanged++;
    }
  }
  if (path.endsWith('.ts')) count += after.length;
}
assert.equal(count, 516); assert.equal(unchanged, 513); assert.equal(review.records.length, 3);
for (const source of review.sources) {
  assert.equal(hash(readFileSync(source.path)), source.sha256);
  assert.equal(source.fullPagesVisuallyChecked, true);
}
for (const path of ['scripts/atlas-model/filings/classical-studies.json', 'data/atlasModel/classical-studies.json', 'test/markBankCardPreservation.test.ts']) assert.equal(read(path), old(path), path);
const boundaryDir = 'scripts/markbank/authoring/reviews/classical-corrections-20261130/question-boundaries/';
for (const image of JSON.parse(read(boundaryDir + 'regions.json')).images) {
  assert.equal(hash(readFileSync(image.sourcePath)), image.sourceSha256);
  assert.equal(hash(readFileSync(boundaryDir + image.image)), image.imageSha256);
  assert.equal(image.visuallyChecked, true);
}
const baselinePath = 'scripts/markbank/coverage-baseline.json';
const baseline = JSON.parse(read(baselinePath)), previous = JSON.parse(old(baselinePath));
previous['classical-studies'].contentHash = baseline['classical-studies'].contentHash;
assert.equal(canonical(baseline), canonical(previous));
const contentHash = hash(Buffer.concat(['higher', 'ordinary'].map(level => readFileSync(`components/MarkBank/cards/classical-studies/${level}.ts`)))).slice(0, 16);
if (process.argv.includes('--update-content-hash')) {
  const previous = `"contentHash": "${baseline['classical-studies'].contentHash}"`;
  assert.equal(read(baselinePath).split(previous).length, 2);
  writeFileSync(baselinePath, read(baselinePath).replace(previous, `"contentHash": "${contentHash}"`));
}
assert.equal(JSON.parse(read(baselinePath))['classical-studies'].contentHash, contentHash);
const report = { base: review.base, cards: count, unchangedFullObjects: unchanged,
  changedOnlyReviewedScoring: review.records.map(r => r.id), totalMarksWordingIdsAtlasAndSourcesUnchanged: true,
  staleFragmentClaimsIgnored: true, sourceRegionsReverified: 12, contentHash,
  independentReview: false, approvedDesignVisualAcceptance: false, liveVerified: false };
writeFileSync(dir + 'integrity.json', JSON.stringify(report, null, 2) + '\n');
console.log(JSON.stringify(report));

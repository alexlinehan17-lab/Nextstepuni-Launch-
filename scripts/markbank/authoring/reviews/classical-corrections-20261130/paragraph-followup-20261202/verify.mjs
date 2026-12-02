import assert from 'node:assert/strict';
import { readFileSync, writeFileSync } from 'node:fs';
import { execFileSync } from 'node:child_process';
import { createHash } from 'node:crypto';
import { transformSync } from 'esbuild';
import { runInNewContext } from 'node:vm';

const dir = 'scripts/markbank/authoring/reviews/classical-corrections-20261130/paragraph-followup-20261202/';
const read = p => readFileSync(p, 'utf8');
const json = p => JSON.parse(read(p));
const review = json(dir + 'source-paragraphs.json');
const old = p => execFileSync('git', ['show', `${review.base}:${p}`], { encoding: 'utf8', maxBuffer: 8 * 1024 * 1024 });
const canonical = data => JSON.stringify(data, (_key, v) => v && typeof v === 'object' && !Array.isArray(v)
  ? Object.fromEntries(Object.keys(v).sort().map(k => [k, v[k]])) : v);
const hash = data => createHash('sha256').update(data).digest('hex');
const runtime = text => {
  const module = { exports: {} };
  runInNewContext(transformSync(text, { loader: 'ts', format: 'cjs' }).code, { module, exports: module.exports });
  return JSON.parse(JSON.stringify(module.exports.CARDS));
};
const all = [];
let preservedRuntime = 0;
for (const path of ['scripts/markbank/authored/classical-studies.json',
  'components/MarkBank/cards/classical-studies/higher.ts', 'components/MarkBank/cards/classical-studies/ordinary.ts']) {
  const parse = path.endsWith('.json') ? JSON.parse : runtime;
  const before = parse(old(path)), after = parse(read(path));
  assert.deepEqual(after.map(c => c.id), before.map(c => c.id));
  for (let i = 0; i < before.length; i++) {
    const record = review.records.find(r => r.id === before[i].id);
    const expected = structuredClone(before[i]);
    if (record) {
      assert.equal(before[i].stem, record.before);
      assert.equal(record.before.replace(/\s+/g, ' '), record.after.replace(/\s+/g, ' '));
      assert.ok(record.after.includes('\n\n'), 'Source paragraph boundary required');
      expected.stem = record.after;
    } else if (path.endsWith('.ts')) preservedRuntime++;
    assert.equal(canonical(after[i]), canonical(expected), before[i].id);
  }
  if (path.endsWith('.ts')) all.push(...after);
}
assert.equal(all.length, 516);
assert.equal(preservedRuntime, 498);
assert.equal(review.records.length, 18);
for (const source of review.sources) {
  assert.equal(hash(readFileSync(source.pdf)), source.pdfSha256);
  assert.equal(hash(readFileSync(source.image)), source.imageSha256);
  assert.equal(source.actuallyViewed, true);
}
for (const path of ['scripts/atlas-model/filings/classical-studies.json', 'data/atlasModel/classical-studies.json', 'test/markBankCardPreservation.test.ts']) {
  assert.equal(read(path), old(path), path);
}
const boundaryDir = 'scripts/markbank/authoring/reviews/classical-corrections-20261130/question-boundaries/';
for (const image of json(boundaryDir + 'regions.json').images) {
  assert.equal(hash(readFileSync(image.sourcePath)), image.sourceSha256);
  assert.equal(hash(readFileSync(boundaryDir + image.image)), image.imageSha256);
  assert.equal(image.visuallyChecked, true);
}
const baselinePath = 'scripts/markbank/coverage-baseline.json';
const beforeBaseline = JSON.parse(old(baselinePath)), baseline = json(baselinePath);
const contentHash = hash(Buffer.concat(['higher', 'ordinary'].map(level => readFileSync(`components/MarkBank/cards/classical-studies/${level}.ts`)))).slice(0, 16);
beforeBaseline['classical-studies'].contentHash = baseline['classical-studies'].contentHash;
assert.equal(canonical(baseline), canonical(beforeBaseline));
if (process.argv.includes('--update-content-hash')) {
  const previous = `"contentHash": "${baseline['classical-studies'].contentHash}"`;
  assert.equal(read(baselinePath).split(previous).length, 2);
  writeFileSync(baselinePath, read(baselinePath).replace(previous, `"contentHash": "${contentHash}"`));
}
assert.equal(json(baselinePath)['classical-studies'].contentHash, contentHash);
const report = { base: review.base, cards: 516, unchangedFullObjects: 498, changedOnlySourceWhitespace: review.records.map(r => r.id),
  wordingMarksIdsAndAtlasUnchanged: true, sourceRegionsReverified: 12, contentHash,
  independentReview: false, approvedDesignVisualAcceptance: false, liveVerified: false };
writeFileSync(dir + 'integrity.json', JSON.stringify(report, null, 2) + '\n');
console.log(JSON.stringify(report));

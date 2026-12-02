import assert from 'node:assert/strict';
import { readFileSync, writeFileSync } from 'node:fs';
import { execFileSync } from 'node:child_process';
import { createHash } from 'node:crypto';
import { transformSync } from 'esbuild';
import { runInNewContext } from 'node:vm';
const dir = 'scripts/markbank/authoring/reviews/classical-corrections-20261130/answer-followup-20261202/';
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
// The historical516-card repair proof is retained verbatim on its exact subset.
// The separately released109 additions are independently proved equal to main.
const metadataMain = '1a91cba0c743cc22c38bbfaba1e614e944b6ccdc';
const incomingProof = {};
const currentHistoricalSubset = (path, parse, historical) => {
  const current = parse(read(path));
  const incoming = parse(execFileSync('git', ['show', `${metadataMain}:${path}`], { encoding: 'utf8', maxBuffer: 8 * 1024 * 1024 }));
  const original = parse(execFileSync('git', ['show', `723187026853809ae985a90e939676ff634baa01:${path}`], { encoding: 'utf8', maxBuffer: 8 * 1024 * 1024 }));
  const ids = new Set(historical.map(c => c.id));
  assert.equal(new Set(current.map(c => c.id)).size, current.length, path);
  assert.deepEqual(current.map(c => c.id), incoming.map(c => c.id), 'Every released identity/order preserved');
  assert.equal(canonical(incoming.filter(c => ids.has(c.id))), canonical(original), 'Incoming main did not change historical card content');
  const incomingNew = incoming.filter(c => !ids.has(c.id));
  const currentNew = current.filter(c => !ids.has(c.id));
  assert.equal(canonical(currentNew), canonical(incomingNew), 'All109 released additions remain exact complete objects');
  incomingProof[path] = { cards: current.length, historical: ids.size, addedIds: incomingNew.map(c => c.id), allNewFullObjectsExact: true };
  return current.filter(c => ids.has(c.id));
};
let count = 0, unchanged = 0;
for (const path of ['scripts/markbank/authored/classical-studies.json',
  'components/MarkBank/cards/classical-studies/higher.ts', 'components/MarkBank/cards/classical-studies/ordinary.ts']) {
  const parse = path.endsWith('.json') ? JSON.parse : runtime;
  const before = parse(old(path)), after = currentHistoricalSubset(path, parse, before);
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
        expected.totalMarks = record.after.totalMarks;
        assert.equal(canonical(after[i]), canonical(expected), record.id);
      }
      const immutable = c => Object.fromEntries(Object.entries(c).filter(([k]) => !['rows', 'notes', 'tariffModel', 'totalMarks'].includes(k)));
      assert.equal(canonical(immutable(before[i])), canonical(immutable(after[i])), `Only reviewed scoring changes ${record.id}`);
      if (!['clas-2021-ol-t8iic', 'clas-2023-hl-q10a'].includes(record.id)) assert.ok(record.after.rows.every(row => !record.before.rows.some(oldRow => oldRow.id === row.id)), 'Do not reinterpret saved fragment claims');
      assert.equal(record.after.rows.reduce((n, row) => n + row.marks, 0), record.after.totalMarks);
    } else {
      assert.equal(canonical(after[i]), canonical(before[i]), before[i].id);
      if (path.endsWith('.ts')) unchanged++;
    }
  }
  if (path.endsWith('.ts')) count += after.length;
}
const changedTotals = review.records.filter(r => r.before.totalMarks !== r.after.totalMarks);
assert.deepEqual(changedTotals.map(r => [r.id, r.before.totalMarks, r.after.totalMarks]), [['clas-2023-ol-q9a', 4, 10]]);
assert.equal(count, 516); assert.equal(unchanged, 497); assert.equal(review.records.length, 19);
const main = '723187026853809ae985a90e939676ff634baa01';
const cumulative = { main, cards: 516, unchangedFullObjects: 488, changedIds: [], changedTotals: [] };
for (const path of ['scripts/markbank/authored/classical-studies.json',
  'components/MarkBank/cards/classical-studies/higher.ts', 'components/MarkBank/cards/classical-studies/ordinary.ts']) {
  const parse = path.endsWith('.json') ? JSON.parse : runtime;
  const before = parse(execFileSync('git', ['show', `${main}:${path}`], { encoding: 'utf8', maxBuffer: 8 * 1024 * 1024 }));
  const predecessor = parse(old(path)), after = currentHistoricalSubset(path, parse, before);
  assert.deepEqual(after.map(c => c.id), before.map(c => c.id));
  const expected = before.filter((c, i) => canonical(c) !== canonical(predecessor[i])).map(c => c.id);
  const changed = before.filter((c, i) => canonical(c) !== canonical(after[i])).map(c => c.id);
  assert.deepEqual(changed, expected, 'No expansion beyond the existing repair batch');
  for (let i = 0; i < before.length; i++) {
    for (const key of ['id', 'conceptId', 'subjectId', 'level', 'year', 'topicId', 'questionRef']) {
      assert.equal(after[i][key], before[i][key], `${before[i].id}:${key}`);
    }
  }
  if (path.endsWith('.json')) {
    cumulative.changedIds = changed;
    cumulative.changedTotals = before.flatMap((c, i) => c.totalMarks === after[i].totalMarks ? [] : [[c.id, c.totalMarks, after[i].totalMarks]]);
    assert.equal(changed.length, 28);
    assert.deepEqual(cumulative.changedTotals, [['clas-2023-ol-q9a', 4, 10], ['clas-2025-ol-q10a', 20, 4]]);
  }
}
for (const source of review.sourcePages) {
  assert.equal(hash(readFileSync(source.pdf)), source.pdfSha256);
  assert.equal(hash(readFileSync(source.image)), source.imageSha256);
  assert.equal(source.actuallyViewed, true);
}
for (const path of ['scripts/atlas-model/filings/classical-studies.json', 'data/atlasModel/classical-studies.json', 'test/markBankCardPreservation.test.ts', 'components/MarkBank/figures-classical-studies.json']) assert.equal(read(path), execFileSync('git', ['show', `${metadataMain}:${path}`], { encoding: 'utf8', maxBuffer: 8 * 1024 * 1024 }), path);
const boundaryDir = 'scripts/markbank/authoring/reviews/classical-corrections-20261130/question-boundaries/';
for (const image of JSON.parse(read(boundaryDir + 'regions.json')).images) {
  assert.equal(hash(readFileSync(image.sourcePath)), image.sourceSha256);
  assert.equal(hash(readFileSync(boundaryDir + image.image)), image.imageSha256);
  assert.equal(image.visuallyChecked, true);
}
const baselinePath = 'scripts/markbank/coverage-baseline.json';
const baseline = JSON.parse(read(baselinePath)), previous = JSON.parse(execFileSync('git', ['show', `${metadataMain}:${baselinePath}`], { encoding: 'utf8' }));
previous['classical-studies'].contentHash = baseline['classical-studies'].contentHash;
// All625 released counts/coverage remain exact main; only the verified repaired
// runtime content hash may change. Every other subject remains exactly main.
const mainBaseline = JSON.parse(execFileSync('git', ['show', `${metadataMain}:${baselinePath}`], { encoding: 'utf8' }));
assert.equal(canonical(baseline['classical-studies']), canonical(previous['classical-studies']));
const otherSubjects = value => Object.fromEntries(Object.entries(value).filter(([subject]) => subject !== 'classical-studies'));
assert.equal(canonical(otherSubjects(baseline)), canonical(otherSubjects(mainBaseline)));
const contentHash = hash(Buffer.concat(['higher', 'ordinary'].map(level => readFileSync(`components/MarkBank/cards/classical-studies/${level}.ts`)))).slice(0, 16);
if (process.argv.includes('--update-content-hash')) {
  const previous = `"contentHash": "${baseline['classical-studies'].contentHash}"`;
  assert.equal(read(baselinePath).split(previous).length, 2);
  writeFileSync(baselinePath, read(baselinePath).replace(previous, `"contentHash": "${contentHash}"`));
}
assert.equal(JSON.parse(read(baselinePath))['classical-studies'].contentHash, contentHash);
const incomingRuntime = Object.entries(incomingProof).filter(([path]) => path.endsWith('.ts')).reduce((n, [, proof]) => n + proof.addedIds.length, 0);
assert.equal(incomingRuntime, 109);
assert.equal(incomingProof['scripts/markbank/authored/classical-studies.json'].cards, 625);
cumulative.historicalCards = cumulative.cards;
cumulative.historicalUnchangedFullObjects = cumulative.unchangedFullObjects;
cumulative.cards += incomingRuntime;
cumulative.unchangedFullObjects += incomingRuntime;
const report = { base: review.base, metadataMain, cards: count + incomingRuntime, unchangedFullObjects: unchanged + incomingRuntime,
  historicalSubset: { cards: count, unchangedFullObjects: unchanged }, incomingProof,
  changedOnlyReviewedScoring: review.records.map(r => r.id), questionWordingIdsAtlasAndSourcesUnchanged: true,
  unchangedTotals: 515 + incomingRuntime, changedTotal: { id: 'clas-2023-ol-q9a', before: 4, after: 10, approval: 'pending' },
  staleFragmentClaimsIgnored: true, sourceRegionsReverified: 12, contentHash,
  cumulative,
  independentReview: false, approvedDesignVisualAcceptance: false, liveVerified: false };
writeFileSync(dir + 'integrity.json', JSON.stringify(report, null, 2) + '\n');
console.log(JSON.stringify(report));

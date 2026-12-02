import assert from 'node:assert/strict';
import { readFileSync, writeFileSync } from 'node:fs';
import { execFileSync } from 'node:child_process';
import { createHash } from 'node:crypto';
import { transformSync } from 'esbuild';
import { runInNewContext } from 'node:vm';

const base = '723187026853809ae985a90e939676ff634baa01';
const id = 'lt-2025-hl-b-3-c';
const folder = 'scripts/markbank/lithuanian-context-20261202/';
const old = path => execFileSync('git', ['show', `${base}:${path}`], { encoding: 'utf8', maxBuffer: 8 * 1024 * 1024 });
const runtime = text => {
  const module = { exports: {} };
  runInNewContext(transformSync(text, { loader: 'ts', format: 'cjs' }).code, { module, exports: module.exports });
  return JSON.parse(JSON.stringify(module.exports.CARDS));
};
let cards = 0;
for (const path of ['scripts/markbank/authored/lithuanian.json',
  'components/MarkBank/cards/lithuanian/higher.ts', 'components/MarkBank/cards/lithuanian/ordinary.ts']) {
  const parse = path.endsWith('.json') ? JSON.parse : runtime;
  const before = parse(old(path));
  const after = parse(readFileSync(path, 'utf8'));
  assert.deepEqual(after.map(c => c.id), before.map(c => c.id));
  for (let i = 0; i < before.length; i++) {
    assert.deepEqual(before[i].id === id ? { ...after[i], sourceMaterial: before[i].sourceMaterial } : after[i], before[i]);
  }
  if (path.endsWith('.ts')) cards += after.length;
}
assert.equal(cards, 775);
for (const path of ['scripts/atlas-model/filings/lithuanian.json', 'data/atlasModel/lithuanian.json',
  'components/MarkBank/cards/sizes.json', 'test/markBankCardPreservation.test.ts']) {
  assert.equal(readFileSync(path, 'utf8'), old(path), path);
}
const baselinePath = 'scripts/markbank/coverage-baseline.json';
const before = JSON.parse(old(baselinePath));
const current = JSON.parse(readFileSync(baselinePath, 'utf8'));
const contentHash = createHash('sha256').update(Buffer.concat(['higher', 'ordinary']
  .map(level => readFileSync(`components/MarkBank/cards/lithuanian/${level}.ts`)))).digest('hex').slice(0, 16);
before.lithuanian.contentHash = current.lithuanian.contentHash;
assert.deepEqual(current, before);
if (process.argv.includes('--update-content-hash')) {
  const text = readFileSync(baselinePath, 'utf8');
  const marker = `"contentHash": "${current.lithuanian.contentHash}"`;
  assert.equal(text.split(marker).length, 2);
  writeFileSync(baselinePath, text.replace(marker, `"contentHash": "${contentHash}"`));
}
assert.equal(JSON.parse(readFileSync(baselinePath, 'utf8')).lithuanian.contentHash, contentHash);
const receipt = { base, cards, unchangedFullObjects: 774, changedOnlySourceMaterial: id,
  preserved: 'All IDs, order, question/stem, rubric, marks, scheme, taxonomy and Atlas joins', contentHash };
writeFileSync(folder + 'integrity.json', JSON.stringify(receipt, null, 2) + '\n');
console.log(JSON.stringify(receipt));

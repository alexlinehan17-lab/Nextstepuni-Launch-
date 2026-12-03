import assert from 'node:assert/strict';
import { transform } from 'esbuild';
import { createHash } from 'node:crypto';
import { readFile, writeFile, mkdtemp, rm } from 'node:fs/promises';
import { join } from 'node:path';
import { tmpdir } from 'node:os';
import { pathToFileURL } from 'node:url';
const lab = '/Users/alexlinehan/Nextstepuni-MarkBank-Conditional-Compiler-20261203';
const beforeRoot = '/tmp/markbank-conditional-2024-compiler-before';
const folder = 'scripts/markbank/audit-20261130/conditional-assessment-20261203';
const fixturePath = 'test/fixtures/classicalConditionalAssessment2024.json';
const fixture = JSON.parse(await readFile(fixturePath, 'utf8'));
const temp = await mkdtemp(join(tmpdir(), 'conditional-2024-compiler-'));
const hash = data => createHash('sha256').update(data).digest('hex');
try {
  const before = [], after = [], modules = [];
  for (const level of ['higher', 'ordinary']) {
    const path = `components/MarkBank/cards/classical-studies/${level}.ts`;
    const original = await readFile(join(beforeRoot, `${level}.ts`), 'utf8');
    const generated = await readFile(join(lab, path), 'utf8');
    for (const [label, source, target] of [['before', original, before], ['after', generated, after]]) {
      const output = join(temp, `${level}-${label}.mjs`);
      await writeFile(output, (await transform(source, { loader: 'ts', format: 'esm' })).code);
      target.push(...(await import(pathToFileURL(output).href)).CARDS);
    }
    modules.push({ path, beforeSha256: hash(original), afterSha256: hash(generated) });
  }
  assert.equal(before.length, 691); assert.equal(after.length, 692);
  assert.deepEqual(after.filter(card => card.id !== fixture.id), before);
  const added = after.filter(card => card.id === fixture.id); assert.equal(added.length, 1);
  const actual = added[0];
  // The canonical builder omits coversAsks=1, as in the five accepted 2023 fixtures.
  assert.equal(fixture.coversAsks, 1); assert.equal(actual.coversAsks, undefined);
  for (const [key, value] of Object.entries(fixture)) {
    if (key !== 'coversAsks') assert.deepEqual(actual[key], value, key);
  }
  assert.equal(actual.paperFileid, 'LC008GLP000EV');
  assert.deepEqual(actual.conditionalMarks.rows.map(row => row.maximumWithoutAll), [15, 14]);
  await writeFile(`${folder}/2024-canonical-fixture.json`, JSON.stringify(actual, null, 2) + '\n');
  const receipt = { at: new Date().toISOString(), status: 'PASS', unchangedFullObjectsAndOrder: 691, addedFixture: fixture.id, built: 692, dropped: 0, fixtureSha256: hash(await readFile(fixturePath)), modules, compilerNormalization: 'Only coversAsks=1 is omitted by the canonical builder; every other authored field exactly preserved.', scope: 'Isolated compiler fixture only; no authored production import.' };
  await writeFile(`${folder}/2024-compiler-preservation.json`, JSON.stringify(receipt, null, 2) + '\n');
  console.log(JSON.stringify(receipt));
} finally { await rm(temp, { recursive: true, force: true }); }

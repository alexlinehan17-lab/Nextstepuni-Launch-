import assert from 'node:assert/strict';
import { transform } from 'esbuild';
import { createHash } from 'node:crypto';
import { readFile, writeFile, mkdtemp, rm } from 'node:fs/promises';
import { join } from 'node:path';
import { tmpdir } from 'node:os';
import { pathToFileURL } from 'node:url';
const lab = '/Users/alexlinehan/Nextstepuni-MarkBank-Conditional-Compiler-20261203';
const beforeRoot = '/tmp/markbank-conditional-unit-count-compiler-before';
const folder = 'scripts/markbank/audit-20261130/conditional-unit-count-20261203';
const fixturePath = 'test/fixtures/classicalConditionalHigher2023.json';
const fixtures = JSON.parse(await readFile(fixturePath, 'utf8'));
const temp = await mkdtemp(join(tmpdir(), 'conditional-unit-count-compiler-'));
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
  assert.equal(before.length, 692); assert.equal(after.length, 696);
  const ids = new Set(fixtures.map(card => card.id));
  assert.deepEqual(after.filter(card => !ids.has(card.id)), before);
  const added = after.filter(card => ids.has(card.id)); assert.equal(added.length, 4);
  for (const fixture of fixtures) {
    const actual = added.find(card => card.id === fixture.id);
    assert.ok(actual);
    assert.equal(fixture.coversAsks, 1); assert.equal(actual.coversAsks, undefined);
    for (const [key, value] of Object.entries(fixture)) {
      if (key !== 'coversAsks') assert.deepEqual(actual[key], value, `${fixture.id}.${key}`);
    }
    assert.deepEqual(actual.rows.map(row => row.marks), [15,15,15,15,20]);
    if (fixture.conditionalMarks) {
      assert.deepEqual(actual.conditionalMarks.unitGroups[0].rowIds, ['p1','p2','p3','p4']);
      assert.equal(actual.conditionalMarks.unitGroups[0].maximumPositiveWithoutAll, 3);
      assert.equal(actual.conditionalMarks.rows[0].maximumWithoutAll, 10);
    }
  }
  await writeFile(`${folder}/canonical-fixtures.json`, JSON.stringify(added, null, 2) + '\n');
  const receipt = { at: new Date().toISOString(), status: 'PASS', unchangedFullObjectsAndOrder: 692, addedFixtures: [...ids], built: 696, dropped: 0, fixtureSha256: hash(await readFile(fixturePath)), modules, compilerNormalization: 'Only coversAsks=1 is omitted by the canonical builder; every other authored field exactly preserved.', scope: 'Isolated compiler fixture only; no authored production import.' };
  await writeFile(`${folder}/compiler-preservation.json`, JSON.stringify(receipt, null, 2) + '\n');
  console.log(JSON.stringify(receipt));
} finally { await rm(temp, { recursive: true, force: true }); }

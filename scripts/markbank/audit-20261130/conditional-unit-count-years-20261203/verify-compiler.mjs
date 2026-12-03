import assert from 'node:assert/strict';
import { transform } from 'esbuild';
import { createHash } from 'node:crypto';
import { readFile, writeFile, mkdtemp, rm } from 'node:fs/promises';
import { join } from 'node:path';
import { tmpdir } from 'node:os';
import { pathToFileURL } from 'node:url';
const lab = '/Users/alexlinehan/Nextstepuni-MarkBank-Conditional-Compiler-20261203';
const beforeRoot = '/tmp/markbank-unit-count-years-compiler-before-20261203';
const folder = 'scripts/markbank/audit-20261130/conditional-unit-count-years-20261203';
const fixturePath = 'test/fixtures/classicalConditionalHigher2024to2026.json';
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
  assert.equal(before.length, 696); assert.equal(after.length, 700);
  const ids = new Set(fixtures.map(card => card.id));
  assert.deepEqual(after.filter(card => !ids.has(card.id)), before);
  const added = after.filter(card => ids.has(card.id)); assert.equal(added.length, 4);
  for (const fixture of fixtures) {
    const actual = added.find(card => card.id === fixture.id);
    assert.ok(actual);
    // coversAsks is an authoring-ledger field, never emitted as a SecCard field.
    const authoredCounts = { 'clas-2024-hl-q14': 1, 'clas-2024-hl-q16': 1, 'clas-2025-hl-q12': 1, 'clas-2026-hl-q15': 2 };
    assert.equal(fixture.coversAsks, authoredCounts[fixture.id]); assert.equal(actual.coversAsks, undefined);
    for (const [key, value] of Object.entries(fixture)) {
      if (key !== 'coversAsks') assert.deepEqual(actual[key], value, `${fixture.id}.${key}`);
    }
    assert.deepEqual(actual.rows.map(row => row.marks), [15,15,15,15,20]);
    if (fixture.conditionalMarks) {
      assert.deepEqual(actual.conditionalMarks.unitGroups[0].rowIds, ['p1','p2','p3','p4']);
      assert.equal(actual.conditionalMarks.unitGroups[0].maximumPositiveWithoutAll, 3);
      assert.equal(actual.conditionalMarks.rows[0].maximumWithoutAll, fixture.year === 2025 ? 12 : 10);
    }
  }
  await writeFile(`${folder}/canonical-fixtures.json`, JSON.stringify(added, null, 2) + '\n');
  const receipt = { at: new Date().toISOString(), status: 'PASS', unchangedFullObjectsAndOrder: 696, addedFixtures: [...ids], built: 700, dropped: 0, fixtureSha256: hash(await readFile(fixturePath)), modules, compilerNormalization: 'Own authored coversAsks counts are 1,1,1,2. They remain unchanged in authored inputs; the existing builder omits this build-time count from every runtime SecCard. Every other authored field exactly preserved.', retainedVerifierCorrection: 'Three failed verifier attempts assumed uniformly1, runtime emission of2, then uniformly2. Inspected all four authored counts and existing cl_all.py build-time-count handling. Final assertions pin each original count explicitly and require runtime omission. All failed logs retained; no fixture, generated record or builder changed.', scope: 'Isolated compiler fixture only; no authored production import.' };
  await writeFile(`${folder}/compiler-preservation.json`, JSON.stringify(receipt, null, 2) + '\n');
  console.log(JSON.stringify(receipt));
} finally { await rm(temp, { recursive: true, force: true }); }

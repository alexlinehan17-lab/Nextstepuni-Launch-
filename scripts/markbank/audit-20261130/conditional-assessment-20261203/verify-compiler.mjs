import assert from 'node:assert/strict';
import { transform } from 'esbuild';
import { execFileSync } from 'node:child_process';
import { createHash } from 'node:crypto';
import { readFile, writeFile, mkdtemp, rm } from 'node:fs/promises';
import { join, resolve } from 'node:path';
import { tmpdir } from 'node:os';
import { pathToFileURL } from 'node:url';

const root = process.cwd();
const compiler = resolve(process.argv[2]);
const baseline = '55cd9fb95fa6fb01781bf38c746915d27e8714dd';
const folder = 'scripts/markbank/audit-20261130/conditional-assessment-20261203';
const fixture = JSON.parse(await readFile('test/fixtures/classicalConditionalAssessment2023.json', 'utf8'));
const temporary = await mkdtemp(join(tmpdir(), 'conditional-compiler-'));
const hash = text => createHash('sha256').update(text).digest('hex');
try {
  const before = [], after = [];
  const modules = [];
  for (const level of ['higher', 'ordinary']) {
    const file = `components/MarkBank/cards/classical-studies/${level}.ts`;
    const original = execFileSync('git', ['show', `${baseline}:${file}`], { cwd: root, encoding: 'utf8' });
    const generated = await readFile(join(compiler, file), 'utf8');
    for (const [label, source, target] of [['before', original, before], ['after', generated, after]]) {
      const js = (await transform(source, { loader: 'ts', format: 'esm' })).code;
      const output = join(temporary, `${level}-${label}.mjs`);
      await writeFile(output, js);
      const result = await import(pathToFileURL(output).href);
      target.push(...result.CARDS);
    }
    modules.push({ file, beforeSha256: hash(original), afterSha256: hash(generated) });
  }
  assert.equal(before.length, 686);
  assert.equal(after.length, 691);
  const oldIds = new Set(before.map(card => card.id));
  assert.deepEqual(after.filter(card => oldIds.has(card.id)), before, 'All 686 existing full objects and their order remain exact');
  const added = after.filter(card => !oldIds.has(card.id));
  assert.deepEqual(added.map(card => card.id).sort(), fixture.map(card => card.id).sort());
  for (const actual of added) {
    const expected = fixture.find(card => card.id === actual.id);
    assert.deepEqual(actual.conditionalMarks, expected.conditionalMarks);
    assert.equal(actual.questionText, expected.questionText);
    assert.equal(actual.totalMarks, expected.totalMarks);
    assert.deepEqual(actual.rows, expected.rows);
    assert.equal(actual.paperFileid, 'LC008GLP000EV');
    assert.deepEqual(actual.sourceMaterial, expected.sourceMaterial);
    assert.deepEqual(actual.additionalSourceMaterials, expected.additionalSourceMaterials);
  }
  const receipt = { baseline, compiler, existingFullObjectsAndOrderExact: 686, addedTestFixtures: 5,
    conditionalFixtures: 4, ownQ11bMarks: 30, modules,
    fixtureSha256: hash(await readFile('test/fixtures/classicalConditionalAssessment2023.json')),
    note: 'Isolated compiler exercise only. No subject authored or generated production files changed.' };
  await writeFile(`${folder}/compiler-preservation.json`, JSON.stringify(receipt, null, 2) + '\n');
  console.log(JSON.stringify(receipt));
} finally {
  await rm(temporary, { recursive: true, force: true });
}

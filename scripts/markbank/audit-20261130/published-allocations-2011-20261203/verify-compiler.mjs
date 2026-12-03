import assert from 'node:assert/strict';
import { spawnSync } from 'node:child_process';
import { createHash } from 'node:crypto';
import { readFile, writeFile, mkdir, mkdtemp, rm } from 'node:fs/promises';
import { join } from 'node:path';
import { tmpdir } from 'node:os';
import { pathToFileURL } from 'node:url';
import { transform } from 'esbuild';

// Dedicated Audit compiler laboratory; no production authored inputs are edited.
const lab = '/Users/alexlinehan/Nextstepuni-MarkBank-Conditional-Compiler-20261203';
const evidence = 'scripts/markbank/audit-20261130/published-allocations-2011-20261203';
const archive = '/Users/alexlinehan/Documents/NextStepUni-MarkBank-Lanes-20261104/REVIEW/published-allocations-2011-20261203/compiler-before';
const input = 'scripts/markbank/authored/classical-studies.json';
const helper = 'utils/markBankPublishedAllocations.mjs';
const generated = ['components/MarkBank/cards/classical-studies/higher.ts', 'components/MarkBank/cards/classical-studies/ordinary.ts', 'components/MarkBank/cards/sizes.json'];
const originals = new Map(await Promise.all([input, helper, ...generated].map(async path => [path, await readFile(join(lab, path))])));
const hash = data => createHash('sha256').update(data).digest('hex');
const fixtures = JSON.parse(await readFile('test/fixtures/classicalPublishedAllocations2011.json'));
const baseline = JSON.parse(originals.get(input));
assert.equal(baseline.length, 700);
assert.equal(fixtures.length, 4);
assert.ok(fixtures.every(card => !baseline.some(old => old.id === card.id)));
await mkdir(archive, { recursive: true });
for (const [path, bytes] of originals) {
  const saved = join(archive, path.replaceAll('/', '__'));
  await writeFile(saved, bytes, { flag: 'wx' });
}
const temp = await mkdtemp(join(tmpdir(), 'published-allocation-compiler-'));
const checks = [];
let counter = 0;
async function loadDecks() {
  const cards = [];
  for (const path of generated.slice(0, 2)) {
    const output = join(temp, `${counter++}.mjs`);
    await writeFile(output, (await transform(await readFile(join(lab, path), 'utf8'), { loader: 'ts', format: 'esm' })).code);
    cards.push(...(await import(pathToFileURL(output).href)).CARDS);
  }
  return cards;
}
async function build(label, cards, expectedBuilt, expectedDropped) {
  await writeFile(join(lab, input), JSON.stringify(cards, null, 2) + '\n');
  const result = spawnSync(process.execPath, ['scripts/markbank/build-deck.mjs', input], { cwd: lab, encoding: 'utf8', maxBuffer: 8e6 });
  const output = (result.stdout || '') + (result.stderr || '');
  const log = `${evidence}/compiler-${label}.log`;
  await writeFile(log, output);
  assert.equal(result.status, 0, output.slice(-5000));
  assert.match(output, new RegExp(`built ${expectedBuilt} cards, dropped ${expectedDropped}`));
  checks.push({ label, expectedBuilt, expectedDropped, log, logSha256: hash(output) });
  return output;
}
try {
  const before = await loadDecks(); assert.equal(before.length, 700);
  await writeFile(join(lab, helper), await readFile(helper));
  const combined = [...baseline, ...fixtures];
  await build('valid', combined, 704, 0);
  const after = await loadDecks(), ids = new Set(fixtures.map(card => card.id));
  assert.deepEqual(after.filter(card => !ids.has(card.id)), before);
  const added = after.filter(card => ids.has(card.id)); assert.equal(added.length, 4);
  for (const source of fixtures) {
    const card = added.find(card => card.id === source.id); assert.ok(card);
    for (const [key, value] of Object.entries(source)) {
      if (key !== 'coversAsks') assert.deepEqual(card[key], value, `${source.id}.${key}`);
    }
    assert.equal(card.coversAsks, undefined);
  }
  const oldControl = before.filter(card => card.rows?.some(row => row.publishedAllocations));
  assert.equal(oldControl.length, 1);
  await writeFile(`${evidence}/canonical-fixtures.json`, JSON.stringify([...oldControl, ...added], null, 2) + '\n');
  for (const [label, change] of [
    ['allocation-order', row => { row.parts[0].marks++; row.parts.at(-1).marks--; }],
    ['source-header', row => { row.verbatim = 'Unpublished allocation\n' + row.verbatim; }],
    ['one-allocation', row => { row.parts = [{ id: 'allocation-1', verbatim: String(row.marks), marks: row.marks, permittedMarks: row.permittedMarks }]; }],
  ]) {
    const invalid = structuredClone(combined), target = invalid.find(card => card.id === fixtures[0].id);
    change(target.rows[0]);
    const output = await build(label, invalid, 703, 1);
    assert.match(output, /published allocation/i);
    const actual = await loadDecks();
    assert.ok(!actual.some(card => card.id === target.id));
    assert.deepEqual(actual, after.filter(card => card.id !== target.id));
  }
  await build('restored-valid', combined, 704, 0);
  assert.deepEqual(await loadDecks(), after);
  await writeFile(`${evidence}/compiler-preservation.json`, JSON.stringify({ at: new Date().toISOString(), status: 'PASS', unchangedFullObjectsAndOrder: 700, added: [...ids], runtime: 704, sourceFixtureSha256: hash(await readFile('test/fixtures/classicalPublishedAllocations2011.json')), helperSha256: hash(await readFile(helper)), checks, priorLabInputs: Object.fromEntries([...originals].map(([path, bytes]) => [path, hash(bytes)])), scope: 'Four isolated compiler fixtures and one unchanged 2010 control. Every previous full object preserved. All laboratory files restored byte-exact in finally; production authored files unchanged.' }, null, 2) + '\n');
  console.log(JSON.stringify({ before: 700, after: 704, added: 4, validDropped: 0, rejectedMalformedContracts: 3 }));
} finally {
  for (const [path, bytes] of originals) await writeFile(join(lab, path), bytes);
  await rm(temp, { recursive: true, force: true });
}

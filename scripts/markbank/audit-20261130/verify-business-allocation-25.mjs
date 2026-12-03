import assert from 'node:assert/strict';
import { build } from 'esbuild';
import { execFileSync } from 'node:child_process';
import { createHash } from 'node:crypto';
import { mkdtemp, rm, readFile, writeFile } from 'node:fs/promises';
import { tmpdir } from 'node:os';
import { join, resolve, relative, extname } from 'node:path';
import { pathToFileURL } from 'node:url';

const root = process.cwd();
const receiptPath = 'scripts/markbank/audit-20261130/business-allocation-25-repairs-20261203.json';
const receiptBytes = await readFile(receiptPath);
const reviewed = JSON.parse(receiptBytes.toString('utf8'));
const temporary = await mkdtemp(join(tmpdir(), 'business-allocation-parity-'));
const stable = value => Array.isArray(value) ? value.map(stable) : value && typeof value === 'object'
  ? Object.fromEntries(Object.keys(value).sort().map(key => [key, stable(value[key])])) : value;
const serial = value => JSON.stringify(stable(value));
const hash = value => createHash('sha256').update(serial(value)).digest('hex');
const git = path => execFileSync('git', ['show', `${reviewed.baseline}:${path}`], { cwd: root, encoding: 'utf8', maxBuffer: 40e6 });
async function capture(name, historical) {
  const outfile = join(temporary, name + '.mjs');
  await build({ stdin: { resolveDir: root, sourcefile: 'business-capture.ts', loader: 'ts', contents:
    "import {CARDS as higher} from './components/MarkBank/cards/business/higher'; import {CARDS as ordinary} from './components/MarkBank/cards/business/ordinary'; export const decks={higher,ordinary};" },
  bundle: true, platform: 'node', format: 'esm', outfile, logLevel: 'warning',
  plugins: historical ? [{ name: 'exact-reviewed-baseline', setup(api) {
    api.onLoad({ filter: /\.(?:ts|tsx|js|mjs|json)$/ }, args => {
      const path = relative(root, args.path);
      if (path.startsWith('..') || path.startsWith('node_modules/')) return;
      return { contents: git(path), loader: extname(path) === '.json' ? 'json'
        : extname(path) === '.tsx' ? 'tsx' : extname(path) === '.ts' ? 'ts' : 'js', resolveDir: resolve(args.path, '..') };
    });
  } }] : [] });
  return JSON.parse(JSON.stringify((await import(pathToFileURL(outfile).href)).decks));
}
try {
  const before = await capture('before', true), after = await capture('after', false);
  const scope = new Map(reviewed.repairs.map(repair => [repair.id, repair]));
  const changed = [], decks = [];
  for (const name of Object.keys(before)) {
    assert.deepEqual(after[name].map(card => card.id), before[name].map(card => card.id));
    for (let i = 0; i < before[name].length; i++) {
      const original = before[name][i], current = after[name][i];
      if (serial(original) === serial(current)) continue;
      const repair = scope.get(original.id);
      assert.ok(repair, 'Unrelated full object changed: ' + original.id);
      assert.deepEqual(current.rubric, repair.after.rubric, original.id);
      assert.equal(current.questionText, repair.after.questionText, original.id);
      assert.deepEqual(current.sourceMaterial.regions, repair.after.sourceRegions, original.id);
      assert.deepEqual(current.sourceMaterial.pages, repair.after.paperPages, original.id);
      const fields = [...new Set([...Object.keys(original), ...Object.keys(current)])]
        .filter(key => serial(original[key]) !== serial(current[key]));
      assert.ok(fields.every(key => ['questionText', 'sourceMaterial', 'rubric', 'schemeCitation'].includes(key)), original.id);
      assert.deepEqual(current.rubric.responses, original.rubric.responses, original.id);
      changed.push({ id: current.id, fields, beforeSha256: hash(original), afterSha256: hash(current) });
    }
    decks.push({ name, cards: after[name].length, sha256: hash(after[name]) });
  }
  assert.deepEqual(changed.map(card => card.id).sort(), [...scope.keys()].sort());
  const cards = decks.reduce((sum, deck) => sum + deck.cards, 0);
  assert.equal(cards, 2163);
  const receipt = { at: new Date().toISOString(), status: 'PASS_SCOPED_SOURCE_RUNTIME_PRESERVATION',
    baseline: reviewed.baseline, sourceDecisionSha256: createHash('sha256').update(receiptBytes).digest('hex'),
    cards, changed: changed.length, unrelatedFullObjectsUnchanged: cards - changed.length,
    everyIdAndOrderPreserved: true, everyPublishedAllocationPreserved: true, decks, changes: changed,
    limitation: 'Approved-design browser, final release integration and live acceptance are separate gates.' };
  await writeFile('scripts/markbank/audit-20261130/business-allocation-25-preservation-20261203.json', JSON.stringify(receipt, null, 2) + '\n');
  console.log(JSON.stringify({ cards, changed: changed.length, unchanged: cards - changed.length, idsOrderAndAllocationsExact: true }));
} finally {
  await rm(temporary, { recursive: true, force: true });
}

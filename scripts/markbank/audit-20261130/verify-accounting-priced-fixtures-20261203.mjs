import assert from 'node:assert/strict';
import { build } from 'esbuild';
import { execFileSync } from 'node:child_process';
import { createHash } from 'node:crypto';
import { readFile, mkdtemp, rm } from 'node:fs/promises';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { pathToFileURL } from 'node:url';

const manifest = JSON.parse(await readFile('scripts/markbank/audit-20261130/accounting-priced-review-cases-20261203.json'));
const sha = bytes => createHash('sha256').update(bytes).digest('hex');
const stable = value => Array.isArray(value) ? value.map(stable) : value && typeof value === 'object'
  ? Object.fromEntries(Object.keys(value).sort().map(key => [key, stable(value[key])])) : value;
for (const [file, hash] of Object.entries({ ...manifest.sources, ...manifest.frameHashes, ...manifest.componentHashes, ...manifest.pdfs })) {
  assert.equal(sha(await readFile(file)), hash, file);
}
for (const [file, hash] of Object.entries(manifest.sources)) {
  assert.equal(sha(execFileSync('git', ['show', `${manifest.sourceHead}:${file}`], { maxBuffer: 40e6 })), hash);
}
for (const [file, hash] of Object.entries(manifest.frameHashes)) {
  assert.equal(sha(execFileSync('git', ['show', `${manifest.latestApprovedDesign}:${file}`], { maxBuffer: 40e6 })), hash);
}
for (const [file, hash] of Object.entries(manifest.sourceEvidence)) {
  assert.equal(sha(execFileSync('git', ['show', `${manifest.sourceHead}:${file}`], { maxBuffer: 40e6 })), hash);
}
const changed = execFileSync('git', ['diff', '--name-only', manifest.qaBaseline, '--',
  'components', 'types', 'design', 'index.css', '.audit-markbank.tsx', 'package.json', 'package-lock.json'], { encoding: 'utf8' }).trim().split('\n').filter(Boolean);
assert.deepEqual(changed.filter(file => !(file in manifest.sources)), [], 'Only exact source-bound Accounting inputs may differ');
for (const [file, hash] of Object.entries(manifest.componentHashes)) {
  assert.equal(sha(execFileSync('git', ['show', `${manifest.qaBaseline}:${file}`], { maxBuffer: 40e6 })), hash, file + ': approved component remains exact');
}
const temporary = await mkdtemp(join(tmpdir(), 'accounting-priced-binding-'));
try {
  const outfile = join(temporary, 'cards.mjs');
  await build({ stdin: { resolveDir: process.cwd(), loader: 'ts', contents:
    "import{CARDS as higher}from'./components/MarkBank/cards/accounting/higher';import{CARDS as ordinary}from'./components/MarkBank/cards/accounting/ordinary';export const decks={higher,ordinary};" },
  bundle: true, platform: 'node', format: 'esm', outfile, logLevel: 'warning' });
  const { decks } = await import(pathToFileURL(outfile).href);
  for (const [name, cards] of Object.entries(decks)) {
    assert.deepEqual({ cards: cards.length, sha256: sha(JSON.stringify(stable(cards))) }, manifest.runtimeDecks[name]);
  }
  const all = Object.values(decks).flat();
  assert.equal(all.length, 1442);
  assert.equal(manifest.cards.length, 24);
  for (const card of manifest.cards) {
    assert.equal(sha(JSON.stringify(stable(all.find(candidate => candidate.id === card.id)))),
      sha(JSON.stringify(stable(card))), card.id + ': complete serialized object');
  }
  console.log(JSON.stringify({ status: 'PASS_EXACT_ACCOUNTING_REVIEW_INPUT', completeObjects: all.length,
    reviewCards: manifest.cards.length, sourceHead: manifest.sourceHead, frame: manifest.latestApprovedDesign }));
} finally {
  await rm(temporary, { recursive: true, force: true });
}

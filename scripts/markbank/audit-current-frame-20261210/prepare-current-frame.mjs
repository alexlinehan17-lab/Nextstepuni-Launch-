import assert from 'node:assert/strict';
import { build } from 'esbuild';
import { execFileSync } from 'node:child_process';
import { createHash } from 'node:crypto';
import { readFile, writeFile, mkdtemp, rm } from 'node:fs/promises';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { pathToFileURL } from 'node:url';

const dir = 'scripts/markbank/audit-current-frame-20261210/';
const contract = JSON.parse(await readFile(dir + 'source-contract.json'));
const sourceHead = process.env.ACCOUNTING_SOURCE_HEAD;
assert.match(sourceHead ?? '', /^[a-f0-9]{40}$/);
const git = (...args) => execFileSync('git', args, { maxBuffer: 150e6 });
const sha = bytes => createHash('sha256').update(bytes).digest('hex');
const stable = value => Array.isArray(value) ? value.map(stable) : value && typeof value === 'object'
  ? Object.fromEntries(Object.keys(value).sort().map(key => [key, stable(value[key])])) : value;
const hash = value => sha(JSON.stringify(stable(value)));
const json = value => JSON.parse(JSON.stringify(value));
const allowed = path => path.startsWith(dir) || [
  '.audit-accounting-current.tsx', '.audit-accounting-current.html', '.audit-accounting-vite.config.ts',
  '.github/workflows/markbank-accounting-current-frame.yml',
].includes(path);
const changed = git('diff', '--name-only', sourceHead, 'HEAD').toString().trim().split('\n').filter(Boolean);
assert.deepEqual(changed.filter(path => !allowed(path)), [], 'QA may change only its own harness, never production files');
assert.equal(git('diff', '--name-only', '--', 'components', 'types', 'hooks', 'utils', 'design', 'index.css', 'public').toString(), '');
const hashes = {};
for (const path of [
  'components/MarkBank/SessionScreen.tsx', 'components/MarkBank/SourceMaterialReader.tsx',
  'components/MarkBank/AccountingAssessment.tsx', 'components/MarkBank/ClaimRows.tsx',
  'components/MarkBank/deck.ts', 'components/MarkBank/pictureCuts.ts',
  'components/MarkBank/cards/pictures/accounting.json', 'components/MarkBank/mark-bank-session-paper.css',
  'components/MarkBank/practice-card.css', 'components/MarkBank/source-reader-7.css',
  'components/MarkBank/claim-rows.css', 'components/PaperTrail/CropView.tsx',
  'types/markBank.ts', 'index.css', 'design/tokens.ts', 'design/quiet-focus.css',
  ...['authored.json', 'rows.json', 'factory.ts', 'higher.ts', 'ordinary.ts'].map(p => 'components/MarkBank/cards/accounting/' + p),
]) {
  const bytes = await readFile(path);
  assert.deepEqual(bytes, git('show', `${sourceHead}:${path}`), path);
  hashes[path] = sha(bytes);
}
const temporary = await mkdtemp(join(tmpdir(), 'accounting-current-frame-'));
try {
  const outfile = join(temporary, 'cards.mjs');
  await build({ stdin: { resolveDir: process.cwd(), loader: 'ts', contents:
    "export {loadCards,loadAuthoredCards} from './components/MarkBank/deck';" },
    bundle: true, platform: 'node', format: 'esm', outfile, logLevel: 'warning' });
  const { loadCards, loadAuthoredCards } = await import(pathToFileURL(outfile).href);
  const authored = {}, served = {};
  for (const level of ['higher', 'ordinary']) {
    authored[level] = json(await loadAuthoredCards('accounting', level));
    served[level] = json(await loadCards('accounting', level));
  }
  const allAuthored = Object.values(authored).flat(), allServed = Object.values(served).flat();
  assert.equal(allAuthored.length, 1442); assert.equal(allServed.length, 1442);
  const authoredCards = contract.reviewIds.map(id => allAuthored.find(card => card.id === id));
  assert.deepEqual(authoredCards, contract.authoredCards, 'All24 accepted complete authored objects must survive integration');
  const cards = contract.reviewIds.map(id => allServed.find(card => card.id === id));
  for (const card of cards) {
    const original = authoredCards.find(c => c.id === card.id);
    assert.deepEqual(card.rubric, original.rubric, card.id + ': unchanged source wording and all published scoring');
    assert.equal(card.sourceMaterial.displayInline, true, card.id + ': required figures and tables must be on the card');
    // The picture build stores each reviewed coordinate at four decimal places.
    // Full-precision author objects are already compared exactly above; the served
    // regions must be the exact documented serialization, in the same order.
    const round4 = value => Number(value.toFixed(4));
    const printedRegions = original.sourceMaterial.regions.map(region => ({
      p: region.p, r: region.r.map(round4),
      ...(region.h?.length ? { h: region.h.map(hole => hole.map(round4)) } : {}),
    }));
    assert.deepEqual(card.sourceMaterial.regions, printedRegions, card.id + ': exact four-place own-task regions');
    assert.deepEqual(card.sourceMaterial.pages, original.sourceMaterial.pages, card.id + ': keep all required source pages');
  }
  assert.equal(contract.scaleReviewIds.length, 9);
  for (const id of contract.scaleReviewIds) {
    const regions = cards.find(card => card.id === id).sourceMaterial.regions;
    assert.ok(regions.length > 1, id + ': multiple printed fragments');
    assert.ok(regions.every(region => region.r[0] === regions[0].r[0] && region.r[2] === regions[0].r[2]),
      id + ': all fragments retain a common source span');
  }
  const previewHashes = {};
  for (const card of cards) for (const preview of Object.values(card.sourceMaterial.previewImages ?? {})) {
    assert.ok(preview.src.startsWith('/exam-figures/'), 'Preview must be a committed exam figure');
    const path = 'public' + preview.src;
    const bytes = await readFile(path);
    assert.deepEqual(bytes, git('show', `${sourceHead}:${path}`), path + ': exact committed preview');
    previewHashes[preview.src] = sha(bytes);
  }
  const manifest = { at: new Date().toISOString(), status: 'CURRENT_PRODUCTION_FRAME_AND_LOADER_NOT_VISUAL_ACCEPTANCE',
    sourceHead, sourceTree: git('rev-parse', `${sourceHead}^{tree}`).toString().trim(),
    qaHead: git('rev-parse', 'HEAD').toString().trim(), hashes, previewHashes,
    sourceContractSha256: sha(await readFile(dir + 'source-contract.json')),
    reviewIds: contract.reviewIds, scaleReviewIds: contract.scaleReviewIds, pdfs: contract.pdfs, authoredCards, cards,
    runtimeDecks: Object.fromEntries(Object.keys(served).map(level => [level, {
      count: served[level].length, authoredSha256: hash(authored[level]), servedSha256: hash(served[level]),
    }])),
    scope: 'Exact current release production code, CSS and loadCards. Synthetic review session; no authenticated student or saved Study claim.',
  };
  await writeFile(dir + 'review-cases.json', JSON.stringify(manifest, null, 2) + '\n');
  console.log(JSON.stringify({ status: manifest.status, sourceHead, authored: allAuthored.length, served: allServed.length, cases: cards.length }));
} finally { await rm(temporary, { recursive: true, force: true }); }

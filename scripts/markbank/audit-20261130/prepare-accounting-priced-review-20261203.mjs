import assert from 'node:assert/strict';
import { build } from 'esbuild';
import { execFileSync } from 'node:child_process';
import { createHash } from 'node:crypto';
import { readFile, writeFile, mkdtemp, rm } from 'node:fs/promises';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { pathToFileURL } from 'node:url';

const root = process.cwd();
const directory = 'scripts/markbank/audit-20261130/';
const sourceHead = process.env.ACCOUNTING_SOURCE_HEAD;
assert.match(sourceHead ?? '', /^[a-f0-9]{40}$/, 'Pin the complete reviewed Accounting implementation commit');
const baseline = 'bb8d877ef417919c3df6e5ab04ef98e21f34b12c';
const design = '55f6b224fa56dab23e262a9f09f2f6df939b15aa';
const sha = bytes => createHash('sha256').update(bytes).digest('hex');
const stable = value => Array.isArray(value) ? value.map(stable) : value && typeof value === 'object'
  ? Object.fromEntries(Object.keys(value).sort().map(key => [key, stable(value[key])])) : value;
const hash = value => sha(JSON.stringify(stable(value)));
const sources = {};
for (const name of ['authored.json', 'rows.json', 'source-only.json', 'factory.ts', 'higher.ts', 'ordinary.ts']) {
  const file = 'components/MarkBank/cards/accounting/' + name;
  const bytes = await readFile(file);
  assert.deepEqual(bytes, execFileSync('git', ['show', `${sourceHead}:${file}`], { maxBuffer: 40e6 }));
  sources[file] = sha(bytes);
}
const evidence = {};
for (const name of ['accounting-source-only.json', 'accounting-confirmed.json', 'accounting-original-issue.json', 'accounting-boundaries-20261203/port-receipt.json', 'accounting-boundaries-20261203/twentyfour-boundary-canonical-preservation.json', 'accounting-boundaries-20261203/twentyfour-boundary-runtime-preservation.json', 'accounting-boundaries-20261203/twentyfour-boundary-negative-checks.json']) {
  const file = directory + name;
  const bytes = execFileSync('git', ['show', `${sourceHead}:${file}`], { maxBuffer: 40e6 });
  evidence[file] = sha(bytes);
}
const selection = JSON.parse(await readFile(directory + 'accounting-source-only.json'));
const ids = [...selection.reconstructed.cardIds, 'acc-2015-ol-q6(a)'];
assert.equal(ids.length, 24);
assert.equal(new Set(ids).size, 24);
const frameHashes = {};
for (const file of ['components/MarkBank/mark-bank-session-paper.css', 'components/MarkBank/practice-card.css',
  'components/MarkBank/source-reader-7.css', 'components/MarkBank/SourceMaterialReader.tsx',
  'design/tokens.ts', 'design/quiet-focus.css', 'index.css']) {
  const bytes = await readFile(file);
  assert.deepEqual(bytes, execFileSync('git', ['show', `${design}:${file}`]));
  frameHashes[file] = sha(bytes);
}
const componentHashes = {};
for (const file of ['components/MarkBank/SessionScreen.tsx', 'components/MarkBank/AccountingAssessment.tsx',
  'components/MarkBank/ClaimRows.tsx', '.audit-markbank.tsx']) {
  const bytes = await readFile(file);
  assert.deepEqual(bytes, execFileSync('git', ['show', `${baseline}:${file}`], { maxBuffer: 40e6 }));
  componentHashes[file] = sha(bytes);
}
const accounting = 'components/MarkBank/AccountingAssessment.tsx';
assert.equal((await readFile(accounting, 'utf8')).split('const AccountingAssessment:')[0],
  execFileSync('git', ['show', `${sourceHead}:${accounting}`], { encoding: 'utf8' }).split('const AccountingAssessment:')[0]);
const temporary = await mkdtemp(join(tmpdir(), 'accounting-priced-review-'));
try {
  const outfile = join(temporary, 'cards.mjs');
  await build({ stdin: { resolveDir: root, loader: 'ts', contents:
    "import{CARDS as higher}from'./components/MarkBank/cards/accounting/higher';import{CARDS as ordinary}from'./components/MarkBank/cards/accounting/ordinary';export const decks={higher,ordinary};" },
  bundle: true, platform: 'node', format: 'esm', outfile, logLevel: 'warning' });
  const { decks } = await import(pathToFileURL(outfile).href);
  const all = Object.values(decks).flat();
  const cards = ids.map(id => {
    const card = all.find(card => card.id === id);
    assert.ok(card, id);
    assert.equal(card.rubric.system, 'accounting');
    assert.ok(!card.rubric.sourceOnlyAssessment && !card.rubric.unprintedAnswer);
    assert.equal(card.rubric.rows.reduce((sum, row) => sum + row.marks, 0), card.totalMarks);
    return card;
  });
  const pdfs = {};
  for (const card of cards) for (const [kind, fileid] of [['exampapers', card.paperFileid], ['markingschemes', card.rubric.solution.sourceFileid]]) {
    const deferred = fileid.includes('-deferred');
    const folder = deferred ? kind === 'exampapers' ? 'deferredexams' : 'deferredmarkingschemes' : kind;
    const file = `paper-trail-corpus/${folder}/${card.year}/${fileid.replace(/\.pdf$/, '').replace(/-deferred$/, '')}.pdf`;
    pdfs[file] = sha(await readFile(file));
  }
  const confirmed = JSON.parse(execFileSync('git', ['show', `${sourceHead}:${directory}accounting-confirmed.json`], { maxBuffer: 40e6 }));
  for (const card of cards.filter(card => card.id !== 'acc-2015-ol-q6(a)')) {
    const review = confirmed.find(row => row.cardId === card.id);
    assert.ok(review, card.id);
    assert.deepEqual(card.rubric.rows, review.after.rows, card.id + ': complete source-reviewed rows');
    assert.equal(pdfs[review.source], review.sourceSha256, card.id + ': original reviewed scheme');
  }
  const manifest = { at: new Date().toISOString(), status: 'FROZEN_REVIEW_INPUT_NOT_VISUAL_ACCEPTANCE',
    sourceHead: execFileSync('git', ['rev-parse', sourceHead], { encoding: 'utf8' }).trim(),
    qaBaseline: baseline, latestApprovedDesign: design, sources, sourceEvidence: evidence, frameHashes, componentHashes, pdfs,
    runtimeDecks: Object.fromEntries(Object.entries(decks).map(([name, cards]) => [name, { cards: cards.length, sha256: hash(cards) }])),
    reviewIds: ids, cards, limitations: ['Twenty-three repaired priced tasks and the original2015 issue, all24 with reviewed exact source boundaries. The124 retained manual tasks remain a separate review scope.',
      'Original source boundaries are hash-bound to22 actual source-review receipts; all rendered question/scheme regions still require actual approved-frame inspection.',
      'Only the exact reviewed Accounting source files differ from the acceptedQA baseline; approved application components/frame/styles remain exact. Preserve original source and earlier failed evidence.'] };
  await writeFile(directory + 'accounting-priced-review-cases-20261203.json', JSON.stringify(manifest, null, 2) + '\n');
  console.log(JSON.stringify({ completeAccountingObjects: all.length, reviewedCases: cards.length, originalPdfs: Object.keys(pdfs).length }));
} finally {
  await rm(temporary, { recursive: true, force: true });
}

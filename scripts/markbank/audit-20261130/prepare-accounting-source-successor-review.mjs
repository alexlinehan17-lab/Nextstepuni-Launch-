import assert from 'node:assert/strict';
import { build } from 'esbuild';
import { execFileSync } from 'node:child_process';
import { createHash } from 'node:crypto';
import { readFile, writeFile, mkdtemp, rm } from 'node:fs/promises';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { pathToFileURL } from 'node:url';

const sourceHead = process.env.ACCOUNTING_SOURCE_HEAD;
assert.match(sourceHead ?? '', /^[a-f0-9]{40}$/);
const priorQa = '295fbf4bf3eb707ed74e6813c67708d6d9953531';
const directory = 'scripts/markbank/audit-20261130/';
const manifestPath = directory + 'accounting-priced-review-cases-20261203.json';
const prior = JSON.parse(execFileSync('git', ['show', `${priorQa}:${manifestPath}`], { maxBuffer: 40e6 }));
const sha = bytes => createHash('sha256').update(bytes).digest('hex');
const stable = value => Array.isArray(value) ? value.map(stable) : value && typeof value === 'object'
  ? Object.fromEntries(Object.keys(value).sort().map(key => [key, stable(value[key])])) : value;
const hash = value => sha(JSON.stringify(stable(value)));
const sources = {};
for (const name of ['authored.json', 'rows.json', 'factory.ts', 'higher.ts', 'ordinary.ts']) {
  const file = 'components/MarkBank/cards/accounting/' + name;
  const bytes = await readFile(file);
  assert.deepEqual(bytes, execFileSync('git', ['show', `${sourceHead}:${file}`], { maxBuffer: 40e6 }));
  sources[file] = sha(bytes);
}
for (const [file, expected] of Object.entries({ ...prior.frameHashes, ...prior.componentHashes, ...prior.pdfs })) {
  assert.equal(sha(await readFile(file)), expected, file + ': approved frame/components and original PDFs unchanged');
}
const evidence = {};
for (const name of ['two-source-findings.json', 'additional-source-note-findings.json', 'expected-runtime-cards.json', 'checks.json', 'checkpoint.json']) {
  const file = directory + 'accounting-reviewed-release-20261203/source-successor/' + name;
  evidence[file] = sha(execFileSync('git', ['show', `${sourceHead}:${file}`], { maxBuffer: 40e6 }));
}
const expected = JSON.parse(execFileSync('git', ['show', `${sourceHead}:${directory}accounting-reviewed-release-20261203/source-successor/expected-runtime-cards.json`], { maxBuffer: 40e6 }));
const affectedReviewIds = ['acc-2013-hl-q5(b)', 'acc-2017-hl-q5(b)', 'acc-2022-hl-q7(b)', 'acc-2023-hl-deferred-q9(a)'];
const temporary = await mkdtemp(join(tmpdir(), 'accounting-source-successor-'));
try {
  const outfile = join(temporary, 'cards.mjs');
  await build({ stdin: { resolveDir: process.cwd(), loader: 'ts', contents:
    "import{CARDS as higher}from'./components/MarkBank/cards/accounting/higher';import{CARDS as ordinary}from'./components/MarkBank/cards/accounting/ordinary';export const decks={higher,ordinary};" },
  bundle: true, platform: 'node', format: 'esm', outfile, logLevel: 'warning' });
  const { decks } = await import(pathToFileURL(outfile).href);
  const all = Object.values(decks).flat();
  assert.equal(all.length, 1442);
  // Frozen fixtures are JSON; normalize absent optional values to the same serialized representation.
  const cards = JSON.parse(JSON.stringify(prior.reviewIds.map(id => all.find(card => card.id === id))));
  assert.deepEqual(cards, expected.cards);
  for (const card of cards) {
    const previous = prior.cards.find(item => item.id === card.id);
    assert.deepEqual(card.rubric.rows, previous.rubric.rows);
    assert.equal(card.totalMarks, previous.totalMarks);
    if (!affectedReviewIds.includes(card.id)) assert.deepEqual(card, previous);
  }
  const manifest = { ...prior, at: new Date().toISOString(), status: 'FROZEN_FOUR_SOURCE_CORRECTIONS_NOT_VISUAL_ACCEPTANCE',
    priorQa, sourceHead, sources, sourceEvidence: evidence, affectedReviewIds,
    runtimeDecks: Object.fromEntries(Object.entries(decks).map(([name, cards]) => [name, { cards: cards.length, sha256: hash(cards) }])), cards,
    limitations: ['Four affected cards need fresh four-mode source-reader and card review. The other20 complete objects and all24 published row allocations are unchanged from prior QA295fb.',
      'All1442 runtime objects now bind to the narrow release. No shared production components or approved QA frame/style changes.',
      'Original295fb captures and partial actual-review record are retained. Neither a frozen fixture nor automated capture is visual acceptance.'] };
  await writeFile(manifestPath, JSON.stringify(manifest, null, 2) + '\n');
  console.log(JSON.stringify({ completeAccountingObjects: all.length, reviewedCases: cards.length, affectedReviewIds, sourceHead }));
} finally {
  await rm(temporary, { recursive: true, force: true });
}

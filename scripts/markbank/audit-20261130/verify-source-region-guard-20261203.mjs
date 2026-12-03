import assert from 'node:assert/strict';
import { execFileSync } from 'node:child_process';
import { createHash } from 'node:crypto';
import { mkdtemp, readFile, rm, writeFile } from 'node:fs/promises';
import { tmpdir } from 'node:os';
import { join, resolve } from 'node:path';
import { pathToFileURL } from 'node:url';
import { build } from 'esbuild';
import { sourceMaterialRegionsFault } from '../sourceMaterialRegions.mjs';

const root = process.cwd();
const baseline = '45a02ac0b7a8582c634f29b77caca1f41e4da86e';
const sha = bytes => createHash('sha256').update(bytes).digest('hex');
const stats = { authored: { files: 0, sources: 0, regions: 0 }, runtime: { cards: 0, sources: 0, regions: 0 } };
const failures = [];
function inspect(node, location, count) {
  if (!node || typeof node !== 'object') return;
  if (Array.isArray(node)) {
    node.forEach((value, i) => inspect(value, `${location}[${i}]`, count));
    return;
  }
  if (Object.hasOwn(node, 'pages') && Object.hasOwn(node, 'regions')) {
    count.sources++;
    count.regions += Array.isArray(node.regions) ? node.regions.length : 0;
    const fault = sourceMaterialRegionsFault(node, location);
    if (fault) failures.push(fault);
  }
  for (const [key, value] of Object.entries(node)) inspect(value, `${location}.${key}`, count);
}
const authored = execFileSync('git', ['ls-tree', '-r', '--name-only', baseline, '--',
  'scripts/markbank/authored', 'components/MarkBank/cards'], { encoding: 'utf8' }).trim().split('\n')
  .filter(path => /^scripts\/markbank\/authored\/[^/]+\.json$/.test(path)
    || /\/(?:rubric|deferred)-authored\.json$/.test(path));
const authoredHashes = {};
for (const path of authored) {
  const bytes = execFileSync('git', ['show', `${baseline}:${path}`], { maxBuffer: 40e6 });
  authoredHashes[path] = sha(bytes);
  stats.authored.files++;
  inspect(JSON.parse(bytes), path, stats.authored);
}
const temporary = await mkdtemp(join(tmpdir(), 'source-regions-runtime-'));
try {
  const outfile = join(temporary, 'runtime.mjs');
  const result = await build({ stdin: { resolveDir: root, loader: 'ts', contents:
    "export { builtDecks, loadCards } from './components/MarkBank/deck';" },
  bundle: true, platform: 'node', format: 'esm', outfile, metafile: true, logLevel: 'warning' });
  // Every dependency of the actual deck loaders must still be the baseline
  // bytes. This guard changes compiler validation, never runtime card content.
  const runtimeDependencies = {};
  for (const path of Object.keys(result.metafile.inputs).filter(path => path !== '<stdin>')) {
    assert.ok(!path.startsWith('../') && !path.includes('node_modules/'), path);
    const bytes = await readFile(resolve(root, path));
    const original = execFileSync('git', ['show', `${baseline}:${path}`], { maxBuffer: 40e6 });
    assert.deepEqual(bytes, original, path);
    runtimeDependencies[path] = sha(bytes);
  }
  const { builtDecks, loadCards } = await import(pathToFileURL(outfile).href);
  const decks = [];
  for (const { subjectId, level } of builtDecks()) {
    const cards = await loadCards(subjectId, level);
    for (const card of cards) inspect(card, card.id, stats.runtime);
    stats.runtime.cards += cards.length;
    decks.push({ subjectId, level, cards: cards.length, sha256: sha(JSON.stringify(cards)) });
  }
  assert.equal(decks.length, 95);
  assert.equal(stats.runtime.cards, 81641);
  assert.deepEqual(failures, []);
  const receipt = { at: new Date().toISOString(), status: 'PASS_SOURCE_GEOMETRY_AND_EXACT_RUNTIME_DEPENDENCIES',
    baseline, stats, failures, authoredHashes, runtimeDependencies, decks,
    interpretation: 'Only source-region geometry and binding shapes are validated. Valid endpoints do not prove source wording, crop completeness or visual acceptance. Listed pages without page-tagged crops remain supported, as do missing trailing positional crops and empty/full-page regions.',
    limits: 'Independent review, latest-main integration and CI remain separate.' };
  await writeFile('scripts/markbank/audit-20261130/source-region-guard-inventory-20261203.json', JSON.stringify(receipt, null, 2) + '\n');
  console.log(JSON.stringify({ stats, decks: decks.length, exactRuntimeDependencies: Object.keys(runtimeDependencies).length, failures: 0 }));
} finally {
  await rm(temporary, { recursive: true, force: true });
}

import assert from 'node:assert/strict';
import { execFileSync } from 'node:child_process';
import { mkdtemp, readFile, rm, writeFile } from 'node:fs/promises';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { test } from 'node:test';
import { fileURLToPath } from 'node:url';
import { assertClassicalHeadingScope } from './approved-source-scope.mjs';

const counts = {
  accounting: [798, 644], 'agricultural-science': [1292, 1257], french: [942, 1344],
  irish: [1750, 1481, 1006], maths: [1917, 2134, 1137], 'classical-studies': [281, 363],
};
const ownCases = JSON.parse(await readFile(new URL('../../../test/fixtures/atlasOwnQuestionPractice.json', import.meta.url))).cases;
const h = 'a'.repeat(64);
function inventory(additions = 0) {
  const decks = Object.entries({ ...counts, russian: [1, 1] }).flatMap(([subjectId, sizes]) => sizes.map((size, i) => {
    const level = ['higher', 'ordinary', 'foundation'][i];
    const n = size + (subjectId === 'classical-studies' && level === 'higher' ? additions : 0);
    const cards = Array.from({ length: n }, (_, j) => ({ id: `${subjectId}-${level}-${j}`, subjectId, level, audio: false, hash: h }));
    const fixture = ownCases.find(c => c.subjectId === subjectId && c.level === level);
    fixture?.selectedCards.forEach((id, j) => { cards[j].id = id; });
    return { subjectId, level, loadedCount: n, advertisedCount: n, writtenCount: n, listeningCount: 0,
      fallbackMenu: false, missingFromMenu: [], missingFromStudio: [], misroutedMenuTopics: [], cards,
      routeHashes: { menu: h, filings: h, studio: h } };
  }));
  return { decks };
}
async function verify(source, approved) {
  const dir = await mkdtemp(join(tmpdir(), 'atlas-provenance-test-'));
  try {
    await writeFile(join(dir, 'source.json'), JSON.stringify(source));
    await writeFile(join(dir, 'approved.json'), JSON.stringify(approved));
    execFileSync(process.execPath, [fileURLToPath(new URL('./verify-atlas-approved-provenance.mjs', import.meta.url)),
      join(dir, 'source.json'), join(dir, 'approved.json'), join(dir, 'result.json')], { stdio: 'pipe' });
    return JSON.parse(await readFile(join(dir, 'result.json')));
  } finally { await rm(dir, { recursive: true, force: true }); }
}
for (const additions of [0, 42]) {
  test(`accepts exact source parity at ${16346 + additions} cards`, async () => {
    const source = inventory(additions);
    const report = await verify(source, structuredClone(source));
    assert.equal(report.cards, 16346 + additions);
    assert.equal(report.decks, 14);
    assert.ok(report.reports.every(r => r.allMenuFilingsAndStudioExact));
  });
}
test('requires repaired Agricultural Science objects even when the total stays unchanged', async () => {
  const historical = inventory(42), source = structuredClone(historical);
  const repaired = source.decks.find(d => d.subjectId === 'agricultural-science' && d.level === 'higher');
  repaired.cards[0].hash = 'b'.repeat(64);
  const report = await verify(source, structuredClone(source));
  assert.equal(report.cards, 16388);
  await assert.rejects(verify(source, historical));
});
const bad = {
  'missing deck': d => { d.decks.shift(); },
  'duplicate deck': d => { d.decks[1] = structuredClone(d.decks[0]); },
  'same total but substituted full object': d => { d.decks[0].cards[0].hash = 'b'.repeat(64); },
  'duplicate identity': d => { d.decks[0].cards[1].id = d.decks[0].cards[0].id; },
  'stale advertised size': d => { d.decks[0].advertisedCount++; },
  'loaded count detached from captured objects': d => { d.decks[0].loadedCount++; d.decks[0].advertisedCount++; },
  'wrong listening count': d => { d.decks[0].listeningCount++; },
  'missing menu route': d => { d.decks[0].missingFromMenu.push(d.decks[0].cards[0].id); },
  'topic resolves different cards': d => { d.decks[0].misroutedMenuTopics.push('wrong-topic'); },
  'missing Studio route': d => { d.decks[0].missingFromStudio.push(d.decks[0].cards[0].id); },
  'missing route evidence': d => { delete d.decks[0].routeHashes; },
  'different menu heading': d => { d.decks[0].routeHashes.menu = 'b'.repeat(64); },
  'different card filing': d => { d.decks[0].routeHashes.filings = 'b'.repeat(64); },
  'different Studio structure': d => { d.decks[0].routeHashes.studio = 'b'.repeat(64); },
};
for (const [reason, corrupt] of Object.entries(bad)) {
  test(`rejects ${reason}`, async () => {
    const source = inventory(42), approved = structuredClone(source);
    corrupt(approved);
    await assert.rejects(verify(source, approved));
  });
}
test('rejects invalid source counts even when the approved capture repeats them', async () => {
  const source = inventory(42);
  source.decks[0].loadedCount++;
  source.decks[0].advertisedCount++;
  await assert.rejects(verify(source, structuredClone(source)));
});
test('copies Classical registry and manifest changes only', async () => {
  const registry = await readFile(new URL('../../../data/examTopics/registry.ts', import.meta.url), 'utf8');
  const manifest = JSON.parse(await readFile(new URL('../../../data/atlasModel/headings.json', import.meta.url)));
  const successor = registry.replace('const CLASSICAL_STUDIES_TAXONOMY:', '// reviewed Classical heading\nconst CLASSICAL_STUDIES_TAXONOMY:');
  const headings = structuredClone(manifest);
  headings.subjects.find(s => s.subjectId === 'classical-studies').topics.push({ id: 'classical-reviewed-heading' });
  assert.doesNotThrow(() => assertClassicalHeadingScope(registry, successor, manifest, headings));
  assert.throws(() => assertClassicalHeadingScope(registry, successor + '\n// unrelated registry change\n', manifest, headings));
  headings.subjects.find(s => s.subjectId === 'french').topics[0].title += ' changed';
  assert.throws(() => assertClassicalHeadingScope(registry, successor, manifest, headings));
});

/** Usage: node --experimental-vm-modules capture-live.mjs <output.json> */
import fs from 'node:fs/promises';
import { createHash } from 'node:crypto';
import { liveModules } from './live-modules.mjs';

const base = 'https://nextstepuni-app.web.app/';
const html = await (await fetch(base)).text();
const main = html.match(/src="(\/assets\/main-[^"]+\.js)"/)?.[1];
if (!main) throw new Error('Production entry not found');
const live = liveModules(base);
const mainText = (await live.source(main)).text;
const curriculumAsset = mainText.match(/assets\/curriculum-[^"\s]+\.js/)?.[0];
const innovationAsset = mainText.match(/assets\/InnovationZone-[^"\s]+\.js/)?.[0];
if (!curriculumAsset || !innovationAsset) throw new Error('Production chunks not found');
const innovationText = (await live.source(innovationAsset)).text;
const atlasAsset = innovationText.match(/assets\/atlasModel-[^"\s]+\.js/)?.[0];
if (!atlasAsset) throw new Error('Production Atlas module not found');
const catalog = await live.load(curriculumAsset);
const atlas = await live.load(atlasAsset);
// Bindings are verified from the deployed consumers, not assumed across releases.
const consumers = await live.source(innovationText.match(/assets\/studyQuizPlan-[^"\s]+\.js/)[0]);
const importGroup = (asset, text) => {
  const file = asset.split('/').pop();
  return text.match(new RegExp(`import\\{([^}]+)\\}from["']\\./${file.replaceAll('.', '\\.')}["']`))?.[1];
};
if (!importGroup(curriculumAsset, consumers.text)?.includes('h as z')
    || !importGroup(atlasAsset, consumers.text)?.includes('f as M')
    || !catalog.S?.find(s => s.id === 'japanese') || typeof catalog.h !== 'function'
    || !atlas.f.toString().includes('.groups.filter') || !atlas.o.toString().includes('Promise.resolve')) {
  throw new Error('Production export bindings changed: inspect consumers and update before continuing');
}
const canonical = value => Array.isArray(value) ? value.map(canonical)
  : value && typeof value === 'object' ? Object.fromEntries(Object.keys(value).sort().map(k => [k, canonical(value[k])])) : value;
const hash = value => createHash('sha256').update(JSON.stringify(canonical(value))).digest('hex');
const report = { capturedAt: new Date().toISOString(), base, main, curriculumAsset, atlasAsset,
  method: 'Executed public production deck loaders and Atlas model in an isolated JS context. DOM bootstrap stubbed; no account or UI interaction. Actual UI and Listening Studio placement still require separate checks.',
  decks: [], subjectsWithoutDecks: [], failures: [], sources: [] };
let previousSources = [];
if (process.argv.includes('--retry-failures')) {
  const previous = JSON.parse(await fs.readFile(process.argv[2], 'utf8'));
  if (previous.main !== main || previous.curriculumAsset !== curriculumAsset || previous.atlasAsset !== atlasAsset) {
    throw new Error('Production changed: capture a new report instead of combining releases');
  }
  report.decks = previous.decks;
  previousSources = previous.sources;
}
for (const subject of catalog.S) {
  const sizes = catalog.D[subject.id];
  if (!sizes || !Object.values(sizes).some(n => n > 0)) { report.subjectsWithoutDecks.push({ id: subject.id, title: subject.title }); continue; }
  for (const [level, advertisedCount] of Object.entries(sizes)) {
    if (!advertisedCount) continue;
    if (report.decks.some(d => d.subjectId === subject.id && d.level === level)) continue;
    try {
      const cards = await catalog.h(subject.id, level);
      await atlas.o(subject.id);
      const groups = atlas.f(subject.id, level);
      const topicIds = new Set(groups.flatMap(g => g.topics.map(t => t.id)));
      const written = cards.filter(c => !c.audioMaterial);
      const records = cards.map(c => ({ id: c.id, conceptId: c.conceptId, subjectId: c.subjectId,
        level: c.level, year: c.year, topicId: c.topicId, audio: Boolean(c.audioMaterial), hash: hash(c) }));
      const unfiled = written.filter(c => !atlas.g(c.id)?.topics.length).map(c => c.id);
      const missingFromModelMenu = written.filter(c => !atlas.g(c.id)?.topics.some(t => topicIds.has(t.id))).map(c => c.id);
      const row = { subjectId: subject.id, title: subject.title, level, advertisedCount, loadedCount: cards.length,
        writtenCount: written.length, listeningCount: cards.length - written.length, modelGroups: groups.map(g => ({ id: g.id, label: g.label, level: g.level, topics: g.topics.length })),
        fallbackMenu: groups.length === 0, unfiled, missingFromModelMenu, cards: records };
      report.decks.push(row);
      console.log(`${subject.id}/${level}: ${cards.length}/${advertisedCount}; written ${written.length}; menu misses ${missingFromModelMenu.length}${row.fallbackMenu ? ' (fallback)' : ''}`);
    } catch (error) {
      report.failures.push({ subjectId: subject.id, level, message: error.stack });
      console.error(`${subject.id}/${level}: ${error.message}`);
    }
  }
}
report.sources = [...new Map([...previousSources, ...await live.evidence()].map(s => [s.url, s])).values()];
report.totals = { subjects: new Set(report.decks.map(d => d.subjectId)).size, decks: report.decks.length,
  cards: report.decks.reduce((n, d) => n + d.loadedCount, 0), failures: report.failures.length };
await fs.writeFile(process.argv[2], JSON.stringify(report, null, 2) + '\n');
console.log(JSON.stringify(report.totals));
if (report.failures.length) process.exitCode = 1;

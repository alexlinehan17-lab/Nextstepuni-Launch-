/** Usage: node --experimental-vm-modules capture-live.mjs <output.json> */
import fs from 'node:fs/promises';
import { createHash } from 'node:crypto';
import assert from 'node:assert/strict';
import { liveModules } from './live-modules.mjs';
import { discoverLiveChunks } from './live-assets.mjs';
import { liveSubjects } from './live-subjects.mjs';

const base = 'https://nextstepuni-app.web.app/';
const html = await (await fetch(base)).text();
const main = html.match(/src="(\/assets\/main-[^"]+\.js)"/)?.[1];
if (!main) throw new Error('Production entry not found');
const live = liveModules(base);
// Prefetching can move a lazy import into another reachable chunk. Follow the
// deployed graph instead of assuming the entry itself imports every tool.
const discovery = await discoverLiveChunks(live.source, main, ['curriculum', 'atlasModel', 'studyQuizPlan']);
const { curriculum: curriculumAsset, atlasModel: atlasAsset, studyQuizPlan: consumerAsset } = discovery.assets;
const catalog = await live.load(curriculumAsset);
const atlas = await live.load(atlasAsset);
// Bindings are verified from the deployed consumers, not assumed across releases.
const consumers = await live.source(consumerAsset);
const importGroup = (asset, text) => {
  const file = asset.split('/').pop();
  return text.match(new RegExp(`import\\{([^}]+)\\}from["']\\./${file.replaceAll('.', '\\.')}["']`))?.[1];
};
// Minified export letters change when unrelated exports are added. Identify
// each inspected role uniquely, and require the deployed consumer to import
// the same loader/group/card bindings. Ambiguity still fails closed.
const bindings = {};
const role = (namespace, name, check) => {
  const matches = Object.entries(namespace).filter(([, value]) => check(value));
  assert.equal(matches.length, 1, `${name}: production role must be unique`);
  const [key, value] = matches[0];
  bindings[name] = { key, ...(typeof value === 'function'
    ? { functionSha256: createHash('sha256').update(value.toString()).digest('hex') } : {}) };
  return value;
};
const subjects = role(catalog, 'subjects', value => Array.isArray(value)
  && value.some(s => s?.id === 'japanese') && value.every(s => typeof s.id === 'string' && typeof s.title === 'string' && Array.isArray(s.strands)));
const sizes = role(catalog, 'sizes', value => value && typeof value === 'object'
  && typeof value.biology?.higher === 'number' && typeof value.japanese?.ordinary === 'number');
// The deployed module namespace names the public loader explicitly. Its
// current implementation also adds picture cuts; the authored loader alone
// is no longer the object the student receives. Bind that same function to
// the minified export imported by the real Study consumer below.
const deckModule = role(catalog, 'deckModule', value => value && typeof value === 'object'
  && value.SUBJECTS === subjects && typeof value.loadCards === 'function'
  && typeof value.deckSize === 'function' && typeof value.levelsFor === 'function');
const loadCards = role(catalog, 'loadCards', value => typeof value === 'function' && value === deckModule.loadCards);
const modelGroups = role(atlas, 'modelGroups', value => typeof value === 'function'
  && value.toString().includes('.groups.filter') && value.toString().includes('.topics.filter'));
const ensureModelLoaded = role(atlas, 'ensureModelLoaded', value => typeof value === 'function'
  && value.toString().includes('Promise.resolve') && value.toString().includes('.endsWith(') && value.toString().includes('.json'));
const cardTopics = role(atlas, 'cardTopics', value => typeof value === 'function'
  && value.toString().includes('.get(') && value.toString().includes('??null') && value.toString().length < 90);
const imports = asset => new Set((importGroup(asset, consumers.text) ?? '').split(',').map(binding => binding.trim().split(/\s+as\s+/)[0]));
assert.ok(imports(curriculumAsset).has(bindings.loadCards.key), 'consumer imports actual deck loader');
assert.ok(imports(atlasAsset).has(bindings.modelGroups.key), 'consumer imports actual topic groups');
assert.ok(imports(atlasAsset).has(bindings.cardTopics.key), 'consumer imports actual card topics');
const canonical = value => Array.isArray(value) ? value.map(canonical)
  : value && typeof value === 'object' ? Object.fromEntries(Object.keys(value).sort().map(k => [k, canonical(value[k])])) : value;
const hash = value => createHash('sha256').update(JSON.stringify(canonical(value))).digest('hex');
const report = { capturedAt: new Date().toISOString(), base, main, curriculumAsset, atlasAsset, consumerAsset, discovery, bindings,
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
for (const subject of liveSubjects(deckModule)) {
  const subjectSizes = sizes[subject.id];
  if (!subjectSizes || !Object.values(subjectSizes).some(n => n > 0)) { report.subjectsWithoutDecks.push({ id: subject.id, title: subject.title }); continue; }
  for (const [level, advertisedCount] of Object.entries(subjectSizes)) {
    if (!advertisedCount) continue;
    if (report.decks.some(d => d.subjectId === subject.id && d.level === level)) continue;
    try {
      const cards = await loadCards(subject.id, level);
      await ensureModelLoaded(subject.id);
      const groups = modelGroups(subject.id, level);
      const topicIds = new Set(groups.flatMap(g => g.topics.map(t => t.id)));
      const written = cards.filter(c => !c.audioMaterial);
      const records = cards.map(c => ({ id: c.id, conceptId: c.conceptId, subjectId: c.subjectId,
        level: c.level, year: c.year, topicId: c.topicId, audio: Boolean(c.audioMaterial), hash: hash(c) }));
      const unfiled = written.filter(c => !cardTopics(c.id)?.topics.length).map(c => c.id);
      const missingFromModelMenu = written.filter(c => !cardTopics(c.id)?.topics.some(t => topicIds.has(t.id))).map(c => c.id);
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
assert.equal((await (await fetch(base)).text()).match(/src="(\/assets\/main-[^"]+\.js)"/)?.[1], main, 'Production changed during capture');
report.sources = [...new Map([...previousSources, ...await live.evidence()].map(s => [s.url, s])).values()];
report.totals = { subjects: new Set(report.decks.map(d => d.subjectId)).size, decks: report.decks.length,
  cards: report.decks.reduce((n, d) => n + d.loadedCount, 0), failures: report.failures.length };
await fs.writeFile(process.argv[2], JSON.stringify(report, null, 2) + '\n');
console.log(JSON.stringify(report.totals));
if (report.failures.length) process.exitCode = 1;

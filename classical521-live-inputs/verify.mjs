/* global process, fetch, URL, URLSearchParams, console */
import assert from 'node:assert/strict';
import { readFile, writeFile } from 'node:fs/promises';
import { createHash } from 'node:crypto';
import { resolve } from 'node:path';
import { liveModules } from '../scripts/markbank/serving-audit/live-modules.mjs';
import { discoverLiveChunks } from '../scripts/markbank/serving-audit/live-assets.mjs';

const canonical = value => Array.isArray(value) ? value.map(canonical)
  : value && typeof value === 'object' ? Object.fromEntries(Object.keys(value).sort().map(key => [key, canonical(value[key])])) : value;
const sha = bytes => createHash('sha256').update(bytes).digest('hex');
const objectHash = value => sha(JSON.stringify(canonical(value)));
const pin = JSON.parse(await readFile('classical521-live-inputs/pin.json'));
const dir = process.argv[2];
assert.ok(dir);
const liveBytes = await readFile(resolve(dir, 'live.json'));
const captured = JSON.parse(liveBytes);
assert.deepEqual(captured.totals, { subjects: 57, decks: 99, cards: 82886, failures: 0 });
assert.equal(captured.failures.length, 0);
assert.equal(captured.decks.length, pin.decks.length);
const deckProofs = [];
for (const expected of pin.decks) {
  const actual = captured.decks.find(deck => deck.subjectId === expected.subjectId && deck.level === expected.level);
  assert.ok(actual);
  assert.equal(actual.loadedCount, expected.loadedCount);
  assert.equal(actual.advertisedCount, expected.loadedCount);
  assert.equal(objectHash(actual.cards), expected.orderedRecordsSha256);
  assert.equal(actual.fallbackMenu, false);
  assert.deepEqual(actual.unfiled, []);
  assert.deepEqual(actual.missingFromModelMenu, []);
  deckProofs.push({ subjectId: actual.subjectId, level: actual.level, count: actual.loadedCount, orderedRecordsSha256: expected.orderedRecordsSha256 });
}
const records = captured.decks.filter(deck => deck.subjectId === 'classical-studies').flatMap(deck => deck.cards);
assert.equal(records.length, 765);
assert.equal(pin.cards.length, 28);
for (const expected of pin.cards) assert.equal(records.find(card => card.id === expected.id)?.hash, expected.hash);
const publicReports = [];
for (const base of ['https://nextstepuni.com/', 'https://www.nextstepuni.com/', 'https://nextstepuni-app.web.app/']) {
  const entry = async () => {
    const response = await fetch(base, { signal: AbortSignal.timeout(45000) });
    assert.ok(response.ok);
    const html = await response.text();
    assert.ok(html.length < 1024 ** 2);
    return html.match(/src="(\/assets\/main-[^"]+\.js)"/)?.[1];
  };
  assert.equal(await entry(), captured.main);
  const modules = liveModules(base);
  const entryDiscovery = await discoverLiveChunks(modules.source, captured.main, ['atlasModel', 'InnovationZone']);
  const topicDiscovery = await discoverLiveChunks(modules.source, entryDiscovery.assets.InnovationZone, ['ReviseByTopic']);
  const discovery = { assets: { ...entryDiscovery.assets, ...topicDiscovery.assets },
    traversed: [...new Set([...entryDiscovery.traversed, ...topicDiscovery.traversed])],
    stages: [entryDiscovery, topicDiscovery] };
  const atlasAsset = discovery.assets.atlasModel;
  const consumer = await modules.source(discovery.assets.ReviseByTopic);
  const atlas = await modules.load(atlasAsset);
  const bindings = {};
  const role = (name, check) => {
    const matches = Object.entries(atlas).filter(([, value]) => typeof value === 'function' && check(value.toString()));
    assert.equal(matches.length, 1, name);
    const [key, value] = matches[0]; bindings[name] = { key, sha256: sha(value.toString()) }; return value;
  };
  const load = role('loadAtlasModel', text => text.includes('Promise.resolve') && text.includes('.endsWith(') && text.includes('.json'));
  const record = role('askRecord', text => text.includes('.get(') && text.includes('??null') && text.length < 90);
  const asks = role('asksForQuestion', text => (text.match(/\.get\(/g) ?? []).length === 2 && text.includes('??[]'));
  const atlasLink = role('atlasLinkForCard', text => text.includes('URLSearchParams') && text.includes('paper-trail') && text.includes('fileid'));
  const practice = role('markBankLinkForCards', text => text.includes('URLSearchParams') && text.includes('mbsubject') && text.includes('.join('));
  const filename = atlasAsset.split('/').pop();
  const imported = consumer.text.match(new RegExp(`import\\{([^}]+)\\}from["']\\./${filename.replaceAll('.', '\\.')}["']`))?.[1];
  assert.ok(imported, 'Actual topic consumer imports Atlas');
  const imports = new Set(imported.split(',').map(binding => binding.trim().split(/\s+as\s+/)[0]));
  for (const name of ['asksForQuestion', 'markBankLinkForCards']) assert.ok(imports.has(bindings[name].key));
  await load('classical-studies');
  const routes = [];
  for (const expected of pin.cards) {
    const ask = record(expected.id);
    assert.ok(ask && ask.topics.length > 0);
    assert.deepEqual([ask.cardId, ask.subjectId, ask.year, ask.level], [expected.id, 'classical-studies', 2011, 'higher']);
    const question = pin.atlasQuestions[expected.id];
    assert.ok(question);
    assert.deepEqual(Object.fromEntries(Object.keys(question).map(key => [key, ask[key]])), question);
    assert.ok(Array.from(asks(ask.atlasSubjectId, ask.year, ask.level, ask.fileid, ask.n), item => item.cardId).includes(expected.id));
    const atlasHref = atlasLink(expected.id)?.href;
    assert.ok(atlasHref);
    const atlasUrl = new URL(atlasHref, base);
    assert.equal(atlasUrl.searchParams.get('q'), ask.n);
    assert.equal(atlasUrl.searchParams.get('fileid'), ask.fileid);
    const practiceHref = practice([expected.id]);
    const practiceUrl = new URL(practiceHref, base);
    assert.equal(practiceUrl.searchParams.get('mbsubject'), 'classical-studies');
    assert.equal(practiceUrl.searchParams.get('mblevel'), 'higher');
    assert.deepEqual(practiceUrl.searchParams.get('cards').split(','), [expected.id]);
    routes.push({ id: expected.id, atlasHref, practiceHref, ownRowContainsCard: true });
  }
  assert.equal(await entry(), captured.main);
  publicReports.push({ base, main: captured.main, discovery, bindings, routes, moduleSources: await modules.evidence() });
}
const documents = [];
for (const expected of pin.documents) {
  const url = 'https://firebasestorage.googleapis.com/v0/b/nextstepuni-app.firebasestorage.app/o/' + encodeURIComponent(expected.path) + '?alt=media';
  const response = await fetch(url, { signal: AbortSignal.timeout(45000) });
  assert.ok(response.ok);
  assert.equal(Number(response.headers.get('content-length')), expected.bytes);
  assert.ok(expected.bytes < 2 * 1024 ** 2);
  const bytes = Buffer.from(await response.arrayBuffer());
  assert.equal(bytes.length, expected.bytes);
  assert.equal(bytes.subarray(0, 5).toString(), '%PDF-');
  assert.equal(sha(bytes), expected.sha256);
  documents.push({ ...expected, url, verified: true });
}
const result = { at: new Date().toISOString(), status: 'PASS_PUBLIC_WHOLE_BANK_AND_28_ROUTES_AND_ORIGINAL_DOCUMENTS',
  main: pin.main, liveEntry: captured.main, sourceCaptureSha256: pin.sourceCaptureSha256,
  pinSha256: sha(await readFile('classical521-live-inputs/pin.json')), publicCaptureSha256: sha(liveBytes),
  totals: captured.totals, orderedDecks: deckProofs, publicReports, documents,
  actualUiAcceptance: pin.actualUiAcceptance,
  limits: 'Executed public production loaders and routes without account interaction. Actual UI acceptance is separately bound to the exact release tree; no new browser UI or backend-write claim.' };
await writeFile(resolve(dir, 'public-acceptance.json'), JSON.stringify(result, null, 2) + '\n');
console.log(JSON.stringify({ status: result.status, totals: result.totals, publicDomains: publicReports.length, routesPerDomain: 28, originalDocuments: documents.length }));

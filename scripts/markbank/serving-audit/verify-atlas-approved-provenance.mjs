import assert from 'node:assert/strict';
import { readFile, writeFile } from 'node:fs/promises';

const [sourcePath, approvedPath, outputPath] = process.argv.slice(2);
assert.ok(outputPath);
const source = JSON.parse(await readFile(sourcePath)), approved = JSON.parse(await readFile(approvedPath));
const subjects = ['accounting', 'agricultural-science', 'french', 'irish', 'maths', 'classical-studies'];
const expectedDecks = subjects.flatMap(subjectId =>
  ['higher', 'ordinary', ...(['irish', 'maths'].includes(subjectId) ? ['foundation'] : [])]
    .map(level => `${subjectId}/${level}`)).sort();
const selected = inventory => inventory.decks.filter(deck => subjects.includes(deck.subjectId));
for (const inventory of [source, approved]) {
  assert.deepEqual(selected(inventory).map(d => `${d.subjectId}/${d.level}`).sort(), expectedDecks,
    'Exactly the six reviewed subjects and all 14 distinct decks must be present');
}
const sourceTotal = selected(source).reduce((sum, deck) => sum + deck.cards.length, 0);
const reports = [];
for (const before of selected(source)) {
  const after = approved.decks.find(deck => deck.subjectId === before.subjectId && deck.level === before.level);
  assert.ok(after, `${before.subjectId}/${before.level}`);
  assert.deepEqual(after.cards, before.cards, 'Every complete runtime hash, identity, metadata and order must match the release');
  for (const deck of [before, after]) {
    assert.ok(Number.isSafeInteger(deck.loadedCount) && deck.loadedCount > 0);
    assert.equal(deck.cards.length, deck.loadedCount, 'Reported total must equal captured full objects');
    assert.equal(new Set(deck.cards.map(card => card.id)).size, deck.loadedCount, 'No duplicate card identities');
    assert.equal(deck.writtenCount, deck.cards.filter(card => !card.audio).length);
    assert.equal(deck.listeningCount, deck.cards.filter(card => card.audio).length);
    for (const card of deck.cards) {
      assert.equal(card.subjectId, deck.subjectId);
      assert.equal(card.level, deck.level);
      assert.match(card.hash, /^[a-f0-9]{64}$/, 'Complete runtime object hash required');
    }
    for (const route of ['menu', 'filings', 'studio']) {
      assert.match(deck.routeHashes?.[route] ?? '', /^[a-f0-9]{64}$/, `Actual ${route} capture required`);
    }
    assert.equal(deck.fallbackMenu, false);
    assert.deepEqual(deck.misroutedMenuTopics, [], 'Every actual presentation topic must resolve its exact filed cards');
    assert.deepEqual(deck.missingFromMenu, []);
    assert.deepEqual(deck.missingFromStudio, []);
    assert.equal(deck.loadedCount, deck.advertisedCount);
  }
  assert.deepEqual(after.routeHashes, before.routeHashes, 'Complete shared headings, per-card Atlas records and Listening Studio structure must match');
  reports.push({ subjectId: before.subjectId, level: before.level, cards: before.loadedCount,
    allFullObjectsAndOrderExact: true, allMenuFilingsAndStudioExact: true, routeHashes: before.routeHashes,
    sourcePresentationMenuHash: before.presentationMenuHash, approvedPresentationMenuHash: after.presentationMenuHash });
}
assert.equal(reports.length, 14);
assert.equal(reports.reduce((sum, row) => sum + row.cards, 0), sourceTotal);
assert.equal(selected(approved).reduce((sum, deck) => sum + deck.cards.length, 0), sourceTotal);
const ownCases = JSON.parse(await readFile(new URL('../../../test/fixtures/atlasOwnQuestionPractice.json', import.meta.url), 'utf8')).cases;
const ownQuestionReports = [];
for (const c of ownCases) {
  const before = source.decks.find(deck => deck.subjectId === c.subjectId && deck.level === c.level);
  const after = approved.decks.find(deck => deck.subjectId === c.subjectId && deck.level === c.level);
  assert.ok(before && after);
  const select = deck => c.selectedCards.map(id => {
    const card = deck.cards.find(card => card.id === id);
    assert.ok(card, id);
    return card;
  });
  assert.deepEqual(select(after), select(before), 'Every own-question sample retains its exact release object');
  ownQuestionReports.push({ subjectId: c.subjectId, level: c.level, cards: c.selectedCards, allFullObjectsExact: true });
}
await writeFile(outputPath, JSON.stringify({ at: new Date().toISOString(), status: 'PASS', reports, ownQuestionReports,
  subjects: 6, decks: 14, cards: sourceTotal, expectedSourceCards: sourceTotal,
  countBasis: 'Complete current source capture, validated per deck against loader and advertised totals', visualAccepted: false }, null, 2) + '\n');
console.log(`Approved frame retains all ${sourceTotal.toLocaleString('en-IE')} full card objects and exact routes in six reviewed subjects / 14 decks.`);

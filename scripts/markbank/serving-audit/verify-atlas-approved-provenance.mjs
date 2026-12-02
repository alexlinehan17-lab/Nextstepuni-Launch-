import assert from 'node:assert/strict';
import { readFile, writeFile } from 'node:fs/promises';

const [sourcePath, approvedPath, outputPath] = process.argv.slice(2);
assert.ok(outputPath);
const source = JSON.parse(await readFile(sourcePath)), approved = JSON.parse(await readFile(approvedPath));
const subjects = ['accounting', 'agricultural-science', 'french', 'irish', 'maths', 'classical-studies'];
const reports = [];
for (const before of source.decks.filter(deck => subjects.includes(deck.subjectId))) {
  const after = approved.decks.find(deck => deck.subjectId === before.subjectId && deck.level === before.level);
  assert.ok(after, `${before.subjectId}/${before.level}`);
  assert.deepEqual(after.cards, before.cards, 'Every complete runtime hash, identity, metadata and order must match the release');
  for (const deck of [before, after]) {
    assert.equal(deck.fallbackMenu, false);
    assert.deepEqual(deck.missingFromMenu, []);
    assert.deepEqual(deck.missingFromStudio, []);
    assert.equal(deck.loadedCount, deck.advertisedCount);
  }
  reports.push({ subjectId: before.subjectId, level: before.level, cards: before.loadedCount, allFullObjectsAndOrderExact: true });
}
assert.equal(reports.length, 14);
assert.equal(reports.reduce((sum, row) => sum + row.cards, 0), 16346);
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
await writeFile(outputPath, JSON.stringify({ at: new Date().toISOString(), status: 'PASS', reports, ownQuestionReports, subjects: 6, decks: 14, cards: 16346, visualAccepted: false }, null, 2) + '\n');
console.log('Approved frame retains all 16,346 full card objects and routes in six reviewed subjects.');

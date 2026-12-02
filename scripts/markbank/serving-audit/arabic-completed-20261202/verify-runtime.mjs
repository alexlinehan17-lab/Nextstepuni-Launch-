import assert from 'node:assert/strict';
import { readFile, writeFile } from 'node:fs/promises';

const [before, after, proof] = await Promise.all([
  process.argv[2], process.argv[3],
  'scripts/markbank/serving-audit/arabic-completed-20261202/preservation.json',
].map(async path => JSON.parse(await readFile(path, 'utf8'))));
const expected = new Set(proof.additions.map(card => card.id));
const additions = [];
const key = deck => `${deck.subjectId}/${deck.level}`;
assert.equal(before.decks.length, 95);
assert.deepEqual(before.decks.map(key), after.decks.map(key));
assert.equal(before.decks.reduce((n, d) => n + d.loadedCount, 0), 81445);
assert.equal(after.decks.reduce((n, d) => n + d.loadedCount, 0), 81457);
for (const deck of before.decks) {
  const generated = after.decks.find(d => key(d) === key(deck));
  const previous = new Map(deck.cards.map(c => [c.id, c.hash]));
  const current = new Map(generated.cards.map(c => [c.id, c.hash]));
  for (const [id, hash] of previous) assert.equal(current.get(id), hash, `${id}: prior card changed`);
  for (const [id, hash] of current) if (!previous.has(id)) {
    assert.ok(expected.has(id), `${id}: unexpected addition`);
    additions.push({ id, hash, deck: key(deck) });
  }
  assert.equal(generated.fallbackMenu, false, `${key(deck)}: fallback menu`);
  assert.deepEqual(generated.missingFromMenu, [], `${key(deck)}: missing question route`);
  assert.deepEqual(generated.missingFromStudio, [], `${key(deck)}: missing listening route`);
}
assert.deepEqual(new Set(additions.map(card => card.id)), expected);
const report = { retainedCards: 81445, finalCards: 81457, decks: 95, additions, allRoutesPresent: true };
if (process.argv[4]) await writeFile(process.argv[4], JSON.stringify(report, null, 2) + '\n');
console.log('All 81,445 prior full-card hashes retained; exactly twelve recovered drafts added; all 95 deck routes complete.');

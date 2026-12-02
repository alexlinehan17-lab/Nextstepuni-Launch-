import { readFile } from 'node:fs/promises';
import assert from 'node:assert/strict';

const [before, after] = await Promise.all(process.argv.slice(2).map(async p => JSON.parse(await readFile(p, 'utf8'))));
const key = d => `${d.subjectId}/${d.level}`;
assert.equal(before.decks.length, 95);
assert.deepEqual(before.decks.map(key), after.decks.map(key));
assert.equal(after.decks.reduce((n, d) => n + d.loadedCount, 0), 81445);
for (const deck of before.decks) {
  const generated = after.decks.find(d => key(d) === key(deck));
  const hashes = d => Object.fromEntries(d.cards.map(c => [c.id, c.hash]).sort());
  assert.deepEqual(hashes(generated), hashes(deck), `${key(deck)}: reviewed card changed during regeneration`);
  assert.equal(generated.fallbackMenu, false, `${key(deck)}: fallback menu`);
  assert.deepEqual(generated.missingFromMenu, [], `${key(deck)}: written card without a menu route`);
  assert.deepEqual(generated.missingFromStudio, [], `${key(deck)}: audio card without a studio route`);
}
console.log('All 81,445 reviewed cards preserved; all 95 decks have complete serving routes.');

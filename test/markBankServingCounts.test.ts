import { readFileSync } from 'node:fs';
import { describe, expect, it } from 'vitest';
import { builtDecks, deckSize, HAND_BUILT, loadAuthoredCards, loadCards } from '../components/MarkBank/deck';
import { CARDS as biologyHigher } from '../components/MarkBank/cards/biology/higher';
import { isJuniorDeck } from '../utils/markBankSubjectFamily.mjs';

describe('Mark Bank advertised card totals', () => {
  it('counts exactly the cards returned by every available deck', async () => {
    const decks = builtDecks();
    // 97 since Physics and Chemistry's two decks (higher, ordinary) joined, 8 Dec 2026;
    // 99 since Hebrew Studies' Higher and Ordinary decks. Leaving Certificate decks only: a
    // Junior Cycle deck joins the loop below when its build registers it (cards/juniorDecks.ts).
    expect(decks.filter(deck => !isJuniorDeck(deck.subjectId))).toHaveLength(99);
    for (const { subjectId, level } of decks) {
      const cards = await loadCards(subjectId, level);
      expect(deckSize(subjectId, level), `${subjectId}/${level}`).toBe(cards.length);
    }
  }, 180_000); // A cold run imports all 124 decks and their picture maps.

  it('uses the exact legacy identities and excludes the superseded Biology question', async () => {
    const identities = JSON.parse(readFileSync('scripts/markbank/biology-legacy-identities.json', 'utf8')) as Array<{ id: string; level: string; questionRef: string }>;
    expect(identities).toEqual(HAND_BUILT.map(({ id, level, questionRef }) => ({ id, level, questionRef })));
    const refs = new Set(biologyHigher.map(card => card.questionRef));
    const retained = HAND_BUILT.filter(card => card.level === 'higher' && !refs.has(card.questionRef));
    expect(retained.map(card => card.id)).toEqual(['bio-2025-hl-q6-bc', 'bio-2025-hl-q16a-i', 'bio-2025-hl-q16a-iv', 'bio-2025-hl-q7-abc']);
    // The deck as authored; the printed pictures drawn on its cards are checked in markBankPicturesOnCard.test.ts.
    expect(await loadAuthoredCards('biology', 'higher')).toEqual([...biologyHigher, ...retained]);
    expect(deckSize('biology', 'higher')).toBe(3396);
  });
});

import { readFileSync } from 'node:fs';
import { describe, expect, it } from 'vitest';
import { builtDecks, deckSize, HAND_BUILT, loadCards } from '../components/MarkBank/deck';
import { CARDS as biologyHigher } from '../components/MarkBank/cards/biology/higher';

describe('Mark Bank advertised card totals', () => {
  it('counts exactly the cards returned by every available deck', async () => {
    const decks = builtDecks();
    expect(decks).toHaveLength(95);
    for (const { subjectId, level } of decks) {
      const cards = await loadCards(subjectId, level);
      expect(deckSize(subjectId, level), `${subjectId}/${level}`).toBe(cards.length);
    }
  });

  it('uses the exact legacy identities and excludes the superseded Biology question', async () => {
    const identities = JSON.parse(readFileSync('scripts/markbank/biology-legacy-identities.json', 'utf8')) as Array<{ id: string; level: string; questionRef: string }>;
    expect(identities).toEqual(HAND_BUILT.map(({ id, level, questionRef }) => ({ id, level, questionRef })));
    const refs = new Set(biologyHigher.map(card => card.questionRef));
    const retained = HAND_BUILT.filter(card => card.level === 'higher' && !refs.has(card.questionRef));
    expect(retained.map(card => card.id)).toEqual(['bio-2025-hl-q6-bc', 'bio-2025-hl-q16a-i', 'bio-2025-hl-q16a-iv', 'bio-2025-hl-q7-abc']);
    expect(await loadCards('biology', 'higher')).toEqual([...biologyHigher, ...retained]);
    expect(deckSize('biology', 'higher')).toBe(3396);
  });
});

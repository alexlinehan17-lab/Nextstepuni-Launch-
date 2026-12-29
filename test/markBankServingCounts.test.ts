import { readFileSync } from 'node:fs';
import { describe, expect, it } from 'vitest';
import { builtDecks, deckSize, HAND_BUILT, isShownDeck, loadAuthoredCards, loadCards } from '../components/MarkBank/deck';
import { CARDS as biologyHigher } from '../components/MarkBank/cards/biology/higher';
import { isJuniorDeck } from '../utils/markBankSubjectFamily.mjs';

describe('Mark Bank advertised card totals', () => {
  it('counts exactly the cards returned by every available deck', async () => {
    const decks = builtDecks();
    // 97 since Physics and Chemistry's two decks (higher, ordinary) joined, 8 Dec 2026;
    // 99 since Hebrew Studies' Higher and Ordinary decks. Leaving Certificate decks only: a
    // Junior Cycle deck joins the loop below when its build registers it (cards/juniorDecks.ts).
    expect(decks.filter(deck => !isJuniorDeck(deck.subjectId) && !deck.subjectId.startsWith('lca-'))).toHaveLength(99);
    expect(decks.filter(d => d.subjectId.startsWith('lca-')).map(d => [d.subjectId, d.level]))
      .toEqual(expect.arrayContaining([
        ['lca-hair-and-beauty', 'common'],
        ['lca-childcare-community-care', 'common'],
      ]));
    for (const { subjectId, level } of decks) {
      const cards = await loadCards(subjectId, level);
      expect(deckSize(subjectId, level), `${subjectId}/${level}`).toBe(cards.length);
    }
  }, 180_000); // A cold run imports all 124 decks and their picture maps.

  it('shows the 2010 Hair and Beauty matching key only in the marked copy', async () => {
    const id = 'lca-hair-and-beauty';
    const cards = await loadCards(id, 'common');
    // The paper has no arrows. Only the marked copy should show the connections.
    const eye = cards.find(card => card.id === `${id}-2010-cl-q6-b`);
    expect(eye?.sourceMaterial?.pages).toEqual([12]);
    expect(eye?.figure).toMatchObject({ solution: true, candId: `${id}-2010-cl-q6-b-s13` });
  });

  it.each([
    { id: 'lca-hair-and-beauty', questions: 8, years: [2010, 2011, 2012, 2013, 2014, 2015, 2016, 2017, 2018, 2019, 2021, 2022, 2023, 2024, 2025, 2026] },
    { id: 'lca-childcare-community-care', questions: 10, years: [2010, 2011, 2012, 2013, 2014, 2015, 2016, 2017, 2018, 2019, 2021, 2022, 2023, 2024, 2025, 2026] },
  ])('covers both choices in every $id section with the printed part totals', async ({ id, questions, years }) => {
    expect(isShownDeck(id)).toBe(true);
    const cards = await loadCards(id, 'common');
    expect([...new Set(cards.map(card => card.year))].sort()).toEqual(years);
    for (const year of years) {
      const review = JSON.parse(readFileSync(`scripts/markbank/lca/${id}/${year}.json`, 'utf8')) as {
        pagesByQuestion: number[][];
        marksByQuestion?: number[][];
      };
      const marks = id === 'lca-hair-and-beauty' && year >= 2023
        ? Array.from({ length: questions }, () => [12, 12, 12, 12, 12]) : review.marksByQuestion!;
      expect(marks).toHaveLength(questions);
      expect(review.pagesByQuestion).toHaveLength(questions);
      const sitting = cards.filter(card => card.year === year);
      expect(sitting.reduce((sum, card) => sum + card.totalMarks, 0)).toBe(questions * 60); // answer four for 240
      for (const card of sitting) {
        if (card.sourceMaterial) {
          expect(card.sourceMaterial.displayInline, card.id).toBe(true);
          expect(card.sourceMaterial.regions?.length, card.id).toBeGreaterThan(0);
        }
      }
      let counted = 0;
      marks.forEach((tariffs, index) => {
        expect(tariffs).toHaveLength(review.pagesByQuestion[index].length);
        expect(tariffs.reduce((sum, tariff) => sum + tariff, 0)).toBe(60);
        tariffs.forEach((tariff, offset) => {
          const ref = `${year} CL Q${index + 1}(${String.fromCharCode(97 + offset)})`;
          const part = sitting.filter(card => card.questionRef.startsWith(ref));
          expect(part.length, ref).toBeGreaterThan(0);
          expect(part.reduce((sum, card) => sum + card.totalMarks, 0), ref).toBe(tariff);
          expect(part.every(card => card.subjectId === id && card.level === 'common'
            && card.topicId === `${id}-${Math.floor(index / 2)}-0`), ref).toBe(true);
          counted += part.length;
        });
      });
      expect(counted).toBe(sitting.length);
    }
  });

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

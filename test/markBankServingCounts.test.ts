import { readFileSync } from 'node:fs';
import { describe, expect, it } from 'vitest';
import { builtDecks, deckSize, HAND_BUILT, isShownDeck, loadAuthoredCards, loadCards } from '../components/MarkBank/deck';
import { askRecord, isCurrentCard, loadAtlasModel } from '../components/PaperTrail/atlasModel';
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
        ['lca-agriculture-horticulture', 'common'],
        ['lca-office-admin-and-customer', 'common'],
        ['lca-hotel-catering-and-tourism', 'common'],
        ['lca-social-education', 'common'],
      ]));
    for (const { subjectId, level } of decks) {
      const cards = await loadCards(subjectId, level);
      expect(deckSize(subjectId, level), `${subjectId}/${level}`).toBe(cards.length);
    }
  }, 180_000); // A cold run imports all decks and their picture maps.

  it('shows the 2010 Hair and Beauty matching key only in the marked copy', async () => {
    const id = 'lca-hair-and-beauty';
    const cards = await loadCards(id, 'common');
    // The paper has no arrows. Only the marked copy should show the connections.
    const eye = cards.find(card => card.id === `${id}-2010-cl-q6-b`);
    expect(eye?.sourceMaterial?.pages).toEqual([12]);
    expect(eye?.figure).toMatchObject({ solution: true, candId: `${id}-2010-cl-q6-b-s13` });
  });

  it.each([
    { ref: '2014 CL Q1(e)', key: '2014-cl-q1-e-p2' },
    { ref: '2021 CL Q1(l)', key: '2021-cl-q1-l-p4' },
    { ref: '2026 CL Q1(h)', key: '2026-cl-q1-h-p3' },
  ])('shows the labelled photo on both Agriculture prompts for $ref before marking', async ({ ref, key }) => {
    const id = 'lca-agriculture-horticulture';
    const cards = await loadCards(id, 'common');
    const parts = cards.filter(card => card.questionRef.startsWith(ref));
    expect(parts).toHaveLength(2);
    for (const card of parts) {
      expect('questionFigure' in card && card.questionFigure).toMatchObject({ candId: `${id}-${key}`, includesPrompt: false });
      expect(card.figure).toBeUndefined();
    }
  });

  it.each([
    { part: '2023-cl-q3-d', page: 9, keyPage: 9 },
    { part: '2024-cl-q6-d', page: 15, keyPage: 16 },
  ])('keeps the Agriculture marking key separate from the paper for $part', async ({ part, page, keyPage }) => {
    const id = 'lca-agriculture-horticulture';
    const cards = await loadCards(id, 'common');
    const card = cards.find(c => c.id === `${id}-${part}`);
    expect(card?.sourceMaterial?.pages).toEqual([page]);
    expect(card?.figure).toMatchObject({ solution: true, candId: `${id}-${part}-s${keyPage}` });
  });

  it('covers the written Social Education options without confusing them with the aural test', async () => {
    const id = 'lca-social-education';
    await loadAtlasModel(id);
    const years = [2018, 2019, 2021, 2022, 2023, 2024, 2025, 2026];
    const cards = await loadCards(id, 'common');
    // Scheme pages are build evidence. The serving deck keeps the citation only.
    const authored = JSON.parse(readFileSync(`scripts/markbank/authored/${id}.json`, 'utf8')) as {
      id: string;
      schemePages: number[];
    }[];
    const schemePages = new Map(authored.map(card => [card.id, card.schemePages]));
    expect(isShownDeck(id)).toBe(true);
    expect([...new Set(cards.map(card => card.year))].sort()).toEqual(years);
    for (const year of years) {
      const review = JSON.parse(readFileSync(`scripts/markbank/lca/${id}/${year}.json`, 'utf8')) as {
        multipleChoicePages: number[];
        writtenQuestions: [number, number[]][][];
        writtenPageTurns?: Record<string, number>;
      };
      const offset = year === 2026 ? -1 : year === 2025 || year === 2024 ? 0 : 1;
      const sitting = cards.filter(card => card.year === year);
      const byRef = new Map(sitting.map(card => [card.questionRef, card]));
      const find = (ref: string) => byRef.get(`${year} CL Section ${ref}`);
      expect(sitting.reduce((sum, card) => sum + card.totalMarks, 0)).toBe(90);
      expect(review.multipleChoicePages).toHaveLength(15);
      for (let q = 1; q <= 15; q++) {
        const card = find(`B Q${q}`);
        expect(card?.totalMarks).toBe(2);
        expect(card?.topicId).toBe(`${id}-1-0`);
        // Paper links 1–10 point to Section A, so the first ten need a prefix.
        expect(card?.section).toBe(q <= 10 ? `QB.${q}` : `Q${q}`);
        expect(card?.sourceMaterial?.displayInline).toBe(true);
        const page = review.multipleChoicePages[q - 1];
        expect(card?.sourceMaterial?.pages).toEqual([page]);
        expect(schemePages.get(card!.id)).toEqual([page + offset]);
      }
      let count = 15;
      expect(review.writtenQuestions).toHaveLength(4);
      review.writtenQuestions.forEach((tasks, index) => {
        expect(tasks).toHaveLength(5);
        let marks = 0;
        tasks.forEach(([page, tariffs], task) => {
          tariffs.forEach((mark, letter) => {
            const suffix = tariffs.length === 1 ? '' : `(${String.fromCharCode(97 + letter)})`;
            const ref = `C${index + 1} Q${task + 1}${suffix}`;
            const card = find(ref);
            expect(card?.section, ref).toBe(`QC.${index + 1}`);
            const key = `C${index + 1}.${task + 1}.${String.fromCharCode(97 + letter)}`;
            const source = review.writtenPageTurns?.[key] ?? page;
            const pages = year === 2024 && key === 'C1.4.c' ? [12, 13] : [source + offset];
            expect(schemePages.get(card!.id), ref).toEqual(pages);
            expect(card?.totalMarks, ref).toBe(mark);
            expect(card?.topicId, ref).toBe(`${id}-2-0`);
            expect(askRecord(card!.id)?.topics, ref).toHaveLength(1);
            expect(isCurrentCard(card!), ref).toBe(index !== 0);
            marks += mark;
            count++;
          });
        });
        expect(marks).toBe(15);
      });
      expect(sitting).toHaveLength(count);
    }
  });

  it.each([
    { id: 'lca-hair-and-beauty', questions: 8, years: [2010, 2011, 2012, 2013, 2014, 2015, 2016, 2017, 2018, 2019, 2021, 2022, 2023, 2024, 2025, 2026] },
    { id: 'lca-childcare-community-care', questions: 10, years: [2010, 2011, 2012, 2013, 2014, 2015, 2016, 2017, 2018, 2019, 2021, 2022, 2023, 2024, 2025, 2026] },
    { id: 'lca-agriculture-horticulture', questions: 7, years: [2010, 2011, 2012, 2013, 2014, 2015, 2016, 2017, 2018, 2019, 2021, 2022, 2023, 2024, 2025, 2026] },
    { id: 'lca-hotel-catering-and-tourism', questions: 8, years: [2010, 2011, 2012, 2013, 2014, 2015, 2016, 2017, 2018, 2019, 2021, 2022, 2023, 2024, 2025, 2026] },
    { id: 'lca-office-admin-and-customer', questions: 8, years: [2010, 2011, 2012, 2013, 2014, 2015, 2016, 2017, 2018, 2019, 2021, 2022, 2023, 2024, 2025, 2026] },
  ])('covers every choice on each $id paper with the printed part totals', async ({ id, questions, years }) => {
    const agriculture = id === 'lca-agriculture-horticulture';
    const perQuestion = id === 'lca-hotel-catering-and-tourism' ? 50 : 60;
    expect(isShownDeck(id)).toBe(true);
    const cards = await loadCards(id, 'common');
    expect([...new Set(cards.map(card => card.year))].sort()).toEqual(years);
    // Q1 mixes modules. Check the content exceptions independently of the three-per-module pattern.
    const shortModules: Record<number, Record<number, number>> = {
      2010: { 0: 2, 1: 1, 2: 0, 3: 3, 4: 2, 5: 5, 6: 1, 7: 4, 8: 0, 9: 0, 10: 0, 11: 0, 12: 0, 13: 0, 14: 5, 15: 2, 16: 1, 17: 3 }, // Fruit, lawns, machinery, livestock, forestry and plant growth.
      2011: { 2: 3, 3: 0, 4: 3, 5: 5, 6: 5, 7: 4, 8: 0, 9: 0, 10: 0, 11: 1, 12: 2, 13: 1, 15: 3, 16: 0, 17: 4 }, // Tree identification, farming, careers, garden structures and pasture.
      2012: { 3: 2, 4: 3, 5: 5, 6: 5, 7: 5, 8: 4, 9: 0, 10: 0, 11: 1, 12: 2, 13: 5, 15: 3, 16: 2, 17: 0 }, // Q1(m) offers produce or flower arranging, both in the third module.
      2013: { 3: 3, 4: 2, 5: 4, 6: 5, 7: 5, 8: 5, 9: 1, 10: 1, 11: 1, 12: 2, 13: 5, 15: 3, 16: 4, 17: 2 }, // Q1(p) covers forestry, Q1(q) grass pollination.
      2014: { 4: 0, 5: 3, 6: 5, 7: 4, 8: 5, 9: 1, 10: 0, 11: 4, 12: 2, 13: 5, 14: 5, 15: 3, 16: 2, 17: 0 }, // Mixed short questions, including propagation, farm safety, trees, grassland and display.
      2015: { 9: 0, 14: 5 }, // Course investigation and animal disease.
      2016: { 2: 5, 3: 0, 8: 4, 14: 1, 17: 4 }, // Housing, plant structure, grain, lawns and slurry.
      2017: { 0: 1, 3: 2, 4: 0, 6: 0, 8: 0 }, // Garden trees, shelf life, bulbs, soil and investigation methods.
      2018: { 15: 4 }, // Slurry spreading and the closed period.
      2021: { 3: 0, 5: 3, 6: 3, 7: 3, 8: 1, 9: 2, 10: 2, 11: 2 }, // Seeds, forestry, shrubs and crops.
      2023: { 3: 0 }, // Growing medium.
    };
    for (const year of years) {
      const review = JSON.parse(readFileSync(`scripts/markbank/lca/${id}/${year}.json`, 'utf8')) as {
        pagesByQuestion: number[][];
        marksByQuestion?: number[][];
        marksByRoman?: (number[] | null)[][];
      };
      const marks = id === 'lca-hair-and-beauty' && year >= 2023
        ? Array.from({ length: questions }, () => [12, 12, 12, 12, 12]) : review.marksByQuestion!;
      expect(marks).toHaveLength(questions);
      if (agriculture && year === 2014) {
        expect(marks.slice(1, 4)).toEqual(Array.from({ length: 3 }, () => [1, 6, 11, 12]));
        expect(marks[6]).toEqual([1, 6, 9, 14]);
      }
      if (agriculture && year === 2015) expect(marks[4]).toEqual([4, 9, 13, 4]);
      if (agriculture && year === 2021) expect(marks[4]).toEqual([3, 6, 11, 10]);
      expect(review.pagesByQuestion).toHaveLength(questions);
      const sitting = cards.filter(card => card.year === year);
      expect(sitting.reduce((sum, card) => sum + card.totalMarks, 0)).toBe(agriculture ? 360 : questions * perQuestion);
      for (const card of sitting) {
        if (card.sourceMaterial) {
          expect(card.sourceMaterial.displayInline, card.id).toBe(true);
          expect(card.sourceMaterial.regions?.length, card.id).toBeGreaterThan(0);
        }
      }
      let counted = 0;
      marks.forEach((tariffs, index) => {
        expect(tariffs).toHaveLength(review.pagesByQuestion[index].length);
        const available = agriculture ? (index === 0 ? 180 : 30) : perQuestion;
        expect(tariffs.reduce((sum, tariff) => sum + tariff, 0)).toBe(available);
        tariffs.forEach((tariff, offset) => {
          const ref = `${year} CL Q${index + 1}(${String.fromCharCode(97 + offset)})`;
          const part = sitting.filter(card => card.questionRef.startsWith(ref));
          expect(part.length, ref).toBeGreaterThan(0);
          expect(part.reduce((sum, card) => sum + card.totalMarks, 0), ref).toBe(tariff);
          if (id === 'lca-office-admin-and-customer') {
            const subparts = review.marksByRoman![index][offset];
            const numerals = ['i', 'ii', 'iii', 'iv', 'v', 'vi', 'vii', 'viii', 'ix', 'x', 'xi', 'xii'];
            const refs = subparts ? subparts.map((_, i) => `${ref}(${numerals[i]})`) : [ref];
            // One printed part can have independently marked responses, each with a practice label.
            const printedRef = (card: (typeof part)[number]) => {
              const suffix = card.practiceFocus && ` — ${card.practiceFocus}`;
              return suffix && card.questionRef.endsWith(suffix)
                ? card.questionRef.slice(0, -suffix.length)
                : card.questionRef;
            };
            expect([...new Set(part.map(printedRef))].sort(), ref).toEqual([...refs].sort());
            refs.forEach((address, i) => {
              const responses = part.filter(c => printedRef(c) === address);
              expect(responses.reduce((sum, c) => sum + c.totalMarks, 0), address).toBe(subparts?.[i] ?? tariff);
            });
          }
          const shortModule = shortModules[year]?.[offset] ?? Math.floor(offset / 3);
          const topic = agriculture
            ? `${id}-1-${index === 0 ? shortModule : index - 1}`
            : `${id}-${Math.floor(index / 2)}-0`;
          // In 2013 Q1(f), grass and vegetable fertilisers are separately marked.
          const cropPart = 'lca-agriculture-horticulture-2013-cl-q1-f-2';
          expect(part.every(card => card.subjectId === id && card.level === 'common'
            && card.topicId === (card.id === cropPart ? `${id}-1-2` : topic)), ref).toBe(true);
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

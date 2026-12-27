/** @license SPDX-License-Identifier: Apache-2.0 */
import { createHash } from 'node:crypto';
import support from '../components/MarkBank/cards/irish/printedSupport.json';
import { readFileSync } from 'node:fs';
import { resolve } from 'node:path';
import { describe, expect, it } from 'vitest';
import { CARDS as HIGHER_DECK } from '../components/MarkBank/cards/irish/higher';
import reviewed2026P1 from '../components/MarkBank/cards/irish/higher-2026-p1-authored.json';
import reviewed2026P2 from '../components/MarkBank/cards/irish/higher-2026-p2-authored.json';
import reviewedOrdinary2026P1 from '../components/MarkBank/cards/irish/ordinary-2026-p1-authored.json';
import reviewedOrdinary2026P2 from '../components/MarkBank/cards/irish/ordinary-2026-p2-authored.json';
import { CARDS as ORDINARY_DECK } from '../components/MarkBank/cards/irish/ordinary';
import authoredJson from '../components/MarkBank/cards/irish/authored.json';
import reviewedHigher2025P1 from '../scripts/markbank/authored/irish-higher-2025-p1-component-review.json';
import reviewedHigher2024P1 from '../scripts/markbank/authored/irish-higher-2024-p1-component-review.json';
import reviewedHigher2023P1 from '../scripts/markbank/authored/irish-higher-2023-p1-component-review.json';
import reviewedHigher2022P1 from '../scripts/markbank/authored/irish-higher-2022-p1-component-review.json';
import reviewedHigher2021P1 from '../scripts/markbank/authored/irish-higher-2021-p1-component-review.json';
import reviewedOrdinary2024P1 from '../scripts/markbank/authored/irish-ordinary-2024-p1-component-review.json';
import reviewedOrdinary2023P1 from '../scripts/markbank/authored/irish-ordinary-2023-p1-component-review.json';
import reviewedOrdinary2022P1 from '../scripts/markbank/authored/irish-ordinary-2022-p1-component-review.json';
import reviewedOrdinary2021P1 from '../scripts/markbank/authored/irish-ordinary-2021-p1-component-review.json';
import reviewedHigher2025P2 from '../components/MarkBank/cards/irish/higher-2025-p2-authored.json';
import reviewedHigher2023P2 from '../components/MarkBank/cards/irish/higher-2023-p2-authored.json';
import reviewedOrdinary2023P2 from '../components/MarkBank/cards/irish/ordinary-2023-p2-authored.json';
import reviewedOrdinary2022P2 from '../components/MarkBank/cards/irish/ordinary-2022-p2-authored.json';
import reviewedHigher2022P2 from '../components/MarkBank/cards/irish/higher-2022-p2-authored.json';
import reviewedHigher2021P2 from '../components/MarkBank/cards/irish/higher-2021-p2-authored.json';
import reviewedOrdinary2021P2 from '../components/MarkBank/cards/irish/ordinary-2021-p2-authored.json';
import reviewedHigher2020P1 from '../components/MarkBank/cards/irish/higher-2020-p1-authored.json';
import reviewedHigher2020P2 from '../components/MarkBank/cards/irish/higher-2020-p2-authored.json';
import reviewedOrdinary2020P1 from '../components/MarkBank/cards/irish/ordinary-2020-p1-authored.json';
import reviewedOrdinary2020P2 from '../components/MarkBank/cards/irish/ordinary-2020-p2-authored.json';
import reviewedOrdinary2025P1 from '../scripts/markbank/authored/irish-ordinary-2025-p1-component-review.json';
import reviewedOrdinary2025P2 from '../components/MarkBank/cards/irish/ordinary-2025-p2-authored.json';
import reviewedOrdinary2024P2 from '../components/MarkBank/cards/irish/ordinary-2024-p2-authored.json';
import reviewedHigher2019P1 from '../components/MarkBank/cards/irish/higher-2019-p1-authored.json';
import reviewedHigher2019P2 from '../components/MarkBank/cards/irish/higher-2019-p2-authored.json';
import reviewedOrdinary2019P1 from '../components/MarkBank/cards/irish/ordinary-2019-p1-authored.json';
import reviewedOrdinary2019P2 from '../components/MarkBank/cards/irish/ordinary-2019-p2-authored.json';
import reviewedHigher2018P1 from '../components/MarkBank/cards/irish/higher-2018-p1-authored.json';
import reviewedHigher2018P2 from '../components/MarkBank/cards/irish/higher-2018-p2-authored.json';
import reviewedOrdinary2018P1 from '../components/MarkBank/cards/irish/ordinary-2018-p1-authored.json';
import reviewedOrdinary2018P2 from '../components/MarkBank/cards/irish/ordinary-2018-p2-authored.json';
import reviewedHigher2017P1 from '../components/MarkBank/cards/irish/higher-2017-p1-authored.json';
import reviewedHigher2017P2 from '../components/MarkBank/cards/irish/higher-2017-p2-authored.json';
import reviewedOrdinary2017P1 from '../components/MarkBank/cards/irish/ordinary-2017-p1-authored.json';
import reviewedOrdinary2017P2 from '../components/MarkBank/cards/irish/ordinary-2017-p2-authored.json';
import reviewedHigher2016P1 from '../components/MarkBank/cards/irish/higher-2016-p1-authored.json';
import reviewedHigher2016P2 from '../components/MarkBank/cards/irish/higher-2016-p2-authored.json';
import reviewedOrdinary2016P1 from '../components/MarkBank/cards/irish/ordinary-2016-p1-authored.json';
import reviewedOrdinary2016P2 from '../components/MarkBank/cards/irish/ordinary-2016-p2-authored.json';
import reviewedHigher2015P1 from '../components/MarkBank/cards/irish/higher-2015-p1-authored.json';
import reviewedHigher2015P2 from '../components/MarkBank/cards/irish/higher-2015-p2-authored.json';
import reviewedOrdinary2015P1 from '../components/MarkBank/cards/irish/ordinary-2015-p1-authored.json';
import reviewedOrdinary2015P2 from '../components/MarkBank/cards/irish/ordinary-2015-p2-authored.json';
import reviewedHigher2014P1 from '../components/MarkBank/cards/irish/higher-2014-p1-authored.json';
import reviewedHigher2014P2 from '../components/MarkBank/cards/irish/higher-2014-p2-authored.json';
import reviewedOrdinary2014P1 from '../components/MarkBank/cards/irish/ordinary-2014-p1-authored.json';
import reviewedOrdinary2014P2 from '../components/MarkBank/cards/irish/ordinary-2014-p2-authored.json';
import reviewedHigher2013P1 from '../components/MarkBank/cards/irish/higher-2013-p1-authored.json';
import reviewedHigher2013P2 from '../components/MarkBank/cards/irish/higher-2013-p2-authored.json';
import reviewedOrdinary2013P1 from '../components/MarkBank/cards/irish/ordinary-2013-p1-authored.json';
import reviewedOrdinary2013P2 from '../components/MarkBank/cards/irish/ordinary-2013-p2-authored.json';
import reviewedHigher2012P1 from '../components/MarkBank/cards/irish/higher-2012-p1-authored.json';
import reviewedHigher2012P2 from '../components/MarkBank/cards/irish/higher-2012-p2-authored.json';
import reviewedOrdinary2012P1 from '../components/MarkBank/cards/irish/ordinary-2012-p1-authored.json';
import reviewedOrdinary2012P2 from '../components/MarkBank/cards/irish/ordinary-2012-p2-authored.json';
import reviewedOrdinary2011Aural from '../components/MarkBank/cards/irish/ordinary-2011-aural-authored.json';
import reviewedOrdinary2011P1 from '../components/MarkBank/cards/irish/ordinary-2011-p1-authored.json';
import reviewedOrdinary2011P2 from '../components/MarkBank/cards/irish/ordinary-2011-p2-authored.json';
import reviewedHigher2011Aural from '../components/MarkBank/cards/irish/higher-2011-aural-authored.json';
import reviewedHigher2011P1 from '../components/MarkBank/cards/irish/higher-2011-p1-authored.json';
import reviewedHigher2011P2 from '../components/MarkBank/cards/irish/higher-2011-p2-authored.json';
import reviewedOrdinary2010Aural from '../components/MarkBank/cards/irish/ordinary-2010-aural-authored.json';
import reviewedOrdinary2010P1 from '../components/MarkBank/cards/irish/ordinary-2010-p1-authored.json';
import reviewedOrdinary2010P2 from '../components/MarkBank/cards/irish/ordinary-2010-p2-authored.json';
import reviewedHigher2010Aural from '../components/MarkBank/cards/irish/higher-2010-aural-authored.json';
import reviewedHigher2010P1 from '../components/MarkBank/cards/irish/higher-2010-p1-authored.json';
import reviewedHigher2010P2 from '../components/MarkBank/cards/irish/higher-2010-p2-authored.json';
import {
  irishMarks,
  irishScoreId,
  listeningQuestionGroups,
  suggestRubricGrade,
} from '../components/MarkBank/SessionScreen';
import { sessionExerciseCount } from '../components/MarkBank/sessionPlanning';
import { irishRowScoreId } from '../components/MarkBank/irishScoring';
import { irishFullScores } from './fixtures/irishScores';
import {
  isRubricCard,
  tariffReconciles,
  type CardAudioMaterial,
  type CardSourceMaterial,
  type IrishRubric,
  type SecRubricCard,
} from '../types/markBank';

interface CensusAsk {
  id: string;
  year: number;
  level: 'hl' | 'ol';
  paper: 1 | 2;
  questionRef: string;
  status: 'authored' | 'queued';
}

interface IrishCensus {
  paperCount: number;
  cardUnitCount: number;
  authoredCount: number;
  queuedCount: number;
  papers: Array<{
    year: number;
    level: 'hl' | 'ol';
    paper: 1 | 2;
    cardUnits: number;
    authored: number;
    queued: number;
  }>;
  asks: CensusAsk[];
}

interface AuthoredCard {
  id: string;
  year: number;
  level: 'higher' | 'ordinary';
  paper: 1 | 2;
  section: '1' | '2';
  questionRef: string;
  questionText: string;
  totalMarks: number;
  topicId: string;
  paperFileid: string;
  paperPage: number;
  paperTraceScore: number;
  schemePage: number;
  schemeTraceScore: number;
  criteria: IrishRubric['criteria'];
  sourceMaterial?: CardSourceMaterial;
  audioMaterial?: CardAudioMaterial;
}

interface IrishManifest {
  cardCount: number;
  cards: AuthoredCard[];
}

const census = JSON.parse(readFileSync(resolve(
  __dirname, '../scripts/markbank/authored/irish-census.json'), 'utf8')) as IrishCensus;
const manifest = authoredJson as unknown as IrishManifest;
// These pins cover the legacy census output. Paper-reviewed components ship
// beside it and carry their own regression files (2026 Higher and Ordinary Papers 1 and 2).
const REVIEWED_IDS = new Set([...reviewed2026P1.cards, ...reviewed2026P2.cards, ...reviewedOrdinary2026P1.cards, ...reviewedOrdinary2026P2.cards, ...reviewedHigher2025P2.cards, ...reviewedOrdinary2025P2.cards, ...reviewedOrdinary2024P2.cards, ...reviewedHigher2023P2.cards, ...reviewedOrdinary2023P2.cards, ...reviewedOrdinary2022P2.cards, ...reviewedHigher2022P2.cards, ...reviewedHigher2021P2.cards, ...reviewedOrdinary2021P2.cards, ...reviewedHigher2020P1.cards, ...reviewedHigher2020P2.cards, ...reviewedOrdinary2020P1.cards, ...reviewedOrdinary2020P2.cards, ...reviewedHigher2019P1.cards, ...reviewedHigher2019P2.cards, ...reviewedOrdinary2019P1.cards, ...reviewedOrdinary2019P2.cards, ...reviewedHigher2018P1.cards, ...reviewedHigher2018P2.cards, ...reviewedOrdinary2018P1.cards, ...reviewedOrdinary2018P2.cards, ...reviewedHigher2017P1.cards, ...reviewedHigher2017P2.cards, ...reviewedOrdinary2017P1.cards, ...reviewedOrdinary2017P2.cards, ...reviewedHigher2016P1.cards, ...reviewedHigher2016P2.cards, ...reviewedOrdinary2016P1.cards, ...reviewedOrdinary2016P2.cards, ...reviewedHigher2015P1.cards, ...reviewedHigher2015P2.cards, ...reviewedOrdinary2015P1.cards, ...reviewedOrdinary2015P2.cards, ...reviewedHigher2014P1.cards, ...reviewedHigher2014P2.cards, ...reviewedOrdinary2014P1.cards, ...reviewedOrdinary2014P2.cards, ...reviewedHigher2013P1.cards, ...reviewedHigher2013P2.cards, ...reviewedOrdinary2013P1.cards, ...reviewedOrdinary2013P2.cards, ...reviewedHigher2012P1.cards, ...reviewedHigher2012P2.cards, ...reviewedOrdinary2012P1.cards, ...reviewedOrdinary2012P2.cards, ...reviewedOrdinary2011Aural.cards, ...reviewedOrdinary2011P1.cards, ...reviewedOrdinary2011P2.cards, ...reviewedHigher2011Aural.cards, ...reviewedHigher2011P1.cards, ...reviewedHigher2011P2.cards, ...reviewedOrdinary2010Aural.cards, ...reviewedOrdinary2010P1.cards, ...reviewedOrdinary2010P2.cards, ...reviewedHigher2010Aural.cards, ...reviewedHigher2010P1.cards, ...reviewedHigher2010P2.cards].map(card => card.id));
// The deferred sittings' cards (irish_deferred.py) are their own deck component, pinned in markBankIrishDeferred.test.ts.
const DEFERRED_CARD = /^irish-\d{4}-(?:hl|ol)-deferred-/;
const DEFERRED_COUNT = [...HIGHER_DECK, ...ORDINARY_DECK].filter(card => DEFERRED_CARD.test(card.id)).length;
const HIGHER = HIGHER_DECK.filter(card => !REVIEWED_IDS.has(card.id) && !DEFERRED_CARD.test(card.id));
// Reviewed legacy components keep their cards here, corrected in place (IDs unchanged).
// 2025, 2024, 2023, 2022 and 2021 HL Paper 1 and 2025/2024 OL Paper 1 also attached each retained card's printed page; 2025 OL Paper 2
// attached the printed question page to its six prose options and three optional poems.
const SOURCED_BY_REVIEW = new Set<string>([...reviewedHigher2025P1.cardIds, ...reviewedHigher2024P1.cardIds, ...reviewedHigher2023P1.cardIds, ...reviewedHigher2022P1.cardIds, ...reviewedHigher2021P1.cardIds, ...reviewedOrdinary2025P1.cardIds, ...reviewedOrdinary2024P1.cardIds, ...reviewedOrdinary2023P1.cardIds, ...reviewedOrdinary2022P1.cardIds, ...reviewedOrdinary2021P1.cardIds,
  ...[...reviewedOrdinary2025P2.review.legacyCardIds, ...reviewedOrdinary2024P2.review.legacyCardIds, ...reviewedOrdinary2023P2.review.legacyCardIds, ...reviewedOrdinary2022P2.review.legacyCardIds, ...reviewedOrdinary2021P2.review.legacyCardIds].filter(id => /-(prose-2[ab]|poetry-3b)-/.test(id))]);
// Retained listening segments and whole reading questions now mark each printed part separately.
const REVIEWED_MULTI = new Set<string>([...reviewedHigher2025P1.listeningSegmentCardIds, ...reviewedHigher2024P1.listeningSegmentCardIds, ...reviewedHigher2023P1.listeningSegmentCardIds, ...reviewedHigher2022P1.listeningSegmentCardIds, ...reviewedHigher2021P1.listeningSegmentCardIds, ...reviewedHigher2025P2.review.readingWholeCardIds, ...reviewedHigher2023P2.review.readingWholeCardIds, ...reviewedHigher2022P2.review.readingWholeCardIds, ...reviewedHigher2021P2.review.readingWholeCardIds,
  ...reviewedOrdinary2025P1.listeningSegmentCardIds, ...reviewedOrdinary2024P1.listeningSegmentCardIds, ...reviewedOrdinary2023P1.listeningSegmentCardIds, ...reviewedOrdinary2022P1.listeningSegmentCardIds, ...reviewedOrdinary2021P1.listeningSegmentCardIds, ...reviewedOrdinary2025P2.review.readingWholeCardIds, ...reviewedOrdinary2024P2.review.readingWholeCardIds, ...reviewedOrdinary2023P2.review.readingWholeCardIds, ...reviewedOrdinary2022P2.review.readingWholeCardIds, ...reviewedOrdinary2021P2.review.readingWholeCardIds]);
// Reviewed Ordinary compositions use the full 0–40 scale: the printed short-attempt columns include odd values.
const FULL_SCALE_COMPOSITION = new Set<string>([...reviewedOrdinary2025P1.compositionRouteCardIds, ...reviewedOrdinary2024P1.compositionRouteCardIds, ...reviewedOrdinary2023P1.compositionRouteCardIds, ...reviewedOrdinary2022P1.compositionRouteCardIds, ...reviewedOrdinary2021P1.compositionRouteCardIds]);
const ORDINARY = ORDINARY_DECK.filter(card => !REVIEWED_IDS.has(card.id) && !DEFERRED_CARD.test(card.id));
const ALL: SecRubricCard[] = [...HIGHER, ...ORDINARY];
const byId = new Map(ALL.map(card => [card.id, card]));

const irishRubric = (card: SecRubricCard): IrishRubric => {
  if (card.rubric.system !== 'irish') throw new Error(`${card.id} is not an Irish rubric`);
  return card.rubric;
};

const family = (card: { id: string }) => {
  if (card.id.includes('-listening-')) return 'listening';
  if (card.id.includes('-composition-')) return 'composition';
  if (card.id.includes('-reading-')) return 'reading';
  return 'literature';
};

describe('Irish legacy generated-card ledger (not a completeness audit)', () => {
  // 451 until 2026-10-12, when the 2022 and 2024 Higher optional-drama routes were withdrawn:
  // the optional film or play is one card (one grid, one Atlas heading). 449 until 2026-11-04,
  // when the three 2022 Higher 3B(a) device routes were withdrawn the same way (decision 4).
  it('accounts for the generated cards on twenty recent written papers', () => {
    expect(census.paperCount).toBe(20);
    expect(census.cardUnitCount).toBe(446);
    expect(census.authoredCount).toBe(446);
    expect(census.queuedCount).toBe(0);
    expect(census.asks).toHaveLength(446);
    expect(new Set(census.asks.map(ask => ask.id)).size).toBe(446);
    expect(census.papers.every(paper =>
      paper.cardUnits === paper.authored + paper.queued)).toBe(true);
  });

  it('pins the legacy output count for each paper while the independent audit proceeds', () => {
    const expected = new Map([
      ['hl-1', 17], ['hl-2', 26], ['ol-1', 15], ['ol-2', 22],
    ]);
    for (const year of [2021, 2022, 2023, 2024, 2025]) {
      for (const [key, count] of expected) {
        const [level, paper] = key.split('-');
        expect(census.asks.filter(ask => ask.year === year
          && ask.level === level && ask.paper === Number(paper)), `${year} ${key}`)
          .toHaveLength(count + (key === 'hl-2' ? year === 2022 ? 1 : year === 2024 ? 45 : 0 : 0));
      }
    }
  });

  it('maps the census and generated manifest one-to-one to the live decks', () => {
    expect(HIGHER).toHaveLength(261);
    expect(HIGHER_DECK.length + ORDINARY_DECK.length).toBe(446 + REVIEWED_IDS.size + DEFERRED_COUNT);
    expect(ORDINARY).toHaveLength(185);
    expect(ALL).toHaveLength(446);
    expect(manifest.cardCount).toBe(446);
    expect(new Set(ALL.map(card => card.id)).size).toBe(446);
    expect(ALL.map(card => card.id).sort()).toEqual(census.asks.map(ask => ask.id).sort());
    expect(manifest.cards.map(card => card.id).sort())
      .toEqual(census.asks.map(ask => ask.id).sort());
  });
});
describe('Irish prompt, paper and source integrity', () => {
  it('preserves every generated prompt and its paper/scheme trace', () => {
    const furniture = /Scrúdú na hArdteistiméireachta|Leathanach Bán|Níl (?:aon )?ábhar scrúdaithe|Cuid II\s+An Cheapadóireacht|(?:2A|2B|3A|3B)\s*[–—-]\s*(?:PRÓS|FILÍOCHT)/i;
    for (const authored of manifest.cards) {
      const runtime = byId.get(authored.id);
      expect(runtime, authored.id).toBeDefined();
      expect(runtime?.questionText, authored.id).toBe(authored.questionText);
      expect(runtime?.questionRef, authored.id).toBe(authored.questionRef);
      expect(runtime?.totalMarks, authored.id).toBe(authored.totalMarks);
      expect(runtime?.topicId, authored.id).toBe(authored.topicId);
      expect(runtime?.paperFileid, authored.id).toBe(authored.paperFileid);
      expect(runtime?.section, authored.id).toBe(authored.section);
      expect(runtime?.schemeCitation, authored.id)
        .toContain(`p.${authored.schemePage}`);
      expect(authored.paperPage, authored.id).toBeGreaterThan(0);
      expect(authored.paperTraceScore, authored.id).toBeGreaterThan(0);
      expect(authored.schemePage, authored.id).toBeGreaterThan(0);
      expect(authored.schemeTraceScore, authored.id).toBeGreaterThan(0);
      expect(authored.questionText.length, authored.id).toBeGreaterThanOrEqual(40);
      expect(authored.questionText, authored.id).not.toMatch(furniture);
      if (family(authored) === 'reading') {
        expect(authored.questionText.length, authored.id).toBeLessThan(900);
      }
    }
  });

  it('resolves every card to the real Paper Trail question paper', async () => {
    const { resolvePaperFileid } = await import('../scripts/markbank/paperIndex.mjs');
    const bad = ALL.filter(card => card.paperFileid !== resolvePaperFileid(
      card.subjectId, card.year, card.level, card.section));
    expect(bad.map(card => `${card.id}: ${card.paperFileid}`)).toEqual([]);
    expect(byId.get('irish-2022-ol-p1-listening-a-f1')?.paperFileid)
      .toBe('LC001GLP000IV');
  });

  it('attaches every required reading passage and printed poem as real PDF pages', () => {
    const sourced = ALL.filter(card => card.sourceMaterial);
    expect(sourced).toHaveLength(184 + SOURCED_BY_REVIEW.size);
    expect(sourced.filter(card => family(card) === 'reading')).toHaveLength(154);
    expect(sourced.filter(card => card.id.includes('-poetry-3a-'))).toHaveLength(25);
    expect(sourced.filter(card => card.id.includes('-literature-4-'))).toHaveLength(5);

    for (const card of sourced) {
      const source = card.sourceMaterial!;
      expect(source.kind, card.id).toBe('source-text');
      expect(source.title.trim().length, card.id).toBeGreaterThan(2);
      expect(source.pages.length, card.id).toBeGreaterThan(0);
      expect(source.pages, card.id).toEqual([...source.pages].sort((a, b) => a - b));
      expect(new Set(source.pages).size, card.id).toBe(source.pages.length);
      expect(source.presentationNote, card.id).toContain('official examination paper');
    }

    const additional = sourced.filter(card => card.id.includes('-literature-4-'));
    expect(additional.map(card => card.sourceMaterial?.title)).toEqual([
      'Éiceolaí', 'Caoineadh Airt Uí Laoghaire', 'A Chlann', 'Fill Arís',
      'Caoineadh Airt Uí Laoghaire',
    ]);
    expect(additional.map(card => card.sourceMaterial?.pages)).toEqual([
      [13], [14, 15], [13], [13], [13, 14],
    ]);
  });

  it('keeps every Ordinary prescribed-poetry choice whole and on its own page', () => {
    const ordinaryPoetry = ORDINARY.filter(card => card.id.includes('-poetry-3a-'));
    expect(ordinaryPoetry).toHaveLength(15);
    for (const card of ordinaryPoetry) {
      // Reviewed choices print each sub-question on its own line.
      expect(card.questionText, card.id).toMatch(/\(i\)[\s\S]*\(ii\)[\s\S]*\(iii\)/);
      expect(card.sourceMaterial?.title, card.id).not.toBe('Dán Ainmnithe');
      expect(card.sourceMaterial?.pages, card.id).toHaveLength(1);
    }

    const repairedChoices = [
      ['irish-2022-ol-p2-poetry-3a-a', 'An tEarrach Thiar', 11],
      ['irish-2022-ol-p2-poetry-3a-b', 'Colscaradh', 12],
      ['irish-2022-ol-p2-poetry-3a-c', 'An Spailpín Fánach', 13],
      ['irish-2024-ol-p2-poetry-3a-a', 'Colscaradh', 10],
      ['irish-2024-ol-p2-poetry-3a-b', 'An Spailpín Fánach', 11],
      ['irish-2024-ol-p2-poetry-3a-c', 'Géibheann', 12],
      // Reviewed 2026-10-12: the title as printed on paper page 10.
      ['irish-2025-ol-p2-poetry-3a-a', 'Mo ghrá-sa (idir lúibíní)', 10],
      ['irish-2025-ol-p2-poetry-3a-b', 'An tEarrach Thiar', 11],
      ['irish-2025-ol-p2-poetry-3a-c', 'Colscaradh', 12],
    ] as const;
    for (const [id, title, page] of repairedChoices) {
      const card = byId.get(id);
      expect(card?.sourceMaterial?.title, id).toBe(title);
      expect(card?.sourceMaterial?.pages, id).toEqual([page]);
      expect(card?.totalMarks, id).toBe(25);
    }
  });

  it('retains printed part labels and removes continuation furniture', () => {
    const hurlamaboc = byId.get('irish-2021-ol-p2-prose-2a-a');
    expect(hurlamaboc?.questionText).toMatch(/\(i\)[\s\S]*\(ii\)[\s\S]*\(iii\)[\s\S]*\(iv\)[\s\S]*\(v\)/);

    const furniture = ALL.filter(card =>
      /Cuid\s+[ABC]\s+ar\s+leanúint|Freagair\s+do\s+rogha\s+ceann\s+amháin\s+as\s*$/i
        .test(card.questionText));
    expect(furniture.map(card => card.id)).toEqual([]);
  });

  it('retains all compulsory Q4F parts and their published allocations, including cross-page scheme guidance', () => {
    const reviewed = [
      // 2021 since its paper review: 4F's answers span PDF 46-48; its Gaeilge table is the section's (PDF 30).
      [2021, [19, 7, 9], [46, 48], 'Cén t-atmaisféar'],
      [2022, [19, 8, 8], [48, 50], 'Cén mheadaracht'],
      [2023, [19, 7, 9], [47, 49], 'Chloífinn fuath is díoltas'],
      [2024, [19, 7, 9], [47, 50], 'Sin é do dhoras'],
      [2025, [17, 9, 9], [45, 47], 'Scríobh síos tréith amháin'],
    ] as const;
    for (const [year, knowledge, pages, essentialText] of reviewed) {
      const card = byId.get(`irish-${year}-hl-p2-literature-4-f`)!;
      expect(card.questionText).toMatch(/\(i\).*\(ii\).*\(iii\)/);
      expect(card.questionText).toContain(essentialText);
      expect(card.questionText.match(/\(\d+ mh?arc\)/g)).toEqual([
        '(20 marc)', '(10 marc)', '(10 marc)',
      ]);
      expect(card.totalMarks).toBe(40);
      expect(irishRubric(card).criteria.map(c => [c.id, c.maxMarks])).toEqual([
        ['eolas-i', knowledge[0]], ['eolas-ii', knowledge[1]],
        ['eolas-iii', knowledge[2]], ['gaeilge', 5],
      ]);
      expect(card.schemeCitation).toContain(`p.${pages[0]}–${pages[1]}`);
      expect(card.sourceMaterial?.pages.length).toBeGreaterThan(0);
      // Each part's rows claimed at their top: the 40 the card is worth (test/fixtures/irishScores.ts).
      expect(irishMarks(card, irishFullScores(card))).toBe(40);
    }
  });

  it('puts the official listening recording on every listening card and nowhere else', () => {
    const listening = ALL.filter(card => family(card) === 'listening');
    expect(listening).toHaveLength(70);
    expect(listening.every(card => card.audioMaterial)).toBe(true);
    expect(ALL.filter(card => family(card) !== 'listening' && card.audioMaterial))
      .toEqual([]);

    for (const card of listening) {
      const audio = card.audioMaterial!;
      expect(audio.kind, card.id).toBe('source-audio');
      expect(audio.secFileid, card.id).toBe('LC001ZLP017IV.mp3');
      expect(audio.canonicalUrl, card.id).toBe(
        `https://www.examinations.ie/archive/exampapers/${card.year}/LC001ZLP017IV.mp3`);
      // Official SEC file only; the former mirrors were verified identical
      // (irish-listening-audio-verification.json) and are no longer used.
      expect(audio.playbackUrl, card.id).toBe(audio.canonicalUrl);
      expect(audio.attribution, card.id).toBe('© State Examinations Commission.');
    }
    const grid = byId.get('irish-2021-ol-p1-listening-a-f1')!;
    expect(irishRubric(grid).criteria.flatMap(criterion => criterion.guidance).join(' ')).toContain('oifig@gaeilge.ie');
  });

  it('keeps every prompt for an audio extract together with that recording', () => {
    const listening = ALL.filter(card => family(card) === 'listening');
    const groups = listening.map(card => ({
      id: card.id,
      groups: listeningQuestionGroups(card.questionText),
    }));

    expect(groups.every(card => card.groups.length > 0)).toBe(true);
    const malformed = groups.filter(card => !card.groups.every(group =>
      group.prompts.length > 0
      && group.prompts.every(prompt => Boolean(prompt.label && prompt.text))));
    expect(malformed.map(card => card.id)).toEqual([]);

    // These are 218 prompts backed by 70 separately scored card ids, but shown
    // inside only 30 listening exercises. The recording and the question sheet
    // must not restart merely because the SEC scheme has another scoring block.
    expect(groups.reduce((total, card) => total + card.groups.reduce(
      (subtotal, group) => subtotal + group.prompts.length, 0), 0)).toBe(218);
    expect(sessionExerciseCount(listening)).toBe(30);

    const grid = groups.find(card => card.id === 'irish-2021-ol-p1-listening-a-f1')!;
    expect(grid.groups[0].instruction).toMatch(/Líon isteach an t-eolas/i);
    expect(grid.groups[0].prompts).toHaveLength(4);

    const conversation = groups.find(card => card.id === 'irish-2025-ol-p1-listening-b-c1')!;
    expect(conversation.groups.map(group => group.label)).toEqual([
      'An Chéad Mhír', 'An Dara Mír',
    ]);
    expect(conversation.groups.flatMap(group => group.prompts)).toHaveLength(4);
  });
});

describe('Irish marking grammar', () => {
  it('uses only Irish rubric cards and reconciles every published total', () => {
    expect(ALL.every(isRubricCard)).toBe(true);
    expect(ALL.every(card => card.rubric.system === 'irish')).toBe(true);
    expect(ALL.every(card => !('rows' in card))).toBe(true);
    expect(ALL.filter(card => !tariffReconciles(card)).map(card => card.id)).toEqual([]);
  });

  it('keeps exact answers distinct from indicative and quality guidance', () => {
    // Older cards retain their published legacy rubric shapes. Reviewed reading
    // parts/parents are checked separately at their actual scheme boundaries.
    const exact = ALL.filter(card => ['listening', 'reading'].includes(family(card))
      && !(card.year === 2024 && card.level === 'higher' && family(card) === 'reading')
      && !REVIEWED_MULTI.has(card.id));
    const reviewedReading = ALL.filter(card => card.year === 2024 && card.level === 'higher' && family(card) === 'reading');
    expect(reviewedReading).toHaveLength(56);
    expect(reviewedReading.every(card => irishRubric(card).criteria.every(c => c.guidance.length > 0))).toBe(true);
    expect(exact).toHaveLength(168 - REVIEWED_MULTI.size);
    // Reviewed listening segments and whole reading questions mark each printed part as its own exact criterion.
    for (const card of ALL.filter(entry => REVIEWED_MULTI.has(entry.id))) {
      const criteria = irishRubric(card).criteria;
      expect(criteria.length, card.id).toBeGreaterThan(1);
      expect(criteria.reduce((sum, c) => sum + c.maxMarks, 0), card.id).toBe(card.totalMarks);
      for (const criterion of criteria) {
        expect(criterion.guidanceKind, card.id).toBe('exact');
        expect(criterion.guidance.join(' '), card.id)
          .not.toMatch(/Siombailí Anótála|Stíl chuí scríbhneoireachta|An Cumas Gaeilge \((?:40|80) marc|Roinn ar an bpáipéar/i);
      }
    }
    for (const card of exact) {
      const criteria = irishRubric(card).criteria;
      expect(criteria).toHaveLength(1);
      expect(criteria[0].guidanceKind, card.id).toBe('exact');
      expect(criteria[0].guidance.length, card.id).toBeGreaterThan(0);
      expect(criteria[0].guidance.join(' '), card.id)
        .not.toMatch(/Siombailí Anótála|Stíl chuí scríbhneoireachta|An Cumas Gaeilge \((?:40|80) marc/i);
    }

    const literature = ALL.filter(card => family(card) === 'literature');
    expect(literature).toHaveLength(132);
    expect(literature.every(card => irishRubric(card).criteria[0].guidanceKind === 'indicative'))
      .toBe(true);
    expect(literature.every(card =>
      /indicative(?: rather than exhaustive|;)/.test(irishRubric(card).markingGuideNote)))
      .toBe(true);
  });

  it('models Higher and Ordinary composition exactly as published', () => {
    const higher = HIGHER.filter(card => family(card) === 'composition');
    const ordinary = ORDINARY.filter(card => family(card) === 'composition');
    expect(higher).toHaveLength(45);
    expect(ordinary).toHaveLength(45);
    for (const card of higher) {
      expect(irishRubric(card).criteria.map(criterion =>
        [criterion.id, criterion.maxMarks])).toEqual([
        ['stil', 5], ['abhar', 15], ['gaeilge', 80],
      ]);
    }
    for (const card of ordinary) {
      const criteria = irishRubric(card).criteria;
      expect(criteria.map(criterion => [criterion.id, criterion.maxMarks])).toEqual([
        ['tasc', 2], ['abhar', 8], ['gaeilge', 40],
      ]);
      expect(criteria[2].permittedMarks).toEqual(FULL_SCALE_COMPOSITION.has(card.id)
        ? Array.from({ length: 41 }, (_, mark) => mark)
        : [0, 2, 4, 6, 8, 10, 12, 14, 16, 18, 20, 22, 24, 26, 28, 30, 32, 34, 36, 38, 40]);
    }
  });

  it('awards Higher literature language marks but subtracts the Ordinary penalty', () => {
    const higher = HIGHER.filter(card => family(card) === 'literature');
    const ordinary = ORDINARY.filter(card => family(card) === 'literature');
    expect(higher).toHaveLength(72);
    expect(ordinary).toHaveLength(60);
    expect(higher.every(card => irishRubric(card).criteria.at(-1)?.kind === 'award'))
      .toBe(true);
    expect(ordinary.every(card => {
      const deduction = irishRubric(card).criteria.at(-1);
      return deduction?.id === 'gaeilge-deduction'
        && deduction.kind === 'deduction' && deduction.maxMarks === 4;
    })).toBe(true);

    const ordinaryCard = ordinary[0];
    // The Eolas tariff is rows now (cards/irish/tariffs.ts): full marks is every row at its top. A reviewed card
    // (2021 Ordinary 2A(a) Hurlamaboc since its paper review) marks each printed sub-question as its own criterion.
    const awards = irishRubric(ordinaryCard).criteria.filter(criterion => criterion.kind === 'award');
    const fullEolas = Object.fromEntries(awards.flatMap(criterion => criterion.allocation
      ? criterion.allocation.parts.flatMap(part => part.rows.map(row => [irishRowScoreId(criterion.id, part.id, row.id), row.steps ? row.steps[row.steps.length - 1] : 1]))
      : [[irishScoreId(criterion.id), criterion.maxMarks]]));
    expect(awards.reduce((sum, criterion) => sum + criterion.maxMarks, 0)).toBe(25);
    expect(irishMarks(ordinaryCard, { ...fullEolas, [irishScoreId('gaeilge-deduction')]: 4 })).toBe(21);
    expect(suggestRubricGrade(ordinaryCard, { ...fullEolas, [irishScoreId('gaeilge-deduction')]: 4 })).toBe('got');
    expect(irishMarks(ordinaryCard, {
      ...Object.fromEntries(awards.map(criterion => [irishScoreId(criterion.id), 0])),
      [irishScoreId('gaeilge-deduction')]: 4,
    })).toBe(0);
  });
});

describe('printed Irish support in the marking panel', () => {
  const decks = new Map([...HIGHER_DECK, ...ORDINARY_DECK].map(card => [card.id, irishRubric(card)]));
  const digest = (items: unknown[]) => createHash('sha256').update(JSON.stringify(items)).digest('hex');

  it('keeps the reviewed spans tied to their sources and the correct part', () => {
    const source: unknown[] = [];
    const shown: unknown[] = [];
    for (const id of Object.keys(support).sort()) {
      const byCriterion: Record<string, { part: string }> = support[id as keyof typeof support];
      const rubric = decks.get(id)!;
      for (const criterion of rubric.criteria) {
        const job = byCriterion[criterion.id];
        if (!job) continue;
        const allocation = criterion.allocation!;
        const part = allocation.parts.find(p => p.id === job.part)!;
        source.push([id, criterion.id, criterion.guidance]);
        shown.push([id, criterion.id, part.prompt ?? null, part.rows.map(r => r.text),
          part.samples ?? [], allocation.directions]);
        for (const text of part.samples ?? []) {
          expect(text, id).not.toMatch(/Catagóir|Ní freagraí eiseamláireacha|Fáth Marc as|\bLTA \(50\)|\bLTB \(50\)/);
        }
      }
    }
    expect(Object.keys(support)).toHaveLength(368);
    expect(shown).toHaveLength(445);
    // Compare the literal guidance and its reviewed transcription after allocating marks.
    expect(digest(source)).toBe('e4f15efd433fe4cdef824f42de2a519286c9e6156d6e81039556c6fe1c313628');
    expect(digest(shown)).toBe('68c86d82710fc387023a7a9136083339af1f7abda3d171651990e83d3ff1a944');
  });

  it('keeps examples unpriced and the two best responses open to any of the three headings', () => {
    const caca = decks.get('irish-2026-ol-p2-prose-2a-a-caca-milis-i')!.criteria[0].allocation!;
    expect(caca.parts[0].samples).toHaveLength(5);
    expect(caca.parts[0].samples![0]).toContain('Caithfidh sí dul go dtí an leithreas');
    expect(caca.directions.join(' ')).not.toContain('Caithfidh sí dul go dtí an leithreas');
    const prose = decks.get('irish-2022-hl-deferred-p2-prose-2a-b')!.criteria.slice(0, 2);
    expect(prose.map(c => c.maxMarks)).toEqual([13, 12]);
    for (const criterion of prose) {
      expect(criterion.allocation!.parts[0].prompt).toMatch(/rogha dhá cheann.*\(i\).*\(ii\).*\(iii\)/);
    }
    const opinion = decks.get('irish-2026-hl-p2-reading-b-q6-b')!.criteria[0].allocation!;
    expect(opinion.directions.join(' ')).toContain('Fáth Marc as 5');
    expect(opinion.parts[0].samples?.join(' ')).toContain('Rediscover Fashion');
  });
});

import fs from 'node:fs';
import path from 'node:path';
import { createHash } from 'node:crypto';
import { describe, expect, it } from 'vitest';
import { loadCards } from '../components/MarkBank/deck';
import { browseTopicIdsForQuestion, indexedSitting, questionsForTopics, topicsForPaper } from '../components/PaperTrail/topics';
import { asksForQuestion, hasPreviousTopic, loadAtlasModel, previousTopicParts } from '../components/PaperTrail/atlasModel';
import { examTopicDefinition, examTopicIdsForQuestion } from '../data/examTopics/registry';
import type { SecCard } from '../types/markBank';
import type { PaperLang } from '../types/paperTrail';

interface AtlasReview {
  subjectId: string;
  year: number;
  level: SecCard['level'];
  lang: PaperLang;
  paperKey: string;
  authoringReview: string;
  sourceHashes: Record<string, string>;
  allocationReview?: string;
  expectedRuntimeCards?: number;
  questions: Array<{ n: string; fileid: string; topicIds: string[] }>;
  cards: Array<{ cardId: string; markBankTopicId: string; questionNumber: string; atlasTopicIds: string[] }>;
  unchangedCards?: AtlasReview['cards'];
  sitting?: 'main' | 'deferred';
}
// A review covers ONE sitting. The SEC's deferred sitting of a year is a paper
// of its own, and its cards say so in their citation ("2022 HL Q1(a) —
// Deferred sitting", ids "eng-2022-hl-deferred-..."), so a main-sitting review
// scopes the year's June cards alone and a deferred review its deferred ones.
const DEFERRED_REF = / — Deferred sitting$/;
function cardsInReviewScope(deck: SecCard[], review: AtlasReview) {
  const deferred = review.sitting === 'deferred';
  return deck.filter(c => c.year === review.year && DEFERRED_REF.test(c.questionRef) === deferred);
}
const directory = path.resolve('scripts/markbank/atlas-reviews');
const hasCorpus = fs.existsSync(path.resolve('paper-trail-corpus'));
const reviews: AtlasReview[] = fs.readdirSync(directory).filter(name => name.endsWith('.json'))
  .map(name => JSON.parse(fs.readFileSync(path.join(directory, name), 'utf8')));

// This suite does not mutate the Atlas corpus. Reuse the actual reverse-query
// result for identical subject/topic pairs, while checking every card's exact
// source identity below (including every constituent topic of finite routes).
const topicQuestionCache = new Map<string, ReturnType<typeof questionsForTopics>>();
function reviewedTopicQuestions(subjectId: string, topicId: string) {
  const key = JSON.stringify([subjectId, topicId]);
  let questions = topicQuestionCache.get(key);
  if (!questions) {
    questions = questionsForTopics(subjectId, [topicId]);
    topicQuestionCache.set(key, questions);
  }
  return questions;
}

function verifyCard(card: SecCard, binding: AtlasReview['cards'][number], review: AtlasReview) {
  expect([card.subjectId, card.year, card.level]).toEqual([review.subjectId, review.year, review.level]);
  expect(card.topicId).toBe(binding.markBankTopicId);
  // Preserve the explicitly reviewed cross-specification topic bridge. A broad
  // unit match cannot choose among immunity, hormones and plant responses.
  expect(card.questionRef.match(/\bQ\s*(\d+)/i)?.[1]).toBe(binding.questionNumber);
  const question = review.questions.find(q => q.n === binding.questionNumber);
  expect(question, `Missing source identity for ${card.id}`).toBeDefined();
  const fileid = card.paperFileid.replace(/\.pdf$/i, '') + '.pdf';
  expect(fileid).toBe(question!.fileid);
  const paper = topicsForPaper(card.subjectId, card.year, card.level, review.lang, fileid);
  const printed = paper?.q.find(q => q.n === binding.questionNumber);
  expect(printed, `${card.id}: missing printed question in Atlas`).toBeDefined();
  expect(binding.atlasTopicIds.length).toBeGreaterThan(0);
  const actualTopics = browseTopicIdsForQuestion(paper!, printed!);
  // These ledgers record whole-question associations in the original exam taxonomy.
  // Keep the source checks independent of the current, part-by-part course filing.
  const archived = examTopicIdsForQuestion(card.subjectId, card.level, card.year, indexedSitting(card.subjectId, card.year, card.level, review.lang, fileid),
    binding.questionNumber, review.paperKey, review.lang, fileid);
  const asks = asksForQuestion(card.subjectId, card.year, card.level, fileid, binding.questionNumber);
  const part = asks.find(a => a.cardId === card.id);
  expect(part?.topics.length, card.id).toBeGreaterThan(0);
  const expectSource = (topicId: string) => {
    expect(reviewedTopicQuestions(card.subjectId, topicId)).toContainEqual({
      subjectId: card.subjectId, year: card.year, level: card.level,
      lang: review.lang, paperKey: review.paperKey, fileid, n: binding.questionNumber,
    });
  };
  for (const topicId of binding.atlasTopicIds) {
    expect(examTopicDefinition(topicId)?.level).toBe(card.level);
    expect(question!.topicIds).toContain(topicId);
    expect(archived, card.id).toContain(topicId);
    if (hasPreviousTopic(card.subjectId, topicId)) {
      const previous = previousTopicParts(card.subjectId, topicId);
      // A printed-question tag need not have been filed on any part in the
      // previous practice deck. A saved practice selection follows its parts.
      expect(previous, topicId).toBeDefined();
      if (asks.some(a => previous!.has(a.cardId))) expectSource(topicId);
    }
  }
  for (const { id } of part!.topics) {
    expect(actualTopics, card.id).toContain(id);
    expectSource(id);
  }
}

describe('paired Mark Bank / Topic Atlas source reviews', () => {
  it('has an explicit active review rather than passing over an empty directory', () => {
    expect(reviews.length).toBeGreaterThan(0);
  });
  for (const review of reviews) {
    describe(`${review.subjectId} ${review.year} ${review.level}${review.sitting === 'deferred' ? ' deferred' : ''}`, () => {
      // The pinned sources are the SEC PDFs in the local, gitignored
      // paper-trail-corpus; CI has none. Wherever the corpus is present every
      // pinned file must exist and match, so a missing paper still fails.
      it.skipIf(!hasCorpus)('pins its original SEC sources', () => {
        expect(Object.keys(review.sourceHashes).length).toBeGreaterThan(0);
        for (const [file, hash] of Object.entries(review.sourceHashes)) {
          expect(createHash('sha256').update(fs.readFileSync(file)).digest('hex')).toBe(hash);
        }
      });
      it('has no duplicate bindings or question identities', () => {
        expect(Object.keys(review.sourceHashes).length).toBeGreaterThan(0);
        const bindings = [...review.cards, ...(review.unchangedCards ?? [])];
        expect(new Set(bindings.map(c => c.cardId)).size).toBe(bindings.length);
        expect(new Set(review.questions.map(q => q.n)).size).toBe(review.questions.length);
        for (const q of review.questions) {
          // A hosted paper-only anchor where the paper has one (Construction
          // Studies); otherwise the classic scheme-crop answer map the viewer
          // loads (Engineering), which must exist and hold the question.
          const hosted = `public/paper-anchors/${review.year}/${q.fileid}.json`;
          const classic = `scripts/paper-trail/answers/${review.year}/${q.fileid}.json`;
          const anchor = JSON.parse(fs.readFileSync(fs.existsSync(hosted) ? hosted : classic, 'utf8'));
          if (fs.existsSync(hosted)) expect(anchor.paperOnly).toBe(1);
          expect(anchor.q.some((item: { n: string }) => item.n === q.n)).toBe(true);
        }
      });
      it('preserves the reviewed source bindings and opens each part in every current topic', async () => {
        await loadAtlasModel(review.subjectId);
        const deck = await loadCards(review.subjectId, review.level);
        const byId = new Map(deck.map(card => [card.id, card]));
        const bindings = [...review.cards, ...(review.unchangedCards ?? [])];
        if (review.expectedRuntimeCards !== undefined) {
          expect(bindings).toHaveLength(review.expectedRuntimeCards);
          expect(bindings.map(b => b.cardId).sort()).toEqual(cardsInReviewScope(deck, review).map(c => c.id).sort());
        }
        if (review.allocationReview) {
          const ledger = JSON.parse(fs.readFileSync(review.allocationReview, 'utf8'));
          expect(bindings).toHaveLength(ledger.expectedRuntimeCards);
          expect(bindings.map(b => b.cardId).sort()).toEqual(cardsInReviewScope(deck, review).map(c => c.id).sort());
        }
        const bindingsById = new Map(bindings.map(binding => [binding.cardId, binding]));
        for (const binding of bindings) {
          const card = byId.get(binding.cardId);
          expect(card, `Reviewed card disappeared: ${binding.cardId}`).toBeDefined();
          verifyCard(card!, binding, review);
          if ('taskGroups' in card! && card.taskGroups) {
            for (const group of card.taskGroups) {
              const child = bindingsById.get(group.sourceCardId!);
              expect(child, `Missing constituent topic bridge: ${group.sourceCardId}`).toBeDefined();
              expect(binding.atlasTopicIds).toEqual(expect.arrayContaining(child!.atlasTopicIds));
            }
          }
        }
      });
      it('rejects a wrong booklet, question number or unrelated topic', async () => {
        await loadAtlasModel(review.subjectId);
        const deck = await loadCards(review.subjectId, review.level);
        const binding = review.cards[0];
        const card = deck.find(c => c.id === binding.cardId)!;
        expect(() => verifyCard({ ...card, paperFileid: 'wrong-booklet' }, binding, review)).toThrow();
        expect(() => verifyCard(card, { ...binding, questionNumber: '999' }, review)).toThrow();
        expect(() => verifyCard(card, { ...binding, atlasTopicIds: ['unrelated-topic'] }, review)).toThrow();
      });
    });
  }

});

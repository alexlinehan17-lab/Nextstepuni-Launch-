/**
 * @license
 * SPDX-License-Identifier: Apache-2.0
 *
 * Junior Cycle decks in Mark Bank (jc/JC-LANE.md, 15 Dec 2026).
 *
 * "Mathematics" and "English" name a subject in both cycles, so a Junior Cycle
 * deck must never be reachable as a Leaving Certificate one or the reverse, and
 * none is shown to a student until its subject is on the one released list.
 */
import { describe, expect, it } from 'vitest';
import { readFileSync } from 'node:fs';
import { resolve } from 'node:path';
import { JUNIOR_DECKS } from '../components/MarkBank/cards/juniorDecks';
import {
  JUNIOR_RELEASED_SUBJECT_IDS, JUNIOR_SUBJECTS, SUBJECTS, builtDecks, deckSize, loadCards, markBankSubjectsForCycle, releasedJuniorSubjects,
  type Level,
} from '../components/MarkBank/deck';
import { archiveCycle, loadAtlasModel } from '../components/PaperTrail/atlasModel';
import { topicsForSubject } from '../components/PaperTrail/topics';
import { JUNIOR_LISTENING_SUBJECT_IDS, JUNIOR_LISTENING_TO_COME } from '../components/MarkBank/juniorRelease';
import { LISTENING_SUBJECT_IDS } from '../components/ListeningStudio/model';
import { juniorDeckRegistrySource } from '../scripts/markbank/juniorDecks.mjs';
import { MARKING_FAMILY, isJuniorDeck, markingFamily } from '../utils/markBankSubjectFamily.mjs';
import { CURRICULUM } from '../curriculum';
import { PAPER_TRAIL_INDEX } from '../paperTrailData';
import baseline from '../scripts/markbank/coverage-baseline.json';

const ROOT = resolve(__dirname, '..');
const LEVEL_TOKEN: Record<string, string> = { higher: 'hl', ordinary: 'ol', common: 'cl' };
const registered = Object.entries(JUNIOR_DECKS)
  .flatMap(([subjectId, levels]) => Object.keys(levels).map(level => ({ subjectId, level: level as Level })));

describe('Junior Cycle decks', () => {
  it('the committed register is exactly what the deck build writes from the deck folders', () => {
    expect(readFileSync(resolve(ROOT, 'components/MarkBank/cards/juniorDecks.ts'), 'utf8'))
      .toBe(juniorDeckRegistrySource(ROOT));
  });

  it('junior subjects are their own list, named by their Paper Trail and curriculum ids', () => {
    const senior = new Set<string>(SUBJECTS.map(subject => subject.id));
    for (const subject of JUNIOR_SUBJECTS) {
      expect(senior.has(subject.id), subject.id).toBe(false);
      expect(isJuniorDeck(subject.id), subject.id).toBe(true);
      expect(CURRICULUM.some(entry => entry.id === subject.id), `${subject.id} in curriculum.ts`).toBe(true);
      expect(PAPER_TRAIL_INDEX[subject.id]?.length, `${subject.id} in Paper Trail`).toBeGreaterThan(0);
      expect(subject.strands.flatMap(strand => strand.topics).every(topic => topic.id.startsWith(`${subject.id}-`))).toBe(true);
    }
    expect(SUBJECTS.some(subject => isJuniorDeck(subject.id))).toBe(false);
    for (const { subjectId } of registered) expect(JUNIOR_SUBJECTS.some(subject => subject.id === subjectId), subjectId).toBe(true);
  });

  it('every registered junior deck loads, is counted, and holds only its own subject and level', async () => {
    for (const { subjectId, level } of registered) {
      const cards = await loadCards(subjectId, level);
      expect(deckSize(subjectId, level), `${subjectId}/${level}`).toBe(cards.length);
      const id = new RegExp(`^${subjectId}-\\d{4}-${LEVEL_TOKEN[level]}-`);
      const bad = cards.filter(card => card.subjectId !== subjectId || card.level !== level || !id.test(card.id)
        || !card.topicId.startsWith(`${subjectId}-`)).map(card => card.id);
      expect(bad, `${subjectId}/${level}`).toEqual([]);
    }
  });

  it('a junior deck is listed by builtDecks under a Junior Cycle label, never a Leaving Certificate one', () => {
    for (const deck of builtDecks().filter(entry => isJuniorDeck(entry.subjectId))) {
      expect(deck.label.startsWith('Junior Cycle '), deck.label).toBe(true);
    }
    for (const deck of builtDecks().filter(entry => !isJuniorDeck(entry.subjectId))) {
      expect(deck.label.startsWith('Junior Cycle '), deck.label).toBe(false);
    }
  });

  it('a junior subject is offered only once it is released, and released only when finished', async () => {
    expect(markBankSubjectsForCycle('senior')).toBe(SUBJECTS);
    expect(releasedJuniorSubjects().map(subject => subject.id)).toEqual(
      JUNIOR_SUBJECTS.map(subject => subject.id).filter(id => JUNIOR_RELEASED_SUBJECT_IDS.includes(id)));
    const ledger = baseline as Record<string, { open: number; orphans: number; excluded?: number; cards: number }>;
    for (const id of JUNIOR_RELEASED_SUBJECT_IDS) {
      expect(JUNIOR_SUBJECTS.some(subject => subject.id === id), id).toBe(true);
      expect(registered.some(deck => deck.subjectId === id), `${id} has a deck`).toBe(true);
      // Every printed part carded (reconcile.py <id> --baseline write records the ledger), but for
      // listening parts that wait for their recordings, counted one by one in JUNIOR_LISTENING_TO_COME.
      expect(ledger[id], `${id} coverage baseline`).toBeDefined();
      expect([ledger[id].open, ledger[id].orphans, ledger[id].excluded ?? 0], id)
        .toEqual([JUNIOR_LISTENING_TO_COME[id]?.parts ?? 0, 0, 0]);
    }
    for (const [id, { topicIds }] of Object.entries(JUNIOR_LISTENING_TO_COME)) {
      await loadAtlasModel(id); // counted as the open Topic Atlas counts them, not from the paper tags it starts with
      expect(topicIds.length, `${id} names its listening topics`).toBeGreaterThan(0);
      for (const topicId of topicIds) {
        expect(topicId.startsWith(`${id}-`), topicId).toBe(true);
        expect(topicsForSubject(id).find(topic => topic.subtopicId === topicId)?.count, `${topicId} has no questions yet`).toBe(0);
      }
      expect(JUNIOR_RELEASED_SUBJECT_IDS.includes(id), `${id} is released`).toBe(true);
      expect(JUNIOR_LISTENING_SUBJECT_IDS.includes(id), `${id} has no listening cards yet`).toBe(false);
    }
  });

  it('the Irish edition of a released subject is filed as its English one, question for question', () => {
    type TaggedPaper = { year: number; level: string; lang: string; paperKey: string; q: unknown[] };
    for (const id of JUNIOR_RELEASED_SUBJECT_IDS) {
      const papers = JSON.parse(readFileSync(`scripts/paper-trail/topic-tags/tags/${id}.json`, 'utf8')) as TaggedPaper[];
      const sitting = (paper: TaggedPaper) => `${id} ${paper.year} ${paper.level} ${paper.paperKey}`;
      const english = new Map(papers.filter(paper => paper.lang === 'ev').map(paper => [sitting(paper), paper.q]));
      for (const paper of papers.filter(item => item.lang === 'iv' && english.has(sitting(item)))) {
        // scripts/paper-trail/topic-tags/mirror-irish-edition.mjs puts this right.
        expect(paper.q, sitting(paper)).toEqual(english.get(sitting(paper)));
      }
    }
  });

  it('a junior subject with listening cards is listed for Listening Studio in both places', () => {
    for (const id of JUNIOR_LISTENING_SUBJECT_IDS) {
      expect((LISTENING_SUBJECT_IDS as readonly string[]).includes(id), id).toBe(true);
      expect(JUNIOR_SUBJECTS.some(subject => subject.id === id), id).toBe(true);
    }
  });

  it('a junior deck reads and marks through its Leaving Certificate family, and no Leaving Certificate deck moves', () => {
    expect(MARKING_FAMILY).toEqual({ 'jc-mathematics': 'maths', 'jc-english': 'english' });
    expect(markingFamily('jc-mathematics')).toBe('maths');
    expect(markingFamily('jc-english')).toBe('english');
    for (const subject of SUBJECTS) {
      expect(markingFamily(subject.id)).toBe(subject.id);
      expect(archiveCycle(subject.id)).toBe('lc');
    }
    for (const subject of JUNIOR_SUBJECTS) expect(archiveCycle(subject.id)).toBe('jc');
  });
});

import { describe, expect, test } from 'vitest';

import {
  MARK_BANK_SESSION_SIZE,
  listeningExerciseKey,
  nextSessionActionLabel,
  resolveSessionQueue,
  sessionExerciseCount,
  topicSessionSummary,
  visibleSessionExercises,
} from '@/components/MarkBank/sessionPlanning';
import { CARDS as IRISH_HIGHER } from '@/components/MarkBank/cards/irish/higher';
import { rubricLanguage } from '@/components/MarkBank/frenchRubric';
import type { CardMemory } from '@/components/MarkBank/scheduler';
import type { SecCard } from '@/types/markBank';

const NOW = Date.UTC(2026, 7, 14, 12);

const cards = (count: number): SecCard[] => Array.from({ length: count }, (_, index) => ({
  id: `card-${String(index + 1).padStart(2, '0')}`,
} as SecCard));

const settledMemory = (): CardMemory => ({
  s: 30,
  d: 5,
  last: NOW,
  reps: 1,
  lapses: 0,
  state: 2,
});

describe('Mark Bank session counts stay consistent across every screen', () => {
  test('a 23-card topic advertises the 12-card sitting and the full inventory separately', () => {
    const pool = cards(23);
    const queue = resolveSessionQueue(pool, {}, NOW);

    expect(queue).toHaveLength(MARK_BANK_SESSION_SIZE);
    expect(topicSessionSummary(pool.length, queue.length)).toEqual({
      primary: '12-card review',
      secondary: '23 total',
    });
  });

  test('the next button uses the actual 11-card queue, never a hard-coded twelve', () => {
    const pool = cards(23);
    const memories = Object.fromEntries(
      pool.slice(0, 12).map(card => [card.id, settledMemory()]),
    );
    const queue = resolveSessionQueue(pool, memories, NOW);

    expect(queue).toHaveLength(11);
    expect(nextSessionActionLabel(queue.length, true, 'Business')).toBe(
      'Review 11 cards from this topic',
    );
  });

  test('short topics expose their real size without implying a twelve-card sitting', () => {
    const pool = cards(7);
    const queue = resolveSessionQueue(pool, {}, NOW);

    expect(queue).toHaveLength(7);
    expect(topicSessionSummary(pool.length, queue.length)).toEqual({ primary: '7 cards' });
    expect(nextSessionActionLabel(queue.length, true, 'Business')).toBe(
      'Review 7 cards from this topic',
    );
  });

  test('subject-wide practice says that it may cross topics', () => {
    expect(nextSessionActionLabel(12, false, 'Business')).toBe(
      'Review 12 cards across Business',
    );
  });

  test('never selects only part of an Irish listening section', () => {
    const conversations = IRISH_HIGHER.filter(card => card.topicId === 'irish-1-1');
    const queue = resolveSessionQueue(conversations, {}, NOW);

    expect(queue.length).toBeLessThanOrEqual(MARK_BANK_SESSION_SIZE);
    const selectedGroups = new Set(queue.map(listeningExerciseKey));
    for (const key of selectedGroups) {
      const selected = queue.filter(card => listeningExerciseKey(card) === key);
      const published = conversations.filter(card => listeningExerciseKey(card) === key);
      expect(selected.map(card => card.id)).toEqual(published.map(card => card.id));
    }
  });

  test('presents sibling listening cards as one visible exercise without deleting their ids', () => {
    // June's two fógraí; the deferred sitting's (another recording) are another exercise.
    const announcements = IRISH_HIGHER.filter(card =>
      card.year === 2025 && card.topicId === 'irish-1-0' && !card.id.includes('-deferred-'));

    expect(announcements).toHaveLength(2);
    expect(visibleSessionExercises(announcements).map(card => card.id)).toEqual([
      'irish-2025-hl-p1-listening-a-f1',
    ]);
    expect(sessionExerciseCount(announcements)).toBe(1);
    expect(new Set(announcements.map(card => card.id)).size).toBe(2);
  });

  test.each(['japanese', 'russian'])('keeps every independently scored %s listening task visible', subjectId => {
    const pool = cards(15).map(card => ({
      ...card, subjectId, year: 2026, level: 'higher', topicId: `${subjectId}-1-0`,
      audioMaterial: { playbackUrl: 'https://example.test/one-shared-recording.mp3' },
    } as SecCard));
    expect(pool.map(listeningExerciseKey)).toEqual(Array(15).fill(null));
    expect(visibleSessionExercises(pool)).toEqual(pool);
    const queue = resolveSessionQueue(pool, {}, NOW);
    expect(queue).toHaveLength(MARK_BANK_SESSION_SIZE);
    expect(sessionExerciseCount(queue)).toBe(MARK_BANK_SESSION_SIZE);
    expect(new Set(queue.map(card => card.id)).size).toBe(MARK_BANK_SESSION_SIZE);
  });
});

describe('Spanish listening is scored one task at a time, as French is', () => {
  const recording = { kind: 'source-audio', playbackUrl: 'https://www.examinations.ie/archive/exampapers/2026/LC012ZLP017BV.mp3' };
  const listening = (subjectId: string, id: string) => ({
    id, subjectId, year: 2026, level: 'higher', topicId: `${subjectId}-3-0`, audioMaterial: recording,
  } as unknown as SecCard);

  test('a Spanish or French listening card is its own exercise; an Irish one joins its recording', () => {
    const spanish = [listening('spanish', 'es-2026-hl-l-1-a'), listening('spanish', 'es-2026-hl-l-1-b')];
    expect(spanish.map(listeningExerciseKey)).toEqual([null, null]);
    expect(visibleSessionExercises(spanish).map(card => card.id)).toEqual(['es-2026-hl-l-1-a', 'es-2026-hl-l-1-b']);
    expect(listeningExerciseKey(listening('french', 'fr-1'))).toBeNull();
    expect(listeningExerciseKey(listening('irish', 'ga-1'))).not.toBeNull();
  });

  test('the marking grid is named by the card\'s own language', () => {
    expect(rubricLanguage('spanish')).toBe('Spanish');
    expect(rubricLanguage('french')).toBe('French');
    expect(rubricLanguage('polish')).toBe('Polish');
    expect(rubricLanguage('mandarin-chinese')).toBe('Mandarin Chinese');
  });

  test('a Polish listening card is its own exercise, as German\'s is', () => {
    const polish = [listening('polish', 'pl-2026-hl-la-1'), listening('polish', 'pl-2026-hl-la-2')];
    expect(polish.map(listeningExerciseKey)).toEqual([null, null]);
    expect(visibleSessionExercises(polish).map(card => card.id)).toEqual(['pl-2026-hl-la-1', 'pl-2026-hl-la-2']);
  });

  test('a Lithuanian listening card is its own exercise, and its grid is named Lithuanian', () => {
    const lithuanian = [listening('lithuanian', 'lt-2026-hl-la-1-a'), listening('lithuanian', 'lt-2026-hl-la-1-b')];
    expect(lithuanian.map(listeningExerciseKey)).toEqual([null, null]);
    expect(visibleSessionExercises(lithuanian).map(card => card.id)).toEqual(['lt-2026-hl-la-1-a', 'lt-2026-hl-la-1-b']);
    expect(rubricLanguage('lithuanian')).toBe('Lithuanian');
  });
});

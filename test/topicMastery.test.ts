/**
 * @license
 * SPDX-License-Identifier: Apache-2.0
 *
 * Guards the Paper Trail mastery scoring (feature E2): accuracy and retention
 * blend correctly, either signal stands alone, no signal → null, and the
 * strong-stability threshold maps to full retention.
 */
import { describe, it, expect } from 'vitest';
import { askRecord, asksForQuestion, currentTopicIds, loadAtlasModel, previousTopicParts } from '../components/PaperTrail/atlasModel';
import { addCard, gradeCard, loadDeck } from '../components/PaperTrail/reviewStore';
import { computeMastery, masteryForSubject, STRONG_STABILITY_DAYS } from '../components/PaperTrail/topicMastery';

describe('Paper Trail — topic mastery scoring', () => {
  it('averages accuracy and retention when both exist', () => {
    expect(computeMastery(80, 40)).toBe(60);
  });

  it('uses whichever single signal is present', () => {
    expect(computeMastery(72, undefined)).toBe(72);
    expect(computeMastery(undefined, 55)).toBe(55);
  });

  it('returns null when there is no evidence', () => {
    expect(computeMastery(undefined, undefined)).toBeNull();
  });

  it('clamps to 0–100', () => {
    expect(computeMastery(120, 120)).toBe(100);
    expect(computeMastery(-10, undefined)).toBe(0);
  });

  it('a card stable for the strong-threshold reads as full retention', () => {
    // retention score = stability / STRONG * 100; at STRONG it is 100.
    const retentionAtStrong = (STRONG_STABILITY_DAYS / STRONG_STABILITY_DAYS) * 100;
    expect(computeMastery(undefined, retentionAtStrong)).toBe(100);
  });
});

it('projects a saved review through the relevant parts of a split without rewriting it', async () => {
  const subjectId = 'jc-science';
  const uid = 'saved-review-fixture';
  const key = 'jc-science-0-1';
  await loadAtlasModel(subjectId);
  const q = askRecord('jc-science-2019-cl-q11-a-g')!;
  const address = { subjectId, year: q.year, level: 'common' as const, lang: 'ev' as const, fileid: q.fileid, n: q.n };
  addCard(uid, address, key, 1);
  gradeCard(uid, address, 'good', 1000);
  expect(currentTopicIds(subjectId, key).length).toBeGreaterThan(1);
  const retained = previousTopicParts(subjectId, key)!;
  const expected = new Set(asksForQuestion(subjectId, q.year, q.level, q.fileid, q.n)
    .filter(part => retained.has(part.cardId)).flatMap(part => part.topics.map(topic => topic.id)));
  const ids = masteryForSubject(uid, subjectId).map(t => t.subtopicId);
  expect(ids).toContain('jc-science-nature-investigating');
  expect(new Set(ids)).toEqual(expected);
  expect(loadDeck(uid)[0].topicId).toBe(key);
});

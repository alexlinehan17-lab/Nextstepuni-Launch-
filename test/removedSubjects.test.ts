/**
 * @license
 * SPDX-License-Identifier: Apache-2.0
 *
 * Agricultural Economics and Technical Drawing left the app on 14 December 2026: no student can sit either
 * (Agricultural Economics was discontinued by Circular 0083/2018, last paper 2019; Design and Communication
 * Graphics replaced Technical Drawing from the 2009 exams). This holds two things:
 *   1. neither is listed anywhere a student browses subjects (Past Papers, the Topic Atlas, the Diagram Vault,
 *      the landing list, the curriculum);
 *   2. a record a student saved on either (or on any id the archive does not list) never reaches a screen as a
 *      row that names a bare id and opens nothing, and is never deleted from the device.
 */
import { beforeEach, describe, expect, it } from 'vitest';
import { PAPER_TRAIL_GAPS, PAPER_TRAIL_INDEX, PAPER_TRAIL_SUBJECTS } from '../paperTrailData';
import { CURRICULUM } from '../curriculum';
import { CURRICULUM_SPECIFICATIONS, resolveSubjectId } from '../curriculumRegistry';
import { PAPER_TOPIC_TAGS, TOPIC_LABELS } from '../data/paperTrail/topicTags';
import { DIAGRAM_VAULT, diagramSubjects } from '../data/diagramVault';
import { LC_SUBJECTS } from '../components/subjectData';
import showcase from '../components/landing/subjectShowcase.json';
import { questionsForTopics, taggedSubjects, topicsForSubject } from '../components/PaperTrail/topics';
import { isIndexedSubject } from '../components/PaperTrail/indexLookup';
import { allMarks, attemptNs, setMark } from '../components/PaperTrail/attemptStore';
import { addCard, deckStats, dueCards, gradeCard, loadDeck, type ReviewCardId } from '../components/PaperTrail/reviewStore';
import { loadSet, saveSet, type MockSet } from '../components/PaperTrail/mockSetStore';
import { computeProgress } from '../components/PaperTrail/progressStats';

const REMOVED = [
  { id: 'agricultural-economics', name: 'Agricultural Economics' },
  { id: 'technical-drawing', name: 'Technical Drawing' },
];
const NOW = 1_800_000_000_000;

describe('subjects taken out of the app', () => {
  it.each(REMOVED)('$name is in no subject list', ({ id, name }) => {
    expect(PAPER_TRAIL_SUBJECTS.some(subject => subject.id === id || subject.name === name)).toBe(false);
    expect(PAPER_TRAIL_INDEX[id]).toBeUndefined();
    expect(PAPER_TRAIL_GAPS.some(gap => gap.subjectId === id)).toBe(false);
    expect(isIndexedSubject(id)).toBe(false);
    // Topic Atlas: no tagged paper, no topic label, no heading, no question.
    expect(PAPER_TOPIC_TAGS.some(paper => paper.subjectId === id)).toBe(false);
    expect(Object.keys(TOPIC_LABELS).some(topic => topic.startsWith(`${id}-`))).toBe(false);
    expect(taggedSubjects()).not.toContain(id);
    expect(topicsForSubject(id)).toEqual([]);
    expect(questionsForTopics(id, null)).toEqual([]);
    // Diagram Vault and the landing list.
    expect(DIAGRAM_VAULT.some(figure => figure.subjectId === id)).toBe(false);
    expect(diagramSubjects().some(subject => subject.id === id)).toBe(false);
    expect(showcase.some(subject => subject.id === id || subject.name === name)).toBe(false);
    // The curriculum, and the list onboarding offers (which never held either).
    expect(CURRICULUM.some(subject => subject.id === id)).toBe(false);
    expect(CURRICULUM_SPECIFICATIONS.some(spec => spec.subjectId === id)).toBe(false);
    expect(resolveSubjectId(name)).toBeUndefined();
    expect(LC_SUBJECTS.some(subject => subject.name === name)).toBe(false);
  });
});

describe('a saved record on a subject the archive no longer lists', () => {
  beforeEach(() => localStorage.clear());
  const gone = [...REMOVED.map(subject => subject.id), 'no-such-subject'];
  const card = (subjectId: string): ReviewCardId => ({ subjectId, year: 2019, level: 'higher', lang: 'ev', fileid: 'LC026ALP000EV.pdf', n: '3' });
  const live = card('business');

  it('leaves self-marks out of every count and keeps them on the device', () => {
    for (const id of gone) setMark(attemptNs('u1', id, 2019, 'higher', 'ev', 'LC026ALP000EV.pdf'), '3', { score: 4, max: 20, ts: NOW });
    setMark(attemptNs('u1', 'business', 2022, 'higher', 'ev', 'LC033ALP000EV.pdf'), '1', { score: 10, max: 20, ts: NOW });
    expect(allMarks('u1').map(mark => mark.subjectId)).toEqual(['business']);
    const progress = computeProgress('u1', NOW);
    expect(progress.subjects.map(subject => subject.subjectId)).toEqual(['business']);
    expect(progress.totalMarks).toBe(1);
    expect(progress.papersPractised).toBe(1);
    for (const id of gone) expect(localStorage.getItem(`pt:attempt:${attemptNs('u1', id, 2019, 'higher', 'ev', 'LC026ALP000EV.pdf')}`)).not.toBeNull();
  });

  it('leaves review cards out of the deck, its counts and what is due, and keeps them on the device', () => {
    for (const id of gone) addCard('u1', card(id), `${id}-1-2`, NOW - 1000);
    addCard('u1', live, 'business-0-1', NOW - 1000);
    expect(loadDeck('u1').map(c => c.subjectId)).toEqual(['business']);
    expect(dueCards('u1', NOW).map(c => c.subjectId)).toEqual(['business']);
    expect(deckStats('u1', NOW)).toMatchObject({ total: 1, due: 1, fresh: 1 });
    // Grading the live card rewrites the stored deck: the hidden cards are still in it.
    expect(gradeCard('u1', live, 'good', NOW).map(c => c.subjectId)).toEqual(['business']);
    const stored = JSON.parse(localStorage.getItem('pt:review:u1')!) as Record<string, { subjectId: string }>;
    expect(Object.values(stored).map(c => c.subjectId).sort()).toEqual([...gone, 'business'].sort());
  });

  it('does not offer a saved mock set', () => {
    const set = (subjectId: string): MockSet => ({ subjectId, label: 'Mixed', createdTs: NOW, targetMin: 60, items: [] });
    for (const id of gone) {
      saveSet('u1', set(id));
      expect(loadSet('u1')).toBeNull();
      expect(localStorage.getItem('pt:mockset:u1')).not.toBeNull();
    }
    saveSet('u1', set('business'));
    expect(loadSet('u1')?.subjectId).toBe('business');
  });
});

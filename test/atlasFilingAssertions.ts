import { expect } from 'vitest';
import type { PaperTopicTags, QuestionTopicTag } from '../types/paperTrailTopics';
import { examTopicIdsForQuestion } from '../data/examTopics/registry';
import { asksForQuestion, atlasHeadings, isPageCounter } from '../components/PaperTrail/atlasModel';
import { browseTopicIdsForQuestion } from '../components/PaperTrail/topics';

// The archive keeps its original reference tags. They are no longer the study menu.
export function archiveTopicIds(paper: PaperTopicTags, question: QuestionTopicTag) {
  // These two legacy indexes distinguish deferred booklets by fileid within main.
  const byBooklet = paper.subjectId === 'french' || paper.subjectId === 'spanish';
  return examTopicIdsForQuestion(
    paper.subjectId, paper.level, paper.year,
    !byBooklet && paper.fileid.endsWith('-deferred.pdf') ? 'deferred' : 'main',
    question.n, paper.paperKey, paper.lang, paper.fileid,
  );
}

// Check the actual printed address, including its language variant. Where the
// source names an individual task, a sibling's valid filing cannot satisfy it.
export function expectFiledQuestion(paper: PaperTopicTags, question: QuestionTopicTag, cardId?: string): string[] {
  const address = [paper.subjectId, paper.year, paper.level, paper.fileid, question.n] as const;
  const asks = asksForQuestion(...address);
  const ids = browseTopicIdsForQuestion(paper, question);
  if (isPageCounter(...address)) {
    expect(asks).toEqual([]);
    expect(ids).toEqual([]);
    expect(cardId).toBeUndefined();
    return [];
  }
  const parts = cardId ? asks.filter(part => part.cardId === cardId) : asks;
  const label = cardId ?? address.join('/');
  expect(parts.length, label).toBeGreaterThan(0);
  const active = new Set((atlasHeadings(paper.subjectId) ?? [])
    .filter(topic => topic.level === 'all' || topic.level === paper.level)
    .map(topic => topic.id));
  const topics = [...new Set(parts.flatMap(part => part.topics.map(topic => topic.id)))];
  expect(topics.length, label).toBeGreaterThan(0);
  expect(topics.every(id => active.has(id) && ids.includes(id)), label).toBe(true);
  return topics;
}

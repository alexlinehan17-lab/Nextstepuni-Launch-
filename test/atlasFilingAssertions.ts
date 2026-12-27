import { expect } from 'vitest';
import type { PaperTopicTags, QuestionTopicTag } from '../types/paperTrailTopics';
import { examTopicIdsForQuestion } from '../data/examTopics/registry';
import { asksForQuestion, atlasHeadings, atlasOnlyQuestion, isPageCounter } from '../components/PaperTrail/atlasModel';
import { browseTopicIdsForQuestion, indexedSitting } from '../components/PaperTrail/topics';

// The archive keeps its original reference tags. They are no longer the study menu.
export function archiveTopicIds(paper: PaperTopicTags, question: QuestionTopicTag) {
  return examTopicIdsForQuestion(
    paper.subjectId, paper.level, paper.year,
    indexedSitting(paper.subjectId, paper.year, paper.level, paper.lang, paper.fileid),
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
  const parts = cardId ? asks.filter(part => part.cardId === cardId)
    : asks.length ? asks : atlasOnlyQuestion(...address)?.sections ?? [];
  const label = cardId ?? address.join('/');
  expect(parts.length, label).toBeGreaterThan(0);
  const active = new Set((atlasHeadings(paper.subjectId) ?? [])
    .filter(topic => topic.level === 'all' || topic.level === 'common' || topic.level === paper.level)
    .map(topic => topic.id));
  const topics = [...new Set(parts.flatMap(part => part.topics.map(topic => topic.id)))];
  expect(topics.length, label).toBeGreaterThan(0);
  expect(topics.every(id => active.has(id) && ids.includes(id)), label).toBe(true);
  return topics;
}

// Check the current filing before comparing an original review's reference IDs.
// A review is an immutable record of the old taxonomy, including paper options.
export function expectFiledAndGetArchiveIds(paper: PaperTopicTags, question: QuestionTopicTag, cardId?: string) {
  expectFiledQuestion(paper, question, cardId);
  return archiveTopicIds(paper, question);
}

/** The number beside a topic in the Topic Atlas is the number of questions its page opens on, in every subject. */
import { readdirSync } from 'node:fs';
import { beforeAll, expect, it } from 'vitest';
import { loadAllAtlasModels } from '@/components/PaperTrail/atlasModel';
import { browseTopicIdsForQuestion, countTopicQuestions, logicalQuestionIdentity, questionLabel, questionsForTopics, siblingsFor, taggedEditions, topicsForSubject } from '@/components/PaperTrail/topics';
import { lcaQuestionLabel, lcaTask } from '@/components/PaperTrail/lcaTasks';
import { PAPER_TOPIC_TAGS } from '@/data/paperTrail/topicTags';

beforeAll(() => loadAllAtlasModels(), 120_000);

it('every topic lists the number of questions its page shows', () => {
  const subjects = new Set([...PAPER_TOPIC_TAGS.map(paper => paper.subjectId), ...readdirSync('data/atlasModel').map(file => file.replace('.json', ''))]);
  const wrong: string[] = [];
  for (const subject of subjects) {
    for (const topic of topicsForSubject(subject)) {
      const shown = new Set(siblingsFor(subject, topic.subtopicId).map(logicalQuestionIdentity)).size;
      if (shown !== topic.count) wrong.push(`${topic.subtopicId}: lists ${topic.count}, shows ${shown}`);
    }
  }
  expect(wrong).toEqual([]);
}, 120_000);

it('keeps the two Home Economics Q2s in a saved topic and collapses only their translations', () => {
  const subjectId = 'home-economics-s-and-s';
  const matches = siblingsFor(subjectId, 'home-economics-s-and-s-ordinary-meal-planning-preparation')
    .filter(q => q.year === 2026 && q.level === 'ordinary' && q.n === '2');
  expect(matches.map(q => q.fileid).sort()).toEqual(['LC098GLP014EV.pdf', 'LC098GLP014IV.pdf', 'LC098GLP039EV.pdf']);
  expect(new Set(matches.map(logicalQuestionIdentity)).size).toBe(2);
  expect(matches.map(q => questionLabel(q)).sort()).toEqual(['Roinn A · Ceist 2', 'Section A · Question 2', 'Section B · Question 2']);
  expect(questionLabel({ subjectId, fileid: 'LC098ALP039EV-deferred.pdf', n: '6' })).toBe('Section C · Question 1');
  expect(questionLabel({ subjectId, fileid: 'LC098ALP000EV.pdf', n: '18' }, { short: true })).toBe('Section C Q1');
});

it('counts a multi-topic question once in a group and keeps its exact parts under each heading', () => {
  const subjectId = 'lca-mathematical-applications';
  const topics = topicsForSubject(subjectId);
  const together = topics.filter(t => ['lca-mathematical-applications-m3u1', 'lca-mathematical-applications-mcs-2'].includes(t.subtopicId));
  expect(together).toHaveLength(2);
  expect(countTopicQuestions(together)).toBe(questionsForTopics(subjectId, together.map(t => t.subtopicId)).length);
  expect(countTopicQuestions(together)).toBeLessThan(together[0].count + together[1].count);
  const q = { subjectId, year: 2015, fileid: 'LB830CLP000EV.pdf', n: '1' };
  expect(lcaQuestionLabel(q, 'lca-mathematical-applications-m3u1')).toBe('Question 1 (c)');
  expect(lcaQuestionLabel(q, 'lca-mathematical-applications-mcs-2')).toBe('Question 1 (a), (b), (d), (f), (i)');
  expect(questionLabel({ subjectId: 'lca-french', year: 2015, fileid: 'LB010CLP000EV.pdf', n: 'B.1' }))
    .toBe('Section B · Question 1 · p. 6');
});

it('preserves every existing LCA address, including translated editions, and files the added printed tasks', () => {
  const subjects = new Set(PAPER_TOPIC_TAGS.map(p => p.subjectId).filter(id => id.startsWith('lca-')));
  expect(subjects.size).toBe(20);
  let rows = 0;
  const wrong: string[] = [];
  for (const id of subjects) {
    const papers = taggedEditions(id);
    const topics = new Set(topicsForSubject(id).map(t => t.subtopicId));
    for (const old of PAPER_TOPIC_TAGS.filter(p => p.subjectId === id)) {
      const current = papers.find(p => p.year === old.year && p.fileid === old.fileid);
      for (const q of old.q) {
        if (!current?.q.some(row => row.n === q.n)) wrong.push(`Lost ${old.year} ${old.fileid} Q${q.n}`);
      }
    }
    for (const paper of papers) {
      expect(new Set(paper.q.map(q => q.n)).size).toBe(paper.q.length);
      rows += paper.q.length;
      for (const q of paper.q) {
        const ids = browseTopicIdsForQuestion(paper, q);
        const task = lcaTask({ ...paper, n: q.n });
        const key = `${paper.year} ${paper.fileid} Q${q.n}`;
        if (!ids.length || ids.some(t => !topics.has(t))) wrong.push(key);
        if (task?.parts) expect(Object.keys(task.parts).sort(), key).toEqual([...ids].sort());
        if (task?.openPage && task.page < 2) wrong.push(`Cover page ${key}`);
      }
    }
  }
  expect(wrong).toEqual([]);
  expect(rows).toBeGreaterThanOrEqual(2590);
});

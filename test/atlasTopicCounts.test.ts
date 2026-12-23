/** The number beside a topic in the Topic Atlas is the number of questions its page opens on, in every subject. */
import { readdirSync } from 'node:fs';
import { beforeAll, expect, it } from 'vitest';
import { loadAllAtlasModels } from '@/components/PaperTrail/atlasModel';
import { logicalQuestionIdentity, siblingsFor, topicsForSubject } from '@/components/PaperTrail/topics';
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

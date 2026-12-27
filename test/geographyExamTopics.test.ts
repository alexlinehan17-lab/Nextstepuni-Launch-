/**
 * @license
 * SPDX-License-Identifier: Apache-2.0
 */

import { beforeAll, describe, expect, it } from 'vitest';
import { expectFiledAndGetArchiveIds } from './atlasFilingAssertions';
import { atlasHeadings, loadAllAtlasModels } from '../components/PaperTrail/atlasModel';
import { CURRICULUM } from '../curriculum';
import reference from '../data/examTopics/geography.json';
import crosswalk from '../data/examTopics/geography-curriculum-crosswalk.json';
import { PAPER_TOPIC_TAGS } from '../data/paperTrail/topicTags';
import {
  topicsForSubject,
} from '../components/PaperTrail/topics';
import {
  curriculumNodeIdsForExamTopic,
  examQuestionTopicMappingsForSubject,
  examTopicTaxonomyFor,
} from '../data/examTopics/registry';
import { resolveCurriculumSpecification } from '../curriculumRegistry';

const variants = ['higher', 'ordinary', 'higher-new-course', 'ordinary-new-course'] as const;
const referenceTopics = variants.flatMap(variant => reference.variants[variant].topics);

// The single model (Alex, 18 Nov 2026): the Atlas files each part by what it asks under one heading list.
beforeAll(() => loadAllAtlasModels());

describe('Geography exam-topic registry', () => {
  const taxonomy = examTopicTaxonomyFor('geography')!;

  it('pins the complete outgoing and 2028 reference hierarchy', () => {
    const expectedGroups = variants.flatMap((variant) => {
      const source = reference.variants[variant];
      const level = variant.startsWith('higher') ? 'higher' : 'ordinary';
      const course = variant.endsWith('new-course') ? 'new' : 'old';
      return source.groups.length
        ? source.groups.map(group => ({
            id: group.id,
            label: `${source.label} · ${group.label}`,
            level,
            course,
            topicIds: group.topicIds,
          }))
        : [{
            id: `geography-${variant}`,
            label: source.label,
            level,
            course,
            topicIds: source.topics.map(topic => topic.id),
          }];
    });
    expect(taxonomy).not.toBeNull();
    expect(taxonomy.groups).toEqual(expectedGroups);
    expect(taxonomy.groups).toHaveLength(10);
    expect(taxonomy.topics.map(topic => [topic.id, topic.label, topic.sourcePath]))
      .toEqual(referenceTopics.map(topic => [topic.id, topic.label, topic.sourcePath]));
    // One list: the course examined in June 2027.
    expect(topicsForSubject('geography').map(topic => topic.subtopicId).sort())
      .toEqual(atlasHeadings('geography')!.map(topic => topic.id).sort());
    expect(topicsForSubject('geography')).toHaveLength(53);
  });

  it('reconciles all 9,907 displayed associations without importing provider content', () => {
    expect(referenceTopics).toHaveLength(96);
    expect(reference.totals).toEqual({
      reported: 9907,
      state: 5475,
      mock: 4432,
      providerSample: 0,
      sourceLabelConflicts: 0,
    });
    for (const topic of referenceTopics) {
      expect(
        topic.officialQuestionHeadings.length
        + topic.mockQuestionCount
        + topic.providerSampleQuestionCount,
        topic.id,
      ).toBe(topic.reportedQuestionCount);
      expect(topic.officialQuestionHeadings.some(heading => /mock/i.test(heading)), topic.id)
        .toBe(false);
    }
  });

  it('keeps outgoing and replacement curriculum bridges cohort-safe', () => {
    const outgoingIds = new Set(
      CURRICULUM.find(subject => subject.id === 'geography')!
        .strands.flatMap(strand => strand.subtopics.map(topic => topic.id)),
    );
    const replacement = resolveCurriculumSpecification('Geography', 2028)!;
    const replacementIds = new Set(
      replacement.groups.flatMap(group => group.topics.map(topic => topic.id)),
    );
    expect(replacement.id).toBe('geography:2028');
    expect(Object.keys(crosswalk)).toHaveLength(96);
    for (const topic of taxonomy.topics) {
      const ids = curriculumNodeIdsForExamTopic(topic.id);
      expect(ids, topic.id).toEqual(crosswalk[topic.id as keyof typeof crosswalk]);
      expect(ids.length, topic.id).toBeGreaterThan(0);
      const validIds = topic.course === 'new' ? replacementIds : outgoingIds;
      expect(ids.filter(id => !validIds.has(id)), topic.id).toEqual([]);
    }
  });

  it('keeps every existing Geography SEC card in outgoing-course topics', () => {
    const papers = PAPER_TOPIC_TAGS.filter(paper => paper.subjectId === 'geography');
    // + the carded deferred sittings' two booklets each (Part One 12 questions, Part Two 24): 2022-2025 Higher.
    expect(papers).toHaveLength(60 + 2 * 4);
    expect(papers.reduce((sum, paper) => sum + paper.q.length, 0)).toBe(720 + 36 * 4);
    // 1,317 reference-derived mappings plus 2026 Higher Part One Q5, which the
    // reference snapshot omitted and the independent 2026 review restores, and
    // 2024 Higher Part One Q5 and 2023 Higher Part One Q2 (Volcanic Activity),
    // which the reference tagged only with a new-course topic (not examinable
    // before 2028) and the independent 2024 and 2023 reviews file under
    // earthquakes and volcanoes; and from the 2022 Higher review, Part One Q1
    // (plate tectonics, again new-course only in the reference) and options
    // 14, 15, 17, 18, 20, 21, 23 and 24, which the reference omitted; and from
    // the 2021 Higher review, Part One Q1, Q6 and Q7, and the 2021 Ordinary
    // review, Part One Q6, Q7 and Q8, which it also omitted; and from the
    // 2020 Higher review, Part One Q3, Q6, Q7, Q8 and Q9 (omitted) and Q1
    // (new-course only in the reference), and the 2020 Ordinary review, Part
    // One Q5, Q6, Q7 and Q12 (omitted). The 2015-2019 Higher and
    // Ordinary reviews add topics to the Part Two questions already filed (24
    // and 12 a sitting). That makes 1,345; and since 2026-10-23 every 2010-2019
    // shared booklet also files its twelve Part One questions as their own
    // questions (n = 1000 + printed number), in English and in the Irish
    // edition's mirror: + 240 + 240. Each carded deferred sitting adds its 36 printed questions
    // (12 Part One, 24 Part Two), mapped under the deferred sitting and under its booklet's file id:
    // 2022-2025 Higher, + 72 each.
    expect(examQuestionTopicMappingsForSubject('geography')).toHaveLength(1825 + 72 * 4);
    const taxonomyById = new Map(taxonomy.topics.map(topic => [topic.id, topic]));
    for (const paper of papers) {
      for (const question of paper.q) {
        const ids = expectFiledAndGetArchiveIds(paper, question);
        expect(ids.length, `${paper.year} ${paper.level} ${paper.lang} Q${question.n}`)
          .toBeGreaterThan(0);
        expect(ids.every(id => taxonomyById.get(id)?.course === 'old')).toBe(true);
      }
    }
  });
});

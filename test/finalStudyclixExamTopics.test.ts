/**
 * @license
 * SPDX-License-Identifier: Apache-2.0
 *
 * Final three whole-subject StudyClix hierarchy migrations.
 */

import { archiveTopicIds, expectFiledQuestion } from './atlasFilingAssertions';
import { physicalEducationTask, withPhysicalEducationAtlasTasks } from '../components/PaperTrail/physicalEducationTasks';
import { beforeAll, describe, expect, it } from 'vitest';
import { atlasHeadings, loadAllAtlasModels } from '../components/PaperTrail/atlasModel';
import { CURRICULUM } from '../curriculum';
import homeReference from '../data/examTopics/home-economics.json';
import homeCrosswalk from '../data/examTopics/home-economics-s-and-s-curriculum-crosswalk.json';
import mathsReference from '../data/examTopics/mathematics.json';
import mathsCrosswalk from '../data/examTopics/mathematics-curriculum-crosswalk.json';
import peReference from '../data/examTopics/physical-education.json';
import peCrosswalk from '../data/examTopics/physical-education-curriculum-crosswalk.json';
import { PAPER_TOPIC_TAGS } from '../data/paperTrail/topicTags';
import { topicsForSubject } from '../components/PaperTrail/topics';
import {
  curriculumNodeIdsForExamTopic,
  examQuestionTopicMappingsForSubject,
  examTopicTaxonomyFor,
  type ExamTopicTaxonomy,
} from '../data/examTopics/registry';
import { resolveCurriculumSpecification } from '../curriculumRegistry';

const expectEveryExistingCardMapped = (
  subjectId: string,
  expectedPapers: number,
  expectedPhysicalCards: number,
  expectedLogicalMappings: number,
  taxonomy: ExamTopicTaxonomy,
) => {
  const papers = PAPER_TOPIC_TAGS.filter(paper => paper.subjectId === subjectId);
  expect(papers).toHaveLength(expectedPapers);
  expect(papers.reduce((sum, paper) => sum + paper.q.length, 0)).toBe(expectedPhysicalCards);
  expect(examQuestionTopicMappingsForSubject(subjectId)).toHaveLength(expectedLogicalMappings);
  const taxonomyIds = new Set(taxonomy.topics.map(topic => topic.id));
  // A numbered PE anchor can represent several independently filed tasks.
  // Check those exact card IDs in Atlas, and preserve the original anchor audit below.
  const current = subjectId === 'physical-education' ? withPhysicalEducationAtlasTasks(papers) : papers;
  for (const paper of current) {
    for (const question of paper.q) {
      const task = physicalEducationTask({ ...paper, n: question.n });
      expectFiledQuestion(paper, question, task?.cardId);
    }
  }
  for (const paper of papers) {
    for (const question of paper.q) {
      const ids = archiveTopicIds(paper, question);
      expect(ids.length, `${paper.year} ${paper.level} ${paper.lang} ${paper.paperKey} Q${question.n}`)
        .toBeGreaterThan(0);
      expect(ids.filter(id => !taxonomyIds.has(id))).toEqual([]);
    }
  }
};

// The single model (Alex, 18 Nov 2026): the Atlas files each part by what it asks under one heading list.
beforeAll(() => loadAllAtlasModels());

describe('Home Economics exam-topic registry', () => {
  const taxonomy = examTopicTaxonomyFor('home-economics-s-and-s')!;
  const referenceTopics = [
    ...homeReference.variants.higher.topics,
    ...homeReference.variants.ordinary.topics,
  ];

  it('pins and reconciles the exact 54-topic two-level hierarchy', () => {
    expect(taxonomy.groups).toEqual([
      {
        id: 'home-economics-s-and-s-higher',
        label: 'Higher Level',
        level: 'higher',
        topicIds: homeReference.variants.higher.topics.map(topic => topic.id),
      },
      {
        id: 'home-economics-s-and-s-ordinary',
        label: 'Ordinary Level',
        level: 'ordinary',
        topicIds: homeReference.variants.ordinary.topics.map(topic => topic.id),
      },
    ]);
    expect(taxonomy.topics.map(topic => [topic.id, topic.label, topic.sourcePath]))
      .toEqual(referenceTopics.map(topic => [topic.id, topic.label, topic.sourcePath]));
    expect(homeReference.totals).toEqual({
      reported: 2901,
      state: 1561,
      mock: 1340,
      providerSample: 0,
      sourceLabelConflicts: 0,
    });
    expect(referenceTopics.reduce((sum, topic) => sum + topic.reportedQuestionCount, 0)).toBe(2901);
    expect(topicsForSubject('home-economics-s-and-s')).toHaveLength(60);
  });

  it('bridges every shelf to Home Economics curriculum and preserves every card', () => {
    const canonicalIds = new Set(
      CURRICULUM.find(subject => subject.id === 'home-economics')!
        .strands.flatMap(strand => strand.subtopics.map(topic => topic.id)),
    );
    expect(Object.keys(homeCrosswalk)).toHaveLength(54);
    for (const topic of taxonomy.topics) {
      const ids = curriculumNodeIdsForExamTopic(topic.id);
      expect(ids).toEqual(homeCrosswalk[topic.id as keyof typeof homeCrosswalk]);
      expect(ids.length).toBeGreaterThan(0);
      expect(ids.filter(id => !canonicalIds.has(id))).toEqual([]);
    }
    // Four source-reviewed 2025 Higher Section C groups now have their own anchors.
    expectEveryExistingCardMapped('home-economics-s-and-s', 76, 986, 1014, taxonomy);
  });
});

describe('Mathematics exam-topic registry', () => {
  const taxonomy = examTopicTaxonomyFor('mathematics')!;
  const referenceTopics = [
    ...mathsReference.variants.higher.topics,
    ...mathsReference.variants.ordinary.topics,
    ...mathsReference.variants.foundation.topics,
  ];

  it('pins and reconciles all Higher, Ordinary and Foundation topics', () => {
    expect(taxonomy.groups.map(group => [group.id, group.label, group.level])).toEqual([
      ['mathematics-higher', 'Higher Level', 'higher'],
      ['mathematics-ordinary', 'Ordinary Level', 'ordinary'],
      ['mathematics-foundation', 'Foundation Level', 'foundation'],
    ]);
    // The 55 captured topics, then NextStepUni's own Higher "Number Systems" heading (19 Nov 2026 ruling: as
    // Ordinary's and the syllabus's 3.1; the single model files the irrational proofs, surds and plain arithmetic there).
    expect(taxonomy.topics.slice(0, 55).map(topic => [topic.id, topic.label, topic.sourcePath]))
      .toEqual(referenceTopics.map(topic => [topic.id, topic.label, topic.sourcePath]));
    expect(taxonomy.topics.slice(55).map(topic => [topic.id, topic.label, topic.level, topic.referenceUnavailable]))
      .toEqual([['mathematics-higher-number-systems', 'Number Systems', 'higher', true]]);
    expect(mathsReference.totals).toEqual({
      reported: 2946,
      state: 1768,
      mock: 1178,
      providerSample: 0,
      sourceLabelConflicts: 0,
    });
    expect(referenceTopics).toHaveLength(55);
    expect(topicsForSubject('mathematics')).toHaveLength(75);
  });

  it('bridges every shelf to Mathematics curriculum and preserves every card', () => {
    const canonicalIds = new Set(
      CURRICULUM.find(subject => subject.id === 'mathematics')!
        .strands.flatMap(strand => strand.subtopics.map(topic => topic.id)),
    );
    expect(Object.keys(mathsCrosswalk)).toHaveLength(56);
    for (const topic of taxonomy.topics) {
      const ids = curriculumNodeIdsForExamTopic(topic.id);
      expect(ids).toEqual(mathsCrosswalk[topic.id as keyof typeof mathsCrosswalk]);
      expect(ids.length).toBeGreaterThan(0);
      expect(ids.filter(id => !canonicalIds.has(id))).toEqual([]);
    }
    // Includes the independently reviewed main, Project Maths and deferred
    // booklet mappings, plus the preserved 2011 single-slot aliases. The
    // source-ledger/served-card/Atlas reconciliation is exercised separately
    // by mathematicsEnglishScope; the 140 papers and 1,281 anchors remain.
    expectEveryExistingCardMapped('mathematics', 140, 1281, 2091, taxonomy);
  });
});

describe('Physical Education exam-topic registry', () => {
  const taxonomy = examTopicTaxonomyFor('physical-education')!;
  const variants = ['higher', 'ordinary', 'higher-new-course', 'ordinary-new-course'] as const;
  const referenceTopics = variants.flatMap(variant => peReference.variants[variant].topics);

  it('pins all 88 outgoing and replacement-course topics and their nested groups', () => {
    const expectedGroups = variants.flatMap((variant) => {
      const source = peReference.variants[variant];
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
            id: `physical-education-${variant}`,
            label: source.label,
            level,
            course,
            topicIds: source.topics.map(topic => topic.id),
          }];
    });
    expect(taxonomy.groups).toEqual(expectedGroups);
    expect(taxonomy.groups).toHaveLength(8);
    expect(taxonomy.topics.map(topic => [topic.id, topic.label, topic.sourcePath]))
      .toEqual(referenceTopics.map(topic => [topic.id, topic.label, topic.sourcePath]));
    expect(referenceTopics).toHaveLength(88);
    // One list: the course examined in June 2027.
    expect(topicsForSubject('physical-education').map(topic => topic.subtopicId).sort())
      .toEqual(atlasHeadings('physical-education')!.map(topic => topic.id).sort());
    expect(topicsForSubject('physical-education')).toHaveLength(20);
  });

  it('reconciles every reachable page and records both broken reference pages honestly', () => {
    expect(peReference.totals).toEqual({
      reported: 1803,
      state: 1265,
      mock: 538,
      providerSample: 0,
      sourceLabelConflicts: 0,
      sourceUnavailableTopics: 2,
    });
    const unavailable = referenceTopics.filter(
      (topic): topic is typeof topic & { sourceUnavailable: string } =>
        'sourceUnavailable' in topic && typeof topic.sourceUnavailable === 'string',
    );
    expect(unavailable).toHaveLength(2);
    expect(unavailable.map(topic => topic.id)).toEqual([
      'physical-education-higher-new-course-21-apply-the-components-of-fitness-in-terms-of-physical-activity-performance',
      'physical-education-ordinary-new-course-21-apply-the-components-of-fitness-in-terms-of-physical-activity-performance',
    ]);
    expect(unavailable.every(topic => topic.sourceUnavailable.includes('HTTP 500'))).toBe(true);
    expect(taxonomy.topics.filter(topic => topic.referenceUnavailable)).toHaveLength(2);
    expect(referenceTopics.filter(topic => !('sourceUnavailable' in topic)).every(topic => (
      topic.officialQuestionHeadings.length
      + topic.mockQuestionCount
      + topic.providerSampleQuestionCount === topic.reportedQuestionCount
    ))).toBe(true);
  });

  it('keeps outgoing and 2028 curriculum bridges separate and preserves every card', () => {
    const outgoingIds = new Set(
      CURRICULUM.find(subject => subject.id === 'physical-education')!
        .strands.flatMap(strand => strand.subtopics.map(topic => topic.id)),
    );
    const replacement = resolveCurriculumSpecification('physical-education', 2028)!;
    const replacementIds = new Set(replacement.groups.map(group => group.id));
    expect(replacement.id).toBe('physical-education:2028');
    expect(replacement.coverageNodeLevel).toBe('group');
    expect(Object.keys(peCrosswalk)).toHaveLength(88);
    for (const topic of taxonomy.topics) {
      const ids = curriculumNodeIdsForExamTopic(topic.id);
      expect(ids).toEqual(peCrosswalk[topic.id as keyof typeof peCrosswalk]);
      expect(ids.length).toBeGreaterThan(0);
      const validIds = topic.course === 'new' ? replacementIds : outgoingIds;
      expect(ids.filter(id => !validIds.has(id))).toEqual([]);
    }
    expectEveryExistingCardMapped('physical-education', 16, 286, 429, taxonomy);
    expect(examQuestionTopicMappingsForSubject('physical-education').every(mapping => (
      mapping.topicIds.every(id => taxonomy.topics.find(topic => topic.id === id)?.course === 'old')
    ))).toBe(true);
  });
});

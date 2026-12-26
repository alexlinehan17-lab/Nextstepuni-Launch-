/**
 * @license
 * SPDX-License-Identifier: Apache-2.0
 *
 * French reference-parity, complete SEC corpus and preservation gates.
 */

import fs from 'node:fs';
import path from 'node:path';
import { beforeAll, describe, expect, it } from 'vitest';
import { loadAtlasModel } from '../components/PaperTrail/atlasModel';
import { archiveTopicIds, expectFiledQuestion } from './atlasFilingAssertions';
import { CURRICULUM } from '../curriculum';
import frenchReference from '../data/examTopics/french.json';
import frenchCrosswalk from '../data/examTopics/french-local-crosswalk.json';
import curriculumCrosswalk from '../data/examTopics/french-curriculum-crosswalk.json';
import preservationBaseline from './fixtures/frenchTopicQuestionBaseline.json';
import { PAPER_TOPIC_TAGS } from '../data/paperTrail/topicTags';
import {
  strandsFor,
  subjectAtlasStats,
  topicsForPaper,
  topicsForSubject,
} from '../components/PaperTrail/topics';
import { paperRegionFor } from '../components/PaperTrail/paperRegion';
import { isAnswerMap } from '../components/PaperTrail/vaultResolve';
import {
  curriculumNodeIdsForExamTopic,
  examQuestionPartReferencesForSubject,
  examTopicIdsForQuestion,
  examTopicTaxonomyFor,
} from '../data/examTopics/registry';

type Baseline = Array<{
  level: 'higher' | 'ordinary';
  lang: 'ev' | 'iv';
  year: number;
  fileid: string;
  paperKey: string;
  questions: Array<{ n: string; primary: string; secondary?: string }>;
}>;

const ROOT = process.cwd();
const baseline = preservationBaseline as Baseline;
const referenceTopics = Object.values(frenchReference.variants).flatMap(variant => variant.topics);
const paperIdentity = (paper: { level: string; lang: string; year: number; fileid: string }) => (
  `${paper.level}|${paper.lang}|${paper.year}|${paper.fileid}`
);

beforeAll(() => loadAtlasModel('french'));

describe('French exam-topic registry', () => {
  const taxonomy = examTopicTaxonomyFor('french')!;

  it('pins both exact flat reference menus', () => {
    expect(taxonomy).not.toBeNull();
    expect(taxonomy.groups.map(group => ({ label: group.label, level: group.level }))).toEqual([
      { label: 'Higher Level', level: 'higher' },
      { label: 'Ordinary Level', level: 'ordinary' },
    ]);
    expect(taxonomy.groups[0].topicIds).toEqual(frenchReference.variants.higher.topics.map(t => t.id));
    expect(taxonomy.groups[1].topicIds).toEqual(frenchReference.variants.ordinary.topics.map(t => t.id));
    expect(taxonomy.topics.map(topic => topic.id)).toEqual(referenceTopics.map(topic => topic.id));
    expect(taxonomy.topics.map(topic => topic.label)).toEqual(referenceTopics.map(topic => topic.label));
    expect(taxonomy.topics.map(topic => topic.sourcePath)).toEqual(referenceTopics.map(topic => topic.sourcePath));
    expect(topicsForSubject('french')).toHaveLength(25);
    expect(strandsFor('french', topicsForSubject('french').map(topic => topic.subtopicId)).map(group => group.name))
      .toEqual(['Assessment', 'Basic Communicative Proficiency', 'Language Awareness', 'Cultural Awareness']);
  });

  it('bridges every practice topic to official French curriculum nodes', () => {
    const canonicalIds = new Set(
      CURRICULUM
        .find(subject => subject.id === 'french')!
        .strands.flatMap(strand => strand.subtopics.map(topic => topic.id)),
    );
    expect(Object.keys(curriculumCrosswalk)).toHaveLength(33);
    for (const topic of taxonomy.topics) {
      const ids = curriculumNodeIdsForExamTopic(topic.id);
      expect(ids, topic.id).toEqual(curriculumCrosswalk[topic.id as keyof typeof curriculumCrosswalk]);
      expect(ids.length, topic.id).toBeGreaterThan(0);
      expect(ids.filter(id => !canonicalIds.has(id)), topic.id).toEqual([]);
    }
  });

  it('reconciles all 739 official associations at an explicit source boundary', () => {
    expect(frenchCrosswalk.summary).toMatchObject({
      referenceTopics: 33,
      referenceReportedAssociations: 1244,
      referenceOfficialAssociations: 739,
      referenceMockAssociations: 505,
      referenceProviderSampleAssociations: 0,
      // 20 passages were re-typed from their printed SEC source attribution
      // (french-reading-review.json): 19 headings become audited anomalies and
      // 2014 HL archive marker 11 (passage 1's opinion question) leaves the
      // passage-2 heading. 505 → 486 matched, 992 → 922 card links.
      matchedAssociations: 486,
      referenceAnomalyAssociations: 19,
      sourceBlockedAssociations: 234,
      sourceBlockedByReason: { preCorpus: 170, deferred: 60, oralMaterial: 4 },
      matchedLocalCardLinks: 922,
    });
    const anomalies = frenchCrosswalk.associations.filter(item => item.resolution === 'reference-anomaly');
    expect(anomalies).toHaveLength(19);
    expect(anomalies.every(item => 'reason' in item && /^Reviewed SEC source: \S/.test(item.reason as string))).toBe(true);
    expect(frenchCrosswalk.policy.excludedContent).toContain('No commercial mock question');
    const blocked = frenchCrosswalk.associations.filter(item => item.resolution === 'source-blocked');
    expect(blocked).toHaveLength(234);
    expect(blocked.every(item => 'reason' in item && item.reason.length > 0)).toBe(true);
  });

  it('retains every factual heading as part-aware reference metadata', () => {
    const references = examQuestionPartReferencesForSubject('french');
    const expected = referenceTopics.flatMap(topic => (
      topic.officialQuestionHeadings.map(heading => `${topic.id}|${heading}`)
    )).sort();
    const actual = [...new Set(references.map(reference => (
      `${reference.topicId}|${reference.subdivision}`
    )))].sort();
    // Anomalies keep one passage-level reference instead of per-question rows.
    expect(references).toHaveLength(1175);
    expect(actual).toEqual(expected);
    expect(references.filter(reference => reference.sitting === 'deferred')).toHaveLength(60);
    expect(references.filter(reference => reference.paperKey === 'oral')).toHaveLength(4);
  });

  it('preserves all 20 frozen variants and every original card and tag verbatim', () => {
    expect(baseline).toHaveLength(20);
    expect(baseline.reduce((sum, paper) => sum + paper.questions.length, 0)).toBe(278);
    for (const expected of baseline) {
      const live = topicsForPaper('french', expected.year, expected.level, expected.lang, expected.fileid);
      expect(live, paperIdentity(expected)).not.toBeNull();
      expect(live!.paperKey).toBe(expected.paperKey);
      for (const question of expected.questions) {
        expect(live!.q, `${paperIdentity(expected)} Q${question.n}`).toContainEqual(question);
      }
    }
  });

  it('adds every reviewed sidecar and the verified missing reading and writing cards', () => {
    const papers = PAPER_TOPIC_TAGS.filter(paper => paper.subjectId === 'french');
    expect(frenchCrosswalk.summary).toMatchObject({
      localPaperVariants: 98,
      localPhysicalMappings: 1423,
      distinctStudentFacingQuestions: 1003,
      referenceMappedLocalQuestions: 874,
      retainedLocalQuestions: 549,
      hostedPaperAnchorMaps: 98,
      preservedBaselineVariants: 20,
      preservedBaselineCards: 278,
      newlyAddedPaperVariants: 78,
      newlyAddedPhysicalMappings: 1145,
    });
    // June's 98 variants, then the written paper of each carded deferred sitting (2022 and 2023, both levels):
    // its questions and each reviewed card's task beneath them (scripts/paper-trail/french_deferred.py).
    const deferred = papers.filter(paper => paper.fileid.endsWith('-deferred.pdf'));
    expect(papers).toHaveLength(98 + 4);
    expect(deferred.map(paper => `${paper.year} ${paper.fileid} ${paper.q.length}`).sort()).toEqual([
      '2022 LC010ALP000BV-deferred.pdf 31', '2022 LC010GLP000BV-deferred.pdf 60',
      '2023 LC010ALP000BV-deferred.pdf 32', '2023 LC010GLP000BV-deferred.pdf 59',
    ]);
    expect(papers.reduce((sum, paper) => sum + paper.q.length, 0)).toBe(1423 + 31 + 60 + 32 + 59);
    expect(new Set(papers.map(paper => paper.year)))
      .toEqual(new Set(Array.from({ length: 17 }, (_, index) => 2010 + index)));

    expect(topicsForPaper('french', 2015, 'ordinary', 'ev', 'LC010GLP000EV.pdf')?.q)
      .toContainEqual({ n: 'A4', primary: 'french-5-1' });
    const ordinary2019 = topicsForPaper('french', 2019, 'ordinary', 'ev', 'LC010GLP000BV.pdf')!.q;
    expect(ordinary2019).toHaveLength(63);
    expect(ordinary2019.slice(0, 10).map(question => question.n))
      .toEqual(['A1', 'A2', 'A3', 'A4', 'B1A', 'B1B', 'B2A', 'B2B', 'B3A', 'B3B']);
    expect(ordinary2019.slice(10).map(question => question.n)).toEqual([
      ...[1, 2, 3, 4, 5].map(field => `B1B-field-${field}`),
      'B1B-route-6789', 'B2A-route-123', 'B2B-route-123', 'B3A-route-123', 'B3B-route-123',
      ...['a', 'b', 'c', 'd'].map(letter => `A1-Q1-${letter}`),
      ...[2, 3, 4, 5, 6].map(item => `A1-Q${item}`),
      ...[2, 3, 4].flatMap(rc => Array.from({ length: 8 }, (_, index) => `A${rc}-Q${index + 1}`)),
      ...Array.from({ length: 10 }, (_, index) => `B1A-gap-${index + 1}`),
    ]);
  });

  it('classifies every physical card into same-level reference buckets', () => {
    const topics = new Map(taxonomy.topics.map(topic => [topic.id, topic]));
    const papers = PAPER_TOPIC_TAGS.filter(paper => paper.subjectId === 'french');
    for (const paper of papers) {
      for (const question of paper.q) {
        expectFiledQuestion(paper, question);
        const ids = archiveTopicIds(paper, question);
        expect(ids.length, `${paperIdentity(paper)} Q${question.n}`).toBeGreaterThan(0);
        expect(ids.every(id => topics.get(id)?.level === paper.level), (
          `${paperIdentity(paper)} Q${question.n}: ${ids.join(', ')}`
        )).toBe(true);
      }
    }
  });

  it('keeps written, aural, restored and reference-omitted task identities honest', () => {
    expect(examTopicIdsForQuestion(
      'french', 'higher', 2026, 'main', '1', 'single', 'ev', 'LC010ALP000BV.pdf',
    )).toEqual(['french-higher-newspapermagazine-comprehension']);
    expect(examTopicIdsForQuestion(
      'french', 'higher', 2026, 'main', '1', 'aural', 'ev', 'LC010ALPA00BV.pdf',
    )).toEqual(['french-higher-aural-conversation']);
    expect(examTopicIdsForQuestion(
      'french', 'ordinary', 2019, 'main', 'A1', 'single', 'ev', 'LC010GLP000BV.pdf',
    )).toEqual(['french-ordinary-reading-comprehension-other-website-magazine-extracts']);
    expect(examTopicIdsForQuestion(
      'french', 'ordinary', 2026, 'main', 'B1B', 'single', 'ev', 'LC010GLP000BV.pdf',
    )).toEqual(['french-ordinary-fill-in-a-form']);
    expect(examTopicIdsForQuestion(
      'french', 'higher', 2010, 'main', 'B1A', 'single', 'ev', 'LC010ALP000EV.pdf',
    )).toEqual(['french-higher-written-production-recit']);
  });

  it('ships a finite paper-only fallback for every French archive and reviewed task', () => {
    const papers = PAPER_TOPIC_TAGS.filter(paper => paper.subjectId === 'french');
    for (const paper of papers) {
      const mapPath = path.join(
        ROOT, 'public', 'paper-anchors', String(paper.year), `${paper.fileid}.json`,
      );
      expect(fs.existsSync(mapPath), mapPath).toBe(true);
      const map = JSON.parse(fs.readFileSync(mapPath, 'utf8'));
      expect(isAnswerMap(map), mapPath).toBe(true);
      expect(map.paperOnly, mapPath).toBe(1);
      expect(map.q.map((question: { n: string }) => question.n))
        .toEqual(topicsForPaper('french', paper.year, paper.level, paper.lang, paper.fileid)!.q.map(question => question.n));
      for (const question of map.q) {
        expect(
          paperRegionFor(map.q, question.n, map.maxCropPages ?? 3),
          `${mapPath} Q${question.n}`,
        ).not.toBeNull();
      }
    }
  });

  it('counts 3,120 printed questions once and files each examined skill', () => {
    expect(subjectAtlasStats('french')).toMatchObject({
      // Deduplicate translations and drop 21 distinct page counters from the 3,141 source groups.
      questions: 3120,
      topics: 25,
      yearMin: 2010,
      yearMax: 2026,
    });
    const topics = topicsForSubject('french');
    expect(topics.find(topic => topic.subtopicId === 'french-oral-skill')).toMatchObject({ count: 0, years: 0 });
    for (const skill of ['reading', 'writing', 'listening']) {
      expect(topics.find(topic => topic.subtopicId === 'french-' + skill + '-skill')?.count).toBeGreaterThan(0);
    }
  });

  it('preserves the original reference coverage independently of the course menu', () => {    // Unavailable source categories must remain identifiable on old links.
    const counts = new Map<string, number>();
    for (const paper of PAPER_TOPIC_TAGS.filter(item => item.subjectId === 'french')) {
      for (const question of paper.q) {
        for (const id of archiveTopicIds(paper, question)) counts.set(id, (counts.get(id) ?? 0) + 1);
      }
    }
    const topics = taxonomy.topics.map(({ id }) => ({ subtopicId: id, count: counts.get(id) ?? 0 }));
    expect(topics.filter(topic => topic.count === 0).map(topic => topic.subtopicId).sort())
      .toEqual(['french-higher-oral-exam', 'french-ordinary-oral-exam']);
    expect(topics.find(topic => (
      topic.subtopicId === 'french-higher-newspapermagazine-comprehension'
    ))?.count).toBeGreaterThan(0);
    expect(topics.find(topic => topic.subtopicId === 'french-ordinary-fill-in-a-form')?.count)
      .toBeGreaterThan(0);
  });
});

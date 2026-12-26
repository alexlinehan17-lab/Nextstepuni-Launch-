/**
 * @license
 * SPDX-License-Identifier: Apache-2.0
 *
 * Spanish reference-parity, complete SEC corpus and preservation gates.
 */

import fs from 'node:fs';
import path from 'node:path';
import { beforeAll, describe, expect, it } from 'vitest';
import { loadAtlasModel } from '../components/PaperTrail/atlasModel';
import { archiveTopicIds, expectFiledQuestion } from './atlasFilingAssertions';
import { CURRICULUM } from '../curriculum';
import spanishReference from '../data/examTopics/spanish.json';
import spanishCrosswalk from '../data/examTopics/spanish-local-crosswalk.json';
import curriculumCrosswalk from '../data/examTopics/spanish-curriculum-crosswalk.json';
import preservationBaseline from './fixtures/spanishTopicQuestionBaseline.json';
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
const referenceTopics = Object.values(spanishReference.variants).flatMap(variant => variant.topics);
const historicLiteratureId = 'spanish-higher-prescribed-literature-historic-texts';
const paperIdentity = (paper: { level: string; lang: string; year: number; fileid: string }) => (
  `${paper.level}|${paper.lang}|${paper.year}|${paper.fileid}`
);

beforeAll(() => loadAtlasModel('spanish'));

describe('Spanish exam-topic registry', () => {
  const taxonomy = examTopicTaxonomyFor('spanish')!;

  it('pins all six exact reference shelves plus one preservation-only literature bucket', () => {
    expect(taxonomy).not.toBeNull();
    expect(taxonomy.groups.map(group => ({ id: group.id, label: group.label, level: group.level })))
      .toEqual(Object.entries(spanishReference.variants).flatMap(([level, variant]) => (
        variant.groups.map(group => ({
          id: `spanish-${level}-${group.id}`,
          label: group.label,
          level,
        }))
      )));

    for (const [level, variant] of Object.entries(spanishReference.variants)) {
      for (const group of variant.groups) {
        const expected = variant.topics
          .filter(topic => topic.groupId === group.id)
          .map(topic => topic.id);
        if (level === 'higher' && group.id === 'written') expected.push(historicLiteratureId);
        expect(taxonomy.groups.find(item => item.id === `spanish-${level}-${group.id}`)?.topicIds)
          .toEqual(expected);
      }
    }

    expect(taxonomy.topics.slice(0, 33).map(topic => topic.id))
      .toEqual(referenceTopics.map(topic => topic.id));
    expect(taxonomy.topics.slice(0, 33).map(topic => topic.label))
      .toEqual(referenceTopics.map(topic => topic.label));
    expect(taxonomy.topics.slice(0, 33).map(topic => topic.sourcePath))
      .toEqual(referenceTopics.map(topic => topic.sourcePath));
    expect(taxonomy.topics.at(-1)).toMatchObject({
      id: historicLiteratureId,
      label: 'Prescribed Literature (Historic Texts)',
      level: 'higher',
    });
    expect(topicsForSubject('spanish')).toHaveLength(25);
    expect(strandsFor('spanish', topicsForSubject('spanish').map(topic => topic.subtopicId)).map(group => group.name))
      .toEqual(['Assessment', 'Basic Communicative Proficiency', 'Language Awareness', 'Cultural Awareness']);
  });

  it('bridges every practice topic to official Spanish curriculum nodes', () => {
    const canonicalIds = new Set(
      CURRICULUM
        .find(subject => subject.id === 'spanish')!
        .strands.flatMap(strand => strand.subtopics.map(topic => topic.id)),
    );
    expect(Object.keys(curriculumCrosswalk)).toHaveLength(34);
    for (const topic of taxonomy.topics) {
      const ids = curriculumNodeIdsForExamTopic(topic.id);
      expect(ids, topic.id).toEqual(curriculumCrosswalk[topic.id as keyof typeof curriculumCrosswalk]);
      expect(ids.length, topic.id).toBeGreaterThan(0);
      expect(ids.filter(id => !canonicalIds.has(id)), topic.id).toEqual([]);
    }
  });

  it('reconciles all 471 official associations at an explicit source boundary', () => {
    expect(spanishCrosswalk.summary).toMatchObject({
      referenceTopics: 33,
      runtimeTopics: 34,
      localExtensionTopics: 1,
      referenceReportedAssociations: 822,
      referenceOfficialAssociations: 471,
      referenceMockAssociations: 351,
      referenceProviderSampleAssociations: 0,
      // The 14 "2022 - Deferred …" headings resolve to the 2022 Higher deferred
      // sitting's own papers since it was carded (2026-11-12).
      matchedAssociations: 411,
      sourceBlockedAssociations: 60,
      sourceBlockedByReason: { preCorpus: 51, oralBooklet: 9 },
      matchedLocalCardLinks: 583,
    });
    expect(spanishCrosswalk.policy.excludedContent).toContain('No commercial mock question');
    const blocked = spanishCrosswalk.associations.filter(item => item.resolution === 'source-blocked');
    expect(blocked).toHaveLength(60);
    expect(blocked.every(item => 'reason' in item && item.reason.length > 0)).toBe(true);
  });

  it('retains every factual heading as file-aware part metadata', () => {
    const references = examQuestionPartReferencesForSubject('spanish');
    const expected = referenceTopics.flatMap(topic => (
      topic.officialQuestionHeadings.map(heading => `${topic.id}|${heading}`)
    )).sort();
    const actual = [...new Set(references.map(reference => (
      `${reference.topicId}|${reference.subdivision}`
    )))].sort();
    expect(references).toHaveLength(643);
    expect(actual).toEqual(expected);
    expect(references.filter(reference => reference.fileid)).toHaveLength(563);
    expect(references.filter(reference => reference.paperKey === 'single')).toHaveLength(634);
    expect(references.filter(reference => reference.paperKey === 'oral')).toHaveLength(9);
    // The 14 deferred headings now name the deferred papers' own questions.
    expect(references.filter(reference => reference.sitting === 'deferred')).toHaveLength(20);
  });

  it('preserves all 124 frozen variants and every original card and tag verbatim', () => {
    expect(baseline).toHaveLength(124);
    expect(baseline.reduce((sum, paper) => sum + paper.questions.length, 0)).toBe(909);
    for (const expected of baseline) {
      const live = topicsForPaper('spanish', expected.year, expected.level, expected.lang, expected.fileid);
      expect(live, paperIdentity(expected)).not.toBeNull();
      expect(live!.paperKey).toBe(expected.paperKey);
      for (const question of expected.questions) {
        expect(live!.q, `${paperIdentity(expected)} Q${question.n}`).toContainEqual(question);
      }
    }
  });

  it('adds every reviewed sidecar, 2026 and the missing Ordinary writing choices', () => {
    const papers = PAPER_TOPIC_TAGS.filter(paper => paper.subjectId === 'spanish');
    expect(spanishCrosswalk.summary).toMatchObject({
      localPaperVariants: 138,
      // +2 (2026-11-12): the 2022 Higher deferred sitting's written and
      // listening papers ("…-deferred.pdf"), 17 and 7 questions.
      // +8 (2026-11-12): Higher B5 and C2 for 2020 and 2026, both editions;
      // +2: 2020 Higher A1b4 (journalistic Q4), both editions.
      // +5: 2019 Higher B5 and C2, both editions, and A1b4 (English edition).
      // +6: 2018 Higher B5, C2 and A1b4, both editions.
      // +6: 2017 Higher B5, C2 and A1b4, both editions.
      // +5: 2016 Higher B5 and C2, both editions, and A1b4 (English edition).
      // +5: 2015 Higher B5 and C2, both editions, and A1b4 (English edition).
      // +6: 2014 Higher B5, C2 and A1b4, both editions.
      // +5: 2013 Higher B5 and C2, both editions, and A1b4 (English edition).
      // +6: 2012 Higher B5, C2 and A1b4, both editions.
      localPhysicalMappings: 1268,
      distinctStudentFacingQuestions: 689,
      referenceMappedLocalQuestions: 479,
      retainedLocalQuestions: 789,
      hostedPaperAnchorMaps: 138,
      preservedBaselineVariants: 124,
      preservedBaselineCards: 909,
      newlyAddedPaperVariants: 14,
      newlyAddedPhysicalMappings: 359,
    });
    expect(papers).toHaveLength(138);
    expect(papers.reduce((sum, paper) => sum + paper.q.length, 0)).toBe(1268);
    expect(new Set(papers.map(paper => paper.year)))
      .toEqual(new Set(Array.from({ length: 17 }, (_, index) => 2010 + index)));

    expect(topicsForPaper('spanish', 2020, 'ordinary', 'iv', 'LC012GLP000IV.pdf')?.q.map(q => q.n))
      .toEqual(['1', '2', '3', '4', '5', 'B1', 'B2A', 'B2B']);
    // Higher Section B Q5 and Section C Q2 are cards of their own wherever
    // the Mark Bank has carded the sitting (es_atlas.py files them there).
    for (const year of [2020, 2026, 2025, 2024, 2023, 2022, 2021, 2019, 2018, 2017, 2016, 2015, 2014, 2013, 2012, 2011, 2010]) {
      expect(topicsForPaper('spanish', year, 'higher', 'ev', 'LC012ALP000EV.pdf')?.q)
        .toEqual(expect.arrayContaining([
          { n: 'B5', primary: 'spanish-6-0' },
          { n: 'C2', primary: 'spanish-6-3', secondary: 'spanish-6-4' },
        ]));
    }
    expect(topicsForPaper('spanish', 2026, 'ordinary', 'ev', 'LC012GLP000EV.pdf')?.q)
      .toEqual(expect.arrayContaining([
        { n: 'B1', primary: 'spanish-6-2' },
        { n: 'B2A', primary: 'spanish-6-4' },
        { n: 'B2B', primary: 'spanish-6-3' },
      ]));
  });

  it('classifies every physical card into same-level reference or preservation buckets', () => {
    const topics = new Map(taxonomy.topics.map(topic => [topic.id, topic]));
    const papers = PAPER_TOPIC_TAGS.filter(paper => paper.subjectId === 'spanish');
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

  it('keeps written, aural, current literature and historic literature identities honest', () => {
    const written = examTopicIdsForQuestion(
      'spanish', 'higher', 2026, 'main', '1', 'single', 'ev', 'LC012ALP000EV.pdf',
    );
    const aural = examTopicIdsForQuestion(
      'spanish', 'higher', 2026, 'main', '1', 'single', 'ev', 'LC012ALPA00EV.pdf',
    );
    expect(written).toEqual(['spanish-higher-prescribed-literature-ana-alcolea-el-medallon-perdido']);
    expect(aural).toEqual(['spanish-higher-aural-anuncio-announcement']);
    expect(written).not.toEqual(aural);
    expect(examTopicIdsForQuestion(
      'spanish', 'higher', 2025, 'main', '1', 'single', 'ev', 'LC012ALP000EV.pdf',
    )).toEqual([historicLiteratureId]);
    expect(examTopicIdsForQuestion(
      'spanish', 'ordinary', 2020, 'main', 'B1', 'single', 'iv', 'LC012GLP000IV.pdf',
    )).toEqual(['spanish-ordinary-write-a-letteremail']);
    expect(examTopicIdsForQuestion(
      'spanish', 'ordinary', 2020, 'main', 'B2A', 'single', 'iv', 'LC012GLP000IV.pdf',
    )).toEqual(['spanish-ordinary-write-a-note']);
    expect(examTopicIdsForQuestion(
      'spanish', 'ordinary', 2020, 'main', 'B2B', 'single', 'iv', 'LC012GLP000IV.pdf',
    )).toEqual(['spanish-ordinary-write-a-diary-entry']);
  });

  it('ships a finite paper-only fallback for all 1,268 cards', () => {
    const papers = PAPER_TOPIC_TAGS.filter(paper => paper.subjectId === 'spanish');
    for (const paper of papers) {
      const mapPath = path.join(
        ROOT, 'public', 'paper-anchors', String(paper.year), `${paper.fileid}.json`,
      );
      expect(fs.existsSync(mapPath), mapPath).toBe(true);
      const map = JSON.parse(fs.readFileSync(mapPath, 'utf8'));
      expect(isAnswerMap(map), mapPath).toBe(true);
      expect(map.paperOnly, mapPath).toBe(1);
      expect(map.q.map((question: { n: string }) => question.n))
        .toEqual(paper.q.map(question => question.n));
      for (const question of map.q) {
        expect(
          paperRegionFor(map.q, question.n, map.maxCropPages ?? 3),
          `${mapPath} Q${question.n}`,
        ).not.toBeNull();
      }
    }
  });

  it('counts 689 printed questions once and files each examined skill', () => {
    expect(subjectAtlasStats('spanish')).toMatchObject({
      questions: 689,
      topics: 25,
      yearMin: 2010,
      yearMax: 2026,
    });
    const topics = topicsForSubject('spanish');
    expect(topics.find(topic => topic.subtopicId === 'spanish-oral-skill')).toMatchObject({ count: 0, years: 0 });
    for (const skill of ['reading', 'writing', 'listening']) {
      expect(topics.find(topic => topic.subtopicId === 'spanish-' + skill + '-skill')?.count).toBeGreaterThan(0);
    }
  });

  it('preserves the original reference coverage independently of the course menu', () => {    // Unavailable source categories must remain identifiable on old links.
    const counts = new Map<string, number>();
    for (const paper of PAPER_TOPIC_TAGS.filter(item => item.subjectId === 'spanish')) {
      for (const question of paper.q) {
        for (const id of archiveTopicIds(paper, question)) counts.set(id, (counts.get(id) ?? 0) + 1);
      }
    }
    const topics = taxonomy.topics.map(({ id }) => ({ subtopicId: id, count: counts.get(id) ?? 0 }));
    const empty = topics.filter(topic => topic.count === 0).map(topic => topic.subtopicId).sort();
    expect(empty).toEqual([
      'spanish-higher-oral-exam',
      'spanish-higher-role-play-1-alojamiento',
      'spanish-higher-role-play-2-el-portatil-roto',
      'spanish-higher-role-play-3-una-autocaravanacamper',
      'spanish-higher-role-play-4-el-medio-ambiente',
      'spanish-higher-role-play-5-averia-de-coche',
      'spanish-ordinary-oral-exam',
      'spanish-ordinary-role-play-1-alojamiento',
      'spanish-ordinary-role-play-2-el-portatil-roto',
      'spanish-ordinary-role-play-3-una-autocaravanacamper',
      'spanish-ordinary-role-play-4-el-medio-ambiente',
      'spanish-ordinary-role-play-5-averia-de-coche',
    ].sort());
    expect(topics.find(topic => topic.subtopicId === 'spanish-higher-write-a-dialogue')?.count)
      .toBeGreaterThan(0);
    expect(topics.find(topic => topic.subtopicId === 'spanish-ordinary-comprehension')?.count)
      .toBeGreaterThan(0);
  });
});

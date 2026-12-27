/**
 * @license
 * SPDX-License-Identifier: Apache-2.0
 *
 * Irish reference-parity, complete SEC corpus and preservation gates.
 */

import fs from 'node:fs';
import path from 'node:path';
import { beforeAll, describe, expect, it } from 'vitest';
import { expectFiledAndGetArchiveIds } from './atlasFilingAssertions';
import { loadAtlasModel } from '../components/PaperTrail/atlasModel';
import { CURRICULUM } from '../curriculum';
import irishReference from '../data/examTopics/irish.json';
import irishCrosswalk from '../data/examTopics/irish-local-crosswalk.json';
import curriculumCrosswalk from '../data/examTopics/irish-curriculum-crosswalk.json';
import preservationBaseline from './fixtures/irishTopicQuestionBaseline.json';
import { PAPER_TOPIC_TAGS } from '../data/paperTrail/topicTags';
import { reviewedArchiveEntries } from '../components/PaperTrail/indexLookup';
import {
  strandsFor,
  subjectAtlasStats,
  topicsForPaper,
  topicsForSubject,
} from '../components/PaperTrail/topics';
import { paperRegionFor } from '../components/PaperTrail/paperRegion';
import { isAnswerMap, VAULT_PREFER_ANCHORS } from '../components/PaperTrail/vaultResolve';
import {
  curriculumNodeIdsForExamTopic,
  examQuestionPartReferencesForSubject,
  examQuestionTopicMappingsForSubject,
  examTopicIdsForQuestion,
  examTopicTaxonomyFor,
} from '../data/examTopics/registry';
import { IRISH_ATLAS } from './fixtures/irishArchiveProgress';

type IrishLevel = 'higher' | 'ordinary' | 'foundation';
type Baseline = Array<{
  level: IrishLevel;
  lang: 'iv';
  year: number;
  fileid: string;
  paperKey: string;
  questions: Array<{ n: string; primary: string; secondary?: string }>;
}>;

const ROOT = process.cwd();
const baseline = preservationBaseline as Baseline;
const referenceVariants = Object.entries(irishReference.variants) as Array<[
  IrishLevel,
  (typeof irishReference.variants)[keyof typeof irishReference.variants],
]>;
const referenceTopics = referenceVariants.flatMap(([, variant]) => variant.topics);
const paperIdentity = (paper: { level: string; lang: string; year: number; fileid: string }) => (
  `${paper.level}|${paper.lang}|${paper.year}|${paper.fileid}`
);

beforeAll(() => loadAtlasModel('irish'));

describe('Irish exam-topic registry', () => {
  const taxonomy = examTopicTaxonomyFor('irish')!;

  it('pins the exact three reference menus and appends six labelled preservation shelves', () => {
    expect(taxonomy).not.toBeNull();
    expect(taxonomy.groups.map(group => ({ id: group.id, label: group.label, level: group.level })))
      .toEqual([
        { id: 'irish-higher', label: 'Higher Level', level: 'higher' },
        { id: 'irish-ordinary', label: 'Ordinary Level', level: 'ordinary' },
        { id: 'irish-foundation', label: 'Foundation Level', level: 'foundation' },
      ]);
    expect(taxonomy.topics.slice(0, 62).map(topic => topic.id))
      .toEqual(referenceTopics.map(topic => topic.id));
    expect(taxonomy.topics.slice(0, 62).map(topic => topic.label))
      .toEqual(referenceTopics.map(topic => topic.label));
    expect(taxonomy.topics.slice(0, 62).map(topic => topic.sourcePath))
      .toEqual(referenceTopics.map(topic => topic.sourcePath));
    expect(taxonomy.topics.slice(62).map(topic => ({ id: topic.id, label: topic.label })))
      .toEqual([
        {
          id: 'irish-higher-historic-additional-literature',
          label: 'Historic Additional Literature (NextStepUni archive)',
        },
        {
          id: 'irish-foundation-aural-cluastuiscint',
          label: 'Cluastuiscint (NextStepUni archive)',
        },
        {
          id: 'irish-higher-prescribed-prose-archive',
          label: 'Prescribed Prose (NextStepUni archive)',
        },
        {
          id: 'irish-higher-prescribed-poetry-archive',
          label: 'Prescribed Poetry (NextStepUni archive)',
        },
        {
          id: 'irish-ordinary-prescribed-prose-archive',
          label: 'Prescribed Prose (NextStepUni archive)',
        },
        {
          id: 'irish-ordinary-prescribed-poetry-archive',
          label: 'Prescribed Poetry (NextStepUni archive)',
        },
      ]);
    expect(taxonomy.groups.map(group => group.topicIds.length)).toEqual([28, 28, 12]);
  });

  it('orders the current syllabus by level, with the former material last', () => {
    const ids = topicsForSubject('irish').map(topic => topic.subtopicId);
    const strands = strandsFor('irish', ids);
    expect(strands.map(group => group.name)).toEqual([
      'Higher Level · Cuspóirí Múinteoireachta',
      'Higher Level · Topaicí',
      'Higher Level · PRÓS: Gnáthleibhéal agus Ardleibhéal',
      'Higher Level · FILÍOCHT: Gnáthleibhéal agus Ardleibhéal',
      'Higher Level · Prós Breise',
      'Higher Level · Dánta Breise',
      'Ordinary Level · Cuspóirí Múinteoireachta',
      'Ordinary Level · Liosta na dTopaicí',
      'Ordinary Level · PRÓS: Gnáthleibhéal agus Ardleibhéal',
      'Ordinary Level · FILÍOCHT: Gnáthleibhéal agus Ardleibhéal',
      'Foundation Level · CUSPÓIRÍ MÚINTEOIREACHTA',
      'Foundation Level · LIOSTA NA dTOPAICÍ',
      'Former syllabus',
    ]);
    expect(strands.flatMap(group => group.subtopicIds).sort()).toEqual([...ids].sort());
  });

  it('bridges every reference and preservation topic to official Irish curriculum nodes', () => {
    const canonicalIds = new Set(
      CURRICULUM
        .find(subject => subject.id === 'irish')!
        .strands.flatMap(strand => strand.subtopics.map(topic => topic.id)),
    );
    expect(Object.keys(curriculumCrosswalk)).toHaveLength(68);
    for (const topic of taxonomy.topics) {
      const ids = curriculumNodeIdsForExamTopic(topic.id);
      expect(ids, topic.id).toEqual(curriculumCrosswalk[topic.id as keyof typeof curriculumCrosswalk]);
      expect(ids.length, topic.id).toBeGreaterThan(0);
      expect(ids.filter(id => !canonicalIds.has(id)), topic.id).toEqual([]);
    }
  });

  it('reconciles all 842 official headings at an explicit source boundary', () => {
    expect(irishCrosswalk.summary).toMatchObject({
      referenceTopics: 62,
      preservationExtensionTopics: 6,
      runtimeTopics: 68,
      referenceReportedAssociations: 1481,
      referenceOfficialAssociations: 842,
      referenceMockAssociations: 563,
      referenceProviderSampleAssociations: 76,
      // 534 until 2026-11-04: the two Foundation W-4B headings the SEC paper itself files elsewhere
      // (sourceTopicCorrection) are reference anomalies, as other subjects record theirs.
      matchedAssociations: 532,
      sourceBlockedAssociations: 308,
      sourceBlockedByReason: {
        deferred: 91,
        'pre-corpus': 129,
        sample: 28,
        'oral-material': 60,
      },
      referenceAnomalyAssociations: 2,
      matchedLocalCardLinks: 742,
    });
    const anomalies = irishCrosswalk.associations.filter(item => item.resolution === 'reference-anomaly');
    expect(anomalies.map(item => `${item.year} ${item.heading} ${item.topicId}`)).toEqual([
      '2024 2024 - Question 4 - Part B irish-foundation-write-a-letter',
      '2017 2017 - Section 2 - Question 4 - Part b irish-foundation-write-from-pictures',
    ]);
    expect(anomalies.every(item => 'reason' in item && /^StudyClix files this \d{4} foundation heading under .+ SEC \d{4} Foundation PDF page \d+ identifies this task as /.test(String(item.reason)))).toBe(true);
    expect(irishCrosswalk.policy.excludedContent).toContain('No commercial mock question');
    const blocked = irishCrosswalk.associations.filter(item => item.resolution === 'source-blocked');
    expect(blocked).toHaveLength(308);
    expect(blocked.every(item => 'reason' in item && item.reason.length > 0)).toBe(true);
  });

  it('retains every factual reference heading as part-aware metadata', () => {
    const references = examQuestionPartReferencesForSubject('irish');
    const expected = referenceVariants.flatMap(([, variant]) => variant.topics.flatMap(topic => (
      topic.officialQuestionHeadings.map(heading => `${topic.id}|${heading}`)
    ))).sort();
    const actual = [...new Set(references.map(reference => (
      `${reference.topicId}|${reference.subdivision}`
    )))].sort();
    expect(references).toHaveLength(1052);
    expect(actual).toEqual(expected);
    expect(references.filter(reference => reference.sitting === 'deferred')).toHaveLength(91);
    expect(references.filter(reference => reference.sitting === 'sample')).toHaveLength(28);
  });

  it('preserves all 26 frozen variants and every original card and tag verbatim', () => {
    expect(baseline).toHaveLength(26);
    expect(baseline.reduce((sum, paper) => sum + paper.questions.length, 0)).toBe(286);
    for (const expected of baseline) {
      const live = topicsForPaper('irish', expected.year, expected.level, expected.lang, expected.fileid);
      expect(live, paperIdentity(expected)).not.toBeNull();
      expect(live!.paperKey).toBe(expected.paperKey);
      for (const question of expected.questions) {
        expect(live!.q, `${paperIdentity(expected)} Q${question.n}`).toContainEqual(question);
      }
    }
  });

  it('adds every local paper component and every restored section card', () => {
    const papers = PAPER_TOPIC_TAGS.filter(paper => paper.subjectId === 'irish');
    expect(irishCrosswalk.summary).toMatchObject({
      // June's 91 components and the carded deferred papers (two a sitting, irish_deferred.py).
      localPaperVariants: 107,
      localPhysicalMappings: IRISH_ATLAS.questions,
      distinctStudentFacingQuestions: IRISH_ATLAS.questions,
      referenceMappedLocalQuestions: 686,
      retainedLocalQuestions: IRISH_ATLAS.retainedLocalQuestions,
      hostedPaperAnchorMaps: 107,
      preservedBaselineVariants: 26,
      preservedBaselineCards: 286,
      newlyAddedPaperVariants: 81,
      newlyAddedPhysicalMappings: IRISH_ATLAS.newlyAddedPhysicalMappings,
    });
    expect(papers).toHaveLength(107);
    // 2566 until 2026-11-04: decision 5 folds 30 Foundation option entries into their 11 printed tasks,
    // then decision 4 withdraws the three 2022 Higher 3B(a) device entries (2536 -> 2533); each paper reviewed
    // in batch 2 adds its per-question entries (fixtures/irishArchiveProgress.ts).
    expect(papers.reduce((sum, paper) => sum + paper.q.length, 0)).toBe(IRISH_ATLAS.questions);
    expect(new Set(papers.map(paper => paper.year)))
      .toEqual(new Set(Array.from({ length: 17 }, (_, index) => 2010 + index)));
    const indexPapers = reviewedArchiveEntries('irish').flatMap(entry => entry.papers);
    expect(indexPapers).toHaveLength(91);

    // The seven section identities stay first; the reviewed Paper 1 questions
    // and composition titles are additive (23 listening + 9 composition).
    const higher2026P1 = topicsForPaper('irish', 2026, 'higher', 'iv', 'LC001ALP100IV.pdf')?.q.map(q => q.n) ?? [];
    expect(higher2026P1.slice(0, 7)).toEqual(['1', '2', '3', '4', 'W-A', 'W-B', 'W-C']);
    expect(higher2026P1).toHaveLength(7 + 32);
    expect(topicsForPaper('irish', 2026, 'foundation', 'iv', 'LC001BLP100IV.pdf')?.q.map(q => q.n))
      .toContain('R-3C');
    expect(topicsForPaper('irish', 2010, 'higher', 'iv', 'LC001ALP200IV.pdf')?.q.map(q => q.n))
      .toContain('X');
  });

  it('classifies every physical card into same-level practice buckets', () => {
    const topics = new Map(taxonomy.topics.map(topic => [topic.id, topic]));
    const papers = PAPER_TOPIC_TAGS.filter(paper => paper.subjectId === 'irish');
    expect(examQuestionTopicMappingsForSubject('irish').filter(mapping => mapping.lang === 'iv'))
      .toHaveLength(IRISH_ATLAS.questions);
    for (const paper of papers) {
      for (const question of paper.q) {
        const ids = expectFiledAndGetArchiveIds(paper, question);
        expect(ids.length, `${paperIdentity(paper)} Q${question.n}`).toBeGreaterThan(0);
        expect(ids.every(id => topics.get(id)?.level === paper.level), (
          `${paperIdentity(paper)} Q${question.n}: ${ids.join(', ')}`
        )).toBe(true);
        expect(examTopicIdsForQuestion(
          'irish', paper.level, paper.year, 'main', question.n,
          paper.paperKey, paper.lang, paper.fileid,
        )).toEqual(ids);
      }
    }
  });

  it('keeps aural, writing, grammar and preservation identities honest', () => {
    expect(examTopicIdsForQuestion(
      'irish', 'higher', 2026, 'main', '1', 'p1', 'iv', 'LC001ALP100IV.pdf',
    )).toEqual(['irish-higher-aural-fogra-announcement']);
    expect(examTopicIdsForQuestion(
      'irish', 'higher', 2026, 'main', 'W-C', 'p1', 'iv', 'LC001ALP100IV.pdf',
    )).toEqual(['irish-higher-write-a-debate']);
    expect(examTopicIdsForQuestion(
      'irish', 'higher', 2025, 'main', 'W-A', 'p1', 'iv', 'LC001ALP100IV.pdf',
    )).toEqual([
      'irish-higher-write-a-newsmagazine-article',
      'irish-higher-write-an-essay',
    ]);
    expect(examTopicIdsForQuestion(
      'irish', 'higher', 2025, 'main', '6', 'p2', 'iv', 'LC001ALP200IV.pdf',
    )).toEqual(['irish-higher-reading-comprehension', 'irish-higher-grammar']);
    expect(examTopicIdsForQuestion(
      'irish', 'higher', 2025, 'main', 'X', 'p2', 'iv', 'LC001ALP200IV.pdf',
    )).toEqual(['irish-higher-historic-additional-literature']);
    expect(examTopicIdsForQuestion(
      'irish', 'foundation', 2010, 'main', '1', 'single', 'iv', 'LC001BLPA00IV.pdf',
    )).toEqual(['irish-foundation-aural-cluastuiscint']);
    expect(examTopicIdsForQuestion(
      'irish', 'foundation', 2024, 'main', 'W-4B', 'single', 'iv', 'LC001BLP000IV.pdf',
    )).toEqual([
      'irish-foundation-fill-in-a-form',
    ]);
  });

  it('ships a finite paper-only fallback for every card', () => {
    const papers = PAPER_TOPIC_TAGS.filter(paper => paper.subjectId === 'irish');
    expect(VAULT_PREFER_ANCHORS.get('irish')?.('LC001ALP100IV.pdf')).toBe(true);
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

  it('counts current Irish questions separately from the former syllabus', () => {
    expect(subjectAtlasStats('irish')).toMatchObject({
      questions: 4306,
      topics: 128,
      yearMin: 2010,
      yearMax: 2026,
    });
    const topics = topicsForSubject('irish');
    expect(topics).toHaveLength(133);
    expect(topics.filter(topic => topic.count === 0).map(topic => topic.subtopicId)).toEqual([
      'irish-higher-danta-ag-tiomaint-siar',
      'irish-higher-prose-an-bothar-go-santiago',
      'irish-ordinary-prose-an-bothar-go-santiago',
      'irish-higher-prose-an-feileacan-agus-an-crann-ull',
      'irish-ordinary-prose-an-feileacan-agus-an-crann-ull',
      'irish-ordinary-grammar',
      'irish-higher-prose-an-nollaig-thiar',
      'irish-higher-prose-an-tiriseoir',
      'irish-ordinary-prose-an-tiriseoir',
      'irish-higher-danta-anthony-daly',
      'irish-higher-prose-athair',
      'irish-ordinary-prose-athair',
      'irish-higher-prose-blath-na-dtulach',
      'irish-higher-prose-clann-lir',
      'irish-ordinary-prose-clann-lir',
      'irish-higher-prose-coirin-na-dtonn',
      'irish-higher-prose-cuairteoir',
      'irish-ordinary-prose-cuairteoir',
      'irish-higher-prose-deirdre',
      'irish-higher-poetry-deireadh-na-feide',
      'irish-ordinary-poetry-deireadh-na-feide',
      'irish-higher-danta-dijeridiu',
      'irish-higher-poetry-dinit-an-bhroin',
      'irish-ordinary-poetry-dinit-an-bhroin',
      'irish-higher-prose-dordan',
      'irish-higher-danta-eanair-1991',
      'irish-higher-prose-eoinin-na-nean',
      'irish-ordinary-prose-eoinin-na-nean',
      'irish-higher-prose-an-glantoir',
      'irish-ordinary-prose-an-glantoir',
      'irish-higher-poetry-glaoch-abhaile',
      'irish-ordinary-poetry-glaoch-abhaile',
      'irish-higher-poetry-inion',
      'irish-ordinary-poetry-inion',
      'irish-higher-oral-exam',
      'irish-ordinary-oral-exam',
      'irish-foundation-labhairt',
      'irish-foundation-topic-6',
      'irish-higher-danta-tren-bhfearann-breac',
      'irish-ordinary-poetry-uirchill-an-chreagain',
    ]);
  });
});

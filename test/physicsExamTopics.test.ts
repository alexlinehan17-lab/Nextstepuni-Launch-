/**
 * @license
 * SPDX-License-Identifier: Apache-2.0
 *
 * Physics reference hierarchy, overlapping-specification bridge, complete SEC
 * corpus, crop, source-boundary, and task-preservation gates.
 */

import fs from 'node:fs';
import path from 'node:path';
import { beforeAll, describe, expect, it } from 'vitest';
import { expectFiledAndGetArchiveIds } from './atlasFilingAssertions';
import { askRecord, atlasHeadings, loadAllAtlasModels } from '../components/PaperTrail/atlasModel';
import physicsReference from '../data/examTopics/physics.json';
import physicsEvidence from '../data/examTopics/physics-local-crosswalk.json';
import curriculumCrosswalk from '../data/examTopics/physics-curriculum-crosswalk.json';
import reviewedDeferred2023 from '../data/examTopics/physics-2023-deferred-exam-topic-map.json';
import reviewedDeferred2022 from '../data/examTopics/physics-2022-deferred-exam-topic-map.json';
import reviewed2026 from '../data/examTopics/physics-2026-exam-topic-map.json';
import reviewedOmissions from '../data/examTopics/physics-reference-omissions-topic-map.json';
import markBankCoverage from '../scripts/markbank/coverage-baseline.json';
import markBankExclusions from '../scripts/markbank/authoring/exclusions/physics.json';
import { CARDS as higherMarkBankCards } from '../components/MarkBank/cards/physics/higher';
import type { SecQuestionCard } from '../types/markBank';
import { CARDS as ordinaryMarkBankCards } from '../components/MarkBank/cards/physics/ordinary';
import { PAPER_TOPIC_TAGS } from '../data/paperTrail/topicTags';
import {
  browseTopicIdsForQuestion,
  logicalQuestionIdentity,
  questionsForTopics,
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
import { resolveCurriculumSpecification } from '../curriculumRegistry';
import preservationBaseline from './fixtures/physicsTopicQuestionBaseline.json';

const ROOT = process.cwd();
const VARIANTS = [
  'higher-new-course',
  'higher-old-course',
  'ordinary-new-course',
  'ordinary-old-course',
] as const;

type Baseline = Array<{
  level: 'higher' | 'ordinary';
  lang: 'ev' | 'iv';
  year: number;
  fileid: string;
  paperKey: string;
  questions: string[];
}>;

const baseline = preservationBaseline as Baseline;
const referenceTopics = VARIANTS.flatMap(
  variant => physicsReference.variants[variant].topics,
);

// Physics parts are filed by what each asks under the one heading list (single model); load the filing first.
beforeAll(() => loadAllAtlasModels());

describe('Physics exam-topic registry', () => {
  const taxonomy = examTopicTaxonomyFor('physics')!;

  it('pins the exact Higher/Ordinary × New/Old reference hierarchy', () => {
    expect(taxonomy).not.toBeNull();
    expect(taxonomy.groups.map(group => [
      group.label,
      group.level,
      group.course,
    ])).toEqual([
      [
        'Higher Level · New Course · Strand 1: Forces and Motion: Kinematics and Dynamics',
        'higher',
        'new',
      ],
      [
        'Higher Level · New Course · Strand 2: Wave Motion and Energy Transfer',
        'higher',
        'new',
      ],
      [
        'Higher Level · New Course · Strand 3: Electric and Magnetic Fields and Their Interactions',
        'higher',
        'new',
      ],
      [
        'Higher Level · New Course · Strand 4: Modern Physics Atomic and Nuclear',
        'higher',
        'new',
      ],
      ['Higher Level · Old Course', 'higher', 'old'],
      [
        'Ordinary Level · New Course · Strand 1: Forces and Motion: Kinematics and Dynamics',
        'ordinary',
        'new',
      ],
      [
        'Ordinary Level · New Course · Strand 2: Wave Motion and Energy Transfer',
        'ordinary',
        'new',
      ],
      [
        'Ordinary Level · New Course · Strand 3: Electric and Magnetic Fields and Their Interactions',
        'ordinary',
        'new',
      ],
      [
        'Ordinary Level · New Course · Strand 4: Modern Physics Atomic and Nuclear',
        'ordinary',
        'new',
      ],
      [
        'Ordinary Level · New Course · Unifying Strand: The Nature of Science',
        'ordinary',
        'new',
      ],
      ['Ordinary Level · Old Course', 'ordinary', 'old'],
    ]);
    expect(taxonomy.topics.map(topic => topic.id))
      .toEqual(referenceTopics.map(topic => topic.id));
    expect(taxonomy.topics.map(topic => topic.label))
      .toEqual(referenceTopics.map(topic => topic.label));
    // The single model (Alex, 18 Nov 2026): the Atlas shows one list, the new-course headings at both levels.
    const newCourse = taxonomy.topics.filter(topic => topic.course === 'new').map(topic => topic.id).sort();
    expect(newCourse).toHaveLength(53);
    expect(topicsForSubject('physics').map(topic => topic.subtopicId).sort())
      .toEqual(atlasHeadings('physics')!.map(topic => topic.id).sort());
    expect(topicsForSubject('physics')).toHaveLength(65);
  });

  it('bridges every practice bucket to the correct canonical specification', () => {
    const outgoing = resolveCurriculumSpecification('Physics', 2026)!;
    const redeveloped = resolveCurriculumSpecification('Physics', 2027)!;
    const outgoingIds = new Set(
      outgoing.groups.flatMap(group => group.topics.map(topic => topic.id)),
    );
    const redevelopedIds = new Set(
      redeveloped.groups.flatMap(group => group.topics.map(topic => topic.id)),
    );
    expect(Object.keys(curriculumCrosswalk)).toHaveLength(113);
    for (const topic of taxonomy.topics) {
      const ids = curriculumNodeIdsForExamTopic(topic.id);
      expect(ids).toEqual(
        curriculumCrosswalk[topic.id as keyof typeof curriculumCrosswalk],
      );
      const canonicalIds = topic.course === 'new' ? redevelopedIds : outgoingIds;
      expect(ids.length, topic.id).toBeGreaterThan(0);
      expect(ids.filter(id => !canonicalIds.has(id)), topic.id).toEqual([]);
    }
  });

  it('reconciles every listed item without importing commercial content', () => {
    expect(physicsEvidence.summary).toMatchObject({
      referenceTopics: 113,
      referenceReportedAssociations: 4701,
      referenceOfficialAssociations: 2482,
      referenceMockAssociations: 2051,
      referenceProviderSampleAssociations: 168,
      matchedAssociations: 1836,
      sourceBlockedAssociations: 646,
      matchedLogicalCards: 419,
      retainedLocalLogicalCards: 41,
    });
    expect(
      physicsEvidence.summary.referenceOfficialAssociations
      + physicsEvidence.summary.referenceMockAssociations
      + physicsEvidence.summary.referenceProviderSampleAssociations,
    ).toBe(physicsEvidence.summary.referenceReportedAssociations);
    expect(physicsEvidence.providerSamplePolicy).toContain('excluded');
    expect(
      taxonomy.topics.reduce(
        (sum, topic) => sum + (topic.providerSampleQuestionCount ?? 0),
        0,
      ),
    ).toBe(168);
    expect(physicsEvidence.associations.filter(association => (
      association.resolution === 'source-blocked'
      && association.sitting === 'main'
    )).every(association => association.year < 2010)).toBe(true);
  });

  it('retains all 2,482 factual headings exactly as part-aware metadata', () => {
    const references = examQuestionPartReferencesForSubject('physics');
    const expected = referenceTopics.flatMap(topic => (
      topic.officialQuestionHeadings.map(heading => `${topic.id}|${heading}`)
    )).sort();
    const actual = references.map(reference => (
      `${reference.topicId}|${reference.subdivision}`
    )).sort();
    expect(references).toHaveLength(2482);
    expect(references.filter(reference => reference.level === 'higher'))
      .toHaveLength(1332);
    expect(references.filter(reference => reference.level === 'ordinary'))
      .toHaveLength(1150);
    expect(actual).toEqual(expected);
    expect(new Set(references.map(reference => reference.paperKey)))
      .toEqual(new Set(['single']));
    expect(references.filter(reference => (
      reference.subdivision === '2019 - Section 11 - Question b'
    ))).toHaveLength(2);
    expect(references.filter(reference => (
      reference.subdivision === '2019 - Section 11 - Question b'
    )).every(reference => reference.n === '11')).toBe(true);
  });

  it('preserves every one of the 790 frozen baseline cards', () => {
    expect(baseline).toHaveLength(63);
    expect(baseline.reduce((sum, paper) => sum + paper.questions.length, 0))
      .toBe(790);
    for (const expected of baseline) {
      const live = topicsForPaper(
        'physics',
        expected.year,
        expected.level,
        expected.lang,
        expected.fileid,
      );
      expect(live, paperIdentity(expected)).not.toBeNull();
      for (const number of expected.questions) {
        expect(
          live!.q.some(question => question.n === number),
          `${paperIdentity(expected)} Q${number}`,
        ).toBe(true);
      }
    }
  });

  it('preserves the main Physics corpus and adds reviewed deferred questions', () => {
    const papers = PAPER_TOPIC_TAGS.filter(paper => paper.subjectId === 'physics');
    expect(physicsEvidence.summary).toMatchObject({
      localPaperVariants: 70,
      localPhysicalCards: 892,
      localLogicalQuestions: 460,
      preservedBaselineVariants: 63,
      preservedBaselineTasks: 790,
    });
    expect(papers).toHaveLength(70);
    expect(papers.reduce((sum, paper) => sum + paper.q.length, 0)).toBe(892);
    expect(new Set(papers.map(paper => paper.year)))
      .toEqual(new Set(Array.from({ length: 17 }, (_, index) => 2010 + index)));
    for (const paper of papers) {
      const count = paper.year <= 2020 ? 12 : 14;
      expect(paper.q.map(question => question.n)).toEqual(
        Array.from({ length: count }, (_, index) => String(index + 1)),
      );
    }

    for (const year of [2011, 2012]) {
      for (const lang of ['ev', 'iv'] as const) {
        const paper = papers.find(candidate => (
          candidate.year === year
          && candidate.level === 'higher'
          && candidate.lang === lang
        ));
        expect(paper?.q.some(question => question.n === '12')).toBe(true);
      }
    }
    expect(papers.some(paper => (
      paper.year === 2025
      && paper.level === 'ordinary'
      && paper.lang === 'ev'
    ))).toBe(true);
  });

  it('classifies every physical card into same-level reference topics', () => {
    const topicLevel = new Map(
      taxonomy.topics.map(topic => [topic.id, topic.level]),
    );
    const papers = PAPER_TOPIC_TAGS.filter(paper => paper.subjectId === 'physics');
    for (const paper of papers) {
      for (const question of paper.q) {
        const ids = expectFiledAndGetArchiveIds(paper, question);
        expect(
          ids.length,
          `${paper.level}|${paper.lang}|${paper.year}|${paper.fileid}|${question.n}`,
        ).toBeGreaterThan(0);
        expect(ids.every(id => topicLevel.get(id) === paper.level)).toBe(true);
      }
    }
  });

  it('retains every directly reviewed reference omission in both languages', () => {
    expect(Object.keys(reviewed2026.questions)).toHaveLength(28);
    expect(Object.keys(reviewedOmissions.questions)).toHaveLength(13);
    const expectedMappings = [
      ...Object.entries(reviewed2026.questions).map(([key, ids]) => {
        const [level, n] = key.split('|');
        return [`${level}|2026|${n}`, ids] as const;
      }),
      ...Object.entries(reviewedOmissions.questions),
    ];
    for (const [key, expectedIds] of expectedMappings) {
      const [level, year, n] = key.split('|') as [
        'higher' | 'ordinary', string, string,
      ];
      // A subsequent full-paper review may add topics to the omission repair.
      // It must retain the repair and publish the complete reviewed mapping.
      const annualPath = path.join(ROOT, 'data', 'examTopics', `physics-${year}-exam-topic-map.json`);
      const annual = fs.existsSync(annualPath)
        ? JSON.parse(fs.readFileSync(annualPath, 'utf8')).questions[`${level}|${n}`] as string[] | undefined
        : undefined;
      const completeIds = annual ?? expectedIds;
      expect(completeIds).toEqual(expect.arrayContaining(expectedIds));
      expect(examTopicIdsForQuestion(
        'physics', level, Number(year), 'main', n, 'single', 'ev',
      )).toEqual(completeIds);
      expect(examTopicIdsForQuestion(
        'physics', level, Number(year), 'main', n, 'single', 'iv',
      )).toEqual(completeIds);
    }
    expect(physicsEvidence.retainedLocalCards.every(card => (
      card.resolution === 'retained-local-reviewed'
    ))).toBe(true);
  });

  it('ships a valid finite paper crop for every physical card', () => {
    const papers = PAPER_TOPIC_TAGS.filter(paper => paper.subjectId === 'physics');
    for (const paper of papers) {
      const anchorPath = path.join(
        ROOT,
        'public',
        'paper-anchors',
        String(paper.year),
        `${paper.fileid}.json`,
      );
      expect(fs.existsSync(anchorPath), anchorPath).toBe(true);
      const anchorMap = JSON.parse(fs.readFileSync(anchorPath, 'utf8'));
      expect(isAnswerMap(anchorMap), anchorPath).toBe(true);
      expect(anchorMap.paperOnly).toBe(1);
      expect(anchorMap.q.map((question: { n: string }) => question.n))
        .toEqual(paper.q.map(question => question.n));
      for (const question of anchorMap.q) {
        expect(
          paperRegionFor(anchorMap.q, question.n, anchorMap.maxCropPages ?? 3),
          `${anchorPath} Q${question.n}`,
        ).not.toBeNull();
      }
    }
  });

  it('keeps every available verified scheme map aligned to its paper', () => {
    const papers = PAPER_TOPIC_TAGS.filter(paper => paper.subjectId === 'physics');
    let schemeMaps = 0;
    const paperOnlyVariants: Array<{ year: number; fileid: string }> = [];
    for (const paper of papers) {
      const answerPath = path.join(
        ROOT,
        'scripts',
        'paper-trail',
        'answers',
        String(paper.year),
        `${paper.fileid}.json`,
      );
      if (!fs.existsSync(answerPath)) {
        paperOnlyVariants.push({ year: paper.year, fileid: paper.fileid });
        continue;
      }
      schemeMaps += 1;
      const answerMap = JSON.parse(fs.readFileSync(answerPath, 'utf8'));
      expect(isAnswerMap(answerMap), answerPath).toBe(true);
      expect(answerMap.paperOnly).not.toBe(1);
      expect(answerMap.q.map((question: { n: string }) => question.n))
        .toEqual(paper.q.map(question => question.n));
    }
    expect(schemeMaps).toBe(69);
    expect(paperOnlyVariants).toEqual([
      { year: 2020, fileid: 'LC021GLP000IV.pdf' },
    ]);
    expect(fs.existsSync(path.join(
      ROOT,
      'paper-trail-corpus',
      'markingschemes',
      '2020',
      'LC021GLP000IV.pdf',
    ))).toBe(false);
  });

  it('keeps every shipped Mark Bank card linked to the exact old-course practice map', () => {
    const cards = [...higherMarkBankCards, ...ordinaryMarkBankCards];
    expect(cards).toHaveLength(4059);

    for (const card of cards) {
      const parsed = /^(\d{4})\s+(HL|OL)\s+Q(\d+)/.exec(card.questionRef);
      expect(parsed, `${card.id}: ${card.questionRef}`).not.toBeNull();
      const [, year, levelCode, question] = parsed!;
      const level = levelCode === 'HL' ? 'higher' : 'ordinary';
      expect(card.level).toBe(level);

      const topicIds = examTopicIdsForQuestion(
        'physics',
        level,
        Number(year),
        card.paperFileid.includes('-deferred') ? 'deferred' : 'main',
        question,
        'single',
        'ev',
      );
      expect(topicIds.length, card.id).toBeGreaterThan(0);
      expect(topicIds.every(topicId => {
        const topic = taxonomy.topics.find(candidate => candidate.id === topicId);
        return topic?.level === level;
      }), card.id).toBe(true);
      expect(topicIds.some(topicId => (
        taxonomy.topics.find(candidate => candidate.id === topicId)?.course === 'old'
      )), card.id).toBe(true);
    }
  });

  it('makes every card reachable in the actual Atlas feed under the headings it is filed under', () => {
    const feeds = new Map<string, ReturnType<typeof questionsForTopics>>();
    for (const card of [...higherMarkBankCards, ...ordinaryMarkBankCards]) {
      const fileid = card.paperFileid.replace(/\.pdf$/i, '') + '.pdf';
      const n = /\bQ(\d+)/.exec(card.questionRef)?.[1];
      expect(n, card.id).toBeDefined();
      const paper = topicsForPaper('physics', card.year, card.level, 'ev', fileid);
      const question = paper?.q.find(q => q.n === n);
      expect(question, `${card.id}: missing exact source question`).toBeDefined();
      // The single model: the card's own topic record names its headings (each part filed by what it asks), and
      // its printed question is listed under every one of them.
      const matchingTopics = askRecord(card.id)?.topics.map(topic => topic.id) ?? [];
      expect(matchingTopics.length, `${card.id}: not filed`).toBeGreaterThan(0);
      expect(matchingTopics.filter(id => !browseTopicIdsForQuestion(paper!, question!).includes(id)), card.id).toEqual([]);
      for (const topicId of matchingTopics) {
        if (!feeds.has(topicId)) feeds.set(topicId, questionsForTopics('physics', [topicId]));
        expect(feeds.get(topicId), `${card.id}: missing from ${topicId}`).toContainEqual({
          subjectId: 'physics', year: card.year, level: card.level, lang: 'ev',
          fileid, paperKey: paper!.paperKey, n,
        });
      }
    }
  });

  it('keeps deferred questions and schemes separate from the main paper with the same numbers', () => {
    const question = { subjectId: 'physics', level: 'higher' as const, year: 2022,
      paperKey: 'single', n: '1', fileid: 'LC021ALP000EV.pdf' };
    const deferred = { ...question, fileid: 'LC021ALP000EV-deferred.pdf' };
    expect(logicalQuestionIdentity(question)).not.toBe(logicalQuestionIdentity(deferred));
    expect(logicalQuestionIdentity(question)).toBe(logicalQuestionIdentity({ ...question, fileid: 'LC021ALP000IV.pdf' }));
    expect(logicalQuestionIdentity(deferred)).toBe(logicalQuestionIdentity({ ...deferred, fileid: 'LC021ALP000IV-deferred.pdf' }));
    const cards = higherMarkBankCards.filter(card => card.id.startsWith('phys-2022-hl-deferred-'));
    expect(cards).toHaveLength(131);
    for (const card of cards) {
      expect(card.paperFileid, card.id).toBe('LC021ALP000EV-deferred');
      expect(card.questionRef, card.id).toContain(' — Deferred sitting');
      expect(card.schemeCitation, card.id).toContain('deferred examination');
    }
    const main = higherMarkBankCards.filter(card => card.year === 2022 && !card.id.includes('-deferred-'));
    expect(main).toHaveLength(128);
    expect(main.every(card => card.paperFileid === 'LC021ALP000EV')).toBe(true);
    for (let n = 1; n <= 14; n += 1) {
      const expected = reviewedDeferred2022.questions[
        `higher|${n}` as keyof typeof reviewedDeferred2022.questions
      ];
      expect(new Set(examTopicIdsForQuestion('physics', 'higher', 2022, 'deferred', String(n), 'single', 'ev')))
        .toEqual(new Set(expected));
    }
    expect(examTopicIdsForQuestion('physics', 'higher', 2022, 'main', '1', 'single', 'ev'))
      .not.toEqual(examTopicIdsForQuestion('physics', 'higher', 2022, 'deferred', '1', 'single', 'ev'));
    expect(PAPER_TOPIC_TAGS.filter(paper => paper.subjectId === 'physics'
      && paper.fileid.endsWith('-deferred.pdf')).map(paper => paper.year).sort()).toEqual([2022, 2023]);
  });

  it('includes the 2023 deferred capacitor page and keeps every new task in its Atlas topic', () => {
    const cards = higherMarkBankCards.filter(card => card.id.startsWith('phys-2023-hl-deferred-'));
    expect(cards).toHaveLength(131);
    expect(cards.every(card => card.paperFileid === 'LC021ALP000EV-deferred'
      && card.schemeCitation.includes('deferred examination'))).toBe(true);
    expect(higherMarkBankCards.filter(card => card.year === 2023
      && !card.id.includes('-deferred-'))).toHaveLength(128);
    for (let n = 1; n <= 14; n += 1) {
      expect(new Set(examTopicIdsForQuestion('physics', 'higher', 2023, 'deferred', String(n), 'single', 'ev')))
        .toEqual(new Set(reviewedDeferred2023.questions[
          `higher|${n}` as keyof typeof reviewedDeferred2023.questions
        ]));
    }
    const anchors = JSON.parse(fs.readFileSync(path.join(ROOT,
      'public/paper-anchors/2023/LC021ALP000EV-deferred.pdf.json'), 'utf8'));
    // The final question page also prints acknowledgements. Stopping before it hides Q14(d).
    expect(anchors.q.find((question: { n: string }) => question.n === '14'))
      .toMatchObject({ endP: 15, endY: 0.35 });
    const capacitors = cards.filter(card => card.id.startsWith('phys-2023-hl-deferred-q14-d-'));
    expect(capacitors).toHaveLength(4);
    expect(capacitors.at(-1)?.questionText).toContain('0.12 pF');
    expect(capacitors.at(-1)?.questionText).toContain('0.3 mm');
  });

  it('preserves shared electronics totals, supplementary context, and alternative calculation routes', () => {
    const card = (suffix: string) => higherMarkBankCards.find(c => c.id === `phys-2023-hl-deferred-${suffix}`)! as SecQuestionCard;
    for (const [suffix, total] of [['i-ii', 12], ['iii-v', 16], ['vi-vii', 15], ['viii-ix', 13]] as const) {
      const shared = card(`q12-b-${suffix}`);
      expect(shared.totalMarks).toBe(total);
      expect(shared.tariffModel).toEqual({ kind: 'questionTotal' });
      expect(shared.rows.every(row => row.marks === null)).toBe(true);
      expect(shared.questionText).toContain('\n(');
    }
    const fusion = card('q11-iv');
    expect(fusion.questionFigure?.includesPrompt).toBe(false);
    expect(fusion.questionFigure?.candId).toBe('physics-2023-hl-deferred-q11-fusion-question');
    expect(fusion.stem).toContain('fusion reactions');
    expect(fusion.questionText).toContain('Calculate the energy');
    expect(fusion.rows[2].contextNote).toContain('9.794 × 10⁻³⁰ kg');
    const stone = card('q14-a-v');
    expect(stone.totalMarks).toBe(9);
    for (const route of ['equation', 'up-down']) {
      expect(stone.rows.filter(row => 'route' in row && row.route === route)
        .reduce((sum, row) => sum + (row.marks ?? 0), 0)).toBe(9);
    }
    for (const [suffix, intact] of [['q3-vi', 'measure to/from centre of the lens'],
      ['q5-vi', 'reverse the diode/battery connections']]) {
      expect(card(suffix).rows[0]).toMatchObject({
        kind: 'anyN', group: { claimMax: 2, perOption: 3, options: expect.arrayContaining([intact]) },
      });
    }
  });

  it('retains the deferred capacitor plate signs and the separately priced diagram labels', () => {
    const card = (suffix: string) => higherMarkBankCards.find(c => c.id === `phys-2022-hl-deferred-${suffix}`)! as SecQuestionCard;
    const a = card('q14-c-iii-plate-a');
    const b = card('q14-c-iv-plate-b');
    expect(a.totalMarks).toBe(3);
    expect(b.totalMarks).toBe(3);
    expect(a.rows[0]).toMatchObject({ verbatim: 'Q = (3 × 10⁻⁶) × 6 = (+)1.8 × 10⁻⁵ C', marks: 3 });
    expect(b.rows[0]).toMatchObject({ verbatim: 'Q = –1.8 × 10⁻⁵ C', marks: 3 });
    expect(card('q12-b-ii')).toMatchObject({
      totalMarks: 9,
      labelKey: [{ letter: 'A', meaning: 'cone', askedInThisQuestion: true },
        { letter: 'B', meaning: 'coil', askedInThisQuestion: true },
        { letter: 'C', meaning: 'magnet', askedInThisQuestion: true }],
    });
    expect(card('q14-d-iii')).toMatchObject({
      totalMarks: 9,
      labelKey: [{ letter: 'X', meaning: '36', askedInThisQuestion: true },
        { letter: 'Y', meaning: 'n', askedInThisQuestion: true },
        { letter: 'Z', meaning: 'Ba', askedInThisQuestion: true }],
    });
  });

  it('pins the independently measured Mark Bank remainder instead of hiding it', () => {
    expect(markBankCoverage.physics).toMatchObject({
      cards: 4059,
      leaves: 3250,
      covered: 3250,
      excluded: 0,
      open: 0,
      orphans: 0,
      coveragePct: 100,
    });
    expect(markBankExclusions).toHaveLength(0);
    expect(markBankExclusions.every(exclusion => (
      exclusion.ref && exclusion.reason && exclusion.evidence
    ))).toBe(true);
  });

  it('counts current Physics questions and keeps past material accessible', () => {
    expect(subjectAtlasStats('physics')).toMatchObject({
      // Only questions wholly filed under the former syllabus leave current totals.
      questions: 460 - 29,
      topics: 60,
      yearMin: 2010,
      yearMax: 2026,
    });
    expect(taxonomy.topics.reduce(
      (sum, topic) => sum + topic.mockQuestionCount,
      0,
    )).toBe(2051);
    expect(taxonomy.topics.reduce(
      (sum, topic) => sum + (topic.reportedQuestionCount ?? 0),
      0,
    )).toBe(4701);
  });
});

function paperIdentity(paper: Baseline[number]): string {
  return [
    paper.level,
    paper.lang,
    paper.year,
    paper.paperKey,
    paper.fileid,
  ].join('|');
}

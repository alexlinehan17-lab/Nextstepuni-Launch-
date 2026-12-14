/**
 * @license
 * SPDX-License-Identifier: Apache-2.0
 *
 * Paper Trail — earlier-syllabus wording (data/paperTrail/syllabusChanges.ts).
 */

import { describe, expect, it } from 'vitest';
import {
  PAPER_TRAIL_SYLLABUS_HISTORY,
  earlierSyllabusNote,
  syllabusBoundary,
  syllabusGridNote,
  syllabusTag,
} from '../data/paperTrail/syllabusChanges';
import { PAPER_TRAIL_INDEX, PAPER_TRAIL_SUBJECTS } from '../paperTrailData';

describe('Paper Trail syllabus history', () => {
  it('only names indexed subjects, with ascending change years', () => {
    const ids = new Set(PAPER_TRAIL_SUBJECTS.map(s => s.id));
    for (const [id, history] of Object.entries(PAPER_TRAIL_SYLLABUS_HISTORY)) {
      expect(ids.has(id), id).toBe(true);
      expect([...history.changes].sort((a, b) => a - b), id).toEqual(history.changes);
    }
  });

  it('reads a past change as past and a future specification as announced', () => {
    expect(earlierSyllabusNote('economics', 'Economics', 2015, 2026))
      .toBe('Earlier syllabus. The current Economics syllabus was first examined in 2021.');
    expect(earlierSyllabusNote('economics', 'Economics', 2021, 2026)).toBeNull();
    expect(earlierSyllabusNote('biology', 'Biology', 2026, 2026))
      .toBe('Earlier syllabus. A new Biology specification is first examined in 2027.');
    expect(earlierSyllabusNote('biology', 'Biology', 1999, 2026))
      .toBe('Earlier syllabus. The Biology syllabus changed for the 2004 exams, and a new specification is first examined in 2027.');
    expect(earlierSyllabusNote('classical-studies', 'Classical Studies', 2005, 2026))
      .toBe('Earlier syllabus. The Classical Studies syllabus changed for the 2011 exams and again in 2023.');
    // Once the 2027 papers are archived the same table reads as history.
    expect(earlierSyllabusNote('biology', 'Biology', 2026, 2027))
      .toBe('Earlier syllabus. The current Biology syllabus was first examined in 2027.');
  });

  it('explains Project Maths in its own words', () => {
    expect(earlierSyllabusNote('mathematics', 'Mathematics', 2009, 2026)).toMatch(/before Project Maths/);
    expect(earlierSyllabusNote('mathematics', 'Mathematics', 2010, 2026)).toBeNull();
  });

  it('holds no note for a subject taken out of the app', () => {
    // Technical Drawing left Past Papers on 14 December 2026; a saved id still reads as an ordinary subject.
    expect(syllabusTag('technical-drawing')).toBe('Earlier syllabus');
    expect(syllabusGridNote('technical-drawing', 'Technical Drawing', 2008)).toBeNull();
  });

  it('tags grid years only before a change the archive straddles', () => {
    expect(syllabusBoundary('biology', 2026)).toBe(2004);
    expect(syllabusBoundary('latin', 2026)).toBeNull();
    expect(syllabusGridNote('latin', 'Latin', 2026))
      .toBe('A new Latin specification is first examined in 2027, so every paper here was set on an earlier syllabus.');
    expect(syllabusGridNote('english', 'English', 2026))
      .toBe('Years marked “Earlier syllabus” were set before the 2001 syllabus change.');
    expect(syllabusGridNote('construction-studies', 'Construction Studies', 2026)).toBeNull();
  });

  it('flags archived years on both sides of a past change', () => {
    // Biology: papers from before the 2004 change sit beside current-syllabus
    // years, and every one of them predates the 2027 specification.
    const years = (PAPER_TRAIL_INDEX.biology ?? []).filter(e => e.papers.some(p => !p.sitting)).map(e => e.year);
    const latest = Math.max(...years);
    expect(years.some(y => y < 2004)).toBe(true);
    expect(syllabusBoundary('biology', latest)).toBe(2004);
    for (const y of years) expect(earlierSyllabusNote('biology', 'Biology', y, latest), String(y)).not.toBeNull();
  });
});

// A deferred sitting joins the Atlas as its own paper only once it is carded
// in the Mark Bank: Economics 2022 Higher (2026-11-04), History's four Later
// Modern deferred papers, 2022 and 2023 Higher and Ordinary (2026-11-04),
// Irish's carded deferred papers (from 2026-11-12), and DCG's deferred Higher
// booklets, a Section A sheet and a Sections B and C booklet a sitting (from
// 2026-11-12), and Engineering's deferred Higher papers, 2022 and 2023 (from
// 2026-11-12), and Spanish's 2022 Higher deferred sitting (2026-11-12), their questions kept apart from June's by
// logicalQuestionIdentity.
const DCG_DEFERRED_PAPERS: string[] = ['2022|LC562ALP014EV-deferred.pdf', '2022|LC562ALP039EV-deferred.pdf',
  '2023|LC562ALP014EV-deferred.pdf', '2023|LC562ALP039EV-deferred.pdf'];
const IRISH_DEFERRED_PAPERS: string[] = ['2025|LC001ALP100IV-deferred.pdf', '2025|LC001ALP200IV-deferred.pdf', '2025|LC001GLP100IV-deferred.pdf', '2025|LC001GLP200IV-deferred.pdf', '2024|LC001ALP100IV-deferred.pdf', '2024|LC001ALP200IV-deferred.pdf', '2024|LC001GLP100IV-deferred.pdf', '2024|LC001GLP200IV-deferred.pdf', '2023|LC001ALP100IV-deferred.pdf', '2023|LC001ALP200IV-deferred.pdf', '2023|LC001GLP100IV-deferred.pdf', '2023|LC001GLP200IV-deferred.pdf', '2022|LC001GLP100IV-deferred.pdf', '2022|LC001GLP200IV-deferred.pdf', '2022|LC001ALP100IV-deferred.pdf', '2022|LC001ALP200IV-deferred.pdf'];
// Biology's carded deferred sittings: both booklets of each (Sections A and B, Section C).
const BIOLOGY_DEFERRED_PAPERS: string[] = [
  '2022|LC025ALP038EV-deferred.pdf', '2022|LC025ALP040EV-deferred.pdf',
  '2022|LC025GLP038EV-deferred.pdf', '2022|LC025GLP040EV-deferred.pdf',
  '2023|LC025ALP038EV-deferred.pdf', '2023|LC025ALP040EV-deferred.pdf',
  '2023|LC025GLP038EV-deferred.pdf', '2023|LC025GLP040EV-deferred.pdf',
  '2024|LC025ALP038EV-deferred.pdf', '2024|LC025ALP040EV-deferred.pdf',
  '2025|LC025ALP038EV-deferred.pdf', '2025|LC025ALP040EV-deferred.pdf',
];
const ENGLISH_DEFERRED_PAPERS: string[] = ['2025|LC002ALP100EV-deferred.pdf', '2025|LC002ALP200EV-deferred.pdf',
  '2024|LC002ALP100EV-deferred.pdf', '2024|LC002ALP200EV-deferred.pdf',
  '2024|LC002GLP100EV-deferred.pdf', '2024|LC002GLP200EV-deferred.pdf',
  '2023|LC002ALP100EV-deferred.pdf', '2023|LC002ALP200EV-deferred.pdf',
  '2022|LC002ALP100EV-deferred.pdf', '2022|LC002ALP200EV-deferred.pdf',
  '2022|LC002GLP100EV-deferred.pdf', '2022|LC002GLP200EV-deferred.pdf'];
const MUSIC_DEFERRED_PAPERS: string[] = ['2022|LC067ALP006EV-deferred.pdf', '2022|LC067ALP008EV-deferred.pdf',
  '2023|LC067ALP006EV-deferred.pdf', '2023|LC067ALP008EV-deferred.pdf'];
const ADMITTED_DEFERRED = new Set([
  'economics|2022|LC034ALP000EV-deferred.pdf',
  'history|2022|LC004ALP000EV-deferred.pdf',
  'history|2022|LC004GLP000EV-deferred.pdf',
  'history|2023|LC004ALP000EV-deferred.pdf',
  'history|2023|LC004GLP000EV-deferred.pdf',
  ...IRISH_DEFERRED_PAPERS.map(paper => `irish|${paper}`),
  ...DCG_DEFERRED_PAPERS.map(paper => `design-and-communication-graphics|${paper}`),
  'engineering|2022|LC027ALP000EV-deferred.pdf',
  ...BIOLOGY_DEFERRED_PAPERS.map(paper => `biology|${paper}`),
  'engineering|2023|LC027ALP000EV-deferred.pdf',
  // Spanish 2022 Higher, the deferred sitting (2026-11-12): written and listening.
  'spanish|2022|LC012ALP000EV-deferred.pdf',
  'spanish|2022|LC012ALPA00EV-deferred.pdf',
  // German 2022 Higher, the deferred sitting (2026-11-13): written and listening.
  'german|2022|LC011ALP000BV-deferred.pdf',
  'german|2022|LC011ALPA00BV-deferred.pdf',
  // English's deferred sittings, published paper by paper (english_publish.py, from 2026-11-19).
  ...ENGLISH_DEFERRED_PAPERS.map(paper => `english|${paper}`),
  // Codex's reviewed Physics and Home Economics deferred sittings, released 2026-11-18.
  'physics|2022|LC021ALP000EV-deferred.pdf',
  'physics|2023|LC021ALP000EV-deferred.pdf',
  'home-economics-s-and-s|2022|LC098ALP014EV-deferred.pdf',
  'home-economics-s-and-s|2022|LC098ALP039EV-deferred.pdf',
  'home-economics-s-and-s|2023|LC098ALP014EV-deferred.pdf',
  'home-economics-s-and-s|2023|LC098ALP039EV-deferred.pdf',
  // Maths: both papers at both levels of every deferred sitting, 2022-2025.
  ...[2022, 2023, 2024, 2025].flatMap(year => ['ALP100', 'ALP200', 'GLP100', 'GLP200']
    .map(booklet => `mathematics|${year}|LC003${booklet}EV-deferred.pdf`)),
  // Geography: Part One and Part Two of each carded Higher deferred sitting.
  ...[2022, 2023, 2024, 2025].flatMap(year => ['ALP042', 'ALP043']
    .map(booklet => `geography|${year}|LC005${booklet}EV-deferred.pdf`)),
  // Business: both booklets of each carded deferred sitting (2022 Higher, 2022 Ordinary, 2023 Higher).
  'business|2022|LC033ALP032EV-deferred.pdf', 'business|2022|LC033ALP041EV-deferred.pdf',
  'business|2022|LC033GLP032EV-deferred.pdf', 'business|2022|LC033GLP033EV-deferred.pdf',
  'business|2023|LC033ALP032EV-deferred.pdf', 'business|2023|LC033ALP041EV-deferred.pdf',
  // French: the written paper of each deferred sitting (2022 and 2023, both levels). The listening booklets
  // join when their listening is carded, which waits on the deferred recordings.
  ...[2022, 2023].flatMap(year => ['ALP000', 'GLP000'].map(booklet => `french|${year}|LC010${booklet}BV-deferred.pdf`)),
  // Chemistry: the paper of each carded deferred sitting (2022 Higher, 2022 Ordinary, 2023 Higher; one booklet).
  'chemistry|2022|LC022ALP000EV-deferred.pdf', 'chemistry|2022|LC022GLP000EV-deferred.pdf',
  'chemistry|2023|LC022ALP000EV-deferred.pdf',
  // Art: the written paper of each carded deferred sitting (2022 Higher, 2023 Higher and Ordinary).
  'art|2022|LC014ALP000EV-deferred.pdf', 'art|2023|LC014ALP000EV-deferred.pdf', 'art|2023|LC014GLP000EV-deferred.pdf',
  // Accounting: the English paper of each carded deferred sitting (2022 Higher).
  'accounting|2022|LC032ALP000EV-deferred.pdf',
  'accounting|2023|LC032ALP000EV-deferred.pdf',
  // Agricultural Science: the paper of its one deferred sitting (2023 Higher).
  'agricultural-science|2023|LC024ALP000EV-deferred.pdf',
  // Applied Mathematics: the paper of each carded deferred sitting (2022 and 2023 Higher).
  'applied-mathematics|2022|LC020ALP000EV-deferred.pdf',
  'applied-mathematics|2023|LC020ALP000EV-deferred.pdf',
  // Construction Studies: the paper of its one deferred sitting (2022 Higher).
  'construction-studies|2022|LC029ALP000EV-deferred.pdf',
  // Physical Education: the papers of its two deferred sittings (2022 and 2023 Higher).
  'physical-education|2022|LC225ALP000EV-deferred.pdf',
  'physical-education|2023|LC225ALP000EV-deferred.pdf',
  // Music: the Composing and Listening booklets of each carded Higher deferred sitting (2022; 2023 English and
  // Irish). The Listening booklet is carded for Q5 Part B; its other questions wait on the deferred recordings.
  ...MUSIC_DEFERRED_PAPERS.map(paper => `music|${paper}`),
  'music|2023|LC067ALP006IV-deferred.pdf', 'music|2023|LC067ALP008IV-deferred.pdf',
  // Link Modules: both source-reviewed deferred papers, 48 asks in 2022 and 52 in 2023.
  'link-modules|2022|LC462CLP000EV-deferred.pdf',
  'link-modules|2023|LC462CLP000EV-deferred.pdf',
]);

describe('Topic Atlas stays on the reviewed June papers', () => {
  it('never surfaces a pre-2010 or sample paper, or a deferred paper not yet carded, as a topic question', async () => {
    const { taggedSubjects, questionsForTopics } = await import('../components/PaperTrail/topics');
    const archiveOnly = new Set<string>();
    for (const [subjectId, entries] of Object.entries(PAPER_TRAIL_INDEX)) {
      for (const e of entries) {
        if (e.sitting || e.year < 2010) {
          for (const p of e.papers) {
            const key = `${subjectId}|${e.year}|${p.doc.f}`;
            if (!(e.sitting === 'deferred' && ADMITTED_DEFERRED.has(key))) archiveOnly.add(key);
          }
        }
      }
    }
    let checked = 0;
    for (const subjectId of taggedSubjects()) {
      for (const q of questionsForTopics(subjectId, null)) {
        checked++;
        expect(q.year, `${subjectId} ${q.fileid}`).toBeGreaterThanOrEqual(2010);
        expect(archiveOnly.has(`${subjectId}|${q.year}|${q.fileid}`), `${subjectId} ${q.year} ${q.fileid}`).toBe(false);
      }
    }
    expect(checked).toBeGreaterThan(1000);
    // Each Link Modules deferred booklet keeps all 18 question groups apart from June's.
    const lcvpDeferred = questionsForTopics('link-modules', null).filter(q => q.fileid.endsWith('-deferred.pdf'));
    expect(lcvpDeferred.map(q => `${q.year}|${q.fileid}|${q.n}`).sort()).toEqual(
      [2022, 2023].flatMap(year => Array.from({ length: 18 }, (_, i) => `${year}|LC462CLP000EV-deferred.pdf|${i + 1}`)).sort(),
    );
    // The admitted deferred paper surfaces as its own 16 questions, not as June's.
    const deferred = questionsForTopics('economics', null).filter(q => q.fileid === 'LC034ALP000EV-deferred.pdf');
    expect(deferred.map(q => q.n)).toEqual(Array.from({ length: 16 }, (_, i) => String(i + 1)));
    // History's four deferred papers surface as their own 61 questions.
    const historyDeferred = questionsForTopics('history', null).filter(q => q.fileid.endsWith('-deferred.pdf'));
    expect(historyDeferred).toHaveLength(61);
    expect(new Set(historyDeferred.map(q => `${q.year}|${q.fileid}`))).toEqual(new Set([
      '2022|LC004ALP000EV-deferred.pdf', '2022|LC004GLP000EV-deferred.pdf',
      '2023|LC004ALP000EV-deferred.pdf', '2023|LC004GLP000EV-deferred.pdf',
    ]));
    // Irish's carded deferred papers surface as their own questions: each paper's section entries (as June's) and
    // one per carded task.
    const irishDeferred = questionsForTopics('irish', null).filter(q => q.fileid.endsWith('-deferred.pdf'));
    expect(irishDeferred).toHaveLength(784);
    expect(new Set(irishDeferred.map(q => `${q.year}|${q.fileid}`))).toEqual(new Set(IRISH_DEFERRED_PAPERS));
    // DCG's deferred booklets surface as their own questions: 4 on a Section A
    // sheet and 8 in a Sections B and C booklet.
    const dcgDeferred = questionsForTopics('design-and-communication-graphics', null).filter(q => q.fileid.endsWith('-deferred.pdf'));
    expect(dcgDeferred).toHaveLength(12 * DCG_DEFERRED_PAPERS.length / 2);
    expect(new Set(dcgDeferred.map(q => `${q.year}|${q.fileid}`))).toEqual(new Set(DCG_DEFERRED_PAPERS));
    // Engineering's two deferred Higher papers surface as their own nine questions each.
    const engineeringDeferred = questionsForTopics('engineering', null).filter(q => q.fileid.endsWith('-deferred.pdf'));
    expect(engineeringDeferred.map(q => `${q.year}|${q.n}`).sort()).toEqual(
      [2022, 2023].flatMap(year => Array.from({ length: 9 }, (_, i) => `${year}|${i + 1}`)).sort(),
    );
    expect(new Set(engineeringDeferred.map(q => q.fileid))).toEqual(new Set(['LC027ALP000EV-deferred.pdf']));
    // Music's deferred booklets surface as their own six questions each, the 2023 Irish editions collapsed into
    // their English twins.
    const musicDeferred = questionsForTopics('music', null).filter(q => q.fileid.endsWith('-deferred.pdf'));
    expect(musicDeferred).toHaveLength(6 * MUSIC_DEFERRED_PAPERS.length);
    expect(new Set(musicDeferred.map(q => `${q.year}|${q.fileid}`))).toEqual(new Set(MUSIC_DEFERRED_PAPERS));
  });
});

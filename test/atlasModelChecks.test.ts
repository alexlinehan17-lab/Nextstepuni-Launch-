/**
 * @license
 * SPDX-License-Identifier: Apache-2.0
 *
 * The single model's two automatic checks (plan section 5, M5), plus the model's own record:
 *   1. every Mark Bank card reaches a Topic Atlas question under the same topic;
 *   2. every Topic Atlas question in scope has a card;
 *   3. data/atlasModel/<subject>.json is what scripts/atlas-model/askTopics.ts derives today (never hand-edited).
 * Both checks run across every subject. They gate the subjects switched on in the model (MODEL_SUBJECTS): their
 * cards that reach no Atlas question (the Atlas does not list the printed question yet) and their Atlas questions
 * without a card are listed in test/fixtures/atlasModelKnownMisses.json, which may shrink and never grow (a new miss
 * fails, and so does a listed miss that has been fixed and not taken off the list). Subjects not yet switched on are measured and reported, not
 * gated, so another lane adding cards to them is never blocked here; each joins the gate when it is switched on.
 * To rewrite the list after a fix or a switch-on, run this file with ATLAS_MISSES_WRITE=1: it refuses to grow the
 * list of a subject already on it, and adds a newly switched-on subject.
 */
import { describe, expect, it } from 'vitest';
import fs from 'node:fs';
import path from 'node:path';
import { createHash } from 'node:crypto';
import { isWrittenPracticeCard } from '../types/markBank';
import { sources } from '../scripts/atlas-model/studyTopics';
import { levelsFor, loadAuthoredCards, markBankSubjectsForCycle, type MarkBankCycle } from '../components/MarkBank/deck';
import { markBankCurriculumMenu, menuTopicIds } from '../components/MarkBank/curriculumMenu';
import { atlasOnlyQuestion, askRecord, asksForQuestion, currentTopicIds, isPageCounter, isListeningHeading, hasFormerParts, hasPreviousTopic, isCurrentCard, isFormerTopic, loadAtlasModel, previousTopicParts } from '../components/PaperTrail/atlasModel';
import { subjectAtlasStats, topicsForSubject, questionsForTopics, taggedEditions, taggedSubjects, browseTopicIdsForQuestion } from '../components/PaperTrail/topics';
import { defaultOrder, topicMap } from '../components/PaperTrail/topicMap';
import { runAtlasModelChecks, type CheckResult } from '../scripts/atlas-model/checks';
import { deriveAskTopics, MODEL_SUBJECTS, type AskTopicFile } from '../scripts/atlas-model/askTopics';
import headings from '../data/atlasModel/headings.json';

const FIXTURE = path.join(__dirname, 'fixtures', 'atlasModelKnownMisses.json');
// One-off misses the coordinator ruled on (id, reason, owner each): the only ids the list may take beyond a newly
// switched-on subject's own, and each must still miss, so the file only shrinks.
interface Ruled { entries: Array<{ subject: string; kind: 'card' | 'question'; id: string; reason: string; owner: string; ruling: string }> }
const RULED: Ruled = JSON.parse(fs.readFileSync(path.join(__dirname, 'fixtures', 'atlasModelRuledMisses.json'), 'utf8'));
const ruledKey = new Set(RULED.entries.map(e => `${e.subject}: ${e.id}`));
interface Known { note: string; cards: Record<string, string[]>; questions: CheckResult['questions'] }
const known: Known | null = fs.existsSync(FIXTURE) ? JSON.parse(fs.readFileSync(FIXTURE, 'utf8')) : null;

/** The Atlas subjects whose questions the model gates (History's Later and Early Modern lists both). */
const MODEL_ATLAS_IDS = new Set((headings as { subjects: Array<{ subjectId: string; atlasIds: string[] }> }).subjects
  .filter(s => MODEL_SUBJECTS.includes(s.subjectId)).flatMap(s => s.atlasIds));
const gated = (questions: CheckResult['questions']): CheckResult['questions'] =>
  Object.fromEntries([...MODEL_ATLAS_IDS].sort().map(atlasId => [atlasId, questions[atlasId] ?? []]));

const gatedCards = (cards: CheckResult['cards']): Record<string, string[]> =>
  Object.fromEntries([...MODEL_SUBJECTS].sort().map(s => [s, (Object.values(cards[s] ?? {}).flat() as string[]).sort()]));

function compare(actual: Record<string, string[]>, listed: Record<string, string[]>) {
  const grew: string[] = []; const fixed: string[] = [];
  for (const [s, keys] of Object.entries(actual)) for (const k of keys) if (!listed[s]?.includes(k)) grew.push(`${s}: ${k}`);
  for (const [s, keys] of Object.entries(listed)) for (const k of keys) if (!actual[s]?.includes(k)) fixed.push(`${s}: ${k}`);
  return { grew, fixed };
}

describe('the single model: Mark Bank and Topic Atlas, both ways', () => {
  let result: CheckResult;
  it('runs both checks across every subject', async () => {
    result = await runAtlasModelChecks();
    const ungatedCards = Object.entries(result.cards).filter(([s]) => !MODEL_SUBJECTS.includes(s))
      .reduce((n, [, reasons]) => n + Object.values(reasons).flat().length, 0);
    const ungatedQuestions = Object.entries(result.questions).filter(([s]) => !MODEL_ATLAS_IDS.has(s))
      .reduce((n, [, keys]) => n + keys.length, 0);
    console.info(`[atlas model] not yet switched on: ${ungatedCards} cards miss the Atlas, ${ungatedQuestions} Atlas questions have no card`);
    console.info(`[atlas model] counted only by a card's credit, no card shown in the app: ${Object.entries(result.creditOnly).map(([s, keys]) => `${s} ${keys.length}`).join(', ') || 'none'}`);
    if (process.env.ATLAS_MISSES_WRITE) {
      const next = { cards: gatedCards(result.cards), questions: gated(result.questions) };
      const grows = known && [
        ...compare(next.cards, known.cards ?? {}).grew.filter(k => k.split(': ')[0] in (known.cards ?? {}) && !ruledKey.has(k)),
        ...compare(next.questions, known.questions).grew.filter(k => k.split(': ')[0] in known.questions && !ruledKey.has(k)),
      ];
      if (grows && grows.length) throw new Error(`refusing to grow the known-miss list: ${grows.slice(0, 5).join('; ')}`);
      fs.writeFileSync(FIXTURE, `${JSON.stringify({
        note: 'Shrink-only (test/atlasModelChecks.test.ts), for the subjects switched on in the single model. cards: Mark Bank subject -> cards that reach no Topic Atlas question (the Atlas does not list their printed question). questions: Atlas subject -> in-scope Atlas questions (year|level|booklet|n) with no card.',
        ...next,
      }, null, 1)}\n`);
    }
    expect(result.totals.cards).toBeGreaterThan(50000);
  }, 900_000);

  it('every card of a switched-on subject reaches a Topic Atlas question under the same topic (known misses may only shrink)', () => {
    expect(known, 'test/fixtures/atlasModelKnownMisses.json is missing').not.toBeNull();
    for (const subject of MODEL_SUBJECTS) expect(subject in (known!.cards ?? {}), `${subject}: run with ATLAS_MISSES_WRITE=1`).toBe(true);
    // A switched-on subject's card may miss the Atlas only for an address or join-data gap (the Atlas does not list
    // its paper or question, or the join file has no entry yet); a filing error (no record, a heading the card is
    // not filed under, a heading at the wrong level) always fails (coordinator, 19 Nov).
    const ADDRESS_GAPS = new Set(['no-atlas-question', 'no-atlas-paper', 'no-join-entry', 'unreadable-ref', 'no-own-atlas-question', 'no-address-rule']);
    for (const subject of MODEL_SUBJECTS) {
      expect(Object.keys(result.cards[subject] ?? {}).filter(reason => !ADDRESS_GAPS.has(reason)), subject).toEqual([]);
    }
    const { grew, fixed } = compare(gatedCards(result.cards), known!.cards);
    expect(grew, 'cards that newly fail to reach the Atlas').toEqual([]);
    expect(fixed, 'fixed: take these cards off the known-miss list (ATLAS_MISSES_WRITE=1)').toEqual([]);
  });

  it('every Topic Atlas question of a switched-on subject has a card (known misses may only shrink)', () => {
    expect(known, 'test/fixtures/atlasModelKnownMisses.json is missing').not.toBeNull();
    for (const atlasId of MODEL_ATLAS_IDS) expect(atlasId in known!.questions, `${atlasId}: run with ATLAS_MISSES_WRITE=1`).toBe(true);
    const { grew, fixed } = compare(gated(result.questions), known!.questions);
    expect(grew, 'Atlas questions that newly have no card').toEqual([]);
    expect(fixed, 'fixed: take these questions off the known-miss list (ATLAS_MISSES_WRITE=1)').toEqual([]);
  });

  it('every ruled one-off miss still misses and is on the known-miss list (the ruled list only shrinks)', () => {
    const missing = new Set([
      ...Object.entries(gatedCards(result.cards)).flatMap(([s, ids]) => ids.map(id => `${s}: ${id}`)),
      ...Object.entries(gated(result.questions)).flatMap(([s, keys]) => keys.map(k => `${s}: ${k}`)),
    ]);
    const listed = new Set([
      ...Object.entries(known!.cards ?? {}).flatMap(([s, ids]) => ids.map(id => `${s}: ${id}`)),
      ...Object.entries(known!.questions).flatMap(([s, keys]) => keys.map(k => `${s}: ${k}`)),
    ]);
    for (const e of RULED.entries) {
      expect(e.reason && e.owner && e.ruling, `${e.subject}: ${e.id} needs a reason, an owner and a ruling`).toBeTruthy();
    }
    expect([...ruledKey].filter(k => !missing.has(k)), 'cleared: take these off atlasModelRuledMisses.json and the known-miss list').toEqual([]);
    expect([...ruledKey].filter(k => !listed.has(k)), 'ruled but not on the known-miss list (ATLAS_MISSES_WRITE=1)').toEqual([]);
  });

  it('every active subject counts an Atlas question as covered only where the app shows its cards', () => {
    // Older and parent rows must expose their reviewed cards in the app. A
    // build-only extraCredit relation cannot conceal an empty navigation row,
    // including in a subject that has not previously used question aliases.
    expect(result.creditOnly).toEqual({});
  });

  it('the committed topic record of every switched-on subject is the one the model derives today', async () => {
    for (const subject of MODEL_SUBJECTS) {
      const { file, problems } = await deriveAskTopics(subject);
      expect(problems, subject).toEqual([]);
      const committed = JSON.parse(fs.readFileSync(path.join(__dirname, '..', 'data', 'atlasModel', `${subject}.json`), 'utf8'));
      expect(committed, `${subject}: run node scripts/atlas-model/build-ask-topics.mjs ${subject}`).toEqual(JSON.parse(JSON.stringify(file)));
    }
  }, 300_000);
});

// Independent review covers both the page citations and each part's assignment.
// A change to either requires a new review, even if a rebuild is self-consistent.
const reviewed: Record<string, string> = JSON.parse(fs.readFileSync(path.join(__dirname, 'fixtures', 'reviewedTopicLists.json'), 'utf8'));
describe('course headings and part assignments', () => {
  it('covers the whole Mark Bank and Topic Atlas catalogues with reviewed course lists', () => {
    const cycles: MarkBankCycle[] = ['senior', 'junior', 'lca'];
    const offered = new Set(cycles.flatMap(cycle => markBankSubjectsForCycle(cycle).map(course => course.id)));
    const subjects = Object.keys(reviewed).sort();
    expect([...offered].sort()).toEqual(subjects);
    expect(headings.subjects.map(course => course.subjectId).sort()).toEqual(subjects);
    expect(headings.subjects.flatMap(course => course.atlasIds).sort()).toEqual(taggedSubjects().sort());
    for (const { subjectId, headingSource } of headings.subjects) {
      expect(headingSource.endsWith('data/curriculum/studyTopics/' + subjectId + '.json'), subjectId).toBe(true);
    }
  });

  it('keeps the approved source and per-part decisions paired', () => {
    expect(Object.values(sources).map(s => s.subjectId).sort()).toEqual(Object.keys(reviewed).sort());
    for (const [subject, expected] of Object.entries(reviewed)) {
      const digest = createHash('sha256');
      for (const dir of ['data/curriculum/studyTopics', 'scripts/atlas-model/filings']) {
        const record = JSON.parse(fs.readFileSync(path.join(__dirname, '..', dir, subject + '.json'), 'utf8'));
        digest.update(JSON.stringify(record));
      }
      expect(digest.digest('hex'), subject + ': review the course and part filing before accepting changes').toBe(expected);
    }
  });

  it('uses the same names, order and membership on the real menus at each level', async () => {
    for (const subject of Object.keys(reviewed)) {
      await loadAtlasModel(subject);
      const entry = headings.subjects.find(row => row.subjectId === subject)!;
      const id = entry.atlasIds[0];
      const all = topicsForSubject(id);
      for (const level of levelsFor(subject)) {
        const cards = await loadAuthoredCards(subject, level);
        const written = cards.filter(isWrittenPracticeCard);
        const menu = markBankCurriculumMenu(subject, level, '2027-06-01', written);
        const mb = menu.strands.flatMap(s => s.topics.map(t => [t.id, t.title]));
        const atlas = topicMap(id, all, level, defaultOrder(id)).orderedByStrand
          .flatMap(row => row.ordered.map(t => [t.subtopicId, t.label]));
        const labels = new Set(mb.map(([id]) => id));
        const printed = atlas.filter(([id]) => !isListeningHeading(subject, id));
        expect(mb, subject + ' ' + level).toEqual(printed);
        const misplaced = written.filter(card => askRecord(card.id)?.topics.some(t => isListeningHeading(subject, t.id)));
        expect(misplaced.map(c => c.id), subject).toEqual([]);
        expect(labels.size).toBe(mb.length);
        const missing = written.filter(card => {
          const ids = menuTopicIds(card, menu);
          return !ids.length || ids.some(id => !labels.has(id)) || !askRecord(card.id)?.n;
        });
        expect(missing.map(c => c.id), subject + ' ' + level).toEqual([]);
      }
    }
  }, 180_000);

  it('resolves every booklet, including direct links hidden by the combined question count', async () => {
    for (const subject of Object.keys(reviewed)) {
      await loadAtlasModel(subject);
      const entry = headings.subjects.find(row => row.subjectId === subject)!;
      const errors: string[] = [];
      const file: AskTopicFile = JSON.parse(fs.readFileSync(path.join(__dirname, '..', 'data', 'atlasModel', subject + '.json'), 'utf8'));
      // A section can be correct in the reviewed file but lost while loading the
      // deck or printed-only questions. Check both paths used by the filters.
      if (file.sections) {
        for (const [section, ids] of Object.entries(file.sections)) {
          const wrong = ids.filter(card => askRecord(card)?.paperSection !== section);
          expect(wrong, subject + ' · ' + section).toEqual([]);
        }
        for (const [id, year, level, booklet, n, sections] of file.atlasOnly ?? []) {
          const printed = atlasOnlyQuestion(id, year, level, booklet, n);
          expect(printed?.sections.map(s => s.paperSection), booklet + ' Q' + n).toEqual(sections.map(([name]) => name));
        }
      }
      const unmatched = new Set([...(file.atlasOnly ?? []), ...(file.translations ?? [])].map(row => row.slice(0, 5).join('|')));
      for (const id of entry.atlasIds) {
        const editions = taggedEditions(id);
        expect(editions.length, id).toBeGreaterThan(0);
        let counters = 0;
        for (const paper of editions) for (const question of paper.q) {
          unmatched.delete([id, paper.year, paper.level, paper.fileid, question.n].join('|'));
          const parts = asksForQuestion(id, paper.year, paper.level, paper.fileid, question.n);
          const printed = atlasOnlyQuestion(id, paper.year, paper.level, paper.fileid, question.n);
          if (printed) {
            expect(parts).toHaveLength(0);
            expect(printed.sections.every(s => s.topics.length > 0)).toBe(true);
            expect(printed.previous.every(key => hasPreviousTopic(id, key))).toBe(true);
          }
          const expected = new Set((printed?.sections ?? parts).flatMap(part => part.topics.map(topic => topic.id)));
          const actual = browseTopicIdsForQuestion(paper, question);
          if (isPageCounter(id, paper.year, paper.level, paper.fileid, question.n)) {
            counters++;
            expect([parts, actual]).toEqual([[], []]);
            continue;
          }
          if (!expected.size || actual.length !== expected.size || actual.some(topic => !expected.has(topic))) {
            errors.push(`${paper.year} ${paper.fileid} Q${question.n}`);
          }
        }
        expect(counters, id).toBe(id === 'french' ? 33 : 0);
      }
      expect([...unmatched], subject + ' edition or uncarded question no longer printed').toEqual([]);
      expect(errors, subject).toEqual([]);
    }
  }, 90_000);

  it('matches each question in the Irish edition of Junior Cycle Italian 2022, including listening', async () => {
    await loadAtlasModel('jc-italian');
    for (let n = 1; n <= 18; n++) {
      const parts = (file: string) => asksForQuestion('jc-italian', 2022, 'common', file, String(n));
      const original = parts('JC013CLP000EV.pdf');
      expect(original.length).toBeGreaterThan(0);
      expect(parts('JC013CLP000EIV.pdf')).toEqual(original);
    }
  });

  it('keeps the six saved Agriculture Q1 links when printed questions become practice cards', async () => {
    const id = 'lca-agriculture-horticulture';
    const old = id + '-0-0';
    const years = [2015, 2021, 2022, 2023, 2024, 2025];
    expect(currentTopicIds(id, old)).toEqual(Array.from({ length: 6 }, (_, index) => id + '-1-' + index));
    await loadAtlasModel(id);
    const parts = years.flatMap(year => asksForQuestion(id, year, 'common', 'LB832CLP000EV.pdf', '1'));
    expect(new Set(parts.map(part => part.year))).toEqual(new Set(years));
    expect(previousTopicParts(id, old)).toEqual(new Set(parts.map(part => part.cardId)));
    expect(questionsForTopics(id, [old]).map(q => [q.year, q.n]).sort()).toEqual(years.map(year => [year, '1']));
  });

  it('keeps the exact former selection behind a saved link and separates archived work from review', async () => {
    const key = 'biology-higher-new-course-11-viruses-classification-and-the-domains-of-life';
    expect(hasPreviousTopic('biology', key)).toBe(true);
    expect(hasPreviousTopic('jc-science', key)).toBe(false);
    await loadAtlasModel('biology');
    expect(previousTopicParts('biology', key)?.has('bio-2010-hl-q12-b-i')).toBe(true);
    expect(questionsForTopics('biology', [key]).some(q => q.year === 2010 && q.n === '12')).toBe(true);
    const card = askRecord('bio-2026-hl-q2-c')!;
    expect(isCurrentCard({ id: card.cardId })).toBe(false);
    expect(hasFormerParts(card.atlasSubjectId, card.year, card.level, card.fileid, card.n)).toBe(true);
    expect(questionsForTopics('biology', [card.topics[0].id]).some(q => q.year === card.year && q.n === card.n)).toBe(true);
    expect(subjectAtlasStats('biology').topics).toBe(topicsForSubject('biology').filter(t => !isFormerTopic(t.subtopicId)).length);
  });
});

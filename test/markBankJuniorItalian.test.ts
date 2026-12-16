/**
 * @license
 * SPDX-License-Identifier: Apache-2.0
 *
 * Junior Cycle Italian in Mark Bank (jc/terminals/italian.md, 16 Dec 2026).
 *
 * One Common Level paper a sitting, 360 marks: Section A Listening 140, Section B Reading 140, Section C Writing 80.
 * Listening waits for its recordings, so a sitting's cards carry Reading and Writing, 220 marks. The cards are
 * written by scripts/markbank/authoring/jc_italian_cards.py, which refuses any card whose words are not the paper's
 * or whose rows are not the scheme's; this pins what it wrote, so a sitting that loses a part or a mark fails here.
 */
import { describe, expect, it } from 'vitest';
import { readFileSync } from 'node:fs';
import { resolve } from 'node:path';
import { JUNIOR_DECKS } from '../components/MarkBank/cards/juniorDecks';
import { JUNIOR_SUBJECTS, loadCards } from '../components/MarkBank/deck';

const ROOT = resolve(__dirname, '..');
type Region = { p: number; r: number[] };
type Group = { claimMax: number; perOption: number; options: string[]; perOptionSteps?: number[]; optionMarks?: number[];
  optionOf?: (number | null)[] };
type Authored = {
  id: string; year: number; section: string; questionRef: string; totalMarks: number; topicId: string;
  additionalTopicIds?: string[]; stem?: string; questionText: string; questionChoices?: string[];
  rows?: { kind: string; verbatim: string; marks: number | null; contextNote?: string; group?: Group }[];
  rubric?: { criteria: { id: string; label: string; maxMarks: number; bands?: { label: string; marks: number[] }[];
    lowerScale?: { maxMarks: number; contentAtMost: number; contentCriteria: string[]; bands: { marks: number[] }[] } }[] };
  sourceMaterial?: { regions?: Region[]; displayInline?: boolean }; additionalSourceMaterials?: { regions?: Region[] }[];
};
const authored: Authored[] = JSON.parse(readFileSync(resolve(ROOT, 'scripts/markbank/authored/jc-italian.json'), 'utf8'));
const filings = JSON.parse(readFileSync(resolve(ROOT, 'scripts/atlas-model/filings/jc-italian.json'), 'utf8'));
const card = (id: string) => authored.find(c => c.id === `jc-italian-${id}`)!;
const group = (id: string, row = 0) => card(id).rows![row].group!;

// The marks the paper prints for each section, and the cards each sitting makes. Listening (Section A, 140) has no card.
const SITTINGS: Record<number, { cards: number; B: number; C: number; questions: Record<string, number> }> = {
  2026: {
    cards: 30, B: 140, C: 80,
    questions: { Q9: 10, Q10: 14, Q11: 14, Q12: 16, Q13: 17, Q14: 29, Q15: 40, Q16: 46, Q17: 23, Q18: 11 },
  },
};

describe('Junior Cycle Italian deck', () => {
  it('is a Junior Cycle subject with one Common Level deck', () => {
    expect(JUNIOR_SUBJECTS.some(subject => subject.id === 'jc-italian')).toBe(true);
    expect(Object.keys(JUNIOR_DECKS['jc-italian'] ?? {})).toEqual(['common']);
  });

  for (const [year, sitting] of Object.entries(SITTINGS)) {
    it(`${year}: Reading and Writing carry the paper's marks, 220 in all; Listening has no card`, () => {
      const cards = authored.filter(c => c.year === Number(year));
      expect(cards).toHaveLength(sitting.cards);
      expect(cards.filter(c => c.section === 'A')).toEqual([]);
      const sum = (section: string) => cards.filter(c => c.section === section).reduce((s, c) => s + c.totalMarks, 0);
      expect([sum('B'), sum('C')]).toEqual([sitting.B, sitting.C]);
      const perQuestion: Record<string, number> = {};
      for (const c of cards) {
        const q = c.questionRef.match(/ (Q\d+)/)![1];
        perQuestion[q] = (perQuestion[q] ?? 0) + c.totalMarks;
      }
      expect(perQuestion).toEqual(sitting.questions);
      expect(sum('B') + sum('C')).toBe(220);
    });
  }

  // The census (paper_census.py, walker 'jit') reads 78 printed asks off the 2026 paper: 28 Listening, 37 Reading,
  // 13 Writing. Q11(f) "Poliziotto" is answered on the paper ("One answer is given", 8 in its box), so it is no ask.
  it('2026: the census counts 78 asks; every Reading and Writing ask is on a card; the 28 Listening asks wait', () => {
    const baseline = JSON.parse(readFileSync(resolve(ROOT, 'scripts/markbank/coverage-baseline.json'), 'utf8'))['jc-italian'];
    expect([baseline.leaves, baseline.covered, baseline.open, baseline.orphans]).toEqual([78, 50, 28, 0]);
    expect(card('2026-cl-q11-abcdegh').questionRef).toBe('2026 CL Q11(a), (b), (c), (d), (e), (g), (h)');
    expect(authored.some(c => /Q11\(f\)/.test(c.questionRef))).toBe(false);
  });

  it('2026: every reading part keeps the printed "write the answers in ITALIAN / ENGLISH"', () => {
    const governed = authored.filter(c => c.year === 2026 && /^2026 CL Q1[0-5]/.test(c.questionRef) && !/Q11/.test(c.questionRef));
    expect(governed).toHaveLength(25);
    for (const c of governed) {
      const language = c.questionRef.startsWith('2026 CL Q10') ? 'ITALIAN' : 'ENGLISH';
      expect(c.stem ?? '', c.id).toMatch(new RegExp(`write the answers? in ${language}\\.$`));
    }
  });

  it('2026: a reading text is on the card, drawn whole; a tick part offers the printed choices as buttons', () => {
    for (const c of authored.filter(c => c.year === 2026 && (c.section === 'B' || /Q18/.test(c.questionRef)))) {
      expect(c.sourceMaterial?.displayInline, c.id).toBe(true);
      expect(c.sourceMaterial?.regions?.length, c.id).toBeGreaterThan(0);
    }
    const ticks = authored.filter(c => c.questionChoices).map(c => [c.id.replace('jc-italian-2026-cl-', ''), c.questionChoices, c.rows!.map(r => r.verbatim)]);
    expect(ticks).toEqual([
      ['q10-d', ['Vero', 'Falso'], ['Vero']],
      ['q12-a', ['Rainbow', 'Wind'], ['Rainbow']],
      ['q12-c', ['storm', 'sunny'], ['Storm']],
      ['q13-a', ['go to the shop', 'take the dog for a walk'], ['Take the dog for a walk']],
      ['q14-bii', ['True', 'False'], ['False']],
      ['q14-c', ['help me', 'pick me up', 'push me down'], ['Pick me up']],
      ['q15-biii', ['True', 'False'], ['True']],
    ]);
    // Q14(a)(ii) asks for two ticks out of five; one-answer buttons would mark one, so the five stay printed lines.
    const two = card('2026-cl-q14-aii');
    expect(two.questionChoices).toBeUndefined();
    expect(two.questionText.split('\n').slice(1)).toEqual(['Butter', 'Coffee', 'Cream', 'Eggs', 'Flour']);
    expect(two.rows!.map(r => [r.verbatim, r.marks])).toEqual([['Coffee', 3], ['Eggs', 3]]);
  });

  it('2026: each matching is one card; any one right answer earns 4, then 2 for each more', () => {
    expect(group('2026-cl-q9-abcde')).toMatchObject({ claimMax: 5, options: ['A – 5', 'B – 3', 'C – 4', 'D – 1', 'E – 2'],
      perOptionSteps: [4, 0, 2, 2, 2] });
    expect(group('2026-cl-q11-abcdegh')).toMatchObject({ claimMax: 7,
      options: ['A – 3', 'B – 4', 'C – 7', 'D – 1', 'E – 2', 'G – 6', 'H – 5'], perOptionSteps: [4, 0, 2, 2, 2, 2, 2] });
    for (const id of ['2026-cl-q9-abcde', '2026-cl-q11-abcdegh']) {
      expect(card(id).rows![0].contextNote, id).toContain('Any one correct answer = 4 marks');
    }
  });

  it('2026: an answer the scheme scores lower is an option priced at its own marks, never above the part', () => {
    expect(group('2026-cl-q10-c')).toMatchObject({ claimMax: 1, optionMarks: [4, 3, 2], optionOf: [null, 0, 0] });
    expect(group('2026-cl-q13-b', 1)).toMatchObject({ options: ['Her school project (on ancient Rome)', 'Project', 'School'],
      optionMarks: [3, 1, 1] });
    expect(group('2026-cl-q15-a')).toMatchObject({ claimMax: 2, optionMarks: [3, 3, 3, 1, 1], optionOf: [null, null, null, 2, 2] });
    expect(group('2026-cl-q15-cii')).toMatchObject({ claimMax: 3, optionMarks: [4, 4, 4, 4, 4, 2, 2, 2],
      optionOf: [null, null, null, null, null, 1, 2, 4] });
    for (const c of authored) {
      for (const row of c.rows ?? []) {
        if (row.group?.optionMarks) expect(Math.max(...row.group.optionMarks), c.id).toBeLessThanOrEqual(row.group.perOption);
      }
    }
  });

  it('2026: Q15(d) pays its four answers 2 + 2 + 3 + 3, in the order the scheme prints, 10 in all', () => {
    expect(group('2026-cl-q15-d')).toMatchObject({ claimMax: 4, perOptionSteps: [2, 2, 3, 3] });
    expect(card('2026-cl-q15-d').rows![0].contextNote).toBe('(2+2+3+3)');
    expect(card('2026-cl-q15-d').totalMarks).toBe(10);
  });

  it('2026: the gap-fill is one card; its seven answers pay 4, 4, 6, 6, 9, 9, 11 as the scheme\'s count bands', () => {
    const g = group('2026-cl-q18-abcdefg');
    expect(g.claimMax).toBe(7);
    expect(g.perOptionSteps!.map((_, i) => g.perOptionSteps!.slice(0, i + 1).reduce((s, n) => s + n, 0))).toEqual([4, 4, 6, 6, 9, 9, 11]);
    expect(g.options[0]).toBe('(a) Filippo Scotti è NATO il 22 dicembre 1999.');
    expect(card('2026-cl-q18-abcdefg').questionText).toContain('(d) Filippo _________ l’attore.');
  });

  it('2026: each writing task is one card: 3, 2, 1 or 0 a point, then expression on its full or smaller scale', () => {
    const q16 = card('2026-cl-q16').rubric!.criteria;
    expect(q16.map(c => [c.id, c.maxMarks])).toEqual(
      [['p1', 3], ['p2', 3], ['p3', 3], ['p4', 3], ['p5', 3], ['p6', 3], ['p7', 3], ['p8', 3], ['expression', 22]]);
    expect(q16[0].bands!.map(band => band.marks)).toEqual([[3], [2], [1], [0]]);
    expect(q16[8].bands!.map(band => [band.marks[0], band.marks.at(-1)])).toEqual([[17, 22], [11, 16], [6, 10], [1, 5], [0, 0]]);
    const lower16 = q16[8].lowerScale!;
    expect([lower16.maxMarks, lower16.contentAtMost, lower16.contentCriteria.length]).toEqual([11, 12, 8]);
    expect(lower16.bands.map(band => [band.marks[0], band.marks.at(-1)])).toEqual([[9, 11], [7, 8], [5, 6], [1, 4], [0, 0]]);
    const q17 = card('2026-cl-q17-abcde').rubric!.criteria;
    expect(q17.map(c => [c.id, c.maxMarks])).toEqual(
      [['p1', 3], ['p2', 3], ['p3', 3], ['p4', 3], ['p5', 3], ['expression', 8]]);
    // The scheme prints this band name over two lines with its mark between them (build-deck SPLIT_BAND_NAMES).
    expect(q17[0].bands!.at(-1)!.label).toBe('Point inadequate or incomprehensible to Italian monoglot');
    const lower17 = q17[5].lowerScale!;
    expect([lower17.maxMarks, lower17.contentAtMost]).toEqual([4, 7]);
    expect(lower17.bands.map(band => band.marks)).toEqual([[4], [3], [2], [1], [0]]);
  });

  // A card's introduction never sends the student to a source the card does not show (desk, 15 Dec 2026).
  const SOURCE = '(?:article|account|sources?|extracts?|photographs?|posters?|documents?|pictures?|images?|illustrations?|diary(?: entry)?|letters?|email|blog|table|text|box|advertisements?|listings?|comments|poem|conversation|grid)';
  const POINTS_AT = new RegExp(`\\bfollowing (?:(?:two|three|four|\\d+) )?(?:text )?${SOURCE}\\b|\\b${SOURCE} (?:below|above|on the (?:previous|next|opposite) page)\\b`, 'i');
  it('a card with no source attached has no sentence in its introduction that points at one', () => {
    expect(POINTS_AT.test('Read the following text conversation.')).toBe(true);
    expect(POINTS_AT.test('using the words provided in the box below.')).toBe(true);
    const pointing = authored
      .filter(c => !c.sourceMaterial)
      .filter(c => [c.stem ?? '', c.questionText].join('\n').split(/(?<=[.?!])\s+|\n/).some(sentence => POINTS_AT.test(sentence)))
      .map(c => c.id);
    expect(pointing).toEqual([]);
  });

  // No source picture is cut through its own print (desk, 16 Dec 2026): jc_italian_edges.py cuts every region out of
  // the paper page and records what lies in its outermost pixels; a region with print on an edge passes only as a
  // photograph that fills its crop, looked at.
  it('no source picture is cut through its own print', () => {
    const edges: Record<string, { edges: Record<string, number>; fills: boolean }> = JSON.parse(
      readFileSync(resolve(ROOT, 'scripts/markbank/authoring/jc-italian-sittings/edges.json'), 'utf8'));
    const shown = new Set(authored.flatMap(c => [c.sourceMaterial, ...(c.additionalSourceMaterials ?? [])]
      .flatMap(source => source?.regions ?? [])
      .map(region => `${c.year} p${region.p} ${region.r.map(v => v.toFixed(3)).join(',')}`)));
    expect(shown.size).toBe(8);
    for (const key of shown) {
      expect(edges[key], `${key}: run scripts/markbank/authoring/jc_italian_edges.py`).toBeDefined();
      expect(edges[key].fills || Object.keys(edges[key].edges).length === 0, `${key}: ${JSON.stringify(edges[key].edges)}`).toBe(true);
    }
  });

  it('every built card is the authored card, filed under Italian topics in the Topic Atlas', async () => {
    const built = await loadCards('jc-italian', 'common');
    expect(built.map(c => c.id).sort()).toEqual(authored.map(c => c.id).sort());
    for (const c of authored) {
      const topics = [c.topicId, ...(c.additionalTopicIds ?? [])];
      expect(topics.every(topic => /^jc-italian-\d+-\d+$/.test(topic)), c.id).toBe(true);
      expect(topics, c.id).not.toContain('jc-italian-0-12');
      expect(filings.asks[c.id]?.[0], c.id).toEqual(topics);
    }
  });
});

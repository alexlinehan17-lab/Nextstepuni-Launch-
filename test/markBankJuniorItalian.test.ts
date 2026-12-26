/**
 * @license
 * SPDX-License-Identifier: Apache-2.0
 *
 * Junior Cycle Italian in Mark Bank (jc/terminals/italian.md, 16 Dec 2026).
 *
 * One Common Level paper a sitting, 360 marks: Section A Listening 140, Section B Reading 140, Section C Writing 80.
 * Every printed part has a card, and a listening card carries its year's SEC recording (25 Dec 2026). The cards are
 * written by scripts/markbank/authoring/jc_italian_cards.py, which refuses any card whose words are not the paper's
 * or whose rows are not the scheme's; this pins what it wrote, so a sitting that loses a part or a mark fails here.
 */
import { expectSavedTopics } from './helpers/authoredTopics';
import { describe, expect, it } from 'vitest';
import { readFileSync } from 'node:fs';
import { resolve } from 'node:path';
import { createHash } from 'node:crypto';
import HOSTED from '../components/MarkBank/hostedAudio.json';
import FIGURES from '../components/MarkBank/figures-jc-italian.json';
import { JUNIOR_DECKS } from '../components/MarkBank/cards/juniorDecks';
import { JUNIOR_SUBJECTS, loadCards } from '../components/MarkBank/deck';
import { ladderGroupMarks, optionGroupMarks, tariffReconciles, type SecCard } from '../types/markBank';

const ROOT = resolve(__dirname, '..');
type Region = { p: number; r: number[] };
type Group = { claimMax: number; perOption: number; options: string[]; perOptionSteps?: number[]; optionMarks?: number[];
  optionOf?: (number | null)[] };
type Authored = {
  id: string; year: number; section: string; questionRef: string; totalMarks: number; topicId: string;
  additionalTopicIds?: string[]; stem?: string; questionText: string; questionChoices?: string[]; questionChoicesPick?: number;
  questionFigureKey?: string; questionFigureIncludesPrompt?: boolean;
  audioMaterial?: { label: string; title: string; secFileid: string; canonicalUrl: string; playbackUrl: string };
  rows?: { kind: string; verbatim: string; marks: number | null; contextNote?: string; permittedMarks?: number[]; group?: Group }[];
  rubric?: { criteria: { id: string; label: string; maxMarks: number; permittedMarks?: number[];
    bands?: { label: string; marks: number[] }[];
    lowerScale?: { maxMarks: number; contentAtMost: number; contentCriteria: string[]; bands: { marks: number[] }[];
      permittedMarks?: number[] } }[] };
  sourceMaterial?: { regions?: Region[]; displayInline?: boolean }; additionalSourceMaterials?: { regions?: Region[] }[];
};
const every: Authored[] = JSON.parse(readFileSync(resolve(ROOT, 'scripts/markbank/authored/jc-italian.json'), 'utf8'));
// Reading and Writing. Section A has its own tests, on `every`.
const authored = every.filter(c => c.section !== 'A');
const filings = JSON.parse(readFileSync(resolve(ROOT, 'scripts/atlas-model/filings/jc-italian.json'), 'utf8'));
const card = (id: string) => every.find(c => c.id === `jc-italian-${id}`)!;
const group = (id: string, row = 0) => card(id).rows![row].group!;

// The marks the paper prints for each section, and the cards each sitting makes for Reading and Writing. Listening is below.
const SITTINGS: Record<number, { cards: number; B: number; C: number; questions: Record<string, number> }> = {
  2026: {
    cards: 30, B: 140, C: 80,
    questions: { Q9: 10, Q10: 14, Q11: 14, Q12: 16, Q13: 17, Q14: 29, Q15: 40, Q16: 46, Q17: 23, Q18: 11 },
  },
  2025: {
    cards: 24, B: 140, C: 80,
    questions: { Q9: 10, Q10: 16, Q11: 14, Q12: 12, Q13: 38, Q14: 15, Q15: 35, Q16: 50, Q17: 22, Q18: 8 },
  },
  2024: {
    cards: 27, B: 140, C: 80,
    questions: { Q9: 19, Q10: 18, Q11: 10, Q12: 25, Q13: 50, Q14: 16, Q15: 2, Q16: 18, Q17: 50, Q18: 12 },
  },
  2023: {
    cards: 28, B: 140, C: 80,
    questions: { Q9: 21, Q10: 20, Q11: 12, Q12: 4, Q13: 19, Q14: 36, Q15: 28, Q16: 10, Q17: 22, Q18: 48 },
  },
  2022: {
    cards: 28, B: 140, C: 80,
    questions: { Q9: 20, Q10: 16, Q11: 21, Q12: 17, Q13: 31, Q14: 25, Q15: 10, Q16: 46, Q17: 19, Q18: 15 },
  },
};

// Section A, 140 marks a sitting: the parts the paper prints under each question ('' is a question with no parts) and
// the marks the scheme prints. 2025 Q4(b) and (c) share a card: "this class" is the one (b) asks for.
const LISTENING: Record<number, { parts: string[]; marks: number[]; pictures: string }> = {
  2026: { parts: ['', '(a) (b)(i) (b)(ii)', '(a) (b) (c)', '(a) (b) (c)', '(a) (b) (c) (d)', '(a)(i) (a)(ii) (b)(i) (b)(ii) (c) (d)', '(a)(i) (a)(ii) (a)(iii) (b) (c)', '(a) (b) (c)'],
    marks: [9, 9, 24, 17, 16, 28, 25, 12], pictures: 'q1 q3-a q3-b q3-c' },
  2025: { parts: ['(a) (b) (c)', '(a) (b) (c)', '(a) (b)(i) (b)(ii) (c)', '(a) (b)–(c) (d)', '(a) (b) (c) (d)(i) (d)(ii) (e)', '(a) (b)(i) (b)(ii) (c) (d)', '(a) (b) (c) (d)', '(a) (b) (c)'],
    marks: [12, 14, 15, 14, 24, 17, 23, 21], pictures: 'q1-a q2-a q7-a q8-b q8-c' },
  2024: { parts: ['(a) (b)(i) (b)(ii)', '(a) (b) (c)', ' (a)| (b)| (c)', '(a) (b) (c) (d) (e)', '(a) (b) (c) (d) (e)', '(a) (b)(i) (b)(ii) (c)(i) (c)(ii) (d)(i) (d)(ii)', '(a) (b) (c) (d) (e)', '(a) (b) (c)'],
    marks: [9, 8, 6, 28, 27, 36, 13, 13], pictures: 'q8-c' },
  2023: { parts: ['(a) (b) (c) (d)', '(b) (c) (d) (e) (f)', '(a) (b) (c) (d) (e)', '(a) (b) (c) (d) (e)', '(a) (b)', '(a) (b) (c)', '(a) (b) (c)', '(a) (b) (c)'],
    marks: [12, 12, 24, 22, 6, 27, 23, 14], pictures: 'q1-a q1-d q2-b q2-c q2-d q2-e q2-f q4-a q5-a' },
  2022: { parts: ['(a) (b) (c)', '(a) (b) (c) (d)', '(a) (b) (c)', '(a) (b) (c) (d)', '(a) (b) (c) (d) (e) (f)', '(a) (b)(i) (b)(ii) (c)(i) (c)(ii) (d)', '(a) (b)', '(a) (b) (c) (d)'],
    marks: [12, 20, 12, 12, 34, 22, 8, 20], pictures: 'q1-a q2-b q8-d' },
};

describe('Junior Cycle Italian listening', () => {
  it.each(Object.keys(LISTENING).map(Number))('%i: every printed listening part has a card, at the scheme\'s marks, with the hosted recording', year => {
    const want = LISTENING[year];
    const cards = every.filter(c => c.year === year && c.section === 'A');
    expect(cards.map(c => c.questionRef)).toEqual(want.parts.flatMap((parts, i) => parts.split(parts.includes('|') ? '|' : ' ')
      .map(part => `${year} CL Q${i + 1}${part}`)));
    const question = (c: Authored) => Number(c.questionRef.match(/Q(\d+)/)![1]);
    expect(want.marks.map((_, i) => cards.filter(c => question(c) === i + 1).reduce((sum, c) => sum + c.totalMarks, 0))).toEqual(want.marks);
    expect(want.marks.reduce((a, b) => a + b)).toBe(140);
    const recording = 'JC013CLP017BV.mp3';
    expect(HOSTED).toContain(`audio/${year}/${recording}`);
    const url = `https://www.examinations.ie/archive/exampapers/${year}/${recording}`;
    for (const c of cards) {
      const audio = c.audioMaterial!;
      expect([audio.secFileid, audio.canonicalUrl, audio.playbackUrl], c.id).toEqual([recording, url, url]);
      expect(audio.label, c.id).toBe(`Question ${question(c)}`);
      expect(c.sourceMaterial, `${c.id}: beside a recording the card screen draws no source`).toBeUndefined();
      // How the recording is played is the examination hall's business, not the question's.
      expect(`${c.stem ?? ''} ${c.questionText}`, c.id).not.toMatch(/pauses during/);
    }
    expect(authored.filter(c => c.year === year && c.audioMaterial)).toEqual([]);
    const drawn = cards.filter(c => c.questionFigureKey);
    expect(drawn.map(c => c.id.replace(`jc-italian-${year}-cl-`, ''))).toEqual(want.pictures.split(' '));
    for (const c of drawn) {
      const figure = (FIGURES as Record<string, { src: string; md5: string }>)[c.questionFigureKey!];
      expect(c.questionFigureIncludesPrompt, c.id).toBe(false);
      expect(createHash('md5').update(readFileSync(resolve(ROOT, `public${figure.src}`))).digest('hex'), c.id).toBe(figure.md5);
    }
  });

  it('a printed list of boxes is the card\'s choices, and the scheme\'s ticked answers are among them', () => {
    const plain = (text: string) => text.toLowerCase().replace(/[–-]/g, ' ').replace(/\s+/g, ' ').replace('.', ':').replace(/^(the|a|0) ?(?=\w)/, '');
    const other: string[] = [];
    for (const c of every.filter(one => one.section === 'A' && one.questionChoices)) {
      const choices = c.questionChoices!.map(plain);
      const answers = c.rows!.flatMap(row => row.group?.options ?? [row.verbatim]);
      if (!answers.every(answer => choices.includes(plain(answer)))) other.push(`${c.id.replace('jc-italian-', '')}: ${answers}`);
    }
    // The scheme names the picture's subject, or words its answer its own way: its option number stays on the row.
    expect(other).toEqual(['2025-cl-q1-a: Cinema (Option 1)', '2025-cl-q2-a: Cameriera (Option 2)', '2023-cl-q8-c: No need to follow up (option 2)']);
  });

  it('a question that takes more than one tick says how many, and pays each right one as the scheme prints it', () => {
    expect(every.filter(c => c.questionChoicesPick).map(c => [c.id.replace('jc-italian-', ''), c.questionChoicesPick, c.questionChoices!.length, c.totalMarks]))
      .toEqual([['2024-cl-q4-b', 4, 4, 4], ['2024-cl-q6-ci', 2, 4, 4], ['2023-cl-q7-b', 2, 4, 8]]);
    expect(card('2024-cl-q6-ci').rows![0]).toMatchObject({ contextNote: 'If three options ticked, max = 2 marks', group: { claimMax: 2, perOption: 2 } });
  });

  it('marks printed by count pay by count, and a lesser answer sits under the answer it is part of', () => {
    expect(card('2026-cl-q1').rows![0].group).toMatchObject({ claimMax: 3, perOptionSteps: [6, 2, 1] });
    expect(card('2025-cl-q7-c').rows!.map(row => row.group!.optionMarks)).toEqual([[4, 3], [6, 3]]);
    expect(card('2025-cl-q8-a').rows![0].group).toMatchObject({ claimMax: 5, perOptionSteps: [1, 1, 1, 2, 5] });
    expect(card('2026-cl-q5-b').rows![0].group).toMatchObject({ claimMax: 2, perOption: 3, optionOf: [null, null, null, 1, 2, 2, 2, 1, 2] });
    expect(card('2026-cl-q7-c').rows!.map(row => [row.permittedMarks, row.contextNote])).toEqual([[[0, 3, 5], 'Partial = 3 marks'], [[0, 3, 5], 'Partial = 3 marks']]);
  });
});

describe('Junior Cycle Italian deck', () => {
  it('is a Junior Cycle subject with one Common Level deck', () => {
    expect(JUNIOR_SUBJECTS.some(subject => subject.id === 'jc-italian')).toBe(true);
    expect(Object.keys(JUNIOR_DECKS['jc-italian'] ?? {})).toEqual(['common']);
  });

  for (const [year, sitting] of Object.entries(SITTINGS)) {
    it(`${year}: Reading and Writing carry the paper's marks, 220 in all`, () => {
      const cards = authored.filter(c => c.year === Number(year));
      expect(cards).toHaveLength(sitting.cards);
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

  // The census (paper_census.py, walker 'jit') reads 78 printed asks off the 2026 paper (28 Listening, 37 Reading,
  // 13 Writing), 73 off the 2025 paper (32 Listening, 41 Reading and Writing), 72 off the 2024 paper (32 Listening,
  // 40 Reading and Writing), 62 off the 2023 paper (30 Listening, 32 Reading and Writing: its two matchings, Q9
  // and Q11, print no lettered parts, so each is one ask) and 68 off the 2022 paper (32 Listening, 36 Reading and
  // Writing). A grid row the paper answers ("One example is given": 2026 Q11(f), 2025 Q9(e), Q11(f), Q12(a),
  // 2024 Q10(g), 2023 Q2(a)) is no ask, nor is a gap the paper fills in bold (2022 Q18(a), "va _____a scuola_____").
  it('the census counts 353 asks over 2022 to 2026, and every one is on a card', () => {
    const baseline = JSON.parse(readFileSync(resolve(ROOT, 'scripts/markbank/coverage-baseline.json'), 'utf8'))['jc-italian'];
    expect([baseline.leaves, baseline.covered, baseline.open, baseline.orphans]).toEqual([353, 353, 0, 0]);
    expect(every.some(c => /^2023 .*Q2\(a\)/.test(c.questionRef))).toBe(false);
    expect(authored.some(c => /^2022 .*Q18\(a\)/.test(c.questionRef))).toBe(false);
    expect(card('2024-cl-q10-abcdef').questionRef).toBe('2024 CL Q10(a)–(f)');
    expect(authored.some(c => /^2024 .*Q10\(g\)/.test(c.questionRef))).toBe(false);
    expect(card('2026-cl-q11-abcdegh').questionRef).toBe('2026 CL Q11(a), (b), (c), (d), (e), (g), (h)');
    expect(authored.some(c => /^2026 .*Q11\(f\)/.test(c.questionRef))).toBe(false);
    expect(card('2025-cl-q9-abcdf').questionRef).toBe('2025 CL Q9(a), (b), (c), (d), (f)');
    expect(card('2025-cl-q11-abcdegh').questionRef).toBe('2025 CL Q11(a), (b), (c), (d), (e), (g), (h)');
    expect(card('2025-cl-q12-bcdefg').questionRef).toBe('2025 CL Q12(b)–(g)');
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
    const ticks = authored.filter(c => c.year === 2026 && c.questionChoices).map(c => [c.id.replace('jc-italian-2026-cl-', ''), c.questionChoices, c.rows!.map(r => r.verbatim)]);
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
    // A stepped group pays at most its highest step; a partial never more than its answer.
    for (const c of authored) {
      for (const row of c.rows ?? []) {
        const g = row.group;
        if (!g?.optionMarks) continue;
        const top = g.perOptionSteps ? Math.max(...g.perOptionSteps) : g.perOption;
        expect(Math.max(...g.optionMarks), c.id).toBeLessThanOrEqual(top);
        g.optionOf?.forEach((of, i) => { if (of !== null) expect(g.optionMarks![i], `${c.id} ${i}`).toBeLessThanOrEqual(g.optionMarks![of]); });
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

  it('2025: every reading part keeps the printed "write the answer(s) in ITALIAN / ENGLISH"', () => {
    const governed = authored.filter(c => c.year === 2025 && /^2025 CL Q1[035]/.test(c.questionRef));
    expect(governed).toHaveLength(16);
    for (const c of governed) {
      const language = c.questionRef.startsWith('2025 CL Q10') ? 'ITALIAN' : 'ENGLISH';
      expect(c.stem ?? '', c.id).toMatch(new RegExp(`answers? in\\s+${language}\\.$`));
    }
  });

  it('2025: a reading text is on the card, drawn whole; a tick part offers the printed choices as buttons', () => {
    for (const c of authored.filter(c => c.year === 2025 && (c.section === 'B' || /Q18/.test(c.questionRef)))) {
      expect(c.sourceMaterial?.displayInline, c.id).toBe(true);
      expect(c.sourceMaterial?.regions?.length, c.id).toBeGreaterThan(0);
    }
    const ticks = authored.filter(c => c.year === 2025 && c.questionChoices).map(c => [c.id.replace('jc-italian-2025-cl-', ''), c.questionChoices, c.rows!.map(r => r.verbatim)]);
    expect(ticks).toEqual([
      ['q10-a', ['Fumetto', 'Cucina', 'Musica'], ['Fumetto']],
      ['q10-c', ['Vero', 'Falso'], ['Vero']],
      ['q13-ai', ['True', 'False'], ['True']],
      ['q13-d', ['Vita', 'Famiglia', 'Nonno', 'Peperoni'], ['Nonno']],
      ['q15-di', ['True', 'False'], ['False']],
    ]);
  });

  // 2025's own rule for one right answer: 4 marks in the three grids, 6 in Q14 (scheme pp. 8 and 10).
  it('2025: each matching is one card; one right answer alone earns 4 (Q14: 6), then 2 (Q14: 3) for each more', () => {
    expect(group('2025-cl-q9-abcdf')).toMatchObject({ claimMax: 5, options: ['(a) 6', '(b) 4', '(c) 5', '(d) 1', '(f) 3'],
      perOptionSteps: [4, 0, 2, 2, 2] });
    expect(group('2025-cl-q11-abcdegh')).toMatchObject({ claimMax: 7, perOptionSteps: [4, 0, 2, 2, 2, 2, 2] });
    expect(group('2025-cl-q12-bcdefg')).toMatchObject({ claimMax: 6, perOptionSteps: [4, 0, 2, 2, 2, 2] });
    for (const id of ['2025-cl-q9-abcdf', '2025-cl-q11-abcdegh', '2025-cl-q12-bcdefg']) {
      expect(card(id).rows![0].contextNote, id).toContain('* 1 correct answer only = 4 marks');
    }
    // The scheme prints each question beside its name: the button carries both, joined by the dash.
    expect(group('2025-cl-q14')).toMatchObject({ claimMax: 5, perOptionSteps: [6, 0, 3, 3, 3] });
    expect(group('2025-cl-q14').options[0]).toBe('Who plays in a band? — Daria');
    expect(card('2025-cl-q14').rows![0].contextNote).toContain('1 correct answer only = 6 marks');
    expect(card('2025-cl-q14').questionText).toContain('Example: Who will be going to Austria? Veronica');
  });

  it('2025: uneven splits pay as printed; a partial or lesser answer is priced at its own marks under its point', () => {
    expect(group('2025-cl-q13-b')).toMatchObject({ claimMax: 6, perOptionSteps: [2, 1, 1, 1, 1, 6] });
    expect(group('2025-cl-q15-cii')).toMatchObject({ claimMax: 4, perOptionSteps: [4, 2, 2, 2] });
    expect(group('2025-cl-q13-aii')).toMatchObject({ claimMax: 4, perOption: 3, optionMarks: [3, 3, 3, 3, 1, 1, 1, 1],
      optionOf: [null, null, null, null, 0, 1, 2, 3] });
    expect(group('2025-cl-q13-aii').options[4]).toBe('Her grandmother sold clothing — Partial answer');
    expect(group('2025-cl-q15-ci')).toMatchObject({ claimMax: 1, perOption: 3, optionMarks: [3, 2, 2], optionOf: [null, 0, 0] });
    expect(card('2025-cl-q18-a').rows!.map(r => [r.verbatim, r.marks])).toEqual(
      [['Nome', 2], ['Cognome', 2], ['Data di nascita', 1], ['Nazionalità', 1]]);
  });

  // The 2025 grids leave marks out: Q16's point out of 4 is 4, 2, 1 or 0; Q17's out of 4 is 4, 3 or 0 and out of 3 is
  // 3, 1 or 0 (scheme pp. 12, 15-16). A criterion is placed only on the marks its grid prints.
  it('2025: a writing point is placed only on the marks its grid prints, then expression on its full or smaller scale', () => {
    const q16 = card('2025-cl-q16');
    const k16 = q16.rubric!.criteria;
    expect(k16.map(k => [k.id, k.maxMarks])).toEqual([['p1', 3], ['p2', 3], ['p3', 3], ['p4', 3], ['p5', 3], ['p6', 3],
      ['p7', 3], ['p8', 4], ['p9', 3], ['expression', 22]]);
    expect(k16[7].bands!.map(band => band.marks)).toEqual([[4], [2], [1], [0]]);
    expect(k16[7].permittedMarks).toEqual([0, 1, 2, 4]);
    expect(k16[0].permittedMarks).toEqual([0, 1, 2, 3]);
    // The scheme misprints the first point ("Dettaglie personali"): its label is the paper's line, and the build
    // (build-deck.mjs, Italian only) traces it there.
    expect(k16[0].label).toBe('Dettagli personali (nome, età, data di nascita).');
    expect(k16.slice(0, 9).every(k => q16.questionText.split('\n').includes(k.label))).toBe(true);
    expect([k16[9].lowerScale!.maxMarks, k16[9].lowerScale!.contentAtMost, k16[9].lowerScale!.contentCriteria.length]).toEqual([11, 14, 9]);
    const k17 = card('2025-cl-q17').rubric!.criteria;
    expect(k17.map(k => [k.id, k.maxMarks, k.permittedMarks])).toEqual([
      ['p1', 2, [0, 1, 2]], ['p2', 3, [0, 1, 3]], ['p3', 3, [0, 1, 3]], ['p4', 2, [0, 1, 2]], ['p5', 4, [0, 3, 4]],
      ['expression', 8, [0, 1, 2, 3, 4, 5, 6, 7, 8]]]);
    expect([k17[5].lowerScale!.maxMarks, k17[5].lowerScale!.contentAtMost]).toEqual([4, 7]);
  });

  // 2024's paper prints its tick in a Wingdings 2 font, puts "Section B Reading 140 marks" on one line, and runs
  // Q17(a) to (vii): jc_italian_paper.py reads all three, so the stems keep their tick, Q9 to Q15 are Reading and
  // Q16 to Q18 Writing, and Q17's eight points are one card.
  it('2024: the printed tick, the one-line Section B heading and Q17(a)(v) to (vii) are read off the paper', () => {
    expect(card('2024-cl-q9-c').stem).toContain('Tick (✓) the correct box where boxes are given');
    expect(card('2024-cl-q14-a').questionText.split('\n')[1]).toBe('Tick (✓) both correct answers. (paragraph 1)');
    const cards = authored.filter(c => c.year === 2024);
    expect(cards.filter(c => c.section === 'B').map(c => c.questionRef.match(/ (Q\d+)/)![1])).not.toContain('Q16');
    expect(new Set(cards.filter(c => c.section === 'C').map(c => c.questionRef.match(/ (Q\d+)/)![1]))).toEqual(new Set(['Q16', 'Q17', 'Q18']));
    expect(card('2024-cl-q17-aiaiiaiiiaivavaviaviib').questionRef).toBe(
      '2024 CL Q17(a)(i), (a)(ii), (a)(iii), (a)(iv), (a)(v), (a)(vi), (a)(vii), (b)');
  });

  it('2024: the matching pays 3 an answer with no "one answer only" rule; a tick part with boxes has its buttons', () => {
    expect(group('2024-cl-q10-abcdef')).toMatchObject({ claimMax: 6, perOption: 3 });
    expect(group('2024-cl-q10-abcdef').perOptionSteps).toBeUndefined();
    expect(card('2024-cl-q10-abcdef').rows![0].contextNote).toBe('18 marks; 3 marks each');
    expect(card('2024-cl-q9-c').questionChoices).toEqual(['Vero', 'Falso']);
    // "Tick both" takes two answers, so its options stay printed lines, not a one-answer choice.
    expect(card('2024-cl-q14-a').questionChoices).toBeUndefined();
    expect(card('2024-cl-q14-a').rows!.map(r => [r.verbatim, r.marks])).toEqual(
      [['More independence (option 3)', 3], ['New friends (option 4)', 3]]);
    // (e)(ii) asks about the box ticked in (i): one card, (i) with its two buttons, (ii) written.
    expect((card('2024-cl-q14-eieii') as Authored & { partChoices?: unknown }).partChoices).toEqual(
      [{ part: 'e-i', options: ['Yes', 'No'] }, { part: 'e-ii', options: [] }]);
  });

  it('2024: a printed count or split keeps its own steps', () => {
    expect(group('2024-cl-q12-a')).toMatchObject({ claimMax: 5, perOptionSteps: [4, 2, 2, 2, 5] });
    expect(card('2024-cl-q12-a').rows![0].contextNote).toContain('5 elements = 15');
    expect(group('2024-cl-q13-b')).toMatchObject({ claimMax: 6, perOptionSteps: [2, 2, 2, 2, 2, 6] });
    expect(group('2024-cl-q13-c')).toMatchObject({ claimMax: 5, perOptionSteps: [2, 2, 2, 2, 6] });
    expect(group('2024-cl-q13-d')).toMatchObject({ claimMax: 8, perOptionSteps: [1, 1, 1, 1, 1, 1, 2, 4] });
    expect(group('2024-cl-q13-e')).toMatchObject({ claimMax: 4, perOption: 1 });
    expect(group('2024-cl-q13-e').options).toHaveLength(22);
  });

  // Q18's form pays six fields 1 mark and three "2 marks ... (1 each)": one criterion row, each field a part placed
  // on the marks it can earn, so a field with one of its two answers takes 1.
  it('2024: the form is one card; a field paid "(1 each)" for two answers is placed on 0, 1 or 2', () => {
    const row = card('2024-cl-q18').rows![0] as unknown as { kind: string; marks: number;
      parts: { verbatim: string; marks: number; permittedMarks: number[] }[] };
    expect([row.kind, row.marks]).toEqual(['criterion', 12]);
    expect(row.parts.map(p => [p.verbatim, p.marks, p.permittedMarks])).toEqual([
      ['Nome', 1, [0, 1]], ['Cognome', 1, [0, 1]], ['Numero di telefono', 1, [0, 1]], ['Data di nascita', 1, [0, 1]],
      ['Email', 1, [0, 1]], ['Nazionalità', 1, [0, 1]], ['Materie Preferite', 2, [0, 1, 2]],
      ['Personalità', 2, [0, 1, 2]], ['Tempo Libero', 2, [0, 1, 2]]]);
  });

  // The 2024 grids (scheme pp. 11, 14): Q16's point out of 3 is 3, 1 or 0 and its point out of 1 is 1 or 0; Q17's
  // points (a)(vi), (vii) and (b) out of 5 are 5, 2, 1 or 0.
  it('2024: each writing task is one card, a point placed only on the marks its grid prints', () => {
    const k16 = card('2024-cl-q16').rubric!.criteria;
    expect(k16.map(k => [k.id, k.maxMarks, k.permittedMarks])).toEqual([['p1', 3, [0, 1, 3]], ['p2', 2, [0, 1, 2]],
      ['p3', 1, [0, 1]], ['p4', 2, [0, 1, 2]], ['p5', 2, [0, 1, 2]], ['expression', 8, [0, 1, 2, 3, 4, 5, 6, 7, 8]]]);
    expect([k16[5].lowerScale!.maxMarks, k16[5].lowerScale!.contentAtMost, k16[5].lowerScale!.contentCriteria.length]).toEqual([4, 5, 5]);
    const q17 = card('2024-cl-q17-aiaiiaiiiaivavaviaviib');
    const k17 = q17.rubric!.criteria;
    expect(k17.map(k => k.maxMarks)).toEqual([3, 3, 3, 3, 3, 5, 5, 5, 20]);
    expect(k17[5].permittedMarks).toEqual([0, 1, 2, 5]);
    expect(k17[0].permittedMarks).toEqual([0, 1, 2, 3]);
    expect(k17[7].label).toBe('(b) Che cosa ti piace fare con i tuoi amici durante il fine settimana?');
    expect([k17[8].lowerScale!.maxMarks, k17[8].lowerScale!.contentAtMost, k17[8].lowerScale!.contentCriteria.length]).toEqual([10, 15, 8]);
  });

  // 2023 (scheme JC013CLP000EV): the matchings print a grid, not lettered parts, and no "one answer only" rule.
  it('2023: each matching is the whole question on one card, paid 3 (Q9) or 2 (Q11) an answer as the scheme prints', () => {
    expect(group('2023-cl-q9')).toMatchObject({ claimMax: 7, perOption: 3 });
    expect(group('2023-cl-q9').perOptionSteps).toBeUndefined();
    expect(group('2023-cl-q9').options).toEqual(['A — 5', 'B — 6', 'C — 7', 'D — 1', 'E — 4', 'G — 8', 'H — 3']);
    expect(card('2023-cl-q9').rows![0].contextNote).toBe('21 marks; 3 marks each');
    expect(group('2023-cl-q11')).toMatchObject({ claimMax: 6, perOption: 2 });
    expect(group('2023-cl-q11').options).toEqual(['A — 4', 'B — 6', 'C — 7', 'D — 3', 'F — 5', 'G — 1']);
    expect(card('2023-cl-q12-a').questionChoices).toEqual(['Carnevale', 'Ferragosto', 'Natale', 'Pasqua']);
    expect(card('2023-cl-q12-b').questionChoices).toEqual(['Babbo Natale', 'Befana', 'Pinocchio']);
  });

  it('2023: a split answer pays each half; a lesser answer is priced at its own marks under its point', () => {
    // Q10(a) "Casa del cinema a Roma (4+4)": "Casa / Cinema" alone is the scheme's 3.
    expect(group('2023-cl-q10-a')).toMatchObject({ claimMax: 2, perOption: 4, optionMarks: [4, 4, 3], optionOf: [null, null, 0] });
    expect(optionGroupMarks(group('2023-cl-q10-a') as Required<Group>, [2, 1])).toBe(7);
    expect(optionGroupMarks(group('2023-cl-q10-a') as Required<Group>, [0, 1])).toBe(8);
    // Q14(b)(i) "Two of (2+2)", each answer's halves "(1+1)": a half is a partial of its answer.
    const b = group('2023-cl-q14-bibii');
    expect(b.options.slice(0, 4)).toEqual(['Sam', 'His favourite cousin', 'who is best friend', 'friend from childhood']);
    expect([b.optionMarks, b.optionOf]).toEqual([[2, 2, 2, 2, 1, 1, 1, 1, 1], [null, null, null, null, 1, 1, 2, 2, 3]]);
    expect(optionGroupMarks(b as Required<Group>, [4, 5])).toBe(1);
    expect(optionGroupMarks(b as Required<Group>, [0, 4, 6])).toBe(3);
    expect(group('2023-cl-q14-bibii', 1)).toMatchObject({ options: ['A month and a half', 'a month'], optionMarks: [3, 1] });
    // Q14(d): the scheme's marks cell "4 marks" sits inside its first answer's wrapped line; the answer reads whole.
    expect(group('2023-cl-q14-d').options[0]).toBe('She studies Italian in school / She has studied Italian for two years');
    // "Because she loves languages" is an answer of its own at 1, not a lesser form of the second (desk, 17 Dec 2026).
    expect(group('2023-cl-q14-d')).toMatchObject({ claimMax: 2, perOption: 2, optionMarks: [2, 2, 1, 1], optionOf: [null, null, 0, null] });
  });

  it('2023: a printed count keeps its own steps, a step that pays nothing included', () => {
    // Q14(c)(ii) 7 elements = 10: six right 6, five right 5, three or more missing 4.
    const dish = group('2023-cl-q14-cicii', 1) as Group & { perOptionSteps: number[] };
    expect(dish).toMatchObject({ claimMax: 7, perOptionSteps: [4, 0, 0, 0, 1, 1, 4] });
    expect([1, 4, 5, 6, 7].map(n => ladderGroupMarks(dish, [...Array(n).keys()]))).toEqual([4, 4, 5, 6, 10]);
    // Q15(b) "(2+2+2+6)" pays by count: four full answers, 2, 2, 2 then 6; the two "= 1 mark" lines are the row's
    // note, as printed (desk, 17 Dec 2026).
    const sister = group('2023-cl-q15-b') as Group & { perOptionSteps: number[] };
    expect(sister).toMatchObject({ claimMax: 4, perOptionSteps: [2, 2, 2, 6] });
    expect([sister.options.length, sister.optionMarks, sister.optionOf]).toEqual([4, undefined, undefined]);
    expect(card('2023-cl-q15-b').rows![0].contextNote).toBe('(2+2+2+6); - She studied Italian / At university = 1 mark; - She’s organised = 1 mark');
    expect([[0, 1, 2, 3], [3], [0], [3, 0], [0, 1, 2]].map(c => ladderGroupMarks(sister, c))).toEqual([12, 2, 2, 4, 6]);
  });

  it('2023: a part that asks only through a pronoun joins the part it leans on; one with its own pointer stands', () => {
    expect(card('2023-cl-q14-aiaii').questionRef).toBe('2023 CL Q14(a)(i), (a)(ii)');
    expect(card('2023-cl-q14-bibii').questionRef).toBe('2023 CL Q14(b)(i), (b)(ii)');
    expect((card('2023-cl-q14-cicii') as Authored & { partChoices?: unknown }).partChoices).toEqual(
      [{ part: 'c-i', options: ['True', 'False'] }, { part: 'c-ii', options: [] }]);
    expect((card('2023-cl-q15-gigii') as Authored & { partChoices?: unknown }).partChoices).toEqual(
      [{ part: 'g-i', options: ['Yes', 'No'] }, { part: 'g-ii', options: [] }]);
    expect(card('2023-cl-q13-cii').questionText).toBe('Quante lezioni offre?\n(sezione 3)');
  });

  it('2023: the form pays its fields 1 each and "Lingue parlate" 2; the writing tasks keep the scheme\'s points', () => {
    const row = card('2023-cl-q16').rows![0] as unknown as { kind: string; marks: number;
      parts: { verbatim: string; marks: number; permittedMarks: number[] }[] };
    expect([row.kind, row.marks]).toEqual(['criterion', 10]);
    expect(row.parts.map(p => p.marks)).toEqual([1, 1, 1, 1, 1, 1, 2, 1, 1]);
    expect(row.parts[6]).toMatchObject({ verbatim: 'Lingue parlate', permittedMarks: [0, 1, 2] });
    // Q17 prints five bullets; the scheme marks six points, "La data e l'ora" split into date and time.
    const k17 = card('2023-cl-q17').rubric!.criteria;
    expect(card('2023-cl-q17').questionText.split('\n').filter(l => l.startsWith('• '))).toHaveLength(5);
    expect(k17.map(k => [k.maxMarks, k.permittedMarks?.length])).toEqual([[2, 3], [2, 3], [2, 3], [2, 3], [2, 3], [2, 3], [10, 11]]);
    expect(k17.slice(2, 4).map(k => k.label)).toEqual(['La data della partita', 'L’ora della partita']);
    expect([k17[6].lowerScale!.maxMarks, k17[6].lowerScale!.contentAtMost, k17[6].lowerScale!.contentCriteria.length]).toEqual([5, 6, 6]);
    const k18 = card('2023-cl-q18').rubric!.criteria;
    expect(k18.map(k => k.maxMarks)).toEqual([3, 3, 3, 3, 3, 3, 5, 5, 20]);
    expect(k18[6].permittedMarks).toEqual([0, 1, 2, 5]);
    expect([k18[8].lowerScale!.maxMarks, k18[8].lowerScale!.contentAtMost, k18[8].lowerScale!.contentCriteria.length]).toEqual([10, 14, 8]);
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

  // 2022: the three matchings print their key as a column with the example in its place.
  it('2022: each matching pays every row of the printed key, the example row left out', () => {
    const rows = (id: string) => card(id).rows!.map(r => [r.verbatim, r.marks]);
    expect(rows('2022-cl-q9')).toEqual([['Ecco il suo caffè. — E', 4], ['Il treno per Roma parte alle 11.45. — D', 4],
      ['Non si attraversa con il semaforo rosso! — F', 4], ['I compiti di matematica di oggi sono a pagina 48. — A', 4],
      ['Ahi, che mal di denti! — B', 4]]);
    expect(rows('2022-cl-q11').map(r => r[0])).toEqual(['STAZIONE — F', 'Ufficio Postale — E', 'POLIZIA — B',
      'Fermata dell’autobus — H', 'Informazioni Turistiche — A', 'SUPERMERCATO — C', 'AREA PEDONALE — G']);
    expect(rows('2022-cl-q15').map(r => String(r[0]).split(' — ')[1])).toEqual(['Samir', 'Agnese', 'Maya', 'Tiziano', 'Teresa']);
    expect(['2022-cl-q10-a', '2022-cl-q10-b', '2022-cl-q10-c'].map(id => card(id).questionChoices)).toEqual(
      [['Vero', 'Falso'], ['Vero', 'Falso'], ['Vero', 'Falso']]);
    expect(card('2022-cl-q18-d').questionChoices).toEqual(['a Italia', 'in Italia', 'su Italia']);
  });

  it('2022: a part printed beside its picture is an ask; a missing element is a partial of its own answer', () => {
    // Q12(a) sits to the right of the sick note; "(1+2 marks)" stays on the answers the scheme splits.
    expect(card('2022-cl-q12-a').questionRef).toBe('2022 CL Q12(a)');
    expect(group('2022-cl-q12-a')).toMatchObject({ claimMax: 3, perOption: 3 });
    expect(group('2022-cl-q12-a').options[0]).toBe('small/slight/pain/ache in stomach (1+2 marks)');
    // Q13(d) "Any four of", 2 a point; "Missing element = 1 mark" under each of the eight.
    const d = group('2022-cl-q13-d');
    expect([d.claimMax, d.options.length, d.optionMarks, d.optionOf]).toEqual([4, 16,
      [2, 2, 2, 2, 2, 2, 2, 2, 1, 1, 1, 1, 1, 1, 1, 1], [null, null, null, null, null, null, null, null, 0, 1, 2, 3, 4, 5, 6, 7]]);
    expect(optionGroupMarks(d as Required<Group>, [0, 8])).toBe(2);
    expect(optionGroupMarks(d as Required<Group>, [8, 9, 2, 3])).toBe(6);
    expect(group('2022-cl-q13-eii')).toMatchObject({ claimMax: 1, optionMarks: [8, 4], optionOf: [null, 0] });
  });

  it('2022: the letter is one card of eight points; the form pays an unprinted 0 on its own scales', async () => {
    const k16 = card('2022-cl-q16-abcdefgh').rubric!.criteria;
    expect(card('2022-cl-q16-abcdefgh').questionRef).toBe('2022 CL Q16(a)–(h)');
    expect(k16.map(k => k.maxMarks)).toEqual([4, 4, 4, 4, 4, 4, 4, 4, 14]);
    expect([k16[8].lowerScale!.maxMarks, k16[8].lowerScale!.contentAtMost, k16[8].lowerScale!.contentCriteria.length]).toEqual([7, 16, 8]);
    // Q17: the scheme prints no 0 band; a field left blank still scores 0. Expression reads the last two points only.
    const k17 = card('2022-cl-q17').rubric!.criteria;
    expect(k17.map(k => [k.maxMarks, k.permittedMarks])).toEqual([[3, [0, 3]], [3, [0, 3]], [1, [0, 1]], [1, [0, 1]],
      [1, [0, 1]], [1, [0, 1]], [1, [0, 1]], [2, [0, 1, 2]], [2, [0, 2]], [4, [0, 1, 2, 4]]]);
    expect(k17[9].lowerScale).toMatchObject({ maxMarks: 2, contentAtMost: 2, contentCriteria: ['p8', 'p9'], permittedMarks: [0, 1, 2] });
    // The app's tariff check (types/markBank.ts) takes the unprinted 0 as the build does; a printed 0 is still one band.
    const built = await loadCards('jc-italian', 'common');
    const q17 = built.find(c => c.id === 'jc-italian-2022-cl-q17') as SecCard;
    expect(tariffReconciles(q17)).toBe(true);
    const doubled = JSON.parse(JSON.stringify(q17)) as SecCard & { rubric: { criteria: { bands?: { marks: number[] }[] }[] } };
    doubled.rubric.criteria[0].bands!.push({ ...doubled.rubric.criteria[0].bands![0], marks: [3] });
    expect(tariffReconciles(doubled)).toBe(false);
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
    expect(shown.size).toBe(45);
    for (const key of shown) {
      expect(edges[key], `${key}: run scripts/markbank/authoring/jc_italian_edges.py`).toBeDefined();
      expect(edges[key].fills || Object.keys(edges[key].edges).length === 0, `${key}: ${JSON.stringify(edges[key].edges)}`).toBe(true);
    }
  });

  it('every built card is the authored card, filed under Italian topics in the Topic Atlas', async () => {
    const built = await loadCards('jc-italian', 'common');
    expect(built.map(c => c.id).sort()).toEqual(every.map(c => c.id).sort());
    for (const c of every) {
      const topics = [c.topicId, ...(c.additionalTopicIds ?? [])];
      expect(topics.every(topic => /^jc-italian-\d+-\d+$/.test(topic)), c.id).toBe(true);
      expect(topics, c.id).not.toContain('jc-italian-0-12');
      expect(topics.some(topic => /^jc-italian-0-[0-3]$/.test(topic)), c.id).toBe(c.section === 'A');
      expectSavedTopics(filings, c.id, topics);
    }
  });
});

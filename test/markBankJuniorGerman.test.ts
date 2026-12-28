/**
 * @license
 * SPDX-License-Identifier: Apache-2.0
 *
 * Junior Cycle German in Mark Bank (jc/terminals/german.md, 16 Dec 2026).
 *
 * One Common Level paper a sitting, 360 marks: Section A Listening 140, Section B Reading 140, Section C Writing 80.
 * Every printed part has a card, and a listening card carries its year's SEC recording (25 Dec 2026). The cards are
 * written by scripts/markbank/authoring/jc_german_cards.py, which refuses any card whose words are not the paper's
 * or whose rows are not the scheme's; this pins what it wrote, so a sitting that loses a part or a mark fails here.
 */
import { expectSavedTopics } from './helpers/authoredTopics';
import { describe, expect, it } from 'vitest';
import { readFileSync } from 'node:fs';
import { resolve } from 'node:path';
import { createHash } from 'node:crypto';
import HOSTED from '../components/MarkBank/hostedAudio.json';
import FIGURES from '../components/MarkBank/figures-jc-german.json';
import { JUNIOR_DECKS } from '../components/MarkBank/cards/juniorDecks';
import { JUNIOR_SUBJECTS, loadCards } from '../components/MarkBank/deck';

const ROOT = resolve(__dirname, '..');
type Region = { p: number; r: number[] };
type Authored = {
  schemePages?: number[];
  id: string; year: number; section: string; questionRef: string; totalMarks: number; topicId: string;
  additionalTopicIds?: string[]; stem?: string; questionText: string; questionChoices?: string[];
  partChoices?: { part: string; options: string[] }[];
  rows?: { kind: string; verbatim: string; marks: number | null; permittedMarks?: number[]; contextNote?: string;
    group?: { claimMax: number; perOption: number; perOptionSteps?: number[]; options?: string[]; optionMarks?: number[] } }[];
  rubric?: { criteria: { id: string; maxMarks: number }[] };
  questionFigureKey?: string; questionFigureIncludesPrompt?: boolean;
  audioMaterial?: { label: string; title: string; secFileid: string; canonicalUrl: string; playbackUrl: string };
  sourceMaterial?: { regions?: Region[]; displayInline?: boolean }; additionalSourceMaterials?: { regions?: Region[] }[];
};
const authored: Authored[] = JSON.parse(readFileSync(resolve(ROOT, 'scripts/markbank/authored/jc-german.json'), 'utf8'));
const filings = JSON.parse(readFileSync(resolve(ROOT, 'scripts/atlas-model/filings/jc-german.json'), 'utf8'));
const card = (id: string) => authored.find(c => c.id === `jc-german-${id}`)!;

// The marks the scheme prints for each question, and the cards each sitting makes for Reading and Writing. Listening is below.
const SITTINGS: Record<number, { cards: number; B: number; C: number; questions: Record<string, number> }> = {
  2022: {
    cards: 25, B: 140, C: 80,
    questions: { Q11: 20, Q12: 15, Q13: 14, Q14: 39, Q15: 12, Q16: 12, Q17: 28, Q18: 10, Q19: 20, Q20: 50 },
  },
  2023: {
    cards: 35, B: 140, C: 80,
    questions: { Q9: 15, Q10: 12, Q11: 5, Q12: 28, Q13: 24, Q14: 26, Q15: 30, Q16: 10, Q17: 20, Q18: 50 },
  },
  2024: {
    cards: 28, B: 140, C: 80,
    questions: { Q12: 20, Q13: 16, Q14: 8, Q15: 15, Q16: 24, Q17: 30, Q18: 12, Q19: 15, Q20: 15, Q21: 15, Q22: 50 },
  },
  2025: {
    cards: 39, B: 140, C: 80,
    questions: { Q11: 15, Q12: 15, Q13: 9, Q14: 15, Q15: 24, Q16: 30, Q17: 14, Q18: 18, Q19: 10, Q20: 20, Q21: 50 },
  },
  2026: {
    cards: 40, B: 140, C: 80,
    questions: { Q10: 15, Q11: 18, Q12: 12, Q13: 15, Q14: 18, Q15: 28, Q16: 19, Q17: 15, Q18: 10, Q19: 20, Q20: 50 },
  },
};

// Section A, 140 marks a sitting: the parts the paper prints under each question ('' is a question with no parts, a
// name is a person's line of a grid) and the marks the scheme prints.
const LISTENING: Record<number, { recording: string; parts: string[]; marks: number[]; pictures: string }> = {
  2026: { recording: 'JC011CLP000BV.mp3', parts: ['', 'a b c d e', 'a b c d', 'Anna Martin Julia', 'a b c d e', 'a b c', 'a b c d', 'a b c d e', 'a b c d'],
    marks: [9, 15, 12, 24, 14, 6, 12, 28, 20], pictures: 'q1 q4-anna q4-martin q4-julia q7-d q8-c' },
  2025: { recording: 'JC011CLP000BV.mp3', parts: ['', 'a b c d e', 'a b c d', 'Linus Tilda Frank', 'a b c', 'a b c d e', 'a b', 'a b c d', 'a b c', 'a b c'],
    marks: [9, 15, 16, 18, 9, 24, 5, 16, 10, 18], pictures: 'q1 q4-linus q4-tilda q4-frank q6-d q6-e' },
  2024: { recording: 'JC011ZLP017BV.mp3', parts: ['', 'a b c d e', 'a b c', 'a b c d e f', 'a b c d e', 'a b c d', 'a b c', 'a b c', 'a b c', 'a b c', 'a b c d e'],
    marks: [9, 10, 6, 12, 16, 15, 8, 14, 12, 22, 16], pictures: 'q1 q4-a q4-b q4-c q4-d q4-e q4-f q6-d' },
  2023: { recording: 'JC011CLP017BV.mp3', parts: ['', 'a b c d e', 'a b c d', '1 2 3', 'a b', 'a b c d e f', 'a b c d e f', 'a b c d e f'],
    marks: [6, 10, 12, 24, 9, 27, 32, 20], pictures: 'q1 q4-1 q4-2 q4-3 q6-e q6-f' },
  2022: { recording: 'JC011CLP017BV.mp3', parts: ['a b c', '', 'Jörg Greta Paavo', 'a b c d', 'a b c d e', 'a b c', '', 'a b c d', 'a b c d', 'a b c d'],
    marks: [12, 12, 27, 14, 18, 10, 4, 11, 21, 11], pictures: 'q2 q3-jorg q3-greta q3-paavo' },
};

describe('Junior Cycle German listening', () => {
  it.each(Object.keys(LISTENING).map(Number))('%i: every printed listening part has a card, at the scheme\'s marks, with the hosted recording', year => {
    const want = LISTENING[year];
    const cards = authored.filter(c => c.year === year && c.section === 'A');
    expect(cards.map(c => c.questionRef)).toEqual(want.parts.flatMap((parts, i) => parts.split(' ')
      .map(part => `${year} CL Q${i + 1}${part.length > 1 || /\d/.test(part) ? ` (${part})` : part && `(${part})`}`)));
    const question = (c: Authored) => Number(c.questionRef.match(/Q(\d+)/)![1]);
    expect(want.marks.map((_, i) => cards.filter(c => question(c) === i + 1).reduce((sum, c) => sum + c.totalMarks, 0))).toEqual(want.marks);
    expect(want.marks.reduce((a, b) => a + b)).toBe(140);
    expect(HOSTED).toContain(`audio/${year}/${want.recording}`);
    const url = `https://www.examinations.ie/archive/exampapers/${year}/${want.recording}`;
    for (const c of cards) {
      const audio = c.audioMaterial!;
      expect([audio.secFileid, audio.canonicalUrl, audio.playbackUrl], c.id).toEqual([want.recording, url, url]);
      expect(audio.label, c.id).toBe(`Question ${question(c)}`);
      expect(c.sourceMaterial, `${c.id}: beside a recording the card screen draws no source`).toBeUndefined();
      // How the recording is played is the examination hall's business, not the question's.
      expect(`${c.stem ?? ''} ${c.questionText}`, c.id).not.toMatch(/There will be a pause/);
      // A printed list of boxes is the card's choices, and the scheme's ticked answers are among them; the scheme
      // hyphenates with "-" where the paper prints U+2010.
      if (c.questionChoices) {
        const choices = c.questionChoices.map(choice => choice.replace(/‐/g, '-').toLowerCase());
        for (const answer of c.rows!.flatMap(row => row.group?.options ?? [row.verbatim])) expect(choices, c.id).toContain(answer.toLowerCase());
      }
    }
    expect(authored.filter(c => c.year === year && c.section !== 'A' && c.audioMaterial)).toEqual([]);
    const drawn = cards.filter(c => c.questionFigureKey);
    expect(drawn.map(c => c.id.replace(`jc-german-${year}-cl-`, ''))).toEqual(want.pictures.split(' '));
    for (const c of drawn) {
      const figure = (FIGURES as Record<string, { src: string; md5: string }>)[c.questionFigureKey!];
      expect(c.questionFigureIncludesPrompt, c.id).toBe(false);
      expect(createHash('md5').update(readFileSync(resolve(ROOT, `public${figure.src}`))).digest('hex'), c.id).toBe(figure.md5);
    }
  });

  it('a grid is a card a person, each answer under the paper\'s own column head', () => {
    expect(card('2023-cl-q4-3').rows!.map(row => row.verbatim)).toEqual(
      ['Wie kommt er/sie zur Schule? — (Mit dem) Zug', 'Wann beginnt die Schule?', 'Was macht er/sie nach der Schule?']);
    expect(card('2023-cl-q4-2').rows![2].group).toMatchObject({ claimMax: 1, perOption: 4, optionMarks: [4, 4, 2, 2] });
  });

  it('half marks for an answer in English are a step of the answer; spelling is marked by the scheme\'s count of mistakes', () => {
    expect(card('2024-cl-q4-a').rows!.map(row => [row.verbatim, row.permittedMarks])).toEqual([['(mit dem) Rad', [0, 1, 2]]]);
    expect(card('2024-cl-q4-a').rows![0].contextNote).toMatch(/^If entire question answered in English\/Irish: award half marks\./);
    // Two of the scheme's own sentences follow each other as sentences, never "marks.; If".
    expect(authored.flatMap(c => c.rows ?? []).filter(row => row.contextNote?.includes('.;'))).toEqual([]);
    expect(card('2026-cl-q8-c').rows![0]).toMatchObject({ permittedMarks: [0, 1, 3], contextNote: '0 – 1 mistake: 3 marks; 2 mistakes: 1 mark' });
  });
});

describe('Junior Cycle German deck', () => {
  it('cites both content and expression pages for each writing task', () => {
    for (const [id, page] of [
      ['2022-cl-q20-abcdefghi', 13], ['2023-cl-q18-abcdefghij', 14],
      ['2024-cl-q22-abcdefghij', 15], ['2025-cl-q21-abcdefghij', 15],
      ['2026-cl-q20-abcdefghij', 16],
    ] as const) {
      expect(card(id).schemePages, id).toEqual([page, page + 1]);
    }
  });

  it('is a Junior Cycle subject with one Common Level deck', () => {
    expect(JUNIOR_SUBJECTS.some(subject => subject.id === 'jc-german')).toBe(true);
    expect(Object.keys(JUNIOR_DECKS['jc-german'] ?? {})).toEqual(['common']);
  });

  for (const [year, sitting] of Object.entries(SITTINGS)) {
    it(`${year}: Reading and Writing carry the paper's marks, 220 in all`, () => {
      const cards = authored.filter(c => c.year === Number(year) && c.section !== 'A');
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

  // Q14 and Q15 print "Answer the following questions in English." after their true-or-false part (a), so it governs
  // (b) on; Q16 prints it above (a), Q17 inside its instruction. Q13 is ticked and prints no language.
  it('2026: every part the printed "answer the questions in English" governs keeps it', () => {
    const governed = authored.filter(c => c.year === 2026 && /^2026 CL Q1[4-7]/.test(c.questionRef)
      && !['jc-german-2026-cl-q14-a', 'jc-german-2026-cl-q15-a'].includes(c.id));
    expect(governed).toHaveLength(17);
    for (const c of governed) expect([c.stem ?? '', c.questionText].join('\n'), c.id).toMatch(/answer the (following )?questions in English/i);
    // The true-or-false parts keep their own printed instruction as the stem, with no "in English".
    for (const id of ['2026-cl-q14-a', '2026-cl-q15-a']) {
      expect(card(id).stem, id).toMatch(/true or false\? Tick \(✓\) the correct box\./);
      expect(card(id).stem, id).not.toMatch(/in English/);
    }
  });

  it('2026: a reading text is on the card, drawn whole; the multiple-choice parts offer the printed choices', () => {
    for (const c of authored.filter(c => c.year === 2026 && c.section === 'B')) {
      expect(c.sourceMaterial?.displayInline, c.id).toBe(true);
    }
    expect(card('2026-cl-q13-a').questionChoices).toEqual(['ein Sommerfestival.', 'Geburtstag.', 'Ostern.', 'sein Jubiläum.']);
    expect(card('2026-cl-q13-a').rows!.map(row => row.verbatim)).toEqual(['Ostern']);
    // The scheme hyphenates with "-" where the paper prints U+2010: each document's own character.
    expect(card('2026-cl-q13-b').questionChoices!.some(choice => choice.includes('Park‐Chef'))).toBe(true);
    expect(card('2026-cl-q13-b').rows!.map(row => row.verbatim)).toEqual(['Der Park-Chef']);
  });

  it('2026: each matching question is one card; the paper\'s example letter is not a row', () => {
    expect(card('2026-cl-q10').rows!.map(row => row.verbatim)).toEqual(['A — 5', 'C — 6', 'D — 3', 'E — 2', 'F — 1']);
    expect(card('2026-cl-q11').rows!.map(row => row.verbatim.split(' — ')[1])).toEqual(['3', '5', '1', '6', '4', '2']);
    // Q12's picture sequences carry no printed number: each is named by its place on the page.
    expect(card('2026-cl-q12').rows!.map(row => row.verbatim)).toEqual([
      'First picture sequence from the top — 3', 'Second picture sequence from the top — 1',
      'Third picture sequence from the top — 4', 'Fourth picture sequence from the top — 2']);
  });

  it('2026: true-or-false tables are a row per statement, as the scheme ticks them', () => {
    expect(card('2026-cl-q14-a').rows!.map(row => row.verbatim.split(' — ')[1])).toEqual(['False', 'True', 'False', 'True']);
    expect(card('2026-cl-q15-a').rows!.map(row => row.verbatim.split(' — ')[1])).toEqual(['True', 'False', 'False', 'True']);
  });

  it('2026: "any N" answers are one row at the scheme\'s tariff; a partial mark is a step with the scheme\'s words', () => {
    const groups = (id: string) => card(id).rows!.filter(row => row.kind === 'anyN')
      .map(row => [row.verbatim, row.group!.claimMax, row.group!.perOption]);
    expect(groups('2026-cl-q14-b')).toEqual([['Any 2', 2, 3]]);
    // A group printed under a heading takes the heading as its name (the desk, 16 Dec 2026).
    expect(groups('2026-cl-q15-b')).toEqual([['Ida:', 2, 2], ['Benni:', 2, 2]]);
    expect(groups('2026-cl-q16-c')).toEqual([['Table:', 3, 2]]);
    expect(groups('2026-cl-q17-e')).toEqual([['Any 2', 2, 2]]);
    for (const id of ['2026-cl-q16-b', '2026-cl-q17-f']) {
      for (const row of card(id).rows!) expect([row.permittedMarks, Boolean(row.contextNote)], id).toEqual([[0, 1, 2], true]);
    }
  });

  // The scheme's headings go in front of the answer, not in a note under it (the desk, 16 Dec 2026).
  it('2026: an answer the scheme prints under a heading reads heading first', () => {
    const points = (id: string) => card(id).rows!.filter(row => row.kind !== 'anyN').map(row => row.verbatim.split(' — ')[0]);
    expect(points('2026-cl-q15-e')).toEqual(['What', 'What', 'What', 'What', 'Why', 'Why']);
    expect(points('2026-cl-q16-c')).toEqual(['Why', 'Why']);
    expect(card('2026-cl-q16-d').rows!.map(row => row.verbatim)).toEqual(['Who — the neighbour// Mr/Herr Becker', 'Why — Andreas is too young']);
    for (const id of ['2026-cl-q15-e', '2026-cl-q16-c', '2026-cl-q16-d']) {
      for (const row of card(id).rows!) expect(row.contextNote ?? '', id).not.toMatch(/^(What|Why|Who|Table):/);
    }
  });

  it('2026: the short German answers take 1 mark for a wrong capital and none for a wrong spelling', () => {
    for (const c of authored.filter(c => /^2026 CL Q1[89]/.test(c.questionRef))) {
      for (const row of c.rows!) {
        expect(row.permittedMarks, c.id).toEqual([0, 1, 2]);
        expect(row.contextNote, c.id).toMatch(/^Incorrect capitals: 1 mark; Incorrect spelling(\/verb ending)?: 0 marks$/);
      }
    }
  });

  it('2026: the blog is one card, marked by the scheme\'s content points, elaboration and expression', () => {
    expect(card('2026-cl-q20-abcdefghij').rubric!.criteria.map(c => [c.id, c.maxMarks])).toEqual([
      ['a', 2], ['b', 2], ['c', 2], ['d', 4], ['e', 2], ['f', 2], ['g', 2], ['h', 4], ['i', 2], ['j', 4],
      ['elaboration', 4], ['expression', 20]]);
  });

  it('2025: the parts printed "in English" keep it; a reading text is on the card, drawn whole', () => {
    const english = authored.filter(c => c.year === 2025 && (/^2025 CL Q1[568]/.test(c.questionRef) || c.id === 'jc-german-2025-cl-q17-b'));
    expect(english).toHaveLength(14);
    for (const c of english) expect([c.stem ?? '', c.questionText].join('\n'), c.id).toMatch(/in English/);
    for (const c of authored.filter(c => c.year === 2025 && c.section === 'B')) expect(c.sourceMaterial?.displayInline, c.id).toBe(true);
    expect(card('2025-cl-q14-c').questionText).toBe('Es gibt\nso viel man mag.');
    expect(card('2025-cl-q14-c').questionChoices).toEqual(['Apfelsaft', 'Orangensaft', 'Kaffee und Tee', 'Sekt']);
    expect(card('2025-cl-q14-d').questionChoices).toEqual(['Die Kaffeekanne', 'Die Kaffeetasse', 'Das Käffchen', 'Kuchenparadies']);
    expect(card('2025-cl-q15-e').questionChoices).toEqual(['True', 'False']);
  });

  it('2025: matching and true-or-false are a row each; the paper\'s example letter is not a row', () => {
    expect(card('2025-cl-q11').rows!.map(row => row.verbatim)).toEqual(['A — 4', 'C — 1', 'D — 5', 'E — 3', 'F — 2']);
    // The scheme ticks both boxes for the second statement ("✓ or ✓"): either answer earns its marks.
    expect(card('2025-cl-q17-a').rows!.map(row => row.verbatim.split(' — ')[1])).toEqual(['True', 'True or False', 'False', 'True']);
    expect(card('2025-cl-q18-b').rows!.map(row => row.verbatim.split(' — ')[1])).toEqual(['True', 'False', 'True']);
  });

  it('2025: headings in front of their answers; "Any two: 2,1" keeps its uneven marks', () => {
    expect(card('2025-cl-q12').rows!.map(row => [row.verbatim, row.permittedMarks])).toEqual(
      [['a. — Handys', [0, 2, 3]], ['b. — Eis', [0, 2, 3]], ['c. — Rauchen', [0, 2, 3]], ['d. — Autos', [0, 2, 3]], ['e. — Klettern', [0, 2, 3]]]);
    expect(card('2025-cl-q15-d').rows!.map(row => row.verbatim)).toEqual(
      ['(i) Length — 12 metres/m', '(i) Width — 3 metres/m', '(i) Depth — 1.35 metres/m', '(ii) — (up to) 8']);
    expect(card('2025-cl-q16-d').rows!.map(row => row.verbatim)).toEqual(
      ['(caretaker) — rolls (out) lawn/grass/astro turf // palm tree', '(neighbour) — tent for two', '(Tamika)']);
    const steps = (id: string) => card(id).rows!.map(row => [row.verbatim, row.group?.perOptionSteps]);
    for (const id of ['2025-cl-q15-a', '2025-cl-q15-b', '2025-cl-q15-c']) expect(steps(id), id).toEqual([['Any two', [2, 1]]]);
    expect(steps('2025-cl-q18-a')).toEqual([['Any two', [3, 1]]]);
  });

  it('2025: the short German answers carry the scheme\'s deductions; the blog is one card', () => {
    for (const c of authored.filter(c => /^2025 CL Q19/.test(c.questionRef))) {
      for (const row of c.rows!) expect([row.permittedMarks, row.contextNote], c.id).toEqual([[0, 1, 2], '(If lower case: 1 mark)']);
    }
    for (const c of authored.filter(c => /^2025 CL Q20/.test(c.questionRef))) {
      for (const row of c.rows!) {
        expect([row.permittedMarks, row.contextNote], c.id).toEqual([[0, 1, 2], 'If incorrect capitalisation: 1 mark; Incorrect verb ending: 1 mark']);
      }
    }
    expect(card('2025-cl-q21-abcdefghij').rubric!.criteria.map(c => [c.id, c.maxMarks])).toEqual([
      ['a', 2], ['b', 2], ['c', 4], ['d', 2], ['e', 2], ['f', 4], ['g', 2], ['h', 2], ['i', 2], ['j', 4],
      ['elaboration', 4], ['expression', 20]]);
  });

  // A true-or-false table is the paper's table: each statement a row of the card's own, its True and False under it,
  // the instruction above (the desk, 16 Dec 2026; release 5's partChoices). The answers stay a row per statement.
  const TABLES: Record<string, number> = {
    '2026-cl-q14-a': 4, '2026-cl-q15-a': 4, '2025-cl-q17-a': 4, '2025-cl-q18-b': 3, '2024-cl-q15-a': 4, '2024-cl-q19-a': 3,
    '2023-cl-q13-a': 4, '2022-cl-q16-b': 5 };
  it('every true-or-false table offers True and False under each statement', () => {
    for (const [id, n] of Object.entries(TABLES)) {
      const c = card(id);
      const names = Array.from({ length: n }, (_, i) => String(i + 1));
      expect(c.partChoices!.map(p => [p.part, p.options]), id).toEqual(names.map(name => [name, ['True', 'False']]));
      expect(c.questionChoices, id).toBeUndefined();
      const statements = c.rows!.map(row => row.verbatim.split(' — ')[0]);
      expect(c.questionText, id).toBe(statements.map(s => `${s}\nTrue\nFalse`).join('\n'));
      expect(c.stem, id).toMatch(/true or false\?[\s\S]*Tick \(✓\) the correct box\./);
    }
    // A true-or-false part printed with a written part under one letter keeps its own boxes; the written part has none.
    expect(card('2024-cl-q17-a').partChoices!.map(p => [p.part, p.options])).toEqual([['a-i', ['True', 'False']], ['a-ii', []]]);
    expect(card('2024-cl-q17-a').questionText).toMatch(/^\(a\) \(i\) [\s\S]*\nTrue\nFalse\n\(ii\) /);
    expect(authored.filter(c => c.partChoices).map(c => c.id.replace('jc-german-', '')).sort())
      .toEqual([...Object.keys(TABLES), '2024-cl-q11-b', '2024-cl-q17-a'].sort());
  });

  // 2023 Q12 prints two people side by side, Viktoria and Joshua, each a table of seven statements: a card each,
  // named as the paper names them, its own half of the table (the desk, 16 Dec 2026).
  it('2023 Q12 is a card for Viktoria and a card for Joshua, each its own half of the table', () => {
    const q12 = authored.filter(c => c.year === 2023 && / Q12\b/.test(c.questionRef));
    expect(q12.map(c => [c.id.replace('jc-german-', ''), c.questionRef, c.totalMarks]).sort()).toEqual([
      ['2023-cl-q12-joshua', '2023 CL Q12 (Joshua)', 14], ['2023-cl-q12-viktoria', '2023 CL Q12 (Viktoria)', 14]]);
    const [joshua, viktoria] = q12.sort((a, b) => a.id.localeCompare(b.id)).map(c => c.sourceMaterial!.regions!);
    expect(viktoria.length).toBe(1);
    expect(joshua.length).toBe(1);
    expect(viktoria[0].r[2]).toBeLessThanOrEqual(joshua[0].r[0] + 0.02);
  });

  // A run of parts that ends on (i) is cited with its last letter on its own: "Q20(a)–(i)" reads as (a) part (i).
  it('2022 Q20 cites all nine of its points, (a) to (i)', () => {
    expect(card('2022-cl-q20-abcdefghi').questionRef).toBe('2022 CL Q20(a)–(h) and Q20(i)');
  });

  // On a card that joins (i) and (ii), the part letter goes in front of its answers (the desk, 16 Dec 2026).
  it('a card printed as (i) and (ii) under one letter names each answer\'s part', () => {
    const parts = (id: string) => card(id).rows!.map(row => row.verbatim.match(/^\((i+)\)/)?.[1] ?? '');
    expect(parts('2026-cl-q16-a')).toEqual(['i', 'ii', 'ii']);
    expect(card('2025-cl-q16-a').rows!.map(row => row.verbatim)).toEqual(['(i) Any two', '(ii) Any two']);
    expect(card('2025-cl-q18-c').rows!.map(row => row.verbatim)).toEqual(['(i) Any three', '(ii) Any one']);
    expect(card('2024-cl-q16-d').rows!.map(row => [row.verbatim, row.group!.claimMax, row.group!.perOption]))
      .toEqual([['(i) Any two', 2, 2], ['(ii) Any two', 2, 3]]);
    expect(card('2024-cl-q17-a').rows!.map(row => row.verbatim)).toEqual(['(i) — false', '(ii) Any two']);
    expect(card('2024-cl-q19-c').rows!.map(row => [row.verbatim, row.group?.perOptionSteps ?? null]))
      .toEqual([['(i) — made him feel good / felt good', null], ['(ii) Any two', [4, 1]]]);
  });

  it('2024: matching rows; signs answered in English; the short German answers carry the scheme\'s deductions; the blog is one card', () => {
    // Q12: A is the paper's example (A 4). Q13 and Q18: the scheme keys the paper's letters ("A. 4"), the row shows the
    // paper's own sentence. Q18's D and E are the paper's examples.
    expect(card('2024-cl-q12').rows!.map(row => row.verbatim)).toEqual(['B — 5', 'C — 6', 'D — 2', 'E — 1', 'F — 3']);
    expect(card('2024-cl-q13').rows!.map(row => row.verbatim.split(' — ')[1])).toEqual(['4', '3', '1', '2']);
    expect(card('2024-cl-q18').rows!.map(row => row.verbatim.split(' — ')[1])).toEqual(['5', '4', '2', '3']);
    // Q14(c)'s letter is printed bold before plain words: the paper reader keeps it a part of its own.
    expect(['a', 'b', 'c'].map(p => card(`2024-cl-q14-${p}`).questionText)).toEqual(
      ['What must dogs do outside?', expect.stringMatching(/\?$/), 'Why are friends compared to stars?']);
    expect(card('2024-cl-q14-b').rows!.map(row => row.verbatim)).toEqual(['How — slow(ly)', 'Why — children playing']);
    for (const c of authored.filter(c => /^2024 CL Q2[01]/.test(c.questionRef))) {
      for (const row of c.rows!) {
        expect(row.permittedMarks, c.id).toEqual([0, 2, 3]);
        expect(row.contextNote, c.id).toMatch(/^Incorrect capitalisation: 2 marks/);
      }
    }
    expect(card('2024-cl-q21').rows!.map(row => row.verbatim.split(' — ')[0])).toEqual(['(1)', '(2)', '(3)', '(4)', '(5)']);
    expect(card('2024-cl-q22-abcdefghij').rubric!.criteria.map(c => [c.id, c.maxMarks])).toEqual([
      ['a', 2], ['b', 2], ['c', 2], ['d', 4], ['e', 2], ['f', 2], ['g', 2], ['h', 4], ['i', 4], ['j', 2],
      ['elaboration', 4], ['expression', 20]]);
  });

  // A card's introduction never sends the student to a source the card does not show (desk, 15 Dec 2026).
  const SOURCE = '(?:article|account|sources?|extracts?|photographs?|posters?|documents?|pictures?|images?|illustrations?|diary(?: entry)?|letters?|email|blog|table|text|box|advertisements?|listings?|comments)';
  const POINTS_AT = new RegExp(`\\bfollowing (?:(?:two|three|four|\\d+) )?${SOURCE}\\b|\\b${SOURCE} (?:below|above|on the (?:previous|next|opposite) page)\\b`, 'i');
  it('a card with no source attached has no sentence in its introduction that points at one', () => {
    const pointing = authored
      .filter(c => !c.sourceMaterial && !c.questionFigureKey)
      .filter(c => [c.stem ?? '', c.questionText].join('\n').split(/(?<=[.?!])\s+|\n/).some(sentence => POINTS_AT.test(sentence)))
      .map(c => c.id);
    expect(pointing).toEqual([]);
  });

  // No source picture is cut through its own print (desk, 16 Dec 2026): jc_german_edges.py cuts every region out of
  // the paper page and records what lies in its outermost pixels; a region with print on an edge passes only as a
  // photograph that fills its crop, looked at.
  it('no source picture is cut through its own print', () => {
    const edges: Record<string, { edges: Record<string, number>; fills: boolean }> = JSON.parse(
      readFileSync(resolve(ROOT, 'scripts/markbank/authoring/jc-german-sittings/edges.json'), 'utf8'));
    const shown = new Set(authored.flatMap(c => [c.sourceMaterial, ...(c.additionalSourceMaterials ?? [])]
      .flatMap(source => source?.regions ?? [])
      .map(region => `${c.year} p${region.p} ${region.r.map(v => v.toFixed(3)).join(',')}`)));
    expect(shown.size).toBeGreaterThan(0);
    for (const key of shown) {
      expect(edges[key], `${key}: run scripts/markbank/authoring/jc_german_edges.py`).toBeDefined();
      expect(edges[key].fills || Object.keys(edges[key].edges).length === 0, `${key}: ${JSON.stringify(edges[key].edges)}`).toBe(true);
    }
  });

  it('every built card is the authored card, filed under German topics in the Topic Atlas, only a listening card under a listening one', async () => {
    const built = await loadCards('jc-german', 'common');
    expect(built.map(c => c.id).sort()).toEqual(authored.map(c => c.id).sort());
    for (const c of authored) {
      const topics = [c.topicId, ...(c.additionalTopicIds ?? [])];
      expect(topics.every(topic => /^jc-german-\d+-\d+$/.test(topic)), c.id).toBe(true);
      expect(topics, c.id).not.toContain('jc-german-0-12');
      expect(topics.some(topic => /^jc-german-0-[0-3]$/.test(topic)), c.id).toBe(c.section === 'A');
      expectSavedTopics(filings, c.id, topics);
    }
  });
});

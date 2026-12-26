/**
 * @license
 * SPDX-License-Identifier: Apache-2.0
 *
 * Junior Cycle Spanish in Mark Bank (jc/terminals/spanish.md, 16 Dec 2026).
 *
 * One Common Level paper a sitting, 360 marks: Section A Listening 140, Section B Reading 140, Section C Writing 80.
 * Every printed part has a card, and a listening card carries its year's SEC recording (25 Dec 2026). The cards are
 * written by scripts/markbank/authoring/jc_spanish_cards.py, which refuses any card whose words are not the paper's
 * or whose rows are not the scheme's; this pins what it wrote, so a sitting that loses a part or a mark fails here.
 */
import { expectSavedTopics } from './helpers/authoredTopics';
import { describe, expect, it } from 'vitest';
import { readFileSync } from 'node:fs';
import { resolve } from 'node:path';
import { createHash } from 'node:crypto';
import HOSTED from '../components/MarkBank/hostedAudio.json';
import FIGURES from '../components/MarkBank/figures-jc-spanish.json';
import { JUNIOR_DECKS } from '../components/MarkBank/cards/juniorDecks';
import { JUNIOR_SUBJECTS, loadCards } from '../components/MarkBank/deck';

const ROOT = resolve(__dirname, '..');
type Region = { p: number; r: number[] };
type Authored = {
  id: string; year: number; section: string; questionRef: string; totalMarks: number; topicId: string;
  additionalTopicIds?: string[]; stem?: string; questionText: string; questionChoices?: string[];
  rows?: { kind: string; verbatim: string; marks: number | null; permittedMarks?: number[]; contextNote?: string;
    group?: { claimMax: number; perOption: number; perOptionSteps?: number[]; options?: string[]; optionMarks?: number[]; optionOf?: (number | null)[] } }[];
  rubric?: { criteria: { id: string; maxMarks: number; bands?: unknown[] }[]; markingGuideNote?: string };
  questionFigureKey?: string; questionFigureIncludesPrompt?: boolean;
  audioMaterial?: { label: string; title: string; secFileid: string; canonicalUrl: string; playbackUrl: string };
  sourceMaterial?: { regions?: Region[]; displayInline?: boolean }; additionalSourceMaterials?: { regions?: Region[] }[];
};
const authored: Authored[] = JSON.parse(readFileSync(resolve(ROOT, 'scripts/markbank/authored/jc-spanish.json'), 'utf8'));
const filings = JSON.parse(readFileSync(resolve(ROOT, 'scripts/atlas-model/filings/jc-spanish.json'), 'utf8'));
const card = (id: string) => authored.find(c => c.id === `jc-spanish-${id}`)!;

// The marks the scheme prints for each question, and the cards each sitting makes for Reading and Writing. Listening is below.
const SITTINGS: Record<number, { cards: number; B: number; C: number; questions: Record<string, number> }> = {
  2026: {
    cards: 30, B: 140, C: 80,
    questions: { Q9: 9, Q10: 12, Q11: 25, Q12: 20, Q13: 23, Q14: 28, Q15: 23, Q16: 10, Q17: 30, Q18: 40 },
  },
  2025: {
    cards: 33, B: 140, C: 80,
    questions: { Q9: 8, Q10: 12, Q11: 25, Q12: 19, Q13: 21, Q14: 37, Q15: 18, Q16: 10, Q17: 30, Q18: 40 },
  },
  2024: {
    cards: 34, B: 140, C: 80,
    questions: { Q9: 8, Q10: 12, Q11: 25, Q12: 27, Q13: 23, Q14: 17, Q15: 28, Q16: 10, Q17: 30, Q18: 40 },
  },
  2023: {
    cards: 30, B: 140, C: 80,
    questions: { Q9: 8, Q10: 12, Q11: 21, Q12: 19, Q13: 25, Q14: 38, Q15: 17, Q16: 10, Q17: 30, Q18: 40 },
  },
  2022: {
    cards: 32, B: 140, C: 80,
    questions: { Q9: 8, Q10: 12, Q11: 25, Q12: 24, Q13: 26, Q14: 28, Q15: 17, Q16: 10, Q17: 30, Q18: 40 },
  },
};

// Section A, 140 marks a sitting, eight questions: the parts the paper prints under each and the marks the scheme prints.
const LISTENING: Record<number, { recording: string; parts: string[]; marks: number[]; pictures: string }> = {
  2026: { recording: 'JC012CLP017EV.mp3', parts: ['abcd', 'abcd', 'abcd', 'abc', 'abcd', 'abc', 'abc', 'abcdefg'], marks: [20, 20, 16, 10, 18, 18, 12, 26], pictures: 'q1-a' },
  2025: { recording: 'JC012CLP017EV.mp3', parts: ['abcd', 'abcd', 'abcd', 'abc', 'abcd', 'abc', 'abcd', 'abcdefg'], marks: [20, 20, 16, 12, 13, 14, 18, 27], pictures: 'q1-a' },
  2024: { recording: 'JC012CLP017EV.mp3', parts: ['abcde', 'abcde', 'abcde', 'abcd', 'abc', 'abcde', 'abcd', 'abcdef'], marks: [20, 15, 15, 21, 17, 18, 12, 22], pictures: 'q1-a' },
  2023: { recording: 'JC012CLP017EV.mp3', parts: ['abcd', 'abcd', 'abcd', 'abc', 'abc', 'abc', 'abc', 'abcdef'], marks: [16, 16, 18, 15, 15, 18, 16, 26], pictures: 'q1-a q3-a' },
  2022: { recording: 'JC012CLP017BV.mp3', parts: ['abcd', 'abcd', 'ab', 'abc', 'abc', 'abc', 'abcd', 'abcdef'], marks: [16, 16, 20, 21, 18, 9, 9, 31], pictures: 'q1-a q3-a q3-b' },
};

describe('Junior Cycle Spanish listening', () => {
  it.each(Object.keys(LISTENING).map(Number))('%i: every printed listening part has a card, at the scheme\'s marks, with the hosted recording', year => {
    const want = LISTENING[year];
    const cards = authored.filter(c => c.year === year && c.section === 'A');
    expect(cards.map(c => c.questionRef)).toEqual(want.parts.flatMap((parts, i) => [...parts].map(part => `${year} CL Q${i + 1}(${part})`)));
    expect(want.marks.map((_, i) => cards.filter(c => c.questionRef.includes(` Q${i + 1}(`)).reduce((sum, c) => sum + c.totalMarks, 0))).toEqual(want.marks);
    expect(want.marks.reduce((a, b) => a + b)).toBe(140);
    expect(HOSTED).toContain(`audio/${year}/${want.recording}`);
    const url = `https://www.examinations.ie/archive/exampapers/${year}/${want.recording}`;
    for (const c of cards) {
      const audio = c.audioMaterial!;
      expect([audio.secFileid, audio.canonicalUrl, audio.playbackUrl], c.id).toEqual([want.recording, url, url]);
      expect(audio.label, c.id).toBe(c.questionRef.match(/Q\d+/)![0].replace('Q', 'Question '));
      expect(c.sourceMaterial, `${c.id}: beside a recording the card screen draws no source`).toBeUndefined();
      // How the recording is played is the examination hall's business, not the question's.
      expect(`${c.stem ?? ''} ${c.questionText}`, c.id).not.toMatch(/pause during/);
      // A printed list of boxes is the card's choices, and the scheme's ticked answer is one of them.
      if (c.questionChoices) {
        const plain = c.questionChoices.map(choice => choice.replace(/^(el|la|un|una) /, ''));
        expect([...c.questionChoices, ...plain], c.id).toContain(c.rows![0].verbatim);
      }
    }
    expect(authored.filter(c => c.year === year && c.section !== 'A' && c.audioMaterial)).toEqual([]);
    const drawn = cards.filter(c => c.questionFigureKey);
    expect(drawn.map(c => c.id.replace(`jc-spanish-${year}-cl-`, ''))).toEqual(want.pictures.split(' '));
    for (const c of drawn) {
      const figure = (FIGURES as Record<string, { src: string; md5: string }>)[c.questionFigureKey!];
      expect(c.questionFigureIncludesPrompt, c.id).toBe(false);
      expect(createHash('md5').update(readFileSync(resolve(ROOT, `public${figure.src}`))).digest('hex'), c.id).toBe(figure.md5);
    }
  });

  it('a lesser answer the scheme prices is a step of its own answer, or an option of its own in a "Three of" list', () => {
    expect(card('2026-cl-q4-c').rows!.map(row => [row.verbatim, row.permittedMarks, row.contextNote])).toEqual([
      ['light winds', [0, 1, 2], '[windy/wind = 1m]'], ['showers', [0, 1, 2], '[rain = 1m]']]);
    expect(card('2022-cl-q7-b').rows!.map(row => [row.permittedMarks, row.contextNote])).toEqual([[[0, 1, 2, 4], '[11am = 2m]; [11 / this morning = 1m]']]);
    expect(card('2022-cl-q8-e').rows![0].group).toMatchObject({ claimMax: 3, perOption: 4,
      optionMarks: [4, 4, 4, 4, 2, 2, 2, 2, 1, 1], optionOf: [null, null, null, null, 0, 1, 2, 3, 0, null] });
  });

  it('"First correct answer" is the uneven scale; the table and the forms answer row by row', () => {
    expect(card('2024-cl-q8-f').rows![0].group!.perOptionSteps).toEqual([4, 2, 2]);
    expect(card('2023-cl-q5-b').rows![0].group!.perOptionSteps).toEqual([7, 1, 1]);
    expect(card('2023-cl-q3-a').rows!.map(row => [row.contextNote, row.verbatim, row.marks])).toEqual([['León', '12', 3], ['Barcelona', '18', 3], ['Alicante', '20', 3]]);
    expect(card('2022-cl-q3-b').rows!.map(row => [row.contextNote, row.verbatim, row.marks])).toEqual([
      ['Nombre: [Correct spelling required for names Blanca & Pablo]', 'Pablo', 2], ['Edad:', '15 / quince', 2], ['Cumpleaños:', '7 / siete', 2],
      ['Vive en las afueras de:', 'Málaga', 2], ['Pasatiempo favorito:', 'música', 2]]);
  });
});

describe('Junior Cycle Spanish deck', () => {
  it('is a Junior Cycle subject with one Common Level deck', () => {
    expect(JUNIOR_SUBJECTS.some(subject => subject.id === 'jc-spanish')).toBe(true);
    expect(Object.keys(JUNIOR_DECKS['jc-spanish'] ?? {})).toEqual(['common']);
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

  // The language to answer in is part of the question (spanish.md): Q11 prints SPANISH (2022 Q12 too), the rest
  // ENGLISH, each above its text, so every part carries its own instruction (2024 prints it in small letters,
  // "in Spanish."). A Spanish question's first line is the printed question; 2022 Q12(b) prints its answer lines after.
  const READING = ['Q11', 'Q12', 'Q13', 'Q14', 'Q15'];
  for (const [year, inSpanish, spanish, english] of [
    [2026, ['Q11'], 4, 21], [2025, ['Q11'], 4, 24], [2024, ['Q11'], 5, 24], [2023, ['Q11'], 4, 21],
    [2022, ['Q11', 'Q12'], 10, 17],
  ] as const) {
    it(`${year}: every reading part keeps the printed language to answer in`, () => {
      const parts = (q: string) => authored.filter(c => c.year === year && c.questionRef.startsWith(`${year} CL ${q}`));
      const spanishParts = inSpanish.flatMap(parts);
      expect(spanishParts).toHaveLength(spanish);
      for (const c of spanishParts) {
        expect(c.stem, c.id).toMatch(/answer the questions in SPANISH\.$/i);
        expect(c.questionText, c.id).toMatch(/^¿[^\n]+\?(\n|$)/);
      }
      const inEnglish = READING.filter(q => !(inSpanish as readonly string[]).includes(q)).flatMap(parts);
      expect(inEnglish).toHaveLength(english);
      // 2022 Q13 prints a NOTE after its instruction (whose messages are which colour): the stem keeps it.
      for (const c of inEnglish) expect(c.stem, c.id).toMatch(/answer the questions in ENGLISH\.( NOTE: [^\n]+)?$/i);
    });

    it(`${year}: a reading text is on the card, drawn whole`, () => {
      for (const c of authored.filter(c => c.year === year && c.section === 'B')) {
        expect(c.sourceMaterial?.displayInline, c.id).toBe(true);
      }
    });
  }

  it('2026: each matching question is one card, a row per printed word or phrase with the scheme\'s number', () => {
    expect(card('2026-cl-q9').rows!.map(row => row.verbatim)).toEqual([
      'Los calcetines — 5', 'El abrigo — 4', 'Los vaqueros — 9', 'Los guantes — 7', 'La falda — 1', 'Las sandalias — 8',
      'El reloj — 2', 'La gorra — 3', 'El cinturón — 6']);
    expect(card('2026-cl-q10-abcdef').rows!.map(row => [row.verbatim.split(' — ')[1], row.marks]))
      .toEqual([['3', 2], ['5', 2], ['6', 2], ['2', 2], ['1', 2], ['4', 2]]);
  });

  // 2025 Q10: the paper prints "ping-pong" (a plain hyphen), the scheme "ping‐pong" (U+2010); the card shows the paper's.
  it('2025: each matching question is one card, a row per printed word or phrase with the scheme\'s number', () => {
    expect(card('2025-cl-q9').rows!.map(row => row.verbatim)).toEqual([
      'La cama — 6', 'El frigorífico — 8', 'La ducha — 7', 'El lavavajillas — 3', 'El secador de pelo — 1',
      'Las escaleras — 2', 'La cocina de gas — 5', 'Las cortinas rojas — 4']);
    expect(card('2025-cl-q10-abcdef').rows!.map(row => [row.verbatim, row.marks])).toEqual([
      ['Enviar mensajes — 6', 2], ['Hacer alpinismo — 1', 2], ['Jugar al ping-pong — 5', 2], ['Pintar cuadros — 2', 2],
      ['Planchar la ropa — 3', 2], ['Levantar pesas — 4', 2]]);
  });

  it('2025: "N of" answers are one row at the scheme\'s tariff; "First correct answer" is the uneven scale', () => {
    const groups = (id: string) => card(id).rows!.filter(row => row.kind === 'anyN')
      .map(row => [row.group!.claimMax, row.group!.perOption, row.group!.perOptionSteps ?? null]);
    expect(groups('2025-cl-q11-a')).toEqual([[1, 5, null]]);
    expect(groups('2025-cl-q11-b')).toEqual([[3, 2, [2, 2, 1]]]);
    expect(groups('2025-cl-q11-d')).toEqual([[2, 5, null]]);
    expect(groups('2025-cl-q12-d')).toEqual([[2, 3, [3, 1]]]);
    expect(groups('2025-cl-q13-b')).toEqual([[2, 3, null]]);
    expect(groups('2025-cl-q14-g')).toEqual([[2, 4, null]]);
  });

  it('2026: the one true-or-false statement offers the two printed boxes', () => {
    expect(card('2026-cl-q14-b').questionChoices).toEqual(['true', 'false']);
    expect(card('2026-cl-q14-b').rows!.map(row => [row.verbatim, row.marks])).toEqual([['true', 3]]);
  });

  it('2026: "N of" answers are one row at the scheme\'s tariff; "First correct answer" is the uneven scale', () => {
    const groups = (id: string) => card(id).rows!.filter(row => row.kind === 'anyN')
      .map(row => [row.group!.claimMax, row.group!.perOption, row.group!.perOptionSteps ?? null]);
    expect(groups('2026-cl-q11-a')).toEqual([[1, 5, null]]);
    expect(groups('2026-cl-q11-d')).toEqual([[2, 5, null]]);
    expect(groups('2026-cl-q12-b')).toEqual([[4, 1, null]]);
    expect(groups('2026-cl-q12-c')).toEqual([[3, 2, [2, 1, 1]]]);
    expect(groups('2026-cl-q12-d')).toEqual([[3, 2, null]]);
    expect(groups('2026-cl-q14-c')).toEqual([[4, 3, [3, 1, 1, 1]]]);
    expect(groups('2026-cl-q15-c')).toEqual([[4, 3, [3, 1, 1, 1]]]);
  });

  it('2026: a partial mark the scheme prints is a step with the scheme\'s own note', () => {
    const steps = (id: string) => card(id).rows!.filter(row => row.permittedMarks).map(row => [row.permittedMarks, row.contextNote]);
    expect(steps('2026-cl-q11-b')).toEqual([[[0, 1, 5], '[julio = 1m]']]);
    expect(steps('2026-cl-q11-c')).toEqual([[[0, 1, 3, 5], '[ocho de la mañana= 3m]; [a las ocho = 3m]; [ocho/8 = 1m]']]);
    expect(steps('2026-cl-q13-b').map(s => s[0])).toEqual([[0, 1, 2], [0, 1, 2]]);
    expect(steps('2026-cl-q15-b').map(s => s[0])).toEqual([[0, 1, 2], [0, 1, 2], [0, 1, 2]]);
  });

  // The ten sentences share one box of ten words, each used once: one card, a one-mark row per printed letter (desk,
  // 16 Dec 2026). 2026's scheme prints its spelling rule once; 2025's prints none.
  it('the missing-word question is one card, ten one-mark rows with the printed letter in front', () => {
    const words = (year: number) => authored.filter(c => c.year === year && c.questionRef.startsWith(`${year} CL Q16`));
    expect(words(2026).map(c => [c.id, c.totalMarks])).toEqual([['jc-spanish-2026-cl-q16-abcdefghij', 10]]);
    expect(words(2026)[0].rows!.map(row => [row.verbatim, row.marks])).toEqual(
      ['basura', 'va', 'pie', 'desayunó', 'encuentro', 'compré', 'están', 'idioma', 'sed', 'electricista']
        .map((word, i) => [`(${'abcdefghij'[i]}) — ${word}`, 1]));
    expect(words(2026)[0].rows!.map(row => row.contextNote).filter(Boolean)).toEqual(['[Spelling must be accurate for full marks]']);
    expect(words(2025).map(c => [c.id, c.totalMarks])).toEqual([['jc-spanish-2025-cl-q16-abcdefghij', 10]]);
    expect(words(2025)[0].rows!.map(row => row.verbatim)).toEqual(
      ['poner', 'julio', 'estudiante', 'estado', 'bien', 'playa', 'está', 'en', 'hambre', 'es']
        .map((word, i) => `(${'abcdefghij'[i]}) — ${word}`));
  });

  // Content is marked point by point (0, 1 or 2) and expression once for the whole piece, on the scheme's Table B;
  // the scheme's Table A (the most an expression mark may be when points are missing) is printed in the marking note.
  // Q18's Table A starts at 6m in 2023, 2025 and 2026, and at 5m in 2022.
  for (const [year, q18First] of [[2026, '6m'], [2025, '6m'], [2023, '6m'], [2022, '5m']] as const) {
    it(`${year}: each writing question is one card, content point by point and one expression mark`, () => {
      const grid = (id: string) => card(id).rubric!.criteria.map(c => [c.id, c.maxMarks, (c.bands ?? []).length]);
      expect(grid(`${year}-cl-q17-abcde`)).toEqual([
        ['a', 2, 0], ['b', 2, 0], ['c', 2, 0], ['d', 2, 0], ['e', 2, 0], ['expression', 20, 5]]);
      expect(grid(`${year}-cl-q18`)).toEqual([
        ['p1', 2, 0], ['p2', 2, 0], ['p3', 2, 0], ['p4', 2, 0], ['p5', 2, 0], ['p6', 2, 0], ['p7', 2, 0], ['p8', 2, 0], ['expression', 24, 5]]);
      expect(card(`${year}-cl-q17-abcde`).rubric!.markingGuideNote).toContain('Points answered: 1 2 3 4\nMaximum marks awarded: 4m 8m 12m 16m');
      expect(card(`${year}-cl-q18`).rubric!.markingGuideNote).toContain(`Points answered: 1 2 3 4 5 6 7\nMaximum marks awarded: ${q18First} 7m 9m 11m 13m 15m 18m`);
    });
  }

  // 2024: Q9's grid prints F filled in as the example, so F has no row; Q10's phrases carry no letters, so the card has
  // no part letters. Its scheme prints the numbers as one column, read as the key "5 3 1 6 2 4".
  it('2024: each matching question is one card, a row per printed word or phrase with the scheme\'s number', () => {
    expect(card('2024-cl-q9').rows!.map(row => row.verbatim)).toEqual([
      'Bailar — 3', 'Ver arte — 7', 'Ir de vacaciones — 1', 'Ir en bicicleta — 6', 'Sacar un libro — 8', 'Esquiar — 5',
      'Hacer piragüismo — 2', 'Jugar al fútbol — 4']);
    expect(card('2024-cl-q10').rows!.map(row => [row.verbatim, row.marks])).toEqual([
      ['Tener sueño — 5', 2], ['Cortarse el pelo — 3', 2], ['Tocar el piano — 1', 2], ['Hacer equitación — 6', 2],
      ['Dar un paseo con el perro — 2', 2], ['Ir al gimnasio — 4', 2]]);
  });

  it('2024: "N of" answers are one row at the scheme\'s tariff; "First correct answer" is the uneven scale', () => {
    const groups = (id: string) => card(id).rows!.filter(row => row.kind === 'anyN')
      .map(row => [row.group!.claimMax, row.group!.perOption, row.group!.perOptionSteps ?? null]);
    expect(groups('2024-cl-q11-c')).toEqual([[3, 3, [3, 1, 1]]]);
    expect(groups('2024-cl-q12-e')).toEqual([[1, 3, null]]);
    expect(groups('2024-cl-q14-d')).toEqual([[2, 2, null]]);
    expect(groups('2024-cl-q15-c')).toEqual([[2, 2, null]]);
  });

  // Q12(c) asks two nationalities on two printed answer lines, "(i) Fonsi:" and "(ii) Águeda:": one part, one card,
  // each row headed by its line. The census reads those lines as answer lines, not as part (i).
  it('2024: Q12(c) is one card whose rows carry its two answer lines; Q15(d) offers the two printed boxes', () => {
    expect(authored.filter(c => c.questionRef.startsWith('2024 CL Q12')).map(c => c.id.split('-q12-')[1])).toEqual(['a', 'b', 'c', 'd', 'e']);
    expect(card('2024-cl-q12-c').rows!.map(row => [row.verbatim, row.marks])).toEqual([
      ['(i) Fonsi — Puerto Rican', 3], ['(ii) Águeda — Spanish', 3]]);
    expect(card('2024-cl-q15-d').questionChoices).toEqual(['true', 'false']);
    expect(card('2024-cl-q15-d').rows!.map(row => [row.verbatim, row.marks])).toEqual([['true', 3]]);
  });

  // 2024 Q16 is a form filled from five sentences: one ask, one card, a two-mark row per field with the form's name for
  // it in front.
  it('2024: the form is one card, a row per field headed by the form\'s own word', () => {
    expect(card('2024-cl-q16').rows!.map(row => [row.verbatim, row.marks])).toEqual([
      ['Nombre y Apellido — Juan Ramos', 2], ['Dirección — (La) Calle San Andrés 15, 4(º) B, Zamora', 2], ['Edad — catorce', 2],
      ['Fecha de nacimiento — 25 de marzo de 2009', 2], ['Tiempo Libre — jugar al balonmano', 2]]);
  });

  // 2024's Table B has three expression categories, not four, and its own Table A.
  it('2024: each writing question is one card, content point by point and one expression mark', () => {
    const grid = (id: string) => card(id).rubric!.criteria.map(c => [c.id, c.maxMarks, (c.bands ?? []).length]);
    expect(grid('2024-cl-q17-abcde')).toEqual([
      ['a', 2, 0], ['b', 2, 0], ['c', 2, 0], ['d', 2, 0], ['e', 2, 0], ['expression', 20, 4]]);
    expect(grid('2024-cl-q18')).toEqual([
      ['p1', 2, 0], ['p2', 2, 0], ['p3', 2, 0], ['p4', 2, 0], ['p5', 2, 0], ['p6', 2, 0], ['p7', 2, 0], ['p8', 2, 0], ['expression', 24, 4]]);
    expect(card('2024-cl-q17-abcde').rubric!.markingGuideNote).toContain('Points answered 1 2 3 4\nMaximum marks awarded: 4m 8m 12m 15m');
    expect(card('2024-cl-q18').rubric!.markingGuideNote).toContain('Points answered 1 2 3 4 5 6 7\nMaximum marks awarded: 4m 6m 9m 10m 12m 14m 17m');
  });

  // 2023: Q9 prints no example, so all eight letters have a row; Q10's phrases carry no letters, so the card is the whole
  // question.
  it('2023: each matching question is one card, a row per printed word or phrase with the scheme\'s number', () => {
    expect(card('2023-cl-q9').rows!.map(row => row.verbatim)).toEqual([
      'Policía — 5', 'Camarero — 4', 'Dependiente — 6', 'Actor — 3', 'Guía — 8', 'Médico — 1', 'Profesor — 2', 'Secretaria — 7']);
    expect(card('2023-cl-q10').rows!.map(row => [row.verbatim, row.marks])).toEqual([
      ['Pedir la cuenta — 4', 2], ['Ver una película — 2', 2], ['Pasar la aspiradora — 1', 2], ['Cortar el césped — 6', 2],
      ['Escribir una carta — 3', 2], ['Ir de compras — 5', 2]]);
  });

  it('2023: "N of" answers are one row at the scheme\'s tariff; "First correct answer" is the uneven scale', () => {
    const groups = (id: string) => card(id).rows!.filter(row => row.kind === 'anyN')
      .map(row => [row.group!.claimMax, row.group!.perOption, row.group!.perOptionSteps ?? null]);
    expect(groups('2023-cl-q11-d')).toEqual([[2, 5, null]]);
    expect(groups('2023-cl-q12-b')).toEqual([[3, 7, [7, 1, 1]]]);
    expect(groups('2023-cl-q14-b')).toEqual([[1, 3, null]]);
    expect(groups('2023-cl-q14-e')).toEqual([[3, 7, [7, 1, 1]]]);
    expect(groups('2023-cl-q14-g')).toEqual([[3, 7, [7, 1, 1]]]);
  });

  it('2023: a partial mark the scheme prints is a step with the scheme\'s own note; a wrong answer it names is a note', () => {
    expect(card('2023-cl-q11-c').rows!.map(row => [row.permittedMarks, row.contextNote]))
      .toEqual([[[0, 1, 2, 3], '[doce (del) mediodía = 2m]; [doce = 1m]']]);
    expect(card('2023-cl-q13-b').rows!.map(row => [row.verbatim, row.marks, row.contextNote])).toEqual([
      ['Big', 2, '[numerous = 0m]'], ['four older brothers/siblings', 2, '[sisters = 0m]']]);
  });

  // 2023 Q16 prints a box of five phrases for five sentences, two marks each; on the paper each part letter sits a
  // little below its sentence, and the card still reads "(a) Lo que más ...".
  it('2023: the missing-phrase question is one card, five two-mark rows with the printed letter in front', () => {
    const c = card('2023-cl-q16-abcde');
    expect(c.rows!.map(row => [row.verbatim, row.marks])).toEqual(
      ['chatear con mis amigos', 'cenar pescado', 'sacar buenas notas', 'limpiar mi dormitorio', 'coger el autobús']
        .map((phrase, i) => [`(${'abcde'[i]}) — ${phrase}`, 2]));
    expect(c.questionText).toContain('\n(a) Lo que más me gusta es');
    expect(c.questionText).toContain('\n(b) Esta noche voy a');
  });

  // 2022: Q9's grid prints E filled in as the example, so E has no row; Q10's phrases carry no letters.
  it('2022: each matching question is one card, a row per printed word or phrase with the scheme\'s number', () => {
    expect(card('2022-cl-q9').rows!.map(row => row.verbatim)).toEqual([
      'A la izquierda — 9', 'Escuela — 5', 'Semáforo — 7', 'Aparcamiento — 1', 'A la derecha — 4', 'Cruce peatonal — 3',
      'Estación de tren — 6', 'Rotonda — 2']);
    expect(card('2022-cl-q10').rows!.map(row => [row.verbatim, row.marks])).toEqual([
      ['Hacer los deberes — 2', 2], ['Jugar al tenis — 4', 2], ['Quedar con amigos — 6', 2], ['Tocar la batería — 3', 2],
      ['Usar las redes sociales — 5', 2], ['Jugar al ajedrez — 1', 2]]);
  });

  it('2022: "One of" answers are one row at the scheme\'s tariff; a lesser answer it prints is its own option', () => {
    const groups = (id: string) => card(id).rows!.filter(row => row.kind === 'anyN')
      .map(row => [row.group!.claimMax, row.group!.perOption, row.group!.perOptionSteps ?? null]);
    expect(groups('2022-cl-q13-b')).toEqual([[3, 7, [7, 1, 1]]]);
    expect(groups('2022-cl-q14-g')).toEqual([[1, 4, null]]);
    expect(groups('2022-cl-q15-a')).toEqual([[1, 4, null]]);
    expect(groups('2022-cl-q15-c')).toEqual([[1, 3, null]]);
    const beaches = card('2022-cl-q15-b').rows![0].group!;
    expect([beaches.options, beaches.optionMarks]).toEqual([['lovely beaches', 'theme parks', 'boat trips', 'beaches'], [4, 4, 4, 2]]);
  });

  it('2022: a partial mark the scheme prints is a step with the scheme\'s own note; a wrong answer it names is a note', () => {
    expect(card('2022-cl-q11-b').rows!.map(row => [row.permittedMarks, row.contextNote]))
      .toEqual([[[0, 2, 5], '[Buñol = 2m]; [este de España = 2m]; [Buñol, España = 2m]']]);
    expect(card('2022-cl-q15-d').rows!.map(row => [row.verbatim, row.permittedMarks ?? null, row.contextNote ?? null])).toEqual([
      ['art galleries', null, null],
      ['market where you can buy typical food', [0, 1, 2, 3], '[food market = 2m]; [market = 1m]; [food = 0m]']]);
    expect(card('2022-cl-q13-d').rows!.map(row => row.contextNote)).toEqual(['[injured = 0m]']);
  });

  // Q12(b) asks two nationalities on two printed answer lines, "(i) su madre:" and "(ii) su padre:": one card,
  // one row per line with the printed line in front.
  it('2022: a part with printed answer lines is one card, a row per line', () => {
    const c = card('2022-cl-q12-b');
    expect(c.questionText).toBe('¿De qué nacionalidad es (i) su madre y (ii) su padre?\n(i) su madre:\n(ii) su padre:');
    expect(c.rows!.map(row => [row.verbatim, row.marks])).toEqual([['(i) su madre — española', 3], ['(ii) su padre — estadounidense', 3]]);
  });

  it('2022: the missing-phrase question is one card, five two-mark rows with the printed letter in front', () => {
    const c = card('2022-cl-q16-abcde');
    expect(c.rows!.map(row => [row.verbatim, row.marks])).toEqual(
      ['al sur de España con mi familia', 'todos mis profesores', 'ir al dentista', 'un billete de ida y vuelta',
        'te gustaría ir a la discoteca'].map((phrase, i) => [`(${'abcde'[i]}) — ${phrase}`, 2]));
    expect(c.questionText).toContain('\n(a) Voy de vacaciones');
  });

  // A card's introduction never sends the student to a source the card does not show (desk, 15 Dec 2026).
  const SOURCE = '(?:article|account|sources?|extracts?|photographs?|posters?|documents?|pictures?|images?|illustrations?|diary(?: entry)?|letters?|email|blog|table|text|box|advertisements?|listings?|comments)';
  const POINTS_AT = new RegExp(`\\bfollowing (?:(?:two|three|four|\\d+) )?${SOURCE}\\b|\\b${SOURCE} (?:below|above|on the (?:previous|next|opposite) page)\\b`, 'i');
  it('a card with no source attached has no sentence in its introduction that points at one', () => {
    const pointing = authored
      .filter(c => !c.sourceMaterial && !c.audioMaterial)
      .filter(c => [c.stem ?? '', c.questionText].join('\n').split(/(?<=[.?!])\s+|\n/).some(sentence => POINTS_AT.test(sentence)))
      .map(c => c.id);
    expect(pointing).toEqual([]);
  });

  // No source picture is cut through its own print (desk, 16 Dec 2026): jc_spanish_edges.py cuts every region out of
  // the paper page and records what lies in its outermost pixels; a region with print on an edge passes only as a
  // photograph that fills its crop, looked at.
  it('no source picture is cut through its own print', () => {
    const edges: Record<string, { edges: Record<string, number>; fills: boolean }> = JSON.parse(
      readFileSync(resolve(ROOT, 'scripts/markbank/authoring/jc-spanish-sittings/edges.json'), 'utf8'));
    const shown = new Set(authored.flatMap(c => [c.sourceMaterial, ...(c.additionalSourceMaterials ?? [])]
      .flatMap(source => source?.regions ?? [])
      .map(region => `${c.year} p${region.p} ${region.r.map(v => v.toFixed(3)).join(',')}`)));
    expect(shown.size).toBeGreaterThan(0);
    for (const key of shown) {
      expect(edges[key], `${key}: run scripts/markbank/authoring/jc_spanish_edges.py`).toBeDefined();
      expect(edges[key].fills || Object.keys(edges[key].edges).length === 0, `${key}: ${JSON.stringify(edges[key].edges)}`).toBe(true);
    }
  });

  it('every built card is the authored card, filed under Spanish topics in the Topic Atlas, only a listening card under a listening one', async () => {
    const built = await loadCards('jc-spanish', 'common');
    expect(built.map(c => c.id).sort()).toEqual(authored.map(c => c.id).sort());
    for (const c of authored) {
      const topics = [c.topicId, ...(c.additionalTopicIds ?? [])];
      expect(topics.every(topic => /^jc-spanish-\d+-\d+$/.test(topic)), c.id).toBe(true);
      expect(topics, c.id).not.toContain('jc-spanish-0-12');
      expect(topics.some(topic => /^jc-spanish-0-[0-3]$/.test(topic)), c.id).toBe(c.section === 'A');
      expectSavedTopics(filings, c.id, topics);
    }
  });
});

describe('JC Spanish topic tags: the Irish-version paper', () => {
  // The Irish-version paper of a sitting asks the same questions as the English one, so its Topic Atlas tags are
  // the English entry's (desk, 17 Dec 2026), never the old automatic tags that filed the listening questions.
  type TagEntry = { lang: string; year: number; q: unknown[] };
  const tags: TagEntry[] = JSON.parse(
    readFileSync(resolve(ROOT, 'scripts/paper-trail/topic-tags/tags/jc-spanish.json'), 'utf8'));
  it('has the same tags as the English-version paper of the same carded year', () => {
    const carded = new Set(authored.map(c => c.year));
    const twins = tags.filter(t => t.lang === 'iv' && carded.has(t.year));
    expect(twins.map(t => t.year).sort()).toEqual([2022, 2023, 2024, 2025, 2026]);
    for (const iv of twins) {
      expect(iv.q, String(iv.year)).toEqual(tags.find(t => t.lang === 'ev' && t.year === iv.year)?.q);
    }
  });
});

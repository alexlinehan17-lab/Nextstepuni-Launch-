/**
 * @license
 * SPDX-License-Identifier: Apache-2.0
 *
 * Junior Cycle French in Mark Bank (jc/terminals/french.md, 16 Dec 2026).
 *
 * One Common Level paper a sitting, 360 marks: Section A Listening 140, Section B Reading 140, Section C Writing 80.
 * Every printed part has a card, and a listening card carries its year's SEC recording (25 Dec 2026). The cards are
 * written by scripts/markbank/authoring/jc_french_cards.py, which refuses any card whose words are not the paper's
 * or whose rows are not the scheme's; this pins what it wrote, so a sitting that loses a part or a mark fails here.
 */
import { expectSavedTopics } from './helpers/authoredTopics';
import { describe, expect, it } from 'vitest';
import { readFileSync } from 'node:fs';
import { resolve } from 'node:path';
import { createHash } from 'node:crypto';
import HOSTED from '../components/MarkBank/hostedAudio.json';
import FIGURES from '../components/MarkBank/figures-jc-french.json';
import { frenchTickedBoxTraces } from '../scripts/markbank/jcFrenchScheme.mjs';
import { comparableScheme } from '../scripts/markbank/schemeText.mjs';
import { JUNIOR_DECKS } from '../components/MarkBank/cards/juniorDecks';
import { JUNIOR_SUBJECTS, loadCards } from '../components/MarkBank/deck';

const ROOT = resolve(__dirname, '..');
type Region = { p: number; r: number[] };
type Authored = {
  id: string; year: number; section: string; questionRef: string; totalMarks: number; topicId: string;
  additionalTopicIds?: string[]; stem?: string; questionText: string; questionChoices?: string[];
  partChoices?: { part: string; options: string[] }[];
  rows?: { kind: string; verbatim: string; marks: number | null; permittedMarks?: number[]; contextNote?: string;
    group?: { claimMax: number; perOption: number; options?: string[]; perOptionSteps?: number[]; optionMarks?: number[]; optionOf?: (number | null)[] };
    parts?: { verbatim: string; marks: number; permittedMarks: number[] }[] }[];
  rubric?: { criteria: { id: string; maxMarks: number; bands?: { marks: number[] }[];
    lowerScale?: { maxMarks: number; contentAtMost: number; contentCriteria: string[]; bands: { marks: number[] }[] } }[] };
  questionFigureKey?: string; questionFigureIncludesPrompt?: boolean; qa?: { gates: string[] };
  audioMaterial?: { label: string; title: string; secFileid: string; canonicalUrl: string; playbackUrl: string };
  sourceMaterial?: { regions?: Region[]; displayInline?: boolean }; additionalSourceMaterials?: { regions?: Region[] }[];
};
const authored: Authored[] = JSON.parse(readFileSync(resolve(ROOT, 'scripts/markbank/authored/jc-french.json'), 'utf8'));
const filings = JSON.parse(readFileSync(resolve(ROOT, 'scripts/atlas-model/filings/jc-french.json'), 'utf8'));

// The marks the paper prints for Reading and Writing, and the cards they make in each sitting. Listening is below.
const SITTINGS: Record<number, { cards: number; B: number; C: number; questions: Record<string, number> }> = {
  2026: {
    cards: 27, B: 140, C: 80,
    questions: { Q8: 20, Q9: 24, Q10: 16, Q11: 16, Q12: 20, Q13: 24, Q14: 20, Q15: 14, Q16: 30, Q17: 36 },
  },
  2025: {
    cards: 26, B: 140, C: 80,
    questions: { Q8: 20, Q9: 24, Q10: 16, Q11: 16, Q12: 20, Q13: 24, Q14: 20, Q15: 14, Q16: 30, Q17: 36 },
  },
  2024: {
    cards: 25, B: 140, C: 80,
    questions: { Q8: 20, Q9: 20, Q10: 12, Q11: 18, Q12: 28, Q13: 26, Q14: 16, Q15: 14, Q16: 30, Q17: 36 },
  },
  // 2023 prints eight Listening questions, so Reading starts at Q9 and Writing runs to Q18.
  2023: {
    cards: 23, B: 140, C: 80,
    questions: { Q9: 20, Q10: 24, Q11: 16, Q12: 24, Q13: 10, Q14: 22, Q15: 24, Q16: 14, Q17: 30, Q18: 36 },
  },
  // 2022 prints seven Listening questions and three Writing ones, so Reading runs Q8 to Q13 and Writing Q14 to Q16.
  2022: {
    cards: 24, B: 140, C: 80,
    questions: { Q8: 24, Q9: 20, Q10: 20, Q11: 20, Q12: 26, Q13: 30, Q14: 14, Q15: 30, Q16: 36 },
  },
};

// Section A, 140 marks a sitting: the parts the paper prints under each question ('' is a question with no lettered
// part), the marks the scheme prints for each question, and the parts the paper sets as one table or one task, joined.
const LISTENING: Record<number, { recording: string; parts: string[]; marks: number[]; joined?: number; pictures: string }> = {
  2026: { recording: 'JC010CLP017BV.mp3', parts: ['abc', '', 'abcde', 'abcde', 'abcd', 'abcde', 'abcd'], marks: [12, 24, 20, 20, 20, 24, 20],
    pictures: 'q1-a q1-b q1-c q3-b q4-a' },
  2025: { recording: 'JC010CLP017BV.mp3', parts: ['abcd', 'abcde', 'abcdef', 'abcde', 'abcd', 'abcd', 'abcd'], marks: [16, 20, 24, 20, 16, 20, 24],
    joined: 2, pictures: 'q1-a q1-b q1-c q1-d q2-abcde q3-f q6-d' },
  2024: { recording: 'JC010CLP017EV.mp3', parts: ['abcd', 'abcd', 'abcd', 'abcd', 'abc', 'abcd', 'abcd'], marks: [16, 20, 16, 24, 16, 28, 20],
    pictures: 'q1-a q1-b q1-c q1-d q2-d q3-a q3-d' },
  2023: { recording: 'JC010CLP017BV.mp3', parts: ['abc', '', 'abcdef', 'abcdef', 'abcd', 'abc', 'abcde', ''], marks: [12, 12, 24, 27, 13, 12, 20, 20],
    pictures: 'q1-a q1-b q1-c q2 q3-a q4-c q6-a q8' },
  2022: { recording: 'JC010CLP017BV.mp3', parts: ['abc', 'abc', 'abcd', 'abcd', 'abc', 'abcde', 'abc'], marks: [15, 15, 8, 22, 30, 32, 18],
    joined: 2, pictures: 'q1-a q1-b q1-c q2-abc q4-d q5-a q6-a' },
};
const heard = (id: string) => authored.find(card => card.id === `jc-french-${id}`)!;
const answers = (id: string) => heard(id).rows!.map(row => [row.verbatim, row.marks]);

describe('Junior Cycle French listening', () => {
  it.each(Object.keys(LISTENING).map(Number))('%i: every printed listening part has a card, at the scheme\'s marks, with the hosted recording', year => {
    const want = LISTENING[year];
    const cards = authored.filter(card => card.year === year && card.section === 'A');
    const refs = want.parts.flatMap((parts, i) => !parts ? [`Q${i + 1}`]
      : want.joined === i + 1 ? [`Q${i + 1}(a)–(${parts.at(-1)})`] : [...parts].map(part => `Q${i + 1}(${part})`));
    expect(cards.map(card => card.questionRef)).toEqual(refs.map(ref => `${year} CL ${ref}`));
    expect(want.marks.map((_, i) => cards.filter(card => new RegExp(` Q${i + 1}(?!\\d)`).test(card.questionRef))
      .reduce((sum, card) => sum + card.totalMarks, 0))).toEqual(want.marks);
    expect(want.marks.reduce((a, b) => a + b)).toBe(140);
    expect(HOSTED).toContain(`audio/${year}/${want.recording}`);
    for (const card of cards) {
      const audio = card.audioMaterial!;
      const url = `https://www.examinations.ie/archive/exampapers/${year}/${want.recording}`;
      expect([audio.secFileid, audio.canonicalUrl, audio.playbackUrl], card.id).toEqual([want.recording, url, url]);
      expect(audio.label, card.id).toBe(card.questionRef.match(/Q\d+/)![0].replace('Q', 'Question '));
      expect(card.topicId, card.id).toMatch(/^jc-french-0-[0-3]$/);
      expect(card.sourceMaterial, `${card.id}: beside a recording the card screen draws no source`).toBeUndefined();
    }
    expect(authored.filter(card => card.year === year && card.section !== 'A' && card.audioMaterial)).toEqual([]);
    // Pictures, tick tables and letter boxes are cut onto the card as its question figure, above the typed question.
    const drawn = cards.filter(card => card.questionFigureKey);
    expect(drawn.map(card => card.id.replace(`jc-french-${year}-cl-`, ''))).toEqual(want.pictures.split(' '));
    for (const card of drawn) {
      const figure = (FIGURES as Record<string, { src: string; md5: string; alt: string }>)[card.questionFigureKey!];
      expect(card.questionFigureIncludesPrompt, card.id).toBe(false);
      expect(createHash('md5').update(readFileSync(resolve(ROOT, `public${figure.src}`))).digest('hex'), card.id).toBe(figure.md5);
      expect(figure.alt, card.id).not.toMatch(/correct|answer/i);
    }
  });

  it('a spelling pays one step of the scheme\'s scale; a list of details pays by how many are right', () => {
    const [spelling] = heard('2023-cl-q3-a').rows!;
    expect(spelling.group).toEqual({ claimMax: 1, perOption: 4, optionMarks: [4, 3, 2, 1], optionOf: [null, 0, 0, 0],
      options: ['T H I B A U D (all 6 letters correct)', '4 or 5 correct', '2 or 3 correct', '1 correct'] });
    // "Two or three details correct 3 marks", "One detail correct 2 marks", all four 4.
    expect(heard('2023-cl-q7-c').rows![0].group).toEqual({ claimMax: 4, perOption: 2, perOptionSteps: [2, 1, 0, 1],
      options: ['Kitchen', 'living room', 'dining room', 'utility / laundry room'] });
    // "Two correct award 12 marks", "One correct award 4 marks".
    expect(heard('2022-cl-q5-b').rows![0].group!.perOptionSteps).toEqual([4, 8]);
    // "A warm coat" 4; "- Coat 2 marks" and "- Warm clothes 2 marks" are lesser forms of it, never added together.
    expect(heard('2026-cl-q7-d').rows![0].group).toEqual({ claimMax: 1, perOption: 4, optionMarks: [4, 2, 2], optionOf: [null, 0, 0],
      options: ['A warm coat', 'Coat', 'Warm clothes'] });
  });

  it('tables and drawings answer row by row, read from the scheme\'s ticks', () => {
    expect(answers('2025-cl-q2-abcde')).toEqual([['(a) Lucie — Le cyclisme', 4], ['(b) Abdel — Les jeux vidéo', 4],
      ['(c) Chloé — La danse', 4], ['(d) Rémy — La lecture', 4], ['(e) Yvette — L’équitation', 4]]);
    expect(answers('2023-cl-q2')).toEqual([['Virginie — Positif', 4], ['Océanie — Positif', 4], ['Nadia — Négatif', 4]]);
    expect(answers('2023-cl-q8')).toEqual([['France — 88 million', 2], ['73 million — Spain', 4], ['Italy — 56 million', 2],
      ['49 million — United Kingdom', 10], ['Germany — 45 million', 2]]);
    expect(answers('2022-cl-q5-a')).toEqual([['shorts', 4], ['dresses', 4], ['t-shirts', 4]]);
    expect(heard('2022-cl-q2-abc').rows!.map(row => [row.contextNote, row.verbatim])).toEqual(
      [['First picture', 'Karine'], ['Second picture', 'Malik'], ['Third picture', 'Sophie']]);
  });

  it('the one answer that is only a tick is named by its place, on its own card and nowhere else', () => {
    const card = heard('2023-cl-q4-c');
    expect(answers('2023-cl-q4-c')).toEqual([['Third box from the top', 4]]);
    const scheme = comparableScheme(readFileSync(resolve(ROOT, 'examiner-reports/jc-french/schemes/2023-cl.md'), 'utf8'));
    const row = card.rows![0];
    expect(frenchTickedBoxTraces('jc-french', scheme, card, row)).toBe(true);
    expect(frenchTickedBoxTraces('jc-german', scheme, card, row)).toBe(false);
    expect(frenchTickedBoxTraces('jc-french', scheme, { ...card, id: 'jc-french-2023-cl-q4-a' }, row)).toBe(false);
    expect(frenchTickedBoxTraces('jc-french', scheme, card, { ...row, verbatim: 'First box from the top' })).toBe(false);
    expect(frenchTickedBoxTraces('jc-french', '', card, row)).toBe(false);
    expect(authored.filter(c => JSON.stringify(c.rows ?? []).includes('from the top')).map(c => c.id)).toEqual([card.id]);
  });
});

describe('Junior Cycle French deck', () => {
  it('is a Junior Cycle subject with one Common Level deck', () => {
    expect(JUNIOR_SUBJECTS.some(subject => subject.id === 'jc-french')).toBe(true);
    expect(Object.keys(JUNIOR_DECKS['jc-french'] ?? {})).toEqual(['common']);
  });

  for (const [year, sitting] of Object.entries(SITTINGS)) {
    it(`${year}: Reading and Writing carry the paper's marks, 220 in all`, () => {
      const cards = authored.filter(card => card.year === Number(year) && card.section !== 'A');
      expect(cards).toHaveLength(sitting.cards);
      const sum = (section: string) => cards.filter(card => card.section === section).reduce((s, card) => s + card.totalMarks, 0);
      expect([sum('B'), sum('C')]).toEqual([sitting.B, sitting.C]);
      const perQuestion: Record<string, number> = {};
      for (const card of cards) {
        const q = card.questionRef.match(/ (Q\d+)/)![1];
        perQuestion[q] = (perQuestion[q] ?? 0) + card.totalMarks;
      }
      expect(perQuestion).toEqual(sitting.questions);
      expect(sum('B') + sum('C')).toBe(220);
    });
  }

  it('2026: every reading part keeps the printed "answer the questions in English / in French"', () => {
    const governed = authored.filter(card => card.year === 2026 && /^2026 CL Q1[0-4]/.test(card.questionRef));
    expect(governed).toHaveLength(22);
    for (const card of governed) {
      const language = card.questionRef.startsWith('2026 CL Q10') ? 'in French' : 'in English';
      expect(card.stem ?? '', card.id).toContain(`answer the questions ${language}`);
    }
  });

  it('2026: a reading text is on the card, drawn whole; the tick part offers the printed choices as buttons', () => {
    for (const card of authored.filter(card => card.year === 2026 && card.section === 'B')) {
      expect(card.sourceMaterial?.displayInline, card.id).toBe(true);
      expect(card.sourceMaterial?.regions?.length, card.id).toBeGreaterThan(0);
    }
    const tick = authored.find(card => card.id === 'jc-french-2026-cl-q10-b')!;
    expect(tick.questionChoices).toEqual(['partir en vacances', 'sauver la planète', 'apprendre une langue', 'être célèbre']);
    expect(tick.rows!.map(row => row.verbatim)).toEqual(['sauver la planète']);
  });

  it('2026: each matching question is one card, every comment on its face', () => {
    const q8 = authored.find(card => card.id === 'jc-french-2026-cl-q8')!;
    expect(q8.rows!.map(row => row.verbatim)).toEqual(['1 — C', '2 — A', '3 — E', '4 — B', '5 — D']);
    const q9 = authored.find(card => card.id === 'jc-french-2026-cl-q9-abcdef')!;
    expect(q9.rows).toHaveLength(6);
    for (const part of 'abcdef') expect(q9.questionText).toContain(`(${part}) J’aime`);
  });

  it('2026: the gap-fill is one card, its seven words one row of parts in the order the blanks are printed', () => {
    // Seven 2-mark words are more than a card's six fixed rows; the debt list in markBankDeck.test.ts takes no
    // additions, so the words are the parts of one criterion row under the scheme's "Q15".
    const q15 = authored.find(card => card.id === 'jc-french-2026-cl-q15')!;
    expect(q15.rows).toHaveLength(1);
    const [row] = q15.rows!;
    expect([row.kind, row.verbatim, row.marks]).toEqual(['criterion', 'Q15', 14]);
    expect(row.parts!.map(part => part.verbatim)).toEqual(['mon', 'vidéo', 'aime', 'groupe', 'mère', 'contente', 'nuit']);
    expect(row.parts!.every(part => part.marks === 2 && part.permittedMarks.join() === '0,2')).toBe(true);
    expect(row.permittedMarks).toEqual([0, 2, 4, 6, 8, 10, 12, 14]);
  });

  it('2026: each writing task is one card, marked by the scheme\'s own content and expression headings', () => {
    const q16 = authored.find(card => card.id === 'jc-french-2026-cl-q16-abcde')!;
    expect(q16.rubric!.criteria.map(c => [c.id, c.maxMarks])).toEqual(
      [['nom', 2], ['prenom', 2], ['c', 4], ['d', 4], ['e', 4], ['expression', 14]]);
    const q17 = authored.find(card => card.id === 'jc-french-2026-cl-q17-abcdef')!;
    expect(q17.rubric!.criteria.map(c => [c.id, c.maxMarks])).toEqual(
      [['p1', 3], ['p2', 3], ['p3', 3], ['p4', 3], ['p5', 3], ['p6', 3], ['expression', 18]]);
    expect(q17.questionText).toContain('(Write approximately 200 words)');
  });

  it('2025: every reading part keeps the printed language; matching pairs and item steps as the scheme prints them', () => {
    const governed = authored.filter(card => card.year === 2025 && /^2025 CL Q1[0-4]/.test(card.questionRef));
    expect(governed).toHaveLength(21);
    for (const card of governed) {
      const language = card.questionRef.startsWith('2025 CL Q10') ? 'in French' : 'in English';
      expect(card.stem ?? '', card.id).toContain(`answer the questions ${language}`);
    }
    // Q9's scheme prints each phrase with its number, not one key line.
    const q9 = authored.find(card => card.id === 'jc-french-2025-cl-q9')!;
    expect(q9.rows!.map(row => row.verbatim)).toEqual(['Laver la voiture — 5', 'Faire les devoirs — 1',
      'Jouer de la guitare — 6', 'Écouter de la musique — 3', 'Aller au cinéma — 4', 'Faire la cuisine — 2']);
    // Q12(c): four items, a mark each, with the scheme's own steps under them.
    const [items] = authored.find(card => card.id === 'jc-french-2025-cl-q12-c')!.rows!;
    expect([items.kind, items.group?.claimMax, items.group?.perOption]).toEqual(['anyN', 4, 1]);
    expect(items.contextNote).toBe('Three items 3 marks; Two items 2 marks; One item 1 mark');
  });

  it('2025: the seven blanks are one row of parts; the email marks each point, then its extra mark, then expression', () => {
    const [row] = authored.find(card => card.id === 'jc-french-2025-cl-q15-abcdefg')!.rows!;
    expect([row.kind, row.verbatim, row.marks]).toEqual(['criterion', 'Q15', 14]);
    expect(row.parts!.map(part => part.verbatim)).toEqual(
      ['(a) février', '(b) cheveux', '(c) verts', '(d) mère', '(e) s’appelle', '(f) sports', '(g) plat']);
    const q16 = authored.find(card => card.id === 'jc-french-2025-cl-q16-abcde')!;
    expect(q16.rubric!.criteria.map(c => [c.id, c.maxMarks])).toEqual(
      [['age', 2], ['naissance', 2], ['c', 4], ['d', 4], ['e', 4], ['expression', 14]]);
    const q17 = authored.find(card => card.id === 'jc-french-2025-cl-q17-abcdef')!;
    // "Content mark = 18 (6 x 3)": each point 2 / 1 / 0, then "an extra one mark ... for each point" (up to 6).
    expect(q17.rubric!.criteria.map(c => [c.id, c.maxMarks])).toEqual(
      [['p1', 2], ['p2', 2], ['p3', 2], ['p4', 2], ['p5', 2], ['p6', 2], ['extra', 6], ['expression', 18]]);
    expect(q17.questionText).toContain('(Write approximately 200 words)');
  });

  it('2024: every reading part keeps the printed language; the true-or-false table is a row of Vrai / Faux buttons per line', async () => {
    // Q11, the matching, prints no answer language.
    const governed = authored.filter(card => card.year === 2024 && /^2024 CL Q(9|1[02-4])/.test(card.questionRef));
    expect(governed).toHaveLength(20);
    for (const card of governed) {
      const language = /^2024 CL Q(9|10)/.test(card.questionRef) ? 'French' : 'English';
      expect(card.stem ?? '', card.id).toMatch(new RegExp(`answer the questions (?:below )?in ${language}`, 'i'));
    }
    // The writing tasks print it in their own instruction: "below in French", "on the form in French".
    expect(authored.find(card => card.id === 'jc-french-2024-cl-q15-abcdefg')!.questionText).toContain('(a) to (g) below in French');
    expect(authored.find(card => card.id === 'jc-french-2024-cl-q16-abcde')!.questionText).toContain('on the form in French');
    // Q9(c) prints three numbered statements under Vrai / Faux: a row for each line as printed, and each line offers
    // the table's two column heads as buttons (desk, 16 Dec 2026), so the table itself is no longer drawn.
    const q9c = authored.find(card => card.id === 'jc-french-2024-cl-q9-c')!;
    expect(q9c.rows!.map(row => [row.verbatim, row.marks])).toEqual([
      ['1. Vous pouvez visiter la grotte au printemps — Vrai', 4], ['2. La grotte est ouverte le lundi — Faux', 4],
      ['3. L’entrée est gratuite — Vrai', 4]]);
    expect(q9c.questionChoices).toBeUndefined();
    expect(q9c.stem!.split('\n')).toEqual([
      'Read the visitor information for La Grotte de Lascaux, a cave famous for its prehistoric paintings. Then answer the questions below in French.',
      'Est-ce que les phrases suivantes sont vraies ou fausses ? Cochez (✓) la bonne case.']);
    expect(q9c.partChoices).toEqual(['1', '2', '3'].map(part => ({ part, options: ['Vrai', 'Faux'] })));
    expect(q9c.questionText.split('\n').slice(0, 3)).toEqual(['1. Vous pouvez visiter la grotte au printemps', 'Vrai', 'Faux']);
    expect(q9c.sourceMaterial!.regions!.map(region => region.p)).toEqual([11]);
    const built = (await loadCards('jc-french', 'common')).find(card => card.id === q9c.id)!;
    expect(built.partChoices).toEqual(q9c.partChoices);
  });

  it('2024: a picture question shows the conversation and its own row of pictures; Q12(a) draws both pages', () => {
    for (const part of ['a', 'b']) {
      const card = authored.find(c => c.id === `jc-french-2024-cl-q10-${part}`)!;
      expect(card.sourceMaterial!.regions!.map(region => region.p)).toEqual([12, 12]);
      expect(card.rows!.map(row => row.verbatim)).toEqual(['Second picture']);
    }
    const [conversation] = authored.find(card => card.id === 'jc-french-2024-cl-q10-a')!.sourceMaterial!.regions!;
    const [sameConversation, ownPictures] = authored.find(card => card.id === 'jc-french-2024-cl-q10-b')!.sourceMaterial!.regions!;
    expect(sameConversation).toEqual(conversation);
    expect(ownPictures.r).not.toEqual(conversation.r);
    const q12a = authored.find(card => card.id === 'jc-french-2024-cl-q12-a')!;
    expect(q12a.sourceMaterial!.regions!.map(region => region.p)).toEqual([14, 15]);
    expect(q12a.rows!.map(row => row.verbatim)).toEqual(['Butter', 'Apples', 'Egg']);
  });

  it('2024: an answer the scheme scores lower is an option priced at its own marks, never above the part', () => {
    type Group = { claimMax: number; perOption: number; optionMarks?: number[]; optionOf?: (number | null)[] };
    const group = (id: string) => authored.find(card => card.id === `jc-french-2024-cl-${id}`)!.rows![0].group as Group;
    // Q9(b): "(Le) chien de Marcel (Ravidat)" 4 marks; "chien" alone 1 mark, a lesser form of the same answer.
    expect([group('q9-b').optionMarks, group('q9-b').optionOf]).toEqual([[4, 1], [null, 0]]);
    // Q13(d): three answers, the third worth 2.
    expect([group('q13-d').claimMax, group('q13-d').perOption, group('q13-d').optionMarks]).toEqual([1, 4, [4, 4, 2]]);
    // Q13(a)-(c): "Three details required for full marks", 2 each.
    for (const part of ['a', 'b', 'c']) expect([group(`q13-${part}`).claimMax, group(`q13-${part}`).perOption]).toEqual([3, 2]);
  });

  it('2024: the story pairs come out whole where the scheme wraps a number into the phrase; the form keeps the paper\'s labels', () => {
    const q11 = authored.find(card => card.id === 'jc-french-2024-cl-q11')!;
    expect(q11.rows!.map(row => row.verbatim.split(' — ')[1])).toEqual(['3', '5', '7', '2', '6', '4']);
    expect(q11.rows!.every(row => row.marks === 3)).toBe(true);
    const [row] = authored.find(card => card.id === 'jc-french-2024-cl-q15-abcdefg')!.rows!;
    expect(row.parts!.map(part => part.verbatim)).toEqual(
      ['(a) née', '(b) son', '(c) spectacle', '(d) est', '(e) dans', '(f) a', '(g) parle']);
    const q16 = authored.find(card => card.id === 'jc-french-2024-cl-q16-abcde')!;
    expect(q16.rubric!.criteria.map(c => [c.id, c.maxMarks])).toEqual(
      [['nom', 2], ['prenom', 2], ['c', 4], ['d', 4], ['e', 4], ['expression', 14]]);
    const q17 = authored.find(card => card.id === 'jc-french-2024-cl-q17-abcdef')!;
    expect(q17.rubric!.criteria.map(c => [c.id, c.maxMarks])).toEqual(
      [['p1', 2], ['p2', 2], ['p3', 2], ['p4', 2], ['p5', 2], ['p6', 2], ['extra', 6], ['expression', 18]]);
  });

  it('2023: every reading part keeps the printed language; Q10 and Q12, which print their parts as one list, are one card each', () => {
    // Q9 and Q12 are matchings and print no answer language; Q10 prints it in its own instruction.
    expect(authored.find(card => card.id === 'jc-french-2023-cl-q10-abcdef')!.questionText).toContain('in the space provided in French');
    const governed = authored.filter(card => card.year === 2023 && /^2023 CL Q1[13-5]/.test(card.questionRef));
    expect(governed).toHaveLength(17);
    for (const card of governed) {
      const language = card.questionRef.startsWith('2023 CL Q11') ? 'French' : 'English';
      expect(card.stem ?? '', card.id).toMatch(new RegExp(`answer the questions (?:below |that follow )?in ${language}`, 'i'));
    }
    expect(authored.find(card => card.id === 'jc-french-2023-cl-q10-abcdef')!.rows).toHaveLength(6);
    expect(authored.find(card => card.id === 'jc-french-2023-cl-q13-a')!.questionChoices).toEqual(['her hair', 'her hand', 'her face']);
  });

  it('2023: the matchings carry the scheme\'s own marks, uneven in Q9, and Q12(c) pairs whole where the scheme clips it', () => {
    const q9 = authored.find(card => card.id === 'jc-french-2023-cl-q9')!;
    expect(q9.rows!.map(row => [row.verbatim, row.marks])).toEqual(
      [['1 — C', 2], ['2 — D', 2], ['3 — A', 7], ['4 — E', 7], ['5 — B', 2]]);
    const q12 = authored.find(card => card.id === 'jc-french-2023-cl-q12-abcdef')!;
    expect(q12.rows!.map(row => row.verbatim.split(' — ')[1])).toEqual(['6', '3', '4', '2', '1', '5']);
    expect(q12.rows![2].verbatim).toBe('Quelle était l’attitude de ta famille quand tu as commencé à jouer au football ? — 4');
  });

  it('2023: Q11(d)\'s scheme note is a note, never a mark; each picture part shows the conversation and its own row', () => {
    const [d] = authored.find(card => card.id === 'jc-french-2023-cl-q11-d')!.rows!;
    expect([d.verbatim, d.marks, d.contextNote]).toEqual(['(En) voiture', 4, '[Award 1 mark for a full sentence or part thereof]']);
    const [conversation] = authored.find(card => card.id === 'jc-french-2023-cl-q11-a')!.sourceMaterial!.regions!;
    const own = ['b', 'c'].map(part => {
      const card = authored.find(c => c.id === `jc-french-2023-cl-q11-${part}`)!;
      const [same, pictures] = card.sourceMaterial!.regions!;
      expect(same).toEqual(conversation);
      return pictures.r;
    });
    expect(own[0]).not.toEqual(own[1]);
  });

  it('2023: Q16 prints three words in each gap; each part offers its own three as buttons, one row for the seven answers', async () => {
    const q16 = authored.find(card => card.id === 'jc-french-2023-cl-q16-abcdefg')!;
    expect(q16.questionChoices).toBeUndefined();
    // The built question card carries them too (build-deck wrote partChoices only on rubric cards before 2023 Q16).
    const built = (await loadCards('jc-french', 'common')).find(card => card.id === q16.id)!;
    expect(built.partChoices).toEqual(q16.partChoices);
    expect(q16.partChoices!.map(choice => choice.part)).toEqual(['a', 'b', 'c', 'd', 'e', 'f', 'g']);
    expect(q16.partChoices![0].options).toEqual(['Mon', 'Ma', 'Mes']);
    expect(q16.partChoices![6].options).toEqual(['gagnée', 'gagnés', 'gagné']);
    expect(q16.questionText.startsWith('(a) _____________ acteur préféré est Omar Sy.\nMon\nMa\nMes\n(b)')).toBe(true);
    const [row] = q16.rows!;
    expect(row.parts!.map(part => [part.verbatim, part.marks])).toEqual(
      [['(a) Mon', 2], ['(b) est', 2], ['(c) à', 2], ['(d) s’appelle', 2], ['(e) première', 2], ['(f) amusant', 2], ['(g) gagné', 2]]);
  });

  it('2023: the blog gives each point 3, 2, 1 or 0, up to 5 extra, and expression out of 16, or 10 when content is 10 or less', () => {
    const q17 = authored.find(card => card.id === 'jc-french-2023-cl-q17-abcde')!;
    expect(q17.rubric!.criteria.map(c => [c.id, c.maxMarks])).toEqual(
      [['age', 2], ['naissance', 2], ['c', 4], ['d', 4], ['e', 4], ['expression', 14]]);
    const criteria = authored.find(card => card.id === 'jc-french-2023-cl-q18-abcde')!.rubric!.criteria;
    expect(criteria.map(c => [c.id, c.maxMarks])).toEqual(
      [['p1', 3], ['p2', 3], ['p3', 3], ['p4', 3], ['p5', 3], ['extra', 5], ['expression', 16]]);
    expect(criteria[0].bands!.map(band => band.marks)).toEqual([[3], [2], [1], [0]]);
    const lower = criteria[6].lowerScale!;
    expect([lower.maxMarks, lower.contentAtMost, lower.contentCriteria]).toEqual([10, 10, ['p1', 'p2', 'p3', 'p4', 'p5', 'extra']]);
    expect(lower.bands.map(band => [band.marks[0], band.marks.at(-1)])).toEqual([[8, 10], [4, 7], [0, 3]]);
  });

  it('2022: every reading part keeps the printed language; the signs and the volunteers are one matching card each', () => {
    const governed = authored.filter(card => card.year === 2022 && /^2022 CL Q1[0-3]/.test(card.questionRef));
    expect(governed).toHaveLength(19);
    for (const card of governed) {
      const language = card.questionRef.startsWith('2022 CL Q10') ? 'French' : 'English';
      expect(card.stem ?? '', card.id).toMatch(new RegExp(`answer the questions (?:below )?in ${language}`, 'i'));
    }
    expect(authored.find(card => card.id === 'jc-french-2022-cl-q8-abcdef')!.rows!.map(row => row.verbatim)).toEqual([
      'Wifi gratuit — E', 'Téléphone portable interdit — C', 'Chien méchant — A', 'Baignade interdite — F',
      'Masque obligatoire — B', 'Sortie de secours — D']);
    expect(authored.find(card => card.id === 'jc-french-2022-cl-q9')!.rows!.map(row => [row.verbatim, row.marks])).toEqual(
      [['1 — B', 4], ['2 — D', 4], ['3 — E', 4], ['4 — A', 4], ['5 — C', 4]]);
  });

  it('2022: Q14\'s gaps carry the scheme\'s uneven marks; Q13(e) prices "Positive / Hopeful" below "worried"; the blog\'s lower scale', async () => {
    const q14 = authored.find(card => card.id === 'jc-french-2022-cl-q14-abcdefg')!;
    const [row] = q14.rows!;
    expect(row.parts!.map(part => [part.verbatim, part.marks])).toEqual([
      ['(a) Le', 1], ['(b) seul', 3], ['(c) Sa', 3], ['(d) a participé', 1], ['(e) l’', 1], ['(f) en', 1], ['(g) préférés', 4]]);
    expect(q14.partChoices![3].options).toEqual(['a participée', 'est participé', 'a participé']);
    const built = (await loadCards('jc-french', 'common')).find(card => card.id === q14.id)!;
    expect(built.partChoices).toEqual(q14.partChoices);
    // The scheme indents "− Positive / Hopeful 1 mark" under "(She is) worried", as it does "− Yes 1 mark" in (c).
    const [sophie, herself] = authored.find(card => card.id === 'jc-french-2022-cl-q13-e')!.rows!;
    expect([sophie.verbatim, sophie.group]).toEqual(['Sophie', { claimMax: 1, perOption: 9,
      options: ['(She is) worried', 'Positive / Hopeful'], optionMarks: [9, 1], optionOf: [null, 0] }]);
    expect([herself.verbatim, herself.group?.claimMax, herself.group?.perOption]).toEqual(['Herself', 1, 3]);
    expect(authored.find(card => card.id === 'jc-french-2022-cl-q15')!.rubric!.criteria.map(c => [c.id, c.maxMarks])).toEqual(
      [['prenom', 2], ['age', 2], ['c', 4], ['d', 4], ['e', 4], ['expression', 14]]);
    const criteria = authored.find(card => card.id === 'jc-french-2022-cl-q16')!.rubric!.criteria;
    expect(criteria.map(c => [c.id, c.maxMarks])).toEqual(
      [['p1', 2], ['p2', 2], ['p3', 2], ['p4', 2], ['p5', 2], ['p6', 2], ['extra', 6], ['expression', 18]]);
    const lower = criteria[7].lowerScale!;
    expect([lower.maxMarks, lower.contentAtMost]).toEqual([10, 10]);
    expect(lower.bands.map(band => [band.marks[0], band.marks.at(-1)])).toEqual([[8, 10], [4, 7], [0, 3]]);
  });

  // A card's introduction never sends the student to a source the card does not show (desk, 15 Dec 2026).
  const SOURCE = '(?:article|account|sources?|extracts?|photographs?|posters?|documents?|pictures?|images?|illustrations?|diary(?: entry)?|letters?|email|blog|table|text|box|advertisements?|listings?|comments)';
  const POINTS_AT = new RegExp(`\\bfollowing (?:(?:two|three|four|\\d+) )?${SOURCE}\\b|\\b${SOURCE} (?:below|above|on the (?:previous|next|opposite) page)\\b`, 'i');
  it('a card with no source attached has no sentence in its introduction that points at one', () => {
    expect(POINTS_AT.test('Read the following article and answer the questions in English.')).toBe(true);
    expect(POINTS_AT.test('fill in the blanks using the words provided in the box below.')).toBe(true);
    expect(POINTS_AT.test('Match the comments below with the name of the corresponding subject in French.')).toBe(true);
    const pointing = authored
      // A listening card's source is its recording ("the following extract"), or its own cut ("the table below").
      .filter(card => !card.sourceMaterial && !card.audioMaterial)
      .filter(card => [card.stem ?? '', card.questionText].join('\n').split(/(?<=[.?!])\s+|\n/).some(sentence => POINTS_AT.test(sentence)))
      .map(card => card.id);
    expect(pointing).toEqual([]);
  });

  // No source picture is cut through its own print (desk, 16 Dec 2026): jc_french_edges.py cuts every region out of
  // the paper page and records what lies in its outermost pixels; a region with print on an edge passes only as a
  // photograph that fills its crop, looked at.
  it('no source picture is cut through its own print', () => {
    const edges: Record<string, { edges: Record<string, number>; fills: boolean }> = JSON.parse(
      readFileSync(resolve(ROOT, 'scripts/markbank/authoring/jc-french-sittings/edges.json'), 'utf8'));
    const shown = new Set(authored.flatMap(card => [card.sourceMaterial, ...(card.additionalSourceMaterials ?? [])]
      .flatMap(source => source?.regions ?? [])
      .map(region => `${card.year} p${region.p} ${region.r.map(v => v.toFixed(3)).join(',')}`)));
    expect(shown.size).toBeGreaterThan(0);
    for (const key of shown) {
      expect(edges[key], `${key}: run scripts/markbank/authoring/jc_french_edges.py`).toBeDefined();
      expect(edges[key].fills || Object.keys(edges[key].edges).length === 0, `${key}: ${JSON.stringify(edges[key].edges)}`).toBe(true);
    }
  });

  it('every built card is the authored card, filed under French topics in the Topic Atlas', async () => {
    const built = await loadCards('jc-french', 'common');
    expect(built.map(card => card.id).sort()).toEqual(authored.map(card => card.id).sort());
    for (const card of authored) {
      const topics = [card.topicId, ...(card.additionalTopicIds ?? [])];
      expect(topics.every(topic => /^jc-french-\d+-\d+$/.test(topic)), card.id).toBe(true);
      expect(topics, card.id).not.toContain('jc-french-0-12');
      expectSavedTopics(filings, card.id, topics);
    }
  });
});

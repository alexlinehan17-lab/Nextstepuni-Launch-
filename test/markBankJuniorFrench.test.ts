/**
 * @license
 * SPDX-License-Identifier: Apache-2.0
 *
 * Junior Cycle French in Mark Bank (jc/terminals/french.md, 16 Dec 2026).
 *
 * One Common Level paper a sitting, 360 marks: Section A Listening 140, Section B Reading 140, Section C Writing 80.
 * Listening waits for its recordings, so a sitting's cards carry Reading and Writing, 220 marks. The cards are
 * written by scripts/markbank/authoring/jc_french_cards.py, which refuses any card whose words are not the paper's
 * or whose rows are not the scheme's; this pins what it wrote, so a sitting that loses a part or a mark fails here.
 */
import { describe, expect, it } from 'vitest';
import { readFileSync } from 'node:fs';
import { resolve } from 'node:path';
import { JUNIOR_DECKS } from '../components/MarkBank/cards/juniorDecks';
import { JUNIOR_SUBJECTS, loadCards } from '../components/MarkBank/deck';

const ROOT = resolve(__dirname, '..');
type Region = { p: number; r: number[] };
type Authored = {
  id: string; year: number; section: string; questionRef: string; totalMarks: number; topicId: string;
  additionalTopicIds?: string[]; stem?: string; questionText: string; questionChoices?: string[];
  rows?: { kind: string; verbatim: string; marks: number | null; permittedMarks?: number[]; contextNote?: string; group?: { claimMax: number; perOption: number };
    parts?: { verbatim: string; marks: number; permittedMarks: number[] }[] }[]; rubric?: { criteria: { id: string; maxMarks: number }[] };
  sourceMaterial?: { regions?: Region[]; displayInline?: boolean }; additionalSourceMaterials?: { regions?: Region[] }[];
};
const authored: Authored[] = JSON.parse(readFileSync(resolve(ROOT, 'scripts/markbank/authored/jc-french.json'), 'utf8'));
const filings = JSON.parse(readFileSync(resolve(ROOT, 'scripts/atlas-model/filings/jc-french.json'), 'utf8'));

// The marks the paper prints for each section, and the cards each sitting makes. Listening (Section A, 140) has no card.
const SITTINGS: Record<number, { cards: number; B: number; C: number; questions: Record<string, number> }> = {
  2026: {
    cards: 27, B: 140, C: 80,
    questions: { Q8: 20, Q9: 24, Q10: 16, Q11: 16, Q12: 20, Q13: 24, Q14: 20, Q15: 14, Q16: 30, Q17: 36 },
  },
  2025: {
    cards: 26, B: 140, C: 80,
    questions: { Q8: 20, Q9: 24, Q10: 16, Q11: 16, Q12: 20, Q13: 24, Q14: 20, Q15: 14, Q16: 30, Q17: 36 },
  },
};

describe('Junior Cycle French deck', () => {
  it('is a Junior Cycle subject with one Common Level deck', () => {
    expect(JUNIOR_SUBJECTS.some(subject => subject.id === 'jc-french')).toBe(true);
    expect(Object.keys(JUNIOR_DECKS['jc-french'] ?? {})).toEqual(['common']);
  });

  for (const [year, sitting] of Object.entries(SITTINGS)) {
    it(`${year}: Reading and Writing carry the paper's marks, 220 in all; Listening has no card`, () => {
      const cards = authored.filter(card => card.year === Number(year));
      expect(cards).toHaveLength(sitting.cards);
      expect(cards.filter(card => card.section === 'A')).toEqual([]);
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

  // A card's introduction never sends the student to a source the card does not show (desk, 15 Dec 2026).
  const SOURCE = '(?:article|account|sources?|extracts?|photographs?|posters?|documents?|pictures?|images?|illustrations?|diary(?: entry)?|letters?|email|blog|table|text|box|advertisements?|listings?|comments)';
  const POINTS_AT = new RegExp(`\\bfollowing (?:(?:two|three|four|\\d+) )?${SOURCE}\\b|\\b${SOURCE} (?:below|above|on the (?:previous|next|opposite) page)\\b`, 'i');
  it('a card with no source attached has no sentence in its introduction that points at one', () => {
    expect(POINTS_AT.test('Read the following article and answer the questions in English.')).toBe(true);
    expect(POINTS_AT.test('fill in the blanks using the words provided in the box below.')).toBe(true);
    expect(POINTS_AT.test('Match the comments below with the name of the corresponding subject in French.')).toBe(true);
    const pointing = authored
      .filter(card => !card.sourceMaterial)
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
      expect(filings.asks[card.id]?.[0], card.id).toEqual(topics);
    }
  });
});

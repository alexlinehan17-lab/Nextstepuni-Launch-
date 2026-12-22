/**
 * @license
 * SPDX-License-Identifier: Apache-2.0
 *
 * Junior Cycle Music in Mark Bank (jc/terminals/music.md, 22 Dec 2026).
 *
 * One Common Level paper a sitting, 280 marks, most of it answered from recorded excerpts. A part answered from the
 * page (a composing task, a question on the student's own work or knowledge) gets a card; a part that needs the
 * recording, or that mixes the printed score with an excerpt played for it, waits for its recording and is named in
 * the sitting file. The cards are written by scripts/markbank/authoring/jc_music_cards.py, which refuses any card
 * whose words are not the paper's or whose rows are not the scheme's, and any printed part that is neither carded
 * nor named as waiting; this pins what it wrote.
 */
import { describe, expect, it } from 'vitest';
import { createHash } from 'node:crypto';
import { readFileSync } from 'node:fs';
import { resolve } from 'node:path';
import { JUNIOR_DECKS } from '../components/MarkBank/cards/juniorDecks';
import { JUNIOR_SUBJECTS, loadCards } from '../components/MarkBank/deck';
import { CURRICULUM } from '../curriculum';
import { rubricLanguage } from '../components/MarkBank/frenchRubric';

const ROOT = resolve(__dirname, '..');
type Group = { claimMax: number; perOption: number; options: string[]; optionMarks?: number[] };
type AuthoredRow = { kind: string; verbatim: string; marks: number | null; permittedMarks?: number[]; group?: Group };
type Criterion = { id: string; maxMarks: number; permittedMarks: number[]; bands?: { label: string; marks: number[] }[] };
type Region = { p: number; r: number[] };
type Authored = {
  id: string; year: number; section: string; kind: string; totalMarks: number; topicId: string; questionText: string;
  stem?: string; rows?: AuthoredRow[]; rubric?: { system: string; criteria: Criterion[] }; figureKey?: string;
  sourceMaterial?: { regions?: Region[] };
};
type Waiting = { parts: string[]; marks: number; why: 'listening' | 'doubt' };
const authored: Authored[] = JSON.parse(readFileSync(resolve(ROOT, 'scripts/markbank/authored/jc-music.json'), 'utf8'));
const filings = JSON.parse(readFileSync(resolve(ROOT, 'scripts/atlas-model/filings/jc-music.json'), 'utf8'));
const sitting = (year: number): { waiting: Waiting[] } => JSON.parse(
  readFileSync(resolve(ROOT, `scripts/markbank/authoring/jc-music-sittings/${year}.json`), 'utf8'));

// Marks carded per printed question (Q1 to Q6), and the marks of the parts that wait.
const SITTINGS: Record<number, { cards: number; carded: number[]; listening: number; doubt: number }> = {
  2026: { cards: 4, carded: [4, 30, 0, 0, 32, 4], listening: 173, doubt: 37 },
};

describe('Junior Cycle Music deck', () => {
  it('is a Junior Cycle subject with one Common Level deck', () => {
    expect(JUNIOR_SUBJECTS.some(subject => subject.id === 'jc-music')).toBe(true);
    expect(Object.keys(JUNIOR_DECKS['jc-music'] ?? {})).toEqual(['common']);
  });

  for (const [year, expected] of Object.entries(SITTINGS)) {
    it(`${year}: the cards and the parts that wait add to the 280 marks the paper prints`, () => {
      const cards = authored.filter(card => card.year === Number(year));
      expect(cards).toHaveLength(expected.cards);
      const perQuestion = expected.carded.map((_, i) => cards
        .filter(card => card.section === `Q${i + 1}`)
        .reduce((sum, card) => sum + card.totalMarks, 0));
      expect(perQuestion).toEqual(expected.carded);
      const waiting = sitting(Number(year)).waiting;
      const marks = (why: string) => waiting.filter(w => w.why === why).reduce((sum, w) => sum + w.marks, 0);
      expect([marks('listening'), marks('doubt')]).toEqual([expected.listening, expected.doubt]);
      expect(perQuestion.reduce((a, b) => a + b, 0) + marks('listening') + marks('doubt')).toBe(280);
    });
  }

  // Never a card that cannot be answered without hearing the music (music.md): no card's words send the student to
  // an excerpt, and a lead-in that only names the recordings ("All of the excerpts heard in this question ...") is
  // left out.
  it('no card sends the student to a recording', () => {
    const LISTEN = /\bexcerpts?\b|\blisten|\bplayed\b|\bheard\b/i;
    expect(authored.filter(card => LISTEN.test(`${card.questionText}\n${card.stem ?? ''}`)).map(card => card.id)).toEqual([]);
  });

  // 2026 Q2(c): six chord boxes at 5 marks each; the scheme gives 2 for some chords and numbers the boxes 1 to 6 in
  // its answer picture, which the card shows once the answer is revealed.
  it('2026 Q2(c) marks each of its six chord boxes as the scheme does', () => {
    const card = authored.find(c => c.id === 'jc-music-2026-cl-q2-c')!;
    const rows = card.rows!;
    expect(rows.map(row => row.verbatim.split(' — ')[0])).toEqual(['Box 1', 'Box 2', 'Box 3', 'Box 4', 'Box 5', 'Box 6']);
    expect(rows.map(row => (row.group ? row.group.optionMarks ?? row.group.perOption : row.marks))).toEqual([5, [5, 5, 2], [5, 2, 2], 5, 5, 5]);
    expect(rows.map(row => row.group ? row.group.perOption * row.group.claimMax : row.marks)).toEqual([5, 5, 5, 5, 5, 5]);
    expect(card.figureKey).toBe('jc-music-2026-CL-scheme-q2-c');
  });

  // 2026 Q5(c): the composed phrase is placed in the scheme's six bands of 0 to 28, and (ii), which asks about the
  // range of that phrase, is on the same card.
  it('2026 Q5(c) places the phrase in bands that cover 0 to 28 once, with (ii) on the same card', () => {
    const card = authored.find(c => c.id === 'jc-music-2026-cl-q5-c-i-ii')!;
    expect(card.rubric?.system).toBe('french');
    const [melody, instrument] = card.rubric!.criteria;
    expect(melody.bands!.flatMap(band => band.marks).sort((a, b) => a - b)).toEqual(Array.from({ length: 29 }, (_, i) => i));
    expect([melody.maxMarks, instrument.maxMarks]).toEqual([28, 4]);
    expect(instrument.permittedMarks).toEqual([0, 1, 2, 3, 4]);
  });

  // A describe part the scheme marks by how full the answer is ("Fully correct = 4 marks ... Some merit = 1 mark")
  // can be placed on any mark from 0 to its top.
  it('every graded row carries the marks the scheme permits, and they reach its full marks', () => {
    for (const card of authored) {
      for (const row of card.rows ?? []) {
        if (row.permittedMarks) expect(row.permittedMarks, card.id).toEqual(Array.from({ length: (row.marks ?? 0) + 1 }, (_, i) => i));
      }
    }
  });

  // No score is cut through its own print: jc_music_edges.py cuts every region out of the paper page and records what
  // lies in its outermost pixels.
  it('no source picture is cut through its own print', () => {
    const edges: Record<string, { edges: Record<string, number> }> = JSON.parse(
      readFileSync(resolve(ROOT, 'scripts/markbank/authoring/jc-music-sittings/edges.json'), 'utf8'));
    const shown = new Set(authored.flatMap(card => (card.sourceMaterial?.regions ?? [])
      .map(region => `${card.year} p${region.p} ${region.r.map(v => v.toFixed(3)).join(',')}`)));
    expect(shown.size).toBeGreaterThan(0);
    for (const key of shown) {
      expect(edges[key], `${key}: run scripts/markbank/authoring/jc_music_edges.py`).toBeDefined();
      expect(Object.keys(edges[key].edges), key).toEqual([]);
    }
  });

  it("a scheme's answer picture is the file its manifest names, held back until the answer is shown", async () => {
    const built = await loadCards('jc-music', 'common');
    const figures: Record<string, { src: string; md5: string; solution?: boolean }> = JSON.parse(
      readFileSync(resolve(ROOT, 'components/MarkBank/figures-jc-music.json'), 'utf8'));
    expect(built.filter(card => 'figure' in card && card.figure).map(card => card.id)).toEqual(['jc-music-2026-cl-q2-c']);
    expect(Object.keys(figures)).toEqual(['jc-music-2026-CL-scheme-q2-c']);
    for (const [key, figure] of Object.entries(figures)) {
      expect(figure.solution, key).toBe(true);
      const bytes = readFileSync(resolve(ROOT, 'public', figure.src.replace(/^\//, '')));
      expect(createHash('md5').update(bytes).digest('hex'), key).toBe(figure.md5);
    }
  });

  // curriculum.ts gives Junior Cycle Music one heading until its specification is read; every card files under it.
  it('every built card is the authored card, filed under a Music topic in the Topic Atlas', async () => {
    const built = await loadCards('jc-music', 'common');
    expect(built.map(card => card.id).sort()).toEqual(authored.map(card => card.id).sort());
    const subject = CURRICULUM.find(entry => entry.id === 'jc-music');
    const ids = new Set((subject?.strands ?? []).flatMap(strand => strand.subtopics.map(topic => topic.id)));
    for (const card of authored) {
      expect(ids.has(card.topicId), card.id).toBe(true);
      expect(filings.asks[card.id]?.[0], card.id).toEqual([card.topicId]);
    }
  });

  // The marking-grid panel names the scheme by the card's subject; without its line a Music card read "SEC French".
  it('a card on the marking grid names its scheme as Music', () => {
    expect(rubricLanguage('jc-music')).toBe('Music');
  });
});

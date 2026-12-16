/**
 * @license
 * SPDX-License-Identifier: Apache-2.0
 *
 * Junior Cycle German in Mark Bank (jc/terminals/german.md, 16 Dec 2026).
 *
 * One Common Level paper a sitting, 360 marks: Section A Listening 140, Section B Reading 140, Section C Writing 80.
 * Listening waits for its recordings, so a sitting's cards carry Reading and Writing, 220 marks. The cards are
 * written by scripts/markbank/authoring/jc_german_cards.py, which refuses any card whose words are not the paper's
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
  rows?: { kind: string; verbatim: string; marks: number | null; permittedMarks?: number[]; contextNote?: string;
    group?: { claimMax: number; perOption: number } }[];
  rubric?: { criteria: { id: string; maxMarks: number }[] };
  sourceMaterial?: { regions?: Region[]; displayInline?: boolean }; additionalSourceMaterials?: { regions?: Region[] }[];
};
const authored: Authored[] = JSON.parse(readFileSync(resolve(ROOT, 'scripts/markbank/authored/jc-german.json'), 'utf8'));
const filings = JSON.parse(readFileSync(resolve(ROOT, 'scripts/atlas-model/filings/jc-german.json'), 'utf8'));
const card = (id: string) => authored.find(c => c.id === `jc-german-${id}`)!;

// The marks the scheme prints for each question, and the cards each sitting makes. Listening (Section A, 140) has no card.
const SITTINGS: Record<number, { cards: number; B: number; C: number; questions: Record<string, number> }> = {
  2026: {
    cards: 40, B: 140, C: 80,
    questions: { Q10: 15, Q11: 18, Q12: 12, Q13: 15, Q14: 18, Q15: 28, Q16: 19, Q17: 15, Q18: 10, Q19: 20, Q20: 50 },
  },
};

describe('Junior Cycle German deck', () => {
  it('is a Junior Cycle subject with one Common Level deck', () => {
    expect(JUNIOR_SUBJECTS.some(subject => subject.id === 'jc-german')).toBe(true);
    expect(Object.keys(JUNIOR_DECKS['jc-german'] ?? {})).toEqual(['common']);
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

  // Q14 and Q15 print "Answer the following questions in English." after their true-or-false part (a), so it governs
  // (b) on; Q16 prints it above (a), Q17 inside its instruction. Q13 is ticked and prints no language.
  it('2026: every part the printed "answer the questions in English" governs keeps it', () => {
    const governed = authored.filter(c => c.year === 2026 && /^2026 CL Q1[4-7]/.test(c.questionRef)
      && !['jc-german-2026-cl-q14-a', 'jc-german-2026-cl-q15-a'].includes(c.id));
    expect(governed).toHaveLength(17);
    for (const c of governed) expect([c.stem ?? '', c.questionText].join('\n'), c.id).toMatch(/answer the (following )?questions in English/i);
    for (const id of ['2026-cl-q14-a', '2026-cl-q15-a']) expect(card(id).questionText, id).toMatch(/true or false\? Tick \(✓\) the correct box\./);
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
    expect(groups('2026-cl-q15-b')).toEqual([['Any two', 2, 2], ['Any two', 2, 2]]);
    expect(groups('2026-cl-q16-c')).toEqual([['Any three', 3, 2]]);
    expect(groups('2026-cl-q17-e')).toEqual([['Any 2', 2, 2]]);
    for (const id of ['2026-cl-q16-b', '2026-cl-q17-f']) {
      for (const row of card(id).rows!) expect([row.permittedMarks, Boolean(row.contextNote)], id).toEqual([[0, 1, 2], true]);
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

  // A card's introduction never sends the student to a source the card does not show (desk, 15 Dec 2026).
  const SOURCE = '(?:article|account|sources?|extracts?|photographs?|posters?|documents?|pictures?|images?|illustrations?|diary(?: entry)?|letters?|email|blog|table|text|box|advertisements?|listings?|comments)';
  const POINTS_AT = new RegExp(`\\bfollowing (?:(?:two|three|four|\\d+) )?${SOURCE}\\b|\\b${SOURCE} (?:below|above|on the (?:previous|next|opposite) page)\\b`, 'i');
  it('a card with no source attached has no sentence in its introduction that points at one', () => {
    const pointing = authored
      .filter(c => !c.sourceMaterial)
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

  it('every built card is the authored card, filed under German topics in the Topic Atlas, never a listening or spoken one', async () => {
    const built = await loadCards('jc-german', 'common');
    expect(built.map(c => c.id).sort()).toEqual(authored.map(c => c.id).sort());
    for (const c of authored) {
      const topics = [c.topicId, ...(c.additionalTopicIds ?? [])];
      expect(topics.every(topic => /^jc-german-\d+-\d+$/.test(topic)), c.id).toBe(true);
      for (const listeningOrSpoken of ['jc-german-0-0', 'jc-german-0-1', 'jc-german-0-2', 'jc-german-0-3', 'jc-german-0-12']) {
        expect(topics, c.id).not.toContain(listeningOrSpoken);
      }
      expect(filings.asks[c.id]?.[0], c.id).toEqual(topics);
    }
  });
});

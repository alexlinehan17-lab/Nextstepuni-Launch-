/**
 * @license
 * SPDX-License-Identifier: Apache-2.0
 *
 * Junior Cycle Classics in Mark Bank (jc/terminals/classics.md, 22 Dec 2026).
 *
 * One Common Level paper a sitting, 360 marks: Section A (180) and one of Section B, Section C (Latin) or
 * Section D (Ancient Greek), 180 each. Every section is carded, so a sitting holds 720 marks of cards. The
 * cards are written by scripts/markbank/authoring/jc_classics_cards.py, which refuses any card whose words
 * are not the paper's or whose rows are not the scheme's; this pins what it wrote, so a sitting that loses
 * a part or a mark fails here.
 */
import { describe, expect, it } from 'vitest';
import { readFileSync } from 'node:fs';
import { resolve } from 'node:path';
import { JUNIOR_DECKS } from '../components/MarkBank/cards/juniorDecks';
import { JUNIOR_SUBJECTS, loadCards } from '../components/MarkBank/deck';
import { CURRICULUM } from '../curriculum';
import { ladderGroupMarks } from '../types/markBank';

const ROOT = resolve(__dirname, '..');
type AuthoredRow = { kind: string; verbatim: string; group?: { claimMax: number; perOption: number; options: string[]; perOptionSteps?: number[] }; marks: number };
type Region = { p: number; r: number[] };
type Authored = { id: string; year: number; section: string; totalMarks: number; topicId: string; additionalTopicIds?: string[]; rows: AuthoredRow[]; stem?: string; sourceMaterial?: { regions?: Region[] }; additionalSourceMaterials?: { regions?: Region[] }[] };
type TagPaper = { year: number; lang: string; q: { n: string; primary: string; secondary?: string }[] };
const authored: Authored[] = JSON.parse(readFileSync(resolve(ROOT, 'scripts/markbank/authored/jc-classics.json'), 'utf8'));
const filings = JSON.parse(readFileSync(resolve(ROOT, 'scripts/atlas-model/filings/jc-classics.json'), 'utf8'));
const tags: TagPaper[] = JSON.parse(readFileSync(resolve(ROOT, 'scripts/paper-trail/topic-tags/tags/jc-classics.json'), 'utf8'));

// The scheme's total for each question, as it prints them, section by section (A Q1-6, B Q7-12, C Q13-20, D Q21-28).
const SITTINGS: Record<number, { cards: number; sections: Record<string, number[]> }> = {
  2026: {
    cards: 68,
    sections: {
      A: [30, 30, 30, 30, 30, 30],
      B: [30, 30, 30, 30, 30, 30],
      C: [20, 20, 20, 6, 15, 12, 45, 42],
      D: [20, 20, 20, 6, 18, 12, 40, 44],
    },
  },
  2025: {
    cards: 67,
    sections: {
      A: [30, 30, 30, 30, 32, 28],
      B: [30, 30, 30, 30, 30, 30],
      C: [17, 22, 20, 8, 10, 15, 31, 57],
      D: [21, 14, 20, 15, 10, 33, 54, 13],
    },
  },
};

describe('Junior Cycle Classics deck', () => {
  it('is a Junior Cycle subject with one Common Level deck', () => {
    expect(JUNIOR_SUBJECTS.some(subject => subject.id === 'jc-classics')).toBe(true);
    expect(Object.keys(JUNIOR_DECKS['jc-classics'] ?? {})).toEqual(['common']);
  });

  for (const [year, sitting] of Object.entries(SITTINGS)) {
    it(`${year}: every question carries the scheme's marks, 180 in each of the four sections`, () => {
      const cards = authored.filter(card => card.year === Number(year));
      expect(cards).toHaveLength(sitting.cards);
      let first = 1;
      for (const [section, questions] of Object.entries(sitting.sections)) {
        const perQuestion = questions.map((_, i) => cards
          .filter(card => card.section === `Q${first + i}`)
          .reduce((sum, card) => sum + card.totalMarks, 0));
        expect(perQuestion, `Section ${section}`).toEqual(questions);
        expect(perQuestion.reduce((a, b) => a + b, 0), `Section ${section}`).toBe(180);
        first += questions.length;
      }
    });
  }

  // A card's introduction never sends the student to a source the card does not show (desk, 15 Dec 2026).
  const SOURCE = '(?:account|sources?|extracts?|passages?|photographs?|maps?|pictures?|images?|text|table|diagram|drawings?|mosaic|sculpture)';
  const POINTS_AT = new RegExp(`\\bfollowing (?:(?:two|three|four|\\d+) )?${SOURCE}\\b|\\b${SOURCE} (?:below|above|on the (?:previous|next|opposite) page)\\b`, 'i');
  it('a card with no source attached has no sentence in its introduction that points at one', () => {
    expect(POINTS_AT.test('Read the passage below and answer the following questions in English.')).toBe(true);
    const pointing = authored
      .filter(card => !card.sourceMaterial && card.stem)
      .filter(card => card.stem!.split(/(?<=[.?!])\s+|\n/).some(sentence => POINTS_AT.test(sentence)))
      .map(card => card.id);
    expect(pointing).toEqual([]);
  });

  // A card holds only its own question (desk, 23 Dec 2026): the instructions printed between a section's heading and
  // its first question are the paper's, not the question's, and never open a stem. Section C's abbreviations line
  // stays only on a card that shows a glossary using it.
  it('no stem carries the section instructions, and only a glossary card carries the abbreviations line', () => {
    const RUBRIC = /This examination paper will be graded|All candidates must answer|Attempt all questions/;
    expect(authored.filter(card => card.stem && RUBRIC.test(card.stem)).map(card => card.id)).toEqual([]);
    const abbreviating = authored.filter(card => card.stem?.includes('m. = masculine'));
    expect(abbreviating.every(card => /glossary/i.test(JSON.stringify([card.sourceMaterial, card.additionalSourceMaterials])))).toBe(true);
    expect(abbreviating.length).toBeGreaterThan(0);
    expect(abbreviating.every(card => ['Q16', 'Q19', 'Q20'].includes(card.section))).toBe(true);
  });

  // The paper letters its true-or-false lines itself (2026 Q24), and the scheme pays 2 for the first right and 1 for
  // each other: one set with falling steps, whichever lines are right, never a fixed mark per line.
  it('a true-or-false set pays its steps in falling order, whichever statements are right', () => {
    const q24 = authored.find(card => card.id === 'jc-classics-2026-cl-q24-a-b-c-d-e')!;
    expect(q24.rows.map(row => row.kind)).toEqual(['anyN']);
    const group = { ...q24.rows[0].group!, perOptionSteps: q24.rows[0].group!.perOptionSteps! };
    expect(group.options).toEqual(['(a) true', '(b) true', '(c) true', '(d) false', '(e) false']);
    expect(group.perOptionSteps).toEqual([2, 1, 1, 1, 1]);
    expect(ladderGroupMarks(group, [3])).toBe(2);
    expect(ladderGroupMarks(group, [0, 1, 2, 3, 4])).toBe(6);
  });

  // No source picture is cut through its own print (desk, 16 Dec 2026). jc_classics_edges.py cuts every region out
  // of the paper page and records what lies in its outermost pixels; a region with print on an edge passes only as a
  // photograph that fills its crop, looked at.
  it('no source picture is cut through its own print', () => {
    const edges: Record<string, { edges: Record<string, number>; fills: boolean }> = JSON.parse(
      readFileSync(resolve(ROOT, 'scripts/markbank/authoring/jc-classics-sittings/edges.json'), 'utf8'));
    const shown = new Set(authored.flatMap(card => [card.sourceMaterial, ...(card.additionalSourceMaterials ?? [])]
      .flatMap(source => source?.regions ?? [])
      .map(region => `${card.year} p${region.p} ${region.r.map(v => v.toFixed(3)).join(',')}`)));
    expect(shown.size).toBeGreaterThan(0);
    for (const key of shown) {
      expect(edges[key], `${key}: run scripts/markbank/authoring/jc_classics_edges.py`).toBeDefined();
      expect(edges[key].fills || Object.keys(edges[key].edges).length === 0, `${key}: ${JSON.stringify(edges[key].edges)}`).toBe(true);
    }
  });

  it('every built card is the authored card, filed under Classics topics in the Topic Atlas', async () => {
    const built = await loadCards('jc-classics', 'common');
    expect(built.map(card => card.id).sort()).toEqual(authored.map(card => card.id).sort());
    for (const card of authored) {
      const topics = [card.topicId, ...(card.additionalTopicIds ?? [])];
      expect(topics.every(topic => /^jc-classics-[4-8]-\d+$/.test(topic)), card.id).toBe(true);
      expect(filings.asks[card.id]?.[0], card.id).toEqual(topics);
    }
  });

  // The topics are the specification's 58 learning outcomes under its five strands (classics.md, 22 Dec 2026);
  // every card and every Paper Trail question files under one of them, and the placeholders 0-0 to 3-0 are gone.
  it('Classics topics are the 58 learning outcomes, and every card and printed question files under one', () => {
    const subject = CURRICULUM.find(entry => entry.id === 'jc-classics');
    const outcomes = (subject?.strands ?? []).map(strand => [strand.id, strand.subtopics.length]);
    expect(outcomes).toEqual([['jc-classics-4', 10], ['jc-classics-5', 10], ['jc-classics-6', 11], ['jc-classics-7', 9], ['jc-classics-8', 18]]);
    const ids = new Set((subject?.strands ?? []).flatMap(strand => strand.subtopics.map(topic => topic.id)));
    expect([...ids].some(id => /^jc-classics-[0-3]-/.test(id))).toBe(false);
    for (const card of authored) for (const topic of [card.topicId, ...(card.additionalTopicIds ?? [])]) expect(ids.has(topic), `${card.id} ${topic}`).toBe(true);
    for (const paper of tags) {
      for (const q of paper.q) {
        for (const topic of [q.primary, q.secondary].filter(Boolean)) expect(ids.has(topic!), `${paper.year} ${paper.lang} Q${q.n} ${topic}`).toBe(true);
      }
    }
  });
});

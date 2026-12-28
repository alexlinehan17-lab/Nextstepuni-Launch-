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
import { expectSavedTopics } from './helpers/authoredTopics';
import { describe, expect, it } from 'vitest';
import { readFileSync } from 'node:fs';
import { resolve } from 'node:path';
import { stemKeepsPrintedBreaks } from '../components/MarkBank/stemText';
import { JUNIOR_DECKS } from '../components/MarkBank/cards/juniorDecks';
import { JUNIOR_SUBJECTS, loadCards } from '../components/MarkBank/deck';
import { CURRICULUM } from '../curriculum';
import { ladderGroupMarks } from '../types/markBank';

const ROOT = resolve(__dirname, '..');
type AuthoredRow = { kind: string; verbatim: string; group?: { claimMax: number; perOption: number; options: string[]; perOptionSteps?: number[] }; marks: number };
type Region = { p: number; r: number[] };
type Authored = { id: string; year: number; section: string; totalMarks: number; topicId: string; additionalTopicIds?: string[]; rows: AuthoredRow[]; stem?: string; questionText?: string; practiceNotes?: string[]; sourceMaterial?: Source; additionalSourceMaterials?: Source[] };
type Source = { kind?: string; title?: string; displayInline?: boolean; regions?: Region[] };
type TagPaper = { year: number; lang: string; q: { n: string; primary: string; secondary?: string }[] };
const authored: Authored[] = JSON.parse(readFileSync(resolve(ROOT, 'scripts/markbank/authored/jc-classics.json'), 'utf8'));
const filings = JSON.parse(readFileSync(resolve(ROOT, 'scripts/atlas-model/filings/jc-classics.json'), 'utf8'));
const tags: TagPaper[] = JSON.parse(readFileSync(resolve(ROOT, 'scripts/paper-trail/topic-tags/tags/jc-classics.json'), 'utf8'));

// The scheme's total for each question, as it prints them, section by section (A Q1-6, B Q7-12, C Q13-20, D Q21-28
// in 2026; 2024 runs A Q1-6, B Q7-14, C Q15-22, D Q23-29; 2023 A Q1-6, B Q7-13, C Q14-22, D Q23-30; 2022 A Q1-8, B Q9-16, C Q17-24, D Q25-32). A part the paper prints as an alternative ("answer
// (i) or (ii)", 2024 Q6(b)) is carded twice; the second card is named here against its partner and counted once.
const SITTINGS: Record<number, { cards: number; sections: Record<string, number[]>; alternatives?: Record<string, string> }> = {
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
  2024: {
    cards: 79,
    sections: {
      A: [30, 30, 30, 30, 30, 30],
      B: [28, 30, 22, 20, 10, 12, 34, 24],
      C: [8, 18, 20, 20, 15, 33, 50, 16],
      D: [6, 18, 20, 15, 20, 85, 16],
    },
    alternatives: { 'jc-classics-2024-cl-q6-b-ii': 'jc-classics-2024-cl-q6-b-i' },
  },
  2023: {
    cards: 66,
    sections: {
      A: [30, 30, 30, 30, 30, 30],
      B: [10, 15, 20, 45, 25, 15, 50],
      C: [16, 20, 20, 4, 10, 15, 50, 30, 15],
      D: [18, 17, 20, 15, 10, 40, 50, 10],
    },
  },
  2022: {
    cards: 72,
    sections: {
      A: [20, 20, 49, 15, 15, 40, 6, 15],
      B: [24, 33, 27, 20, 2, 10, 24, 40],
      C: [16, 8, 20, 20, 20, 40, 38, 18],
      D: [12, 19, 20, 15, 15, 16, 40, 43],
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
      const alternatives = sitting.alternatives ?? {};
      for (const [alternative, partner] of Object.entries(alternatives)) {
        const marks = (id: string) => cards.find(card => card.id === id)?.totalMarks;
        expect(marks(alternative), alternative).toBeDefined();
        expect(marks(alternative), alternative).toBe(marks(partner));
      }
      let first = 1;
      for (const [section, questions] of Object.entries(sitting.sections)) {
        const perQuestion = questions.map((_, i) => cards
          .filter(card => card.section === `Q${first + i}` && !(card.id in alternatives))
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

  // The same rule for a card that carries a picture but not the text its opening sends the student to (2024 Q4(e)
  // carries Image A; the Cato text belongs to Q4(a)-(d)).
  const POINTS_AT_TEXT = /\b(?:text|passage|extract|account)s? (?:below|above)\b|\bfollowing (?:text|passage|extract|account)\b/i;
  it('a card whose introduction points at a text carries a text', () => {
    const missing = authored
      .filter(card => card.stem && POINTS_AT_TEXT.test(card.stem))
      .filter(card => ![card.sourceMaterial, ...(card.additionalSourceMaterials ?? [])].some(source => source?.kind === 'source-text'))
      .map(card => card.id);
    expect(missing).toEqual([]);
  });

  // The section a card's question sits in, counted from SITTINGS: the questions run straight through A, B, C and D.
  const sectionOf = (card: Authored): string | undefined => {
    const sitting = SITTINGS[card.year];
    let n = Number(card.section.slice(1));
    for (const [name, totals] of Object.entries(sitting?.sections ?? {})) {
      if (n <= totals.length) return name;
      n -= totals.length;
    }
    return undefined;
  };

  // A card holds only its own question (desk, 23 Dec 2026): the instructions printed between a section's heading and
  // its first question are the paper's, not the question's, and never open a stem. Section C's abbreviations line
  // stays only on a Section C card that shows a glossary using it.
  it('no stem carries the section instructions, and only a glossary card carries the abbreviations line', () => {
    const RUBRIC = /This examination paper will be graded|All candidates must answer|Attempt all questions/;
    expect(authored.filter(card => card.stem && RUBRIC.test(card.stem)).map(card => card.id)).toEqual([]);
    const abbreviating = authored.filter(card => card.stem?.includes('m. = masculine'));
    // 2023 Q15(a) has no glossary, but its table's worked example prints the Latin word as a glossary does ("urbs,
    // urbis (f.)") and the part asks for the gender, so the student needs the line there too.
    const GLOSSARY_FORM = new Set(['jc-classics-2023-cl-q15-a']);
    expect(abbreviating.filter(card => !GLOSSARY_FORM.has(card.id)
      && !/glossary/i.test(JSON.stringify([card.sourceMaterial, card.additionalSourceMaterials]))).map(card => card.id)).toEqual([]);
    expect(abbreviating.length).toBeGreaterThan(0);
    expect(abbreviating.filter(card => sectionOf(card) !== 'C').map(card => card.id)).toEqual([]);
  });

  // A part that leans on another question's list or on the section's pictures carries them on the question side, cut
  // from the paper: practice notes show only after the answer (desk, 23 Dec 12:41: 2022 Q16 named question 15's
  // "Doric; Dome; Portico; Arch" and the buildings that "appear in this section of the paper" only in its notes).
  it('2022 Q16 shows question 15\'s list inline and the section\'s pictures before the answer', () => {
    const card = authored.find(c => c.id === 'jc-classics-2022-cl-q16')!;
    expect(card.stem).toBeUndefined();
    expect(card.sourceMaterial).toMatchObject({ kind: 'source-text', title: 'The list in question 15', displayInline: true,
      regions: [{ p: 23 }] });
    const pictures = card.additionalSourceMaterials ?? [];
    expect(pictures.map(source => [source.kind, source.regions?.map(region => region.p)])).toEqual([
      ['source-illustration', [21, 21]], ['source-illustration', [23]]]);
    expect(pictures.some(source => source.displayInline)).toBe(false);
    expect(card.practiceNotes).toHaveLength(1);
    expect(card.practiceNotes?.[0]).toMatch(/hypocaust.*Roman aqueduct.*General Post Office building in Dublin/);
  });

  // A question that names its items only in the paper's answer boxes carries those printed lines in its own words:
  // the rows hold them too, but the student sees the rows only after the answer (desk, 23 Dec, release 11: 2022 Q9
  // and 2023 Q23(g); the deck sweep that followed found 2022 Q1, Q2 and Q15 and 2023 Q7).
  it('every question shows the printed items it asks about before the answer', () => {
    const printed: Record<string, RegExp[]> = {
      'jc-classics-2022-cl-q9': [/Myrmidons/, /Queen of Troy/, /sea-nymph/, /King of Mycenae/],
      'jc-classics-2023-cl-q23-g-i-iii': [/\(i\) Ouranos/, /\(ii\) Nyx/, /\(iii\) Gaia/],
      'jc-classics-2022-cl-q1': [/Zeus \(Greek\), Jupiter \(Roman\)/, /Poseidon/, /Aphrodite/, /Hephaestus \(Greek\), Vulcan/],
      'jc-classics-2022-cl-q2': [/hanging over you/, /weak point/, /very difficult/, /lead to trouble/, /everything they do/],
      'jc-classics-2022-cl-q15': [/A type of column/, /An external porch/, /A semi-circular roof/, /used for support/],
      'jc-classics-2023-cl-q7': [/Achilles/, /Agamemnon/, /Menelaus/, /Nestor/, /Hector/],
    };
    for (const [id, lines] of Object.entries(printed)) {
      const card = authored.find(c => c.id === id)!;
      for (const line of lines) expect(card.questionText, `${id} ${line}`).toMatch(line);
    }
  });

  // The papers' text layers type a few words with a look-alike letter from the other alphabet ("Ηow" with a Greek
  // eta, 2024 Q28(a)(iii); "ἐλαβoν" with a Latin o, 2022 Q29). In print they read right; on a card the wrong letter
  // breaks search and the student's own typing. No word on a card mixes the two (desk, 23 Dec).
  it('no word on a card mixes the Latin and Greek alphabets', () => {
    const mixed = authored.flatMap(card => (JSON.stringify(card).normalize('NFC').replace(/\\n/g, ' ').match(/[\p{L}\p{M}]+/gu) ?? [])
      .filter(word => /[A-Za-z]/.test(word) && /[\u0370-\u03ff\u1f00-\u1fff]/.test(word))
      .map(word => `${card.id} ${word}`));
    expect(mixed).toEqual([]);
    const card = authored.find(c => c.id === 'jc-classics-2024-cl-q28-a-iii')!;
    expect(card.questionText).toBe('How did the men react to what they saw?');
  });

  // A scheme layout label ("Name:", "Description:") heads the points under it; left at the end of a note it labels
  // nothing (desk, 23 Dec: 2024 Q4(e) and Q6(b)(ii) ended in a lone "Name:").
  it('no scheme note ends in a label with nothing after it', () => {
    const dangling = authored.flatMap(card => card.rows
      .filter(row => /(?:^|\n)[A-Z][A-Za-z /]{1,25}:\s*$/.test((row as { contextNote?: string }).contextNote ?? ''))
      .map(row => `${card.id} ${row.verbatim.slice(0, 30)}`));
    expect(dangling).toEqual([]);
  });

  it('keeps the distinct one- and two-mark lists for Echo and both names together for Image A', () => {
    const echo = authored.find(c => c.id === 'jc-classics-2024-cl-q2-b')!.rows[0];
    expect(echo).toMatchObject({ kind: 'criterion', marks: 2, permittedMarks: [0, 1, 2] });
    const [two, one] = (echo as AuthoredRow & { contextNote: string }).contextNote.split('1 mark:');
    expect(two).toContain('Opinion about why Hera’s actions were bad');
    expect(one).toContain('Hera cursed Echo');
    expect(one).not.toContain('Opinion');
    expect(authored.find(c => c.id === 'jc-classics-2024-cl-q7-a')!.rows[0]).toMatchObject({
      kind: 'criterion', permittedMarks: [0, 2, 4], contextNote: expect.stringContaining('Athena, Paris Hermes)'),
    });
  });

  it('allows one mark per partial transliteration alongside the 4 + 3 + 3 full-credit steps', () => {
    expect(authored.find(c => c.id === 'jc-classics-2026-cl-q21-b-i-iii')!.rows[0]).toMatchObject({
      kind: 'criterion', permittedMarks: [0, 1, 2, 3, 4, 5, 6, 7, 8, 10],
      contextNote: expect.stringContaining('1 mark: partial transliteration'),
    });
  });

  it('keeps the paper response lines, the Sentence A condition and the scheme’s zero band', () => {
    const card = (id: string) => authored.find(c => c.id === 'jc-classics-' + id)!;
    expect(card('2025-cl-q7-c').questionText).toContain('Name of building, structure or public space 2:');
    expect(card('2024-cl-q14-b').stem).toContain('Location:');
    expect(stemKeepsPrintedBreaks('jc-classics', card('2024-cl-q14-b').stem)).toBe(true);
    expect(stemKeepsPrintedBreaks('jc-classics', card('2026-cl-q19-a').stem)).toBe(false);
    expect(card('2025-cl-q8-a').questionText).toMatch(/layout of the building[\s\S]*Name of event \/ activity:[\s\S]*Description:$/);
    expect(card('2022-cl-q1').questionText?.match(/God \/ goddess of:/g)).toHaveLength(4);
    expect(card('2025-cl-q22-a').rows[0]).toMatchObject({ contextNote: expect.stringContaining('not from Sentence A') });
    expect(card('2023-cl-q1-b-c').rows).toHaveLength(2);
    for (const row of card('2023-cl-q1-b-c').rows) {
      expect(row).toMatchObject({ contextNote: expect.stringContaining('0 marks: Not attempted') });
    }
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
      expectSavedTopics(filings, card.id, topics);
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

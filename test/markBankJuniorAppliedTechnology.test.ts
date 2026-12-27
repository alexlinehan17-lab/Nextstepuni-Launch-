/**
 * @license
 * SPDX-License-Identifier: Apache-2.0
 *
 * Junior Cycle Applied Technology in Mark Bank (jc/terminals/applied.md, 22 Dec 2026).
 *
 * One Common Level paper a sitting, 120 marks in four questions, every question answered. The cards are written by
 * scripts/markbank/authoring/jc_applied_technology_cards.py, which refuses any card whose words are not the paper's
 * or whose rows are not the scheme's; this pins what it wrote, so a sitting that loses a part or a mark, shows the
 * scheme's drawing before the reveal, or cuts a picture through its own print fails here.
 */
import { expectSavedTopics } from './helpers/authoredTopics';
import { describe, expect, it } from 'vitest';
import { existsSync, readFileSync } from 'node:fs';
import { resolve } from 'node:path';
import PICTURES from '../components/MarkBank/cards/pictures/jc-applied-technology.json';
import type { PictureCuts } from '../components/MarkBank/pictureCuts';
import { JUNIOR_DECKS } from '../components/MarkBank/cards/juniorDecks';
import { JUNIOR_SUBJECTS, loadCards } from '../components/MarkBank/deck';
import { stemKeepsPrintedBreaks } from '../components/MarkBank/stemText';

const ROOT = resolve(__dirname, '..');
const SUBJECT = 'jc-applied-technology';
type Region = { p: number; r: number[] };
type Authored = {
  id: string; year: number; section: string; questionRef: string; totalMarks: number; topicId: string;
  additionalTopicIds?: string[]; questionChoices?: string[]; figureKey?: string; questionFigureKey?: string;
  stem?: string; questionText: string; partChoices?: { part: string; options: string[] }[]; practiceNotes?: string[];
  sourceMaterial?: { title?: string; regions?: Region[] }; additionalSourceMaterials?: { title?: string; regions?: Region[] }[];
  rows?: { id: string; kind: string; verbatim: string; marks: number; permittedMarks?: number[]; contextNote?: string }[];
};
type Figure = { src: string; solution?: boolean; questionRef: string; year: number; alt?: string };
const authored: Authored[] = JSON.parse(readFileSync(resolve(ROOT, `scripts/markbank/authored/${SUBJECT}.json`), 'utf8'));
const filings = JSON.parse(readFileSync(resolve(ROOT, `scripts/atlas-model/filings/${SUBJECT}.json`), 'utf8'));
const figures: Record<string, Figure> = JSON.parse(readFileSync(resolve(ROOT, `components/MarkBank/figures-${SUBJECT}.json`), 'utf8'));
const edges: Record<string, { edges: Record<string, number>; fills: boolean }> = JSON.parse(
  readFileSync(resolve(ROOT, `scripts/markbank/authoring/${SUBJECT}-sittings/edges.json`), 'utf8'));
const byId = (id: string) => authored.find(card => card.id === `${SUBJECT}-${id}`)!;

// The scheme's total for each question, as its outline prints them ("Question 1 (39 marks)").
const SITTINGS: Record<number, { cards: number; questions: number[] }> = {
  2022: { cards: 29, questions: [33, 57, 30] },
  2023: { cards: 42, questions: [45, 45, 30] },
  2024: { cards: 42, questions: [45, 30, 22, 23] },
  2025: { cards: 45, questions: [44, 49, 27] },
  2026: { cards: 51, questions: [39, 37, 24, 20] },
};

describe('Junior Cycle Applied Technology deck', () => {
  it('is a Junior Cycle subject with one Common Level deck', () => {
    expect(JUNIOR_SUBJECTS.some(subject => subject.id === SUBJECT)).toBe(true);
    expect(Object.keys(JUNIOR_DECKS[SUBJECT] ?? {})).toEqual(['common']);
  });

  for (const [year, sitting] of Object.entries(SITTINGS)) {
    it(`${year}: every question carries the scheme's marks, 120 in all`, () => {
      const cards = authored.filter(card => card.year === Number(year));
      expect(cards).toHaveLength(sitting.cards);
      const perQuestion = sitting.questions.map((_, i) => cards
        .filter(card => card.section === `Q${i + 1}`)
        .reduce((sum, card) => sum + card.totalMarks, 0));
      expect(perQuestion).toEqual(sitting.questions);
      expect(perQuestion.reduce((a, b) => a + b, 0)).toBe(120);
    });
  }

  // Every part leans only on printed pictures and lead-ins, which its card carries, except the parts joined here:
  // 2026 Q3(b)(ii) names "one other type of motion", other than the one Q3(b)(i) names, and Q3(c)(ii) names "one other
  // structure that uses a triangulated framework", other than the one whose triangular frames Q3(c)(i) prints. 2023
  // Q1(b)(iii) makes the front panel "from a square piece of your selected material", the board Q1(b)(ii) names, and
  // Q2(c)(iv) works the slider's speed "using your answer from the previous question", the 30 RPM of Q2(c)(iii).
  // 2022 Q3(b)(iv) names "two other devices that use this type of motion", the motion Q3(b)(iii) names. The other 2022
  // joins are the eight pages whose ringed marks do not add to the page's boxed total: each is one card worth the box.
  const JOINED: Record<string, string> = {
    'jc-applied-technology-2022-cl-q1-f-i-ii': '2022 CL Q1(f)(i)–(ii)',
    'jc-applied-technology-2022-cl-q2-c-i-ii-iii': '2022 CL Q2(c)(i)–(iii)',
    'jc-applied-technology-2022-cl-q2-d-i-ii': '2022 CL Q2(d)(i)–(ii)',
    'jc-applied-technology-2022-cl-q2-e-i-ii-iii-iv': '2022 CL Q2(e)(i)–(iv)',
    'jc-applied-technology-2022-cl-q2-g-i-ii-iii-iv': '2022 CL Q2(g)(i)–(iv)',
    'jc-applied-technology-2022-cl-q3-a-i-ii-iii': '2022 CL Q3(a)(i)–(iii)',
    'jc-applied-technology-2022-cl-q3-b-iii-iv': '2022 CL Q3(b)(iii)–(iv)',
    'jc-applied-technology-2022-cl-q3-c-i-ii': '2022 CL Q3(c)(i)–(ii)',
    'jc-applied-technology-2022-cl-q3-d-i-ii-iii': '2022 CL Q3(d)(i)–(iii)',
    'jc-applied-technology-2023-cl-q1-b-ii-iii': '2023 CL Q1(b)(ii)–(iii)',
    'jc-applied-technology-2023-cl-q2-c-iii-iv': '2023 CL Q2(c)(iii)–(iv)',
    'jc-applied-technology-2026-cl-q3-b-i-ii': '2026 CL Q3(b)(i)–(ii)',
    'jc-applied-technology-2026-cl-q3-c-i-ii': '2026 CL Q3(c)(i)–(ii)',
  };
  it('ids and citations name one printed part each, or a listed join', () => {
    for (const card of authored) {
      if (card.id in JOINED) {
        expect(card.questionRef, card.id).toBe(JOINED[card.id]);
        continue;
      }
      expect(card.id, card.id).toMatch(/^jc-applied-technology-\d{4}-cl-q[1-5](?:-[a-h])?(?:-[iv]+)?$/);
      expect(card.questionRef, card.id).toMatch(/^\d{4} CL Q[1-5](?:\([a-h]\))?(?:\([iv]+\))?$/);
    }
    expect(authored.filter(card => card.id in JOINED).map(card => card.id).sort()).toEqual(Object.keys(JOINED).sort());
  });

  // 2026 Q1(a)(ii), 2025 Q1(a)(ii) and 2022 Q1(a)(i) tick True or False against printed statements: each row takes the
  // two printed heads as its buttons, and the scheme's ticked table is the answer after the reveal. 2025 Q2(c)(i) ticks one of
  // three printed switches: the three are the card's buttons. 2024 Q1(a)(ii) ticks True or False, Q1(g)(i) Deciduous or
  // Evergreen against four printed trees. 2023 Q1(d)(ii) ticks the Short Leg or Long Leg of an LED.
  it('a table the scheme ticks is answered by its picture', () => {
    expect(authored.filter(card => card.questionChoices).map(card => card.id.replace(`${SUBJECT}-`, '')).sort())
      .toEqual(['2023-cl-q1-d-ii', '2025-cl-q2-c-i']);
    expect(byId('2023-cl-q1-d-ii').questionChoices).toEqual(['Short Leg', 'Long Leg']);
    expect(byId('2023-cl-q1-d-ii').rows!.map(row => row.verbatim)).toEqual(['Long Leg']);
    expect(byId('2025-cl-q2-c-i').questionChoices).toEqual(['DPST', 'DPDT', 'SPDT']);
    expect(authored.filter(card => card.partChoices).map(card => card.id.replace(`${SUBJECT}-`, '')).sort())
      .toEqual(['2022-cl-q1-a-i', '2024-cl-q1-a-ii', '2024-cl-q1-g-i', '2025-cl-q1-a-ii', '2026-cl-q1-a-ii']);
    expect(byId('2022-cl-q1-a-i').partChoices).toEqual(
      [1, 2, 3, 4].map(i => ({ part: String(i), options: ['True', 'False'] })));
    expect(figures[byId('2022-cl-q1-a-i').figureKey!].alt)
      .toMatch(/non-ferrous metal: True\. Hardwood trees are usually evergreen: False\..*more than one metal: True\.$/);
    expect(byId('2024-cl-q1-g-i').partChoices).toEqual(
      [1, 2, 3, 4].map(i => ({ part: String(i), options: ['Deciduous', 'Evergreen'] })));
    expect(figures[byId('2024-cl-q1-g-i').figureKey!].alt)
      .toBe('The scheme’s ticks. Oak: Deciduous. Scots Pine: Evergreen. Sycamore: Deciduous. Douglas Fir: Evergreen.');
    expect(byId('2025-cl-q1-a-ii').partChoices).toEqual(
      [1, 2, 3, 4].map(i => ({ part: String(i), options: ['True', 'False'] })));
    expect(figures[byId('2025-cl-q1-a-ii').figureKey!].alt)
      .toMatch(/remoulded when heated: True\. Acrylic is a thermosetting plastic: False\..*PET type plastic: True\.$/);
    expect(byId('2026-cl-q1-a-ii').partChoices).toEqual(
      [1, 2, 3].map(i => ({ part: String(i), options: ['True', 'False'] })));
    expect(figures[byId('2026-cl-q1-a-ii').figureKey!].alt)
      .toMatch(/kinetic energy: False\..*light energy to electrical energy: True\..*cannot be stored: False\.$/);
    expect(authored.filter(card => card.practiceNotes)).toEqual([]);
  });

  // A blank of a fill-in table is named by the paper's own column heading, then the scheme's answer (desk, 22 Dec 2026),
  // the shape the Music cards use ("Note 1 — F"): 2026 Q1(d)(ii)'s resistor table once showed whole table rows told
  // apart only by capital letters.
  it("a table's blank is named by its printed heading, then the scheme's answer", () => {
    const named = (id: string) => byId(id).rows!.map(row => row.verbatim);
    expect(named('2026-cl-q1-d-ii')).toEqual(['Band 3 — RED', 'Band 1 — BROWN', 'Value Ω — 56000 (Ω)']);
    expect(named('2025-cl-q2-f-i')).toEqual(['Logic Gate A — NOT', 'Logic Gate B — AND']);
    expect(named('2025-cl-q2-d-iii')).toEqual(['From — Chemical /Electrical', 'To — Heat / Light']);
    expect(named('2022-cl-q2-b-i')).toEqual(['Logic Gate A — OR', 'Logic Gate B — NOT', 'Logic Gate C — AND']);
  });

  // Applied Technology's stems are the paper's printed lines, one a line, so the card keeps them.
  it("keeps the paper's line breaks in a stem", () => {
    expect(stemKeepsPrintedBreaks(SUBJECT)).toBe(true);
  });

  // An introduction never points at a picture the card does not show (the desk's rule): 2026 Q4's "The image opposite
  // shows a mechanical ventilation system ..." stays only on the cards that carry the greenhouse picture, and Q4(c)(ii)
  // shows the aluminium linkage without it. The sitting names the picture each pointing sentence is about.
  it('an introduction points only at a picture the card shows', () => {
    const dir = resolve(ROOT, `scripts/markbank/authoring/${SUBJECT}-sittings`);
    let checked = 0;
    for (const year of Object.keys(SITTINGS).map(Number)) {
      const sit = JSON.parse(readFileSync(resolve(dir, `${year}.json`), 'utf8'));
      for (const [key, pic] of Object.entries(sit.stemPictures ?? {}) as [string, string][]) {
        const q = key.match(/^q(\d+)/)![1];
        const title: string = sit.questions[q].sources[pic].title;
        for (const line of sit.stems[key] as string[]) {
          if (!/\b(?:is|are) shown\b|\bshows?\b|\bopposite\b|\bbelow\b|\babove\b/i.test(line)) continue;
          for (const card of authored.filter(c => c.year === year && c.stem?.split('\n').includes(line))) {
            const titles = [card.sourceMaterial, ...(card.additionalSourceMaterials ?? [])].map(source => source?.title);
            expect(titles, `${card.id}: "${line}"`).toContain(title);
            checked++;
          }
        }
      }
    }
    expect(checked).toBeGreaterThan(0);
    expect(byId('2026-cl-q4-c-ii').stem ?? '').not.toContain('The image opposite');
    expect(byId('2026-cl-q4-a-iv').stem).toContain('The image opposite');
  });

  // The scheme's own drawing or table is the answer: it is drawn only after the reveal. 2026 Q4(b)(i) names the parts
  // A and B of its picture, so that picture is the paper's own, shown whole with its letters.
  it("the scheme's picture is the answer, shown only after the reveal", () => {
    const keyed = authored.filter(card => card.figureKey);
    expect(keyed.map(card => card.id.replace(`${SUBJECT}-`, '')).sort()).toEqual([
      '2022-cl-q1-a-i', '2022-cl-q1-b-ii', '2022-cl-q1-e', '2022-cl-q1-f-i-ii', '2022-cl-q2-b-ii', '2022-cl-q2-c-i-ii-iii',
      '2022-cl-q2-d-i-ii', '2022-cl-q2-e-i-ii-iii-iv', '2022-cl-q2-g-i-ii-iii-iv', '2022-cl-q3-a-i-ii-iii', '2022-cl-q3-c-i-ii',
      '2022-cl-q3-c-iii', '2022-cl-q3-d-i-ii-iii',
      '2023-cl-q2-d-i', '2023-cl-q2-e-iii',
      '2024-cl-q1-a-ii', '2024-cl-q1-e', '2024-cl-q1-g-i', '2024-cl-q2-a-iii', '2024-cl-q2-c-i', '2024-cl-q3-c-i',
      '2024-cl-q3-c-ii', '2024-cl-q4-b-ii',
      '2025-cl-q1-a-ii', '2025-cl-q1-e', '2025-cl-q1-f-i', '2025-cl-q2-d-i', '2025-cl-q2-d-iv', '2025-cl-q2-f-ii',
      '2025-cl-q2-g',
      '2026-cl-q1-a-ii', '2026-cl-q1-b-ii', '2026-cl-q1-b-v', '2026-cl-q1-c-i', '2026-cl-q1-c-iii', '2026-cl-q1-d-ii',
      '2026-cl-q2-b-v', '2026-cl-q2-c-i', '2026-cl-q2-d-iii', '2026-cl-q3-b-iii',
    ]);
    for (const card of keyed) {
      const figure = figures[card.figureKey!];
      expect(figure, card.id).toBeDefined();
      expect(figure.solution, card.id).toBe(true);
      expect(figure.questionRef, card.id).toBe(card.questionRef);
      expect(existsSync(resolve(ROOT, 'public', figure.src.replace(/^\//, ''))), figure.src).toBe(true);
    }
    const lettered = authored.filter(card => card.questionFigureKey);
    expect(lettered.map(card => card.id.replace(`${SUBJECT}-`, ''))).toEqual(['2026-cl-q4-b-i']);
    const question = figures[lettered[0].questionFigureKey!];
    expect(question.solution).toBeUndefined();
    expect(existsSync(resolve(ROOT, 'public', question.src.replace(/^\//, ''))), question.src).toBe(true);
    expect(Object.keys(figures).sort()).toEqual([...keyed.map(card => card.figureKey!), lettered[0].questionFigureKey!].sort());
    // The answers are marks in the scheme's picture; its description names each one.
    expect(figures[byId('2026-cl-q2-c-i').figureKey!].alt).toMatch(/The push switch: Input\. The motor: Output\. The lever microswitch: Input\.$/);
    expect(figures[byId('2026-cl-q2-d-iii').figureKey!].alt).toMatch(/Input 1 is 0 and Input 2 is 1: Output 1\. Input 1 is 0 and Input 2 is 0: Output 0\.$/);
  });

  // A drawing the scheme marks with one sum of three or more is judged as a whole, so any whole mark up to that sum
  // may be given (desk rule, 16 Dec 2026); a count the scheme prints ("2 x Sketches") moves in ones as it does.
  it('a drawing marked as one sum takes any whole mark up to it', () => {
    const steps = (id: string) => byId(id).rows!.map(row => row.permittedMarks);
    expect(steps('2026-cl-q1-c-iii')).toEqual([[0, 1, 2]]);            // two wire connections, 1 mark each
    expect(steps('2026-cl-q2-c-i')).toEqual([[0, 1, 2, 3]]);           // three ticks, 1 mark each
    expect(steps('2026-cl-q2-d-iii')).toEqual([[0, 1, 2, 3]]);         // truth table, three answers
    expect(steps('2026-cl-q4-c-ii')).toEqual([[0, 1, 2], [0, 1, 2]]);  // "2 x Sketches", "2 x Process"
    const stepped = authored.flatMap(card => (card.rows ?? []).filter(row => row.permittedMarks).map(() => card.id));
    // 2025: a count the scheme prints one tick at a time ("1✓ 1✓", "3 x 1"), or a sum whose working it prints with
    // "[1mk]", moves in ones; a two-mark answer with one tick does not.
    expect(steps('2025-cl-q1-c-i')).toEqual([[0, 1, 2]]);              // "(50 ÷ 10) × (50 ÷ 10) [1mk]", "= 25 2✓"
    expect(steps('2025-cl-q2-d-iv')).toEqual([[0, 1, 2, 3, 4]]);       // four locations, 1 mark each
    expect(steps('2025-cl-q2-f-ii')).toEqual([undefined, [0, 1, 2, 3]]); // the symbol 2✓; three table answers
    // 2024: the scheme prints a 1✓ for each wire, step and table answer: Q1(e) four wires, Q3(c)(i) five, Q4(c)(iii)
    // three; Q1(f) has no drawing in the scheme, only its three ticks.
    expect(steps('2024-cl-q1-e')).toEqual([[0, 1, 2, 3, 4]]);
    expect(steps('2024-cl-q3-c-i')).toEqual([[0, 1, 2, 3, 4, 5]]);
    expect(steps('2024-cl-q4-b-ii')).toEqual([[0, 1, 2, 3]]);
    expect(byId('2024-cl-q1-f').figureKey).toBeUndefined();
    // 2023: two tools named 1 mark each; the gear's 30 RPM and the slider's 4 mm/second, each a reasonable attempt and its answer;
    // the three wirings of Q2(e)(iii), "1+1" each; Q3(c)(i)'s 3 sec, a reasonable attempt and its answer.
    expect(steps('2023-cl-q1-b-ii-iii')).toEqual([undefined, undefined, [0, 1, 2], undefined]);
    expect(steps('2023-cl-q2-c-iii-iv')).toEqual([[0, 1, 2], [0, 1, 2]]);
    expect(steps('2023-cl-q2-e-iii')).toEqual([[0, 1, 2], [0, 1, 2], [0, 1, 2]]);
    expect(steps('2023-cl-q3-c-i')).toEqual([[0, 1, 2]]);
    // 2022: eight pages whose ringed marks do not add to the page's boxed total are one card worth the box, any whole
    // mark up to it (Q2(c) rings 7 in a box of 8, Q3(c)(i)-(ii) rings 12 against 5 left of the box once (iii)'s 3 is
    // taken); "2 x Sketches", "2 x Process" and the motor's and switch's two wires each move in ones.
    expect(steps('2022-cl-q1-d')).toEqual([[0, 1, 2], [0, 1, 2]]);
    expect(steps('2022-cl-q1-e')).toEqual([[0, 1, 2], [0, 1, 2]]);
    expect(steps('2022-cl-q2-c-i-ii-iii')).toEqual([[0, 1, 2, 3, 4, 5, 6, 7, 8]]);
    expect(steps('2022-cl-q2-g-i-ii-iii-iv')).toEqual([[0, 1, 2, 3, 4, 5, 6, 7, 8, 9]]);
    expect(steps('2022-cl-q3-c-i-ii')).toEqual([[0, 1, 2, 3, 4, 5]]);
    expect(steps('2022-cl-q3-c-iii')).toEqual([[0, 1, 2, 3]]);
    expect(stepped.sort()).toEqual([
      '2022-cl-q1-b-ii', '2022-cl-q1-c', '2022-cl-q1-d', '2022-cl-q1-d', '2022-cl-q1-e', '2022-cl-q1-e', '2022-cl-q1-f-i-ii',
      '2022-cl-q2-b-ii', '2022-cl-q2-c-i-ii-iii', '2022-cl-q2-d-i-ii', '2022-cl-q2-e-i-ii-iii-iv', '2022-cl-q2-f',
      '2022-cl-q2-g-i-ii-iii-iv', '2022-cl-q3-a-i-ii-iii', '2022-cl-q3-c-i-ii', '2022-cl-q3-c-iii', '2022-cl-q3-d-i-ii-iii',
      '2023-cl-q1-b-ii-iii', '2023-cl-q2-c-iii-iv', '2023-cl-q2-c-iii-iv', '2023-cl-q2-e-iii', '2023-cl-q2-e-iii',
      '2023-cl-q2-e-iii', '2023-cl-q3-c-i',
      '2024-cl-q1-e', '2024-cl-q1-f', '2024-cl-q2-a-iii', '2024-cl-q3-c-i', '2024-cl-q3-c-ii', '2024-cl-q4-b-ii',
      '2024-cl-q4-c-iii',
      '2025-cl-q1-b-iv', '2025-cl-q1-c-i', '2025-cl-q1-c-ii', '2025-cl-q1-e', '2025-cl-q2-c-ii', '2025-cl-q2-d-i',
      '2025-cl-q2-d-iv', '2025-cl-q2-e-iii', '2025-cl-q2-f-ii', '2025-cl-q3-c-ii', '2025-cl-q3-e-iii',
      '2026-cl-q1-c-iii', '2026-cl-q2-c-i', '2026-cl-q2-d-iii', '2026-cl-q4-c-ii', '2026-cl-q4-c-ii',
    ].map(id => `${SUBJECT}-${id}`));
  });

  // No picture is cut through its own print (desk, 16 Dec 2026): a picture ends on white paper with its last line
  // whole and no neighbouring print in it. jc_applied_technology_edges.py cuts every region out of the paper page and
  // measures every picture, and records what lies in its outermost pixels.
  it('no picture is cut through its own print', () => {
    const shown = new Set(authored.flatMap(card => [card.sourceMaterial, ...(card.additionalSourceMaterials ?? [])]
      .flatMap(source => source?.regions ?? [])
      .map(region => `${card.year} p${region.p} ${region.r.map(v => v.toFixed(3)).join(',')}`)));
    for (const card of authored) {
      if (card.figureKey) shown.add(`answer ${card.figureKey}`);
      if (card.questionFigureKey) shown.add(`question ${card.questionFigureKey}`);
    }
    expect(shown.size).toBeGreaterThan(30);
    for (const key of shown) {
      expect(edges[key], `${key}: run scripts/markbank/authoring/jc_applied_technology_edges.py`).toBeDefined();
      expect(edges[key].fills || Object.keys(edges[key].edges).length === 0, `${key}: ${JSON.stringify(edges[key].edges)}`).toBe(true);
    }
  });

  // The specification's 32 learning outcomes are the topics: jc-applied-technology-<strand>-<outcome>, numbered as
  // printed. Every card is filed under one of them, never under the catalogue's placeholder.
  it('every built card is the authored card, preserving its printed outcome alongside the reviewed Atlas topic', async () => {
    const built = await loadCards(SUBJECT, 'common');
    expect(built.map(card => card.id).sort()).toEqual(authored.map(card => card.id).sort());
    const printed = new Set([
      ...Array.from({ length: 13 }, (_, i) => `jc-applied-technology-1-${i + 1}`),
      ...Array.from({ length: 10 }, (_, i) => `jc-applied-technology-2-${i + 1}`),
      ...Array.from({ length: 9 }, (_, i) => `jc-applied-technology-3-${i + 1}`),
    ]);
    expect(Object.keys(filings.previous).sort()).toEqual(['jc-applied-technology-0-0', ...printed].sort());
    for (const card of authored) {
      const topics = [card.topicId, ...(card.additionalTopicIds ?? [])];
      expect(topics.length, card.id).toBe(1);
      expect(printed.has(topics[0]), card.id).toBe(true);
      expectSavedTopics(filings, card.id, topics);
    }
  });

  // The cards script rewrites the authored file; only build-deck rewrites the deck. On 23 Dec 2026 the 2025 crops were
  // mended after the deck was built, and the photographs showed the old crops (a word and a box beside three pictures).
  it("the built deck shows the authored file's pictures, crops and holes included", async () => {
    const built = await loadCards(SUBJECT, 'common');
    const { cards, cuts } = PICTURES as unknown as PictureCuts;
    const additions = new Map(Object.entries(cards)
      .filter(([, rows]) => rows[0][0] === -1)
      .map(([id, rows]) => {
        expect(rows, id).toHaveLength(1);
        expect(rows[0][1], id).toHaveLength(1);
        return [id, cuts[rows[0][1][0]]] as const;
      }));
    expect(additions.size).toBe(15);
    expect(cuts).toHaveLength(13);
    type Source = { title?: string; pages?: number[]; regions?: Region[] };
    const pictures = (card: { sourceMaterial?: Source; additionalSourceMaterials?: Source[] }) => JSON.stringify(
      [card.sourceMaterial, ...(card.additionalSourceMaterials ?? [])]
        .map(source => source && { title: source.title, pages: source.pages, regions: source.regions }));
    for (const card of authored) {
      const deck = built.find(each => each.id === card.id)!;
      const cut = additions.get(card.id);
      if (!cut) {
        expect(pictures(deck as never), card.id).toBe(pictures(card));
        continue;
      }
      // These prompts previously had no source at all. The added extract must
      // retain the exact paper page, measured rectangle and any masked print.
      expect(pictures(card), card.id).toBe('[null]');
      const [p, x0, y0, x1, y1, h] = cut;
      expect(pictures(deck as never), card.id).toBe(pictures({
        sourceMaterial: {
          title: 'The question as printed', pages: [p],
          regions: [{ p, r: [x0, y0, x1, y1], ...(h?.length ? { h } : {}) }],
        },
      }));
    }
  });
});

/**
 * @license
 * SPDX-License-Identifier: Apache-2.0
 *
 * Junior Cycle Graphics in Mark Bank (jc/terminals/graphics.md, 16 Dec 2026).
 *
 * One Common Level paper a sitting, 280 marks in five or six questions, and every question is a drawing. The cards are
 * written by scripts/markbank/authoring/jc_graphics_cards.py, which refuses any card whose words are not the
 * paper's or whose rows are not the scheme's; this pins what it wrote, so a sitting that loses a part or a mark,
 * shows the scheme's drawing before the reveal, or cuts a picture through its own print fails here.
 */
import { expectSavedTopics } from './helpers/authoredTopics';
import { describe, expect, it } from 'vitest';
import { existsSync, readFileSync } from 'node:fs';
import { resolve } from 'node:path';
import { JUNIOR_DECKS } from '../components/MarkBank/cards/juniorDecks';
import { JUNIOR_SUBJECTS, loadCards } from '../components/MarkBank/deck';
import { stemKeepsPrintedBreaks, stemWithPrintedBreaks } from '../components/MarkBank/stemText';

const ROOT = resolve(__dirname, '..');
type Region = { p: number; r: number[] };
type Authored = {
  id: string; year: number; section: string; questionRef: string; totalMarks: number; topicId: string;
  additionalTopicIds?: string[]; questionChoices?: string[]; figureKey?: string; stem?: string;
  rows: { verbatim: string; marks: number; permittedMarks?: number[]; ask?: boolean }[];
  sourceMaterial?: { title?: string; regions?: Region[] }; additionalSourceMaterials?: { title?: string; regions?: Region[] }[];
};
type Figure = { src: string; solution?: boolean; questionRef: string; year: number; alt?: string };
const authored: Authored[] = JSON.parse(readFileSync(resolve(ROOT, 'scripts/markbank/authored/jc-graphics.json'), 'utf8'));
const filings = JSON.parse(readFileSync(resolve(ROOT, 'scripts/atlas-model/filings/jc-graphics.json'), 'utf8'));
const figures: Record<string, Figure> = JSON.parse(readFileSync(resolve(ROOT, 'components/MarkBank/figures-jc-graphics.json'), 'utf8'));
const edges: Record<string, { edges: Record<string, number>; fills: boolean }> = JSON.parse(
  readFileSync(resolve(ROOT, 'scripts/markbank/authoring/jc-graphics-sittings/edges.json'), 'utf8'));

// The scheme's total for each question, as it prints them.
const SITTINGS: Record<number, { cards: number; questions: number[] }> = {
  2022: { cards: 25, questions: [31, 30, 78, 27, 55, 59] },
  2023: { cards: 22, questions: [41, 24, 76, 62, 77] },
  2024: { cards: 26, questions: [26, 34, 81, 82, 57] },
  2025: { cards: 26, questions: [29, 32, 84, 43, 92] },
  2026: { cards: 28, questions: [36, 26, 65, 97, 56] },
};

// Parts that cannot be answered without an earlier part share one card (the join rule of 15 Dec 2026).
const JOINS: Record<string, string> = {
  'jc-graphics-2022-cl-q1-c-i-ii': '2022 CL Q1(c)(i)–(ii)',
  'jc-graphics-2022-cl-q2-c-i-ii': '2022 CL Q2(c)(i)–(ii)',
  'jc-graphics-2022-cl-q3-d-i-ii': '2022 CL Q3(d)(i)–(ii)',
  'jc-graphics-2022-cl-q3-e-i-ii-iii-iv': '2022 CL Q3(e)(i)–(iv)',
  'jc-graphics-2022-cl-q5-c-i-ii': '2022 CL Q5(c)(i)–(ii)',
  'jc-graphics-2022-cl-q6-d-i-ii': '2022 CL Q6(d)(i)–(ii)',
  'jc-graphics-2023-cl-q1-c-i-ii': '2023 CL Q1(c)(i)–(ii)',
  'jc-graphics-2023-cl-q3-d-i-ii-iii-iv': '2023 CL Q3(d)(i)–(iv)',
  'jc-graphics-2023-cl-q4-d-i-ii': '2023 CL Q4(d)(i)–(ii)',
  'jc-graphics-2023-cl-q5-d-i-ii': '2023 CL Q5(d)(i)–(ii)',
  'jc-graphics-2024-cl-q1-c-i-ii': '2024 CL Q1(c)(i)–(ii)',
  'jc-graphics-2024-cl-q3-d-ii-iii': '2024 CL Q3(d)(ii)–(iii)',
  'jc-graphics-2024-cl-q3-e-i-ii-iii-iv': '2024 CL Q3(e)(i)–(iv)',
  'jc-graphics-2024-cl-q4-e-i-ii': '2024 CL Q4(e)(i)–(ii)',
  'jc-graphics-2025-cl-q1-c-i-ii': '2025 CL Q1(c)(i)–(ii)',
  'jc-graphics-2025-cl-q3-f-i-ii-iii-iv': '2025 CL Q3(f)(i)–(iv)',
  'jc-graphics-2025-cl-q4-d-i-ii': '2025 CL Q4(d)(i)–(ii)',
  'jc-graphics-2025-cl-q5-d-i-ii': '2025 CL Q5(d)(i)–(ii)',
  'jc-graphics-2025-cl-q5-e-i-ii-iii': '2025 CL Q5(e)(i)–(iii)',
  'jc-graphics-2026-cl-q3-e-i-ii-iii-iv': '2026 CL Q3(e)(i)–(iv)',
  'jc-graphics-2026-cl-q4-d-i-ii': '2026 CL Q4(d)(i)–(ii)',
  'jc-graphics-2026-cl-q5-b-i-ii': '2026 CL Q5(b)(i)–(ii)',
};

const PIECES = /\d+ ?x ?\d+ ?marks?|marks? each|\(\d+(, ?\d+)+\)|\(\d+ marks?\).*\(\d+ marks?\)|\(\d+\).*\(\d+\)/;

describe('Junior Cycle Graphics deck', () => {
  it('is a Junior Cycle subject with one Common Level deck', () => {
    expect(JUNIOR_SUBJECTS.some(subject => subject.id === 'jc-graphics')).toBe(true);
    expect(Object.keys(JUNIOR_DECKS['jc-graphics'] ?? {})).toEqual(['common']);
  });

  for (const [year, sitting] of Object.entries(SITTINGS)) {
    it(`${year}: every question carries the scheme's marks, 280 in all`, () => {
      const cards = authored.filter(card => card.year === Number(year));
      expect(cards).toHaveLength(sitting.cards);
      const perQuestion = sitting.questions.map((_, i) => cards
        .filter(card => card.section === `Q${i + 1}`)
        .reduce((sum, card) => sum + card.totalMarks, 0));
      expect(perQuestion).toEqual(sitting.questions);
      expect(perQuestion.reduce((a, b) => a + b, 0)).toBe(280);
    });
  }

  it('ids and citations name the printed part, and joined parts share one card', () => {
    for (const card of authored) {
      expect(card.id, card.id).toMatch(/^jc-graphics-\d{4}-cl-q[1-6](?:-[a-f](?:-[iv]+)*)?(?:-[iv]+)*$/);
      expect(card.questionRef, card.id).toMatch(/^\d{4} CL Q[1-6](?:\([a-f]\))?(?:\([iv]+\)(?:–\([iv]+\))?)?$/);
    }
    for (const [id, ref] of Object.entries(JOINS)) {
      expect(authored.find(card => card.id === id)?.questionRef, id).toBe(ref);
    }
  });

  // The paper's two general instructions are two lines of their own, before the question's lead-in and apart from
  // it, with no full stop the paper does not print (desk, 16 Dec 2026).
  it('the general instructions keep their own lines', () => {
    const given = 'All measurements are in millimetres\nThe graphics presented are not necessarily drawn to scale';
    expect(stemKeepsPrintedBreaks('jc-graphics')).toBe(true);
    const stems = authored.filter(card => card.stem?.includes('All measurements'));
    expect(stems.length).toBeGreaterThan(10);
    for (const card of stems) {
      const shown = stemWithPrintedBreaks(card.stem!);
      expect(shown === given || shown.startsWith(`${given}\n\n`), card.id).toBe(true);
    }
  });

  it('a printed choice is offered as printed', () => {
    const choices = Object.fromEntries(authored.filter(card => card.questionChoices).map(card => [card.id, card.questionChoices]));
    for (const part of ['i', 'ii', 'iii']) expect(choices[`jc-graphics-2026-cl-q1-c-${part}`]).toEqual(['True', 'False']);
    for (const part of ['i', 'ii', 'iii', 'iv']) {
      expect(choices[`jc-graphics-2026-cl-q4-a-${part}`]).toEqual(['Centres', 'Diameter', 'Circumference', 'Chord']);
    }
    for (const part of ['i', 'ii', 'iii']) expect(choices[`jc-graphics-2024-cl-q1-b-${part}`]).toEqual(['True', 'False']);
    expect(choices['jc-graphics-2024-cl-q4-d-i']).toEqual(['Half the major axis', 'Half the minor axis', 'The major axis']);
    for (const part of ['i', 'ii', 'iii']) expect(choices[`jc-graphics-2025-cl-q1-b-${part}`]).toEqual(['True', 'False']);
    for (const part of ['i', 'ii', 'iii']) expect(choices[`jc-graphics-2022-cl-q2-b-${part}`]).toEqual(['True', 'False']);
    expect(Object.keys(choices)).toHaveLength(17);
  });

  // A printed count equal to its marks ("8 lines (8 marks)") is a mark a line, as "(8 x 1 mark)" is (desk, 16 Dec).
  it('a printed count equal to its marks moves in ones', () => {
    const counted = authored.flatMap(card => card.rows
      .filter(row => /(?<![\w.=])(\d+) (?!marks?\b)[a-z]+/i.exec(row.verbatim)?.[1] === String(row.marks) && row.marks > 1)
      .map(row => ({ id: card.id, verbatim: row.verbatim, marks: row.marks, permitted: row.permittedMarks })));
    for (const row of counted) {
      expect(row.permitted, `${row.id}: ${row.verbatim}`).toEqual(Array.from({ length: row.marks + 1 }, (_, i) => i));
    }
    // The two the scheme prints without "(N x 1 mark)" or "(1 mark each)" (2022): the count alone says a mark a line.
    expect(counted.filter(row => !/\(\d+ x \d+ marks?\)|\(1 mark each\)/.test(row.verbatim)).map(row => [row.id, row.verbatim])).toEqual([
      ['jc-graphics-2026-cl-q3-c', 'Complete – 3 lines'],
      ['jc-graphics-2024-cl-q3-b', '8 lines (8 marks)'],
    ]);
  });

  // One sum of 3 or more for a drawing judged as a whole ("Sketch (6 marks)", "Presentation (3 marks)") gives every
  // whole mark up to it, so a half-right drawing is not nothing or everything (desk rule, 16 Dec). A single right
  // answer (a name, a number, a letter, a tick) stays one tick whatever it is worth; so does a 1 or 2 mark row.
  it('a drawing judged as a whole gives every mark up to its sum', () => {
    const singles: Record<number, string[]> = {};
    for (const card of authored) {
      for (const row of card.rows.filter(r => r.marks >= 3)) {
        if (!row.permittedMarks) {
          (singles[card.year] ??= []).push(row.verbatim);
          continue;
        }
        expect(row.permittedMarks[0], `${card.id}: ${row.verbatim}`).toBe(0);
        expect(row.permittedMarks.at(-1), `${card.id}: ${row.verbatim}`).toBe(row.marks);
        // A row may step in printed pieces only where the pieces are printed: in the row ("(2 x 2marks)", "(2 marks
        // each)", "centre (3 marks), arc (1 mark)") or, for an ask row, in the part's own instruction on the paper.
        if (!row.ask && !PIECES.test(row.verbatim)) {
          expect(row.permittedMarks, `${card.id}: ${row.verbatim}`).toEqual(Array.from({ length: row.marks + 1 }, (_, i) => i));
        }
      }
    }
    expect(Object.fromEntries(Object.entries(singles).map(([year, rows]) => [year, rows.length]))).toEqual({
      2022: 1, 2023: 11, 2025: 1, 2026: 15,
    });
    expect(singles[2025]).toEqual(['Identify required surface — Correct surface']);
    expect(singles[2022]).toEqual(['Shade the display to show the power level at 80%.']);
  });

  // 2025 Q1(b): the scheme prints its ticks only in a picture, so the statement is the card's ask and the answer is
  // the scheme's own ticked row, after the reveal; the builder reads the tick and its description names it.
  it("a true-or-false the scheme ticks in a picture is answered by that picture", () => {
    const said = { i: 'False', ii: 'False', iii: 'True' };
    for (const [part, tick] of Object.entries(said)) {
      const card = authored.find(c => c.id === `jc-graphics-2025-cl-q1-b-${part}`)!;
      expect(card.questionChoices, card.id).toEqual(['True', 'False']);
      expect(figures[card.figureKey!]?.alt, card.id).toMatch(new RegExp(`\\(${part}\\): ${tick}\\.$`));
    }
  });

  // 2022 Q2(b): the same, but the scheme prints its ticks in black, not green; the builder's grid says "ink": "dark".
  it('a true-or-false the scheme ticks in black is read the same way', () => {
    const said = { i: 'True', ii: 'True', iii: 'False' };
    for (const [part, tick] of Object.entries(said)) {
      const card = authored.find(c => c.id === `jc-graphics-2022-cl-q2-b-${part}`)!;
      expect(card.questionChoices, card.id).toEqual(['True', 'False']);
      expect(figures[card.figureKey!]?.alt, card.id).toMatch(new RegExp(`\\(${part}\\): ${tick}\\.$`));
    }
  });

  // The scheme's finished drawing is the answer: it is drawn only after the reveal.
  it("the scheme's drawing is the answer, shown only after the reveal", () => {
    const keyed = authored.filter(card => card.figureKey);
    expect(keyed).toHaveLength(102);
    for (const card of keyed) {
      const figure = figures[card.figureKey!];
      expect(figure, card.id).toBeDefined();
      expect(figure.solution, card.id).toBe(true);
      expect(figure.questionRef, card.id).toBe(card.questionRef);
      expect(existsSync(resolve(ROOT, 'public', figure.src.replace(/^\//, ''))), figure.src).toBe(true);
    }
    expect(Object.keys(figures).sort()).toEqual(keyed.map(card => card.figureKey).sort());
  });

  // No picture is cut through its own print (desk, 16 Dec 2026): a drawing ends on white paper with its last line
  // whole. jc_graphics_edges.py cuts every question region out of the paper page and measures every answer picture,
  // and records what lies in its outermost pixels; print on an edge passes only for a picture that fills its crop,
  // looked at.
  it('no picture is cut through its own print', () => {
    const shown = new Set(authored.flatMap(card => [card.sourceMaterial, ...(card.additionalSourceMaterials ?? [])]
      .flatMap(source => source?.regions ?? [])
      .map(region => `${card.year} p${region.p} ${region.r.map(v => v.toFixed(3)).join(',')}`)));
    for (const card of authored) if (card.figureKey) shown.add(`answer ${card.figureKey}`);
    expect(shown.size).toBeGreaterThan(100);
    for (const key of shown) {
      expect(edges[key], `${key}: run scripts/markbank/authoring/jc_graphics_edges.py`).toBeDefined();
      expect(edges[key].fills || Object.keys(edges[key].edges).length === 0, `${key}: ${JSON.stringify(edges[key].edges)}`).toBe(true);
    }
  });

  // An introduction never points at a picture the card does not show (the desk's rule, 22 Dec 2026). The sitting names,
  // for every sentence of an introduction that points at a picture, the picture it is about; a card keeps the sentence
  // only when it carries that picture, or the same printed picture under another name (2023 Q1(b)(ii)'s clock to
  // measure is the clock Q1(b)(i) shows). 2022 Q3(b) onwards show neither the action camera's 3D model nor its LCD
  // panel, and 2024 Q4(b) onwards do not show the packaged helicopter, so those cards open without the sentence.
  it('an introduction points only at a picture the card shows', () => {
    const byId = (id: string) => authored.find(card => card.id === `jc-graphics-${id}`)!;
    const points = /\bshown\b|\bshows?\b|\bopposite\b|\bbelow\b|\babove\b|\bacross\b/i;
    const dir = resolve(ROOT, 'scripts/markbank/authoring/jc-graphics-sittings');
    let kept = 0;
    let left = 0;
    for (const year of Object.keys(SITTINGS).map(Number)) {
      const sit = JSON.parse(readFileSync(resolve(dir, `${year}.json`), 'utf8'));
      for (const [key, lines] of Object.entries(sit.stems) as [string, string[]][]) {
        const pointing = lines.filter(line => points.test(line));
        const pics: (string | null)[] = sit.stemPictures?.[key] ?? [];
        expect(pics.length, `${year} ${key}: name the picture of every pointing sentence`).toBe(pointing.length);
        if (!pointing.length) continue;
        const sources = sit.questions[key.match(/^q(\d+)/)![1]].sources;
        pointing.forEach((line, i) => {
          const pic = pics[i];
          if (pic === null) return;
          const same = Object.values(sources) as { p: number; box: number[]; title: string }[];
          const titles = same.filter(s => s.p === sources[pic].p && String(s.box) === String(sources[pic].box)).map(s => s.title);
          const ofQuestion = new RegExp(`^jc-graphics-${year}-cl-q${key.match(/^q(\d+)/)![1]}-`);
          for (const card of authored.filter(c => ofQuestion.test(c.id))) {
            const shows = [card.sourceMaterial, ...(card.additionalSourceMaterials ?? [])].some(s => titles.includes(s?.title ?? ''));
            const opens = (card.stem ?? '').split('\n').includes(line);
            if (opens) kept++;
            else if (!shows) left++;
            if (opens) expect(shows, `${card.id}: "${line}" points at ${pic}`).toBe(true);
          }
        });
      }
    }
    expect(kept).toBeGreaterThan(40);
    expect(left).toBeGreaterThan(0);
    expect(byId('2022-cl-q3-b').stem).toBeUndefined();
    expect(byId('2022-cl-q3-a').stem).toContain('Shown below is a 3D model of an action camera.');
    expect(byId('2024-cl-q4-c').stem).not.toContain('The image across shows a toy helicopter');
    expect(byId('2024-cl-q4-c').stem).toContain('The body of the helicopter is based on an ellipse.');
    expect(byId('2024-cl-q3-d-i').stem).not.toContain('Shown below is the plan and incomplete elevation');
    expect(byId('2023-cl-q1-b-ii').stem).toContain('Shown below is a clock based on a regular polygon.');
  });

  // The specification's 37 learning outcomes are the original saved topics: jc-graphics-<strand>-<outcome>,
  // numbered as printed. Every card of every sitting is filed under exactly one of them; no placeholder is left.
  it('every built card is the authored card, preserving its printed outcome alongside the reviewed Atlas topic', async () => {
    const built = await loadCards('jc-graphics', 'common');
    expect(built.map(card => card.id).sort()).toEqual(authored.map(card => card.id).sort());
    const printed = [
      ...Array.from({ length: 12 }, (_, i) => `jc-graphics-1-${i + 1}`),
      ...Array.from({ length: 13 }, (_, i) => `jc-graphics-2-${i + 1}`),
      ...Array.from({ length: 12 }, (_, i) => `jc-graphics-3-${i + 1}`),
    ];
    expect(Object.keys(filings.previous)).toEqual(printed);
    expect(new Set(authored.map(card => card.year))).toEqual(new Set([2022, 2023, 2024, 2025, 2026]));
    for (const card of authored) {
      const topics = [card.topicId, ...(card.additionalTopicIds ?? [])];
      expect(topics.length, card.id).toBe(1);
      expect(printed.includes(topics[0]), card.id).toBe(true);
      expectSavedTopics(filings, card.id, topics);
    }
  });
});

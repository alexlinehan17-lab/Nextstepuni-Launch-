/**
 * @license
 * SPDX-License-Identifier: Apache-2.0
 *
 * Junior Cycle Engineering in Mark Bank (jc/terminals/engineering.md, 16 Dec 2026).
 *
 * One Common Level paper a sitting, 120 marks in four questions, every question answered. The cards are written by
 * scripts/markbank/authoring/jc_engineering_cards.py, which refuses any card whose words are not the paper's or whose
 * rows are not the scheme's; this pins what it wrote, so a sitting that loses a part or a mark, shows the scheme's
 * drawing before the reveal, or cuts a picture through its own print fails here.
 */
import { expectSavedTopics } from './helpers/authoredTopics';
import { describe, expect, it } from 'vitest';
import { existsSync, readFileSync } from 'node:fs';
import { resolve } from 'node:path';
import { JUNIOR_DECKS } from '../components/MarkBank/cards/juniorDecks';
import { JUNIOR_SUBJECTS, loadCards } from '../components/MarkBank/deck';
import { stemKeepsPrintedBreaks } from '../components/MarkBank/stemText';

const ROOT = resolve(__dirname, '..');
const SUBJECT = 'jc-engineering';
type Region = { p: number; r: number[] };
type Authored = {
  id: string; year: number; section: string; questionRef: string; totalMarks: number; topicId: string;
  additionalTopicIds?: string[]; questionChoices?: string[]; figureKey?: string; questionFigureKey?: string;
  stem?: string; questionText: string; partChoices?: { part: string; options: string[] }[]; practiceNotes?: string[];
  sourceMaterial?: { title?: string; regions?: Region[] }; additionalSourceMaterials?: { title?: string; regions?: Region[] }[];
  rows?: { id: string; kind: string; marks: number; permittedMarks?: number[]; contextNote?: string }[];
};
type Figure = { src: string; solution?: boolean; questionRef: string; year: number; alt?: string };
const authored: Authored[] = JSON.parse(readFileSync(resolve(ROOT, `scripts/markbank/authored/${SUBJECT}.json`), 'utf8'));
const filings = JSON.parse(readFileSync(resolve(ROOT, `scripts/atlas-model/filings/${SUBJECT}.json`), 'utf8'));
const figures: Record<string, Figure> = JSON.parse(readFileSync(resolve(ROOT, `components/MarkBank/figures-${SUBJECT}.json`), 'utf8'));
const edges: Record<string, { edges: Record<string, number>; fills: boolean }> = JSON.parse(
  readFileSync(resolve(ROOT, `scripts/markbank/authoring/${SUBJECT}-sittings/edges.json`), 'utf8'));
const byId = (id: string) => authored.find(card => card.id === `${SUBJECT}-${id}`)!;

// The scheme's total for each question, as its outline prints them ("Question 1 (26 marks)").
const SITTINGS: Record<number, { cards: number; questions: number[] }> = {
  2026: { cards: 57, questions: [26, 32, 31, 31] },
  2025: { cards: 51, questions: [29, 29, 35, 27] },
  2024: { cards: 48, questions: [29, 32, 31, 28] },
  2023: { cards: 51, questions: [30, 35, 25, 30] },
  2022: { cards: 45, questions: [25, 32, 37, 26] },
};

describe('Junior Cycle Engineering deck', () => {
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
  // 2026 Q1(b)(ii) asks a property "of the selected wristband material", the one circled in Q1(b)(i), and 2026
  // Q3(d)(ii) draws the symbol for "the named logic gate", the one named in Q3(d)(i). 2025 Q1(a)(ii) gives a reason
  // for "your chosen material", named in Q1(a)(i), and 2025 Q2(e)(ii) explains "the material you selected in (e)(i)".
  // 2024 Q1(e)(ii) bends Part X, whose material Q1(e)(i) chooses, and 2024 Q2(e)(ii)–(iii) give the material and
  // finish of "this storage unit", the one designed in Q2(e)(i); 2024 Q4(c)(iii) names "two other heat treatment
  // processes", other than the one (c)(ii) gives (desk, 17 Dec 2026). 2023 Q2(d)(ii) names the material of "the base"
  // (d)(i) designs, Q4(a)(iv) gives an application of "the mechanism selected" in (a)(iii), Q4(b)(iii) draws "this
  // logic gate", named in (b)(ii), and Q4(e)(iv) works out a speed with "the correct gear ratio" ticked in (e)(iii).
  // 2022 Q3(b)(iii) draws the symbol for "this logic gate", named in (b)(ii).
  const JOINED: Record<string, string> = {
    'jc-engineering-2022-cl-q3-b-ii-iii': '2022 CL Q3(b)(ii)–(iii)',
    'jc-engineering-2023-cl-q2-d-i-ii': '2023 CL Q2(d)(i)–(ii)',
    'jc-engineering-2023-cl-q4-a-iii-iv': '2023 CL Q4(a)(iii)–(iv)',
    'jc-engineering-2023-cl-q4-b-ii-iii': '2023 CL Q4(b)(ii)–(iii)',
    'jc-engineering-2023-cl-q4-e-iii-iv': '2023 CL Q4(e)(iii)–(iv)',
    'jc-engineering-2024-cl-q1-e-i-ii': '2024 CL Q1(e)(i)–(ii)',
    'jc-engineering-2024-cl-q2-e-i-ii-iii': '2024 CL Q2(e)(i)–(iii)',
    'jc-engineering-2024-cl-q4-c-ii-iii': '2024 CL Q4(c)(ii)–(iii)',
    'jc-engineering-2025-cl-q1-a-i-ii': '2025 CL Q1(a)(i)–(ii)',
    'jc-engineering-2025-cl-q2-e-i-ii': '2025 CL Q2(e)(i)–(ii)',
    'jc-engineering-2026-cl-q1-b-i-ii': '2026 CL Q1(b)(i)–(ii)',
    'jc-engineering-2026-cl-q3-d-i-ii': '2026 CL Q3(d)(i)–(ii)',
  };
  it('ids and citations name one printed part each, or a listed join', () => {
    for (const card of authored) {
      if (card.id in JOINED) {
        expect(card.questionRef, card.id).toBe(JOINED[card.id]);
        continue;
      }
      expect(card.id, card.id).toMatch(/^jc-engineering-\d{4}-cl-q[1-5](?:-[a-h])?(?:-[iv]+)?$/);
      expect(card.questionRef, card.id).toMatch(/^\d{4} CL Q[1-5](?:\([a-h]\))?(?:\([iv]+\))?$/);
    }
    expect(authored.filter(card => card.id in JOINED).map(card => card.id).sort()).toEqual(Object.keys(JOINED).sort());
  });

  it('a printed choice is offered as printed', () => {
    const choices = Object.fromEntries(authored.filter(card => card.questionChoices).map(card => [card.id, card.questionChoices]));
    expect(choices).toEqual({
      'jc-engineering-2022-cl-q2-c-i': ['Aluminium', 'Silicone', 'Carbon', 'Lead'],
      'jc-engineering-2022-cl-q2-d-i': ['Ferrous metal', 'Non-ferrous metal'],
      'jc-engineering-2023-cl-q1-e-i': ['Load', 'Fulcrum', 'Effort'],
      'jc-engineering-2023-cl-q2-c-iii': ['Iron and carbon', 'Copper and zinc', 'Iron and chromium'],
      'jc-engineering-2023-cl-q2-e-ii': ['Ferrous metal', 'Non-ferrous metal'],
      'jc-engineering-2023-cl-q4-b-i': ['Input device', 'Output device', 'Process device'],
      'jc-engineering-2023-cl-q4-d-iii': ['Copper and tin', 'Lead and tin', 'Copper and zinc', 'Iron and carbon'],
      'jc-engineering-2025-cl-q1-c-iii': ['Compression Force', 'Tension Force', 'Shear Force'],
      'jc-engineering-2025-cl-q3-c-i': ['Acrylic', 'Copper', 'Alloy Steel', 'Lead'],
      'jc-engineering-2025-cl-q4-c-iii': ['Electrical energy to chemical energy', 'Mechanical energy to electrical energy', 'Kinetic energy to mechanical energy'],
      'jc-engineering-2025-cl-q4-d-i': ['Increased driven pulley speed', 'Decreased driven pulley speed'],
      'jc-engineering-2026-cl-q1-e-i': ['2.0 mm', '5.0 mm', '6.5 mm', '4.2 mm'],
      'jc-engineering-2026-cl-q2-f-i': ['Bevel Gears', 'Simple Gear Train', 'Compound Gear Train'],
      'jc-engineering-2026-cl-q2-f-iv': ['1000 RPM', '10 RPM', '100 RPM'],
    });
  });

  // A table the scheme fills in only in its picture: each row takes the paper's printed options as its buttons, rows
  // "1", "2", ... (release 5), and the answer is the scheme's own table, after the reveal, whose description names
  // the scheme's answer for every row. 2026 Q1(b)(i) circles one of three printed materials and is joined to (ii);
  // 2025 Q2(e)(i) ticks one of three printed polymers and is joined to (ii).
  it('a table the scheme fills in a picture is answered by that picture', () => {
    const said: Record<string, RegExp> = {
      '2022-cl-q3-e-i': /On\/Off Switch: 6\. Capacitor: 1\. LED: 2\. Transistor: 4\. Resistor: 3\. Printed Circuit Board: 5\.$/,
      '2022-cl-q4-a': /properties: Lamination\..*friction: Bearing\..*nut is applied: Washer\.$/,
      '2023-cl-q3-a': /power: Hybrid vehicle\..*vehicle: Cargo\..*period: Carbon footprint\..*electrical power: Solar power\.$/,
      '2024-cl-q2-a': /Hawk-Eye camera: Input\. Viewing screen: Output\. Triangulation metric software: Process\.$/,
      '2024-cl-q4-a-i': /Kinetic Energy to Electrical Energy: 1\) Wind Turbines\..*Light Energy to Electrical Energy: 3\) Solar Panels\..*Chemical Energy to Electrical Energy: 2\) Battery operated devices\.$/,
      '2025-cl-q3-a': /pass through: Transparency\..*wear: Hardness\..*compressed: Elasticity\..*impact: Toughness\.$/,
      '2026-cl-q3-a': /environment: Sensor\..*digital data: SD Card\..*through it: LED\..*visual form: Visual Display Unit\.$/,
      '2026-cl-q4-b-iii': /headlight: Output\. Push-button ignition: Input\. Anti-theft alarm: Output\.$/,
    };
    const heads: Record<string, string[]> = {
      '2022-cl-q3-e-i': ['1', '2', '3', '4', '5', '6'],
      '2022-cl-q4-a': ['Washer', 'Lamination', 'Bearing'],
      '2023-cl-q3-a': ['Solar power', 'Cargo', 'Hybrid vehicle', 'Carbon footprint'],
      '2024-cl-q2-a': ['Input', 'Process', 'Output'],
      '2024-cl-q4-a-i': ['1) Wind Turbines', '2) Battery operated devices', '3) Solar Panels'],
      '2025-cl-q3-a': ['Hardness', 'Toughness', 'Transparency', 'Elasticity'],
      '2026-cl-q3-a': ['LED', 'Sensor', 'Visual Display Unit', 'SD Card'],
      '2026-cl-q4-b-iii': ['Input', 'Output'],
    };
    for (const [id, options] of Object.entries(heads)) {
      const card = byId(id);
      expect(card.questionChoices, id).toBeUndefined();
      expect(figures[card.figureKey!]?.alt, id).toMatch(said[id]);
      const rows = card.rows!.length;
      expect(card.partChoices, id).toEqual(Array.from({ length: rows }, (_, i) => ({ part: String(i + 1), options })));
      expect(card.questionText.split('\n').filter((_, i) => i % (options.length + 1) > 0), id)
        .toEqual(Array.from({ length: rows }, () => options).flat());
    }
    expect(byId('2026-cl-q1-b-i-ii').partChoices).toEqual([
      { part: 'b-i', options: ['Silicone', 'Acrylic', 'Bakelite'] }, { part: 'b-ii', options: [] },
    ]);
    expect(byId('2025-cl-q2-e-i-ii').partChoices).toEqual([
      { part: 'e-i', options: ['Acrylic', 'Polyethylene', 'Bakelite'] }, { part: 'e-ii', options: [] },
    ]);
    // 2023 Q4(a)(iii) rings one of four printed mechanisms and Q4(e)(iii) ticks one of three gear ratios.
    expect(byId('2023-cl-q4-a-iii-iv').partChoices).toEqual([
      { part: 'a-iii', options: ['Pulley and belt', 'Crank and slider', 'Ratchet and pawl', 'Rack and pinion'] },
      { part: 'a-iv', options: [] },
    ]);
    expect(byId('2023-cl-q4-e-iii-iv').partChoices).toEqual([
      { part: 'e-iii', options: ['1:2', '2:1', '1:4'] }, { part: 'e-iv', options: [] },
    ]);
    expect(authored.filter(card => card.partChoices).map(card => card.id.replace(`${SUBJECT}-`, '')).sort())
      .toEqual(['2023-cl-q4-a-iii-iv', '2023-cl-q4-e-iii-iv', '2025-cl-q2-e-i-ii', '2026-cl-q1-b-i-ii',
        ...Object.keys(heads)].sort());
    expect(authored.filter(card => card.practiceNotes)).toEqual([]);  // 2026 and 2025 ask for no notes and sketches
  });

  // Engineering's stems are the paper's printed lines, one a line, so the card keeps them.
  it("keeps the paper's line breaks in a stem", () => {
    expect(stemKeepsPrintedBreaks(SUBJECT)).toBe(true);
  });

  // A card never opens with a sentence that points at a picture it does not carry (the desk's ruling, 22 Dec 2026).
  // The sitting names the picture each pointing sentence is about (or the pictures that each show it: 2022 Q1(b)'s
  // fork is printed again in (ii)'s drawing box), and the sentence stays only on a card showing one of them. 2023
  // Q4(b)(ii)-(iii) shows the logic diagram, not the barrier, so it keeps "The barrier will only lift ..." alone.
  it('an introduction points only at a picture the card shows', () => {
    const dir = resolve(ROOT, `scripts/markbank/authoring/${SUBJECT}-sittings`);
    const points = /\bshown\b|\bshows?\b|\bopposite\b|\bbelow\b|\babove\b|\bpictured\b|\bimages?\b|\bphotographs?\b/i;
    let checked = 0;
    for (const year of Object.keys(SITTINGS).map(Number)) {
      const sit = JSON.parse(readFileSync(resolve(dir, `${year}.json`), 'utf8'));
      for (const [key, lines] of Object.entries(sit.stems) as [string, string[]][]) {
        const named = sit.stemPictures?.[key] as string | string[] | undefined;
        const pointing = lines.filter(line => points.test(line));
        if (!pointing.length) continue;
        expect(named, `${year} ${key} points at a picture it does not name`).toBeDefined();
        const sources = sit.questions[key.match(/^q(\d+)/)![1]].sources;
        const shown = ([] as string[]).concat(named!).map(pic => sources[pic].title as string);
        for (const line of pointing) {
          for (const card of authored.filter(c => c.year === year && c.stem?.split('\n').includes(line))) {
            const titles = [card.sourceMaterial, ...(card.additionalSourceMaterials ?? [])].map(source => source?.title);
            expect(shown.some(title => titles.includes(title)), `${card.id}: "${line}"`).toBe(true);
            checked++;
          }
        }
      }
    }
    expect(checked).toBeGreaterThan(50);
    expect(byId('2023-cl-q4-b-ii-iii').stem).toBe('Engineering electronic control systems are frequently used at car '
      + 'parking facilities in towns and cities.\n\nThe barrier will only lift when the vehicle is detected and the keypad is used.');
    expect(byId('2023-cl-q4-b-i').stem).toContain('The automated barrier system shown uses a digital logic gate.');
    expect(byId('2022-cl-q1-b-ii').stem).toContain('The fork shown');
    for (const id of ['2022-cl-q4-d-ii', '2023-cl-q1-c-iii', '2023-cl-q2-b-i', '2023-cl-q2-b-ii', '2023-cl-q2-c-i', '2025-cl-q3-f-iii']) {
      expect(byId(id).stem, id).toBeUndefined();
    }
  });

  // The scheme's own drawing or table is the answer: it is drawn only after the reveal. Engineering's labelled
  // pictures (letters, numbers, arrows) are the paper's own sources, shown whole with their labels.
  it("the scheme's picture is the answer, shown only after the reveal", () => {
    const keyed = authored.filter(card => card.figureKey);
    expect(keyed.map(card => card.id.replace(`${SUBJECT}-`, '')).sort()).toEqual([
      '2022-cl-q1-b-ii', '2022-cl-q2-a', '2022-cl-q3-b-ii-iii', '2022-cl-q3-d', '2022-cl-q3-e-i', '2022-cl-q3-e-ii',
      '2022-cl-q4-a', '2022-cl-q4-d-ii', '2022-cl-q4-e',
      '2023-cl-q2-c-iv', '2023-cl-q2-d-i-ii', '2023-cl-q2-e-iv', '2023-cl-q3-a', '2023-cl-q3-c-ii', '2023-cl-q3-e',
      '2023-cl-q4-b-ii-iii', '2023-cl-q4-c-i',
      '2024-cl-q1-e-iv', '2024-cl-q2-a', '2024-cl-q2-d-ii', '2024-cl-q2-e-i-ii-iii', '2024-cl-q3-c-i', '2024-cl-q3-d-ii',
      '2024-cl-q4-a-i',
      '2025-cl-q1-d-ii', '2025-cl-q2-f-ii', '2025-cl-q3-a', '2025-cl-q3-g-ii', '2025-cl-q3-g-iii',
      '2025-cl-q4-a-ii', '2025-cl-q4-b-i',
      '2026-cl-q2-c-iii', '2026-cl-q2-e-v', '2026-cl-q3-a', '2026-cl-q3-d-i-ii', '2026-cl-q3-f',
      '2026-cl-q4-a-ii', '2026-cl-q4-b-iii', '2026-cl-q4-e-i',
    ]);
    for (const card of keyed) {
      const figure = figures[card.figureKey!];
      expect(figure, card.id).toBeDefined();
      expect(figure.solution, card.id).toBe(true);
      expect(figure.questionRef, card.id).toBe(card.questionRef);
      expect(existsSync(resolve(ROOT, 'public', figure.src.replace(/^\//, ''))), figure.src).toBe(true);
    }
    expect(authored.filter(card => card.questionFigureKey)).toEqual([]);
    expect(Object.keys(figures).sort()).toEqual(keyed.map(card => card.figureKey!).sort());
    // The matches are lines in the scheme's picture; its description names each one.
    expect(figures[byId('2026-cl-q4-a-ii').figureKey!].alt).toMatch(/Brainstorming: 2\. Manufacturing: 1\. Working Drawings: 4\. Testing: 3\.$/);
    expect(figures[byId('2026-cl-q3-f').figureKey!].alt).toMatch(/3, 4, 1, 2\.$/);
    expect(figures[byId('2025-cl-q4-b-i').figureKey!].alt).toMatch(/Resistor: 2\. Transistor: 5\. DC Generator: 1\. Light Emitting Diode: 3\.$/);
    expect(figures[byId('2025-cl-q3-g-ii').figureKey!].alt).toMatch(/Input 1 1 and Input 2 1: Output 1\.$/);
    expect(figures[byId('2025-cl-q3-g-iii').figureKey!].alt).toMatch(/Input 0: Output 1\. Input 1: Output 0\.$/);
    expect(figures[byId('2023-cl-q3-e').figureKey!].alt).toMatch(/Wind energy: 4,.*Geothermal energy: 3,.*Hydro energy: 2,.*Biomass energy: 1,/);
    expect(figures[byId('2023-cl-q4-b-ii-iii').figureKey!].alt).toMatch(/Input 1 0 and Input 2 1: Output 0\. Input 1 1 and Input 2 1: Output 1\.$/);
    expect(figures[byId('2022-cl-q3-b-ii-iii').figureKey!].alt).toMatch(/Input 1 0 and Input 2 1: Output 1\. Input 1 1 and Input 2 1: Output 1\. Input 1 0 and Input 2 0: Output 0\.$/);
    expect(figures[byId('2022-cl-q2-a').figureKey!].alt).toMatch(/Henry Ford: an Irish-American.*Steve Jobs: an American inventor/);
    expect(figures[byId('2022-cl-q4-d-ii').figureKey!].alt).toMatch(/rings the first product, the electric socket, and the fourth, the saucepan handle/);
    expect(figures[byId('2024-cl-q3-d-ii').figureKey!].alt).toMatch(/Input A 1, Input B 0, Input C 1: Output 1\..*Input A 1, Input B 1, Input C 1: Output 1\.$/);
  });

  // A drawing the scheme marks with one sum of three or more is judged as a whole, so any whole mark up to that sum
  // may be given (desk rule, 16 Dec 2026); a matching marked one mark a match moves in ones as the scheme does.
  it('a drawing marked as one sum takes any whole mark up to it', () => {
    const steps = (id: string) => byId(id).rows!.map(row => row.permittedMarks);
    expect(steps('2026-cl-q2-e-v')).toEqual([[0, 1, 2, 3, 4]]);        // "Rendered sketch @ 4 marks"
    expect(steps('2026-cl-q4-e-i')).toEqual([[0, 1, 2, 3, 4, 5]]);     // "Rendered sketch @ 5 marks"
    expect(steps('2026-cl-q3-f')).toEqual([[0, 1, 2, 3, 4]]);          // "Match @ 4 x 1 mark"
    expect(steps('2026-cl-q4-a-ii')).toEqual([[0, 1, 2, 3]]);          // "Match three @ 1 mark each"
    expect(steps('2025-cl-q1-d-ii')).toEqual([[0, 1, 2, 3, 4]]);       // "Circuit @ 4 marks"
    expect(steps('2025-cl-q2-f-ii')).toEqual([[0, 1, 2, 3, 4, 5]]);    // "Design and rendered sketch", 5 marks
    expect(steps('2025-cl-q3-g-ii')).toEqual([[0, 1, 2, 3, 4]]);       // "Complete table @ 4 marks", four rows
    expect(steps('2025-cl-q3-g-iii')).toEqual([[0, 1, 2]]);            // "Complete table @ 2 marks", two rows
    expect(steps('2025-cl-q4-a-ii')).toEqual([[0, 1, 2, 3, 4, 5]]);    // "Design and rendered sketch", 5 marks
    expect(steps('2025-cl-q4-b-i')).toEqual([[0, 1, 2, 3, 4]]);        // "Match four @ 1 mark each"
    expect(steps('2024-cl-q1-e-iv')).toEqual([[0, 1, 2, 3]]);          // "Draw Elevation @ 3 marks"
    expect(steps('2023-cl-q2-c-iv')).toEqual([[0, 1, 2, 3]]);          // "Match @ 1 mark each", three signs
    expect(steps('2023-cl-q2-d-i-ii')[0]).toEqual([0, 1, 2, 3, 4]);    // "Design & sketch @ 4 marks"
    expect(steps('2023-cl-q2-e-iv')).toEqual([[0, 1, 2, 3]]);          // "Correct colour @ 1 mark each", three terminals
    expect(steps('2023-cl-q3-c-ii')).toEqual([[0, 1, 2]]);             // "Two labels @ 1 mark each"
    expect(steps('2023-cl-q3-e')).toEqual([[0, 2, 4, 6]]);             // "Match three sources @ 6 marks", 2 a match
    expect(steps('2023-cl-q4-b-ii-iii').filter(Boolean)).toEqual([[0, 1, 2, 3]]);  // "Complete table @ 3 marks", three rows
    expect(steps('2023-cl-q4-c-i')).toEqual([[0, 1, 2, 3]]);           // "Design & sketch @ 3 marks"
    expect(steps('2024-cl-q2-e-i-ii-iii')[0]).toEqual([0, 1, 2, 3]);   // "Design and Sketch @ 3 marks"
    expect(steps('2024-cl-q3-c-i')).toEqual([[0, 1, 2, 3]]);           // "Rendered sketch @ 3 marks"
    // A sum printed once for two answers is one row, the answers shown under it as guidance (desk, 22 Dec 2026).
    expect(steps('2023-cl-q1-b-ii')).toEqual([[0, 1, 2, 3]]);          // "Two properties @ 3 marks"
    expect(byId('2023-cl-q1-b-ii').rows![0].contextNote).toBe(
      'Stainless steel has good resistance to Corrosion.\nStainless is a very strong, durable material With good resistance to wear.');
    expect(steps('2022-cl-q1-b-ii')).toEqual([[0, 1, 2, 3]]);          // "Draw @ 3 marks"
    expect(steps('2022-cl-q2-a')).toEqual([[0, 1, 2]]);                // "Match @ 1 mark + 1 mark"
    expect(steps('2022-cl-q3-b-ii-iii').filter(Boolean)).toEqual([[0, 1, 2, 3]]);  // "Complete table @ 3 marks", three rows
    expect(steps('2022-cl-q3-d')).toEqual([[0, 1, 2, 3], [0, 1, 2, 3]]);  // "Design @ 3 marks, Rendered sketch @ 3 marks"
    expect(steps('2022-cl-q3-e-ii')).toEqual([[0, 1, 2]]);             // "Symbol @ 2 marks"
    expect(steps('2022-cl-q4-d-ii')).toEqual([[0, 1, 2]]);             // two products, "1 mark" each
    expect(steps('2022-cl-q4-e').filter(Boolean)).toEqual([[0, 1, 2, 3]]);  // "Diagram @ 3 marks"
    expect(steps('2024-cl-q3-d-ii')).toEqual([[0, 1, 2, 3, 4]]);       // "Complete truth table @ 4 marks", four rows
    const stepped = authored.flatMap(card => (card.rows ?? []).filter(row => row.permittedMarks).map(() => card.id));
    expect(stepped.sort()).toEqual([
      '2022-cl-q1-b-ii', '2022-cl-q2-a', '2022-cl-q3-b-ii-iii', '2022-cl-q3-d', '2022-cl-q3-d', '2022-cl-q3-e-ii',
      '2022-cl-q4-d-ii', '2022-cl-q4-e', '2023-cl-q1-b-ii',
      '2023-cl-q2-c-iv', '2023-cl-q2-d-i-ii', '2023-cl-q2-e-iv', '2023-cl-q3-c-ii', '2023-cl-q3-e',
      '2023-cl-q4-b-ii-iii', '2023-cl-q4-c-i',
      '2024-cl-q1-e-iv', '2024-cl-q2-e-i-ii-iii', '2024-cl-q3-c-i', '2024-cl-q3-d-ii',
      '2025-cl-q1-d-ii', '2025-cl-q2-f-ii', '2025-cl-q3-g-ii', '2025-cl-q3-g-iii', '2025-cl-q4-a-ii', '2025-cl-q4-b-i',
      '2026-cl-q2-e-v', '2026-cl-q3-f', '2026-cl-q4-a-ii', '2026-cl-q4-e-i',
    ].map(id => `${SUBJECT}-${id}`));
  });

  // No picture is cut through its own print (desk, 16 Dec 2026): a picture ends on white paper with its last line
  // whole and no neighbouring print in it. jc_engineering_edges.py cuts every region out of the paper page and
  // measures every picture, and records what lies in its outermost pixels.
  it('no picture is cut through its own print', () => {
    const shown = new Set(authored.flatMap(card => [card.sourceMaterial, ...(card.additionalSourceMaterials ?? [])]
      .flatMap(source => source?.regions ?? [])
      .map(region => `${card.year} p${region.p} ${region.r.map(v => v.toFixed(3)).join(',')}`)));
    for (const card of authored) {
      if (card.figureKey) shown.add(`answer ${card.figureKey}`);
    }
    expect(shown.size).toBeGreaterThan(30);
    for (const key of shown) {
      expect(edges[key], `${key}: run scripts/markbank/authoring/jc_engineering_edges.py`).toBeDefined();
      expect(edges[key].fills || Object.keys(edges[key].edges).length === 0, `${key}: ${JSON.stringify(edges[key].edges)}`).toBe(true);
    }
  });

  // The specification's 36 learning outcomes are the original saved topics: jc-engineering-<strand>-<outcome>,
  // numbered as printed. Every card of every sitting is filed under exactly one of them; no placeholder is left.
  it('every built card is the authored card, preserving its printed outcome alongside the reviewed Atlas topic', async () => {
    const built = await loadCards(SUBJECT, 'common');
    expect(built.map(card => card.id).sort()).toEqual(authored.map(card => card.id).sort());
    const printed = [
      ...Array.from({ length: 13 }, (_, i) => `jc-engineering-1-${i + 1}`),
      ...Array.from({ length: 12 }, (_, i) => `jc-engineering-2-${i + 1}`),
      ...Array.from({ length: 11 }, (_, i) => `jc-engineering-3-${i + 1}`),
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

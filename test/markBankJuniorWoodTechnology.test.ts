/**
 * @license
 * SPDX-License-Identifier: Apache-2.0
 *
 * Junior Cycle Wood Technology in Mark Bank (jc/terminals/wood.md, 16 Dec 2026).
 *
 * One Common Level paper a sitting, 120 marks in four questions (five in 2024), every question answered. The cards are written by
 * scripts/markbank/authoring/jc_wood_technology_cards.py, which refuses any card whose words are not the paper's or
 * whose rows are not the scheme's; this pins what it wrote, so a sitting that loses a part or a mark, shows the
 * scheme's sketch before the reveal, or cuts a picture through its own print fails here.
 */
import { expectSavedTopics } from './helpers/authoredTopics';
import { describe, expect, it } from 'vitest';
import { existsSync, readFileSync } from 'node:fs';
import { resolve } from 'node:path';
import { JUNIOR_DECKS } from '../components/MarkBank/cards/juniorDecks';
import { JUNIOR_SUBJECTS, loadCards } from '../components/MarkBank/deck';
import { stemKeepsPrintedBreaks } from '../components/MarkBank/stemText';
import { woodTechnologyTickRowTraces } from '../scripts/markbank/woodTechnologyScheme.mjs';
import type { CardFigure, SecPointCard } from '../types/markBank';

const ROOT = resolve(__dirname, '..');
const SUBJECT = 'jc-wood-technology';
type Region = { p: number; r: number[] };
type Authored = {
  id: string; year: number; section: string; questionRef: string; totalMarks: number; topicId: string;
  additionalTopicIds?: string[]; questionChoices?: string[]; figureKey?: string; questionFigureKey?: string;
  stem?: string; questionText: string; partChoices?: { part: string; options: string[] }[]; practiceNotes?: string[];
  labelKey?: { letter: string; meaning: string }[];
  sourceMaterial?: { title?: string; regions?: Region[] }; additionalSourceMaterials?: { title?: string; regions?: Region[] }[];
  rows?: { id: string; kind: string; verbatim: string; marks: number; ask?: boolean; permittedMarks?: number[] }[];
};
type Figure = { src: string; solution?: boolean; questionRef: string; year: number; alt?: string; lettersVisible?: string[] };
const authored: Authored[] = JSON.parse(readFileSync(resolve(ROOT, `scripts/markbank/authored/${SUBJECT}.json`), 'utf8'));
const filings = JSON.parse(readFileSync(resolve(ROOT, `scripts/atlas-model/filings/${SUBJECT}.json`), 'utf8'));
const figures: Record<string, Figure> = JSON.parse(readFileSync(resolve(ROOT, `components/MarkBank/figures-${SUBJECT}.json`), 'utf8'));
const edges: Record<string, { edges: Record<string, number>; fills: boolean }> = JSON.parse(
  readFileSync(resolve(ROOT, `scripts/markbank/authoring/${SUBJECT}-sittings/edges.json`), 'utf8'));

// The scheme's total for each question, as it prints them ("Question 1 Total 34 marks").
const SITTINGS: Record<number, { cards: number; questions: number[] }> = {
  2022: { cards: 31, questions: [26, 32, 34, 28] },
  2023: { cards: 31, questions: [29, 28, 30, 33] },
  2024: { cards: 30, questions: [27, 22, 22, 22, 27] },
  2025: { cards: 35, questions: [31, 26, 27, 36] },
  2026: { cards: 36, questions: [34, 31, 33, 22] },
};

describe('Junior Cycle Wood Technology deck', () => {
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

  // Every later part leans only on printed pictures and lead-ins, which its card carries, except the parts joined
  // here: 2024 Q3(e) prepares the wood "for your chosen finish", the finish chosen in Q3(d) (desk, 16 Dec 2026), and
  // 2022 Q2(a)(ii) recommends a board "from above", one of the two named in Q2(a)(i).
  const JOINED: Record<string, string> = {
    'jc-wood-technology-2022-cl-q2-a-i-ii': '2022 CL Q2(a)(i)–(ii)',
    'jc-wood-technology-2024-cl-q3-d-e': '2024 CL Q3(d)–(e)',
  };
  it('ids and citations name one printed part each, or a listed join', () => {
    for (const card of authored) {
      if (card.id in JOINED) {
        expect(card.questionRef, card.id).toBe(JOINED[card.id]);
        continue;
      }
      expect(card.id, card.id).toMatch(/^jc-wood-technology-\d{4}-cl-q[1-5](?:-[a-h])?(?:-[iv]+)?$/);
      expect(card.questionRef, card.id).toMatch(/^\d{4} CL Q[1-5](?:\([a-h]\))?(?:\([iv]+\))?$/);
    }
    expect(authored.filter(card => card.id in JOINED).map(card => card.id).sort()).toEqual(Object.keys(JOINED).sort());
  });

  it('a printed choice is offered as printed', () => {
    const choices = Object.fromEntries(authored.filter(card => card.questionChoices).map(card => [card.id, card.questionChoices]));
    expect(choices).toEqual({
      'jc-wood-technology-2022-cl-q1-d-ii': ['Slot', 'Pozidriv'],
      'jc-wood-technology-2022-cl-q4-a-ii': ['Rotary cut', 'Flat slicing'],
      'jc-wood-technology-2023-cl-q3-a': ['Chamfer', 'Gauge'],
      'jc-wood-technology-2024-cl-q5-a-i': ['Veneer', 'Star shake'],
      'jc-wood-technology-2025-cl-q2-a': ['Waney edge', 'Broken edge'],
      'jc-wood-technology-2026-cl-q4-a': ['Intarsia', 'Laminating'],
    });
  });

  // 2025 Q2(a), 2024 Q5(a)(i) and 2022 Q4(a)(ii): the scheme ticks its answer inside its picture and prints no words
  // for it, so the choices are the paper's buttons, the card's one row names the ticked line (refile batch 5, 23 Dec
  // 2026), and the scheme's ticked box, whose description names the same line, is shown after the reveal. 2023 Q3(a)
  // also asks for a reason: the ticked name is its first button and the reason follows it.
  it('a choice the scheme ticks in a picture names the ticked line, answered by that picture', () => {
    for (const [id, ticked] of [['jc-wood-technology-2025-cl-q2-a', 'Waney edge'], ['jc-wood-technology-2024-cl-q5-a-i', 'Star shake'], ['jc-wood-technology-2023-cl-q3-a', 'Chamfer'], ['jc-wood-technology-2022-cl-q4-a-ii', 'Rotary cut']] as const) {
      const card = authored.find(c => c.id === id)!;
      expect(figures[card.figureKey!]?.alt, id).toContain(`ticks ${ticked}.`);
      expect(card.questionChoices, id).toContain(ticked);
      expect(card.rows![0], id).toMatchObject({ kind: 'point', verbatim: ticked, marks: 1 });
      expect(card.rows!.some(row => row.ask), id).toBe(false);
    }
  });

  // The scheme prints its ticks only in a picture, so each row of the table names the column the scheme ticks
  // against it (refile batch 5, 23 Dec 2026: "Manufactured boards grow naturally — False"), and the answer is the
  // scheme's own ticked table, after the reveal; the builder reads each tick off the picture and its description
  // names the same one.
  it('a tick table the scheme ticks in a picture names each row\'s ticked column, answered by that picture', () => {
    const said: Record<string, RegExp> = {
      'jc-wood-technology-2022-cl-q2-a-iii': /sheet sizes: True\..*very stable: True\..*grow naturally: False\..*natural defects: True\.$/,
      'jc-wood-technology-2022-cl-q3-c-i': /leaves: Coniferous\..*timber: Deciduous\..*quickly: Coniferous\..*Autumn: Deciduous\.$/,
      'jc-wood-technology-2023-cl-q3-c-iv': /the wood: True\..*after seasoning: True\..*attack in wood: False\..*been seasoned: False\.$/,
      'jc-wood-technology-2023-cl-q4-a-ii': /interview: Primary\..*images: Secondary\..*book: Secondary\..*shop: Primary\.$/,
      'jc-wood-technology-2024-cl-q1-a-ii': /Ash: Native\..*Mahogany: Non-Native\..*Sycamore: Native\..*Balsa: Non-Native\.$/,
      'jc-wood-technology-2024-cl-q2-a-iii': /expensive than solid wood: True\..*using solid wood: True\..*all soil types: False\..*waste materials: True\.$/,
      'jc-wood-technology-2025-cl-q1-a-ii': /trees: True\..*softwood: True\..*growing: False\..*hardwoods: False\.$/,
      'jc-wood-technology-2026-cl-q1-a-i': /: Hardwoods\..*: Hardwoods\..*: Softwoods\.$/,
      'jc-wood-technology-2026-cl-q2-d-i': /plastic: False\..*reshaped: True\..*environment: True\.$/,
    };
    for (const [id, ticks] of Object.entries(said)) {
      const card = authored.find(c => c.id === id)!;
      expect(card.questionChoices, id).toBeUndefined();
      const alt = figures[card.figureKey!]?.alt ?? '';
      expect(alt, id).toMatch(ticks);
      // Each row is the table's printed line, then the column the picture's description ticks against it.
      const lines = card.questionText.split('\n').filter((_, i) => i % ((card.partChoices?.[0]?.options.length ?? 0) + 1) === 0);
      expect(card.rows!.map(row => row.verbatim), id).toEqual(lines.map(line => `${line} — ${alt.split(`${line}: `)[1]?.split('.')[0]}`));
      expect(card.rows!.every(row => row.kind === 'point' && row.marks === 1 && !row.ask), id).toBe(true);
    }
    // Each row takes the table's printed column heads as its buttons, rows "1", "2", ... (release 5), and the
    // instruction above the table is the stem's last line.
    const heads: Record<string, string[]> = {
      'jc-wood-technology-2022-cl-q2-a-iii': ['True', 'False'], 'jc-wood-technology-2022-cl-q3-c-i': ['Deciduous', 'Coniferous'],
      'jc-wood-technology-2023-cl-q3-c-iv': ['True', 'False'], 'jc-wood-technology-2023-cl-q4-a-ii': ['Primary', 'Secondary'],
      'jc-wood-technology-2024-cl-q1-a-ii': ['Native', 'Non-Native'], 'jc-wood-technology-2024-cl-q2-a-iii': ['True', 'False'],
      'jc-wood-technology-2025-cl-q1-a-ii': ['True', 'False'], 'jc-wood-technology-2026-cl-q1-a-i': ['Hardwoods', 'Softwoods'],
      'jc-wood-technology-2026-cl-q2-d-i': ['True', 'False'],
    };
    expect(authored.filter(card => card.partChoices).map(card => card.id).sort()).toEqual(Object.keys(heads).sort());
    for (const [id, options] of Object.entries(heads)) {
      const card = authored.find(c => c.id === id)!;
      const rows = card.rows!.length;  // one scheme mark a row
      expect(card.partChoices, id).toEqual(Array.from({ length: rows }, (_, i) => ({ part: String(i + 1), options })));
      expect(card.questionText.split('\n').filter((_, i) => i % (options.length + 1) > 0), id)
        .toEqual(Array.from({ length: rows }, () => options).flat());
      expect(card.stem?.split('\n').at(-1), id).toMatch(/tick \(✓\)/);
    }
  });

  // Seven tables and three ticked boxes are ticked only in the scheme's picture, so their named answers are in no text
  // the scheme prints. They trace by Wood Technology's own rule (scripts/markbank/woodTechnologyScheme.mjs), which the
  // deck builder and the bank's check both read: the answer is one of that row's printed options, exactly as printed,
  // and the card carries the scheme's ticked picture, held back until the reveal, whose description gives that tick.
  it('a tick answer the scheme prints only in its picture traces by Wood Technology\'s own rule, and nothing else does', async () => {
    const built = new Map((await loadCards(SUBJECT, 'common')).map(card => [card.id, card]));
    type Built = SecPointCard;
    const figureOf = (card: Built): CardFigure | undefined => ('figure' in card ? card.figure : undefined);
    const claim = (verbatim: string) => verbatim.split(/\s[—-]\s/).pop()!;
    // null: no picture at all (an explicit undefined would take the card's own picture by default).
    const traced = (card: Built, row: { verbatim: string }, figure: CardFigure | null = figureOf(card) ?? null, subject = SUBJECT) =>
      woodTechnologyTickRowTraces(subject, card, row, claim(row.verbatim), figure);
    const ids = ['2022-cl-q2-a-iii', '2022-cl-q3-c-i', '2022-cl-q4-a-ii', '2023-cl-q3-c-iv', '2023-cl-q4-a-ii', '2024-cl-q1-a-ii',
      '2024-cl-q2-a-iii', '2024-cl-q5-a-i', '2025-cl-q1-a-ii', '2025-cl-q2-a', '2026-cl-q1-a-i', '2026-cl-q2-d-i'];
    for (const short of ids) {
      const card = built.get(`${SUBJECT}-${short}`) as Built;
      const figure = figureOf(card)!;
      expect(figure, short).toMatchObject({ solution: true });
      expect(figure.attribution, short).toMatch(/marking scheme/);
      for (const row of card.rows) expect(traced(card, row), `${short}: ${row.verbatim}`).toBe(true);
      const row = card.rows[0];
      const words = row.verbatim.includes(' — ') ? `${row.verbatim.split(' — ')[0]} — ` : '';
      // A row naming an option that is not among the part's printed choices is refused, even where the picture's
      // description is made to agree with it.
      const untrue = { ...row, verbatim: `${words}Untrue` };
      const agreeing = { ...figure, alt: `${figure.alt} ${words ? `${words.slice(0, -3)}: Untrue.` : 'The scheme ticks Untrue.'}` };
      expect(traced(card, untrue, agreeing), short).toBe(false);
      // The other printed option is refused: the scheme's picture ticks this one.
      const options = card.partChoices?.[0]?.options ?? card.questionChoices ?? [];
      const other = options.find(option => option !== claim(row.verbatim))!;
      expect(traced(card, { ...row, verbatim: `${words}${other}` }), short).toBe(false);
      // A card of this kind without the scheme's picture is refused: none, one shown before the reveal, or the paper's.
      expect(traced(card, row, null), short).toBe(false);
      expect(traced(card, row, { ...figure, solution: false }), short).toBe(false);
      expect(traced(card, row, { ...figure, attribution: figure.attribution.replace('marking scheme', 'examination paper') }), short).toBe(false);
      // No other subject's rows pass through it.
      expect(traced(card, row, figure, 'jc-business-studies'), short).toBe(false);
    }
    // Rows the scheme answers in words are not this rule's: they trace in the scheme's text as they always did.
    const words = built.get(`${SUBJECT}-2026-cl-q4-a`) as Built;
    expect(figureOf(words)).toBeUndefined();
    expect(traced(words, words.rows[0]), 'no picture: 2026 Q4(a)').toBe(false);
  });

  // The scheme gives each step or characteristic one sum for its note and its sketch together, and each stays the
  // scheme's own button; NextStepUni's one practice line says what to do with half an answer.
  it('a notes-and-sketches answer carries the practice line', () => {
    const line = (noun: string) => `Each ${noun} needs a note and a sketch. If you gave only one of the two, choose your own grade below.`;
    const noted = Object.fromEntries(authored.filter(card => card.practiceNotes).map(card => [card.id, card.practiceNotes]));
    const steps = ['2022-cl-q2-d', '2022-cl-q4-b', '2023-cl-q3-e', '2024-cl-q5-c', '2025-cl-q1-c', '2025-cl-q3-e', '2026-cl-q3-b', '2026-cl-q4-e'];
    expect(noted).toEqual({
      ...Object.fromEntries(steps.map(id => [`jc-wood-technology-${id}`, [line('step')]])),
      'jc-wood-technology-2023-cl-q1-b-ii': [line('characteristic')],
      'jc-wood-technology-2024-cl-q4-b': [line('characteristic')],
      'jc-wood-technology-2024-cl-q3-d-e': [`In (e), e${line('step').slice(1)}`],
    });
  });

  // Wood's stems are the paper's printed lines, one a line, so the card keeps them.
  it('keeps the paper\'s line breaks in a stem', () => {
    expect(stemKeepsPrintedBreaks(SUBJECT)).toBe(true);
  });

  // The scheme's own sketch or table is the answer: it is drawn only after the reveal.
  it("the scheme's picture is the answer, shown only after the reveal", () => {
    const keyed = authored.filter(card => card.figureKey);
    expect(keyed).toHaveLength(56);
    for (const card of keyed) {
      const figure = figures[card.figureKey!];
      expect(figure, card.id).toBeDefined();
      expect(figure.solution, card.id).toBe(true);
      expect(figure.questionRef, card.id).toBe(card.questionRef);
      expect(existsSync(resolve(ROOT, 'public', figure.src.replace(/^\//, ''))), figure.src).toBe(true);
    }
  });

  // A part that names a lettered label shows the printed picture with its letters, before the reveal, and every
  // letter's meaning is the scheme's.
  it('a lettered picture is the paper\'s, with every letter it shows', () => {
    const lettered = authored.filter(card => card.questionFigureKey);
    expect(lettered.map(card => card.id.replace(`${SUBJECT}-`, '')).sort()).toEqual([
      '2022-cl-q1-a-i', '2022-cl-q1-a-ii', '2022-cl-q1-c-ii', '2022-cl-q2-c-i', '2022-cl-q2-c-ii',
      '2022-cl-q3-a-ii', '2022-cl-q3-b-i', '2022-cl-q3-b-ii', '2022-cl-q3-c-ii',
      '2023-cl-q1-c-i', '2023-cl-q1-c-ii', '2023-cl-q1-c-iii', '2023-cl-q3-d-i', '2023-cl-q3-d-ii',
      '2024-cl-q1-c-i', '2024-cl-q1-c-ii', '2024-cl-q1-c-iii', '2024-cl-q4-c-i', '2024-cl-q4-c-ii', '2024-cl-q5-a-i',
      '2025-cl-q1-b', '2025-cl-q1-d-ii', '2025-cl-q1-d-iii', '2025-cl-q2-a',
      '2026-cl-q1-b-i', '2026-cl-q1-b-ii', '2026-cl-q1-d-i', '2026-cl-q2-b-ii', '2026-cl-q4-d-iv',
    ]);
    for (const card of lettered) {
      const figure = figures[card.questionFigureKey!];
      expect(figure, card.id).toBeDefined();
      expect(figure.solution, card.id).toBeFalsy();
      expect(figure.questionRef, card.id).toBe(card.questionRef);
      expect(figure.lettersVisible, card.id).toEqual(card.labelKey!.map(label => label.letter));
      expect(existsSync(resolve(ROOT, 'public', figure.src.replace(/^\//, ''))), figure.src).toBe(true);
    }
    const used = [...authored.flatMap(card => [card.figureKey, card.questionFigureKey]).filter(Boolean)].sort();
    expect(Object.keys(figures).sort()).toEqual(used);
  });

  // A drawing the scheme marks with one sum of three or more is judged as a whole, so any whole mark up to that sum
  // may be given (desk rule, 16 Dec 2026); a design scale the scheme prints in steps keeps its steps.
  it('a drawing marked as one sum takes any whole mark up to it', () => {
    const steps = (id: string, row: string) => authored.find(c => c.id === id)!.rows!.find(r => r.id === row)!.permittedMarks;
    const sketches = authored.flatMap(card => (card.rows ?? [])
      .filter(row => row.kind === 'criterion' && row.marks >= 3 && /(?:^|-)(?:sketch\w*|elevation|plan)(?:-|$)/.test(row.id))
      .map(row => [card.id, row] as const));
    expect(sketches.length).toBeGreaterThan(10);
    for (const [id, row] of sketches) {
      expect(row.permittedMarks, `${id} ${row.id}`).toEqual(Array.from({ length: row.marks + 1 }, (_, i) => i));
    }
    expect(steps('jc-wood-technology-2024-cl-q5-d', 'presentation-design-solution')).toEqual([0, 2, 4, 6, 8]);
    expect(steps('jc-wood-technology-2023-cl-q4-d', 'presentation-design-solution')).toEqual([0, 2, 4, 6, 8]);
    expect(steps('jc-wood-technology-2022-cl-q4-d', 'presentation-design-solution')).toEqual([0, 2, 4, 6, 8]);
    // 2023 Q2(f): a poster the scheme marks as one sum of 8.
    expect(steps('jc-wood-technology-2023-cl-q2-f', 'design-poster-explain-any')).toEqual([0, 1, 2, 3, 4, 5, 6, 7, 8]);
    expect(steps('jc-wood-technology-2022-cl-q3-d', 'design-poster-explain-process')).toEqual([0, 1, 2, 3, 4, 5, 6, 7, 8]);
  });

  // No picture is cut through its own print (desk, 16 Dec 2026): a picture ends on white paper with its last line
  // whole and no neighbouring print in it. jc_wood_technology_edges.py cuts every region out of the paper page and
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
      expect(edges[key], `${key}: run scripts/markbank/authoring/jc_wood_technology_edges.py`).toBeDefined();
      expect(edges[key].fills || Object.keys(edges[key].edges).length === 0, `${key}: ${JSON.stringify(edges[key].edges)}`).toBe(true);
    }
  });

  // An introduction never points at a picture the card does not show (the desk's rule, 22 Dec 2026). Each sitting's
  // stemPictures names, for every sentence of an introduction that points at a picture or leans on one ("A pillar drill
  // is to be used to drill these holes."), the picture it is about, or a list when it is about more than one; a card
  // keeps the sentence only when it shows every picture named, or the same printed picture under another name. Nine
  // cards open without one: none needs the picture to be answered, so no picture was added.
  it('an introduction points only at a picture the card shows', () => {
    type Src = { p: number; box: number[]; title: string };
    type Spec = { q: number; parts: string[]; stem?: string[]; sources?: string[]; labels?: { source: string } };
    const points = /\bshown\b|\bshows?\b|\bopposite\b|\bbelow\b|\babove\b|\bacross\b|\bth(?:is|ese)\b/i;
    const byId = new Map(authored.map(card => [card.id, card]));
    const cardId = (year: number, { q, parts }: Spec) => {
      const joined = parts.length > 1 && parts.every(p => p.includes('-')) && new Set(parts.map(p => p.split('-')[0])).size === 1;
      return `${SUBJECT}-${year}-cl-q${q}-${(joined ? [parts[0], ...parts.slice(1).map(p => p.split('-')[1])] : parts).join('-')}`;
    };
    let kept = 0;
    const left = new Set<string>();
    for (const year of Object.keys(SITTINGS).map(Number)) {
      const sit = JSON.parse(readFileSync(resolve(ROOT, `scripts/markbank/authoring/${SUBJECT}-sittings/${year}.json`), 'utf8'));
      for (const [key, lines] of Object.entries(sit.stems) as [string, string[]][]) {
        const pointing = lines.filter(line => points.test(line));
        expect((sit.stemPictures?.[key] ?? []).length, `${year} ${key}: name the picture of every pointing sentence`).toBe(pointing.length);
      }
      for (const spec of sit.cards as Spec[]) {
        const card = byId.get(cardId(year, spec));
        expect(card, cardId(year, spec)).toBeDefined();
        const sources: Record<string, Src> = sit.questions[String(spec.q)].sources;
        // What the card shows: every picture its sitting gives it, as a source picture or as its lettered question figure.
        const titles = [card!.sourceMaterial, ...(card!.additionalSourceMaterials ?? [])].filter(Boolean).map(s => s!.title);
        expect(titles, card!.id).toEqual((spec.sources ?? []).filter(s => s !== spec.labels?.source).map(s => sources[s].title));
        if (spec.labels) expect(card!.questionFigureKey, card!.id).toBeTruthy();
        const shown = (spec.sources ?? []).map(s => sources[s]);
        const shows = (pic: string) => shown.some(s => s.p === sources[pic].p && String(s.box) === String(sources[pic].box));
        const opens = (card!.stem ?? '').split('\n');
        for (const key of spec.stem ?? []) {
          const pics: (string | string[] | null)[] = sit.stemPictures?.[key] ?? [];
          (sit.stems[key] as string[]).filter(line => points.test(line)).forEach((line, i) => {
            const named = pics[i] === null ? [] : typeof pics[i] === 'string' ? [pics[i] as string] : pics[i] as string[];
            const all = named.every(shows);
            expect(opens.includes(line), `${card!.id}: "${line}" is about ${named.join(', ')}`).toBe(all);
            if (all) kept++;
            else left.add(card!.id.slice(SUBJECT.length + 1));
          });
        }
      }
    }
    expect(kept).toBeGreaterThan(80);
    expect([...left].sort()).toEqual(['2022-cl-q1-c-ii', '2022-cl-q4-a-ii', '2025-cl-q1-d-i', '2025-cl-q1-d-ii', '2025-cl-q1-d-iii',
      '2025-cl-q2-d-ii', '2025-cl-q2-g-ii', '2025-cl-q3-b', '2025-cl-q4-b']);
    expect(byId.get(`${SUBJECT}-2025-cl-q1-d-ii`)!.stem).toBeUndefined();
    expect(byId.get(`${SUBJECT}-2022-cl-q1-c-ii`)!.stem).toBe('The image below shows the saw which has been used to cut the front corners of the base.');
    expect(byId.get(`${SUBJECT}-2025-cl-q1-d-i`)!.stem)
      .toBe('The toy boat has two holes drilled in it, as shown.\nA pillar drill is to be used to drill these holes.');
    // The pozidriv screw with three empty label boxes is printed under 2025 Q2(g)(i), "identify each part of the screw":
    // it is that part's answer space, so it is on (g)(i) and not on (g)(ii), which asks for an advantage of the screw
    // (desk, 23 Dec 2026).
    expect(byId.get(`${SUBJECT}-2025-cl-q2-g-i`)!.additionalSourceMaterials?.[0]?.title ?? byId.get(`${SUBJECT}-2025-cl-q2-g-i`)!.sourceMaterial?.title)
      .toBe('A pozidriv screw with three parts to name');
    expect(byId.get(`${SUBJECT}-2025-cl-q2-g-ii`)!.sourceMaterial).toBeUndefined();
    expect(byId.get(`${SUBJECT}-2025-cl-q2-g-ii`)!.additionalSourceMaterials).toBeUndefined();
  });

  // "Name one other method of carving." on a card by itself lets a student give the answer the paper has already used
  // (the desk, 17 Dec 2026): a part that asks for one other shows what it is other than, the printed picture of it and
  // the introduction that names it, as the part before it does.
  it('a part asking for one other shows what it is other than', () => {
    const others = authored.filter(card => /\bone other\b/i.test(card.questionText));
    expect(others.length).toBe(11);
    for (const card of others) expect(card.sourceMaterial?.title ?? card.questionFigureKey, card.id).toBeTruthy();
    const byId = new Map(authored.map(card => [card.id.slice(SUBJECT.length + 1), card]));
    expect(byId.get('2025-cl-q3-a-ii')!.sourceMaterial!.title).toBe('A napkin holder with a carved owl logo');
    expect(byId.get('2025-cl-q3-d-iii')!.sourceMaterial!.title).toBe('A method of timber conversion');
    expect(byId.get('2025-cl-q3-d-iii')!.stem).toContain('The image on the right shows a method of timber conversion.');
    expect(byId.get('2024-cl-q5-a-iii')!.sourceMaterial!.title).toBe('The block of wood for the egg cup, with a defect labelled A');
    expect(byId.get('2023-cl-q3-c-iii')!.stem).toContain('The image shows a method of seasoning wood.');
  });

  // The specification's 38 learning outcomes are the original saved topics: jc-wood-technology-<strand>-<outcome>,
  // numbered as printed. Every card of every sitting is filed under exactly one of them; no placeholder is left.
  it('every built card is the authored card, preserving its printed outcome alongside the reviewed Atlas topic', async () => {
    const built = await loadCards(SUBJECT, 'common');
    expect(built.map(card => card.id).sort()).toEqual(authored.map(card => card.id).sort());
    const printed = [
      ...Array.from({ length: 12 }, (_, i) => `jc-wood-technology-1-${i + 1}`),
      ...Array.from({ length: 14 }, (_, i) => `jc-wood-technology-2-${i + 1}`),
      ...Array.from({ length: 12 }, (_, i) => `jc-wood-technology-3-${i + 1}`),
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

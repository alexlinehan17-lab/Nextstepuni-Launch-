/**
 * @license
 * SPDX-License-Identifier: Apache-2.0
 *
 * Junior Cycle Jewish Studies in Mark Bank (jc/terminals/jewish.md, 23 Dec 2026).
 *
 * One Common Level paper a sitting, 360 marks over fifteen questions in three sections of 120. Most parts are marked
 * on the scheme's grid of bands; the tick, matching, ordering and finish-the-sentence parts are marked point by
 * point. The cards are written by scripts/markbank/authoring/jc_jewish_studies_cards.py, which refuses any card whose
 * words are not the paper's or whose bands and points are not the scheme's; this pins what it wrote, so a sitting
 * that loses a part or a mark fails here.
 */
import { expectSavedTopics } from './helpers/authoredTopics';
import { describe, expect, it } from 'vitest';
import { readFileSync } from 'node:fs';
import { resolve } from 'node:path';
import { JUNIOR_DECKS } from '../components/MarkBank/cards/juniorDecks';
import { JUNIOR_SUBJECTS, loadCards } from '../components/MarkBank/deck';
import { CURRICULUM } from '../curriculum';
import { rubricLanguage } from '../components/MarkBank/frenchRubric';

const ROOT = resolve(__dirname, '..');
type Band = { label: string; marks: number[]; guidance: string[] };
type Criterion = { id: string; label: string; maxMarks: number; permittedMarks?: number[]; guidance: string[]; bands: Band[] };
type Row = { kind: string; verbatim: string; marks: number; contextNote?: string; group?: { claimMax: number; perOption: number; options: string[] } };
type Region = { p: number; r: number[] };
type Source = { label?: string; displayInline?: boolean; regions?: Region[] };
type Authored = {
  id: string; year: number; section: string; kind?: string; totalMarks: number; topicId: string; additionalTopicIds?: string[];
  questionText: string; stem?: string; rows?: Row[]; questionChoices?: string[];
  rubric?: { criteria: Criterion[]; practiceNotes?: string[] };
  sourceMaterial?: Source; additionalSourceMaterials?: Source[];
};
const authored: Authored[] = JSON.parse(readFileSync(resolve(ROOT, 'scripts/markbank/authored/jc-jewish-studies.json'), 'utf8'));
const filings = JSON.parse(readFileSync(resolve(ROOT, 'scripts/atlas-model/filings/jc-jewish-studies.json'), 'utf8'));
const card = (id: string) => authored.find(c => c.id === `jc-jewish-studies-${id}`)!;

// The scheme's total for each question, Questions 1 to 15, as it prints them.
const SITTINGS: Record<number, { cards: number; questions: number[] }> = {
  2023: { cards: 41, questions: [30, 38, 14, 14, 24, 28, 16, 14, 30, 32, 16, 20, 14, 34, 36] },
  2022: { cards: 38, questions: [20, 40, 20, 18, 22, 30, 30, 16, 14, 30, 44, 22, 14, 20, 20] },
};

describe('Junior Cycle Jewish Studies deck', () => {
  it('is a Junior Cycle subject with one Common Level deck', () => {
    expect(JUNIOR_SUBJECTS.some(subject => subject.id === 'jc-jewish-studies')).toBe(true);
    expect(Object.keys(JUNIOR_DECKS['jc-jewish-studies'] ?? {})).toEqual(['common']);
  });

  for (const [year, sitting] of Object.entries(SITTINGS)) {
    it(`${year}: every question carries the scheme's marks, 360 in all, 120 a section`, () => {
      const cards = authored.filter(c => c.year === Number(year));
      expect(cards).toHaveLength(sitting.cards);
      const perQuestion = sitting.questions.map((_, i) => cards
        .filter(c => c.section === `Q${i + 1}`)
        .reduce((sum, c) => sum + c.totalMarks, 0));
      expect(perQuestion).toEqual(sitting.questions);
      const sections = [0, 5, 10].map(start => perQuestion.slice(start, start + 5).reduce((a, b) => a + b, 0));
      expect(sections).toEqual([120, 120, 120]);
    });
  }

  // The scheme's grid is drawn as bands, label, marks and text as printed: every mark from 0 to the criterion's full
  // marks sits in exactly one band, and each band carries its column's four printed lines.
  it("every grid's bands cover each mark from 0 to full marks once, with the column's printed lines", () => {
    const graded = authored.filter(c => c.kind === 'rubric');
    expect(graded.length).toBeGreaterThan(0);
    for (const c of graded) {
      expect(c.rubric!.criteria.reduce((sum, criterion) => sum + criterion.maxMarks, 0), c.id).toBe(c.totalMarks);
      for (const criterion of c.rubric!.criteria) {
        const marks = criterion.bands.flatMap(band => band.marks).sort((a, b) => a - b);
        expect(marks, `${c.id} ${criterion.id}`).toEqual(Array.from({ length: criterion.maxMarks + 1 }, (_, i) => i));
        expect(criterion.permittedMarks, criterion.id).toEqual(marks);
        for (const band of criterion.bands) {
          expect(band.guidance.slice(1).map(line => line.split(':')[0]), `${criterion.id} ${band.label}`)
            .toEqual(['Relevance', 'Use of skill(s)', 'Factual Accuracy']);
        }
      }
    }
  });

  // 2023 Question 1's grid is headed "7 marks x3 + 9 marks": read in the order of the cards, Cards 1 to 3 on the
  // 7-mark row and Card 4, the reason, on the 9-mark row. Questions 7(b) and 10(d) ask for two answers and print
  // their grid "x2": one criterion for each.
  it('2023 Questions 1, 7(b) and 10(d) are marked on one criterion for each answer the scheme marks', () => {
    expect(card('2023-cl-q1').rubric!.criteria.map(c => [c.label.split('.')[0], c.maxMarks]))
      .toEqual([['Card 1', 7], ['Card 2', 7], ['Card 3', 7], ['Card 4', 9]]);
    expect(card('2023-cl-q7-b').rubric!.criteria.map(c => c.maxMarks)).toEqual([5, 5]);
    // 10(d)'s GOOD column prints no marks: each mark from 4 down is its own band.
    expect(card('2023-cl-q10-d').rubric!.criteria.map(c => c.bands.map(b => b.marks))).toEqual([
      [[4], [3], [2], [1], [0]], [[4], [3], [2], [1], [0]]]);
  });

  // The desk, 23 Dec 2026 (07:56): a card marked on several grids says how many in its practice note, and the note's
  // number is the number of grids (2022 Q6 and Q11(b) print "6 Marks x5" and said two).
  it("a card marked on more than one grid says in its practice note how many answers, the number of its grids", () => {
    const WORD: Record<string, number> = { two: 2, three: 3, four: 4, five: 5 };
    const many = authored.filter(c => c.rubric && c.rubric.criteria.length > 1);
    expect(many.map(c => c.id.replace('jc-jewish-studies-', ''))).toEqual(
      ['2023-cl-q1', '2023-cl-q10-d', '2023-cl-q7-b', '2022-cl-q11-b', '2022-cl-q12-b', '2022-cl-q14-c', '2022-cl-q3-b', '2022-cl-q6']);
    for (const c of many) {
      const said = c.rubric!.practiceNotes!.map(note => note.match(/each of your (\w+) answers/)?.[1]).filter(Boolean);
      expect(said.map(word => WORD[word!]), c.id).toEqual([c.rubric!.criteria.length]);
    }
    expect(card('2022-cl-q6').rubric!.practiceNotes![0]).toContain('and so on to the fifth');
  });

  // The desk, 23 Dec 2026 (06:27): a column of the scheme's grid that prints a dash, not a mark, is left off the card
  // and the practice note says so (2023 Q10(d)'s GOOD column).
  it("a grid column the scheme gives no mark is named in the practice note, and only then left off", () => {
    const ALL = ['EXCELLENT', 'VERY GOOD', 'GOOD', 'FAIR', 'WEAK'];
    for (const c of authored.filter(a => a.rubric)) {
      for (const criterion of c.rubric!.criteria) {
        const shown = new Set(criterion.bands.map(b => b.label));
        for (const label of ALL.filter(l => !shown.has(l))) {
          expect(c.rubric!.practiceNotes, `${c.id} ${label}`)
            .toContain(`The scheme’s ${label} column gives no mark for this question, so it is not shown.`);
        }
      }
    }
    expect(card('2023-cl-q10-d').rubric!.practiceNotes).toContain('The scheme’s GOOD column gives no mark for this question, so it is not shown.');
  });

  // A tick part pays its one right box; the boxes are the last lines of the card's words, as the paper prints them.
  it("each tick part's boxes are the last lines of its words, and one right box earns the part's marks", () => {
    const ticks = authored.filter(c => c.questionChoices);
    expect(ticks.map(c => c.id.replace('jc-jewish-studies-', ''))).toEqual(
      ['2023-cl-q12-a', '2023-cl-q13-a', '2023-cl-q3-a', '2023-cl-q4-a', '2023-cl-q5-b', '2023-cl-q8-a', '2023-cl-q9-a', '2023-cl-q9-c',
        '2022-cl-q1-a', '2022-cl-q10-b', '2022-cl-q11-a', '2022-cl-q13-a', '2022-cl-q14-a', '2022-cl-q14-b', '2022-cl-q3-a',
        '2022-cl-q4-a', '2022-cl-q7-b', '2022-cl-q9-a', '2022-cl-q9-b']);
    for (const c of ticks) {
      expect(c.questionText.split('\n').slice(-c.questionChoices!.length), c.id).toEqual(c.questionChoices);
      expect(c.rows!.map(row => [row.kind, row.marks]), c.id).toEqual([['point', c.totalMarks]]);
    }
  });

  // Where the scheme lists answers any one of which earns the marks, the card offers them all and pays one.
  it("2023 Questions 12(b) and 15(b) pay one of the scheme's listed answers", () => {
    const one = (id: string) => card(id).rows!.map(row => [row.kind, row.marks, row.group!.claimMax, row.group!.options.length]);
    expect(one('2023-cl-q12-b')).toEqual([['anyN', 6, 1, 8]]);
    expect(one('2023-cl-q15-b')).toEqual([['anyN', 8, 1, 2]]);
  });

  // The desk, 23 Dec 2026: the scheme's "An excellent answer will show ..." is the row's words above the answers;
  // the note under them never prints it again (2023 12(b), 15(b); 2022 15(a)).
  it("a one-of-these row prints the scheme's criteria once, above its answers", () => {
    const anyN = authored.flatMap(c => (c.rows ?? []).filter(row => row.kind === 'anyN').map(row => [c.id, row] as const));
    expect(anyN.map(([id]) => id.replace('jc-jewish-studies-', ''))).toEqual(['2023-cl-q12-b', '2023-cl-q15-b', '2022-cl-q15-a']);
    for (const [id, row] of anyN) {
      expect(row.verbatim.startsWith('An excellent answer'), id).toBe(true);
      expect(row.contextNote ?? '', id).not.toContain('An excellent answer');
    }
  });

  // The desk, 23 Dec 2026 (06:27): a box of choices the question points at ("the countries listed in the box above")
  // is drawn on the card under the question, as 2023 Q2(b) draws its table; a map or a picture may stay a row.
  it('a box of choices the question points at is drawn on the card', () => {
    const drawn = (id: string) => [card(id).sourceMaterial, ...(card(id).additionalSourceMaterials ?? [])]
      .filter(Boolean).map(s => [s!.label, Boolean(s!.displayInline)]);
    expect(drawn('2023-cl-q14-a')).toEqual([['The countries', true], ['The map', false]]);
    expect(drawn('2023-cl-q14-c')).toEqual([['The festivals', true]]);
    expect(drawn('2023-cl-q14-d')).toEqual([['The festivals', true]]);
    expect(drawn('2023-cl-q6-a')).toEqual([['The events', true], ['The table', true]]);
    expect(drawn('2023-cl-q6-b')).toEqual([['The events', false]]);
    expect(drawn('2022-cl-q15-a')).toEqual([['The issues', true], ['The texts', true]]);
    expect(drawn('2022-cl-q15-b')).toEqual([['The story and the issues', true]]);
    const LISTED = /\blisted (?:in the (?:box|table) )?(?:above|below)\b/;
    for (const c of authored.filter(a => LISTED.test(a.questionText))) {
      expect([c.sourceMaterial, ...(c.additionalSourceMaterials ?? [])].some(s => s?.displayInline), c.id).toBe(true);
    }
  });

  // The ordering, matching and finish-the-sentence parts pay each answer the scheme prints; the paper's worked
  // example earns nothing.
  it('2023 Questions 2(b), 6(a), 10(b), 14(a) and 15(a) pay each printed answer, never the worked example', () => {
    const rows = (id: string) => card(id).rows!.map(row => row.marks);
    expect(rows('2023-cl-q2-b')).toEqual([6, 6, 6]);
    expect(rows('2023-cl-q6-a')).toEqual([4, 4, 4, 4, 4]);
    expect(rows('2023-cl-q10-b')).toEqual([2, 2, 2, 2, 2]);
    expect(rows('2023-cl-q14-a')).toEqual([6, 6]);
    expect(rows('2023-cl-q15-a')).toEqual([2, 2, 2, 2]);
    expect(card('2023-cl-q10-b').rows!.some(row => row.verbatim.includes('10th century'))).toBe(false);
    expect(card('2023-cl-q15-a').rows!.some(row => row.verbatim.includes('Nazi occupied'))).toBe(false);
  });

  // 2022: the matching and finish-the-sentence parts pay each printed answer, never the paper's worked example
  // (Ten Commandments, Resisters, Yahrzeit); 15(a) pays any one of the four matches the scheme lists.
  it('2022 Questions 2(a), 4(b), 10(c) and 15(a) pay the printed answers, never the worked example', () => {
    const rows = (id: string) => card(id).rows!.map(row => row.marks);
    expect(rows('2022-cl-q2-a')).toEqual([4, 4, 4, 4]);
    expect(rows('2022-cl-q4-b')).toEqual([4, 4]);
    expect(rows('2022-cl-q10-c')).toEqual([4, 4, 4, 4]);
    for (const [id, example] of [['2022-cl-q2-a', 'Ten Commandments'], ['2022-cl-q4-b', 'Resisters'], ['2022-cl-q10-c', 'Yahrzeit']]) {
      expect(card(id).rows!.some(row => row.verbatim.includes(example)), id).toBe(false);
    }
    const one = card('2022-cl-q15-a').rows!.map(row => [row.kind, row.marks, row.group!.claimMax, row.group!.options.length]);
    expect(one).toEqual([['anyN', 4, 1, 4]]);
  });

  // 2022 12(b) is about the man and woman named for 12(a), a part marked by points: the 12(b) card carries 12(a)'s
  // printed lines, labelled. 11(c) and 15(b) ask for "another" example and say what it is other than.
  it('2022 Question 12(b) carries 12(a), and the "another" parts say what they are other than', () => {
    expect(card('2022-cl-q12-b').questionText.split('\n').map(line => line.slice(0, 3))).toEqual(['(a)', 'Nam', '(b)']);
    for (const id of ['2022-cl-q11-c', '2022-cl-q15-b']) {
      expect(card(id).rubric!.practiceNotes!.join(' '), id).toMatch(/^Another example: one other than /);
    }
  });

  // 12(c) and 14(d) are about the answer to the part before, which is a tick-or-name part marked by points: a card
  // cannot hold both, so the later card carries the earlier part's printed lines, labelled, and says so.
  it('2023 Questions 12(c) and 14(d) carry the printed lines of the part they build on', () => {
    expect(card('2023-cl-q12-c').questionText.split('\n').map(line => line.slice(0, 3))).toEqual(['(b)', 'Nam', '(c)']);
    expect(card('2023-cl-q14-d').questionText.split('\n').map(line => line.slice(0, 3))).toEqual(['(c)', '(d)']);
    expect(card('2023-cl-q12-c').rubric!.practiceNotes![0]).toContain('part (b), which has its own card');
    expect(card('2023-cl-q14-d').rubric!.practiceNotes![0]).toContain('part (c), which has its own card');
  });

  // The paper's own marks are kept: Question 8(a) closes ‘Promised Land' with a straight quote.
  it("2023 Question 8(a) keeps the paper's quotation marks", () => {
    expect(card('2023-cl-q8-a').questionText).toContain('to be told about a ‘Promised Land\'?');
  });

  // The 2023 paper prints Hebrew only inside its photographs, which are on the cards as cut from the page.
  it('no card types Hebrew letters', () => {
    expect(authored.filter(c => /[\u0590-\u05FF]/.test(c.questionText)).map(c => c.id)).toEqual([]);
  });

  // A card's introduction never sends the student to a source the card does not show (desk, 15 Dec 2026).
  const SOURCE = '(?:account|cartoon|sources?|extracts?|photographs?|posters?|maps?|documents?|pictures?|images?|illustrations?|timeline|letters?|speech|diary|table|text|diagram|drawings?|paintings?|graphs?|comics?|charts?|passage|postcard|box)';
  const POINTS_AT = new RegExp(`\\bfollowing (?:(?:two|three|four|\\d+) )?${SOURCE}\\b|\\b${SOURCE} (?:below|above|opposite|on the (?:previous|next|opposite) page)\\b`, 'i');
  it('a card with no source attached has no sentence that points at one', () => {
    expect(POINTS_AT.test('Read the passage below and answer the question that follows.')).toBe(true);
    expect(POINTS_AT.test('the building in the photograph opposite')).toBe(true);
    const pointing = authored
      .filter(c => !c.sourceMaterial)
      .filter(c => `${c.stem ?? ''}\n${c.questionText}`.split(/(?<=[.?!])\s+|\n/).some(sentence => POINTS_AT.test(sentence)))
      .map(c => c.id);
    expect(pointing).toEqual([]);
  });

  // No source picture is cut through its own print (desk, 16 Dec 2026). jc_jewish_studies_edges.py cuts every region
  // out of the paper page and records what lies in its outermost pixels; a region with print on an edge passes only
  // as a photograph that fills its crop, looked at.
  it('no source picture is cut through its own print', () => {
    const edges: Record<string, { edges: Record<string, number>; fills: boolean }> = JSON.parse(
      readFileSync(resolve(ROOT, 'scripts/markbank/authoring/jc-jewish-studies-sittings/edges.json'), 'utf8'));
    const shown = new Set(authored.flatMap(c => [c.sourceMaterial, ...(c.additionalSourceMaterials ?? [])]
      .flatMap(source => source?.regions ?? [])
      .map(region => `${c.year} p${region.p} ${region.r.map(v => v.toFixed(3)).join(',')}`)));
    expect(shown.size).toBe(47);  // 2023 25, 2022 22
    for (const key of shown) {
      expect(edges[key], `${key}: run scripts/markbank/authoring/jc_jewish_studies_edges.py`).toBeDefined();
      expect(edges[key].fills || Object.keys(edges[key].edges).length === 0, `${key}: ${JSON.stringify(edges[key].edges)}`).toBe(true);
    }
  });

  it('every built card is the authored card, filed under Jewish Studies topics in the Topic Atlas', async () => {
    const built = await loadCards('jc-jewish-studies', 'common');
    expect(built.map(c => c.id).sort()).toEqual(authored.map(c => c.id).sort());
    for (const c of authored) {
      const topics = [c.topicId, ...(c.additionalTopicIds ?? [])];
      expect(topics.every(topic => /^jc-jewish-studies-\d+-\d+$/.test(topic)), c.id).toBe(true);
      expectSavedTopics(filings, c.id, topics);
    }
  });

  // The curriculum's three Jewish Studies headings, one for each section of the paper; every card files under them.
  it('every card files under one of the three Jewish Studies headings, by its section of the paper', () => {
    const subject = CURRICULUM.find(entry => entry.id === 'jc-jewish-studies');
    const ids = new Set((subject?.strands ?? []).flatMap(strand => strand.subtopics.map(topic => topic.id)));
    expect([...ids].sort()).toEqual(['jc-jewish-studies-0-0', 'jc-jewish-studies-1-0', 'jc-jewish-studies-2-0']);
    for (const c of authored) {
      for (const topic of [c.topicId, ...(c.additionalTopicIds ?? [])]) expect(ids.has(topic), `${c.id} ${topic}`).toBe(true);
      const question = Number(c.section.slice(1));
      expect(c.topicId, c.id).toBe(`jc-jewish-studies-${Math.floor((question - 1) / 5)}-0`);
    }
  });

  // The grid panel names the scheme by the card's own subject; without this line it fell back to "French".
  it('the marking grid is named as the Jewish Studies scheme, never French', () => {
    expect(rubricLanguage('jc-jewish-studies')).toBe('Jewish Studies');
  });
});

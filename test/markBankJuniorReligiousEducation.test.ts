/**
 * @license
 * SPDX-License-Identifier: Apache-2.0
 *
 * Junior Cycle Religious Education in Mark Bank (jc/terminals/religious.md, 22 Dec 2026).
 *
 * One Common Level paper a sitting, 360 marks over fifteen questions in three sections. Most parts are marked on
 * the scheme's grid of bands; the matching parts and 2026 Question 6(a) are marked point by point. The cards are
 * written by scripts/markbank/authoring/jc_religious_education_cards.py, which refuses any card whose words are not
 * the paper's or whose bands and points are not the scheme's; this pins what it wrote, so a sitting that loses a
 * part or a mark fails here.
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
type Criterion = { id: string; maxMarks: number; permittedMarks?: number[]; guidance: string[]; bands: Band[] };
type Row = { kind: string; verbatim: string; marks: number; group?: { claimMax: number; perOption: number; options: string[] } };
type Region = { p: number; r: number[] };
type Authored = {
  id: string; year: number; section: string; kind?: string; totalMarks: number; topicId: string; additionalTopicIds?: string[];
  questionText: string; stem?: string; rows?: Row[]; rubric?: { criteria: Criterion[]; practiceNotes?: string[] };
  sourceMaterial?: { regions?: Region[] }; additionalSourceMaterials?: { regions?: Region[] }[];
};
const authored: Authored[] = JSON.parse(readFileSync(resolve(ROOT, 'scripts/markbank/authored/jc-religious-education.json'), 'utf8'));
const filings = JSON.parse(readFileSync(resolve(ROOT, 'scripts/atlas-model/filings/jc-religious-education.json'), 'utf8'));

// The scheme's total for each question, Questions 1 to 15, as it prints them.
const SITTINGS: Record<number, { cards: number; questions: number[] }> = {
  2026: { cards: 28, questions: [26, 22, 32, 20, 20, 23, 18, 33, 24, 22, 14, 32, 26, 15, 33] },
  2025: { cards: 30, questions: [22, 27, 24, 24, 23, 15, 25, 19, 35, 26, 22, 15, 15, 33, 35] },
  2024: { cards: 31, questions: [8, 20, 35, 16, 41, 24, 32, 20, 8, 36, 20, 23, 41, 16, 20] },
  2023: { cards: 27, questions: [18, 40, 27, 15, 20, 15, 57, 15, 19, 14, 10, 25, 23, 24, 38] },
  2022: { cards: 24, questions: [14, 44, 10, 30, 22, 30, 34, 24, 8, 24, 24, 32, 14, 14, 36] },
};

describe('Junior Cycle Religious Education deck', () => {
  it('is a Junior Cycle subject with one Common Level deck', () => {
    expect(JUNIOR_SUBJECTS.some(subject => subject.id === 'jc-religious-education')).toBe(true);
    expect(Object.keys(JUNIOR_DECKS['jc-religious-education'] ?? {})).toEqual(['common']);
  });

  for (const [year, sitting] of Object.entries(SITTINGS)) {
    it(`${year}: every question carries the scheme's marks, 360 in all`, () => {
      const cards = authored.filter(card => card.year === Number(year));
      expect(cards).toHaveLength(sitting.cards);
      const perQuestion = sitting.questions.map((_, i) => cards
        .filter(card => card.section === `Q${i + 1}`)
        .reduce((sum, card) => sum + card.totalMarks, 0));
      expect(perQuestion).toEqual(sitting.questions);
      expect(perQuestion.reduce((a, b) => a + b, 0)).toBe(360);
    });
  }

  // The scheme's grid is drawn as bands, label, marks and text as printed (desk, Irish ruling): every mark from 0 to
  // the criterion's full marks sits in exactly one band, and each band carries its column's four printed lines.
  it("every grid's bands cover each mark from 0 to full marks once, with the column's printed lines", () => {
    const graded = authored.filter(card => card.kind === 'rubric');
    expect(graded.length).toBeGreaterThan(0);
    for (const card of graded) {
      expect(card.rubric!.criteria.reduce((sum, criterion) => sum + criterion.maxMarks, 0), card.id).toBe(card.totalMarks);
      for (const criterion of card.rubric!.criteria) {
        const marks = criterion.bands.flatMap(band => band.marks).sort((a, b) => a - b);
        expect(marks, `${card.id} ${criterion.id}`).toEqual(Array.from({ length: criterion.maxMarks + 1 }, (_, i) => i));
        expect(criterion.permittedMarks, criterion.id).toEqual(marks);
        for (const band of criterion.bands) {
          expect(band.guidance.slice(1).map(line => line.split(':')[0]), `${criterion.id} ${band.label}`)
            .toEqual(['Relevance', 'Use of skill(s)', 'Factual Accuracy']);
        }
      }
    }
  });

  // A matching part pays the scheme's marks for each right match up to the number asked for, whichever ones they are.
  it('a matching part pays each right match its marks, up to the number the paper asks for', () => {
    const matching = authored.flatMap(card => (card.rows ?? []).filter(row => row.kind === 'anyN').map(row => ({ card, row })));
    expect(matching.map(({ card }) => card.id.replace('jc-religious-education-', ''))).toEqual(
      ['2026-cl-q2-a', '2026-cl-q5-a', '2026-cl-q7-a', '2026-cl-q9-a',
        '2025-cl-q11-a', '2025-cl-q4-a', '2025-cl-q7-a', '2025-cl-q9-a', '2024-cl-q8-a',
        '2022-cl-q10-b', '2022-cl-q3', '2022-cl-q4-a', '2022-cl-q7-a', '2022-cl-q8-a']);
    for (const { card, row } of matching) {
      expect(row.group!.claimMax * row.group!.perOption, card.id).toBe(row.marks);
      expect(row.group!.options.length, card.id).toBe(5);
    }
  });

  // 2026 Question 6(a): (i) is the paper's worked example and earns nothing; (ii) to (iv) are 3 marks each.
  it('2026 Question 6(a) is one card: the printed example and three answers at 3 marks', () => {
    const q6a = authored.find(card => card.id === 'jc-religious-education-2026-cl-q6-a-i-ii-iii-iv')!;
    expect(q6a.rows!.map(row => [row.kind, row.marks])).toEqual([['point', 3], ['point', 3], ['point', 3]]);
    expect(q6a.totalMarks).toBe(9);
    expect(q6a.questionText).toContain('true story');
  });

  // 2025 prints three sets of sentences finished from a box; its scheme lists only the answers, not the example.
  it('2025 Questions 8(a), 10(a) and 15(a) are one card each: the printed example earns nothing, each answer 3 marks', () => {
    const rows = (id: string) => authored.find(card => card.id === `jc-religious-education-2025-cl-${id}`)!.rows!
      .map(row => [row.kind, row.marks]);
    expect(rows('q8-a-i-ii-iii-iv')).toEqual([['point', 3], ['point', 3], ['point', 3]]);
    expect(rows('q10-a-i-ii-iii-iv')).toEqual([['point', 3], ['point', 3], ['point', 3]]);
    expect(rows('q15-a-i-ii-iii-iv-v')).toEqual([['point', 3], ['point', 3], ['point', 3], ['point', 3]]);
  });

  // 2024 prints two sets of sentences finished from a box. Question 1's scheme lists only the four answers; Question
  // 4(a)'s lists the paper's worked example first, and it earns nothing.
  it('2024 Questions 1 and 4(a) are one card each: each answer 2 marks, the printed example none', () => {
    const card = (id: string) => authored.find(c => c.id === `jc-religious-education-2024-cl-${id}`)!;
    expect(card('q1').rows!.map(row => [row.kind, row.marks])).toEqual([['point', 2], ['point', 2], ['point', 2], ['point', 2]]);
    expect(card('q4-a').rows!.map(row => [row.kind, row.marks])).toEqual([['point', 2], ['point', 2], ['point', 2]]);
    expect(card('q4-a').rows!.some(row => row.verbatim.includes('Stamps'))).toBe(false);
  });

  // 2023 marks each sentence finished from a box on its own grid (Excellent 2, Fair 1, Very Weak 0; "2Mx4", "2 marks
  // x5"): each mark is labelled with the scheme's finished sentence, and the paper's worked example is not one of them.
  it('2023 Questions 13(a) and 15(a) mark each finished sentence on the grid, labelled with the sentence', () => {
    const criteria = (id: string) => authored.find(c => c.id === `jc-religious-education-2023-cl-${id}`)!.rubric!.criteria as (Criterion & { label: string })[];
    expect(criteria('q13-a').map(c => [c.label, c.maxMarks])).toEqual([
      ['He decided to raise … funds.', 2], ['Charlie Bird climbed … Croagh Patrick.', 2],
      ['‘Climb with Charlie’ took place in … April 2022.', 2], ['Within a month the campaign raised close to … 2.75 million euro.', 2]]);
    expect(criteria('q15-a').map(c => c.label)).toEqual(['Because of the need for social distancing during … Covid.',
      'The Islamic community gathered in Dublin’s … Croke Park.', 'As we gathered on the sports field for … Id al-Adha.',
      'I thought about all the good … experiences.', 'Gave thanks to … Allah.']);
    for (const c of [...criteria('q13-a'), ...criteria('q15-a')]) {
      expect(c.bands.map(b => [b.label, b.marks])).toEqual([['Excellent', [2]], ['Fair', [1]], ['Very Weak', [0]]]);
    }
    // Question 5's grid prints "10 marks" under "20 marks (10 marks x2)": it is used once for each answer.
    expect(criteria('q5').map(c => c.maxMarks)).toEqual([10, 10]);
  });

  // 2022, the first sitting, prints two grid layouts no later year uses. Question 2(a) ("10 + 16 marks") is one grid
  // with two rows of marks under the same bands, one row for each skill it names ("identify + account of a reason").
  // Question 1's marks row prints each band's top with a hanging dash ("14 −", "− 12 −"): each band runs down to the
  // next one, as the scheme's other seven 14-mark grids that year print in full.
  it('2022 Question 2(a) is marked on two rows of one grid, and Question 1 reads as the other 14-mark grids', () => {
    const card = (id: string) => authored.find(c => c.id === `jc-religious-education-2022-cl-${id}`)!;
    const q2a = card('q2-a').rubric!.criteria as (Criterion & { label: string })[];
    expect(q2a.map(c => [c.label, c.maxMarks])).toEqual([['Identify', 10], ['Account of a reason', 16]]);
    expect(q2a.map(c => c.bands.map(b => b.marks[0]))).toEqual([[9, 7, 6, 4, 3, 2, 0], [14, 12, 9, 7, 4, 2, 0]]);
    expect(card('q2-a').rubric!.practiceNotes!.at(-1)).toContain('two rows of marks, 10 marks and 16 marks');
    const bands = (id: string) => card(id).rubric!.criteria[0].bands.map(b => b.marks);
    expect(bands('q1')).toEqual([[13, 14], [11, 12], [8, 9, 10], [7], [4, 5, 6], [3], [0, 1, 2]]);
    expect(bands('q1')).toEqual(bands('q13'));
    // Question 9 finishes four sentences from a box at 2 marks each; the paper's worked example earns nothing.
    expect(card('q9').rows!.map(row => [row.kind, row.marks])).toEqual([['point', 2], ['point', 2], ['point', 2], ['point', 2]]);
  });

  // 2024 prints a matching part's answers inside its criteria ("i.e. A − ... to ...; B − ..."), and Question 13(b)'s
  // run over the page: each answer is still its own line, as the scheme prints it.
  it("2024 matching parts carry the scheme's five answers, Question 13(b)'s from the top of the next page", () => {
    const guidance = (id: string) => authored.find(c => c.id === `jc-religious-education-2024-cl-${id}`)!.rubric!.criteria[0].guidance;
    for (const id of ['q3-a', 'q5-a', 'q7-a', 'q9', 'q13-b']) {
      expect(guidance(id).filter(line => /^• [A-E] ?[−–-]/.test(line)), id).toHaveLength(5);
    }
    expect(guidance('q13-b')).toContain('• A − Church to Christianity');
  });

  // A card's introduction never sends the student to a source the card does not show (desk, 15 Dec 2026).
  const SOURCE = '(?:account|cartoon|sources?|extracts?|photographs?|posters?|maps?|documents?|pictures?|images?|illustrations?|timeline|letters?|speech|diary|table|text|diagram|drawings?|paintings?|graphs?|comics?|charts?)';
  const POINTS_AT = new RegExp(`\\bfollowing (?:(?:two|three|four|\\d+) )?${SOURCE}\\b|\\b${SOURCE} (?:below|above|on the (?:previous|next|opposite) page)\\b`, 'i');
  it('a card with no source attached has no sentence that points at one', () => {
    expect(POINTS_AT.test('Look at the pictures below and answer the questions.')).toBe(true);
    expect(POINTS_AT.test('Read the following account and answer the questions which follow.')).toBe(true);
    const pointing = authored
      .filter(card => !card.sourceMaterial)
      .filter(card => `${card.stem ?? ''}\n${card.questionText}`.split(/(?<=[.?!])\s+|\n/).some(sentence => POINTS_AT.test(sentence)))
      .map(card => card.id);
    expect(pointing).toEqual([]);
  });

  // No source picture is cut through its own print (desk, 16 Dec 2026). jc_religious_education_edges.py cuts every
  // region out of the paper page and records what lies in its outermost pixels; a region with print on an edge passes
  // only as a photograph that fills its crop, looked at.
  it('no source picture is cut through its own print', () => {
    const edges: Record<string, { edges: Record<string, number>; fills: boolean }> = JSON.parse(
      readFileSync(resolve(ROOT, 'scripts/markbank/authoring/jc-religious-education-sittings/edges.json'), 'utf8'));
    const shown = new Set(authored.flatMap(card => [card.sourceMaterial, ...(card.additionalSourceMaterials ?? [])]
      .flatMap(source => source?.regions ?? [])
      .map(region => `${card.year} p${region.p} ${region.r.map(v => v.toFixed(3)).join(',')}`)));
    expect(shown.size).toBeGreaterThan(0);
    for (const key of shown) {
      expect(edges[key], `${key}: run scripts/markbank/authoring/jc_religious_education_edges.py`).toBeDefined();
      expect(edges[key].fills || Object.keys(edges[key].edges).length === 0, `${key}: ${JSON.stringify(edges[key].edges)}`).toBe(true);
    }
  });

  it('every built card is the authored card, filed under Religious Education topics in the Topic Atlas', async () => {
    const built = await loadCards('jc-religious-education', 'common');
    expect(built.map(card => card.id).sort()).toEqual(authored.map(card => card.id).sort());
    for (const card of authored) {
      const topics = [card.topicId, ...(card.additionalTopicIds ?? [])];
      expect(topics.every(topic => /^jc-religious-education-\d+-\d+$/.test(topic)), card.id).toBe(true);
      expectSavedTopics(filings, card.id, topics);
    }
  });

  // The topics are the specification's 31 learning outcomes under its three strands, and every card files under
  // one of them; the placeholder topics 0-0, 1-0 and 2-0 are gone and never reused.
  it('Religious Education topics are the 31 learning outcomes, and every card files under one', () => {
    const subject = CURRICULUM.find(entry => entry.id === 'jc-religious-education');
    const outcomes = (subject?.strands ?? []).map(strand => [strand.id, strand.subtopics.length]);
    expect(outcomes).toEqual([['jc-religious-education-0', 12], ['jc-religious-education-1', 10], ['jc-religious-education-2', 9]]);
    const ids = new Set((subject?.strands ?? []).flatMap(strand => strand.subtopics.map(topic => topic.id)));
    expect([...ids].some(id => /-\d-0$/.test(id))).toBe(false);
    for (const card of authored) for (const topic of [card.topicId, ...(card.additionalTopicIds ?? [])]) expect(ids.has(topic), `${card.id} ${topic}`).toBe(true);
  });
  // The grid panel names the scheme by the card's own subject; without this line it fell back to "French".
  it('the marking grid is named as the Religious Education scheme, never French', () => {
    expect(rubricLanguage('jc-religious-education')).toBe('Religious Education');
  });
});

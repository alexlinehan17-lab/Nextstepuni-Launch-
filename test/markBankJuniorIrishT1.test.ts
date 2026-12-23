/**
 * @license
 * SPDX-License-Identifier: Apache-2.0
 */
/* Junior Cycle Irish T1 (code 083): its own deck, apart from Irish T2 (code 001), built from
 * scripts/markbank/authoring/jc_irish_t1_sittings.json by jc_irish_t1_cards.py and build-deck. The paper and the
 * cards are in Irish. The listening questions (Roinn A, Questions 1 to 3) have no card until their recordings are
 * hosted; every other printed part has one. */
import { describe, expect, it } from 'vitest';
import { CARDS as HIGHER } from '../components/MarkBank/cards/jc-irish-t1/higher';
import { CARDS as ORDINARY } from '../components/MarkBank/cards/jc-irish-t1/ordinary';
import PICTURES from '../components/MarkBank/cards/pictures/jc-irish-t1.json';
import { rubricLanguage } from '../components/MarkBank/frenchRubric';
import { CURRICULUM } from '../curriculum';

type Card = (typeof HIGHER)[number] & Record<string, unknown>;
type Criterion = { id: string; label: string; maxMarks: number; permittedMarks: number[]; bands?: { label: string; marks: number[] }[] };
const all = [...HIGHER, ...ORDINARY] as Card[];
const sitting = (cards: Card[], year: number) => cards.filter(card => card.year === year);
const question = (card: Card) => Number(/Q(\d+)/.exec(String(card.questionRef))![1]);
const byId = (id: string) => all.find(card => card.id === id)!;

// Per sitting: the cards at each level and the marks each Roinn B question prints on the paper (225 Higher, 210
// Ordinary; Roinn A's 45 and 60 wait for the recordings).
const SITTINGS = {
  // 2024 Higher prints its "Roinn A"/"Roinn B" banners at x 69-70 (57 elsewhere): without the census's SECTION_MARGIN
  // the paper read as no section at all and none of its cards was made.
  2024: { higher: 14, ordinary: 18, hlMarks: { 4: 65, 5: 25, 6: 10, 7: 40, 8: 50, 9: 10, 10: 25 }, olMarks: { 4: 20, 5: 35, 6: 15, 7: 25, 8: 65, 9: 20, 10: 30 } },
  2025: { higher: 14, ordinary: 18, hlMarks: { 4: 65, 5: 25, 6: 10, 7: 40, 8: 50, 9: 10, 10: 25 }, olMarks: { 4: 20, 5: 35, 6: 15, 7: 25, 8: 65, 9: 20, 10: 30 } },
  2026: { higher: 15, ordinary: 18, hlMarks: { 4: 65, 5: 25, 6: 10, 7: 40, 8: 50, 9: 10, 10: 25 }, olMarks: { 4: 20, 5: 35, 6: 15, 7: 25, 8: 65, 9: 20, 10: 30 } },
} as const;

describe('Junior Cycle Irish T1', () => {
  it('cards every Roinn B part at both levels and no listening part yet', () => {
    for (const [year, want] of Object.entries(SITTINGS)) {
      expect(sitting(HIGHER as Card[], Number(year)), year).toHaveLength(want.higher);
      expect(sitting(ORDINARY as Card[], Number(year)), year).toHaveLength(want.ordinary);
    }
    expect([...new Set(all.map(card => card.year))].sort()).toEqual(Object.keys(SITTINGS).map(Number));
    for (const card of all) {
      expect(card.section, card.id).toBe('B');
      expect(question(card), card.id).toBeGreaterThanOrEqual(4);
      expect(card.subjectId, card.id).toBe('jc-irish-t1');
    }
  });

  it('opens each card on its own T1 paper, never the T2 one', () => {
    for (const card of HIGHER as Card[]) expect(card.paperFileid, card.id).toBe('JC083ALP000IV');
    for (const card of ORDINARY as Card[]) expect(card.paperFileid, card.id).toBe('JC083GLP000IV');
  });

  it('adds up, question by question, to the marks the paper prints for Roinn B', () => {
    const byQuestion = (cards: Card[]) => cards.reduce<Record<number, number>>((sum, card) => {
      sum[question(card)] = (sum[question(card)] ?? 0) + Number(card.totalMarks);
      return sum;
    }, {});
    for (const [year, want] of Object.entries(SITTINGS)) {
      expect(byQuestion(sitting(HIGHER as Card[], Number(year))), year).toEqual(want.hlMarks);
      expect(byQuestion(sitting(ORDINARY as Card[], Number(year))), year).toEqual(want.olMarks);
    }
  });

  it('keeps the parts that ask about the one text named in (a) on one card', () => {
    // Higher Q7: (b) to (d) ask about the character chosen in (a), from the novel or play named once.
    expect(byId('jc-irish-t1-2026-hl-q7-abcd').questionRef).toBe('2026 HL Q7(a)–(d)');
    expect(all.some(card => /^jc-irish-t1-2026-hl-q7-[abcd]$/.test(card.id))).toBe(false);
    // Ordinary Q5: (c) and (d) are about the text named in (a) and (b).
    expect(byId('jc-irish-t1-2026-ol-q5-abcd').questionRef).toBe('2026 OL Q5(a)–(d)');
    expect(all.some(card => /^jc-irish-t1-2026-ol-q5-[abcd]$/.test(card.id))).toBe(false);
    // 2025 Higher Q5 and Q10: (a) and (b) are about the one poem or song, and the one short story, named once.
    expect(byId('jc-irish-t1-2025-hl-q5-ab').questionRef).toBe('2025 HL Q5(a)–(b)');
    expect(byId('jc-irish-t1-2025-hl-q10-ab').questionRef).toBe('2025 HL Q10(a)–(b)');
    expect(all.some(card => /^jc-irish-t1-2025-hl-q(5|10)-[ab]$/.test(card.id))).toBe(false);
    // 2025 Ordinary Q5: (a) and (b) name the text, (c) its character, (d) and (e) are about them.
    expect(byId('jc-irish-t1-2025-ol-q5-abcde').questionRef).toBe('2025 OL Q5(a)–(e)');
    expect(all.some(card => /^jc-irish-t1-2025-ol-q5-[abcde]$/.test(card.id))).toBe(false);
    // 2024 Higher Q7: (b) asks about the event (a) describes, from the one novel or play (c) speaks about. 2024
    // Ordinary Q5: (a) and (b) name the text, (c) its character, (d) to (f) are about them.
    expect(byId('jc-irish-t1-2024-hl-q7-abc').questionRef).toBe('2024 HL Q7(a)–(c)');
    expect(byId('jc-irish-t1-2024-ol-q5-abcdef').questionRef).toBe('2024 OL Q5(a)–(f)');
    expect(all.some(card => /^jc-irish-t1-2024-(hl-q7-[abc]|ol-q5-[a-f])$/.test(card.id))).toBe(false);
  });

  it('marks every grid in whole marks from 0 to its maximum, the criteria adding to the card', () => {
    const lowest: Record<string, number> = {};
    for (const card of all.filter(c => c.rubric)) {
      const criteria = (card.rubric as { criteria: Criterion[] }).criteria;
      expect(criteria.reduce((sum, c) => sum + c.maxMarks, 0), card.id).toBe(card.totalMarks);
      for (const c of criteria) {
        expect(c.permittedMarks, `${card.id} ${c.id}`).toEqual(Array.from({ length: c.maxMarks + 1 }, (_, i) => i));
        if (!c.bands) continue;
        const covered = c.bands.flatMap(b => b.marks).sort((x, y) => x - y);
        expect(covered, `${card.id} ${c.id}`).toEqual(c.permittedMarks.slice(covered[0]));
        if (covered[0] > 0) lowest[`${card.id} ${c.id}`] = covered[0];
      }
    }
    // The grids whose lowest printed band starts above 0 (BANDS_FROM_LOWEST, as for T2).
    expect(lowest).toEqual({
      'jc-irish-t1-2024-hl-q6-b miniu': 1,
      'jc-irish-t1-2024-hl-q7-abc b': 1,
      'jc-irish-t1-2024-hl-q8 aiste': 10,
      'jc-irish-t1-2024-ol-q5-abcdef e': 4,
      'jc-irish-t1-2024-ol-q7 fogra': 5,
      'jc-irish-t1-2024-ol-q8-i cuntas': 2,
      'jc-irish-t1-2024-ol-q9-b fogra': 4,
      'jc-irish-t1-2025-hl-q6-b fath': 2,
      'jc-irish-t1-2025-hl-q8 riomhphost': 10,
      'jc-irish-t1-2025-hl-q10-ab b-fath': 1,
      'jc-irish-t1-2025-ol-q5-abcde d': 5,
      'jc-irish-t1-2026-hl-q4-d miniu': 1,
      'jc-irish-t1-2026-hl-q4-g miniu': 1,
      'jc-irish-t1-2026-hl-q8 moladh': 10,
    });
    // The long writing question is one card carrying the scheme's grid.
    const moladh = (byId('jc-irish-t1-2026-hl-q8').rubric as { criteria: Criterion[] }).criteria;
    expect(moladh.map(c => [c.id, c.maxMarks])).toEqual([['moladh', 50]]);
    expect(moladh[0].bands!.map(b => [b.label, b.marks[0], b.marks[b.marks.length - 1]]))
      .toEqual([['Ard', 44, 50], ['Meán', 26, 43], ['Íseal', 10, 25]]);
    expect(rubricLanguage('jc-irish-t1')).toBe('Irish');
    // A band's bullet printed 0.3 pt below its own words is still one row with them (2024 OL Q7, Íseal).
    const fogra = (byId('jc-irish-t1-2024-ol-q7').rubric as { criteria: Criterion[] }).criteria.find(c => c.id === 'fogra')!;
    const iseal = (fogra.bands as { label: string; marks: number[]; guidance?: string[] }[]).find(b => b.label === 'Íseal')!;
    expect(iseal.guidance!.slice(0, 2)).toEqual(['Iarracht ar achoimre ar 1 - 5 phointe eolais', 'Eolas bearnach nó míchruinn nó lochtach']);
  });

  it('carries the prescribed-text deduction on exactly the cards the Aguisín names', () => {
    const named = all.filter(card => JSON.stringify(card.rubric ?? {}).includes('Imlitir 0015/2023')).map(card => card.id);
    expect(named.sort()).toEqual([
      'jc-irish-t1-2025-hl-q10-ab', 'jc-irish-t1-2025-hl-q5-ab', 'jc-irish-t1-2025-hl-q8',
      'jc-irish-t1-2025-ol-q10', 'jc-irish-t1-2025-ol-q5-abcde',
      'jc-irish-t1-2026-hl-q10-a', 'jc-irish-t1-2026-hl-q5-a', 'jc-irish-t1-2026-hl-q8',
      'jc-irish-t1-2026-ol-q10', 'jc-irish-t1-2026-ol-q5-abcd',
    ]);
    // 2024 Higher prints the older Aguisín (Imlitir 0036/2018); the 2024 Ordinary scheme prints none.
    const older = all.filter(card => JSON.stringify(card.rubric ?? {}).includes('Imlitir 0036/2018')).map(card => card.id);
    expect(older.sort()).toEqual(['jc-irish-t1-2024-hl-q10-a', 'jc-irish-t1-2024-hl-q5', 'jc-irish-t1-2024-hl-q8']);
  });

  it('lifts the circled words and the choices exactly as printed, fadas and all', () => {
    const rows = (id: string) => (byId(id).rows as { verbatim: string }[]).map(row => row.verbatim);
    expect(rows('jc-irish-t1-2026-hl-q6-a')).toEqual(['bhfód', 'Is', 'tíre', 'D’fhreastail', 'Bíonn']);
    expect(rows('jc-irish-t1-2026-ol-q9-a')).toEqual(['i', 'Bhain', 'bhliain', 'mó', 'Éirinn']);
    expect(rows('jc-irish-t1-2026-ol-q4-a')).toEqual(['Fíor', 'Fíor', 'Fíor', 'Bréagach', 'Bréagach']);
    expect(rows('jc-irish-t1-2025-hl-q6-a')).toEqual(['Éireannach', 'Tógann', 'múineann', 'Chiarraí', 'd’oibrigh']);
    expect(rows('jc-irish-t1-2025-ol-q9-a')).toEqual(['áit', 'bhí', 'Cluichí', 'chapall', 'dó']);
    expect(rows('jc-irish-t1-2025-ol-q4-a')).toEqual(['Fíor', 'Fíor', 'Fíor', 'Fíor', 'Bréagach']);
    expect(byId('jc-irish-t1-2026-ol-q8-a').questionChoices).toEqual(['Anuraidh', 'Le linn ré an Ghorta Mhóir', 'Sa bhliain 2007']);
    expect(rows('jc-irish-t1-2024-hl-q6-a')).toEqual(['hidirbhliana', 'iontu', 'ndéantar', 'Beidh', 'Glacfar']);
    expect(rows('jc-irish-t1-2024-ol-q9-a')).toEqual(['Tá', 'duine', 'san', 'mbun', 'do']);
    expect(rows('jc-irish-t1-2024-ol-q4-a')).toEqual(['Bréagach', 'Fíor', 'Bréagach', 'Bréagach', 'Fíor']);
    expect(rows('jc-irish-t1-2024-hl-q4-a')).toEqual(['Fíor', 'Bréagach', 'Fíor']);
    expect(byId('jc-irish-t1-2024-ol-q8-a').questionChoices).toEqual(['Cluiche Sudoku', 'Cluiche focal ar líne', 'Cluiche éisteachta ar an bhfón']);
    // The 2024 Ordinary Q10 title closes with U+055A, as printed (Calibri's glyph 6722, drawn as a right quote).
    expect(byId('jc-irish-t1-2024-ol-q10').questionText).toContain('‘An caitheamh aimsire is fearr liom\u055A.');
    expect(byId('jc-irish-t1-2025-ol-q8-a').questionChoices).toEqual(['Sa bhliain 2025', 'Thart ar dheich mbliana ó shin', 'Anuraidh']);
  });

  it('prints in the question every statement or sentence a tick or circle answer is about', () => {
    // A row's note names the printed statement it marks; the student must see that statement before the reveal.
    const ticks = all.filter(card => ((card.rows ?? []) as { contextNote?: string }[]).some(row => /^(\(\w+\)|\d+\.) /.test(row.contextNote ?? '')));
    expect(ticks.map(card => card.id).sort()).toEqual([
      'jc-irish-t1-2024-hl-q4-a', 'jc-irish-t1-2024-hl-q6-a', 'jc-irish-t1-2024-ol-q4-a', 'jc-irish-t1-2024-ol-q9-a',
      'jc-irish-t1-2025-hl-q4-a', 'jc-irish-t1-2025-hl-q6-a', 'jc-irish-t1-2025-ol-q4-a', 'jc-irish-t1-2025-ol-q9-a',
      'jc-irish-t1-2026-hl-q4-a', 'jc-irish-t1-2026-hl-q6-a', 'jc-irish-t1-2026-ol-q4-a', 'jc-irish-t1-2026-ol-q9-a',
    ]);
    for (const card of ticks) {
      for (const row of card.rows as { contextNote?: string }[]) {
        if (row.contextNote) expect(card.questionText, card.id).toContain(row.contextNote);
      }
    }
  });

  it('draws on the card the picture a question asks about', () => {
    expect(Object.keys(PICTURES.cards)).toEqual(['jc-irish-t1-2024-hl-q8', 'jc-irish-t1-2025-hl-q8', 'jc-irish-t1-2026-hl-q8']);
    expect(PICTURES.cuts).toEqual([]);
  });

  it('files every card under a printed Irish T1 learning outcome', () => {
    const subject = CURRICULUM.find(s => s.id === 'jc-irish-t1')!;
    const ids = new Set(subject.strands.flatMap(strand => strand.subtopics.map(topic => topic.id)));
    expect(ids.size).toBe(52);
    for (const card of all) expect(ids.has(String(card.topicId)), card.id).toBe(true);
  });
});

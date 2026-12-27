/**
 * @license
 * SPDX-License-Identifier: Apache-2.0
 */
/* Junior Cycle Irish T1 (code 083): its own deck, apart from Irish T2 (code 001), built from
 * scripts/markbank/authoring/jc_irish_t1_sittings.json by jc_irish_t1_cards.py and build-deck. The paper and the
 * cards are in Irish. Every printed part has a card; each listening one (Roinn A, Questions 1 to 3) carries its
 * year's SEC recording, JC083ZLP017IV.mp3. */
import { createHash } from 'node:crypto';
import { readFileSync } from 'node:fs';
import { join } from 'node:path';
import { describe, expect, it } from 'vitest';
import { CARDS as HIGHER } from '../components/MarkBank/cards/jc-irish-t1/higher';
import { CARDS as ORDINARY } from '../components/MarkBank/cards/jc-irish-t1/ordinary';
import HOSTED from '../components/MarkBank/hostedAudio.json';
import type { PictureCuts } from '../components/MarkBank/pictureCuts';
import PICTURES from '../components/MarkBank/cards/pictures/jc-irish-t1.json';
import { rubricLanguage } from '../components/MarkBank/frenchRubric';
import { CURRICULUM } from '../curriculum';

type Card = (typeof HIGHER)[number] & Record<string, unknown>;
type Criterion = { id: string; label: string; maxMarks: number; permittedMarks: number[]; bands?: { label: string; marks: number[] }[] };
const all = [...HIGHER, ...ORDINARY] as Card[];
const sitting = (cards: Card[], year: number) => cards.filter(card => card.year === year);
const written = (cards: Card[], year: number) => sitting(cards, year).filter(card => card.section === 'B');
const question = (card: Card) => Number(/Q(\d+)/.exec(String(card.questionRef))![1]);
const byId = (id: string) => all.find(card => card.id === id)!;

// Per sitting: the cards at each level and the marks each Roinn B question prints on the paper (225 Higher, 210
// Ordinary; Roinn A's 45 and 60 are below).
const SITTINGS = {
  // 2022: the schemes misprint several question totals ("Ceist 4 = 55" on the Higher, "45 marc" over Ordinary Q10);
  // the cards carry the marks the paper prints and the parts add to.
  2022: { higher: 15, ordinary: 18, hlMarks: { 4: 65, 5: 25, 6: 10, 7: 40, 8: 50, 9: 10, 10: 25 }, olMarks: { 4: 20, 5: 25, 6: 15, 7: 35, 8: 65, 9: 20, 10: 30 } },
  // 2023 Higher Q9 is headed 10 marks on the paper and the scheme, but the scheme's items add to 9: six 1-mark
  // corrections in (a) and 1 + 1 + 1 in (b). Its cards carry the 9 the scheme prints (SCHEME_SHORT in the cards script).
  2023: { higher: 14, ordinary: 18, hlMarks: { 4: 65, 5: 25, 6: 10, 7: 40, 8: 50, 9: 9, 10: 25 }, olMarks: { 4: 20, 5: 35, 6: 15, 7: 25, 8: 65, 9: 20, 10: 30 } },
  // 2024 Higher prints its "Roinn A"/"Roinn B" banners at x 69-70 (57 elsewhere): without the census's SECTION_MARGIN
  // the paper read as no section at all and none of its cards was made.
  2024: { higher: 14, ordinary: 18, hlMarks: { 4: 65, 5: 25, 6: 10, 7: 40, 8: 50, 9: 10, 10: 25 }, olMarks: { 4: 20, 5: 35, 6: 15, 7: 25, 8: 65, 9: 20, 10: 30 } },
  2025: { higher: 14, ordinary: 18, hlMarks: { 4: 65, 5: 25, 6: 10, 7: 40, 8: 50, 9: 10, 10: 25 }, olMarks: { 4: 20, 5: 35, 6: 15, 7: 25, 8: 65, 9: 20, 10: 30 } },
  2026: { higher: 15, ordinary: 18, hlMarks: { 4: 65, 5: 25, 6: 10, 7: 40, 8: 50, 9: 10, 10: 25 }, olMarks: { 4: 20, 5: 35, 6: 15, 7: 25, 8: 65, 9: 20, 10: 30 } },
} as const;

// Roinn A as printed: every part, its marks (3 an answer at Higher, 5 at Ordinary), and the parts answered by a picture.
// The answer of a row of unnumbered pictures is its place in the row; a named picture's is its printed name.
const LISTENING: Record<number, { hl: string; ol: string; pictures: Record<string, string> }> = {
  2026: { hl: '1a 1b 1c 1d 2a 2b 2c 2d 3a 3b 3c 3d 3e', ol: '1a 1b 1c 1d 2a 2b 2c 2d 3a 3b 3c 3d', pictures: { 'q3-a': 'Gaelscoil' } },
  2025: { hl: '1a 1b 1c 1d 2a 2b 2c 2d 2e 3a 3b 3c 3d', ol: '1a 1b 1c 1d 2a 2b 2c 2d 3a 3b 3c 3d', pictures: { 'q1-a': 'Third picture from the left', 'q3-a': 'Railí' } },
  2024: { hl: '1a 1b 1c 1d 1e 2a 2b 2c 2d 3a 3b 3c 3d', ol: '1a 1b 1c 1d 2a 2b 2c 2d 3a 3b 3c 3d', pictures: { 'q1-b': 'Third picture from the left', 'q2-a': 'Dé Sathairn' } },
  2023: { hl: '1a 1b 1c 1d 2a 2b 2c 2d 3a 3b 3c 3d', ol: '1a 1b 1c 1d 2a 2b 2c 2d 3a 3b 3c 3d', pictures: { 'q1-a': 'Second picture from the left', 'q3-a': 'Drámaíocht' } },
  2022: { hl: '1a 1b 1c 1d 1e 2a 2b 2c 3a 3b 3c 3d', ol: '1a 1b 1c 1d 2a 2b 2c 2d 3a 3b 3c 3d', pictures: { 'q1-a': 'FÉILE LITEARTHA', 'q2-a': 'Second picture from the left' } },
};

describe('Junior Cycle Irish T1', () => {
  it('cards every Roinn B part at both levels, and Roinn A apart from it', () => {
    for (const [year, want] of Object.entries(SITTINGS)) {
      expect(written(HIGHER as Card[], Number(year)), year).toHaveLength(want.higher);
      expect(written(ORDINARY as Card[], Number(year)), year).toHaveLength(want.ordinary);
    }
    expect([...new Set(all.map(card => card.year))].sort()).toEqual(Object.keys(SITTINGS).map(Number));
    for (const card of all) {
      expect(card.section, card.id).toBe(question(card) <= 3 ? 'A' : 'B');
      expect(Boolean(card.audioMaterial), card.id).toBe(card.section === 'A');
      expect(card.subjectId, card.id).toBe('jc-irish-t1');
    }
  });

  it.each(Object.keys(LISTENING).map(Number))('cards each %i listening part with its printed marks and the SEC recording', year => {
    const heard = (cards: Card[]) => sitting(cards, year).filter(card => card.section === 'A');
    for (const [cards, level, marks] of [[HIGHER, 'hl', 45], [ORDINARY, 'ol', 60]] as const) {
      const listening = heard(cards as Card[]);
      expect(listening.map(card => card.questionRef)).toEqual(LISTENING[year][level].split(' ')
        .map(part => `${year} ${level.toUpperCase()} Q${part[0]}(${part[1]})`));
      expect(listening.reduce((sum, card) => sum + Number(card.totalMarks), 0), level).toBe(marks);
      for (const card of listening) {
        const audio = card.audioMaterial as NonNullable<Card['audioMaterial']>;
        expect(audio.secFileid, card.id).toBe('JC083ZLP017IV.mp3');
        expect(audio.canonicalUrl, card.id).toBe(`https://www.examinations.ie/archive/exampapers/${year}/JC083ZLP017IV.mp3`);
        expect(audio.label, card.id).toBe(`Ceist ${question(card)}`);
        expect(audio.presentationNote, card.id).toMatch(new RegExp(`Ceist ${question(card)} starts at about \\d+:\\d\\d\\.`));
        expect(['jc-irish-t1-5-1', 'jc-irish-t1-5-2'], card.id).toContain(card.topicId);
        expect(JSON.stringify(card), card.id).not.toMatch(/T[ée]ipscript/i);
      }
    }
    expect(HOSTED, 'its recording is hosted').toContain(`audio/${year}/JC083ZLP017IV.mp3`);
    const drawn = heard(ORDINARY as Card[]).filter(card => card.questionFigure);
    expect(Object.fromEntries(drawn.map(card => [card.id.replace(`jc-irish-t1-${year}-ol-`, ''),
      (card.rows as { verbatim: string }[]).map(row => row.verbatim).join()]))).toEqual(LISTENING[year].pictures);
    expect(heard(HIGHER as Card[]).some(card => card.questionFigure)).toBe(false);
    for (const card of drawn) {
      const figure = card.questionFigure as { src: string; srcHash: string; includesPrompt: boolean };
      expect(card.sourceMaterial, card.id).toBeUndefined();
      expect(figure.src).toBe(`/exam-figures/jc-irish-t1/markbank/${card.id.replace(/-[a-e]$/, '')}.png`);
      expect(figure.includesPrompt, card.id).toBe(false);
      expect(createHash('md5').update(readFileSync(join(process.cwd(), 'public', figure.src))).digest('hex'), card.id).toBe(figure.srcHash);
    }
  });

  // Three Ordinary ticks the scheme prints disagree with the Higher scheme or paper for the same recording. The card
  // keeps the scheme's tick and says so in its practice note, which shows after the reveal.
  it('keeps the scheme’s tick where the two levels disagree, and says so', () => {
    for (const [id, tick, other] of [
      ['jc-irish-t1-2026-ol-q1-a', 'Bainisteoir ar RTÉ', 'Ard-Stiúrthóir TG4'], ['jc-irish-t1-2026-ol-q1-b', '2017', '1999'],
      ['jc-irish-t1-2023-ol-q2-a', 'I nDún Droma', 'i nDún Garbhán'],
    ]) {
      expect((byId(id).rows as { verbatim: string }[]).map(row => row.verbatim), id).toEqual([tick]);
      expect(byId(id).practiceNotes?.join(' '), id).toContain(other);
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
      expect(byQuestion(written(HIGHER as Card[], Number(year))), year).toEqual(want.hlMarks);
      expect(byQuestion(written(ORDINARY as Card[], Number(year))), year).toEqual(want.olMarks);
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
    // 2023 Higher Q7: (a) and (b) are about the one novel or play named above them; Ordinary Q5 as in 2024.
    expect(byId('jc-irish-t1-2023-hl-q7-ab').questionRef).toBe('2023 HL Q7(a)–(b)');
    expect(byId('jc-irish-t1-2023-ol-q5-abcdef').questionRef).toBe('2023 OL Q5(a)–(f)');
    expect(all.some(card => /^jc-irish-t1-2023-(hl-q7-[ab]|ol-q5-[a-f])$/.test(card.id))).toBe(false);
    // 2022 Higher Q7 (a)-(d) and Q10 (a)-(b) are about the one novel or film named above them; Ordinary Q5 as above.
    expect(byId('jc-irish-t1-2022-hl-q7-abcd').questionRef).toBe('2022 HL Q7(a)–(d)');
    expect(byId('jc-irish-t1-2022-hl-q10-ab').questionRef).toBe('2022 HL Q10(a)–(b)');
    expect(byId('jc-irish-t1-2022-ol-q5-abcd').questionRef).toBe('2022 OL Q5(a)–(d)');
    expect(all.some(card => /^jc-irish-t1-2022-(hl-q7-[a-d]|hl-q10-[ab]|ol-q5-[a-d])$/.test(card.id))).toBe(false);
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
      'jc-irish-t1-2022-hl-q6-b miniu': 2,
      'jc-irish-t1-2022-hl-q7-abcd caineadh': 2,
      'jc-irish-t1-2022-hl-q7-abcd ceist': 2,
      'jc-irish-t1-2022-hl-q7-abcd miniu': 2,
      'jc-irish-t1-2022-hl-q7-abcd moladh': 2,
      'jc-irish-t1-2022-hl-q10-ab miniu': 2,
      'jc-irish-t1-2022-ol-q5-abcd c': 4,
      'jc-irish-t1-2022-ol-q5-abcd d-fath': 1,
      'jc-irish-t1-2022-ol-q6-a cuis1': 1,
      'jc-irish-t1-2022-ol-q6-a cuis2': 1,
      'jc-irish-t1-2022-ol-q7 cur-sios': 10,
      'jc-irish-t1-2022-ol-q8-i cuntas': 2,
      'jc-irish-t1-2022-ol-q9-b fogra': 4,
      'jc-irish-t1-2023-hl-q4-f tvuit': 4,
      'jc-irish-t1-2023-hl-q6-b miniu': 2,
      'jc-irish-t1-2023-hl-q7-ab fath1': 2,
      'jc-irish-t1-2023-hl-q7-ab fath2': 2,
      'jc-irish-t1-2023-hl-q8 alt': 10,
      'jc-irish-t1-2023-ol-q5-abcdef e': 4,
      'jc-irish-t1-2023-ol-q7 blag': 5,
      'jc-irish-t1-2023-ol-q8-i cuntas': 2,
      'jc-irish-t1-2023-ol-q9-b fogra': 4,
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
    // A bullet the scheme wraps inside its brackets is one bullet: the Íseal band on every Higher essay card once
    // broke "(aimsirí na mbriathra, séimhiú," from "urú, ...) ar chaighdeán íseal".
    for (const year of [2022, 2023, 2024, 2025, 2026]) {
      const essay = (byId(`jc-irish-t1-${year}-hl-q8`).rubric as { criteria: Criterion[] }).criteria[0];
      const low = (essay.bands as { label: string; guidance?: string[] }[]).find(b => b.label === 'Íseal')!;
      expect(low.guidance, `${year}`).toContain('Litriú, poncaíocht agus gramadach (aimsirí na mbriathra, séimhiú, urú, an chlaoninsint, réamhfhocail, díochlaontaí na n-ainmfhocal, srl.) ar chaighdeán íseal');
    }
    for (const card of all) {
      for (const c of ((card.rubric as { criteria?: Criterion[] } | undefined)?.criteria ?? [])) {
        for (const b of (c.bands ?? []) as { guidance?: string[] }[]) {
          for (const line of b.guidance ?? []) expect(line.trim(), `${card.id} ${c.id}`).not.toMatch(/[,(]$/);
        }
      }
    }
  });

  it('carries the prescribed-text deduction on exactly the cards the Aguisín names', () => {
    const named = all.filter(card => JSON.stringify(card.rubric ?? {}).includes('Imlitir 0015/2023')).map(card => card.id);
    expect(named.sort()).toEqual([
      'jc-irish-t1-2025-hl-q10-ab', 'jc-irish-t1-2025-hl-q5-ab', 'jc-irish-t1-2025-hl-q8',
      'jc-irish-t1-2025-ol-q10', 'jc-irish-t1-2025-ol-q5-abcde',
      'jc-irish-t1-2026-hl-q10-a', 'jc-irish-t1-2026-hl-q5-a', 'jc-irish-t1-2026-hl-q8',
      'jc-irish-t1-2026-ol-q10', 'jc-irish-t1-2026-ol-q5-abcd',
    ]);
    // 2023 and 2024 Higher print the older Aguisín (Imlitir 0036/2018); the 2024 Ordinary scheme prints none. The
    // 2023 Ordinary one heads itself "5, 8 and 10" but sets out its deductions for Ceist 5 and Ceist 7.
    const older = all.filter(card => JSON.stringify(card.rubric ?? {}).includes('Imlitir 0036/2018')).map(card => card.id);
    expect(older.sort()).toEqual([
      'jc-irish-t1-2023-hl-q10-a', 'jc-irish-t1-2023-hl-q5', 'jc-irish-t1-2023-hl-q8',
      'jc-irish-t1-2023-ol-q5-abcdef', 'jc-irish-t1-2023-ol-q7',
      'jc-irish-t1-2024-hl-q10-a', 'jc-irish-t1-2024-hl-q5', 'jc-irish-t1-2024-hl-q8',
    ]);
    // 2022 Higher prints Imlitir 0035/2018. Its lead line names Ceist 5, 8 and 10, but it sets out its deductions for
    // Ceist 5, 7 and 10, the three prescribed-text questions; the 2022 Ordinary scheme prints none.
    const y2018 = all.filter(card => JSON.stringify(card.rubric ?? {}).includes('Imlitir 0035/2018')).map(card => card.id);
    expect(y2018.sort()).toEqual(['jc-irish-t1-2022-hl-q10-ab', 'jc-irish-t1-2022-hl-q5', 'jc-irish-t1-2022-hl-q7-abcd']);
  });

  it('prints each item of a printed list on its own line, as the paper sets them apart', () => {
    // 2024 Higher Q7(c) prints six items in one row, apart by wide gaps; read as one line they ran together and a
    // student could not tell that "úsáid teanga" is one item.
    const lines = (id: string) => String(byId(id).questionText).split('\n');
    expect(lines('jc-irish-t1-2024-hl-q7-abc')).toEqual(expect.arrayContaining(['an t-údar', 'carachtar', 'téama', 'suíomh', 'úsáid teanga', 'teachtaireacht']));
    expect(lines('jc-irish-t1-2023-hl-q7-ab')).toEqual(expect.arrayContaining(['tús', 'críoch', 'suíomh', 'buaicphointe', 'eachtra']));
    expect(lines('jc-irish-t1-2023-hl-q10-a')).toEqual(expect.arrayContaining(['seatanna', 'ceol/fuaim', 'dathanna', 'soilsiú', 'feisteas']));
    expect(lines('jc-irish-t1-2024-hl-q7-abc').some(line => line.includes('téama suíomh'))).toBe(false);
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
    expect(rows('jc-irish-t1-2023-hl-q6-a')).toEqual(['Gaeltachta', 'ar', 'Rinneadh', 'an', 'áit']);
    // 2022 Higher (iv): the scheme circles the first of three words and prints it "d'foilsíodh"; the card keeps the
    // scheme's answer as printed, and its practice note gives the paper's "d’fhoilsigh".
    expect(rows('jc-irish-t1-2022-hl-q6-a')).toEqual(['do', 'bhuaigh', "d'foilsíodh", 'léi', 'bliana']);
    expect(byId('jc-irish-t1-2022-hl-q6-a').practiceNotes![0]).toContain('d’fhoilsigh');
    expect(rows('jc-irish-t1-2022-ol-q9-a')).toEqual(['cónaí', 'Béarla', 'Ghlac', 'uirthi', 'bliana']);
    expect(rows('jc-irish-t1-2022-ol-q4-a')).toEqual(['Fíor', 'Fíor', 'Bréagach', 'Fíor', 'Bréagach']);
    expect(byId('jc-irish-t1-2022-hl-q4-a').questionChoices).toEqual([
      'Ní raibh mórán cumais tógála iontu.', 'Ba thógálaithe maithe agus innealtóirí den scoth iad.',
      'Thaisteal siad go Sasana agus thóg siad ciorcal cloch Stonehenge.',
    ]);
    expect(rows('jc-irish-t1-2022-hl-q4-b')).toEqual(['Tógadh na pirimidí agus Stonehenge thart ar an am céanna.']);
    expect(byId('jc-irish-t1-2022-ol-q8-a').questionChoices).toEqual(['Lá Ceiliúrtha na hÉireann', 'Lá Ceiliúrtha TG4', 'Cruinniú na nÓg']);
    expect(rows('jc-irish-t1-2023-ol-q9-a')).toEqual(['daoine', 'i', 'Chiarraí', 'Ghlac', 'bhí']);
    expect(rows('jc-irish-t1-2023-ol-q4-a')).toEqual(['Fíor', 'Fíor', 'Bréagach', 'Bréagach', 'Fíor']);
    expect(byId('jc-irish-t1-2023-hl-q4-a').questionChoices).toEqual([
      'Iomrá a chur le hOirthear Bhéal Feirste.', 'Daoine a aontú agus an difríocht eatarthu a laghdú.',
      'Buíon daoine a sheoladh go hOirthear Bhéal Feirste.',
    ]);
    expect(byId('jc-irish-t1-2023-ol-q8-a').questionChoices).toEqual([
      'Scéal faoi Bridget Bhreathnach', 'Scéal béaloidis faoi Ros Muc i gConamara', 'Scéal béaloidis faoi Labhraidh Loinsigh',
    ]);
  });

  it('prints in the question every statement or sentence a tick or circle answer is about', () => {
    // A row's note names the printed statement it marks; the student must see that statement before the reveal.
    const ticks = all.filter(card => ((card.rows ?? []) as { contextNote?: string }[]).some(row => /^(\(\w+\)|\d+\.) /.test(row.contextNote ?? '')));
    expect(ticks.map(card => card.id).sort()).toEqual([
      'jc-irish-t1-2022-hl-q6-a', 'jc-irish-t1-2022-ol-q4-a', 'jc-irish-t1-2022-ol-q9-a',
      'jc-irish-t1-2023-hl-q6-a', 'jc-irish-t1-2023-ol-q4-a', 'jc-irish-t1-2023-ol-q9-a',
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

  it('keeps the practice note on a points card, where the scheme prints no per-item mark or falls short', () => {
    // The cards script once wrote practice notes only for grid cards, so these points cards lost theirs.
    const noted = all.filter(card => card.kind === 'question' && (card.practiceNotes ?? []).length > 0).map(card => card.id).sort();
    expect(noted).toEqual([
      'jc-irish-t1-2022-hl-q4-d', 'jc-irish-t1-2022-hl-q6-a', 'jc-irish-t1-2022-hl-q9-c',
      'jc-irish-t1-2023-hl-q9-a', 'jc-irish-t1-2023-ol-q2-a', 'jc-irish-t1-2023-ol-q9-a', 'jc-irish-t1-2024-hl-q6-a',
      'jc-irish-t1-2026-ol-q1-a', 'jc-irish-t1-2026-ol-q1-b',
    ]);
    const q9 = all.find(card => card.id === 'jc-irish-t1-2023-hl-q9-a');
    expect(q9?.practiceNotes?.[0]).toContain('which makes 9');
  });

  it('keeps the original full pages and shows each reviewed extract on its question', () => {
    const whole = [
      'jc-irish-t1-2022-hl-q6-b', 'jc-irish-t1-2022-hl-q8',
      'jc-irish-t1-2023-hl-q6-b', 'jc-irish-t1-2023-hl-q8', 'jc-irish-t1-2024-hl-q8', 'jc-irish-t1-2025-hl-q8', 'jc-irish-t1-2026-hl-q8',
    ];
    const extracts = {
      2022: 'hl-q10-ab hl-q5 hl-q6-a hl-q7-abcd hl-q9-a hl-q9-b hl-q9-c ol-q10 ol-q5-abcd ol-q7 ol-q8-g ol-q8-h ol-q8-i ol-q9-a ol-q9-b',
      2023: 'hl-q10-a hl-q5 hl-q6-a hl-q9-a ol-q10 ol-q7 ol-q8-h ol-q8-i ol-q9-a ol-q9-b',
      2024: 'hl-q10-a hl-q4-e hl-q4-f hl-q5 hl-q6-a hl-q6-b hl-q9-a hl-q9-b ol-q10 ol-q8-h ol-q8-i ol-q9-a ol-q9-b',
      2025: 'hl-q10-ab hl-q4-f hl-q5-ab hl-q6-a hl-q6-b hl-q9-a ol-q10 ol-q5-abcde ol-q8-i ol-q9-a ol-q9-b',
      2026: 'hl-q10-a hl-q5-a hl-q6-a hl-q6-b hl-q9-a hl-q9-b ol-q10 ol-q5-abcd ol-q8-i ol-q9-a ol-q9-b',
    };
    const pieces = Object.entries(extracts).flatMap(([year, parts]) =>
      parts.split(' ').map(part => `jc-irish-t1-${year}-${part}`));
    const { cards, cuts } = PICTURES as unknown as PictureCuts;
    expect(Object.keys(cards).sort()).toEqual([...whole, ...pieces].sort());
    expect(cuts).toHaveLength(54);
    for (const id of [...whole, ...pieces]) {
      expect(cards[id], id).toHaveLength(1);
      expect(cards[id][0][1], id).toHaveLength(whole.includes(id) ? 0 : 1);
    }
  });

  it('files every card under a printed Irish T1 learning outcome', () => {
    const subject = CURRICULUM.find(s => s.id === 'jc-irish-t1')!;
    const ids = new Set(subject.strands.flatMap(strand => strand.subtopics.map(topic => topic.id)));
    expect(ids.size).toBe(52);
    for (const card of all) expect(ids.has(String(card.topicId)), card.id).toBe(true);
  });
});

it('pays one example of each requested property of the tomb from the shared list', () => {
  const card = byId('jc-irish-t1-2022-hl-q4-d');
  if (card.kind !== 'question') throw new Error('Missing tomb task');
  expect(card.rows.map(r => r.verbatim)).toEqual(['sampla den tábhacht', 'den tsofaisticiúlacht']);
  expect(card.rows[0].group).toMatchObject({ claimMax: 1, perOption: 5 });
  expect(card.rows[0].group?.options).toHaveLength(6);
  expect(card.rows[1].group).toEqual(card.rows[0].group);
});

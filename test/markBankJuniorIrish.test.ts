/**
 * @license
 * SPDX-License-Identifier: Apache-2.0
 */
/* Junior Cycle Irish (T2): the Irish lane's deck, built from
 * scripts/markbank/authoring/jc_irish_sittings.json by jc_irish_cards.py and
 * build-deck. Every printed part has a card, but for the listening questions
 * (Roinn A, Questions 1 to 3) of a sitting whose recording is not yet named.
 * Each listening card carries its year's SEC recording, JC001ZLP017IV.mp3. */
import { createHash } from 'node:crypto';
import { readdirSync, readFileSync } from 'node:fs';
import { join } from 'node:path';
import { inflateSync } from 'node:zlib';
import { describe, expect, it } from 'vitest';
import { CARDS as HIGHER } from '../components/MarkBank/cards/jc-irish/higher';
import { CARDS as ORDINARY } from '../components/MarkBank/cards/jc-irish/ordinary';
import HOSTED from '../components/MarkBank/hostedAudio.json';
import type { PictureCuts } from '../components/MarkBank/pictureCuts';
import PICTURES from '../components/MarkBank/cards/pictures/jc-irish.json';
import { rubricLanguage } from '../components/MarkBank/frenchRubric';
import { irishPictureTickTraces } from '../scripts/markbank/jcIrishScheme.mjs';
import { normalise } from '../scripts/markbank/schemeText.mjs';

type Card = (typeof HIGHER)[number] & Record<string, unknown>;
type Criterion = { id: string; label: string; maxMarks: number; permittedMarks: number[]; bands?: { label: string; marks: number[] }[] };
const all = [...HIGHER, ...ORDINARY] as Card[];
const sitting = (cards: Card[], year: number) => cards.filter(card => card.year === year);
const question = (card: Card) => Number(/Q(\d+)/.exec(String(card.questionRef))![1]);

// An 8-bit, non-interlaced PNG (grey, RGB or RGBA), read to one grey value per pixel.
function readPng(path: string) {
  const buf = readFileSync(path);
  const width = buf.readUInt32BE(16), height = buf.readUInt32BE(20), depth = buf[24], colour = buf[25];
  const channels = ({ 0: 1, 2: 3, 6: 4 } as Record<number, number>)[colour];
  if (depth !== 8 || !channels || buf[28] !== 0) throw new Error(`${path}: unsupported PNG`);
  const idat: Buffer[] = [];
  for (let at = 8; at < buf.length;) {
    const size = buf.readUInt32BE(at), type = buf.toString('ascii', at + 4, at + 8);
    if (type === 'IDAT') idat.push(buf.subarray(at + 8, at + 8 + size));
    at += size + 12;
  }
  const raw = inflateSync(Buffer.concat(idat)), stride = width * channels, px = Buffer.alloc(stride * height);
  for (let y = 0; y < height; y++) {
    const filter = raw[y * (stride + 1)], row = y * stride;
    for (let i = 0; i < stride; i++) {
      const value = raw[y * (stride + 1) + 1 + i];
      const a = i >= channels ? px[row + i - channels] : 0, b = y ? px[row - stride + i] : 0;
      const c = i >= channels && y ? px[row - stride + i - channels] : 0;
      const p = a + b - c, pa = Math.abs(p - a), pb = Math.abs(p - b), pc = Math.abs(p - c);
      const pred = [0, a, b, (a + b) >> 1, pa <= pb && pa <= pc ? a : pb <= pc ? b : c][filter];
      px[row + i] = (value + pred) & 0xff;
    }
  }
  const gray = (x: number, y: number) => {
    const at = y * stride + x * channels;
    return channels === 1 ? px[at] : 0.299 * px[at] + 0.587 * px[at + 1] + 0.114 * px[at + 2];
  };
  return { width, height, gray };
}

// Per sitting: the Roinn B cards at each level and the marks each Roinn B question prints on the paper.
const SITTINGS = {
  2026: { higher: 18, ordinary: 24, hlMarks: { 4: 65, 5: 40, 6: 50, 7: 10, 8: 25, 9: 10, 10: 25 }, olMarks: { 4: 20, 5: 20, 6: 30, 7: 80, 8: 25, 9: 35 } },
  2025: { higher: 19, ordinary: 25, hlMarks: { 4: 65, 5: 40, 6: 50, 7: 10, 8: 25, 9: 10, 10: 25 }, olMarks: { 4: 20, 5: 20, 6: 30, 7: 80, 8: 25, 9: 35 } },
  2024: { higher: 19, ordinary: 25, hlMarks: { 4: 65, 5: 40, 6: 50, 7: 10, 8: 25, 9: 10, 10: 25 }, olMarks: { 4: 20, 5: 20, 6: 30, 7: 80, 8: 25, 9: 35 } },
  2023: { higher: 19, ordinary: 25, hlMarks: { 4: 65, 5: 40, 6: 50, 7: 10, 8: 25, 9: 10, 10: 25 }, olMarks: { 4: 20, 5: 20, 6: 30, 7: 80, 8: 25, 9: 35 } },
  2022: { higher: 17, ordinary: 25, hlMarks: { 4: 65, 5: 40, 6: 50, 7: 10, 8: 25, 9: 10, 10: 25 }, olMarks: { 4: 20, 5: 20, 6: 30, 7: 80, 8: 25, 9: 35 } },
} as const;

// Per sitting: the Roinn A (Cluastuiscint) parts the paper prints, and what the scheme ticks where a part asks which
// of a row of unnumbered pictures goes with what is heard (its place, or the words printed on it).
const LISTENING: Record<number, { hl: string; ol: string; pictures: Record<string, string> }> = {
  2026: { hl: '1a 1b 1c 1d 2a 2b 2c 3a 3b 3c 3d 3e', ol: '1a 1b 1c 1d 2a 2b 2c 2d 3a 3b 3c 3d', pictures: { 'q1-a': 'Fourth picture from the left' } },
  2025: { hl: '1a 1b 1c 1d 1e 2a 2b 2c 2d 2e 3a 3b 3c 3d', ol: '1a 1b 1c 1d 2a 2b 2c 2d 3a 3b 3c 3d', pictures: { 'q1-a': 'Third picture from the left', 'q3-a': 'First picture from the left' } },
  2024: { hl: '1a 1b 1c 2a 2b 2c 2d 3a 3b 3c 3d 3e', ol: '1a 1b 1c 2a 2b 2c 2d 3a 3b 3c 3d', pictures: { 'q1-a': 'First picture from the left', 'q3-a': 'Third picture from the left' } },
  2023: { hl: '1a 1b 1c 1d 2a 2b 2c 2d 2e 3a 3b 3c 3d', ol: '1a 1b 1c 1d 2a 2b 2c 2d 3a 3b 3c 3d', pictures: { 'q1-a': 'Third picture from the left', 'q2-a': 'Third picture from the left', 'q3-a': 'Fourth picture from the left' } },
  2022: { hl: '1a 1b 1c 1d 2a 2b 2c 2d 3a 3b 3c 3d', ol: '1a 1b 1c 1d 2a 2b 2c 2d 3a 3b 3c 3d', pictures: { 'q1-a': 'First picture from the left', 'q3-a': 'FIFA 2022' } },
};

describe('Junior Cycle Irish', () => {
  it('cards every Roinn B part at both levels, and Roinn A only where the sitting names its recording', () => {
    const written = (cards: Card[]) => cards.filter(card => card.section === 'B');
    for (const [year, want] of Object.entries(SITTINGS)) {
      expect(written(sitting(HIGHER as Card[], Number(year))), year).toHaveLength(want.higher);
      expect(written(sitting(ORDINARY as Card[], Number(year))), year).toHaveLength(want.ordinary);
    }
    expect([...new Set(all.map(card => card.year))].sort()).toEqual([2022, 2023, 2024, 2025, 2026]);
    for (const card of all) {
      if (card.section === 'B') expect(question(card), card.id).toBeGreaterThanOrEqual(4);
      else expect([card.section, card.year, question(card) <= 3], card.id).toEqual(['A', card.year in LISTENING ? card.year : 'no recording', true]);
    }
  });

  // Roinn A, Cluastuiscint (every paper prints 45 marks at Higher, 60 at Ordinary): one card per printed part, and
  // each carries the one recording both levels share, never a word of what is heard.
  it.each(Object.keys(LISTENING).map(Number))('cards each %i listening part with its printed marks and the SEC recording', year => {
    const heard = (cards: Card[]) => sitting(cards, year).filter(card => card.section === 'A');
    for (const [cards, level, marks] of [[HIGHER, 'hl', 45], [ORDINARY, 'ol', 60]] as const) {
      const listening = heard(cards as Card[]);
      expect(listening.map(card => card.questionRef)).toEqual(LISTENING[year][level].split(' ')
        .map(part => `${year} ${level.toUpperCase()} Q${part[0]}(${part[1]})`));
      expect(listening.reduce((sum, card) => sum + Number(card.totalMarks), 0), level).toBe(marks);
      for (const card of listening) {
        const audio = card.audioMaterial as NonNullable<Card['audioMaterial']>;
        expect(audio.secFileid, card.id).toBe('JC001ZLP017IV.mp3');
        expect(audio.canonicalUrl, card.id).toBe(`https://www.examinations.ie/archive/exampapers/${year}/JC001ZLP017IV.mp3`);
        expect(audio.label, card.id).toMatch(question(card) === 3 ? /^Ceist 3 · Mír [12]$/ : /^Ceist [12]$/);
        expect(card.topicId, card.id).toBe('jc-irish-0-0');
        expect(JSON.stringify(card), card.id).not.toMatch(/T[ée]ipscript/i);
      }
    }
    expect(HOSTED, 'its recording is hosted').toContain(`audio/${year}/JC001ZLP017IV.mp3`);
    // The picture-tick parts: the pictures are the card's question figure, drawn above the typed question (beside a
    // recording the card screen draws no source-illustration: the pilot's photographs, 23 Dec 2026).
    const drawn = heard(ORDINARY as Card[]).filter(card => card.questionFigure);
    expect(Object.fromEntries(drawn.map(card => [card.id.replace(`jc-irish-${year}-ol-`, ''),
      (card.rows as { verbatim: string }[]).map(row => row.verbatim).join()]))).toEqual(LISTENING[year].pictures);
    expect(heard(HIGHER as Card[]).some(card => card.questionFigure)).toBe(false);
    for (const card of drawn) {
      const figure = card.questionFigure as { src: string; srcHash: string; includesPrompt: boolean };
      expect(card.sourceMaterial, card.id).toBeUndefined();
      expect(figure.src).toBe(`/exam-figures/jc-irish/markbank/${card.id.replace(/-a$/, '')}.png`);
      expect(figure.includesPrompt, card.id).toBe(false);
      const png = join(process.cwd(), 'public', figure.src);
      expect(createHash('md5').update(readFileSync(png)).digest('hex'), card.id).toBe(figure.srcHash);
    }
  });

  // A part that asks for two ticks (2024 Ordinary Q1(b)) offers its options as a list that takes two.
  it('never offers a one-answer list where the question asks for two ticks', () => {
    for (const card of all.filter(item => item.questionChoices)) {
      expect(card.questionChoicesPick, card.id).toBe(/tic \(✓\) le dhá/.test(card.questionText) ? 2 : undefined);
    }
    const two = all.find(card => card.id === 'jc-irish-2024-ol-q1-b')!;
    expect(two.questionChoices).toEqual(['Madraí', 'Capaill', 'Éin', 'Caoirigh']);
    expect((two.rows as { verbatim: string; marks: number }[]).map(row => [row.verbatim, row.marks])).toEqual([['Madraí', 5], ['Éin', 5]]);
    expect(two.questionText)
      .toBe('Cuir tic (✓) le dhá chineál peata a thugann daoine chuig an gclinic.\nMadraí\nCapaill\nÉin\nCaoirigh');
  });

  // build-deck and the bank's provenance check read this one rule (scripts/markbank/jcIrishScheme.mjs): the place
  // wording traces only on a jc-irish card that carries the pictures and the tick gate, where the scheme prints the
  // card's question followed by this row's marks.
  it('traces a ticked picture by its place only where the scheme prints the question and its marks', () => {
    const tick = all.find(card => card.id === 'jc-irish-2026-ol-q1-a')!;
    const row = (tick.rows as { kind: string; verbatim: string; marks: number }[])[0];
    const scheme = normalise(`Ceist 1 ${tick.questionText} √= 5 mharc (b) Cá bhfuil an ...`);
    expect(irishPictureTickTraces('jc-irish', scheme, tick, row)).toBe(true);
    expect(irishPictureTickTraces('irish', scheme, tick, row)).toBe(false);
    expect(irishPictureTickTraces('jc-irish', scheme, tick, { ...row, marks: 3 })).toBe(false);
    expect(irishPictureTickTraces('jc-irish', scheme, tick, { ...row, verbatim: 'An caife' })).toBe(false);
    expect(irishPictureTickTraces('jc-irish', scheme, { ...tick, qa: { gates: ['paper-text-lift'] } }, row)).toBe(false);
    expect(irishPictureTickTraces('jc-irish', scheme, { ...tick, questionFigure: undefined }, row)).toBe(false);
    expect(irishPictureTickTraces('jc-irish', scheme,
      { ...tick, questionFigure: { ...(tick.questionFigure as object), includesPrompt: true } }, row)).toBe(false);
    expect(irishPictureTickTraces('jc-irish', normalise(`${tick.questionText} (b)`), tick, row)).toBe(false);
  });

  it('opens each card on its own Irish-version paper', () => {
    for (const card of HIGHER as Card[]) expect(card.paperFileid, card.id).toBe('JC001ALP000IV');
    for (const card of ORDINARY as Card[]) expect(card.paperFileid, card.id).toBe('JC001GLP000IV');
  });

  it('adds up, question by question, to the marks the paper prints for Roinn B', () => {
    const byQuestion = (cards: Card[]) => cards.filter(card => card.section === 'B').reduce<Record<number, number>>((sum, card) => {
      sum[question(card)] = (sum[question(card)] ?? 0) + Number(card.totalMarks);
      return sum;
    }, {});
    for (const [year, want] of Object.entries(SITTINGS)) {
      expect(byQuestion(sitting(HIGHER as Card[], Number(year))), year).toEqual(want.hlMarks);
      expect(byQuestion(sitting(ORDINARY as Card[], Number(year))), year).toEqual(want.olMarks);
    }
  });

  it('keeps Higher Q5(a) and (b) on one card, each with its own marks', () => {
    const joined = all.find(card => card.id === 'jc-irish-2026-hl-q5-ab')!;
    expect(joined.questionRef).toBe('2026 HL Q5(a)–(b)');
    const criteria = (joined.rubric as { criteria: Criterion[] }).criteria;
    expect(criteria.map(c => [c.id, c.maxMarks])).toEqual([['teideal', 1], ['udar', 1], ['a', 10], ['b-tuairim', 2], ['b-forbairt', 6]]);
    expect(all.some(card => /^jc-irish-2026-hl-q5-[ab]$/.test(card.id))).toBe(false);
    // 2025: (b) asks how you feel about the event described in (a).
    const joined2025 = all.find(card => card.id === 'jc-irish-2025-hl-q5-ab')!;
    expect(joined2025.questionRef).toBe('2025 HL Q5(a)–(b)');
    expect((joined2025.rubric as { criteria: Criterion[] }).criteria.map(c => [c.id, c.maxMarks]))
      .toEqual([['teideal', 1], ['udar', 1], ['a', 14], ['b-mothuchan', 2], ['b-forbairt', 4]]);
    expect(all.some(card => /^jc-irish-2025-hl-q5-[ab]$/.test(card.id))).toBe(false);
    // 2024: (b) asks about the main character of the novel or play the stem names, not about the answer to (a),
    // so the four parts stay on their own cards, each carrying the stem.
    expect(all.filter(card => /^jc-irish-2024-hl-q5-/.test(card.id)).map(card => card.id).sort())
      .toEqual(['a', 'b', 'c', 'd'].map(p => `jc-irish-2024-hl-q5-${p}`));
    // 2023: (b) to (d) ask about the novel or play the stem names, not about the answer to (a): four cards.
    expect(all.filter(card => /^jc-irish-2023-hl-q5-/.test(card.id)).map(card => card.id).sort())
      .toEqual(['a', 'b', 'c', 'd'].map(p => `jc-irish-2023-hl-q5-${p}`));
    // 2022: (b) and (c) ask about the theme the student names in (a): one card, (d) on its own.
    const joined2022 = all.find(card => card.id === 'jc-irish-2022-hl-q5-abc')!;
    expect(joined2022.questionRef).toBe('2022 HL Q5(a)–(c)');
    expect((joined2022.rubric as { criteria: Criterion[] }).criteria.map(c => [c.id, c.maxMarks]))
      .toEqual([['teideal', 1], ['udar', 1], ['a-teama', 2], ['b', 10], ['c-cuis', 3]]);
    expect(all.filter(card => /^jc-irish-2022-hl-q5-/.test(card.id)).map(card => card.id).sort())
      .toEqual(['jc-irish-2022-hl-q5-abc', 'jc-irish-2022-hl-q5-d']);
  });

  it('marks every grid in whole marks from 0 to its maximum, the criteria adding to the card', () => {
    const lowest: Record<string, number> = {};
    for (const card of all.filter(c => c.rubric)) {
      const criteria = (card.rubric as { criteria: Criterion[] }).criteria;
      expect(criteria.reduce((sum, c) => sum + c.maxMarks, 0), card.id).toBe(card.totalMarks);
      for (const c of criteria) {
        expect(c.permittedMarks, `${card.id} ${c.id}`).toEqual(Array.from({ length: c.maxMarks + 1 }, (_, i) => i));
        if (!c.bands) continue;
        // The printed bands cover every mark once from their lowest printed mark to the maximum; marks below the
        // lowest band stay placeable (permittedMarks) and no band is made up for them.
        const covered = c.bands.flatMap(b => b.marks).sort((x, y) => x - y);
        expect(covered, `${card.id} ${c.id}`).toEqual(c.permittedMarks.slice(covered[0]));
        if (covered[0] > 0) lowest[`${card.id} ${c.id}`] = covered[0];
      }
    }
    // The Higher grids whose lowest printed band starts above 0 are drawn as bands (desk, 15 Dec 2026).
    expect(lowest).toEqual({
      'jc-irish-2026-hl-q5-ab b-forbairt': 1,
      'jc-irish-2026-hl-q6 blag': 5,
      'jc-irish-2026-hl-q9-b cuis': 1,
      'jc-irish-2026-hl-q10-b miniu': 2,
      'jc-irish-2025-hl-q5-ab a': 3,
      'jc-irish-2025-hl-q5-ab b-forbairt': 1,
      'jc-irish-2025-hl-q5-c c': 3,
      'jc-irish-2025-hl-q5-d fath': 1,
      'jc-irish-2025-hl-q6 alt': 5,
      'jc-irish-2025-hl-q8-a a': 4,
      'jc-irish-2025-hl-q8-b cuis': 1,
      'jc-irish-2025-hl-q9-b cuis': 1,
      'jc-irish-2025-hl-q10-a mothuchan-1': 2,
      'jc-irish-2025-hl-q10-a mothuchan-2': 2,
      'jc-irish-2025-hl-q10-b fath': 1,
      'jc-irish-2024-hl-q5-a a': 3,
      'jc-irish-2024-hl-q5-b fath': 1,
      'jc-irish-2024-hl-q5-c c': 3,
      'jc-irish-2024-hl-q5-d deas': 1,
      'jc-irish-2024-hl-q5-d granna': 1,
      'jc-irish-2024-hl-q6 blag': 5,
      'jc-irish-2024-hl-q8-a a': 4,
      'jc-irish-2024-hl-q8-b cuis': 1,
      'jc-irish-2024-hl-q9-b fath': 1,
      'jc-irish-2024-hl-q10-a a': 4,
      'jc-irish-2024-hl-q10-b cursios': 1,
      'jc-irish-2023-hl-q5-b b': 3,
      'jc-irish-2023-hl-q5-c c': 3,
      'jc-irish-2023-hl-q5-d fath': 1,
      'jc-irish-2023-hl-q6 alt': 5,
      'jc-irish-2023-hl-q8-a a': 4,
      'jc-irish-2023-hl-q8-b cuis': 1,
      'jc-irish-2023-hl-q9-b fath': 1,
      'jc-irish-2023-hl-q10-a iomha-1': 2,
      'jc-irish-2023-hl-q10-a iomha-2': 2,
      'jc-irish-2023-hl-q10-b cursios': 1,
      'jc-irish-2022-hl-q5-abc b': 2,
      'jc-irish-2022-hl-q5-abc c-cuis': 1,
      'jc-irish-2022-hl-q5-d d': 4,
      'jc-irish-2022-hl-q6 alt': 10,
      'jc-irish-2022-hl-q8 riomhphost': 6,
      'jc-irish-2022-hl-q9-b usaid': 1,
      'jc-irish-2022-hl-q10-a a': 4,
      'jc-irish-2022-hl-q10-b fath': 1,
    });
    // 2023 Q10(a): one grid prints a range for each image on the same line ("8 - 7 (1)", "8 - 7 (2)").
    const images = (all.find(c => c.id === 'jc-irish-2023-hl-q10-a')!.rubric as { criteria: Criterion[] }).criteria;
    expect(images.map(c => [c.id, c.label, c.maxMarks])).toEqual([
      ['teideal', 'Teideal an dáin/an amhráin', 1], ['udar', 'Ainm an duine a chum', 1], ['iomha-1', '(1)', 8], ['iomha-2', '(2)', 8]]);
    for (const c of images.slice(2)) {
      expect(c.bands!.map(b => [b.label, b.marks[0], b.marks[b.marks.length - 1]]), c.id).toEqual([['Ard', 7, 8], ['Meán', 5, 6], ['Íseal', 2, 4]]);
    }
    // 2025 Q5(c): the grid runs on to the next scheme page; it is read as one grid.
    const runOn = (all.find(c => c.id === 'jc-irish-2025-hl-q5-c')!.rubric as { criteria: Criterion[] }).criteria[0];
    expect(runOn.bands!.map(b => [b.label, b.marks[0], b.marks[b.marks.length - 1]])).toEqual([['Ard', 11, 12], ['Meán', 8, 10], ['Íseal', 3, 7]]);
    const forbairt = (all.find(c => c.id === 'jc-irish-2026-hl-q5-ab')!.rubric as { criteria: Criterion[] }).criteria
      .find(c => c.id === 'b-forbairt')!;
    expect(forbairt.bands!.map(b => [b.label, b.marks])).toEqual([
      ['Forbairt mhaith ar an mothúchán', [5, 6]], ['Forbairt réasúnta ar an mothúchán', [3, 4]], ['Forbairt lag ar an mothúchán', [1, 2]]]);
    expect(rubricLanguage('jc-irish')).toBe('Irish');
  });

  it('lifts the gap-fill answers and the tick-box options exactly as printed, fadas and all', () => {
    const gaps = all.find(card => card.id === 'jc-irish-2026-hl-q7-a')!;
    expect((gaps.rows as { verbatim: string }[]).map(row => row.verbatim)).toEqual(['Cuirfidh', 'go', 'insíonn', 'dúinn', 'bháisteach']);
    expect(all.find(card => card.id === 'jc-irish-2026-ol-q6-a')!.questionChoices)
      .toEqual(['19 Meitheamh 2026', '20 Meitheamh 2026', '21 Meitheamh 2026']);
    expect(all.find(card => card.id === 'jc-irish-2026-ol-q7-a')!.questionChoices).toEqual(['1992', '1997', '1996']);
    const gaps2025 = all.find(card => card.id === 'jc-irish-2025-hl-q7-a')!;
    expect((gaps2025.rows as { verbatim: string }[]).map(row => row.verbatim)).toEqual(['ach', 'amhrán', 'Béarla', 'uirthi', 'i']);
    expect(all.find(card => card.id === 'jc-irish-2025-ol-q7-b')!.questionChoices)
      .toEqual(['Peil agus iománaíocht', 'Sacar agus rugbaí', 'Cispheil agus haca']);
    const gaps2024 = all.find(card => card.id === 'jc-irish-2024-hl-q7-a')!;
    expect((gaps2024.rows as { verbatim: string }[]).map(row => row.verbatim)).toEqual(['Nollag', 'aici', 'agus', 'ceolchoirmeacha', 'díolta']);
    expect(all.find(card => card.id === 'jc-irish-2024-hl-q4-a')!.questionChoices).toEqual(['10 mbliana', '36 bliain', 'Os cionn 100 bliain']);
    expect(all.find(card => card.id === 'jc-irish-2024-ol-q7-a')!.questionChoices)
      .toEqual(["12 bhliain d'aois", "13 bliana d'aois", "14 bliana d'aois"]);
    const gaps2023 = all.find(card => card.id === 'jc-irish-2023-hl-q7-a')!;
    expect((gaps2023.rows as { verbatim: string }[]).map(row => row.verbatim)).toEqual(['mar', 'na', 'i', 'agus', 'labhairt']);
    const circled2023 = all.find(card => card.id === 'jc-irish-2023-hl-q9-a')!;
    expect((circled2023.rows as { verbatim: string }[]).map(row => row.verbatim)).toEqual(['óg', 'Thaitin', 'don', 'ngradam', 'pictiúrlanna']);
    expect(all.find(card => card.id === 'jc-irish-2023-hl-q4-a')!.questionChoices).toEqual(['240,000', '2 mhilliún', '2,400']);
    expect(all.find(card => card.id === 'jc-irish-2023-ol-q7-c')!.questionChoices)
      .toEqual(['I gCo. Chill Dara', 'I gCo. Bhaile Átha Cliath', 'Sna Stáit Aontaithe']);
    const gaps2022 = all.find(card => card.id === 'jc-irish-2022-hl-q7')!;
    expect((gaps2022.rows as { verbatim: string }[]).map(row => row.verbatim)).toEqual(['nGaeilge', 'agus', 'thosaigh', 'ag iarraidh', 'daoine']);
    const circled2022 = all.find(card => card.id === 'jc-irish-2022-hl-q9-a')!;
    expect((circled2022.rows as { verbatim: string }[]).map(row => row.verbatim)).toEqual(['na', 'Baineann', 'fada', 'cainteoirí', 'Bíonn']);
    // 2022 HL Q4(a): the scheme sets its mark note inside the answer ("... do scoláirí = 6 mharc √ / mar nach raibh
    // ..."); the answer is lifted whole, and the paper's own closing quote in Q4(b) (U+055A, Calibri's glyph 6722)
    // is kept as printed.
    expect((all.find(card => card.id === 'jc-irish-2022-hl-q4-a')!.rows as { verbatim: string }[])[0].verbatim)
      .toBe('Thug an comórtas ‘Amhrán Tí’ eispéireas fíorúil Gaeltachta do scoláirí mar nach raibh coláistí samhraidh ar siúl in 2020 ná in 2021.');
    expect(all.find(card => card.id === 'jc-irish-2022-hl-q4-b')!.questionText).toContain('‘Amhrán Tí\u055A. (Alt 1)');
    expect(all.find(card => card.id === 'jc-irish-2022-ol-q6-d')!.questionChoices).toEqual(['€6.99', '€7.99', '€8.99']);
  });

  it('gives a shortened answer the smaller mark the scheme prints for it', () => {
    const row = (all.find(card => card.id === 'jc-irish-2025-hl-q4-g')!.rows as { group: Record<string, unknown> }[])[0];
    expect(row.group.optionMarks).toEqual([10, 5]);
    expect(row.group.optionOf).toEqual([null, 0]);
  });

  it('keeps the original full pages and shows each reviewed extract on its question', () => {
    const whole = ['2022', '2023', '2024', '2025', '2026'].flatMap(year =>
      ['hl-q6', 'ol-q8-a', 'ol-q8-b', 'ol-q9'].map(id => `jc-irish-${year}-${id}`));
    const extracts = {
      2022: 'hl-q4-g hl-q4-h hl-q5-abc hl-q5-d hl-q9-a hl-q9-b ol-q7-g ol-q7-h',
      2023: 'hl-q4-g hl-q5-a hl-q5-b hl-q5-c hl-q5-d hl-q9-a hl-q9-b ol-q7-i',
      2024: 'hl-q4-g hl-q5-a hl-q5-b hl-q5-c hl-q5-d hl-q9-a hl-q9-b ol-q6-i ol-q7-i',
      2025: 'hl-q4-h hl-q5-ab hl-q5-c hl-q5-d hl-q9-a hl-q9-b ol-q7-i',
      2026: 'hl-q4-h hl-q5-ab hl-q5-c hl-q5-d hl-q9-a hl-q9-b ol-q7-h',
    };
    const pieces = Object.entries(extracts).flatMap(([year, parts]) =>
      parts.split(' ').map(part => `jc-irish-${year}-${part}`));
    const { cards, cuts } = PICTURES as unknown as PictureCuts;
    expect(Object.keys(cards).sort()).toEqual([...whole, ...pieces].sort());
    expect(cuts).toHaveLength(32);
    for (const id of [...whole, ...pieces]) {
      expect(cards[id], id).toHaveLength(1);
      expect(cards[id][0][1], id).toHaveLength(whole.includes(id) ? 0 : 1);
    }
  });

  // The card extracts refer to full page previews. The separate Ways In PNGs
  // need a white margin so no frame is clipped, as happened on 2025 OL Q9.
  it('keeps paper proportions and a clear margin around Ways In pictures', () => {
    for (const [, width, height] of PICTURES.previews as [string, number, number][]) {
      expect(Math.abs(width / height - 595.22 / 842), `${width}x${height}`).toBeLessThan(0.002);
    }
    const dir = join(process.cwd(), 'public/exam-figures/jc-irish');
    const files = readdirSync(dir).filter(name => name.endsWith('.png'));
    expect(files.length).toBeGreaterThanOrEqual(7);
    for (const name of files) {
      const { width, height, gray } = readPng(join(dir, name));
      const inked: string[] = [];
      for (let y = 0; y < height; y++) {
        for (let x = 0; x < width; x++) {
          const edge = y < 3 || y >= height - 3 || x < 3 || x >= width - 3;
          if (edge && gray(x, y) < 160) inked.push(`${x},${y}`);
        }
      }
      expect(inked.slice(0, 5), name).toEqual([]);
    }
  });

  // The Ordinary 2022 paper's Ceist 6 runs from (a) to (j): the census reads the tenth part too.
  it('cards all ten parts of Ordinary 2022 Ceist 6', () => {
    expect(sitting(ORDINARY as Card[], 2022).filter(card => question(card) === 6).map(card => card.id).sort())
      .toEqual('abcdefghij'.split('').map(p => `jc-irish-2022-ol-q6-${p}`));
  });

  it('files every card under a Junior Cycle Irish topic', () => {
    for (const card of all) expect(card.topicId, card.id).toMatch(/^jc-irish-\d-\d$/);
  });
});

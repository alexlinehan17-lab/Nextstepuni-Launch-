/**
 * @license
 * SPDX-License-Identifier: Apache-2.0
 *
 * Junior Cycle Music in Mark Bank (jc/terminals/music.md, 22 Dec 2026).
 *
 * One Common Level paper a sitting, 280 marks, most of it answered from recorded excerpts. Every printed part has a
 * card. A part with any mark that depends on what is heard carries the sitting's SEC recording (25 Dec 2026); the
 * rest are answered from what the paper prints. The cards are written by scripts/markbank/authoring/jc_music_cards.py, which refuses any card
 * whose words are not the paper's or whose rows are not the scheme's, and any printed part that has no card; this
 * pins what it wrote.
 */
import { expectSavedTopics } from './helpers/authoredTopics';
import { describe, expect, it } from 'vitest';
import { createHash } from 'node:crypto';
import { readFileSync } from 'node:fs';
import { resolve } from 'node:path';
import { JUNIOR_DECKS } from '../components/MarkBank/cards/juniorDecks';
import { JUNIOR_SUBJECTS, loadCards } from '../components/MarkBank/deck';
import { CURRICULUM } from '../curriculum';
import { rubricLanguage } from '../components/MarkBank/frenchRubric';
import { questionParts } from '../components/MarkBank/questionParts';
import HOSTED from '../components/MarkBank/hostedAudio.json';
import { stemKeepsPrintedBreaks, stemWithPrintedBreaks } from '../components/MarkBank/stemText';

const ROOT = resolve(__dirname, '..');
type Group = { claimMax: number; perOption: number; options: string[]; optionMarks?: number[] };
type AuthoredRow = { kind: string; verbatim: string; marks: number | null; permittedMarks?: number[]; group?: Group };
type Criterion = { id: string; label: string; maxMarks: number; permittedMarks: number[]; bands?: { label: string; marks: number[] }[] };
type Region = { p: number; r: number[] };
type Authored = {
  id: string; year: number; section: string; kind: string; totalMarks: number; topicId: string; questionText: string;
  stem?: string; rows?: AuthoredRow[]; rubric?: { system: string; criteria: Criterion[] }; figureKey?: string;
  sourceMaterial?: { regions?: Region[] }; questionRef: string; schemePages?: number[];
  questionFigureKey?: string; questionFigureIncludesPrompt?: boolean;
  questionChoices?: string[]; partChoices?: { part: string; options: string[] }[];
  audioMaterial?: { label: string; secFileid: string; canonicalUrl: string };
};
const every: Authored[] = JSON.parse(readFileSync(resolve(ROOT, 'scripts/markbank/authored/jc-music.json'), 'utf8'));
// The cards answered from what the paper prints. The ones with a recording have their own tests below.
const authored = every.filter(card => !card.audioMaterial);
const heard = every.filter(card => card.audioMaterial);
const filings = JSON.parse(readFileSync(resolve(ROOT, 'scripts/atlas-model/filings/jc-music.json'), 'utf8'));
const sitting = (year: number): { waiting: unknown[] } => JSON.parse(
  readFileSync(resolve(ROOT, `scripts/markbank/authoring/jc-music-sittings/${year}.json`), 'utf8'));

// Marks per printed question (Q1 to Q6) on the cards without a recording, and the cards and marks with one.
const SITTINGS: Record<number, { cards: number; carded: number[]; heard: number; listening: number }> = {
  2022: { cards: 12, carded: [12, 45, 32, 28, 16, 8], heard: 19, listening: 139 },
  2023: { cards: 9, carded: [12, 6, 37, 11, 38, 15], heard: 20, listening: 161 },
  2026: { cards: 9, carded: [4, 30, 33, 0, 32, 8], heard: 27, listening: 173 },
  2025: { cards: 11, carded: [8, 19, 38, 37, 14, 0], heard: 23, listening: 164 },
  2024: { cards: 7, carded: [0, 16, 41, 0, 36, 8], heard: 29, listening: 179 },
};

describe('Junior Cycle Music deck', () => {
  it('is a Junior Cycle subject with one Common Level deck', () => {
    expect(JUNIOR_SUBJECTS.some(subject => subject.id === 'jc-music')).toBe(true);
    expect(Object.keys(JUNIOR_DECKS['jc-music'] ?? {})).toEqual(['common']);
  });

  for (const [year, expected] of Object.entries(SITTINGS)) {
    it(`${year}: the cards add to the 280 marks the paper prints`, () => {
      const cards = authored.filter(card => card.year === Number(year));
      expect(cards).toHaveLength(expected.cards);
      const perQuestion = expected.carded.map((_, i) => cards
        .filter(card => card.section === `Q${i + 1}`)
        .reduce((sum, card) => sum + card.totalMarks, 0));
      expect(perQuestion).toEqual(expected.carded);
      const listening = heard.filter(card => card.year === Number(year));
      expect([listening.length, listening.reduce((sum, card) => sum + card.totalMarks, 0)]).toEqual([expected.heard, expected.listening]);
      expect(sitting(Number(year)).waiting).toEqual([]);
      expect(perQuestion.reduce((a, b) => a + b, 0) + expected.listening).toBe(280);
    });
  }

  it("a listening card plays its year's own sound file, hosted, and names its excerpt", () => {
    expect(heard).toHaveLength(118);
    for (const card of heard) {
      const file = Number(card.section.slice(1)) <= 3 ? 'JC046CLP045EV.mp3' : 'JC046CLP046EV.mp3';
      expect(card.audioMaterial!.secFileid, card.id).toBe(file);
      expect(card.audioMaterial!.canonicalUrl, card.id).toContain(`/${card.year}/${file}`);
      expect(HOSTED, card.id).toContain(`audio/${card.year}/${file}`);
      expect(card.audioMaterial!.label, card.id).toMatch(new RegExp(`^Question ${card.section.slice(1)} · Excerpt \\d+(?: and Excerpt \\d+)?$`));
      // Beside a recording the screen draws no source picture, so the printed one is the question's figure.
      expect(card.sourceMaterial, card.id).toBeUndefined();
      if (card.questionFigureKey) expect(card.questionFigureIncludesPrompt, card.id).toBe(false);
    }
  });

  // Marks for a note, a tick or a box: only the counts the scheme's own line can give.
  it('a dictated melody, a rhythm or a set of chord changes pays by the marks the scheme prints', () => {
    const steps = (id: string) => every.find(card => card.id === id)!.rows!.map(row => row.permittedMarks);
    expect(steps('jc-music-2026-cl-q3-a')).toEqual(Array(8).fill([0, 2, 3, 4]));
    expect(steps('jc-music-2025-cl-q3-c')).toEqual(Array(5).fill([0, 2, 3, 4]));
    expect(steps('jc-music-2023-cl-q4-a')).toEqual(Array(7).fill([0, 1, 2, 4]));
    expect(steps('jc-music-2022-cl-q5-b')).toEqual(Array(5).fill([0, 1, 2, 4]));
    expect(steps('jc-music-2025-cl-q5-b')).toEqual([[0, 5, 9, 12, 14, 15]]);
    expect(steps('jc-music-2024-cl-q6-b-iii')).toEqual([[0, 5, 8, 9]]);
    expect(steps('jc-music-2026-cl-q3-e-i')).toEqual([[0, 3, 6, 9, 12]]);
    expect(steps('jc-music-2025-cl-q2-d')).toEqual([[0, 2, 4, 6, 8, 10, 12, 14, 16]]);
    expect(steps('jc-music-2024-cl-q2-e-ii')![0]).toHaveLength(20);
    expect(steps('jc-music-2023-cl-q2-a')![0]).toHaveLength(12);
  });

  it('a row that reads "the scheme prints its answer as a picture" shows that picture', () => {
    const pictured = heard.filter(card => JSON.stringify(card.rows).includes('The scheme prints its answer as a picture'));
    expect(pictured).toHaveLength(15);
    for (const card of pictured) expect(card.figureKey, card.id).toMatch(/^jc-music-\d{4}-CL-scheme-/);
  });

  // Every printed option of a tick question is a button, and the scheme's answer is one of them.
  it('a tick question offers its printed options, the right one among them', () => {
    const plain = (text: string) => text.toLowerCase().replace(/\ba (?=holiday)|(?<=dancing at )(?:a|the) /g, '');
    for (const card of heard.filter(c => c.questionChoices)) {
      expect(card.questionChoices!.map(plain), card.id).toContain(plain(card.rows![0].verbatim.split(' — ').at(-1)!));
    }
    for (const card of heard.filter(c => c.partChoices)) {
      for (const [i, part] of card.partChoices!.entries()) {
        if (part.options.length) expect(part.options.map(plain), `${card.id} ${part.part}`).toContain(plain(card.rows![i].verbatim.split(' — ').at(-1)!));
      }
    }
  });

  // Never a card that cannot be answered without hearing the music, unless it carries the recording: no other card's words send the student to
  // an excerpt, and a lead-in that only names the recordings ("All of the excerpts heard in this question ...") is
  // left out.
  it('no card without a recording sends the student to one', () => {
    const LISTEN = /\bexcerpts?\b|\blisten|\bplayed\b|\bheard\b/i;
    expect(authored.filter(card => LISTEN.test(`${card.questionText}\n${card.stem ?? ''}`)).map(card => card.id)).toEqual([]);
  });

  // 2026 Q2(c): six chord boxes at 5 marks each; the scheme gives 2 for some chords and numbers the boxes 1 to 6 in
  // its answer picture, which the card shows once the answer is revealed.
  it('2026 Q2(c) marks each of its six chord boxes as the scheme does', () => {
    const card = authored.find(c => c.id === 'jc-music-2026-cl-q2-c')!;
    const rows = card.rows!;
    expect(rows.map(row => row.verbatim.split(' — ')[0])).toEqual(['Box 1', 'Box 2', 'Box 3', 'Box 4', 'Box 5', 'Box 6']);
    expect(rows.map(row => (row.group ? row.group.optionMarks ?? row.group.perOption : row.marks))).toEqual([5, [5, 5, 2], [5, 2, 2], 5, 5, 5]);
    expect(rows.map(row => row.group ? row.group.perOption * row.group.claimMax : row.marks)).toEqual([5, 5, 5, 5, 5, 5]);
    expect(card.figureKey).toBe('jc-music-2026-CL-scheme-q2-c');
  });

  // 2024 Q3(f): six chord boxes at 5 marks each; the scheme gives 3 or 1 for some chords, and the last two boxes are
  // marked independently. 2024 Q2(a)(iv): the line below the note means "hold for the full value of the note" (4); the
  // scheme allows 2 for "strong and accented".
  it('2024 Q3(f) marks each chord box, and Q2(a)(iv) its 2-mark answer, as the scheme does', () => {
    const card = authored.find(c => c.id === 'jc-music-2024-cl-q3-f')!;
    const rows = card.rows!;
    expect(rows.map(row => row.verbatim.split(' — ')[0])).toEqual(['Box 1', 'Box 2', 'Box 3', 'Box 4', 'Box 5', 'Box 6']);
    expect(rows.map(row => (row.group ? row.group.optionMarks ?? row.group.perOption : row.marks)))
      .toEqual([[5, 3, 3, 3], [5, 5, 1, 1], [5, 5, 1, 1], [5, 1, 1, 1], 5, 5]);
    expect(rows.map(row => row.group ? row.group.perOption * row.group.claimMax : row.marks)).toEqual([5, 5, 5, 5, 5, 5]);
    expect(card.figureKey).toBe('jc-music-2024-CL-scheme-q3-f');
    const terms = authored.find(c => c.id === 'jc-music-2024-cl-q2-a-i-ii-iii-iv')!;
    const last = terms.rows!.at(-1)!;
    expect([last.verbatim, last.group?.options, last.group?.optionMarks])
      .toEqual(['(iv)', ['hold for the full value of the note', 'strong and accented'], [4, 2]]);
    expect(terms.totalMarks).toBe(16);
  });

  // 2024 Q5(c): (i) composes the theme and (ii) ends it on the keynote; the scheme marks the one melody in six bands of
  // 0 to 28. (iii), how to copyright it, is its own card, answered without the melody.
  it('2024 Q5(c) places the theme in bands that cover 0 to 28 once, with (iii) on its own card', () => {
    const card = authored.find(c => c.id === 'jc-music-2024-cl-q5-c-i-ii')!;
    expect(card.rubric?.system).toBe('french');
    const [melody, ...rest] = card.rubric!.criteria;
    expect([melody.maxMarks, rest.length]).toEqual([28, 0]);
    expect(melody.bands!.flatMap(band => band.marks).sort((a, b) => a - b)).toEqual(Array.from({ length: 29 }, (_, i) => i));
    expect(authored.find(c => c.id === 'jc-music-2024-cl-q5-c-iii')!.totalMarks).toBe(4);
  });

  // 2026 Q5(c): the composed phrase is placed in the scheme's six bands of 0 to 28, and (ii), which asks about the
  // range of that phrase, is on the same card.
  it('2026 Q5(c) places the phrase in bands that cover 0 to 28 once, with (ii) on the same card', () => {
    const card = authored.find(c => c.id === 'jc-music-2026-cl-q5-c-i-ii')!;
    expect(card.rubric?.system).toBe('french');
    const [melody, instrument] = card.rubric!.criteria;
    expect(melody.bands!.flatMap(band => band.marks).sort((a, b) => a - b)).toEqual(Array.from({ length: 29 }, (_, i) => i));
    expect([melody.maxMarks, instrument.maxMarks]).toEqual([28, 4]);
    expect(instrument.permittedMarks).toEqual([0, 1, 2, 3, 4]);
  });

  // A describe part the scheme marks by how full the answer is ("Fully correct = 4 marks ... Some merit = 1 mark")
  // can be placed on any mark from 0 to its top. Some rows print only some marks, and only those can be claimed:
  // 2025 Q2(a)(i) "If written as ¾ = 4 marks", "If only number 3 written = 2 marks"; 2025 Q2(a)(ii) "Y — 7 marks
  // (4,2,1)", read as the steps 4, 6 and 7 (the desk, 22 Dec 2026); 2025 Q4(c) names the processing effect for its 3
  // marks, with no part mark. 2023: Q1(b)(i) "Naming the advertisement = 2 marks"; Q5(c)(ii) the effect named for 3,
  // "Layers =1"; Q6(c)(i) the style named for 3 and (iii) the piece for 3. 2022: Q1(d) the event, song and composer
  // named "2 marks" each; Q3(f)(iii) "Valid organisation" for 3. A row is keyed by its place on the card.
  it('every graded row carries the marks the scheme permits, and they reach its full marks', () => {
    const GAPPED: Record<string, number[]> = {
      'jc-music-2025-cl-q2-a-i-ii-iii-iv-v 0 X': [0, 2, 4],
      'jc-music-2025-cl-q2-a-i-ii-iii-iv-v 1 Y': [0, 4, 6, 7],
      'jc-music-2025-cl-q4-c 0 Processing Effect': [0, 3],
      'jc-music-2022-cl-q1-d-i-ii-iii-iv 0 Answer:': [0, 2],
      'jc-music-2022-cl-q1-d-i-ii-iii-iv 1 Song/Piece:': [0, 2],
      'jc-music-2022-cl-q1-d-i-ii-iii-iv 2 Composer/Performer:': [0, 2],
      'jc-music-2022-cl-q3-f-iii 0 Answer:': [0, 3],
      'jc-music-2023-cl-q1-b-i-ii-iii 0 Answer:': [0, 2],
      'jc-music-2023-cl-q5-c-ii 0 Processing effect:': [0, 1, 3],
      'jc-music-2023-cl-q6-c-i-ii-iii-iv 0 Answer:': [0, 3],
      'jc-music-2023-cl-q6-c-i-ii-iii-iv 3 Answer:': [0, 3],
    };
    const seen: string[] = [];
    for (const card of authored) {
      for (const [index, row] of (card.rows ?? []).entries()) {
        if (!row.permittedMarks) continue;
        const key = `${card.id} ${index} ${row.verbatim.split(/\s[—-]\s/)[0].trim()}`;
        if (GAPPED[key]) {
          seen.push(key);
          expect(row.permittedMarks, key).toEqual(GAPPED[key]);
        } else {
          expect(row.permittedMarks, key).toEqual(Array.from({ length: (row.marks ?? 0) + 1 }, (_, i) => i));
        }
      }
    }
    expect(seen.sort()).toEqual(Object.keys(GAPPED).sort());
  });

  // 2023 Q3(d): six chord boxes at 5 marks each. The scheme gives 3 for Am in box 1 or 3 when G follows it, 3 for D7
  // and 1 for Bm in box 2, and 1 for F#° in box 3; its answer picture numbers the boxes 1 to 6.
  it('2023 Q3(d) marks each of its six chord boxes as the scheme does', () => {
    const card = authored.find(c => c.id === 'jc-music-2023-cl-q3-d')!;
    const rows = card.rows!;
    expect(rows.map(row => row.verbatim.split(' — ')[0])).toEqual(['Box 1', 'Box 2', 'Box 3', 'Box 4', 'Box 5', 'Box 6']);
    expect(rows.map(row => (row.group ? row.group.optionMarks ?? row.group.perOption : row.marks)))
      .toEqual([[5, 5, 3], [5, 5, 3, 1], [5, 5, 1, 3], 5, 5, 5]);
    expect(rows.map(row => row.group ? row.group.perOption * row.group.claimMax : row.marks)).toEqual([5, 5, 5, 5, 5, 5]);
    expect(card.figureKey).toBe('jc-music-2023-CL-scheme-q3-d');
  });

  // 2022 Q2(c): six chord boxes at 5 marks each. The scheme gives 3 where two of the notes are part of the named chord
  // and 1 where one is, "apart from last two chords which must be D or D7 and G": boxes 5 and 6 take only those.
  it('2022 Q2(c) marks each of its six chord boxes as the scheme does', () => {
    const card = authored.find(c => c.id === 'jc-music-2022-cl-q2-c')!;
    const rows = card.rows!;
    expect(rows.map(row => row.verbatim.split(' — ')[0])).toEqual(['Box 1', 'Box 2', 'Box 3', 'Box 4', 'Box 5', 'Box 6']);
    expect(rows.map(row => (row.group ? row.group.optionMarks ?? row.group.perOption : row.marks)))
      .toEqual([[5, 5, 3, 1], [5, 3, 1], [5, 5, 3, 1], [5, 5, 3, 1], 5, 5]);
    expect(rows.map(row => row.group ? row.group.perOption * row.group.claimMax : row.marks)).toEqual([5, 5, 5, 5, 5, 5]);
    expect(card.figureKey).toBe('jc-music-2022-CL-scheme-q2-c');
  });

  // 2022 Q4(b): the scheme's mark cell "Up to 28" sits inside its criterion ("... ending on doh and" / "adding suitable
  // phrasing"), so the label is the part that traces; the phrasing is priced by the scheme's own note.
  it('2022 Q4(b) places the melody in bands that cover 0 to 28 once, and prices phrasing by its note', () => {
    const card = authored.find(c => c.id === 'jc-music-2022-cl-q4-b-i-ii')!;
    expect(card.rubric?.system).toBe('french');
    const [melody, ...rest] = card.rubric!.criteria;
    expect([melody.label, melody.maxMarks, rest.length]).toEqual(['Quality of melody, including ending on doh', 28, 0]);
    expect(melody.bands!.flatMap(band => band.marks).sort((a, b) => a - b)).toEqual(Array.from({ length: 29 }, (_, i) => i));
    expect(JSON.stringify(card)).toContain('Deduct 2 marks where phrasing has been omitted');
  });

  // 2022 draws "ft" in its Calibri as an unnamed glyph (/g332) and some words with ligatures: both read as letters.
  it('2022 Q5(a) reads the words the paper prints', () => {
    const lines = authored.find(c => c.id === 'jc-music-2022-cl-q5-a-i-ii-iii-iv')!.questionText.split('\n');
    expect(lines).toContain('B-flat major');
    expect(lines).toContain('(ii) The dot after the note:');
    expect(every.every(card => !/[\uFFFD\uFB00-\uFB06]/.test(JSON.stringify(card)))).toBe(true);
  });

  // 2023 Q5(c)(i): the scheme prints each band's number inside its descriptor ("... sense of direction in" over
  // "1 melody."); the card names the band by the descriptor alone, and the six bands cover 0 to 28 once.
  it('2023 Q5(c)(i) names each band by its descriptor without the band number, covering 0 to 28 once', () => {
    const card = authored.find(c => c.id === 'jc-music-2023-cl-q5-c-i')!;
    expect(card.rubric?.system).toBe('french');
    const [melody, ...rest] = card.rubric!.criteria;
    expect([melody.maxMarks, rest.length]).toEqual([28, 0]);
    expect(melody.bands![0].label).toBe('Excellent shape, flow, sense of key and sense of direction in melody.');
    expect(melody.bands!.every(band => !/\bin \d+ melody/.test(band.label))).toBe(true);
    expect(melody.bands!.flatMap(band => band.marks).sort((a, b) => a - b)).toEqual(Array.from({ length: 29 }, (_, i) => i));
  });

  // 2026 Q3(g)(ii)-(v): the four definitions are printed as parts with their labels, as the paper prints them (the
  // desk, 22 Dec 2026); the paper sets "(ii)" a point below its words, so reading order alone put it after them.
  it('2026 Q3(g) shows each definition with its printed label', () => {
    const card = authored.find(c => c.id === 'jc-music-2026-cl-q3-g-ii-iii-iv-v')!;
    expect(card.questionText.split('\n')).toEqual([
      '(ii) A tempo marking.', '(iii) Gradually speeding up.', '(iv) Play the notes one octave higher.', '(v) Gradually getting quieter.',
    ]);
    // The instruction is the stem, so the text opens on a label and the screen hangs (ii) to (v) as parts.
    expect(card.stem).toMatch(/^Insert the correct term or symbol/);
    expect(questionParts(card.questionText)!.map(part => part.label)).toEqual(['(ii)', '(iii)', '(iv)', '(v)']);
  });

  // A printed heading or lead-in sentence above labelled parts is the card's stem, so the question text opens on a
  // label and the screen hangs every part in its gutter (the desk, 22 Dec 21:45, on 2026 Q3(g)).
  it('every card with labelled parts opens its question text on a label', () => {
    const label = /^\((?:[ivx]+|[a-h])\)\s/;
    const unhung = every.filter(c => !label.test(c.questionText) && /\n\((?:[ivx]+|[a-h])\)\s/.test(c.questionText));
    expect(unhung.map(c => c.id)).toEqual([]);
    expect(authored.find(c => c.id === 'jc-music-2023-cl-q5-c-i')!.stem!.split('\n')[0]).toBe('Composing task');
    expect(stemKeepsPrintedBreaks('jc-music')).toBe(true);
    expect(stemWithPrintedBreaks('Composing task\nA member of the school band')).toContain('\n');
  });

  // The desk, 22 Dec 22:15: printed tick-box options sit one to a line, in the paper's order, with no word added.
  it('2024 shows each printed tick-box option on its own line', () => {
    const lines = (id: string) => authored.find(c => c.id === id)!.questionText.split('\n');
    expect(lines('jc-music-2024-cl-q3-c-i-ii-iii').slice(2, 5)).toEqual(['A minor', 'D major', 'G major']);
    const cadences = ['perfect', 'plagal', 'imperfect', 'interrupted'];
    const q6 = lines('jc-music-2024-cl-q6-b-i-ii');
    expect([q6.slice(1, 5), q6.slice(6, 10)]).toEqual([cadences, cadences]);
  });

  // Paper Trail tags each printed question with the topics that carry most of its marks: counted by parts alone, a tie went to the lowest topic id (2023 Q6's 8-mark form part over its 15-mark
  // style card).
  it("each question's main tag is the topic that carries most of its marks", () => {
    const tags: { lang: string; year: number; q: { n: string; primary: string; secondary?: string }[] }[] = JSON.parse(
      readFileSync(resolve(ROOT, 'scripts/paper-trail/topic-tags/tags/jc-music.json'), 'utf8'));
    for (const year of Object.keys(SITTINGS).map(Number)) {
      const marks: Record<string, Record<string, number>> = {};
      const add = (n: string, topic: string, m: number) => { (marks[n] ??= {})[topic] = (marks[n][topic] ?? 0) + m; };
      for (const card of every.filter(c => c.year === year)) add(card.section.slice(1), card.topicId, card.totalMarks);
      const entry = tags.find(t => t.lang === 'ev' && t.year === year)!;
      for (const q of entry.q) {
        const top = Math.max(...Object.values(marks[q.n]));
        expect(marks[q.n][q.primary], `${year} Q${q.n}`).toBe(top);
      }
    }
    const q2023 = tags.find(t => t.lang === 'ev' && t.year === 2023)!.q;
    expect(q2023.find(q => q.n === '6')?.primary).toBe('jc-music-3-3');
  });

  // 2025 Q4(e): the composed melody is placed in the scheme's six bands of 0 to 28.
  it('2025 Q4(e) places the melody in bands that cover 0 to 28 once', () => {
    const card = authored.find(c => c.id === 'jc-music-2025-cl-q4-e')!;
    expect(card.rubric?.system).toBe('french');
    const [melody] = card.rubric!.criteria;
    expect(melody.maxMarks).toBe(28);
    expect(melody.bands!.flatMap(band => band.marks).sort((a, b) => a - b)).toEqual(Array.from({ length: 29 }, (_, i) => i));
  });

  // No score is cut through its own print: jc_music_edges.py cuts every region out of the paper page and records what
  // lies in its outermost pixels.
  it('no source picture is cut through its own print', () => {
    const edges: Record<string, { edges: Record<string, number> }> = JSON.parse(
      readFileSync(resolve(ROOT, 'scripts/markbank/authoring/jc-music-sittings/edges.json'), 'utf8'));
    const shown = new Set(authored.flatMap(card => (card.sourceMaterial?.regions ?? [])
      .map(region => `${card.year} p${region.p} ${region.r.map(v => v.toFixed(3)).join(',')}`)));
    expect(shown.size).toBeGreaterThan(0);
    for (const key of shown) {
      expect(edges[key], `${key}: run scripts/markbank/authoring/jc_music_edges.py`).toBeDefined();
      expect(Object.keys(edges[key].edges), key).toEqual([]);
    }
  });

  it("a scheme's answer picture is the file its manifest names, held back until the answer is shown", async () => {
    const built = await loadCards('jc-music', 'common');
    const figures: Record<string, { src: string; md5: string; solution?: boolean }> = JSON.parse(
      readFileSync(resolve(ROOT, 'components/MarkBank/figures-jc-music.json'), 'utf8'));
    expect(built.filter(card => 'figure' in card && card.figure && !card.audioMaterial).map(card => card.id).sort()).toEqual([
      'jc-music-2022-cl-q2-b', 'jc-music-2022-cl-q2-c', 'jc-music-2022-cl-q3-c-i-ii',
      'jc-music-2023-cl-q3-d', 'jc-music-2023-cl-q4-c-ii-iii-iv',
      'jc-music-2024-cl-q3-f', 'jc-music-2025-cl-q2-a-i-ii-iii-iv-v', 'jc-music-2025-cl-q3-e', 'jc-music-2026-cl-q2-c', 'jc-music-2026-cl-q3-b-i-ii-iii',
      'jc-music-2026-cl-q3-f', 'jc-music-2026-cl-q3-g-ii-iii-iv-v',
    ]);
    const listening = new Set(heard.flatMap(card => [card.questionFigureKey, card.figureKey]));
    expect(heard.filter(card => card.questionFigureKey)).toHaveLength(31);
    for (const key of listening) if (key) expect(figures[key], key).toBeDefined();
    expect(Object.keys(figures).filter(key => !listening.has(key)).sort()).toEqual([
      'jc-music-2022-CL-scheme-q2-b', 'jc-music-2022-CL-scheme-q2-c', 'jc-music-2022-CL-scheme-q3-c-i-c-ii',
      'jc-music-2023-CL-scheme-q3-d', 'jc-music-2023-CL-scheme-q4-c-ii-c-iii-c-iv',
      'jc-music-2024-CL-scheme-q3-f', 'jc-music-2025-CL-scheme-q2-a-i-a-ii-a-iii-a-iv-a-v', 'jc-music-2025-CL-scheme-q3-e',
      'jc-music-2026-CL-scheme-q2-c',
      'jc-music-2026-CL-scheme-q3-b-i-b-ii-b-iii', 'jc-music-2026-CL-scheme-q3-f', 'jc-music-2026-CL-scheme-q3-g-ii-g-iii-g-iv-g-v',
    ]);
    for (const [key, figure] of Object.entries(figures)) {
      expect(Boolean(figure.solution), key).toBe(key.includes('-CL-scheme-'));
      const bytes = readFileSync(resolve(ROOT, 'public', figure.src.replace(/^\//, '')));
      expect(createHash('md5').update(bytes).digest('hex'), key).toBe(figure.md5);
    }
  });

  // Every card files under one of the specification's learning outcomes in curriculum.ts (three strands, 36
  // outcomes).
  it('every built card is the authored card, filed under a Music topic in the Topic Atlas', async () => {
    const built = await loadCards('jc-music', 'common');
    expect(built.map(card => card.id).sort()).toEqual(every.map(card => card.id).sort());
    const subject = CURRICULUM.find(entry => entry.id === 'jc-music');
    const ids = new Set((subject?.strands ?? []).flatMap(strand => strand.subtopics.map(topic => topic.id)));
    for (const card of every) {
      expect(ids.has(card.topicId), card.id).toBe(true);
      expectSavedTopics(filings, card.id, [card.topicId]);
    }
  });

  // The marking-grid panel names the scheme by the card's subject; without its line a Music card read "SEC French".
  it('a card on the marking grid names its scheme as Music', () => {
    expect(rubricLanguage('jc-music')).toBe('Music');
  });
});

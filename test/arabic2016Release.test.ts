import { createHash } from 'node:crypto';
import { readFileSync } from 'node:fs';
import { describe, expect, it } from 'vitest';
import { CARDS as HIGHER } from '../components/MarkBank/cards/arabic/higher';
import { CARDS as ORDINARY } from '../components/MarkBank/cards/arabic/ordinary';
import { partsMarksClaimed } from '../components/MarkBank/SessionScreen';
import { isPointCard, isRubricCard } from '../types/markBank';

const proof = JSON.parse(readFileSync('scripts/markbank/serving-audit/arabic-2016-20261214/preservation.json', 'utf8'));
const authored = JSON.parse(readFileSync('scripts/markbank/authored/arabic.json', 'utf8'));
const vowelAllocations = JSON.parse(readFileSync('scripts/markbank/serving-audit/arabic-2016-20261214/vowel-allocations.json', 'utf8'));
const canonical = (value: unknown): unknown => Array.isArray(value) ? value.map(canonical)
  : value && typeof value === 'object' ? Object.fromEntries(Object.entries(value).sort(([a], [b]) => a < b ? -1 : a > b ? 1 : 0).map(([key, val]) => [key, canonical(val)])) : value;

describe('Arabic 2016 source-reviewed release', () => {
  it('lets the student claim the printed two-mark ending and one-mark explanation independently', () => {
    expect(vowelAllocations.sourceCases).toHaveLength(65);
    const cards = new Map([...HIGHER, ...ORDINARY].map(card => [card.id, card]));
    for (const source of vowelAllocations.sourceCases) {
      const card = cards.get(source.id);
      if (!card || !isPointCard(card)) throw new Error(`Missing priced vowel card: ${source.id}`);
      expect(card.totalMarks, source.id).toBe(3);
      const row = card.rows[0];
      expect(row.kind, source.id).toBe('criterion');
      expect(row.contextNote, source.id).toBe(source.printedNote);
      expect(row.parts?.map(part => part.verbatim), source.id).toEqual(source.labels);
      expect(row.parts?.map(part => part.marks), source.id).toEqual([2, 1]);
      for (const vowel of [0, 2]) for (const justification of [0, 1]) {
        expect(partsMarksClaimed(row, row.id, {
          [`${row.id}:vowel`]: vowel,
          [`${row.id}:justification`]: justification,
        }), `${source.id}: ending ${vowel}, explanation ${justification}`).toBe(vowel + justification);
      }
    }
  });

  it('keeps the extraction answers as three-mark points and discloses the misplaced vowel note', () => {
    const cards = ORDINARY.filter(card => /^ara-2023-ol-q11-[a-e]$/.test(card.id));
    expect(cards).toHaveLength(5);
    for (const card of cards) {
      if (!isPointCard(card)) throw new Error(`Missing extraction point: ${card.id}`);
      expect(card.totalMarks, card.id).toBe(3);
      expect(card.rows, card.id).toHaveLength(1);
      const row = card.rows[0];
      expect(row.kind, card.id).toBe('point');
      expect(row.marks, card.id).toBe(3);
      expect(row.parts, card.id).toBeUndefined();
      expect(row.permittedMarks, card.id).toBeUndefined();
      expect(row.contextNote, card.id).toContain('2 marks allocated for each ending accent and 1 mark for the justification');
      expect(row.contextNote, card.id).toContain('The paper asks for words or grammatical forms from the quotation');
      expect(row.contextNote, card.id).toContain('without inventing separate vowel or justification marks');
    }
    // Q12 has its own complete vowel answers; the scheme does not print this split there.
    const next = ORDINARY.filter(card => /^ara-2023-ol-q12-[a-e]$/.test(card.id));
    expect(next).toHaveLength(5);
    for (const card of next) {
      if (!isPointCard(card)) throw new Error(`Missing Q12 answer: ${card.id}`);
      expect(card.rows[0].parts, card.id).toBeUndefined();
      expect(card.rows[0].contextNote, card.id).not.toContain('2 marks allocated');
    }
  });

  it('serves every one of the 68 printed parts and preserves the 682 previously released cards', () => {
    expect(proof.newIds).toHaveLength(68);
    expect(authored).toHaveLength(750);
    expect(authored.map((card: { id: string }) => card.id).sort()).toEqual([
      ...Object.keys(proof.retainedHashes), ...Object.keys(proof.changes), ...proof.newIds,
    ].sort());
    const built = [...HIGHER, ...ORDINARY];
    expect(built.filter(card => card.year === 2016).map(card => card.id).sort()).toEqual(proof.newIds);
    expect(Object.keys(proof.retainedHashes)).toHaveLength(576);
    expect(Object.keys(proof.changes)).toHaveLength(106);
    for (const [id, hash] of Object.entries(proof.retainedHashes)) {
      const card = authored.find((candidate: { id: string }) => candidate.id === id);
      expect(card, id).toBeDefined();
      expect(createHash('sha256').update(JSON.stringify(canonical(card))).digest('hex'), id).toBe(hash);
    }
    for (const [id, value] of Object.entries(proof.changes)) {
      const change = value as { before: { totalMarks: number; conceptId: string; topicId: string }; after: unknown };
      const card = authored.find((candidate: { id: string }) => candidate.id === id);
      expect(card, id).toEqual(change.after);
      expect(card.totalMarks, id).toBe(change.before.totalMarks);
      expect(card.conceptId, id).toBe(change.before.conceptId);
      expect(card.topicId, id).toBe(change.before.topicId);
    }
  });

  it.each([{ level: 'Higher', cards: HIGHER }, { level: 'Ordinary', cards: ORDINARY }])('prices every 2016 $level grammar part at its own three marks', ({ cards }) => {
    // Both schemes print five parts at three marks under each of Q10–Q13.
    // Higher Q10's total must never leak into Q11(a).
    const grammar = cards.filter(card => card.year === 2016 && /-q1[0-3]-/.test(card.id));
    expect(grammar).toHaveLength(20);
    for (const card of grammar) {
      if (!isPointCard(card)) throw new Error(`Not a point card: ${card.id}`);
      expect(card.totalMarks, card.id).toBe(3);
      expect(card.rows.reduce((sum, row) => sum + (row.marks ?? 0), 0), card.id).toBe(3);
      expect(card.rows.some(row => /^_+$/.test(row.verbatim)), card.id).toBe(false);
    }
  });

  it('discloses the Ordinary Q9(c) printed arithmetic error beside the 35-mark grid', () => {
    // Scheme PDF p8: printed 3/7/5 and total 35; adjacent Q9(d) has 23/7/5.
    const card = ORDINARY.find(candidate => candidate.id === 'ara-2016-ol-q9-c');
    if (!card || !isRubricCard(card) || card.rubric.system !== 'french') throw new Error('Missing 2016 Ordinary Q9(c)');
    expect(card.totalMarks).toBe(35);
    expect(card.rubric.criteria.map(row => row.maxMarks)).toEqual([23, 7, 5]);
    expect(card.rubric.practiceNotes?.some(note => note.includes('prints 3 marks') && note.includes('35 − 7 − 5'))).toBe(true);
  });

  it('keeps printed length instructions, all six composition choices and raised letters with their own question', () => {
    for (const id of ['ara-2016-hl-q7', 'ara-2016-hl-q8', 'ara-2016-ol-q7', 'ara-2016-ol-q8', 'ara-2016-ol-q9-c', 'ara-2016-ol-q9-d']) {
      const card = authored.find((c: { id: string }) => c.id === id);
      expect(card.stem, id).toContain('٧٠ كلمة');
    }
    for (const id of ['ara-2016-hl-q15', 'ara-2016-ol-q15']) {
      const card = authored.find((c: { id: string }) => c.id === id);
      expect(card.questionText.split('\n'), id).toHaveLength(7);
      expect(card.sourceMaterial.pages, id).toContain(11);
    }
    expect(authored.find((c: { id: string }) => c.id === 'ara-2016-ol-q9-a').questionText).toMatch(/القصيدة\.$/);
    expect(authored.find((c: { id: string }) => c.id === 'ara-2016-ol-q9-b').questionText).toMatch(/^تتميز لغة/);
    expect(authored.find((c: { id: string }) => c.id === 'ara-2016-hl-q10-c').rows[0].verbatim).toBe('أخاك');
    expect(authored.find((c: { id: string }) => c.id === 'ara-2016-hl-q11-a').rows[0].verbatim).toMatch(/^منيرُ:/);
  });

  it('serves bounded original context for every new or repaired card with a source attachment', () => {
    const affected = new Set([...proof.newIds, ...Object.keys(proof.changes)]);
    const served = new Map([...HIGHER, ...ORDINARY].map(card => [card.id, card]));
    for (const card of authored) {
      if (!affected.has(card.id) || !card.sourceMaterial) continue;
      const source = served.get(card.id)?.sourceMaterial;
      expect(source, card.id).toEqual(card.sourceMaterial);
      expect(source?.regions?.length, card.id).toBeGreaterThan(0);
      for (const page of source?.pages ?? []) {
        expect(source?.regions?.some(region => !Array.isArray(region) && region.p === page), `${card.id} page ${page}`).toBe(true);
      }
    }
    for (const level of ['hl', 'ol']) {
      expect(served.get(`ara-2016-${level}-q15`)?.sourceMaterial?.pages).toEqual([10, 11]);
    }
  });
});

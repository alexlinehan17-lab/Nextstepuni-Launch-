import { createHash } from 'node:crypto';
import { readFileSync } from 'node:fs';
import { describe, expect, it } from 'vitest';
import { CARDS } from '../components/MarkBank/cards/arabic/ordinary';
import { frenchMarks, frenchScoreId } from '../components/MarkBank/frenchRubric';
import { isRubricCard, type SecRubricCard } from '../types/markBank';

const proof = JSON.parse(readFileSync('scripts/markbank/serving-audit/arabic-completed-20261202/preservation.json', 'utf8'));
const authored = JSON.parse(readFileSync('scripts/markbank/authored/arabic.json', 'utf8'));
const canonical = (value: unknown): unknown => Array.isArray(value) ? value.map(canonical)
  : value && typeof value === 'object' ? Object.fromEntries(Object.entries(value).sort(([a], [b]) => a < b ? -1 : a > b ? 1 : 0).map(([key, val]) => [key, canonical(val)])) : value;
const additions = CARDS.filter(card => proof.additions.some((expected: { id: string }) => expected.id === card.id));

describe('twelve recovered Arabic2024Ordinary drafts', () => {
  it('retains all360 reviewed authored objects and serves exactly the12 independently reviewed drafts', () => {
    expect(authored).toHaveLength(372);
    expect(new Set(authored.map((card: { id: string }) => card.id)).size).toBe(372);
    for (const [id, hash] of Object.entries(proof.retainedHashes)) {
      const card = authored.find((c: { id: string }) => c.id === id);
      expect(createHash('sha256').update(JSON.stringify(canonical(card))).digest('hex'), id).toBe(hash);
    }
    expect(additions).toHaveLength(12);
    for (const expected of proof.additions) expect(authored.find((c: { id: string }) => c.id === expected.id)).toEqual(expected);
  });

  it('scores every valid grid combination at the published three-criterion total, without awarding example bullets', () => {
    for (const candidate of additions) {
      expect(isRubricCard(candidate)).toBe(true);
      const card = candidate as SecRubricCard;
      if (card.rubric.system !== 'french') throw new Error('Expected the published three-row grid');
      const criteria = card.rubric.criteria;
      expect(criteria.map(c => c.maxMarks)).toEqual(proof.publishedGrids[String(card.totalMarks)]);
      expect(criteria).toHaveLength(3);
      for (const criterion of criteria) {
        expect(criterion.permittedMarks).toEqual(Array.from({ length: criterion.maxMarks + 1 }, (_v, i) => i));
      }
      let maximum = 0;
      for (const a of criteria[0].permittedMarks) for (const b of criteria[1].permittedMarks) for (const c of criteria[2].permittedMarks) {
        const score = frenchMarks(card, { [frenchScoreId(criteria[0].id)]: a, [frenchScoreId(criteria[1].id)]: b, [frenchScoreId(criteria[2].id)]: c });
        if (score !== a + b + c || score > card.totalMarks) throw new Error(`${card.id}: invalid grid award ${a}/${b}/${c}`);
        maximum = Math.max(maximum, score);
      }
      expect(maximum).toBe(card.totalMarks);
    }
  });

  it('keeps composition as one complete six-title choice and the Q9 source qualifications as guidance', () => {
    const composition = additions.find(c => c.id === 'ara-2024-ol-q15');
    expect(composition?.questionText.match(/[١٢٣٤٥٦]\.\s*/gu)).toHaveLength(6);
    expect(composition?.sourceMaterial?.pages).toEqual([12, 13]);
    for (const id of ['ara-2024-ol-q9-a', 'ara-2024-ol-q9-b', 'ara-2024-ol-q9-c']) {
      const card = additions.find(c => c.id === id);
      if (!card || !isRubricCard(card) || card.rubric.system !== 'french') throw new Error(id);
      expect(card.rubric.taskRequirements).toContain('(Accept 4)');
      expect(card.rubric.criteria).toHaveLength(3);
    }
  });
});

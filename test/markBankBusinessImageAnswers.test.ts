import { describe, expect, it } from 'vitest';
import { CARDS as higher } from '../components/MarkBank/cards/business/higher';
import { CARDS as ordinary } from '../components/MarkBank/cards/business/ordinary';
import source from '../components/MarkBank/cards/business/rubric-authored.json';
import reviewed from '../components/MarkBank/cards/business/image-answers.json';
import exceptions from '../scripts/markbank/authored/business-expected-review.json';
import { businessMarks, businessScoreId, type BusinessScores } from '../components/MarkBank/businessRubric';

describe('reviewed Business image answers', () => {
  it('opens all twenty-four image answers first, preserving every support page and published scoring allocation', () => {
    expect(Object.keys(reviewed.cards).sort()).toEqual(exceptions.map(item => item.id)
      .filter(id => id !== 'bus-2021-hl-s3-q6cii').sort()); // no picture either: its scheme prints only "Accept relevant reward".
    for (const [id, image] of Object.entries(reviewed.cards)) {
      const card = [...higher, ...ordinary].find(card => card.id === id)!;
      const original = source.cards.find(card => card.id === id)!;
      if (card.kind !== 'rubric' || card.rubric.system !== 'business') throw new Error(id);
      expect(card.rubric.schemePages[0], id).toBe(image.page);
      expect([...card.rubric.schemePages].sort(), id).toEqual([...original.rubric.schemePages].sort());
      expect(card.rubric.schemeRegions?.[0], id).toEqual({ p: image.page, r: image.region });
      expect(card.rubric.responses, id).toEqual(original.rubric.responses);
      const { schemeRegions, schemePages, ...unchangedRubric } = card.rubric;
      expect(unchangedRubric, id).toEqual(Object.fromEntries(Object.entries(original.rubric).filter(([key]) => key !== 'schemePages')));
      expect(schemeRegions?.slice(1), id).toEqual(image.supportRegions);
      expect(schemeRegions?.map(region => {
        if (Array.isArray(region)) throw new Error(`${id}: source region must name its page`);
        return region.p;
      }), id).toEqual(schemePages);
      expect(card.sourceMaterial?.regions, id).toEqual(image.paper.regions);
      expect(card.sourceMaterial?.pages, id).toEqual(original.paperPages);
      expect(card.questionText, id).toBe(original.questionText);
      expect(card.paperFileid, id).toBe(image.paper.fileid);
      expect(image.paper.sourceSha256, id).toMatch(/^[0-9a-f]{64}$/);
      for (const region of [...(schemeRegions ?? []), ...image.paper.regions]) {
        if (Array.isArray(region)) throw new Error(`${id}: source region must name its page`);
        expect(region.r.length, id).toBe(4);
        expect(region.r.every(value => value >= 0 && value <= 1), id).toBe(true);
        expect(region.r[0], id).toBeLessThan(region.r[2]);
        expect(region.r[1], id).toBeLessThan(region.r[3]);
        expect(region.r, id).not.toEqual([0, 0, 1, 1]);
      }
      expect(card.totalMarks, id).toBe(original.totalMarks);
      expect(image.sourceSha256, id).toMatch(/^[0-9a-f]{64}$/);
      const [left, top, right, bottom] = image.region;
      expect(left >= 0 && top >= 0 && right <= 1 && bottom <= 1 && left < right && top < bottom, id).toBe(true);
      const scores: BusinessScores = {};
      for (const response of card.rubric.responses) for (const allocation of response.allocations) {
        scores[businessScoreId(response.id, allocation.id)] = Math.max(...allocation.permittedMarks);
      }
      expect(businessMarks(card, scores), id).toBe(card.totalMarks);
    }
  });

  it('uses the authored source bounds and page order for other Business cards', () => {
    const ids = new Set(Object.keys(reviewed.cards));
    for (const original of source.cards.filter(card => !ids.has(card.id))) {
      const card = [...higher, ...ordinary].find(card => card.id === original.id)!;
      if (card.kind !== 'rubric' || card.rubric.system !== 'business') throw new Error(card.id);
      expect(card.rubric.schemePages, card.id).toEqual(original.rubric.schemePages);
      expect(card.rubric.schemeRegions, card.id).toEqual('schemeRegions' in original.rubric ? original.rubric.schemeRegions : undefined);
      expect(card.sourceMaterial?.regions, card.id).toEqual('sourceRegions' in original ? original.sourceRegions : undefined);
    }
  });
});

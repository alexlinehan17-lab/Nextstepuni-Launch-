import { describe, expect, it } from 'vitest';
import { CARDS as higher } from '../components/MarkBank/cards/lithuanian/higher';
import { CARDS as ordinary } from '../components/MarkBank/cards/lithuanian/ordinary';
import authored from '../scripts/markbank/authored/lithuanian.json';
import before from '../scripts/markbank/lithuanian-context-20261202/before-card.json';

describe('Lithuanian 2025 Higher writing task referring to both texts', () => {
  it('keeps its existing task and published assessment while supplying both texts', () => {
    const card = authored.find(c => c.id === before.id)!;
    expect({ ...card, sourceMaterial: before.sourceMaterial }).toEqual(before);
    expect(card.sourceMaterial.pages).toEqual([4, 7, 10]);
    expect(card.sourceMaterial.regions?.filter(r => r.p === 10)).toHaveLength(2);
    for (const { r } of card.sourceMaterial.regions ?? []) {
      expect(r[2]).toBeGreaterThan(r[0]);
      expect(r[3]).toBeGreaterThan(r[1]);
    }
  });

  it('serves the reviewed source through the original Higher card only', () => {
    const card = higher.find(c => c.id === before.id)!;
    expect(card.sourceMaterial).toEqual(authored.find(c => c.id === before.id)!.sourceMaterial);
    expect(card.paperFileid).toBe('LC550ALP000EV');
    expect(card.totalMarks).toBe(30);
    expect(ordinary.some(c => c.id === before.id)).toBe(false);
    expect(higher).toHaveLength(440);
    expect(ordinary).toHaveLength(335);
  });
});

/**
 * @license
 * SPDX-License-Identifier: Apache-2.0
 *
 * Every Technology Mark Bank card resolves to a printed question in the Topic
 * Atlas: its own booklet (the card's paperFileid), its own printed number
 * (Section A's "7", or Sections B and C as "B2" and "C4", the n the Atlas
 * tags use), and at least one Atlas topic of the card's own level. A card
 * whose question the Atlas does not list, or lists under no topic, is a card a
 * student can practise but never reach by topic.
 */

import keys from '../scripts/markbank/authoring/tech_fixed_keys.json';
import { isPointCard } from '../types/markBank';
import { beforeAll, describe, expect, it } from 'vitest';
import { expectFiledAndGetArchiveIds } from './atlasFilingAssertions';
import { loadAtlasModel } from '../components/PaperTrail/atlasModel';
import { CARDS as TECHNOLOGY_HIGHER } from '../components/MarkBank/cards/technology/higher';
import { CARDS as TECHNOLOGY_ORDINARY } from '../components/MarkBank/cards/technology/ordinary';
import { topicsForPaper } from '../components/PaperTrail/topics';
import { examTopicDefinition } from '../data/examTopics/registry';

const cards = [...TECHNOLOGY_HIGHER, ...TECHNOLOGY_ORDINARY];

beforeAll(() => loadAtlasModel('technology'));

describe('Technology cards in the Topic Atlas', () => {
  it('keeps the printed fixed answers without a free choice', () => {
    expect(Object.keys(keys)).toHaveLength(76);
    const byId = new Map(cards.filter(isPointCard).map(c => [c.id, c]));
    for (const [id, item] of Object.entries(keys)) {
      for (const [index, answer] of Object.entries(item.answers)) {
        if (id === 'tech-2011-hl-a12-ii') {
          expect(byId.get(id)!.rows[1].verbatim.split('\n')).toContain(answer);
          continue;
        }
        const row = byId.get(id)!.rows[Number(index)];
        const printed = id === 'tech-2011-hl-c4b' && index === '2' ? 'S = (1.96/0.1)²' : answer;
        expect(row.verbatim, id).toBe(printed);
        expect(row.openList, id).toBeFalsy();
      }
    }
    const lever = byId.get('tech-2011-hl-a12-ii')!;
    expect(lever.rows.map(r => [r.verbatim, r.marks])).toEqual([
      ['F1 x D1 = F2 x D2', 2], ['F1 x 0.2 = 100 x 0.5\nF1 = 250N', 1],
    ]);
    expect(byId.get('tech-2010-ol-a6')!.rows[1].permittedMarks).toEqual([0, 2, 4]);
    expect(byId.get('tech-2011-hl-a9-ii')!.rows[0].permittedMarks).toEqual([0, 1, 2]);
    for (const n of [4, 6, 12]) {
      const calc = byId.get('tech-2018-hl-a' + n)!;
      expect(calc.rows[0].permittedMarks).toEqual([0, 3, 6]);
      expect(calc.rows[0].ask).toBeFalsy();
      expect(calc.rows[0].openList).toBeFalsy();
      if (n !== 4) expect(calc.figure?.solution).toBe(true);
    }
    const nano = byId.get('tech-2020-hl-c1a-i')!;
    expect(nano.stem).toContain('10⁻⁹');
    expect(nano.questionText).toContain('10⁻⁹');
    expect(nano.rows[0].verbatim).toBe('1 × 10⁻⁹ metres = 0.000 000 001 metres.');
    expect(nano.rows[0].openList).toBeFalsy();
    const rgb = byId.get('tech-2025-hl-b2b-i')!;
    expect(rgb.rows[0].verbatim).toContain('I² x R or P=V²/R');
    expect(rgb.rows.some(row => row.openList)).toBe(false);
    const beq = byId.get('tech-2024-hl-c4b-iii')!;
    expect(beq.rows.slice(0, 2).map(row => row.verbatim)).toEqual([
      'BEQ (break-even quantity) = Fixed costs ÷ (Manual cost per unit – automated cost per unit)',
      '= 500 ÷ (8.5 – 0.15) = 60',
    ]);
    expect(beq.rows.some(row => row.openList)).toBe(false);
  });

  it('keeps the previous graph labels out of the smart materials question', () => {
    const card = cards.find(c => c.id === 'tech-2023-hl-b2d');
    expect(card?.stem || '').toBe('');
    expect(card?.questionText).toContain('Shape memory materials • Piezoelectric materials.');
  });

  it('reads a printed section and question off every card', () => {
    for (const card of cards) {
      expect(card.questionRef, card.id).toMatch(/^\d{4} (?:HL|OL) Section [ABC] Q\d+/);
    }
  });

  it('resolves every card to its own printed question under a topic of its level', () => {
    const missing: string[] = [];
    for (const card of cards) {
      const [, section, q] = card.questionRef.match(/Section ([ABC]) Q(\d+)/)!;
      const n = section === 'A' ? q : `${section}${q}`;
      const fileid = `${String(card.paperFileid).replace(/\.pdf$/i, '')}.pdf`;
      const paper = topicsForPaper('technology', card.year, card.level, 'ev', fileid);
      const question = paper?.q.find(item => item.n === n);
      if (!paper || !question) {
        missing.push(`${card.id}: ${fileid} has no question ${n}`);
        continue;
      }
      const topics = expectFiledAndGetArchiveIds(paper, question, card.id);
      if (!topics.some(id => examTopicDefinition(id)?.level === card.level)) {
        missing.push(`${card.id}: question ${n} has no ${card.level} topic`);
      }
    }
    expect(missing).toEqual([]);
  });
});

import { describe, expect, it } from 'vitest';
import { CARDS } from '../components/MarkBank/cards/music/higher';
import { marksClaimed } from '../components/MarkBank/SessionScreen';
import { isPointCard } from '../types/markBank';

const card = (id: string) => {
  const found = CARDS.find(candidate => candidate.id === id);
  if (!found || !isPointCard(found)) throw new Error(`Missing Music point card: ${id}`);
  return found;
};

describe('deferred Music keeps the SEC partial-credit prices selectable', () => {
  it.each([
    'mus-2022-hl-deferred-l-q2-d', 'mus-2022-hl-deferred-l-q4-e',
    'mus-2022-hl-deferred-l-q6-c', 'mus-2022-hl-deferred-l-q6-f',
    'mus-2022-hl-deferred-l-q6-g', 'mus-2022-hl-deferred-l-q6-h',
    'mus-2022-hl-deferred-l-q6-i', 'mus-2023-hl-deferred-l-q1-a',
    'mus-2023-hl-deferred-l-q1-e', 'mus-2023-hl-deferred-l-q1-f',
    'mus-2023-hl-deferred-l-q1-k-ii', 'mus-2023-hl-deferred-l-q3-d',
    'mus-2023-hl-deferred-l-q4-d', 'mus-2023-hl-deferred-l-q5-a-d',
  ])('%s can award the printed one mark for a partly correct response', id => {
    const c = card(id);
    const row = c.rows.find(candidate => /partial/i.test(candidate.contextNote ?? ''));
    expect(row).toBeDefined();
    expect(row?.kind).toBe('criterion');
    expect(row?.permittedMarks).toContain(1);
    expect(marksClaimed(c, { [row!.id]: 1 })).toBe(1);
  });

  it('2022 Q6(c) combines two 1.5-mark responses with a printed partial price of 1', () => {
    const c = card('mus-2022-hl-deferred-l-q6-c');
    const row = c.rows[0];
    expect(row.permittedMarks).toEqual([0, 1, 1.5, 2, 2.5, 3]);
    expect(marksClaimed(c, { [row.id]: 2.5 })).toBe(2.5);
    expect(marksClaimed(c, { [row.id]: 0.5 })).toBe(0);
    expect(marksClaimed(c, { [row.id]: 3 })).toBe(3);
  });

  it('2023 Q5 A(a) names both half-mark requirements in each shared criterion', () => {
    const c = card('mus-2023-hl-deferred-l-q5-a-a');
    const rows = c.rows.filter(row => row.kind === 'criterion');
    expect(rows).toHaveLength(2);
    for (const row of rows) {
      expect(row.verbatim).toContain('Time signature');
      expect(row.verbatim).toContain('rhythm');
      expect(row.permittedMarks).toEqual([0, 0.5, 1]);
      expect(marksClaimed(c, { [row.id]: 0.5 })).toBe(0.5);
    }
  });

  it('2023 Q4(d) prices its similarity and difference independently, with the printed comparison table', () => {
    const c = card('mus-2023-hl-deferred-l-q4-d');
    expect(c.figure?.candId).toBe('music-2023-HL-deferred-scheme-p11-l-q4-d');
    expect(c.figure?.solution).toBe(true);
    expect(c.rows.map(row => row.verbatim)).toEqual(['Similarity', 'Difference']);
    expect(c.rows.map(row => row.permittedMarks)).toEqual([[0, 1, 2], [0, 1, 2]]);
    expect(marksClaimed(c, { [c.rows[0].id]: 2, [c.rows[1].id]: 1 })).toBe(3);
  });
});

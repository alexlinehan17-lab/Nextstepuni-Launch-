import { describe, expect, it } from 'vitest';
import { CARDS as HIGHER } from '../components/MarkBank/cards/mandarin-chinese/higher';
import { CARDS as ORDINARY } from '../components/MarkBank/cards/mandarin-chinese/ordinary';
import { marksClaimed } from '../components/MarkBank/SessionScreen';
import { isPointCard } from '../types/markBank';

const card = (id: string) => {
  const found = [...HIGHER, ...ORDINARY].find(c => c.id === id);
  if (!found || !isPointCard(found)) throw new Error(`Missing point card: ${id}`);
  return found;
};

describe('Mandarin 2022 published awards', () => {
  it('allows only zero, four or eight marks independently for the date and time', () => {
    const c = card('man-2022-ol-a-2-b');
    for (const date of [0, 4, 8]) {
      for (const time of [0, 4, 8]) {
        expect(marksClaimed(c, { 'r-1': date, 'r-2': time })).toBe(date + time);
      }
    }
    expect(marksClaimed(c, { 'r-1': 3, 'r-2': 7 })).toBe(0);
  });

  it('awards three Chinese words and three English meanings independently', () => {
    const c = card('man-2022-ol-a-4-i');
    expect(c.totalMarks).toBe(6);
    expect(marksClaimed(c, {}, { 'r-1': [0, 1, 2, 3] })).toBe(3);
    expect(marksClaimed(c, {}, { 'r-2': [0, 1, 2, 3] })).toBe(3);
    expect(marksClaimed(c, {}, { 'r-1': [0, 1, 2], 'r-2': [0, 1, 2] })).toBe(6);
    expect(marksClaimed(c, {}, { 'r-1': [0], 'r-2': [2, 3] })).toBe(3);
  });

  it('keeps the open explanation at its printed one-mark award', () => {
    const c = card('man-2022-ol-a-4-g');
    expect(c.rows[0].verbatim).toBe('The scheme prints no answer for this part.');
    expect(marksClaimed(c, { 'r-1': 1 })).toBe(1);
    expect(marksClaimed(c, { 'r-1': 2 })).toBe(0);
  });

  it('caps the alternative characters and meanings at one mark per blank', () => {
    const c = card('man-2022-hl-a-4-g');
    expect(c.totalMarks).toBe(12);
    expect(marksClaimed(c, {}, { 'r-10': [0, 1], 'r-11': [0, 1] })).toBe(2);
    expect(c.taskGroups?.map(g => g.marks)).toEqual([3, 3, 3, 3]);
  });

  it('gives each of the ten matching words its own mark', () => {
    const c = card('man-2022-ol-a-1');
    expect(c.rows).toHaveLength(10);
    for (const row of c.rows) expect(marksClaimed(c, { [row.id]: 'yes' })).toBe(1);
    expect(marksClaimed(c, Object.fromEntries(c.rows.map(r => [r.id, 'yes' as const])))).toBe(10);
  });
});

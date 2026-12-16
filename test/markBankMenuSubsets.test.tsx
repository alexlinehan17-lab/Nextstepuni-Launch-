/**
 * @license
 * SPDX-License-Identifier: Apache-2.0
 *
 * A set limited inside a menu (MarkRow.group.subsets): Junior Cycle Science
 * 2026 Q13 pools "(e) Any three" of six differences with (f) and (g) in one
 * 4 + 3 + 3 + 3 + 2 ladder. Only three (e) answers count; the screen locks the
 * rest of the set once three are claimed and prints the scheme's "Any three"
 * beside it. Purely additive: a menu with no sets scores exactly as before.
 */

import { describe, expect, test, vi } from 'vitest';
import { fireEvent, render, screen } from '@testing-library/react';

import SessionScreen from '@/components/MarkBank/SessionScreen';
import { builtDecks, loadCards } from '@/components/MarkBank/deck';
import {
  bestClaimedMarks, groupMarks, ladderGroupMarks, optionGroupMarks, withinSubsets,
  type MarkRow, type SecCard, type SecQuestionCard,
} from '@/types/markBank';

vi.mock('@/components/PaperTrail/vaultDocs', () => ({ vaultPdf: vi.fn(() => new Promise(() => {})) }));

const differences = ['Star one', 'Star two', 'Star three', 'Star four', 'Star five', 'Star six'];
const q13 = {
  claimMax: 5, perOption: 4, perOptionSteps: [4, 3, 3, 3, 2], options: [...differences, '(f) Third graph', '(g) 3 (months)'],
  subsets: [{ options: [0, 1, 2, 3, 4, 5], claimMax: 3, label: '(e) Any three' }],
};
const { subsets: _subsets, ...withoutSubsets } = q13;
const plain: typeof withoutSubsets & { subsets?: undefined } = withoutSubsets;

describe('the limit', () => {
  test('a fourth (e) answer adds nothing, whatever the click order', () => {
    expect(ladderGroupMarks(q13, [0, 1, 2])).toBe(10);
    expect(ladderGroupMarks(q13, [0, 1, 2, 3])).toBe(10);
    expect(ladderGroupMarks(q13, [3, 0, 1, 2])).toBe(10);
    expect(ladderGroupMarks(plain, [0, 1, 2, 3])).toBe(13);
  });
  test('three (e) answers with (f) and (g) earn the full 15, the group is still worth 15', () => {
    expect(ladderGroupMarks(q13, [0, 1, 2, 6, 7])).toBe(15);
    expect(ladderGroupMarks(q13, [0, 1, 2, 3, 4, 5, 6, 7])).toBe(15);
    expect(groupMarks(q13)).toBe(groupMarks(plain));
  });
  test('options outside every set are never filtered', () => {
    expect(withinSubsets(q13, [6, 7, 0, 1, 2, 3, 4])).toEqual([6, 7, 0, 1, 2]);
  });
  test('no field, no change', () => {
    expect(withinSubsets(plain, [3, 1, 1, 0, 2])).toEqual([3, 1, 0, 2]);
    const priced = { claimMax: 2, perOption: 3, options: ['a', 'b', 'c'], optionMarks: [3, 2, 1] };
    expect(optionGroupMarks(priced, [0, 1, 2])).toBe(5);
  });
});

describe('on screen', () => {
  test('three (e) answers lock the other three, under the scheme\'s "Any three"', () => {
    const c = {
      source: 'sec', kind: 'question', id: 'subset-fixture', subjectId: 'jc-science', level: 'common',
      topicId: 'jc-science-4-0', conceptId: 'subset', year: 2026, paperFileid: null, section: 'Q13',
      questionRef: '2026 CL Q13(e)–(g)', questionText: '(e) State three differences between a star and its planet.',
      tariffModel: { kind: 'fixed' }, totalMarks: 15,
      rows: [{ id: 'm', kind: 'anyN', verbatim: '4 + 3 + 3 + 3 + 2', marks: 15, group: q13 } as MarkRow],
      schemeCitation: 'fixture', specVersion: 'fixture', qa: { gates: [], humanReviewedBy: 'x', humanReviewedAt: '2026-12-16' },
    } as unknown as SecQuestionCard;
    render(<SessionScreen cards={[c]} subjectLabel="Science" onGrade={vi.fn()} onFinish={vi.fn()} onExit={vi.fn()} />);
    fireEvent.click(screen.getByRole('button', { name: /Reveal the marking scheme/i }));
    expect(screen.getByText('(e) Any three')).toBeInTheDocument();
    for (const name of [/^Star one/, /^Star two/, /^Star three/]) fireEvent.click(screen.getByRole('button', { name }));
    expect(document.getElementById('mark-bank-grade-guidance')?.textContent).toContain('You claimed 10 of 15 marks');
    expect(screen.getByRole('button', { name: /^Star four/ })).toBeDisabled();
    expect(screen.getByRole('button', { name: /^\(f\) Third graph/ })).not.toBeDisabled();
    fireEvent.click(screen.getByRole('button', { name: /^\(f\) Third graph/ }));
    fireEvent.click(screen.getByRole('button', { name: /^\(g\) 3 \(months\)/ }));
    expect(document.getElementById('mark-bank-grade-guidance')?.textContent).toContain('You claimed 15 of 15 marks');
  });
});

// The two marks functions exactly as they were before sets (commit 1d52e590bf, types/markBank.ts).
function optionGroupMarksBefore(g: { claimMax: number; optionMarks: readonly number[]; optionOf?: readonly (number | null)[] },
  picked: readonly number[]): number {
  const best = new Map<number, number>();
  for (const i of new Set(picked)) {
    const answer = g.optionOf?.[i] ?? i;
    best.set(answer, Math.max(best.get(answer) ?? 0, g.optionMarks[i] ?? 0));
  }
  return bestClaimedMarks([...best.values()], g.claimMax);
}
function ladderGroupMarksBefore(g: { claimMax: number; perOptionSteps: readonly number[]; optionMarks?: readonly number[];
  optionOf?: readonly (number | null)[] }, picked: readonly number[]): number {
  if (!g.optionMarks) {
    return g.perOptionSteps.slice(0, Math.min(new Set(picked).size, g.claimMax)).reduce((n, m) => n + m, 0);
  }
  const best = new Map<number, number>();
  for (const i of new Set(picked)) {
    const answer = g.optionOf?.[i] ?? i;
    const cap = g.optionMarks[i] ?? Infinity;
    best.set(answer, Math.max(best.get(answer) ?? 0, cap));
  }
  const caps = [...best.values()].sort((a, b) => b - a).slice(0, Math.max(0, g.claimMax));
  const steps = [...g.perOptionSteps].sort((a, b) => b - a);
  return caps.reduce((sum, cap, k) => sum + Math.min(steps[k] ?? 0, cap), 0);
}

describe('every deck\'s totals are the same as before', () => {
  test('every menu without sets, every number of picks, tapped twice, scores as the functions before sets did', async () => {
    let menus = 0;
    let limited = 0;
    for (const { subjectId, level } of builtDecks()) {
      const cards: SecCard[] = await loadCards(subjectId, level);
      for (const card of cards) {
        if (!('rows' in card) || !Array.isArray(card.rows)) continue;
        for (const row of card.rows as MarkRow[]) {
          const g = row.group;
          if (row.kind !== 'anyN' || !g) continue;
          menus++;
          const all = g.options.map((_o, j) => j);
          if (g.subsets) {
            limited++;
            // Never lower than the whole menu was worth: a full claim pays the same.
            const bare = { ...g, subsets: undefined };
            if (g.perOptionSteps) expect(ladderGroupMarks({ ...g, perOptionSteps: g.perOptionSteps }, all), `${card.id} ${row.id} full`)
              .toBe(ladderGroupMarksBefore({ ...bare, perOptionSteps: g.perOptionSteps }, all));
            expect(groupMarks(g), `${card.id} ${row.id} worth`).toBe(groupMarks(bare));
            continue;
          }
          for (let k = 0; k <= all.length; k++) {
            const picked = [...all.slice(0, k), ...all.slice(0, k)];
            expect(withinSubsets(g, picked), `${card.id} ${row.id} k=${k}`).toEqual(all.slice(0, k));
            const steps = g.perOptionSteps;
            if (steps) expect(ladderGroupMarks({ ...g, perOptionSteps: steps }, picked), `${card.id} ${row.id} k=${k}`)
              .toBe(ladderGroupMarksBefore({ ...g, perOptionSteps: steps }, picked));
            const prices = g.optionMarks;
            if (prices) expect(optionGroupMarks({ ...g, optionMarks: prices }, picked), `${card.id} ${row.id} k=${k}`)
              .toBe(optionGroupMarksBefore({ ...g, optionMarks: prices }, picked));
          }
        }
      }
    }
    expect(menus).toBeGreaterThan(1500);
    expect(limited).toBeGreaterThanOrEqual(1);
  }, 600_000);
});

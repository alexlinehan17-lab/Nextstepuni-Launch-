import { signalRenderedMediaReady } from './fixtures/mediaReady';
/**
 * @license
 * SPDX-License-Identifier: Apache-2.0
 *
 * "Select all" on a row priced in named components (MarkRow.parts).
 *
 * Such a row scores its components and never its own claim (partsMarksClaimed),
 * so "Select all — I had them all" (and "Select all in this route") must place
 * each component at its printed maximum, as pressing its top mark does. It
 * used to set only the row's own claim: on Link Modules 2018 A6 ("2 responses
 * at 2 marks (1+1)") the student pressed it, both controls stayed at 0 and the
 * card scored 0 of 4. Menus ("any N of"), routes and ordinary rows keep what
 * "Select all" did for them before.
 */
import { describe, expect, test, vi } from 'vitest';
import { fireEvent, render, screen, within } from '@testing-library/react';
import SessionScreen, { claimableTotal, type SessionCardResult } from '@/components/MarkBank/SessionScreen';
import { isPointCard, type MarkRow, type SecCard, type SecQuestionCard } from '@/types/markBank';
import { CARDS as CONSTRUCTION_HIGHER } from '@/components/MarkBank/cards/construction-studies/higher';
import { CARDS as LCVP_COMMON } from '@/components/MarkBank/cards/lcvp/common';

// These test the page around a recording or video that loaded, or failed to; one with no copy in the app has its own tests.
vi.mock('@/components/MarkBank/audioStorage', async original => ({ ...await original<object>(), playsInApp: () => true }));
vi.mock('@/components/PaperTrail/vaultDocs', () => ({ vaultPdf: vi.fn(() => new Promise(() => {})) }));

const live = (cards: SecCard[], id: string) => {
  const card = cards.find(candidate => candidate.id === id);
  if (!card || !isPointCard(card)) throw new Error(`no point card ${id}`);
  return card as SecQuestionCard;
};

const row = (o: Partial<MarkRow>): MarkRow => ({ id: 'r', kind: 'point', verbatim: 'Oesophagus', marks: 2, ...o });
const part = (id: string, verbatim: string, marks: number) =>
  ({ id, verbatim, marks, permittedMarks: Array.from({ length: marks + 1 }, (_, i) => i) });
const components = (o: Partial<MarkRow> = {}): MarkRow => row({
  id: 'feature', kind: 'criterion', verbatim: 'Design feature (2 for point, 2 for discussion)', marks: 4,
  permittedMarks: [0, 1, 2, 3, 4], parts: [part('point', 'point', 2), part('discussion', 'discussion', 2)], ...o,
});
const card = (o: Partial<SecQuestionCard>): SecQuestionCard => ({
  source: 'sec', kind: 'question',
  id: 'cons-2099-hl-q1-a', subjectId: 'construction-studies', level: 'higher',
  topicId: 'cons-1-2', conceptId: 'select-all-fixture',
  year: 2099, paperFileid: 'LC029ALP000EV', section: 'B',
  questionRef: '2099 HL Q1(a)', questionText: 'Discuss a design feature.',
  tariffModel: { kind: 'fixed' }, totalMarks: 4, rows: [components()],
  schemeCitation: 'SEC marking scheme, test fixture', specVersion: 'lc-construction-studies-syllabus',
  qa: { gates: [], humanReviewedBy: 'test', humanReviewedAt: '2026-11-29' },
  ...o,
} as SecQuestionCard);

/** Reveal, press `select`, then "Got it": what the screen recorded. */
const selectAndGrade = (c: SecQuestionCard, select: string | RegExp = /^Select (?:full marks|all — I had them all)$/) => {
  const onGrade = vi.fn<(result: SessionCardResult) => void>();
  render(<SessionScreen cards={[c]} subjectLabel="Mark Bank" onGrade={onGrade} onFinish={vi.fn()} onExit={vi.fn()} />);
    signalRenderedMediaReady();
  fireEvent.click(screen.getByRole('button', { name: /Reveal the marking scheme/i }));
  fireEvent.click(screen.getByRole('button', { name: select }));
  const grade = () => {
    fireEvent.click(screen.getByRole('button', { name: 'Got it' }));
    return onGrade.mock.calls.at(-1)?.[0];
  };
  return { grade };
};
const pressed = (name: string | RegExp) => screen.getByRole('button', { name }).getAttribute('aria-pressed');

describe('"Select all" places each component of a row at its printed maximum', () => {
  test('lcvp-2018-cl-a6, 2 responses at 2 marks (1+1): 4 of 4, both controls at 2', () => {
    const c = live(LCVP_COMMON, 'lcvp-2018-cl-a6');
    expect(c.rows.map(r => r.parts?.map(p => [p.verbatim, p.marks]))).toEqual([[['Response 1', 2], ['Response 2', 2]]]);
    const { grade } = selectAndGrade(c);
    const criterion = screen.getByRole('region', { name: 'Marking criterion 1' });
    expect(within(criterion).getByText('4m of 4m')).toBeInTheDocument();
    expect(pressed(/^Award 2 marks for Response 1 ·/)).toBe('true');
    expect(pressed(/^Award 2 marks for Response 2 ·/)).toBe('true');
    expect(pressed(/^Award 0 marks for Response 1 ·/)).toBe('false');
    expect(screen.getByText(/You claimed 4 of 4 marks/)).toBeInTheDocument();
    expect(grade()).toEqual({ cardId: c.id, grade: 'got', marksClaimed: 4, marksAvailable: 4 });
  });

  test('cons-2017-hl-q2-b, two advantages each 3 for point and 3 for discussion: 12 of 12', () => {
    const c = live(CONSTRUCTION_HIGHER, 'cons-2017-hl-q2-b');
    const { grade } = selectAndGrade(c);
    for (const name of [1, 2]) {
      const criterion = screen.getByRole('region', { name: `Marking criterion ${name}` });
      expect(within(criterion).getByText('6m of 6m')).toBeInTheDocument();
      expect(within(criterion).getByRole('button', { name: /^Award 3 marks for point ·/ })).toHaveAttribute('aria-pressed', 'true');
      expect(within(criterion).getByRole('button', { name: /^Award 3 marks for discussion ·/ })).toHaveAttribute('aria-pressed', 'true');
    }
    expect(grade()).toMatchObject({ marksClaimed: 12, marksAvailable: 12 });
  });

  test('a component pressed after "Select all" scores what is pressed, as before', () => {
    const c = live(CONSTRUCTION_HIGHER, 'cons-2017-hl-q2-b');
    const { grade } = selectAndGrade(c);
    const first = screen.getByRole('region', { name: 'Marking criterion 1' });
    fireEvent.click(within(first).getByRole('button', { name: /^Award 1 marks for discussion ·/ }));
    expect(within(first).getByText('4m of 6m')).toBeInTheDocument();
    expect(grade()).toMatchObject({ marksClaimed: 10, marksAvailable: 12 });
  });
});

describe('menus, ordinary rows and routes keep what "Select all" did for them', () => {
  const mixed = card({
    totalMarks: 12,
    rows: [
      row({ id: 'plain', verbatim: 'Damp proof course', marks: 2 }),
      row({
        id: 'menu', kind: 'anyN', verbatim: 'Any two of', marks: null,
        group: { claimMax: 2, perOption: 3, options: ['Insulation', 'Airtightness', 'Thermal mass', 'Orientation'] },
      }),
      components(),
    ],
  });

  test('an ordinary row is ticked and a bounded menu fills to its cap with its first options', () => {
    const { grade } = selectAndGrade(card({
      totalMarks: 8,
      rows: mixed.rows.slice(0, 2),
    }));
    expect(pressed(/Damp proof course/)).toBe('true');
    expect([pressed(/Insulation/), pressed(/Airtightness/), pressed(/Thermal mass/), pressed(/Orientation/)])
      .toEqual(['true', 'true', 'false', 'false']);
    expect(grade()).toMatchObject({ marksClaimed: 8, marksAvailable: 8 });
  });

  test('on one card with all three, every mark is claimed', () => {
    expect(claimableTotal(mixed)).toBe(12);
    const { grade } = selectAndGrade(mixed);
    expect(pressed(/Damp proof course/)).toBe('true');
    expect([pressed(/Insulation/), pressed(/Airtightness/)]).toEqual(['true', 'true']);
    expect(pressed(/^Award 2 marks for point ·/)).toBe('true');
    expect(pressed(/^Award 2 marks for discussion ·/)).toBe('true');
    expect(grade()).toMatchObject({ marksClaimed: 12, marksAvailable: 12 });
  });

  test('a route card selects one route\'s components, and clears them when the other route is chosen', () => {
    const routed = card({
      totalMarks: 8,
      rows: [
        row({ id: 'common', verbatim: 'Sketch the detail', marks: 2 }),
        components({ id: 'a1', route: 'a' }),
        row({ id: 'a2', verbatim: 'Pad foundation', marks: 2, route: 'a' }),
        row({ id: 'b1', verbatim: 'Raft foundation', marks: 3, route: 'b' }),
        row({ id: 'b2', verbatim: 'Strip foundation', marks: 3, route: 'b' }),
      ],
    });
    expect(claimableTotal(routed)).toBe(8);
    const { grade } = selectAndGrade(routed, 'Select all in Route A');
    expect(screen.queryByRole('button', { name: /^Select all — I had them all$/ })).not.toBeInTheDocument();
    expect([pressed(/Sketch the detail/), pressed(/Pad foundation/)]).toEqual(['true', 'true']);
    expect(pressed(/^Award 2 marks for point ·/)).toBe('true');
    expect(pressed(/^Award 2 marks for discussion ·/)).toBe('true');
    expect([pressed(/Raft foundation/), pressed(/Strip foundation/)]).toEqual(['false', 'false']);
    expect(screen.getByText(/You claimed 8 of 8 marks/)).toBeInTheDocument();
    // The other route clears A's claims without making an explicit zero
    // assessment. The student never holds marks on both alternatives.
    fireEvent.click(screen.getByRole('button', { name: 'Select all in Route B' }));
    expect(pressed(/^Award 0 marks for point ·/)).toBe('false');
    expect(pressed(/^Award 0 marks for discussion ·/)).toBe('false');
    expect(pressed(/^Award 2 marks for point ·/)).toBe('false');
    expect(pressed(/^Award 2 marks for discussion ·/)).toBe('false');
    expect(pressed(/Pad foundation/)).toBe('false');
    expect([pressed(/Raft foundation/), pressed(/Strip foundation/), pressed(/Sketch the detail/)]).toEqual(['true', 'true', 'true']);
    expect(screen.getByText(/You claimed 8 of 8 marks/)).toBeInTheDocument();
    expect(grade()).toMatchObject({ marksClaimed: 8, marksAvailable: 8 });
  });
});

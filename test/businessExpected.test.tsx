/**
 * @license
 * SPDX-License-Identifier: Apache-2.0
 *
 * The responses a Business scheme prints for a part (bus_expected.py) as rows
 * the student claims: how they map onto the card's responses and score.
 */
import { describe, expect, test, vi } from 'vitest';
import { fireEvent, render, screen, within } from '@testing-library/react';
import SessionScreen from '@/components/MarkBank/SessionScreen';
import { businessExpectedId, businessExpectedLayout, businessMarks, businessPoolTarget, businessResponseFill, businessResponseMarks, businessScoreId, type BusinessScores } from '@/components/MarkBank/businessRubric';
import { isRubricCard, type BusinessRubric, type SecCard, type SecRubricCard } from '@/types/markBank';
import { CARDS as BUSINESS_HIGHER } from '@/components/MarkBank/cards/business/higher';
import { CARDS as BUSINESS_ORDINARY } from '@/components/MarkBank/cards/business/ordinary';

vi.mock('@/components/PaperTrail/vaultDocs', () => ({ vaultPdf: vi.fn(() => new Promise(() => {})) }));

const byId = (id: string) => {
  const card = [...BUSINESS_HIGHER, ...BUSINESS_ORDINARY].find(candidate => candidate.id === id);
  if (!card || !isRubricCard(card) || card.rubric.system !== 'business') throw new Error(`no Business rubric card ${id}`);
  return card as SecRubricCard & { rubric: BusinessRubric };
};

describe('the responses a Business scheme prints', () => {
  test('all five 2013 True/False answers retain the unequal cumulative sequence', () => {
    const card = byId('bus-2013-hl-s1-q4');
    expect(card.rubric.expected!.items.map(item => item.id)).toEqual(['e2', 'e3', 'e4', 'e5', 'e6']);
    expect(card.rubric.expected!.items.map(item => item.text.split(' — ')[1])).toEqual(['False', 'False', 'True', 'False', 'True']);
    expect(card.rubric.expected!.items[4].text).toBe('When a company’s equity capital is greater than its debt capital it has low gearing. — True');
    render(<SessionScreen cards={[card]} subjectLabel="Business" onGrade={vi.fn()} onFinish={vi.fn()} onExit={vi.fn()} />);
    fireEvent.click(screen.getByRole('button', { name: /Reveal the marking scheme/i }));
    for (const marks of [0, 3, 6, 8, 9, 10]) {
      fireEvent.click(screen.getByRole('button', { name: `Set Correct answers Total from the published 3 + 3 + 2 + 1 + 1 sequence to ${marks} marks` }));
      expect(screen.getByText(`${marks} / 10`)).toBeInTheDocument();
    }
  });

  test('keeps entrepreneurship examples separate from the published cumulative allocation', () => {
    const card = byId('bus-2013-ol-s1-q3');
    expect(businessExpectedLayout(card.rubric)?.kind).toBe('reference');
    expect(card.rubric.expected!.items.map(item => item.id)).toEqual(['e4', 'e5', 'e6', 'e7', 'e8', 'e9', 'e10']);
    expect(card.rubric.expected!.items).toHaveLength(7);
    expect(JSON.stringify(card.rubric.expected)).not.toMatch(/Social Needs|Security\/Safety|Physiological/);
    render(<SessionScreen cards={[card]} subjectLabel="Business" onGrade={vi.fn()} onFinish={vi.fn()} onExit={vi.fn()} />);
    expect(screen.queryByRole('region', { name: 'Scheme responses, page 9' })).not.toBeInTheDocument();
    fireEvent.click(screen.getByRole('button', { name: /Reveal the marking scheme/i }));
    const answers = screen.getByRole('region', { name: 'Scheme responses, page 9' });
    expect(within(answers).getAllByRole('listitem')).toHaveLength(7);
    expect(within(answers).queryByRole('button')).not.toBeInTheDocument();
    for (const marks of [4, 7, 10, 0]) {
      fireEvent.click(screen.getByRole('button', { name: `Set Correct answers Total from the published sequence to ${marks} marks` }));
      expect(screen.getByText(`${marks} / 10`)).toBeInTheDocument();
    }
    expect(businessMarks(card, { [businessExpectedId('e1')]: 1, [businessExpectedId('e4')]: 1 })).toBe(0);
  });

  test('break-even workings cannot claim chart-construction marks or display examiner annotation keys', () => {
    const card = byId('bus-2023-hl-s3-q8c');
    expect(businessExpectedLayout(card.rubric)?.kind).toBe('reference');
    expect(card.rubric.expected!.items.map(item => item.id)).toEqual(['e2', 'e4', 'e5']);
    expect(JSON.stringify(card.rubric.expected)).not.toMatch(/Annotation|EVAL|Page seen|Marks awarded elsewhere/);
    expect(card.rubric.schemePages).toEqual([60, 15]);
    render(<SessionScreen cards={[card]} subjectLabel="Business" onGrade={vi.fn()} onFinish={vi.fn()} onExit={vi.fn()} />);
    fireEvent.click(screen.getByRole('button', { name: /Reveal the marking scheme/i }));
    const answers = screen.getByRole('region', { name: 'Scheme responses, page 60' });
    expect(within(answers).queryByRole('button')).not.toBeInTheDocument();
    expect(within(answers).getByText('= 40,000/10 = 4,000 units')).toBeInTheDocument();
    for (const label of ['Break-even point', 'Margin of safety', 'Profit at forecast output']) {
      fireEvent.click(screen.getByRole('button', { name: `Set Indicators ${label} to 4 marks` }));
    }
    expect(screen.getByText('12 / 25')).toBeInTheDocument();
    expect(screen.getByRole('button', { name: 'Set Chart construction X axis: output in units to 1 marks' })).toHaveAttribute('aria-pressed', 'false');
    expect(businessMarks(card, { [businessExpectedId('e9')]: 1 })).toBe(0);
  });

  test('a pool: three challenges drawn from the seven the scheme lists, each claim worth one response', () => {
    const card = byId('bus-2010-ol-s2-q2d');
    const layout = businessExpectedLayout(card.rubric);
    expect(layout?.kind).toBe('pool');
    expect(card.rubric.expected!.items.map(item => item.text)).toContain('Distribution costs – far-away locations');
    expect(businessResponseMarks(card.rubric)).toEqual({ marks: 5 });
    // A claim fills the first empty response; a clear empties the last full one.
    const scores: BusinessScores = {};
    expect(businessPoolTarget(card.rubric, scores, true)).toBe(card.rubric.responses[0].id);
    for (const [id, marks] of businessResponseFill(card.rubric, card.rubric.responses[0].id, true)) scores[id] = marks;
    expect(businessMarks(card, scores)).toBe(5);
    expect(businessPoolTarget(card.rubric, scores, true)).toBe(card.rubric.responses[1].id);
    expect(businessPoolTarget(card.rubric, scores, false)).toBe(card.rubric.responses[0].id);
  });

  test('a response that names its printed answer carries that row itself', () => {
    const card = byId('bus-2011-ol-s1-q10');
    const layout = businessExpectedLayout(card.rubric);
    expect(layout?.kind).toBe('per-response');
    if (layout?.kind !== 'per-response') return;
    expect(layout.items.get(card.rubric.responses[0].id)!.text.startsWith('On-the-job training')).toBe(true);
    expect(layout.items.get(card.rubric.responses[1].id)!.text.startsWith('Off-the-job training')).toBe(true);
  });

  test('a printed row that names no response still reaches the student, under the named row above it', () => {
    const layout = businessExpectedLayout(byId('bus-2023-hl-s3-q2aii').rubric);
    if (layout?.kind !== 'per-response') throw new Error('expected one row per response');
    const [benefit, challenge] = [...layout.items.values()].map(item => item.detail!.join(' '));
    expect(benefit).toMatch(/^Government Revenue: .*Competition: /);
    expect(benefit).not.toContain('Loss of state assets');
    expect(challenge).toMatch(/^Loss of state assets .*Loss of Control/);
    // On every card, every line the scheme prints is in exactly one place.
    for (const card of [...BUSINESS_HIGHER, ...BUSINESS_ORDINARY]) {
      if (!isRubricCard(card) || card.rubric.system !== 'business') continue;
      const shown = businessExpectedLayout(card.rubric);
      if (shown?.kind !== 'per-response') continue;
      const lines = (items: Iterable<{ text: string; detail?: string[] }>) => [...items].flatMap(item => [item.text, ...(item.detail ?? [])]).sort();
      expect(lines(shown.items.values()), card.id).toEqual(lines(card.rubric.expected!.items));
    }
  });

  test('no answer is the page\'s own furniture', () => {
    for (const card of [...BUSINESS_HIGHER, ...BUSINESS_ORDINARY]) {
      if (!isRubricCard(card) || card.rubric.system !== 'business') continue;
      for (const item of (card.rubric.expected?.items ?? []).filter(row => !row.detail)) expect(item.text, card.id).not.toMatch(/^(?:AVAILABLE MARKS|Blank Page|(?:Question )?Possible Responses?.*)$/i);
    }
  });

  test('renders the printed responses as claimable rows whose claim places the response marks', () => {
    const card = byId('bus-2010-ol-s2-q2d');
    render(<SessionScreen cards={[card as SecCard]} subjectLabel="Business" onGrade={vi.fn()} onFinish={vi.fn()} onExit={vi.fn()} />);
    fireEvent.click(screen.getByRole('button', { name: /Reveal the marking scheme/i }));
    const pool = screen.getByRole('region', { name: /Scheme responses, page \d+/ });
    const first = within(pool).getByRole('button', { name: 'Distribution costs – far-away locations · 5m' });
    fireEvent.click(first);
    expect(first).toHaveAttribute('aria-pressed', 'true');
    expect(screen.getByRole('button', { name: 'Set Challenge 1 Component 1 to 3 marks' })).toHaveAttribute('aria-pressed', 'true');
    expect(screen.getByRole('button', { name: 'Set Challenge 1 Component 2 to 2 marks' })).toHaveAttribute('aria-pressed', 'true');
    expect(screen.getByText('5 / 15')).toBeInTheDocument();
    fireEvent.click(within(pool).getByRole('button', { name: 'Different customs/cultures in other countries · 5m' }));
    expect(screen.getByText('10 / 15')).toBeInTheDocument();
    // Clearing a row takes the marks off the last response still at full marks.
    fireEvent.click(first);
    expect(first).toHaveAttribute('aria-pressed', 'false');
    expect(screen.getByText('5 / 15')).toBeInTheDocument();
    // The scheme's list is a sample: another valid response is still a row.
    expect(within(pool).getByRole('button', { name: 'Another valid response · 5m' })).toBeInTheDocument();
    expect(businessExpectedId('e1')).toBe('business:expected:e1');
    expect(businessScoreId('r', 'a')).toBe('business:r:a');
  });

  test('keeps neighbouring keys separate and scores the published count, even for a repeated answer', () => {
    const factors = byId('bus-2025-ol-s1-q2');
    expect(factors.rubric.expected!.items.map(row => row.text)).toEqual(['2 — Labour', '3 — Capital', '4 — Enterprise']);
    const card = byId('bus-2025-ol-s1-q3');
    render(<SessionScreen cards={[card]} subjectLabel="Business" onGrade={vi.fn()} onFinish={vi.fn()} onExit={vi.fn()} />);
    fireEvent.click(screen.getByRole('button', { name: /Reveal the marking scheme/i }));
    const rows = screen.getByRole('region', { name: 'Scheme responses, page 8' });
    expect(within(rows).getAllByRole('listitem').map(item => item.textContent))
      .toEqual(['(i) — False', '(ii) — True', '(iii) — True', '(iv) — False']);
    expect(within(rows).queryByRole('button')).not.toBeInTheDocument();
    expect(screen.queryByText(/Capital|Another valid response/)).not.toBeInTheDocument();
    for (const marks of [3, 6, 8, 10, 0]) {
      fireEvent.click(screen.getByRole('button', { name: new RegExp(`^Set .* to ${marks} marks$`) }));
      expect(screen.getByText(`${marks} / 10`)).toBeInTheDocument();
    }
  });

  test('preserves the paper alternatives and binds the choices to their own printed positions', () => {
    const tax = byId('bus-2020-hl-s1-q4');
    expect(tax.questionText).toContain('capital acquisitions tax / capital gains tax');
    expect(tax.questionText).toContain('is / is not treated as taxable income');
    expect(tax.rubric.expected!.items.map(row => row.text))
      .toEqual(['(i) — capital gains tax', '(ii) — progressive tax', '(iii) — reduce', '(iv) — an indirect tax', '(v) — is']);
    expect(byId('bus-2016-hl-s1-q3').rubric.expected!.items.map(row => row.text))
      .toEqual(['1 — FALSE', '2 — TRUE', '3 — TRUE', '4 — FALSE', '5 — FALSE']);
    const card = byId('bus-2019-hl-s1-q4');
    render(<SessionScreen cards={[card]} subjectLabel="Business" onGrade={vi.fn()} onFinish={vi.fn()} onExit={vi.fn()} />);
    fireEvent.click(screen.getByRole('button', { name: /Reveal the marking scheme/i }));
    const rows = screen.getByRole('region', { name: 'Scheme responses, pages 14–15' });
    expect(within(rows).getAllByRole('listitem').map(item => item.textContent))
      .toEqual(['(i) — increase', '(ii) — European Central Bank', '(iii) — increases', '(iv) — more', '(v) — more']);
  });

  test('finds matching grids split into a row of numbers and a second row of letters', () => {
    for (const card of [...BUSINESS_HIGHER, ...BUSINESS_ORDINARY]) {
      if (!isRubricCard(card) || card.rubric.system !== 'business' || card.section !== '1') continue;
      const rows = card.rubric.expected?.items.map(item => item.text) ?? [];
      expect(rows.some(row => /^(?:[A-F]\s+){4}[A-F]$/.test(row.trim())), card.id).toBe(false);
    }
  });

  test('stage B reads the rows the text layer flattened from the page geometry: a workings table, a matching grid, a True/False column', () => {
    const payroll = byId('bus-2010-hl-s1-q10a');
    expect(payroll.rubric.expected?.lifted).toBe('geometry');
    expect(payroll.rubric.expected!.items.map(item => item.text)).toEqual(expect.arrayContaining(['Gross Tax 12856', 'Net Pay 43,144']));
    const matching = byId('bus-2012-hl-s1-q2');
    expect(matching.rubric.expected!.items.slice(0, 5).map(item => item.text)).toEqual(['1 — D', '2 — A', '3 — E', '4 — C', '5 — F']);
    const trueFalse = byId('bus-2016-ol-s1-q10');
    expect(trueFalse.rubric.expected!.items.some(item => item.text.endsWith('— False'))).toBe(true);
    expect(trueFalse.rubric.expected!.items.some(item => item.text.endsWith('— True'))).toBe(true);
  });

  test('the marks column, a neighbouring column and the scheme\'s back pages stay out of the answer', () => {
    const said = (id: string) => byId(id).rubric.expected!.items.map(item => [item.text, ...(item.detail ?? [])].join(' ')).join(' | ');
    expect(said('bus-2018-hl-s3-q2b')).toContain('will increase consumption spending/higher standard of living');
    expect(said('bus-2018-hl-s3-q2b')).not.toMatch(/Only one|point an improvement/);
    const sections = byId('bus-2017-hl-s2-abq-a').rubric.expected!.items;
    expect(sections.map(item => item.text)).toEqual(['REGULATES', 'ENCOURAGES']);
    expect(sections[0].detail?.join(' ')).toContain('through its legislation/laws/taxation. Legislation can protect stakeholders such as consumers, employees, local communities, general public etc.');
    expect(said('bus-2017-hl-s3-q2c-ii')).toContain('The revenue can be used to build infrastructure/repay the national debt.');
    expect(said('bus-2013-ol-s2-q6e')).toContain('More income in future if they expand | They can afford repayments');
    expect(said('bus-2023-hl-s3-q7cii')).toContain('Increased Motivation - Increased Staff Morale & Job Satisfaction: Employees will be empowered');
    expect(said('bus-2018-hl-s3-q7a-i-stages')).toMatch(/^Introduction-the product is launched onto the market/);
    // The table of bonus marks for answering through Irish closes the scheme; it is no one's answer.
    const irish = [...BUSINESS_HIGHER, ...BUSINESS_ORDINARY].filter(card => isRubricCard(card) && /Marcanna Breise|Bunmharc/.test(JSON.stringify(card.rubric)));
    expect(irish.map(card => card.id)).toEqual([]);
  });
});

describe('printed Business questions, response boundaries and instructions', () => {
  test('keeps the common case with the specific instruction and cites the whole response', () => {
    const insurance = byId('bus-2010-ol-s2-q8bii');
    expect(insurance.stem).toContain('Jack Sullivan');
    expect(insurance.questionText).toBe('(ii) Give one reason for having each type of insurance.');
    const claims = byId('bus-2022-hl-s3-q4bi').rubric;
    expect(claims.schemePages).toEqual(expect.arrayContaining([42, 43]));
    expect(claims.expected).toMatchObject({ page: 42, lastPage: 43 });
  });

  test('keeps each column of the Kilronan comparison together and stops before the footer', () => {
    const table = byId('bus-2011-hl-s3-q6b').rubric;
    expect(businessExpectedLayout(table)?.kind).toBe('reference');
    const items = table.expected!.items;
    expect(items[1].detail).toEqual([
      'Equity Capital — The issue of shares may dilute control of Kilronan Ltd.',
      'Debt Capital — Debt capital/loan capital used to finance the business will not impact on control of the business.',
    ]);
    for (const comparison of items.slice(1, 6)) expect(comparison.detail).toHaveLength(2);
    expect(JSON.stringify(items)).not.toContain('Typographical errors');
  });

  test('a heading, key cell or letter fragment cannot earn a whole response', () => {
    for (const id of ['bus-2011-ol-s1-q3', 'bus-2025-ol-s2-q2a', 'bus-2025-ol-s2-q3b']) {
      expect(businessExpectedLayout(byId(id).rubric)?.kind, id).toBe('reference');
    }
    const items = byId('bus-2025-ol-s2-q2a').rubric.expected!.items;
    expect(items.map(item => [item.text, item.detail?.length])).toEqual([['Rewards:', 6], ['Risks:', 6]]);
    expect(byId('bus-2018-ol-s2-q5d').rubric.expected!.items[0].text).toBe('Salary');
  });

  test('corrects the contradictory summary and retains the seven printed grounds', () => {
    const note = byId('bus-2021-hl-s3-q7cii').rubric.guidance.join(' ');
    expect(note).toContain('2@10 (5+5)');
    expect(note).not.toContain('both total');
    const grounds = byId('bus-2025-hl-s3-q1cii').rubric;
    expect(grounds.expected!.items).toHaveLength(7);
    expect(grounds.expected!.items.some(item => item.text.includes('Gender'))).toBe(true);
    expect(grounds.guidance.join(' ')).toContain('page 7');
  });
});

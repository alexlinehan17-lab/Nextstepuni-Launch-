import { afterEach, describe, expect, it, vi } from 'vitest';
import { cleanup, fireEvent, render, screen, within } from '@testing-library/react';
import SessionScreen from '../components/MarkBank/SessionScreen';
import { CARDS as higher } from '../components/MarkBank/cards/business/higher';
import { CARDS as ordinary } from '../components/MarkBank/cards/business/ordinary';
import { businessExpectedId, businessExpectedLayout, businessMarks, businessScoreId } from '../components/MarkBank/businessRubric';
import type { BusinessRubric, SecRubricCard } from '../types/markBank';
import reviewed from '../scripts/markbank/audit-20261130/business-allocation-25-repairs-20261203.json';

vi.mock('../components/PaperTrail/vaultDocs', () => ({ vaultPdf: vi.fn(() => new Promise(() => {})) }));
afterEach(cleanup);

const find = (id: string): SecRubricCard & { rubric: BusinessRubric } => {
  const card = [...higher, ...ordinary].find(c => c.id === id);
  if (!card || card.kind !== 'rubric' || card.rubric.system !== 'business') throw new Error(id);
  return card as SecRubricCard & { rubric: BusinessRubric };
};

describe('25 independently source-reviewed Business allocations', () => {
  it.each(reviewed.repairs)('$id keeps its identity, published awards and exact reviewed source bounds', repair => {
    const card = find(repair.id);
    expect(card.totalMarks).toBe(repair.before.totalMarks);
    expect(card.topicId).toBe(repair.before.topicId);
    expect(card.conceptId).toBe(repair.before.conceptId);
    expect(card.questionText).toBe(repair.after.questionText);
    expect(card.rubric.responses).toEqual(repair.before.rubric.responses);
    if (repair.id === 'bus-2025-hl-s2-abq-b-ii') {
      const expected = card.rubric.expected!;
      expect(expected.items.filter(x => x.heading).map(x => [x.id, x.heading])).toEqual([
        ['e2', 'Credit Control'], ['e6', 'Quality Control'], ['e11', 'Stock Control'], ['e15', 'Finance Control'],
      ]);
      const items = expected.items.map(({ heading: _heading, ...item }) => item);
      expect({ ...card.rubric, expected: { ...expected, items } }).toEqual(repair.after.rubric);
    } else {
      expect(card.rubric).toEqual(repair.after.rubric);
    }
    expect(card.sourceMaterial?.regions).toEqual(repair.after.sourceRegions);
    expect(card.sourceMaterial?.pages).toEqual(repair.after.paperPages);
    for (const response of card.rubric.responses) for (const allocation of response.allocations) {
      for (const mark of allocation.permittedMarks) {
        expect(businessMarks(card, { [businessScoreId(response.id, allocation.id)]: mark })).toBe(mark);
      }
    }
    const ids = card.rubric.expected!.items.map(item => item.id);
    for (const retired of repair.retiredExpectedIds) expect(ids).not.toContain(retired);
  });

  it.each(reviewed.referenceCards)('%s never lets a fragment award the complete calculation or explanation', id => {
    const card = find(id);
    expect(businessExpectedLayout(card.rubric)?.kind).toBe('reference');
    render(<SessionScreen cards={[card]} subjectLabel="Business" onGrade={vi.fn()} onFinish={vi.fn()} onExit={vi.fn()} />);
    fireEvent.click(screen.getByRole('button', { name: /Reveal the marking scheme/i }));
    const source = screen.getByRole('region', { name: `Scheme responses, page ${card.rubric.expected!.page}` });
    expect(within(source).queryByRole('button')).not.toBeInTheDocument();
    expect(within(source).getAllByRole('listitem')).toHaveLength(card.rubric.expected!.items.length);
    fireEvent.click(within(source).getAllByRole('listitem')[0]);
    expect(screen.getByText(`0 / ${card.totalMarks}`)).toBeInTheDocument();
    const [response] = card.rubric.responses, [allocation] = response.allocations;
    fireEvent.click(screen.getByRole('button', { name: `Set ${response.label} ${allocation.label} to ${allocation.maxMarks} marks` }));
    expect(screen.getByText(`${card.totalMarks} / ${card.totalMarks}`)).toBeInTheDocument();
    for (const item of card.rubric.expected!.items) {
      expect(businessMarks(card, { [businessExpectedId(item.id)]: 1 })).toBe(0);
    }
  });

  it.each([
    ['bus-2011-ol-s2-q6di', 5], ['bus-2012-ol-s2-q1di', 3],
    ['bus-2016-hl-s3-q6c-ii', 7], ['bus-2019-hl-s1-q10iii', 4],
    ['bus-2022-hl-s2-abq-c-ii', 7], ['bus-2025-hl-s2-abq-b-ii', 12],
    ['bus-2022-hl-deferred-s2-abq-b-i', 2], ['bus-2022-ol-deferred-s2-q9ei', 9],
    ['bus-2023-hl-deferred-s1-q7i', 3],
  ] as const)('%s keeps complete source alternatives claimable', (id, count) => {
    const card = find(id);
    expect(businessExpectedLayout(card.rubric)?.kind).toBe('pool');
    expect(card.rubric.expected!.items).toHaveLength(count);
    render(<SessionScreen cards={[card]} subjectLabel="Business" onGrade={vi.fn()} onFinish={vi.fn()} onExit={vi.fn()} />);
    fireEvent.click(screen.getByRole('button', { name: /Reveal the marking scheme/i }));
    const source = screen.getByRole('region', { name: `Scheme responses, page ${card.rubric.expected!.page}` });
    const options = within(source).getAllByRole('button');
    expect(options).toHaveLength(count + 1); // The published sample is not exhaustive.
    fireEvent.click(options[0]);
    expect(screen.getByText(`${card.totalMarks} / ${card.totalMarks}`)).toBeInTheDocument();
  });

  it('restores the original tax data and keeps the narrow 2018 0/1/2 award', () => {
    const card = find('bus-2018-hl-s3-q6c-iv');
    expect(card.questionText).toContain('20% on the first €34,550');
    expect(card.questionText).toContain('Dependent Relative Tax Credit €70');
    expect(card.questionText).not.toMatch(/13,720|2,137\.09|2,400|calculated annual deductions/);
    expect(card.rubric.responses[0].allocations[0].permittedMarks).toEqual([0, 1, 2]);
    expect(card.rubric.taskRequirements.join(' ')).toContain('€41,742.91, earns 1 mark');
    expect(card.rubric.schemePages).toEqual([56]);
  });

  it('restores complete ratio numerators and keeps unrelated answer text out of the selected task', () => {
    expect(JSON.stringify(find('bus-2022-hl-deferred-s3-q7ai').rubric.expected)).toContain('33,150 / 155,000');
    expect(JSON.stringify(find('bus-2022-hl-deferred-s3-q7aii').rubric.expected)).toContain('33,150 / (300,000 + 30,000 + 180,000)');
    expect(JSON.stringify(find('bus-2021-hl-s3-q7biii').rubric.expected)).not.toMatch(/Break-even Point|❶|❹/);
    expect(JSON.stringify(find('bus-2025-hl-s3-q8ciii').rubric.expected)).not.toMatch(/MoS|Title|Axis|FC 3m|BEP/);
    expect(find('bus-2012-ol-s2-q8bii').questionText).not.toContain('Explain what is meant');
    expect(find('bus-2021-ol-s2-q6c').rubric.schemePages).toEqual([19]);
  });

  it('keeps Gemma’s own PRSI answer and excludes the adjacent net-pay task', () => {
    const card = find('bus-2025-hl-s3-q6ciii');
    expect(card.rubric.expected!.items).toEqual([{
      id: 'e1', text: 'The total amount of PRSI paid: 3,000', detail: ['0·04 × 75,000 = 3,000.'],
    }]);
    expect(businessExpectedLayout(card.rubric)?.kind).toBe('per-response');
    expect(card.rubric.guidance.join(' ')).toContain('not shaded for own-figure credit');
    expect(JSON.stringify(card.rubric.expected)).not.toContain('net annual take home');
  });

  it('keeps headings and examiner instructions out of claimable answers', () => {
    expect(find('bus-2025-hl-s2-abq-b-ii').rubric.expected!.items.map(item => item.text)).not.toContain('Quality Control');
    expect(JSON.stringify(find('bus-2022-hl-s2-abq-c-ii').rubric.expected)).not.toContain('Answer three questions');
    expect(JSON.stringify(find('bus-2022-hl-deferred-s2-abq-b-i').rubric.expected)).not.toContain('Link:');
    expect(JSON.stringify(find('bus-2022-ol-deferred-s2-q9ei').rubric.expected)).not.toContain('Accept any appropriate answer');
    const cooling = find('bus-2023-hl-s3-q1bii').rubric.expected!;
    expect(cooling.items.find(item => item.id === 'e6')!.text).toBe('A sales party or a sales demonstration with a value of €50 or more');
    expect(cooling.items.find(item => item.id === 'e8')!.text).toContain('30 days');
  });
});

import React from 'react';
import { afterEach, describe, expect, it, vi } from 'vitest';
import { cleanup, fireEvent, render, screen } from '@testing-library/react';
import SessionScreen from '../components/MarkBank/SessionScreen';
import { businessRubricCards } from '../components/MarkBank/cards/business/rubric';
import { businessMarks, businessScoreId } from '../components/MarkBank/businessRubric';
import { vaultPdf } from '../components/PaperTrail/vaultDocs';

vi.mock('../components/PaperTrail/vaultDocs', () => ({ vaultPdf: vi.fn().mockResolvedValue({
  getPage: async () => ({ getTextContent: async () => ({ items: [] }) }),
}) }));
vi.mock('../components/PaperTrail/CropView', () => ({ default: ({ region }: { region: unknown }) =>
  <div data-testid="original-region">{JSON.stringify(region)}</div> }));
afterEach(cleanup);

const cases = [
  { id: 'bus-2010-ol-s2-q3ai', level: 'ordinary' as const, year: 2010, page: 7, file: 'LC033GLP000EV',
    region: [0.0756023, 0.53444181, 0.94082865, 0.70546318], inline: true, marks: [2, 2, 2, 2, 2], schemes: [5, 14] },
  { id: 'bus-2012-hl-s1-q10ii', level: 'higher' as const, year: 2012, page: 4, file: 'LC033ALP000EV',
    region: [0.04200128, 0.43705463, 0.97106957, 0.85629454], inline: true, marks: [2], schemes: [5, 16] },
  { id: 'bus-2015-hl-s1-q7a', level: 'higher' as const, year: 2015, page: 3, file: 'LC033ALP000EV',
    region: [0.08736266, 0.71615202, 0.94754885, 0.74346793], inline: false, marks: [3, 3], schemes: [5, 13] },
];

describe.each(cases)('$id original source view', ({ id, level, year, page, file, region, inline, marks, schemes }) => {
  const card = businessRubricCards(level).find(c => c.id === id)!;
  const show = () => render(<SessionScreen cards={[card]} subjectLabel="Business" onGrade={vi.fn()} onFinish={vi.fn()} onExit={vi.fn()} />);

  it('shows the reviewed source region without starting at an unrelated question', async () => {
    vi.mocked(vaultPdf).mockClear();
    show();
    if (!inline) fireEvent.click(screen.getByRole('button', { name: /Read QUESTION PAPER/i }));
    expect(await screen.findByTestId('original-region')).toHaveTextContent(JSON.stringify([{ p: page, r: region }]));
    expect(vi.mocked(vaultPdf).mock.calls.some(([url]) => decodeURIComponent(String(url)).includes(`papers/lc/business/${year}/paper/${file}.pdf`))).toBe(true);
    if (inline) {
      expect(screen.queryByTestId('mark-bank-question-text')).toBeNull();
      expect(screen.getByText(`Practise: ${card.questionRef} only.`)).toBeInTheDocument();
      expect(screen.getByRole('button', { name: /Enlarge printed pages/ })).toBeInTheDocument();
    }
  });

  it('preserves the original rubric, stable score keys and printed allocations', () => {
    if (card.rubric.system !== 'business') throw new Error('Expected Business rubric');
    const response = card.rubric.responses[0];
    expect(response.id).toBe('response-1');
    expect(response.allocations.map(a => a.maxMarks)).toEqual(marks);
    const claims = Object.fromEntries(response.allocations.map(a => [businessScoreId(response.id, a.id), a.maxMarks]));
    expect(businessMarks(card, claims)).toBe(marks.reduce((a, b) => a + b, 0));
    expect(card.rubric.schemePages).toEqual(schemes);
    if (year === 2012) expect(card.rubric.expected?.items[0].text).toBe('Profit at Forecast € 125,000');
  });
});

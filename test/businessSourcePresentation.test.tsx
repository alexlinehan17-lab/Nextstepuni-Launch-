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
    regions: [{ p: 7, r: [0.08, 0.54, 0.94, 0.704] }], inline: true, marks: [2, 2, 2, 2, 2], schemes: [14, 5] },
  { id: 'bus-2012-hl-s1-q10ii', level: 'higher' as const, year: 2012, page: 4, file: 'LC033ALP000EV',
    regions: [{"p": 4, "r": [0.04536138, 0.43824228, 0.58633785, 0.84679335]}, {"p": 4, "r": [0.60985857, 0.45605701, 0.90218747, 0.49287411]}, {"p": 4, "r": [0.60985857, 0.54750594, 0.88706701, 0.58313539]}, {"p": 4, "r": [0.58633785, 0.68527316, 0.96266931, 0.74821853]}], inline: true, marks: [2], schemes: [16, 5] },
  { id: 'bus-2015-hl-s1-q7a', level: 'higher' as const, year: 2015, page: 3, file: 'LC033ALP000EV',
    regions: [{"p": 3, "r": [0.08736266, 0.71615202, 0.94754885, 0.74346793]}], inline: false, marks: [3, 3], schemes: [13, 5] },
  { id: 'bus-2013-hl-s1-q4', level: 'higher' as const, year: 2013, page: 3, file: 'LC033ALP000EV',
    regions: [{"p": 3, "r": [0.09240281, 0.06532067, 0.86186624, 0.29453682]}], inline: false, marks: [10], schemes: [12, 5] },
  { id: 'bus-2013-ol-s1-q3', level: 'ordinary' as const, year: 2013, page: 2, file: 'LC033GLP000EV',
    regions: [{"p": 2, "r": [0.09240281, 0.66864608, 0.95762916, 0.78978622]}], inline: false, marks: [10], schemes: [9, 4] },
  { id: 'bus-2023-hl-s3-q8c', level: 'higher' as const, year: 2023, page: 10, file: 'LC033ALP041EV',
    regions: [{"p": 10, "r": [0.09072276, 0.58788599, 0.91394783, 0.87054632]}], inline: false, marks: [1, 1, 1, 2, 4, 4, 4, 4, 4], schemes: [60, 15] },
];

describe.each(cases)('$id original source view', ({ id, level, year, file, regions, inline, marks, schemes }) => {
  const card = businessRubricCards(level).find(c => c.id === id)!;
  const show = () => render(<SessionScreen cards={[card]} subjectLabel="Business" onGrade={vi.fn()} onFinish={vi.fn()} onExit={vi.fn()} />);

  it('shows the reviewed source region without starting at an unrelated question', async () => {
    vi.mocked(vaultPdf).mockClear();
    show();
    if (!inline) fireEvent.click(screen.getByRole('button', { name: /Read QUESTION PAPER/i }));
    expect(await screen.findByTestId('original-region')).toHaveTextContent(JSON.stringify(regions));
    expect(vi.mocked(vaultPdf).mock.calls.some(([url]) => decodeURIComponent(String(url)).includes(`papers/lc/business/${year}/paper/${file}.pdf`))).toBe(true);
    if (inline) {
      expect(screen.queryByTestId('mark-bank-question-text')).toBeNull();
      expect(screen.getByText(`Practise: ${card.questionRef} only.`)).toBeInTheDocument();
      expect(screen.getByRole('button', { name: /Enlarge printed pages/ })).toBeInTheDocument();
    }
  });

  it('preserves the original rubric, stable score keys and printed allocations', () => {
    if (card.rubric.system !== 'business') throw new Error('Expected Business rubric');
    expect(card.rubric.responses[0].id).toBe('response-1');
    expect(card.rubric.responses.flatMap(response => response.allocations.map(a => a.maxMarks))).toEqual(marks);
    const claims = Object.fromEntries(card.rubric.responses.flatMap(response =>
      response.allocations.map(a => [businessScoreId(response.id, a.id), a.maxMarks])));
    expect(businessMarks(card, claims)).toBe(marks.reduce((a, b) => a + b, 0));
    expect(card.rubric.schemePages).toEqual(schemes);
    if (year === 2012) expect(card.rubric.expected?.items[0].text).toBe('Profit at Forecast € 125,000');
  });
});


describe('earlier Business source boundaries', () => {
  it('keeps only the own profit answer and original input chart on Q10(ii)', () => {
    const card = businessRubricCards('higher').find(c => c.id === 'bus-2012-hl-s1-q10ii')!;
    if (card.rubric.system !== 'business') throw new Error('Expected Business rubric');
    expect(card.sourceMaterial?.regions).toHaveLength(4);
    expect(card.questionText).toBe('Break-even chart\n\nAnswer the following questions in the Answer Box below.\n\n(ii) The Profit at Forecast Sales (15,000 units) in euros.');
    expect(card.rubric.guidance.join(' ')).not.toMatch(/10,000|450,000|BEP/);
    expect(card.rubric.expected!.items[0].text).toBe('Profit at Forecast € 125,000');
  });

  it('asks for three reasons while retaining all seven printed alternatives', () => {
    const card = businessRubricCards('ordinary').find(c => c.id === 'bus-2013-ol-s1-q3')!;
    if (card.rubric.system !== 'business') throw new Error('Expected Business rubric');
    expect(card.rubric.taskRequirements[0]).toBe('Outline three reasons. The published sequence is 4 + 3 + 3.');
    expect(card.rubric.expected!.items).toHaveLength(7);
  });
});

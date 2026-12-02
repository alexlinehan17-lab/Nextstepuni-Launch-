import React from 'react';
import { afterEach, describe, expect, it, vi } from 'vitest';
import { cleanup, fireEvent, render, screen, within } from '@testing-library/react';
import SessionScreen, { marksClaimed } from '../components/MarkBank/SessionScreen';
import { CARDS as higher } from '../components/MarkBank/cards/computer-science/higher';
import { CARDS as ordinary } from '../components/MarkBank/cards/computer-science/ordinary';
import { isPointCard, rowId } from '../types/markBank';
import { vaultPdf } from '../components/PaperTrail/vaultDocs';

vi.mock('../components/PaperTrail/vaultDocs', () => ({ vaultPdf: vi.fn().mockResolvedValue({
  getPage: async () => ({ getTextContent: async () => ({ items: [] }) }),
}) }));
vi.mock('../components/PaperTrail/CropView', () => ({ default: ({ region }: { region: { p: number }[] }) =>
  <div data-testid="original-pages">{region.map(r => r.p).join(',')}</div> }));
afterEach(cleanup);

const cases = [
  { id: 'cs-2020-hl-q16-b-ii', deck: higher, pages: [8, 9], year: 2020, file: 'LC219ALP040EV',
    output: 'Score    Password\n-----    --------\n1        sun\n6        Sun\n11       Sunshine\n0        12345\n11       Moonlight',
    marks: [0, 2, 3, 4, 5], bands: ['5 marks Correct response', '4 marks Almost correct response', '3 marks Response about half-right', '2 marks Response with some merit'] },
  { id: 'cs-2023-ol-q16-a-ii', deck: ordinary, pages: [4, 5], year: 2023, file: 'LC219GLP040EV',
    output: '********************\nTimes Table program\n********************\nMultiplications of 7\n0\n7\n14\n21\n28\n35\n42\n49\n56\n63',
    marks: [0, 5, 8, 10], bands: ['10 marks Correct response', '8 marks Almost correct response', '5 marks Response with some merit'] },
];

describe.each(cases)('$id original source presentation', ({ id, deck, pages, year, file, output, marks, bands }) => {
  const card = deck.find(c => c.id === id)!;
  if (!isPointCard(card)) throw new Error('Expected the original point card');
  const show = () => render(<SessionScreen cards={[card]} subjectLabel="Computer Science" onGrade={vi.fn()} onFinish={vi.fn()} onExit={vi.fn()} />);

  it('keeps exact output lines and spaces visible before reveal without flattening them into the task', () => {
    show();
    const printed = screen.getByLabelText('Printed program output');
    expect(printed.tagName).toBe('PRE');
    expect(printed.textContent).toBe(output);
    expect(printed).toHaveStyle({ whiteSpace: 'pre', overflowX: 'auto', maxWidth: '100%' });
    expect(screen.getByTestId('mark-bank-question-text').textContent).not.toContain(output.split('\n')[0]);
    expect(card.questionText.endsWith('follows:')).toBe(true);
  });

  it('opens the complete original program and preceding part at the exact source pages', async () => {
    vi.mocked(vaultPdf).mockClear();
    show();
    fireEvent.click(screen.getByRole('button', { name: /Read Program and preceding part/i }));
    expect((await screen.findAllByTestId('original-pages')).map(el => el.textContent)).toEqual(pages.map(String));
    expect(vi.mocked(vaultPdf).mock.calls.some(([url]) => decodeURIComponent(String(url)).includes(`papers/lc/computer-science/${year}/paper/${file}.pdf`))).toBe(true);
  });

  it('keeps only the applicable source bands and their exact existing score choices', () => {
    show();
    fireEvent.click(screen.getByRole('button', { name: /Reveal the marking scheme/i }));
    const note = screen.getByText((_, el) => el?.textContent === card.rows[0].contextNote);
    expect(note).toHaveStyle({ whiteSpace: 'pre-line' });
    for (const band of bands) expect(note.textContent).toContain(`${band}\n`);
    expect(card.rows[0].permittedMarks).toEqual(marks);
    expect(card.rows[0].id).toBe('r-1');
    for (const mark of marks) expect(marksClaimed(card, { [rowId(card.rows[0], 0)]: mark })).toBe(mark);
    expect(card.totalMarks).toBe(marks.at(-1));
  });

  it('enlarges the original code and keeps the scoped solution behind reveal', () => {
    if (card.kind !== 'question' || !card.questionFigure || !card.figure) throw new Error('Missing source images');
    show();
    const source = screen.getByAltText(card.questionFigure.alt).closest('figure')!;
    expect(screen.queryByAltText(card.figure.alt)).toBeNull();
    fireEvent.click(within(source).getByRole('button', { name: 'Enlarge: Figure' }));
    const dialog = screen.getByRole('dialog', { name: 'Figure, enlarged' });
    fireEvent.click(within(dialog).getByRole('button', { name: 'Zoom in' }));
    expect(within(dialog).getByRole('button', { name: /Zoomed to 150%/ })).toBeInTheDocument();
    fireEvent.click(within(dialog).getByRole('button', { name: 'Close enlarged figure' }));
    fireEvent.click(screen.getByRole('button', { name: /Reveal the marking scheme/i }));
    expect(screen.getByAltText(card.figure.alt)).toBeInTheDocument();
    if (year === 2023) {
      expect(card.figure.src).toContain('scheme-q16a-ii-audit.png');
      expect(card.figure.alt).not.toMatch(/range\(13\)|negative|input\(/);
    }
  });
});
